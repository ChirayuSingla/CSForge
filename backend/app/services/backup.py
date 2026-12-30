"""Portable, validated JSON snapshots. Restore is a single SQLite transaction."""

import json
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import create_engine, event, insert
from sqlalchemy.exc import SQLAlchemyError

from ..database.session import Base
from ..models import entities  # noqa: F401
from ..schemas.projects import ProjectUpdate

TABLES = list(Base.metadata.sorted_tables)
NEW_TABLES = {
    "course_modules",
    "topic_placements",
    "lesson_units",
    "content_revisions",
    "learning_evidence",
    "learning_rewards",
    "problem_topics",
    "practice_sessions",
    "database_workspaces",
    "database_query_attempts",
    "lesson_drafts",
}


def normalized_tables(data):
    tables = {table.name: data["tables"].get(table.name, []) for table in TABLES}
    if data["version"] < 3:
        tables["lesson_units"] = [
            {**u, "publication_state": "generated", "publication": {}, "published_at": None}
            for u in tables["lesson_units"]
        ]
    return tables


def export_backup(db):
    # Python's sqlite3 legacy transaction mode doesn't begin a snapshot on SELECT.
    connection = db.connection()
    if not connection.connection.driver_connection.in_transaction:
        connection.exec_driver_sql("BEGIN")
    return {
        "format": "csforge",
        "version": 3,
        "tables": {t.name: [dict(r) for r in db.execute(t.select()).mappings()] for t in TABLES},
    }


def validate_backup(data):
    if (
        data.get("format") != "csforge"
        or type(data.get("version")) is not int
        or data["version"] not in (1, 2, 3)
        or not isinstance(data.get("tables"), dict)
    ):
        raise HTTPException(422, "Unsupported backup format")
    tables = data["tables"]
    expected = {t.name for t in TABLES} - (
        NEW_TABLES if data["version"] == 1 else {"lesson_drafts"} if data["version"] == 2 else set()
    )
    if set(tables) != expected:
        raise HTTPException(422, "Backup tables do not match this application version")
    try:
        if len(json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()) > 10_000_000:
            raise HTTPException(422, "Backup exceeds the 10 MB restore limit")
        for table in TABLES:
            rows = tables.get(table.name, [])
            if not isinstance(rows, list) or len(rows) > 50000:
                raise ValueError("Invalid record count")
            if data["version"] < 3 and table.name == "lesson_units":
                if any(not isinstance(unit, dict) for unit in rows):
                    raise ValueError("Invalid legacy unit")
        tables = normalized_tables(data)
        for table in TABLES:
            rows = tables[table.name]
            keys = {c.name for c in table.columns}
            for row in rows:
                if not isinstance(row, dict) or set(row) != keys:
                    raise ValueError("Invalid row columns")
                for col in table.columns:
                    value = row[col.name]
                    if value is None:
                        if not col.nullable:
                            raise ValueError("Null in a required field")
                        continue
                    expected_type = col.type.python_type
                    if expected_type in (str, int, float, bool):
                        if expected_type is float and isinstance(value, (int, float)) and not isinstance(value, bool):
                            pass
                        elif type(value) is not expected_type:
                            raise ValueError("Invalid field type")
                    if expected_type is str and len(value) > 300000:
                        raise ValueError("Text field too large")
                    if col.name.endswith("_at"):
                        datetime.fromisoformat(value)
        projects = {p["id"]: p for p in tables["projects"]}
        files = {}
        for file in tables["project_files"]:
            files.setdefault(file["project_id"], []).append(file)
        from ..modules.code_execution.runtimes import LANGUAGES

        for p in projects.values():
            if p["language"] not in LANGUAGES:
                raise ValueError("Unsupported project language")
            ProjectUpdate(name=p["name"], files=files.get(p["id"], []))
        for version in tables["code_versions"]:
            ProjectUpdate(name="snapshot", files=version["files"])
        for p in tables["preferences"]:
            if p["key"] != "general" and not p["key"].startswith("hint:"):
                raise ValueError("Unknown preference key")
            if p["key"] == "general":
                from ..api.workspace import Settings

                Settings.model_validate(p["value"])
        from ..api.companies import CompanyInput

        topic_ids = {topic["id"] for topic in tables["topics"]}
        for company in tables["companies"]:
            CompanyInput.model_validate({"name": company["name"], **company["data"]})
            if any(identity not in topic_ids for identity in company["data"]["priorities"]):
                raise ValueError("Unknown preparation topic")
        from ..modules.leetcode.bank import grading_signature

        for problem in tables["problems"]:
            if not isinstance(problem["data"], dict) or not isinstance(problem["data"].get("tests"), list):
                raise ValueError("Invalid practice data")
            if not problem["data"]["tests"] or any(
                not isinstance(case, dict) or not {"stdin", "expected"} <= case.keys()
                for case in problem["data"]["tests"]
            ):
                raise ValueError("Invalid practice tests")
            grading_signature(problem["data"])
        for attempt in tables["problem_attempts"]:
            if not isinstance(attempt["result"], dict):
                raise ValueError("Invalid practice result")
        for attempt in tables["lesson_attempts"]:
            if not 0 <= attempt["score"] <= 100:
                raise ValueError("Invalid assessment score")
        for topic in tables["topics"]:
            content = topic["content"]
            if content.get("status") == "available":
                if not 1 <= len(content["quiz"]) <= 20:
                    raise ValueError("Invalid lesson")
                for q in content["quiz"]:
                    if not 0 <= q["answer"] < len(q["choices"]):
                        raise ValueError("Invalid quiz answer")
        from ..modules.learning.engine import digest
        from ..modules.learning.publication import valid_certificate
        from ..schemas.learning import LessonContent

        for unit in tables["lesson_units"]:
            if unit["publication_state"] not in {"generated", "reviewed", "published"}:
                raise ValueError("Invalid lesson publication state")
            if unit["tier"] not in {"beginner", "intermediate", "advanced", "expert"} or unit["revision"] < 1:
                raise ValueError("Invalid lesson metadata")
            if unit["content"].get("schema_version") == 2:
                LessonContent.model_validate(unit["content"])
                if unit["content_hash"] != digest(unit["content"]):
                    raise ValueError("Lesson content hash does not match its saved revision")
                if unit["publication_state"] == "published" and not valid_certificate(
                    {**unit["publication"], "passed": True}, unit["content_hash"]
                ):
                    raise ValueError("Published lesson lacks valid matching review evidence")
            elif unit["content"].get("schema_version") != 1:
                raise ValueError("Invalid lesson schema version")
        for draft in tables["lesson_drafts"]:
            LessonContent.model_validate(draft["content"])
            if draft["content_hash"] != digest(draft["content"]):
                raise ValueError("Candidate content hash mismatch")
            if draft["state"] in {"reviewed", "published"} and not valid_certificate(
                draft["review"], draft["content_hash"]
            ):
                raise ValueError("Candidate review does not match its revision")
            if draft["state"] not in {"generated", "reviewed", "published"}:
                raise ValueError("Invalid candidate state")
        from ..modules.databases.executor import validate_snapshot

        for workspace in tables["database_workspaces"]:
            if workspace["kind"] not in {"sql", "mongodb"} or workspace["revision"] < 0:
                raise ValueError("Invalid database workspace")
            validate_snapshot(workspace["kind"], workspace["snapshot"])
        for evidence in tables["learning_evidence"]:
            if evidence["stage"] not in {
                "concept",
                "theory",
                "implementation",
                "examples",
                "visualization",
                "complexity",
                "revision",
                "assessment",
                "coding",
                "database",
                "problem",
            }:
                raise ValueError("Invalid learning evidence")
        check = create_engine("sqlite://")

        @event.listens_for(check, "connect")
        def foreign_keys(connection, _record):
            connection.execute("PRAGMA foreign_keys=ON")

        try:
            Base.metadata.create_all(check)
            with check.begin() as conn:
                for table in TABLES:
                    if tables[table.name]:
                        conn.execute(insert(table), tables[table.name])
        finally:
            check.dispose()
    except (SQLAlchemyError, ValueError, TypeError, KeyError, AttributeError, OverflowError, RecursionError):
        raise HTTPException(
            422, "Backup failed schema, file-safety, or relational-integrity validation. Your data was not changed."
        )
    return sum(len(rows) for rows in tables.values())


def restore_backup(db, data):
    records = validate_backup(data)
    tables = normalized_tables(data)
    try:
        for table in reversed(TABLES):
            db.execute(table.delete())
        for table in TABLES:
            if tables[table.name]:
                db.execute(insert(table), tables[table.name])
        if data["version"] < 3:
            from ..modules.learning.seed import seed

            seed(db, commit=False)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(422, "Restore failed and was rolled back; your previous data is intact.")
    return records
