"""Back up, migrate and populate the configured local database without resetting it.

Publication uses checked-in exact-hash review certificates. Personal-record
fingerprints are checked before and after; this command does not run programs.
"""

import hashlib
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.app.database.session import SessionLocal, engine  # noqa: E402
from backend.app.main import migrate  # noqa: E402
from backend.app.modules.learning.engine import coverage_report  # noqa: E402
from backend.app.modules.learning.seed import seed  # noqa: E402

CONTENT_TABLES = {
    "subjects",
    "topics",
    "problems",
    "course_modules",
    "topic_placements",
    "lesson_units",
    "content_revisions",
    "lesson_drafts",
    "problem_topics",
    "alembic_version",
}


def fingerprints(connection, names=None):
    tables = names or [
        r[0]
        for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        if r[0] not in CONTENT_TABLES
    ]
    result = {}
    for table in tables:
        quoted = '"' + table.replace('"', '""') + '"'
        rows = sorted(
            json.dumps(list(row), sort_keys=True, ensure_ascii=False)
            for row in connection.execute("SELECT * FROM " + quoted)
        )
        result[table] = {"count": len(rows), "sha256": hashlib.sha256("\n".join(rows).encode()).hexdigest()}
    return result


def main():
    assert engine.url.get_backend_name() == "sqlite", "Only local SQLite databases are supported"
    path = Path(engine.url.database).resolve()
    path.relative_to(ROOT)
    assert path.exists(), "Expected an existing learner database; start the app once for a new installation"
    backup = path.with_name(
        "pre-content-publication-" + path.stem + "-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".db"
    )
    with sqlite3.connect(path) as original:
        before = fingerprints(original)
        with sqlite3.connect(backup) as snapshot:
            original.backup(snapshot)
    migrate()
    with SessionLocal() as db:
        seed(db)
        report = coverage_report(db)
    engine.dispose()
    with sqlite3.connect(path) as connection:
        after = fingerprints(connection, before.keys())
        assert before == after, "Personal records changed unexpectedly; inspect the backup before proceeding"
        assert connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert not connection.execute("PRAGMA foreign_key_check").fetchall()
    output = {
        "database": str(path),
        "backup": str(backup),
        "personal_records_preserved": before == after,
        "preserved_record_counts": {k: v["count"] for k, v in before.items()},
        "coverage": report,
    }
    path.with_name(path.stem + "-publication-apply.json").write_text(
        json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({**output, "coverage": {k: v for k, v in report.items() if k != "rows"}}, indent=2))


if __name__ == "__main__":
    main()
