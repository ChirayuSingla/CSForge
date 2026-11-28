import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time

from fastapi import HTTPException

from ...core.config import ROOT
from ...services.common import uid
from ..code_execution.runner import EXECUTION_LOCK, execute

MONGO_IMAGE = "csforge-mongodb:local"
OPERATIONS = {
    "find",
    "aggregate",
    "insertOne",
    "insertMany",
    "updateMany",
    "deleteMany",
    "createIndex",
    "indexes",
    "explain",
    "transaction",
}
STAGES = {
    "$match",
    "$project",
    "$group",
    "$sort",
    "$limit",
    "$skip",
    "$unwind",
    "$lookup",
    "$set",
    "$addFields",
    "$unset",
    "$count",
    "$facet",
    "$replaceRoot",
    "$setWindowFields",
}


def validate_snapshot(kind, snapshot):
    if not isinstance(snapshot, dict) or len(json.dumps(snapshot).encode()) > 60000:
        raise ValueError("Invalid bounded database snapshot")
    if kind == "sql":
        if (
            set(snapshot) - {"dump"}
            or not isinstance(snapshot.get("dump", ""), str)
            or len(snapshot.get("dump", "")) > 25000
        ):
            raise ValueError("Invalid SQL snapshot")
    else:
        if set(snapshot) - {"collections", "indexes"}:
            raise ValueError("Invalid MongoDB snapshot")
        for name, documents in snapshot.get("collections", {}).items():
            if (
                not re.fullmatch(r"[a-z][a-z0-9_]{0,31}", name)
                or not isinstance(documents, list)
                or len(documents) > 300
                or any(not isinstance(d, dict) for d in documents)
            ):
                raise ValueError("Invalid collection snapshot")
        if not isinstance(snapshot.get("indexes", {}), dict):
            raise ValueError("Invalid index snapshot")


def validate_mongo(query, depth=0):
    if not isinstance(query, dict) or query.get("operation") not in OPERATIONS or depth > 1:
        raise HTTPException(422, "Use a supported structured MongoDB operation. JavaScript source is not accepted.")
    if query["operation"] == "transaction":
        if depth or not isinstance(query.get("operations"), list) or not 1 <= len(query["operations"]) <= 6:
            raise HTTPException(422, "A transaction requires one to six non-nested operations.")
        for item in query["operations"]:
            validate_mongo(item, depth + 1)
    elif not re.fullmatch(r"[a-z][a-z0-9_]{0,31}", str(query.get("collection", ""))):
        raise HTTPException(422, "Choose a simple practice collection name.")

    def check(value, level=0):
        if level > 20:
            raise HTTPException(422, "Query nesting limit exceeded.")
        if isinstance(value, dict):
            for key, child in value.items():
                if key in {"$where", "$function", "$accumulator", "$out", "$merge"}:
                    raise HTTPException(
                        422, "Server-side JavaScript and output stages are disabled in the practice environment."
                    )
                check(child, level + 1)
        elif isinstance(value, list):
            for child in value:
                check(child, level + 1)

    check(query)
    if query["operation"] == "aggregate":
        pipeline = query.get("pipeline", [])
        if (
            not isinstance(pipeline, list)
            or len(pipeline) > 12
            or any(not isinstance(s, dict) or len(s) != 1 or next(iter(s)) not in STAGES for s in pipeline)
        ):
            raise HTTPException(422, "Use at most twelve supported aggregation stages.")


def execute_sql(snapshot, query, grade_query=None):
    payload = json.dumps({"snapshot": snapshot, "query": query, "grade_query": grade_query})
    result = execute(
        "python",
        [{"path": "main.py", "content": (ROOT / "execution/sql_playground.py").read_text(encoding="utf-8")}],
        [{"stdin": payload, "expected": None}],
    )
    if not result.get("passed") or len(result.get("tests", [])) != 1:
        raise HTTPException(502, "The isolated SQL worker exceeded its limits or failed.")
    try:
        return json.loads(result["tests"][0]["stdout"])
    except (ValueError, KeyError):
        raise HTTPException(502, "Invalid isolated SQL result.")


def execute_mongo(snapshot, query, grade_query=None):
    validate_mongo(query)
    docker = shutil.which("docker")
    if not docker:
        raise HTTPException(
            503,
            "Install Docker Desktop, then build the MongoDB runtime: docker compose --profile databases build mongodb",
        )
    try:
        check = subprocess.run([docker, "image", "inspect", MONGO_IMAGE], capture_output=True, timeout=5)
        if check.returncode:
            raise HTTPException(
                503, "MongoDB practice image unavailable. Run docker compose --profile databases build mongodb"
            )
    except (OSError, subprocess.TimeoutExpired):
        raise HTTPException(503, "Docker Desktop is unavailable.")
    if not EXECUTION_LOCK.acquire(blocking=False):
        raise HTTPException(429, "Another isolated program or query is running.")
    name = "csforge-db-" + uid()
    try:
        args = [
            docker,
            "run",
            "--rm",
            "--pull=never",
            "--name",
            name,
            "--network=none",
            "--read-only",
            "--user=999:999",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--cpus=1",
            "--memory=1g",
            "--memory-swap=1g",
            "--pids-limit=128",
            "--ulimit",
            "nofile=1024:1024",
            "--tmpfs",
            "/data/db:rw,noexec,nosuid,size=256m,mode=1777",
            "--tmpfs",
            "/tmp:rw,noexec,nosuid,size=64m,mode=1777",
            "--env",
            "HOME=/tmp",
            "--env",
            "MONGOSH_DISABLE_TELEMETRY=1",
            "--interactive",
            MONGO_IMAGE,
        ]
        payload = json.dumps({"snapshot": snapshot, "query": query, "grade_query": grade_query}).encode()
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=out, stderr=err)

            def send():
                try:
                    proc.stdin.write(payload)
                    proc.stdin.close()
                except (OSError, ValueError):
                    pass

            writer = threading.Thread(target=send, daemon=True)
            writer.start()
            deadline = time.monotonic() + 45
            try:
                while proc.poll() is None:
                    if time.monotonic() > deadline:
                        raise HTTPException(408, "MongoDB practice query deadline exceeded.")
                    if os.fstat(out.fileno()).st_size + os.fstat(err.fileno()).st_size > 2_000_000:
                        raise HTTPException(413, "MongoDB result size limit exceeded.")
                    time.sleep(0.05)
                if proc.returncode:
                    raise HTTPException(
                        503,
                        "The isolated MongoDB server could not start. Check Docker resources and rebuild the database image.",
                    )
                out.seek(0)
                try:
                    return json.loads(out.read(2_000_001))
                except ValueError:
                    raise HTTPException(502, "Invalid isolated MongoDB result.")
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=5)
                writer.join(timeout=2)
    finally:
        try:
            subprocess.run([docker, "rm", "--force", name], capture_output=True, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            pass
        EXECUTION_LOCK.release()
