"""Versioned content, coverage and evidence shared by every learning entry point."""

import hashlib
import json
from collections import Counter

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.dialects.sqlite import insert

from ...models.entities import (
    Company,
    ContentRevision,
    CourseModule,
    LearningEvidence,
    LearningReward,
    LessonAttempt,
    LessonDraft,
    LessonUnit,
    Problem,
    ProblemTopic,
    Subject,
    Topic,
    TopicPlacement,
    now,
)
from ...schemas.learning import LearningContext, LessonContent
from ...services.common import all_rows, uid
from ...services.practice import practice_progress
from .curriculum import curriculum
from .publication import publish_metadata, published, stage


def digest(content):
    return hashlib.sha256(json.dumps(content, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def context_key(db, context: LearningContext):
    if not context.company_id:
        return "general"
    if not db.get(Company, context.company_id):
        raise HTTPException(404, "Target company not found")
    return (
        "company:"
        + context.company_id
        + ":"
        + hashlib.sha256(context.role.strip().casefold().encode()).hexdigest()[:16]
    )


def award(db, key, xp):
    result = db.execute(
        insert(LearningReward).values(key=key, xp=xp, created_at=now()).on_conflict_do_nothing(index_elements=["key"])
    )
    return xp if result.rowcount else 0


def authored_units():
    from .complexity_content import lessons

    result = lessons()
    from .complexity_extensions import extension_lessons

    result.extend(extension_lessons())
    from .complexity_languages import enhance

    enhance(result)
    from .complexity_overview import lesson as complexity_overview

    result.append(complexity_overview())
    # Additional authored packs register here without changing the renderer.
    from .language_content import language_lessons
    from .systems_content import systems_lessons

    result.extend(language_lessons())
    result.extend(systems_lessons())
    from .foundations_content import foundations_lessons

    result.extend(foundations_lessons())
    from .book_os import lessons as os_lessons

    result.extend(os_lessons())
    from .book_networks import lessons as network_lessons

    result.extend(network_lessons())
    from .book_dbms import lessons as dbms_lessons

    result.extend(dbms_lessons())
    from .book_ml import lessons as ml_lessons

    result.extend(ml_lessons())
    from .dsa_foundations_content import lessons as dsa_foundation_lessons

    result.extend(dsa_foundation_lessons())
    from .strings_content import lessons as string_lessons

    result.extend(string_lessons())
    from .frequency_content import lessons as frequency_lessons

    result.extend(frequency_lessons())
    from .prefix_content import lesson as prefix_lesson

    result.append(prefix_lesson())
    from .linear_content import lessons as linear_lessons

    result.extend(linear_lessons())
    from .deque_content import lesson as deque_lesson

    result.append(deque_lesson())
    # Legacy task references are explicit and run through the same review gate.
    for item in result:
        content = item["content"]
        for task in content["code_tasks"]:
            if not task.get("reference"):
                task["reference"] = {
                    code["language"]: code["code"]
                    for code in content["implementations"]
                    if code["language"] in task["starter"]
                }
                if item["id"] == "complexity-notations":
                    task["reference"] = {"python": "n=int(input())\nprint(n*n+3*n+7)\n"}
    return result


def store_unit(db, item, managed=True):
    content = LessonContent.model_validate(item["content"]).model_dump()
    row = db.get(LessonUnit, item["id"])
    content_hash = digest(content)
    candidate, certificate = stage(db, {**item, "content": content}, content_hash)
    if any(not db.get(Problem, identity) for identity in content["practice"]):
        certificate = None
    if not certificate:
        # A failed or not-yet-reviewed candidate never replaces a live revision.
        return row
    if row:
        if not row.managed:
            return row
        if row.content_hash == content_hash:
            publish_metadata(row, certificate)
            candidate.state = "published"
            return row
        db.add(ContentRevision(id=uid(), unit_id=row.id, revision=row.revision, content=row.content))
        row.content = content
        row.content_hash = content_hash
        row.revision += 1
        row.updated_at = now()
        row.title = item["title"]
        row.tier = item["tier"]
    else:
        row = LessonUnit(
            id=item["id"],
            topic_id=item["topic_id"],
            title=item["title"],
            tier=item["tier"],
            position=item.get("position", 0),
            managed=managed,
            content_hash=content_hash,
            content=content,
        )
        db.add(row)
    publish_metadata(row, certificate)
    candidate.state = "published"
    return row


def seed_learning(db, commit=True):
    catalog = curriculum()
    for position, (identity, title, description) in enumerate(catalog["subjects"]):
        if not db.get(Subject, identity):
            db.add(Subject(id=identity, title=title, description=description, position=position))
    db.flush()
    for item in catalog["modules"]:
        existing = db.get(CourseModule, item["id"])
        if existing:
            for key, value in item.items():
                setattr(existing, key, value)
        else:
            db.add(CourseModule(**item))
    db.flush()
    for position, item in enumerate(catalog["topics"]):
        topic = db.get(Topic, item["id"])
        if not topic:
            topic = Topic(
                id=item["id"],
                subject_id=item["subject_id"],
                title=item["title"],
                level=item["tier"],
                position=position,
                content={"status": "planned"},
            )
            db.add(topic)
        db.merge(
            TopicPlacement(
                topic_id=item["id"],
                module_id=item["module_id"],
                prerequisites=item["prerequisites"],
                subtopics=item["subtopics"],
                objectives=item["objectives"],
                position=item["position"],
            )
        )
    db.flush()
    # Preserve legacy lessons exactly, with stable IDs and existing assessments.
    for topic in all_rows(db, Topic):
        identity = "intro-" + topic.id
        if topic.content.get("status") == "available" and not db.get(LessonUnit, identity):
            db.add(
                LessonUnit(
                    id=identity,
                    topic_id=topic.id,
                    title=topic.title + " · original introduction",
                    tier="beginner",
                    position=0,
                    managed=False,
                    publication_state="published",
                    publication={
                        "reviewer": "Legacy introduction compatibility validation",
                        "human_reviewed": False,
                        "depth": "introduction",
                    },
                    published_at=now(),
                    content_hash=digest(topic.content),
                    content={
                        **topic.content,
                        "schema_version": 1,
                        "provenance": "Preserved v0.1 introduction; depth upgrade pending.",
                    },
                )
            )
        elif topic.content.get("status") == "available":
            legacy = db.get(LessonUnit, identity)
            if legacy and legacy.content.get("schema_version") == 1:
                legacy.publication_state = "published"
                legacy.publication = {
                    "reviewer": "Legacy introduction compatibility validation",
                    "human_reviewed": False,
                    "depth": "introduction",
                }
                legacy.published_at = legacy.published_at or now()
    for position, item in enumerate(authored_units()):
        if not db.get(Topic, item["topic_id"]):
            raise ValueError("Unknown authored topic " + item["topic_id"])
        store_unit(db, {**item, "position": position + 1})
    db.flush()
    # Actual semantic mappings, not invented company associations.
    for problem in all_rows(db, Problem):
        topics = [problem.topic, *problem.data.get("additional_topics", [])]
        for topic_id in dict.fromkeys(topics):
            if db.get(Topic, topic_id):
                identity = problem.id + ":" + topic_id
                if not db.get(ProblemTopic, identity):
                    db.add(
                        ProblemTopic(
                            id=identity,
                            problem_id=problem.id,
                            topic_id=topic_id,
                            exercise_type=problem.data.get("exercise_type", "write"),
                        )
                    )
    if commit:
        db.commit()


def public_content(content):
    # Copy and redact every answer, private testcase and reference solution.
    data = json.loads(json.dumps(content))
    data["quiz"] = [{k: v for k, v in q.items() if k not in {"answer", "explanation"}} for q in data.get("quiz", [])]
    for task in data.get("code_tasks", []):
        task.pop("reference", None)
        if task.get("checker") == "json":
            task["comparison_note"] = (
                "JSON whitespace and object-key order are ignored. Integer results match exactly; expected floating results use 1e-9 relative and absolute tolerance."
            )
        task["test_count"] = len(task["tests"])
        task["tests"] = [test for test in task["tests"] if not test.get("hidden")]
    return data


def topic_progress(db, topic_id, scope="general"):
    units = db.scalars(select(LessonUnit).where(LessonUnit.topic_id == topic_id)).all()
    evidence = db.scalars(select(LearningEvidence).where(LearningEvidence.topic_id == topic_id)).all()
    scoped = [e for e in evidence if e.context == scope]
    deep = [unit for unit in units if published(unit) and unit.content.get("schema_version") == 2]
    scores = db.scalars(
        select(LessonAttempt.score)
        .where(LessonAttempt.topic_id == topic_id)
        .order_by(LessonAttempt.created_at.desc(), LessonAttempt.id.desc())
        .limit(3)
    ).all()
    linked = select(ProblemTopic.problem_id).where(ProblemTopic.topic_id == topic_id)
    problems = db.scalars(select(Problem).where(Problem.id.in_(linked))).all()
    progress = practice_progress(db, {p.id: p for p in problems})
    solved = {identity for identity, row in progress.items() if row.last_solved}
    counts = {
        difficulty: sum(p.difficulty == difficulty for p in problems) for difficulty in ("Easy", "Medium", "Hard")
    }
    solved_counts = {
        difficulty: sum(p.difficulty == difficulty and p.id in solved for p in problems) for difficulty in counts
    }
    topic = db.get(Topic, topic_id)
    practice_ready = all(n >= 5 for n in counts.values()) if topic.subject_id == "dsa" else True

    # Every deep unit must have its own passed assessment and verified coding/database evidence.
    def completed_in(rows):
        completed = []
        for unit in deep:
            current = [
                e
                for e in rows
                if e.unit_id == unit.id and e.data.get("unit_revision") == unit.revision and e.data.get("verified")
            ]
            assessments = sorted((e for e in current if e.stage == "assessment"), key=lambda e: e.created_at)
            assessment = bool(assessments) and assessments[-1].data.get("score", 0) >= 80
            coding = {e.data.get("task_id") for e in current if e.stage == "coding" and e.data.get("passed")}
            database = {e.data.get("exercise_id") for e in current if e.stage == "database" and e.data.get("passed")}
            if (
                assessment
                and {t["id"] for t in unit.content.get("code_tasks", [])} <= coding
                and set(unit.content.get("database_exercises", [])) <= database
            ):
                completed.append(unit.id)
        return completed

    complete_units = completed_in(evidence)
    scoped_complete = completed_in(scoped)
    mastered = bool(deep) and len(complete_units) == len(deep) and practice_ready
    if topic.subject_id == "dsa":
        mastered = mastered and all(n >= 5 for n in solved_counts.values())
    return {
        "assessment_score": round(sum(scores) / len(scores), 1) if scores else None,
        "mastered": mastered,
        "deep_units": len(deep),
        "completed_units": len(complete_units),
        "completed_unit_ids": complete_units,
        "scoped_completed_units": len(scoped_complete),
        "practice_counts": counts,
        "solved_counts": solved_counts,
        "practice_requirement_met": practice_ready,
        "scope": scope,
        "scoped_stage_count": len({(e.unit_id, e.stage) for e in scoped}),
        "scoped_verified_count": sum(bool(e.data.get("verified")) for e in scoped),
        "evidence_count": len(evidence),
        "gaps": (["Detailed validated lesson required."] if not deep else [])
        + (
            [
                f"{difficulty}: {max(0, 5 - count)} more distinct problems required."
                for difficulty, count in counts.items()
                if count < 5
            ]
            if topic.subject_id == "dsa"
            else []
        ),
    }


def coverage_report(db):
    topics = all_rows(db, Topic)
    units = [u for u in all_rows(db, LessonUnit) if published(u)]
    drafts = all_rows(db, LessonDraft)
    problems = {p.id: p for p in all_rows(db, Problem)}
    mapping = {}
    for link in all_rows(db, ProblemTopic):
        mapping.setdefault(link.topic_id, []).append(problems[link.problem_id])
    rows = []
    for topic in topics:
        linked = mapping.get(topic.id, [])
        counts = Counter(p.difficulty for p in linked)
        deep = [u for u in units if u.topic_id == topic.id and u.content.get("schema_version") == 2]
        rows.append(
            {
                "id": topic.id,
                "title": topic.title,
                "subject_id": topic.subject_id,
                "deep_lessons": len(deep),
                "publication_status": "published"
                if deep
                else "generated"
                if any(d.topic_id == topic.id for d in drafts)
                else "missing",
                "unpublished_candidates": sum(d.topic_id == topic.id and d.state != "published" for d in drafts),
                "introductory_lessons": sum(
                    u.topic_id == topic.id and u.content.get("schema_version") != 2 for u in units
                ),
                "practice": {d: counts[d] for d in ("Easy", "Medium", "Hard")},
                "content_ready": bool(deep)
                and (topic.subject_id != "dsa" or all(counts[d] >= 5 for d in ("Easy", "Medium", "Hard"))),
                "practice_ready": all(counts[d] >= 5 for d in ("Easy", "Medium", "Hard"))
                if topic.subject_id == "dsa"
                else None,
            }
        )
    return {
        "subjects": len(all_rows(db, Subject)),
        "modules": len(all_rows(db, CourseModule)),
        "topics": len(topics),
        "deep_lessons": sum(u.content.get("schema_version") == 2 for u in units),
        "preserved_introductions": sum(u.content.get("schema_version") != 2 for u in units),
        "distinct_problems": len(problems),
        "generated_candidates": len(drafts),
        "reviewed_candidates": sum(d.state in {"reviewed", "published"} for d in drafts),
        "unpublished_candidates": sum(d.state != "published" for d in drafts),
        "dsa_topics_meeting_practice_minimum": sum(r["subject_id"] == "dsa" and r["practice_ready"] for r in rows),
        "rows": rows,
        "policy": "An outline is not a completed course. A DSA topic requires a validated deep lesson and at least five genuinely distinct problems at each difficulty before it is content-ready for full mastery.",
    }
