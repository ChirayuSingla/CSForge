import copy
import json
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import event, update

from backend.app.database.session import SessionLocal, engine
from backend.app.main import app
from backend.app.models.entities import Company, Interview, LessonAttempt, LessonUnit, Project, Revision
from backend.app.modules.learning.content import LESSONS
from backend.app.services.analytics import dashboard


def test_search_ranks_across_categories_and_matches_literal_unicode(client):
    with SessionLocal() as db:
        db.add_all(Project(id=str(i), name=f"Binary search {i}", language="python") for i in range(30))
        db.add(Project(id="encoded&value", name="École 50%_", language="python"))
        db.add(Project(id="exact", name="Binary", language="python"))
        db.commit()
    results = client.get("/api/search", params={"q": " binary "}).json()
    assert len(results) == 25
    assert results[0]["id"] == "exact"
    assert results == client.get("/api/search?q=BINARY").json()
    assert client.get("/api/search", params={"q": "école 50%_"}).json()[0]["href"] == "/lab?project=encoded%26value"
    assert client.get("/api/search?q=%25_").json()[0]["title"] == "École 50%_"
    assert client.get("/api/search?q=a%20").json() == []


def test_company_query_budget_and_last_three_scores(client):
    with SessionLocal() as db:
        db.add_all(
            LessonAttempt(
                id=str(i), topic_id="big-o", answers=[], score=score, created_at=f"2026-01-0{i}T12:00:00+00:00"
            )
            for i, score in enumerate([0, 100, 80, 90], 1)
        )
        db.add_all(Company(id=str(i), name=str(i), data={"priorities": ["big-o", "arrays"]}) for i in range(30))
        db.commit()
    statements = []

    def capture(conn, cursor, statement, parameters, context, many):
        statements.append(statement)

    event.listen(engine, "before_cursor_execute", capture)
    try:
        companies = client.get("/api/companies").json()
    finally:
        event.remove(engine, "before_cursor_execute", capture)
    assert len(statements) == 4
    company = next(c for c in companies if c["id"] == "0")
    assert company["assessed"] == 1 and company["readiness"] == 45
    assert [t["score"] for t in company["roadmap"]] == [None, 90]
    assert client.get("/api/dashboard").json()["proficiency"][0]["attempts"] == 4


def test_reviews_follow_local_midnight_and_passing_scores(client):
    with SessionLocal() as db:
        db.add(LessonAttempt(id="pass", topic_id="big-o", answers=[], score=90))
        for topic, due in [("big-o", "18:29:59"), ("arrays", "18:30:00")]:
            db.add(Revision(topic_id=topic, due_at=f"2026-01-01T{due}+00:00", interval_days=3, last_score=90))
        db.commit()
        result = dashboard(db, at=datetime(2026, 1, 1, 16, tzinfo=timezone.utc))
        assert [r["topic_id"] for r in result["revisions"]] == ["big-o"]
        assert result["recommendations"][0]["href"] == "/practice"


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
    malformed = copy.deepcopy(backup)
    malformed["version"] = 2
    malformed["tables"].pop("lesson_drafts")
    malformed["tables"]["lesson_units"] = [None]
    assert client.post("/api/backup/restore", json=malformed).status_code == 422
    assert client.get("/api/notes").json()[0]["title"] == "Reasoning"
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
    # A generated topic before a published one must not consume today's slot.
    with SessionLocal() as db:
        db.execute(update(LessonUnit).where(LessonUnit.topic_id == "arrays").values(publication_state="generated"))
        db.commit()
    custom = client.post("/api/companies", json={"name": "Study group", "priorities": ["arrays", "big-o"]})
    assert custom.status_code == 201
    key = custom.json()["id"]
    assert client.post(f"/api/companies/{key}/plan", json={}).json()["scheduled"] == 1
    assert any(task["title"].startswith("Study group") for task in client.get("/api/dashboard").json()["planner"])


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


def test_backup_uses_compact_utf8_and_rejects_oversize_export(client):
    note = {"title": "Unicode", "content": chr(0x4E2D) * 90000}
    for index in range(19):
        assert client.put(f"/api/notes/size-{index}", json=note).status_code == 200
        if index == 11:
            snapshot = client.get("/api/backup")
            assert snapshot.status_code == 200
            assert len(snapshot.content) < 10_000_000 < len(json.dumps(snapshot.json()))
            assert (
                client.post(
                    "/api/backup/validate", content=snapshot.content, headers={"Content-Type": "application/json"}
                ).status_code
                == 200
            )
    oversized = client.get("/api/backup")
    assert oversized.status_code == 422 and "10 MB" in oversized.json()["detail"]
    assert len(client.get("/api/notes").json()) == 19


def test_export_holds_one_read_snapshot_across_tables(client):
    from backend.app.services.backup import TABLES

    observed = []

    def check_snapshot(connection, cursor, statement, params, context, many):
        if statement.startswith("SELECT"):
            observed.append(connection.connection.driver_connection.in_transaction)

    event.listen(engine, "before_cursor_execute", check_snapshot)
    try:
        assert client.get("/api/backup").status_code == 200
    finally:
        event.remove(engine, "before_cursor_execute", check_snapshot)
    assert len(observed) >= len(TABLES)
    assert all(observed)
