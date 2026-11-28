import json
import shutil
import subprocess

import pytest
from fastapi import HTTPException

from backend.app.modules.code_execution.runtimes import runtime_status
from backend.app.modules.databases.executor import execute_mongo, execute_sql, validate_mongo
from backend.app.modules.databases.exercises import EXERCISES


@pytest.fixture
def require_sql():
    if not next(r for r in runtime_status()["languages"] if r["id"] == "python")["available"]:
        pytest.skip("SQL: isolated Python runtime unavailable")


@pytest.fixture
def require_mongo():
    docker = shutil.which("docker")
    if not docker:
        pytest.skip("MongoDB: Docker unavailable")
    try:
        available = (
            subprocess.run(
                [docker, "image", "inspect", "csforge-mongodb:local"], capture_output=True, timeout=5
            ).returncode
            == 0
        )
    except (OSError, subprocess.TimeoutExpired):
        available = False
    if not available:
        pytest.skip("MongoDB runtime unavailable: docker compose --profile databases build mongodb")


@pytest.mark.parametrize("exercise", EXERCISES, ids=[e["id"] for e in EXERCISES])
def test_database_reference_exercises_on_real_engine(exercise, request):
    request.getfixturevalue("require_sql" if exercise["kind"] == "sql" else "require_mongo")
    worker = execute_sql if exercise["kind"] == "sql" else execute_mongo
    result = worker({}, exercise["reference"], exercise["verify"])
    assert result.get("ok"), result
    grade = result.get("grade")
    actual = grade["rows"] if exercise["kind"] == "sql" and isinstance(grade, dict) else grade
    if actual is None:
        actual = result["rows"]
    assert actual == exercise["expected"], result


@pytest.mark.parametrize(
    "query",
    [
        "ATTACH DATABASE '/tmp/file.db' AS other",
        "PRAGMA writable_schema=ON",
        "SELECT load_extension('/tmp/x')",
        "BEGIN; UPDATE attempts SET score=0;",
    ],
)
def test_sql_rejects_unsafe_or_unclosed_operations(query, require_sql):
    result = execute_sql({}, query)
    assert not result["ok"]


def test_database_workspaces_persist_and_grade_against_clean_fixture(client, require_sql):
    workspace = client.post("/api/databases/workspaces", json={"name": "SQL notebook", "kind": "sql"}).json()
    root = f"/api/databases/workspaces/{workspace['id']}"
    mutate = client.post(
        root + "/query",
        json={
            "query": "UPDATE learners SET name='Personal Ada' WHERE id=1; SELECT name FROM learners WHERE id=1;",
            "expected_revision": 0,
        },
    ).json()
    assert mutate["ok"] and mutate["revision"] == 1 and mutate["rows"] == [["Personal Ada"]]
    assert client.post(root + "/query", json={"query": "SELECT 1", "expected_revision": 0}).status_code == 409
    exercise = client.post(
        root + "/query",
        json={
            "query": "SELECT name,track FROM learners ORDER BY id",
            "exercise_id": "sql-select",
            "expected_revision": 1,
            "unit_id": "sql-relations",
        },
    ).json()
    assert exercise["passed"] and exercise["revision"] == 1 and exercise["xp_awarded"] == 20
    read = client.post(
        root + "/query", json={"query": "SELECT name FROM learners WHERE id=1", "expected_revision": 1}
    ).json()
    assert read["rows"] == [["Personal Ada"]]
    wrong = client.post(
        root + "/query", json={"query": "SELECT 99", "exercise_id": "sql-select", "expected_revision": 2}
    ).json()
    assert not wrong["passed"] and wrong["xp_awarded"] == 0
    saved = client.get(root).json()
    assert saved["revision"] == 2 and len(saved["history"]) == 4
    backup = client.get("/api/backup").json()
    assert client.post("/api/backup/validate", json=backup).status_code == 200
    assert client.post("/api/backup/restore", json=backup).status_code == 200
    assert client.get(root).json()["snapshot"] == saved["snapshot"]
    assert client.post(root + "/reset", json={"expected_revision": 2}).json()["revision"] == 3
    reset = client.post(
        root + "/query", json={"query": "SELECT name FROM learners WHERE id=1", "expected_revision": 3}
    ).json()
    assert reset["rows"] == [["Ada"]]


def test_mongo_persistence_real_transaction_and_invalid_json(client, require_mongo):
    workspace = client.post("/api/databases/workspaces", json={"name": "Document notebook", "kind": "mongodb"}).json()
    root = f"/api/databases/workspaces/{workspace['id']}"
    insert = {
        "operation": "insertOne",
        "collection": "learners",
        "document": {"_id": 5, "name": "Noor", "track": "OS", "skills": ["processes"]},
    }
    assert client.post(root + "/query", json={"query": json.dumps(insert), "expected_revision": 0}).json()["ok"]
    find = {"operation": "find", "collection": "learners", "filter": {"_id": 5}, "projection": {"_id": 0, "name": 1}}
    result = client.post(root + "/query", json={"query": json.dumps(find), "expected_revision": 1}).json()
    assert result["rows"] == [{"name": "Noor"}]
    assert (
        client.post(root + "/query", json={"query": "db.learners.find({})", "expected_revision": 2}).status_code == 422
    )
    bad = {"operation": "find", "collection": "learners", "filter": {"$where": "return true"}}
    assert client.post(root + "/query", json={"query": json.dumps(bad), "expected_revision": 2}).status_code == 422


@pytest.mark.parametrize(
    "value",
    [
        {"operation": "eval", "collection": "learners"},
        {"operation": "find", "collection": "system.js"},
        {"operation": "aggregate", "collection": "learners", "pipeline": [{"$out": "other"}]},
        {"operation": "find", "collection": "learners", "filter": {"$function": {}}},
    ],
)
def test_mongodb_structured_boundary(value):
    with pytest.raises(HTTPException):
        validate_mongo(value)
