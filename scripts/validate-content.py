"""Audit authored content without touching a learner's database.

Run: .\.venv\Scripts\python.exe scripts/validate-content.py --output docs/CONTENT_COVERAGE.json
Runtime correctness is checked separately by pytest tests/test_learning_runtimes.py
and tests/test_database_playground.py; no submitted program is run on the host.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.app.modules.databases.exercises import EXERCISES  # noqa:E402
from backend.app.modules.learning.curriculum import curriculum  # noqa:E402
from backend.app.modules.learning.engine import (
    authored_units,  # noqa:E402
    digest,
)
from backend.app.modules.learning.publication import manifest, valid_certificate
from backend.app.modules.leetcode.bank import source_problems, validate_problem

BACKLOG = Path(__file__).resolve().parents[1] / "docs/CONTENT_BACKLOG.json"


def audit():
    catalog = curriculum()
    units = authored_units()
    problems = source_problems()
    certificates = manifest()
    for rows in (catalog["topics"], catalog["modules"], units, problems, EXERCISES):
        if len({r["id"] for r in rows}) != len(rows):
            raise ValueError("Duplicate content identifier")
    topic_ids = {t["id"] for t in catalog["topics"]}
    problem_ids = {p["id"] for p in problems}
    exercise_ids = {e["id"] for e in EXERCISES}
    for problem in problems:
        validate_problem(problem)
        if not set([problem["topic"], *problem["data"].get("additional_topics", [])]) <= topic_ids:
            raise ValueError("Unknown problem topic: " + problem["id"])
    statements = Counter(" ".join(p["data"]["description"].casefold().split()) for p in problems)
    if any(count > 1 for count in statements.values()):
        raise ValueError("Duplicate normalized question statements; do not count renamed copies as new exercises")
    quiz_prompts = []
    for item in units:
        if item["topic_id"] not in topic_ids:
            raise ValueError("Unknown lesson topic: " + item["id"])
        content = item["content"]
        if not set(content["practice"]) <= problem_ids:
            raise ValueError("Broken practice link: " + item["id"])
        if not set(content["database_exercises"]) <= exercise_ids:
            raise ValueError("Broken database exercise link: " + item["id"])
        quiz_prompts.extend(q["prompt"] for q in content["quiz"])
    rows = []
    for topic in catalog["topics"]:
        linked = [
            p
            for p in problems
            if topic["id"] in [p["topic"], *p["data"].get("additional_topics", [])]
            and valid_certificate(certificates.get("problems", {}).get(p["id"]), digest(p), "problems")
        ]
        counts = Counter(p["difficulty"] for p in linked)
        deep = [
            u["id"]
            for u in units
            if u["topic_id"] == topic["id"]
            and valid_certificate(certificates.get("units", {}).get(u["id"]), digest(u["content"]))
        ]
        ready = bool(deep) and (topic["subject_id"] != "dsa" or all(counts[d] >= 5 for d in ("Easy", "Medium", "Hard")))
        rows.append(
            {
                "topic_id": topic["id"],
                "title": topic["title"],
                "subject_id": topic["subject_id"],
                "tier": topic["tier"],
                "deep_units": deep,
                "problems": {d: counts[d] for d in ("Easy", "Medium", "Hard")},
                "minimum_content_ready": ready,
            }
        )
    return {
        "status": "partial-content",
        "academic_subjects": 13,
        "language_academies": 5,
        "modules": len(catalog["modules"]),
        "topics": len(catalog["topics"]),
        "deep_units": len(units),
        "reviewed_units": sum(
            valid_certificate(certificates.get("units", {}).get(u["id"]), digest(u["content"])) for u in units
        ),
        "reviewed_problems": sum(
            valid_certificate(certificates.get("problems", {}).get(p["id"]), digest(p), "problems") for p in problems
        ),
        "coding_problems": len(problems),
        "database_exercises": len(EXERCISES),
        "structural_validation": "passed",
        "runtime_verification": "Use the real-runtime pytest suites; this structural audit does not execute examples.",
        "repeated_question_prompts": {p: n for p, n in Counter(quiz_prompts).items() if n > 1},
        "rows": rows,
    }


def strict_failures(report):
    # This explicit existing debt is visible in review. Adding a curriculum row
    # cannot silently create another empty topic; new topics need reviewed work.
    known = set(json.loads(BACKLOG.read_text(encoding="utf-8"))["incomplete_topic_ids"])
    failures = [
        r["topic_id"] + ": new topic lacks reviewed lessons or required practice"
        for r in report["rows"]
        if not r["minimum_content_ready"] and r["topic_id"] not in known
    ]
    if report["reviewed_units"] != report["deep_units"]:
        failures.append("Authored lesson revisions lack matching successful execution-review certificates")
    if report["reviewed_problems"] != report["coding_problems"]:
        failures.append("Problem revisions lack matching successful execution-review certificates")
    return failures


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--strict", action="store_true", help="Reject unreviewed revisions and newly introduced content gaps"
    )
    args = parser.parse_args()
    report = audit()
    if args.output:
        args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, indent=2))
    if args.strict:
        failures = strict_failures(report)
        if failures:
            print("\n".join(failures))
            raise SystemExit(1)
