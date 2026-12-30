import copy
from collections import Counter

import pytest
from pydantic import ValidationError
from sqlalchemy import select

from backend.app.database.session import SessionLocal
from backend.app.models.entities import ContentRevision, LearningEvidence, LessonDraft, LessonUnit
from backend.app.modules.learning.engine import authored_units, store_unit
from backend.app.schemas.learning import LessonContent


def test_curriculum_has_all_subjects_tiers_and_independent_access(client):
    catalog = client.get("/api/learning/catalog").json()
    subjects = {s["id"] for s in catalog["subjects"]}
    assert {
        "dsa",
        "ml",
        "ai",
        "data-science",
        "compilers",
        "os",
        "dbms",
        "networks",
        "oop",
        "architecture",
        "cloud",
        "software",
        "security",
    } <= subjects
    assert len(subjects) == 18
    for subject in subjects:
        assert {m["tier"] for m in catalog["modules"] if m["subject_id"] == subject} == {
            "beginner",
            "intermediate",
            "advanced",
            "expert",
        }
    topic = client.get("/api/learning/topics/arrays").json()
    assert topic["progress"]["mastered"] is False
    assert all(n >= 5 for n in topic["progress"]["practice_counts"].values())
    assert all(t["id"] for t in catalog["topics"])
    assert client.get("/api/learning/topics/roadmap-tries").status_code == 200
    # Merely opening curriculum and units has no evidence or rewards.
    assert client.get("/api/learning/units/arrays-invariants").status_code == 200
    assert client.get("/api/dashboard").json()["xp"] == 0
    with SessionLocal() as db:
        assert not db.scalars(select(LearningEvidence)).all()


def test_real_array_pack_coverage_and_originality(client):
    topics = client.get("/api/learning/topics/arrays").json()
    assert all(n >= 5 for n in Counter(p["difficulty"] for p in topics["practice"]).values())
    problems = client.get("/api/problems").json()
    pack = [p for p in problems if p["topic"] == "arrays"]
    assert len({p["title"] for p in pack}) == len(pack) >= 15
    assert len({p["data"]["description"] for p in pack}) == len(pack)
    assert len({p["pattern"] for p in pack}) >= 10
    report = client.get("/api/learning/coverage").json()
    ready = {
        row["id"]
        for row in report["rows"]
        if row["subject_id"] == "dsa" and all(row["practice"][level] >= 5 for level in ("Easy", "Medium", "Hard"))
    }
    assert "arrays" in ready
    assert report["dsa_topics_meeting_practice_minimum"] == len(ready)
    missing = next(r for r in report["rows"] if r["id"] == "bfs")
    assert not missing["practice_ready"] and not missing["content_ready"]


def test_public_content_hides_answers_and_private_cases(client):
    row = client.get("/api/learning/units/arrays-invariants").json()
    assert all("answer" not in q and "explanation" not in q for q in row["content"]["quiz"])
    task = row["content"]["code_tasks"][0]
    assert task["test_count"] == 5 and len(task["tests"]) == 2
    assert all(not t["hidden"] for t in task["tests"])


def test_schema_rejects_missing_dimensions_duplicates_and_nonexecutables():
    content = authored_units()[0]["content"]
    for change in ("missing", "duplicate", "answer", "python", "exercise", "empty-trace", "bad-case"):
        value = copy.deepcopy(content)
        if change == "missing":
            value["sections"].pop()
        if change == "duplicate":
            value["sections"].append(value["sections"][0])
        if change == "answer":
            value["quiz"][0]["answer"] = 999
        if change == "python":
            value["implementations"][0]["code"] = "this is not python syntax ("
        if change == "exercise":
            value["code_tasks"] = []
        if change == "empty-trace":
            value["simulation"] = {"kind": "trace", "cells": [], "steps": []}
        if change == "bad-case":
            del value["code_tasks"][0]["tests"][0]["expected"]
        with pytest.raises((ValidationError, SyntaxError)):
            LessonContent.model_validate(value)


def test_unit_assessment_context_deduplicates_rewards_and_preserves_general_record(client):
    unit = next(u for u in authored_units() if u["id"] == "arrays-invariants")
    answers = [q["answer"] for q in unit["content"]["quiz"]]
    a = client.post(
        "/api/learning/units/arrays-invariants/assess", json={"answers": answers, "elapsed_seconds": 40}
    ).json()
    assert a["score"] == 100 and a["xp_awarded"] == 40
    scoped = client.post(
        "/api/learning/units/arrays-invariants/assess",
        json={"answers": answers, "company_id": "google", "role": "Backend engineer", "elapsed_seconds": 60},
    ).json()
    assert scoped["score"] == 100 and scoped["xp_awarded"] == 0
    assert scoped["progress"]["scoped_stage_count"] == 1 and not scoped["progress"]["mastered"]
    unrelated = client.get("/api/learning/units/arrays-invariants?company_id=google&role=Data%20engineer").json()
    assert unrelated["progress"]["assessment_score"] == 100
    assert unrelated["progress"]["scoped_stage_count"] == 0
    assert client.post("/api/learning/units/arrays-invariants/assess", json={"answers": [99] * 5}).status_code == 422
    assert client.get("/api/learning/units/arrays-invariants?company_id=does-not-exist").status_code == 404


def test_reflection_is_not_verified_practice(client):
    response = client.post(
        "/api/learning/units/arrays-invariants/evidence",
        json={"stage": "concept", "reflection": "I checked that an empty array has no valid first element."},
    )
    assert response.status_code == 200 and response.json()["xp_awarded"] == 0
    assert not response.json()["progress"]["mastered"]
    assert (
        client.post(
            "/api/learning/units/arrays-invariants/evidence",
            json={"stage": "coding", "reflection": "I claim my code passed without running the judge."},
        ).status_code
        == 422
    )


def test_content_upgrade_archives_previous_version_and_preserves_attempts(client, monkeypatch):
    from backend.app.modules.learning import publication
    from backend.app.modules.learning.engine import digest

    item = next(u for u in authored_units() if u["id"] == "arrays-invariants")
    with SessionLocal() as db:
        row = db.get(LessonUnit, item["id"])
        old = copy.deepcopy(row.content)
        changed = copy.deepcopy(item)
        changed["content"]["summary"] += " This revision clarifies the empty-sequence boundary."
        # An unreviewed edit is staged but cannot overwrite the published lesson.
        assert store_unit(db, changed).revision == 1
        db.commit()
        assert row.content == old
        candidate = db.get(LessonDraft, row.id + ":" + digest(changed["content"]))
        assert candidate.state == "generated"
        certificate = {**publication.manifest()["units"][row.id], "content_hash": digest(changed["content"])}
        monkeypatch.setattr(publication, "manifest", lambda: {"units": {row.id: certificate}})
        updated = store_unit(db, changed)
        db.commit()
        assert updated.revision == 2
        history = db.scalars(select(ContentRevision).where(ContentRevision.unit_id == row.id)).all()
        assert len(history) == 1 and history[0].content == old
        store_unit(db, changed)
        db.commit()
        assert row.revision == 2
        assert db.get(LessonUnit, "intro-arrays").managed is False


def test_embedded_run_samples_and_submit_record_different_evidence(client, monkeypatch):
    from backend.app.api import learning_engine

    def fake_execute(_language, _files, cases):
        return {
            "passed": True,
            "tests": [
                {"passed": True, "stdout": c["expected"], "stdin": c["stdin"], "expected": c["expected"]} for c in cases
            ],
        }

    monkeypatch.setattr(learning_engine, "execute", fake_execute)
    workspace = client.post(
        "/api/learning/units/arrays-invariants/tasks/prefix-maxima/workspace", json={"language": "python"}
    ).json()
    body = {"project_id": workspace["id"], "files": [{"path": "main.py", "content": "print(1)"}]}
    samples = client.post("/api/learning/units/arrays-invariants/tasks/prefix-maxima/run", json=body).json()
    assert not samples["graded"] and samples["xp_awarded"] == 0 and len(samples["tests"]) == 2
    submit = client.post(
        "/api/learning/units/arrays-invariants/tasks/prefix-maxima/run",
        json={**body, "submit": True, "elapsed_seconds": 37},
    ).json()
    assert submit["graded"] and submit["xp_awarded"] == 25 and len(submit["tests"]) == 5
    assert all("stdout" not in t and "stdin" not in t for t in submit["tests"][2:])
    again = client.post(
        "/api/learning/units/arrays-invariants/tasks/prefix-maxima/run", json={**body, "submit": True}
    ).json()
    assert again["xp_awarded"] == 0
    assert not client.get("/api/learning/topics/arrays").json()["progress"]["mastered"]
    assert client.get(f"/api/projects/{workspace['id']}").json()["files"][0]["content"] == "print(1)"
    unit = next(u for u in authored_units() if u["id"] == "arrays-invariants")
    answers = [q["answer"] for q in unit["content"]["quiz"]]
    response = client.post("/api/learning/units/arrays-invariants/assess", json={"answers": answers}).json()
    assert response["progress"]["completed_units"] == 1 and not response["progress"]["mastered"]
    wrong = [(q["answer"] + 1) % len(q["choices"]) for q in unit["content"]["quiz"]]
    response = client.post("/api/learning/units/arrays-invariants/assess", json={"answers": wrong}).json()
    assert response["progress"]["completed_units"] == 0


def test_backup_v1_upgrades_without_losing_personal_records(client):
    from backend.app.services.backup import NEW_TABLES

    client.put("/api/notes/preserved", json={"title": "Keep me", "content": "Personal work predating the upgrade."})
    backup = client.get("/api/backup").json()
    assert backup["version"] == 3
    legacy = {
        "format": "csforge",
        "version": 1,
        "tables": {k: v for k, v in backup["tables"].items() if k not in NEW_TABLES},
    }
    assert client.post("/api/backup/restore", json=legacy).status_code == 200
    assert client.get("/api/notes").json()[0]["title"] == "Keep me"
    assert client.get("/api/learning/catalog").json()["coverage"]["modules"] == 80
    corrupt = copy.deepcopy(client.get("/api/backup").json())
    corrupt["tables"]["lesson_units"][0]["content"]["schema_version"] = 999
    assert client.post("/api/backup/restore", json=corrupt).status_code == 422
    assert client.get("/api/notes").json()[0]["title"] == "Keep me"


def test_practice_sessions_track_role_hints_duration_and_shared_reward(client, monkeypatch):
    from datetime import datetime, timedelta, timezone

    from backend.app.api import practice
    from backend.app.models.entities import PracticeSession

    def fake_execute(_language, _files, cases):
        return {"passed": True, "tests": [{"passed": True, "stdout": c["expected"]} for c in cases]}

    monkeypatch.setattr(practice, "execute", fake_execute)
    scope = {"company_id": "google", "role": "Backend engineer"}
    workspace = client.post("/api/problems/array-total/workspace", json={"language": "python", **scope}).json()
    session_id = workspace["practice_session_id"]
    with SessionLocal() as db:
        db.get(PracticeSession, session_id).started_at = (
            datetime.now(timezone.utc) - timedelta(seconds=32)
        ).isoformat()
        db.commit()
    assert client.post("/api/problems/array-total/hint", json={"level": 2, "session_id": session_id}).status_code == 200
    wrong = client.post(
        "/api/problems/array-total/submit", json={"project_id": workspace["id"], "session_id": session_id}
    )
    assert wrong.status_code == 422
    result = client.post(
        "/api/problems/array-total/submit", json={"project_id": workspace["id"], "session_id": session_id, **scope}
    ).json()
    assert result["xp_awarded"] == 60 and result["hints_used"] == 2 and result["duration_seconds"] >= 32
    repeat = client.post(
        "/api/problems/array-total/submit", json={"project_id": workspace["id"], "session_id": session_id, **scope}
    ).json()
    assert repeat["xp_awarded"] == 0
    assert (
        client.get("/api/learning/topics/arrays?company_id=google&role=Backend%20engineer").json()["progress"][
            "scoped_verified_count"
        ]
        >= 1
    )


def test_exercise_workspace_is_idempotent_under_concurrent_requests_and_rename(client):
    from concurrent.futures import ThreadPoolExecutor

    path = "/api/learning/units/arrays-invariants/tasks/prefix-maxima/workspace"
    with ThreadPoolExecutor(max_workers=2) as pool:
        requests = list(pool.map(lambda _: client.post(path, json={"language": "python"}), range(2)))
    assert all(r.status_code == 200 for r in requests)
    first, second = [r.json() for r in requests]
    assert first["id"] == second["id"] and len(first["files"]) == 1
    assert len(client.get("/api/projects").json()) == 1
    client.put(
        "/api/projects/" + first["id"],
        json={"name": "My renamed lesson experiment", "files": [{"path": "main.py", "content": "print(123)"}]},
    )
    reopened = client.post(path, json={"language": "python"}).json()
    assert reopened["id"] == first["id"] and reopened["files"][0]["content"] == "print(123)"
