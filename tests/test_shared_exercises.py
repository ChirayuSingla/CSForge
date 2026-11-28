import copy
import json

import pytest

from backend.app.database.session import SessionLocal
from backend.app.models.entities import LearningEvidence, Problem, ProblemAttempt
from backend.app.modules.learning.engine import authored_units
from backend.app.modules.leetcode.bank import source_problems

UNIT = "chapter-networks-ip-addressing"
PROBLEM = "exercise-networks-ip-addressing-model"


@pytest.fixture
def model_judge(monkeypatch):
    from backend.app.modules.leetcode import judging

    problem = next(p for p in source_problems() if p["id"] == PROBLEM)
    outputs = {t["stdin"].strip(): t["expected"] for t in problem["data"]["tests"]}

    def execute(_language, _files, tests, _standard="default"):
        return {
            "passed": True,
            "tests": [
                {"passed": True, "stdout": json.dumps(json.loads(outputs[t["stdin"].strip()]), indent=2)} for t in tests
            ],
        }

    monkeypatch.setattr(judging, "execute", execute)


def test_one_assignment_has_one_workspace_and_reward_across_learning_practice_and_interviews(client, model_judge):
    lesson = client.get("/api/learning/units/" + UNIT).json()
    assert lesson["content"]["code_tasks"][0]["problem_id"] == PROBLEM
    assert "reference" not in lesson["content"]["code_tasks"][0]
    inline = client.post("/api/learning/units/" + UNIT + "/tasks/model/workspace", json={"language": "python"}).json()
    practice = client.post("/api/problems/" + PROBLEM + "/workspace", json={"language": "python"}).json()
    assert inline["id"] == practice["id"]
    assert len(client.get("/api/projects").json()) == 1

    first = client.post(
        "/api/learning/units/" + UNIT + "/tasks/model/run",
        json={"project_id": inline["id"], "files": inline["files"], "submit": True, "elapsed_seconds": 31},
    ).json()
    assert first["passed"] and first["xp_awarded"] == 25
    assert first["tests"][-1]["hidden"] and "stdout" not in first["tests"][-1]
    bank = client.get("/api/problems").json()
    assert next(p for p in bank if p["id"] == PROBLEM)["status"] == "solved"
    second = client.post(
        "/api/problems/" + PROBLEM + "/submit",
        json={"project_id": inline["id"], "session_id": practice["practice_session_id"]},
    ).json()
    assert second["passed"] and second["xp_awarded"] == 0

    assessment = next(u for u in authored_units() if u["id"] == UNIT)["content"]["quiz"]
    result = client.post(
        "/api/learning/units/" + UNIT + "/assess", json={"answers": [q["answer"] for q in assessment]}
    ).json()
    assert result["progress"]["completed_units"] == 1 and result["progress"]["mastered"]
    interview = client.post(
        "/api/interviews", json={"mode": "coding", "topic": "networks", "problem_id": PROBLEM, "duration_minutes": 20}
    ).json()
    assert interview["topic"] == "networks"
    timed = client.post("/api/interviews/" + interview["id"] + "/submit", json={"project_id": inline["id"]}).json()
    assert timed["passed"] and timed["xp_awarded"] == 0
    with SessionLocal() as db:
        assert db.query(ProblemAttempt).filter_by(problem_id=PROBLEM, status="passed").count() == 3
        assert db.query(LearningEvidence).filter_by(unit_id=UNIT, stage="coding").count() == 3


def test_changed_question_fixtures_require_current_revalidation_without_losing_history(client, model_judge):
    workspace = client.post("/api/problems/" + PROBLEM + "/workspace", json={"language": "python"}).json()
    assert client.post("/api/problems/" + PROBLEM + "/submit", json={"project_id": workspace["id"]}).json()["passed"]
    with SessionLocal() as db:
        problem = db.get(Problem, PROBLEM)
        changed = copy.deepcopy(problem.data)
        changed["tests"][0]["expected"] = "{}"
        problem.data = changed
        db.commit()
    listed = next(p for p in client.get("/api/problems").json() if p["id"] == PROBLEM)
    assert listed["status"] == "needs_revision" and listed["attempts"] == 1
    assert "problem_id" not in client.get("/api/learning/units/" + UNIT).json()["content"]["code_tasks"][0]
    assert client.get("/api/problems/" + PROBLEM).json()["attempts"][0]["status"] == "passed"


def test_company_context_uses_the_canonical_question_and_preserves_general_knowledge(client, model_judge):
    client.put("/api/companies/google", json={"name": "Google", "priorities": ["networks-ip-addressing"]})
    company = next(c for c in client.get("/api/companies").json() if c["id"] == "google")
    assert company["roadmap"][0]["available"]
    assert [p["id"] for p in company["roadmap"][0]["problems"]] == [PROBLEM]
    workspace = client.post(
        "/api/problems/" + PROBLEM + "/workspace",
        json={"language": "python", "company_id": "google", "role": "Network engineer"},
    ).json()
    accepted = client.post(
        "/api/problems/" + PROBLEM + "/submit",
        json={
            "project_id": workspace["id"],
            "session_id": workspace["practice_session_id"],
            "company_id": "google",
            "role": "Network engineer",
        },
    ).json()
    assert accepted["passed"] and accepted["xp_awarded"] == 25
    general = client.get("/api/learning/units/" + UNIT).json()
    assert any(e["stage"] == "coding" and e["context"].startswith("company:google:") for e in general["evidence"])
    assert general["progress"]["scoped_completed_units"] == 0
    assert client.post("/api/problems/" + PROBLEM + "/workspace", json={"language": "c"}).status_code == 422


def test_codelab_json_sample_runs_and_comparisons_use_the_problem_output_contract(client, model_judge):
    workspace = client.post("/api/problems/" + PROBLEM + "/workspace", json={"language": "python"}).json()
    problem = client.get("/api/problems/" + PROBLEM).json()
    body = {"files": workspace["files"], "tests": problem["data"]["examples"], "checker": "json"}
    result = client.post("/api/projects/" + workspace["id"] + "/run", json=body).json()
    assert result["passed"]
    comparison = client.post(
        "/api/projects/" + workspace["id"] + "/compare",
        json={**body, "original": workspace["files"], "proposed": workspace["files"]},
    ).json()
    assert comparison["equivalent_on_tests"] and not comparison["regression_detected"]
    assert next(p for p in client.get("/api/problems").json() if p["id"] == PROBLEM)["status"] == "unsolved"
