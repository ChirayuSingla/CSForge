"""Launcher lifetime and ownership state; no personal database or real server mutations."""

import importlib.util
import json
import os
import subprocess
import urllib.error
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("local_launcher", Path(__file__).parents[1] / "scripts/open-local.py")
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)


def test_background_server_survives_the_launcher_return(monkeypatch, tmp_path):
    monkeypatch.setattr(launcher, "ROOT", tmp_path)
    probes = iter([False, True])
    monkeypatch.setattr(launcher, "local_server", lambda: next(probes))
    calls = []

    class Process:
        pid = 123456

        def poll(self):
            return None

        def wait(self, *_args, **_kwargs):
            pytest.fail("The background launcher must not wait for the server to exit")

        def terminate(self):
            pytest.fail("A ready background server must not be terminated on launcher return")

    def spawn(args, **options):
        calls.append((args, options))
        return Process()

    monkeypatch.setattr(launcher.subprocess, "Popen", spawn)
    assert launcher.start_background()
    state = json.loads((tmp_path / "data/local/csforge-server.json").read_text())
    assert state["pid"] == 123456 and state["workspace"] == str(tmp_path)
    assert calls[0][1]["stdin"] == subprocess.DEVNULL
    assert calls[0][1]["stderr"] == subprocess.STDOUT
    if os.name == "nt":
        assert calls[0][1]["creationflags"] & subprocess.DETACHED_PROCESS
        assert calls[0][1]["creationflags"] & subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        assert calls[0][1]["start_new_session"]


def test_existing_server_is_reused_without_replacing_its_pid(monkeypatch, tmp_path):
    monkeypatch.setattr(launcher, "ROOT", tmp_path)
    directory = tmp_path / "data/local"
    directory.mkdir(parents=True)
    state = directory / "csforge-server.json"
    state.write_text('{"pid":77}')
    monkeypatch.setattr(launcher, "local_server", lambda: True)
    monkeypatch.setattr(launcher.subprocess, "Popen", lambda *_args, **_kwargs: pytest.fail("Duplicate server"))
    assert launcher.start_background() is False
    assert json.loads(state.read_text())["pid"] == 77


def test_failed_start_retains_log_and_removes_owned_pid_record(monkeypatch, tmp_path):
    monkeypatch.setattr(launcher, "ROOT", tmp_path)
    monkeypatch.setattr(launcher, "local_server", lambda: False)

    class FailedProcess:
        pid = 98765

        def poll(self):
            return 1

    monkeypatch.setattr(launcher.subprocess, "Popen", lambda *_args, **_kwargs: FailedProcess())
    with pytest.raises(RuntimeError, match="csforge-server.log"):
        launcher.start_background()
    assert (tmp_path / "data/local/csforge-server.log").exists()
    assert not (tmp_path / "data/local/csforge-server.json").exists()


def test_unrelated_service_is_never_treated_as_csforge(monkeypatch):
    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            pass

        def read(self):
            return b'{"status":"ok","info":{"title":"Another application"}}'

    class Opener:
        def open(self, *_args, **_kwargs):
            return Response()

    monkeypatch.setattr(launcher.urllib.request, "build_opener", lambda *_args: Opener())
    with pytest.raises(RuntimeError, match="Another service"):
        launcher.local_server()


def test_connection_refusal_allows_startup(monkeypatch):
    class Opener:
        def open(self, *_args, **_kwargs):
            raise urllib.error.URLError(ConnectionRefusedError())

    monkeypatch.setattr(launcher.urllib.request, "build_opener", lambda *_args: Opener())
    assert launcher.local_server() is False


def test_hung_service_gets_an_actionable_error(monkeypatch):
    class Opener:
        def open(self, *_args, **_kwargs):
            raise TimeoutError()

    monkeypatch.setattr(launcher.urllib.request, "build_opener", lambda *_args: Opener())
    with pytest.raises(RuntimeError, match="Stop CSForge.cmd"):
        launcher.local_server()
