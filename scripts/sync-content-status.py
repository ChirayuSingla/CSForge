"""Refresh coverage/debt from the applied DB, checking it against reviewed source."""

import importlib.util
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.app.database.session import SessionLocal  # noqa:E402
from backend.app.modules.learning.curriculum import curriculum  # noqa:E402
from backend.app.modules.learning.engine import coverage_report  # noqa:E402


def main():
    spec = importlib.util.spec_from_file_location("source_audit", ROOT / "scripts/validate-content.py")
    audit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(audit)
    source = audit.audit()
    assert source["reviewed_units"] == source["deep_units"], "Unreviewed lesson revisions remain"
    assert source["reviewed_problems"] == source["coding_problems"], "Unreviewed problem revisions remain"
    with SessionLocal() as db:
        actual = coverage_report(db)
    indexed = {r["id"]: r for r in actual["rows"]}
    assert actual["deep_lessons"] == source["deep_units"], "Applied DB does not match reviewed lesson source"
    assert actual["distinct_problems"] == source["coding_problems"], "Applied DB does not match reviewed bank"
    for row in source["rows"]:
        stored = indexed[row["topic_id"]]
        assert row["problems"] == stored["practice"] and row["minimum_content_ready"] == stored["content_ready"], row[
            "topic_id"
        ]
    stamp = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(timespec="seconds")
    source["database_verification"] = {
        "checked_at": stamp,
        "deep_lessons": actual["deep_lessons"],
        "canonical_questions": actual["distinct_problems"],
        "dsa_topics_meeting_practice_minimum": actual["dsa_topics_meeting_practice_minimum"],
        "incomplete_topics": sum(not r["content_ready"] for r in actual["rows"]),
    }
    path = ROOT / "docs/CONTENT_COVERAGE.json"
    path.write_text(json.dumps(source, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    backlog_path = ROOT / "docs/CONTENT_BACKLOG.json"
    backlog = json.loads(backlog_path.read_text(encoding="utf-8"))
    ready = {r["id"] for r in actual["rows"] if r["content_ready"]}
    backlog["incomplete_topic_ids"] = [
        identity for identity in backlog["incomplete_topic_ids"] if identity not in ready
    ]
    backlog_path.write_text(json.dumps(backlog, indent=2) + "\n", encoding="utf-8")
    failures = audit.strict_failures(source)
    assert not failures, failures  # Never add a new gap to the permitted debt list.
    names = {s[0]: s[1] for s in curriculum()["subjects"]}
    groups = defaultdict(list)
    for row in source["rows"]:
        if not indexed[row["topic_id"]]["content_ready"]:
            groups[row["subject_id"]].append(row)
    lines = [
        "# Incomplete Learning Academy topics",
        "",
        f"Verified against the applied database and reviewed source at {stamp}. A topic is listed when it has no deep lesson or lacks the required DSA 5/5/5 practice. Preserved introductions and page views do not complete a topic.",
        "",
    ]
    for subject, rows in groups.items():
        lines.extend(["## " + names[subject] + " — " + str(len(rows)), ""])
        for row in rows:
            counts = row["problems"]
            reason = "No deep lesson" if not row["deep_units"] else "DSA practice minimum incomplete"
            lines.append(
                f"- **{row['title']}** (`{row['topic_id']}`, {row['tier']}): {reason}; {counts['Easy']} Easy / {counts['Medium']} Medium / {counts['Hard']} Hard shared questions."
            )
        lines.append("")
    (ROOT / "docs/INCOMPLETE_TOPICS.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(json.dumps(source["database_verification"], indent=2))


if __name__ == "__main__":
    main()
