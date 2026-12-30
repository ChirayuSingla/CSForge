import copy

import pytest

from backend.app.modules.code_execution.runtimes import LANGUAGES
from backend.app.modules.leetcode.problems import PROBLEMS
from backend.app.schemas.projects import safe_path


@pytest.mark.parametrize("language", list(LANGUAGES))
def test_five_language_projects_persist_snapshots(client, language):
    project = client.post("/api/projects", json={"name": f"A {language} project", "language": language}).json()
    assert project["files"][0]["path"] == LANGUAGES[language]["file"]
    original = project["files"][0]["content"]
    files = [
        {"path": project["files"][0]["path"], "content": original + "\n"},
        {"path": "notes.txt", "content": "My notes"},
    ]
    assert (
        client.put(f"/api/projects/{project['id']}", json={"name": "Updated project", "files": files}).status_code
        == 200
    )
    assert len(client.get(f"/api/projects/{project['id']}").json()["files"]) == 2
    history = client.get(f"/api/projects/{project['id']}/history").json()
    assert history[0]["files"][0]["content"] == original
    assert client.delete(f"/api/projects/{project['id']}").status_code == 200
    assert client.get(f"/api/projects/{project['id']}").status_code == 404


@pytest.mark.parametrize(
    "path",
    ["../escape.py", "/root.py", "C:/x.py", "a/../b.py", "a\\..\\x.py", "x\x00.py", "a//b.py", "x.sh", "a,foo.py"],
)
def test_unsafe_paths_rejected(path):
    with pytest.raises(ValueError):
        safe_path(path)


def test_project_api_rejects_traversal_duplicate_and_oversize_files(client):
    p = client.post("/api/projects", json={"name": "Security", "language": "python"}).json()
    path = f"/api/projects/{p['id']}"
    for files in [
        [{"path": "../secret.py", "content": "x"}],
        [{"path": "Main.py", "content": ""}, {"path": "main.py", "content": ""}],
        [{"path": "main.py", "content": "x" * 300001}],
    ]:
        assert client.put(path, json={"name": "Safe", "files": files}).status_code == 422


def test_python_review_definite_potential_and_safe_edits(client):
    p = client.post("/api/projects", json={"name": "Review", "language": "python"}).json()
    files = [{"path": "main.py", "content": "import os\n\nprint(unknown_name)\neval(input())\n"}]
    response = client.post(f"/api/projects/{p['id']}/review", json={"files": files})
    assert response.status_code == 200
    r = response.json()
    assert any(f["line"] == 3 and "F821" in f["title"] for f in r["findings"])
    assert any(f["category"] == "security" and f["certainty"] == "potential" for f in r["findings"])
    assert any(f["edits"] for f in r["findings"] if "F401" in f["title"])
    assert r["complexity"]["time"] == "Undetermined"
    assert client.get(f"/api/projects/{p['id']}").json()["files"][0]["content"] != files[0]["content"]


def test_syntax_review_does_not_execute_code(client):
    p = client.post("/api/projects", json={"name": "Syntax", "language": "python"}).json()
    r = client.post(
        f"/api/projects/{p['id']}/review", json={"files": [{"path": "main.py", "content": "def broken(:\n"}]}
    ).json()
    assert r["findings"][0]["certainty"] == "definite"
    assert r["findings"][0]["line"] == 1


def test_execution_fails_closed_when_docker_missing(client, monkeypatch):
    import backend.app.modules.code_execution.runner as runner

    monkeypatch.setattr(
        runner,
        "runtime_status",
        lambda: {
            "languages": [{"id": k, "available": False, **v} for k, v in LANGUAGES.items()],
            "message": "Docker unavailable",
        },
    )
    p = client.post("/api/projects", json={"name": "Blocked", "language": "python"}).json()
    response = client.post(f"/api/projects/{p['id']}/run", json={})
    assert response.status_code == 503
    assert "Docker unavailable" in response.json()["detail"]
    assert client.get(f"/api/projects/{p['id']}/runs").json() == []


def test_problem_submission_uses_hidden_cases_and_awards_once(client, monkeypatch):
    import backend.app.api.practice as practice

    captured = []

    def fake_execute(language, files, tests):
        captured.extend(tests)
        return {
            "passed": True,
            "tests": [
                {"passed": True, "stdout": t["expected"], "expected": t["expected"], "elapsed_ms": 1} for t in tests
            ],
        }

    monkeypatch.setattr(practice, "execute", fake_execute)
    p = client.post("/api/problems/array-total/workspace", json={"language": "python"}).json()
    response = client.post("/api/problems/array-total/submit", json={"project_id": p["id"]}).json()
    assert response["xp_awarded"] == 60
    assert len(captured) == len(PROBLEMS[0]["data"]["tests"])
    assert response["tests"][2]["stdout"] == "Hidden test output withheld"
    assert client.post("/api/problems/array-total/submit", json={"project_id": p["id"]}).json()["xp_awarded"] == 0
    assert client.get("/api/problems").json()[0]["status"] == "solved"
    assert client.get("/api/dashboard").json()["solved"] == 1
    from backend.app.database.session import SessionLocal
    from backend.app.models.entities import Problem

    with SessionLocal() as db:
        problem = db.get(Problem, "array-total")
        problem.data = {**problem.data, "constraints": "Revised constraints"}
        db.commit()
    old = client.get("/api/problems").json()[0]
    assert old["status"] == "needs_revision" and old["attempts"] == 2
    dashboard = client.get("/api/dashboard").json()
    assert dashboard["solved"] == dashboard["weekly_solved"] == 0
    assert dashboard["attempted"] == 1 and dashboard["xp"] == 60
    assert client.post("/api/problems/array-total/submit", json={"project_id": p["id"]}).json()["xp_awarded"] == 0
    assert client.get("/api/dashboard").json()["weekly_solved"] == 1


def test_problem_secrets_not_exposed_and_progressive_hints(client):
    p = client.get("/api/problems/array-total").json()
    assert not {"tests", "solution", "hints"} & set(p["data"])
    assert "official_leetcode" in p["data"] and not p["data"]["official_leetcode"]
    for level in (1, 2, 3):
        assert client.post("/api/problems/array-total/hint", json={"level": level}).json()["level"] == level
    assert client.post("/api/problems/array-total/hint", json={"level": 4}).status_code == 422


def test_backup_rejects_dangling_references_and_unsafe_files(client):
    p = client.post("/api/projects", json={"name": "Backup test", "language": "python"}).json()
    backup = client.get("/api/backup").json()
    bad = copy.deepcopy(backup)
    bad["tables"]["project_files"][0]["project_id"] = "does-not-exist"
    assert client.post("/api/backup/restore", json=bad).status_code == 422
    bad = copy.deepcopy(backup)
    bad["tables"]["project_files"][0]["path"] = "../escape.py"
    assert client.post("/api/backup/restore", json=bad).status_code == 422
    assert client.get(f"/api/projects/{p['id']}").status_code == 200


def test_cross_origin_mutations_blocked(client):
    assert (
        client.post(
            "/api/projects", json={"name": "No", "language": "python"}, headers={"Origin": "https://untrusted.example"}
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/projects", json={"name": "No", "language": "python"}, headers={"X-CSForge-Client": "wrong"}
        ).status_code
        == 403
    )
    assert client.get("/api/dashboard", headers={"Host": "malicious.example"}).status_code == 400


def test_comparison_detects_output_regression_without_expected_output(client, monkeypatch):
    import backend.app.api.projects as projects

    results = iter(
        [
            {"passed": True, "tests": [{"passed": True, "stdout": "10"}]},
            {"passed": True, "tests": [{"passed": True, "stdout": "11"}]},
        ]
    )
    monkeypatch.setattr(projects, "execute", lambda *args: next(results))
    p = client.post("/api/projects", json={"name": "Compare", "language": "python"}).json()
    response = client.post(
        f"/api/projects/{p['id']}/compare",
        json={
            "original": [{"path": "main.py", "content": "print(10)"}],
            "proposed": [{"path": "main.py", "content": "print(11)"}],
        },
    )
    assert response.status_code == 200
    assert response.json()["regression_detected"]
    assert not response.json()["equivalent_on_tests"]
