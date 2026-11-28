"""Persistence through an actual server-process stop/start, using a temporary DB."""

import os
import socket
import subprocess
import sys
import time

import httpx


def test_real_server_restart(tmp_path):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = {
        **os.environ,
        "CSFORGE_DATABASE_URL": f"sqlite:///{tmp_path / 'restart.db'}",
        "CSFORGE_DATA_DIR": str(tmp_path),
    }
    args = [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", str(port)]

    def launch():
        proc = subprocess.Popen(args, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(100):
                if proc.poll() is not None:
                    raise AssertionError("Server exited before startup")
                try:
                    if httpx.get(f"http://127.0.0.1:{port}/api/health", timeout=0.5).status_code == 200:
                        return proc
                except httpx.HTTPError:
                    pass
                time.sleep(0.1)
            raise AssertionError("Server startup timed out")
        except BaseException:
            proc.terminate()
            proc.wait(timeout=10)
            raise

    first = launch()
    with httpx.Client(base_url=f"http://127.0.0.1:{port}", headers={"X-CSForge-Client": "local-workspace"}) as client:
        try:
            project = client.post("/api/projects", json={"name": "Survives a restart", "language": "python"}).json()
            assert (
                client.put(
                    "/api/notes/restart-note", json={"title": "Saved", "content": "Persistent across processes"}
                ).status_code
                == 200
            )
        finally:
            first.terminate()
            first.wait(timeout=10)
    second = launch()
    try:
        with httpx.Client(base_url=f"http://127.0.0.1:{port}") as client:
            assert client.get(f"/api/projects/{project['id']}").json()["name"] == "Survives a restart"
            assert client.get("/api/notes").json()[0]["content"] == "Persistent across processes"
    finally:
        second.terminate()
        second.wait(timeout=10)
