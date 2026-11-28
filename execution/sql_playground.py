"""Trusted SQL worker, executed only inside the restricted Python container."""

import json
import sqlite3
import sys
import time

SEED = """
CREATE TABLE learners(id INTEGER PRIMARY KEY,name TEXT NOT NULL,track TEXT NOT NULL);
CREATE TABLE attempts(id INTEGER PRIMARY KEY,learner_id INTEGER REFERENCES learners(id),topic TEXT,score INTEGER CHECK(score BETWEEN 0 AND 100),minutes INTEGER);
INSERT INTO learners VALUES(1,'Ada','DSA'),(2,'Lin','DBMS'),(3,'Sam','DSA'),(4,'Mira','ML');
INSERT INTO attempts VALUES(1,1,'arrays',90,20),(2,1,'binary-search',60,35),(3,2,'sql',95,25),(4,3,'arrays',70,30),(5,3,'graphs',85,40),(6,4,'models',80,45);
"""


def statements(script):
    buffer = ""
    for character in script:
        buffer += character
        if character == ";" and sqlite3.complete_statement(buffer):
            yield buffer
            buffer = ""
    if buffer.strip():
        yield buffer


def main():
    payload = json.load(sys.stdin)
    db = sqlite3.connect(":memory:", isolation_level=None)
    # SQL dumps may create referenced tables after their child tables. Restore
    # inside this private database with FK checks deferred until import ends.
    db.execute("PRAGMA foreign_keys=OFF")
    db.execute("PRAGMA max_page_count=256")
    for category, limit in [
        ("SQLITE_LIMIT_LENGTH", 1000000),
        ("SQLITE_LIMIT_SQL_LENGTH", 30000),
        ("SQLITE_LIMIT_COLUMN", 100),
        ("SQLITE_LIMIT_COMPOUND_SELECT", 30),
    ]:
        if hasattr(db, "setlimit"):
            db.setlimit(getattr(sqlite3, category), limit)
    started = time.monotonic()
    db.set_progress_handler(lambda: int(time.monotonic() - started > 1.5), 1000)

    def authorize(action, a, b, _database, _trigger):
        if action in {
            sqlite3.SQLITE_ATTACH,
            sqlite3.SQLITE_DETACH,
            sqlite3.SQLITE_CREATE_VTABLE,
            sqlite3.SQLITE_DROP_VTABLE,
        }:
            return sqlite3.SQLITE_DENY
        if action == sqlite3.SQLITE_PRAGMA:
            return sqlite3.SQLITE_DENY
        if action == sqlite3.SQLITE_FUNCTION and str(b or a).lower() in {"load_extension", "readfile", "writefile"}:
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    db.set_authorizer(authorize)
    db.executescript(payload.get("snapshot", {}).get("dump") or SEED)
    if db.in_transaction:
        raise ValueError("Invalid saved snapshot: transaction remains open.")
    db.set_authorizer(None)
    db.execute("PRAGMA foreign_keys=ON")
    if db.execute("PRAGMA foreign_key_check").fetchone():
        raise ValueError("Saved snapshot violates a foreign key constraint.")
    db.set_authorizer(authorize)
    started = time.monotonic()
    results = []
    for statement in statements(payload["query"]):
        cursor = db.execute(statement)
        columns = [column[0] for column in cursor.description] if cursor.description else []
        rows = cursor.fetchmany(201) if columns else []
        results.append(
            {"columns": columns, "rows": rows[:200], "truncated": len(rows) > 200, "affected": max(cursor.rowcount, 0)}
        )
    if not results:
        raise ValueError("Enter at least one SQL statement.")
    if db.in_transaction:
        db.rollback()
        raise ValueError("End an explicit transaction with COMMIT or ROLLBACK in the same run.")
    grade = None
    if payload.get("grade_query"):
        cursor = db.execute(payload["grade_query"])
        grade = {"columns": [c[0] for c in cursor.description], "rows": cursor.fetchmany(201)}
    # iterdump uses an internal table_info PRAGMA. User SQL has finished;
    # lift the authorizer only for this trusted export and schema inspection.
    db.set_authorizer(None)
    dump = "\n".join(db.iterdump())
    if len(dump) > 25000:
        raise ValueError(
            "This educational workspace is limited to a 25 KB SQL snapshot. Export or simplify the dataset."
        )
    schema = [
        dict(zip(("name", "type", "sql"), r))
        for r in db.execute("SELECT name,type,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name")
    ]
    return {
        "ok": True,
        **results[-1],
        "statements": results,
        "snapshot": {"dump": dump},
        "schema": schema,
        "grade": grade,
        "elapsed_ms": round((time.monotonic() - started) * 1000, 2),
        "engine": "SQLite " + sqlite3.sqlite_version,
    }


try:
    print(json.dumps(main(), default=lambda v: v.hex() if isinstance(v, bytes) else str(v)))
except (sqlite3.Error, ValueError, KeyError, TypeError) as exc:
    print(json.dumps({"ok": False, "error": str(exc)[:1500]}))
