import copy

import pytest
from sqlalchemy import select

from backend.app.database.session import SessionLocal
from backend.app.models.entities import LessonDraft, LessonUnit
from backend.app.modules.code_execution.runtimes import runtime_status
from backend.app.modules.learning.engine import authored_units, digest, seed_learning, store_unit


@pytest.mark.parametrize("subject,count", [("os", 16), ("networks", 16), ("dbms", 19), ("ml", 16)])
def test_every_completed_subject_topic_has_a_published_substantive_chapter(client, subject, count):
    catalog = client.get("/api/learning/catalog").json()
    topics = [t for t in catalog["topics"] if t["subject_id"] == subject]
    assert len(topics) == count
    for topic in topics:
        assert topic["deep_lessons"] >= 1
        detail = client.get("/api/learning/topics/" + topic["id"]).json()
        unit = next(u for u in detail["units"] if u["schema_version"] == 2)
        lesson = client.get("/api/learning/units/" + unit["id"]).json()
        assert lesson["publication_state"] == "published"
        assert lesson["publication"]["human_reviewed"] is False
        assert len({s["body"] for s in lesson["content"]["sections"]}) == 9
        assert lesson["content"]["examples"] and detail["embedded_practice"]
        assert all("reference" not in t for t in lesson["content"]["code_tasks"])


def test_model_assessments_use_authored_counterexamples_and_distinct_boundary_questions():
    banned = (
        "The entire input is processed in zero operations.",
        "A complexity label removes the need to count input-dependent work.",
        "The input schema alone guarantees the intended result.",
    )
    for unit in authored_units():
        if not unit["id"].startswith("chapter-"):
            continue
        quiz = unit["content"]["quiz"]
        assert len(quiz) == len({q["prompt"] for q in quiz}) == 5
        assert all(len(set(q["choices"])) >= 2 for q in quiz)
        assert all(choice not in banned for q in quiz for choice in q["choices"])
        assert not quiz[-1]["prompt"].startswith("Which claim would cause a reasoning error")


def test_numerical_example_uses_its_declared_checker_without_awarding_evidence(client):
    if not next(r for r in runtime_status()["languages"] if r["id"] == "python")["available"]:
        pytest.skip("Python Docker runtime unavailable; numerical example acceptance requires its actual runtime")
    path = "/api/learning/units/chapter-ml-model-evaluation"
    before = client.get(path).json()
    assert before["content"]["implementations"][0]["checker"] == "json"
    result = client.post(path + "/examples/run", json={"index": 0}).json()
    assert result["passed"], result
    # 0.21749999999999997 is an ordinary float representation of expected 0.2175.
    assert result["tests"][0]["passed"]
    after = client.get(path).json()
    assert after["evidence"] == before["evidence"] == []
    assert after["progress"] == before["progress"]


def test_missing_failed_or_stale_certificate_never_publishes(client, monkeypatch):
    from backend.app.modules.learning import publication

    item = copy.deepcopy(authored_units()[-1])
    item["id"] = "review-test-candidate"
    for certificate in (
        {},
        {"content_hash": "stale", "passed": True},
        {"content_hash": digest(item["content"]), "passed": False},
    ):
        monkeypatch.setattr(publication, "manifest", lambda: {"units": {item["id"]: certificate}})
        with SessionLocal() as db:
            assert store_unit(db, item) is None
            db.commit()
            assert db.get(LessonUnit, item["id"]) is None
            draft = db.get(LessonDraft, item["id"] + ":" + digest(item["content"]))
            assert draft and draft.state == "generated"
        assert client.get("/api/learning/units/" + item["id"]).status_code == 404


def test_existing_unpublished_rows_are_inaccessible_everywhere(client):
    with SessionLocal() as db:
        db.get(LessonUnit, "arrays-invariants").publication_state = "generated"
        db.commit()
    base = "/api/learning/units/arrays-invariants"
    assert client.get(base).status_code == 404
    assert (
        client.post(
            base + "/evidence",
            json={"stage": "concept", "reflection": "This unpublished content should never record learning evidence."},
        ).status_code
        == 404
    )
    assert client.post(base + "/assess", json={"answers": [0] * 5}).status_code == 404
    assert client.post(base + "/examples/run", json={"index": 0}).status_code == 404
    assert client.post(base + "/tasks/prefix-maxima/workspace", json={"language": "python"}).status_code == 404
    assert client.get(base + "/tasks/prefix-maxima/solution").status_code == 404
    topic = client.get("/api/learning/topics/arrays").json()
    assert all(u["id"] != "arrays-invariants" for u in topic["units"])
    assert topic["progress"]["deep_units"] == 0


def test_repeated_seed_preserves_publication_and_personal_progress(client):
    source = next(u for u in authored_units() if u["id"] == "chapter-processes")
    client.post(
        "/api/learning/units/chapter-processes/assess",
        json={"answers": [q["answer"] for q in source["content"]["quiz"]]},
    )
    before = client.get("/api/learning/units/chapter-processes").json()
    with SessionLocal() as db:
        seed_learning(db)
        seed_learning(db)
        assert len(db.scalars(select(LessonDraft).where(LessonDraft.unit_id == "chapter-processes")).all()) == 1
    after = client.get("/api/learning/units/chapter-processes").json()
    assert before["revision"] == after["revision"] == 1
    assert before["evidence"] == after["evidence"]
    assert before["published_at"] == after["published_at"]
    assert after["progress"]["assessment_score"] == 100


def test_v2_backup_upgrades_publication_without_losing_notes(client):
    client.put("/api/notes/publication-upgrade", json={"title": "Preserve", "content": "My original study notes."})
    backup = client.get("/api/backup").json()
    backup["version"] = 2
    backup["tables"].pop("lesson_drafts")
    for unit in backup["tables"]["lesson_units"]:
        for key in ("publication_state", "publication", "published_at"):
            unit.pop(key)
    assert client.post("/api/backup/restore", json=backup).status_code == 200
    assert client.get("/api/notes").json()[0]["title"] == "Preserve"
    assert client.get("/api/learning/units/chapter-processes").status_code == 200


def test_shared_problem_semantics_reach_company_and_practice(client):
    company = next(c for c in client.get("/api/companies").json() if c["id"] == "google")
    roadmap = {t["id"]: t for t in company["roadmap"]}
    problems = client.get("/api/problems").json()
    for identity, topic in roadmap.items():
        assert {p["id"] for p in topic["problems"]} == {p["id"] for p in problems if identity in p["topics"]}


def test_backup_cannot_relabel_unreviewed_content_as_published(client):
    backup = client.get("/api/backup").json()
    unit = next(u for u in backup["tables"]["lesson_units"] if u["id"] == "chapter-processes")
    unit["content"]["summary"] += " This change has not been reviewed."
    assert client.post("/api/backup/validate", json=backup).status_code == 422
    assert client.post("/api/backup/restore", json=backup).status_code == 422
    assert (
        client.get("/api/learning/units/chapter-processes").json()["content"]["summary"] != unit["content"]["summary"]
    )


def test_database_exercises_cannot_record_evidence_for_an_unpublished_lesson(client):
    with SessionLocal() as db:
        db.get(LessonUnit, "sql-relations").publication_state = "generated"
        db.commit()
    workspace = client.post("/api/databases/workspaces", json={"kind": "sql", "name": "Publication boundary"}).json()
    response = client.post(
        "/api/databases/workspaces/" + workspace["id"] + "/query",
        json={
            "query": "SELECT name,track FROM learners ORDER BY id",
            "exercise_id": "sql-select",
            "unit_id": "sql-relations",
            "expected_revision": 0,
        },
    )
    assert response.status_code == 404
