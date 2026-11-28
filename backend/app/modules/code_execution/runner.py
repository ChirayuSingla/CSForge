"""Host-side Docker orchestration. Never executes user code on this process's host."""

import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from fastapi import HTTPException

from ...schemas.projects import ProjectUpdate
from ...services.common import uid
from .runtimes import LANGUAGES, runtime_status

EXECUTION_LOCK = threading.BoundedSemaphore(1)


def execute(language, files, tests, standard="default"):
    ProjectUpdate(name="validation", files=files)
    status = runtime_status()
    runtime = next(r for r in status["languages"] if r["id"] == language)
    if not runtime["available"]:
        raise HTTPException(
            503, f"Isolated {runtime['label']} runtime is unavailable. {status['message']} {runtime['install']}"
        )
    if not EXECUTION_LOCK.acquire(blocking=False):
        raise HTTPException(429, "Another program is running. Wait for it to finish.")
    name = "csforge-" + uid()
    docker = shutil.which("docker")
    try:
        with tempfile.TemporaryDirectory(prefix="csforge-") as directory:
            root = Path(directory)
            for item in files:
                target = root / item["path"]
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(item["content"], encoding="utf-8")
            payload = json.dumps({"language": language, "tests": tests, "standard": standard}).encode()
            args = [
                docker,
                "run",
                "--rm",
                "--pull=never",
                "--name",
                name,
                "--network=none",
                "--read-only",
                "--cpus=1",
                "--memory=768m",
                "--memory-swap=768m",
                "--pids-limit=64",
                "--cap-drop=ALL",
                "--security-opt=no-new-privileges",
                "--user=1000:1000",
                "--ulimit",
                "nofile=512:512",
                "--tmpfs",
                "/workspace:rw,exec,nosuid,size=128m,mode=1777",
                "--tmpfs",
                "/tmp:rw,noexec,nosuid,size=32m,mode=1777",
                "--volume",
                f"{root}:/source:ro",
                "--interactive",
                LANGUAGES[language]["image"],
            ]
            # Files plus a monitored ceiling avoid unbounded host RAM or disk usage
            # even if submitted code interferes with the in-container supervisor.
            with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
                process = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=out, stderr=err)

                def send_input():
                    try:
                        process.stdin.write(payload)
                        process.stdin.close()
                    except (OSError, ValueError):
                        pass

                writer = threading.Thread(target=send_input, daemon=True)
                writer.start()
                deadline = time.monotonic() + 65
                try:
                    while process.poll() is None:
                        if time.monotonic() > deadline:
                            raise HTTPException(408, "Container deadline exceeded; execution was stopped.")
                        if os.fstat(out.fileno()).st_size + os.fstat(err.fileno()).st_size > 2_000_000:
                            raise HTTPException(413, "Runner output limit exceeded; execution was stopped.")
                        time.sleep(0.05)
                    if process.returncode != 0:
                        raise HTTPException(
                            503, "The isolated runner failed. Check Docker Desktop and rebuild its image."
                        )
                    out.seek(0)
                    try:
                        return json.loads(out.read(2_000_001))
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        raise HTTPException(502, "Invalid response from the isolated runner")
                finally:
                    if process.poll() is None:
                        process.kill()
                        process.wait(timeout=5)
                    writer.join(timeout=2)
    finally:
        try:
            subprocess.run([docker, "rm", "--force", name], capture_output=True, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            pass
        EXECUTION_LOCK.release()
