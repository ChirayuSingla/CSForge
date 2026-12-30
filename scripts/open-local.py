"""Open the installed, loopback-only app without a cloud account or desktop agent."""

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:8000"


@contextmanager
def launch_lock(directory):
    """Serialize double-clicks so they cannot start competing server processes."""
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "csforge-launch.lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            lock.seek(0, os.SEEK_END)
            if lock.tell() == 0:
                lock.write(b"0")
                lock.flush()
            deadline = time.monotonic() + 40
            while True:
                lock.seek(0)
                try:
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    if time.monotonic() >= deadline:
                        raise RuntimeError("Another launcher is still starting CSForge. Try again shortly.")
                    time.sleep(0.2)
            try:
                yield
            finally:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def local_server():
    """Distinguish CSForge from a different service occupying the same port."""
    # Ignore proxy environment variables for the local application.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(URL + "/api/health", timeout=1) as response:
            health = json.load(response)
        with opener.open(URL + "/openapi.json", timeout=1) as response:
            schema = json.load(response)
        if health.get("local_only") is True and schema.get("info", {}).get("title") == "CSForge API":
            return True
        raise RuntimeError("Another service is using port 8000. Close it before starting CSForge.")
    except urllib.error.URLError as error:
        if isinstance(error, urllib.error.HTTPError):
            raise RuntimeError("Port 8000 responds but is not CSForge. Close that service first.") from error
        return False
    except (ValueError, AttributeError) as error:
        raise RuntimeError("Port 8000 responds but is not CSForge. Close that service first.") from error
    except TimeoutError as error:
        raise RuntimeError(
            "The local server is not responding. Use Stop CSForge.cmd, then Start CSForge.cmd."
        ) from error


def start_background():
    """The server outlives this launcher and writes startup failures to a local log."""
    directory = ROOT / "data/local"
    with launch_lock(directory):
        if local_server():
            return False
        log_path = directory / "csforge-server.log"
        started_at = datetime.now(timezone.utc).isoformat()
        options = (
            {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP}
            if os.name == "nt"
            else {"start_new_session": True}
        )
        with log_path.open("ab", buffering=0) as output:
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-u",
                    "-m",
                    "uvicorn",
                    "backend.app.main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    "8000",
                ],
                cwd=ROOT,
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=subprocess.STDOUT,
                close_fds=True,
                **options,
            )
        state_path = directory / "csforge-server.json"
        state = {"pid": process.pid, "workspace": str(ROOT), "started_at": started_at}
        temporary = directory / "csforge-server.tmp"
        temporary.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        temporary.replace(state_path)
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if process.poll() is not None:
                state_path.unlink(missing_ok=True)
                raise RuntimeError(f"CSForge could not start. Open this log for details: {log_path}")
            if local_server():
                return True
            time.sleep(0.2)
        # Leave a slow-starting server running, with its diagnostic log available.
        raise RuntimeError(f"CSForge is still starting. Try the launcher again shortly. Log: {log_path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-browser", action="store_true", help="Start without opening a browser tab")
    parser.add_argument("--foreground", action="store_true", help="Keep a server console open; Ctrl+C stops it")
    args = parser.parse_args()
    if not (ROOT / "frontend/dist/index.html").is_file():
        raise RuntimeError("Build the frontend first: run scripts/setup.ps1 once.")
    if not args.foreground:
        started = start_background()
        print(f"CSForge {'started' if started else 'is already available'} at {URL}. No GPT login is needed.")
        print("The server runs in the background. Use Stop CSForge.cmd when you want to stop it.")
        if not args.no_browser:
            webbrowser.open(URL)
        return
    if local_server():
        print(f"CSForge is already available at {URL}. No GPT login is needed.")
        if not args.no_browser:
            webbrowser.open(URL)
        return
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=ROOT,
    )
    try:
        for _ in range(150):
            if process.poll() is not None:
                raise RuntimeError("CSForge could not start. See the server error above.")
            if local_server():
                break
            time.sleep(0.2)
        else:
            raise RuntimeError("CSForge startup timed out. See the server output above.")
        print(f"\nCSForge: {URL}\nNo GPT login or API key required. Keep this window open; Ctrl+C stops the server.")
        if not args.no_browser:
            webbrowser.open(URL)
        process.wait()
    except KeyboardInterrupt:
        # The console also delivers Ctrl+C to Uvicorn. Allow its graceful shutdown.
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.terminate()
            process.wait(timeout=5)
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait(timeout=5)


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
