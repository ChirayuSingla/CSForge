import copy
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from backend.app.database.session import SessionLocal
from backend.app.main import app
from backend.app.models.entities import Interview
from backend.app.modules.learning.content import LESSONS


def test_zero_dashboard_goals_planner_and_restart(client):
    initial = client.get("/api/dashboard").json()
    assert initial["xp"] == initial["solved"] == initial["streak"] == 0
    settings = client.get("/api/settings").json()
    settings.update(name="Persistence check", daily_xp_goal=120)
    assert client.put("/api/settings", json=settings).status_code == 200
    task = client.post("/api/planner", json={"title": "Study BFS", "date": initial["today"], "minutes": 25}).json()
    assert client.patch(f"/api/planner/{task['id']}", json={"completed": True}).json()["completed"]
    with TestClient(app) as restarted:
        assert restarted.get("/api/settings").json()["name"] == "Persistence check"
        assert restarted.get("/api/dashboard").json()["planner"][0]["completed"]
        assert restarted.get("/api/dashboard").json()["xp"] == 0  # A planner check is not learning evidence.


def test_assessment_grading_xp_revision_and_no_answer_leak(client):
    lesson = client.get("/api/academy/big-o").json()
    assert all("answer" not in q and "explanation" not in q for q in lesson["content"]["quiz"])
    answers = [q["answer"] for q in LESSONS[0]["content"]["quiz"]]
    first = client.post("/api/academy/big-o/assess", json={"answers": answers}).json()
    assert first["score"] == 100 and first["xp_awarded"] == 40
    second = client.post("/api/academy/big-o/assess", json={"answers": answers}).json()
    assert second["xp_awarded"] == 0
    dashboard = client.get("/api/dashboard").json()
    assert dashboard["xp"] == 40 and dashboard["streak"] == 1 and dashboard["lessons_completed"] == 1
    assert client.post("/api/academy/big-o/assess", json={"answers": [99] * 5}).status_code == 422
    assert client.post("/api/academy/big-o/assess", json={"answers": [1]}).status_code == 422
    assert client.get("/api/academy/roadmap-trie-does-not-exist").status_code == 404


def test_every_live_lesson_is_assessable_and_searchable(client):
    academy = client.get("/api/academy").json()
    live = [t for t in academy["topics"] if t["available"]]
    assert len(live) == len(LESSONS)
    for lesson in LESSONS:
        assert client.get(f"/api/academy/{lesson['id']}").status_code == 200
        answers = [q["answer"] for q in lesson["content"]["quiz"]]
        response = client.post(f"/api/academy/{lesson['id']}/assess", json={"answers": answers})
        assert response.status_code == 200 and response.json()["score"] == 100
    assert any(r["title"] == "Binary search" for r in client.get("/api/search?q=binary").json())


def test_notes_bookmarks_and_roundtrip_backup(client):
    assert (
        client.put("/api/notes/note1", json={"title": "Reasoning", "content": "A persistent note"}).status_code == 200
    )
    assert client.post("/api/bookmarks", json={"kind": "problem", "reference": "array-total"}).json()["saved"]
    backup = client.get("/api/backup").json()
    assert client.post("/api/backup/validate", json=backup).json()["valid"]
    client.delete("/api/notes/note1")
    assert client.post("/api/backup/restore", json=backup).status_code == 200
    assert client.get("/api/notes").json()[0]["content"] == "A persistent note"
    corrupt = copy.deepcopy(backup)
    corrupt["tables"]["bookmarks"][0]["id"] = None
    assert client.post("/api/backup/restore", json=corrupt).status_code == 422
    assert client.get("/api/notes").json()[0]["title"] == "Reasoning"


def test_company_plan_uses_assessment_and_deduplicates_tasks(client):
    company = client.get("/api/companies").json()[0]
    assert company["readiness"] == 0
    assert company["data"]["verified_at"] is None
    assert "no verified" in company["data"]["reliability"]
    identity = company["id"]
    assert client.patch(f"/api/companies/{identity}/target", json={"targeted": True}).json()["targeted"]
    first = client.post(f"/api/companies/{identity}/plan", json={}).json()
    assert first["scheduled"] > 0
    assert client.post(f"/api/companies/{identity}/plan", json={}).json()["scheduled"] == 0


def test_guided_interview_followup_and_saved_reflection(client):
    session = client.post("/api/interviews", json={"mode": "guided", "topic": "os", "duration_minutes": 5}).json()
    identity = session["id"]
    updated = client.post(
        f"/api/interviews/{identity}/answer",
        json={"answer": "The shared counter needs a lock to protect read and write."},
    ).json()
    assert len(updated["data"]["messages"]) == 3
    finished = client.post(f"/api/interviews/{identity}/finish", json={}).json()
    assert finished["status"] == "completed"
    assert finished["data"]["feedback"]["score"] is None
    assert client.get("/api/dashboard").json()["interviews_completed"] == 1
    assert client.get("/api/dashboard").json()["xp"] == 0
    assert client.post(f"/api/interviews/{identity}/answer", json={"answer": "Later answer"}).status_code == 409


def test_expired_assessment_rejects_submission_without_running(client):
    project = client.post("/api/projects", json={"name": "Timed", "language": "python"}).json()
    session = client.post(
        "/api/interviews", json={"mode": "coding", "topic": "dsa", "duration_minutes": 5, "problem_id": "array-total"}
    ).json()
    with SessionLocal() as db:
        row = db.get(Interview, session["id"])
        row.created_at = (datetime.now(timezone.utc) - timedelta(minutes=6)).isoformat()
        db.commit()
    assert client.post(f"/api/interviews/{session['id']}/submit", json={"project_id": project["id"]}).status_code == 409


def test_ai_is_optional_and_disabled_by_default(client):
    assert not client.get("/api/ai/status").json()["enabled"]
    response = client.post("/api/interviews", json={"mode": "ai", "topic": "dsa", "duration_minutes": 5})
    assert response.status_code == 503
