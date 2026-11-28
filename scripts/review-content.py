"""Review exact lesson revisions before publication. No learner database is changed.

All reference programs and database statements execute in the existing restricted
Docker runtimes. A certificate records automatic checks, not human authorship or
expert editorial approval. Unchanged certificates can be reused; --force reruns.
"""

import argparse
import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.app.modules.code_execution.runner import execute
from backend.app.modules.code_execution.runtimes import LANGUAGES
from backend.app.modules.databases.executor import execute_mongo, execute_sql
from backend.app.modules.databases.exercises import EXERCISES
from backend.app.modules.learning.curriculum import curriculum
from backend.app.modules.learning.engine import authored_units, digest
from backend.app.modules.learning.publication import MANIFEST, REVIEW_VERSION
from backend.app.modules.leetcode.bank import source_problems, validate_problem
from backend.app.modules.leetcode.judging import execute_problem
from backend.app.schemas.learning import LessonContent


def save_manifest(document):
    # Same-volume replacement keeps readers from seeing a partially written JSON file.
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=MANIFEST.parent, suffix=".review.tmp", delete=False
    ) as output:
        temporary = Path(output.name)
        json.dump(document, output, indent=2, ensure_ascii=False)
        output.write("\n")
    try:
        temporary.replace(MANIFEST)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--only", help="Review IDs containing this text")
    args = parser.parse_args()
    document = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {"units": {}, "problems": {}}
    units = authored_units()
    assert len({u["id"] for u in units}) == len(units), "Duplicate lesson ID"
    topics = {t["id"] for t in curriculum()["topics"]}
    problems = source_problems()
    problem_ids = {p["id"] for p in problems}
    assert len(problem_ids) == len(problems), "Duplicate problem ID"
    exercises = {e["id"]: e for e in EXERCISES}
    runtime_cache = {}
    runtime_executions = 0
    db_cache = {}
    failures = []
    checked = reused = 0

    def run(language, code, tests, filename=None, checker="exact"):
        nonlocal runtime_executions
        path = filename or LANGUAGES[language]["file"]
        key = digest({"language": language, "code": code, "filename": path, "checker": checker})
        case_hashes = {digest({"stdin": case["stdin"], "expected": case["expected"]}) for case in tests}
        if not case_hashes <= runtime_cache.get(key, set()):
            files = [{"path": path, "content": code}]
            result = (
                execute_problem({"data": {"tests": tests, "checker": checker}}, language, files)
                if checker != "exact"
                else execute(language, files, tests)
            )
            assert result.get("passed"), json.dumps(result, ensure_ascii=False)[:2500]
            runtime_executions += 1
            runtime_cache.setdefault(key, set()).update(case_hashes)

    for item in units:
        if args.only and args.only not in item["id"]:
            continue
        content = LessonContent.model_validate(item["content"]).model_dump()
        content_hash = digest(content)
        old = document["units"].get(item["id"], {})
        if (
            not args.force
            and old.get("content_hash") == content_hash
            and old.get("review_version") == REVIEW_VERSION
            and old.get("passed")
        ):
            reused += 1
            continue
        checks = []
        try:
            assert item["topic_id"] in topics, "Unknown topic"
            assert set(content["practice"]) <= problem_ids, "Unknown practice reference"
            assert set(content["database_exercises"]) <= exercises.keys(), "Unknown database exercise"
            checks.append("Schema, topic and practice relationships validated")
            assert len({s["body"] for s in content["sections"]}) == 9, "Repeated section body"
            checks.append(
                "Nine distinct explanation dimensions, worked cases, assessment, sources and derivation present"
            )
            # Review the full task fixture set first. An identical teaching
            # program's example is then an already verified subset, avoiding a
            # second compilation/container without skipping any declared case.
            for task in content["code_tasks"]:
                assert set(task["starter"]) <= set(task["reference"]), (
                    "Missing reference for a supported exercise language"
                )
                for language, code in task["reference"].items():
                    run(
                        language,
                        code,
                        [{"stdin": t["stdin"], "expected": t["expected"]} for t in task["tests"]],
                        checker=task["checker"],
                    )
            checks.append("Every embedded task reference passes every visible and private fixture")
            for implementation in content["implementations"]:
                if implementation["language"] in {"sql", "mongodb"}:
                    continue
                run(
                    implementation["language"],
                    implementation["code"],
                    [{"stdin": implementation["stdin"], "expected": implementation["expected"]}],
                    implementation["filename"],
                    checker=implementation.get("checker", "exact"),
                )
            checks.append("All console implementations match their declared output in isolated language runtimes")
            for identity in content["database_exercises"]:
                if identity in db_cache:
                    continue
                exercise = exercises[identity]
                worker = execute_sql if exercise["kind"] == "sql" else execute_mongo
                result = worker({}, exercise["reference"], exercise["verify"])
                assert result.get("ok"), result
                grade = result.get("grade")
                actual = grade["rows"] if exercise["kind"] == "sql" and isinstance(grade, dict) else grade
                if actual is None:
                    actual = result["rows"]
                assert actual == exercise["expected"], {"exercise": identity, "actual": actual}
                db_cache[identity] = True
            if content["database_exercises"]:
                checks.append("Linked database reference exercises pass against fresh real-engine fixtures")
            certificate = {
                "content_hash": content_hash,
                "review_version": REVIEW_VERSION,
                "passed": True,
                "reviewed_at": datetime.now(timezone.utc).isoformat(),
                "checks": checks,
                "human_reviewed": False,
            }
            checked += 1
            print("PASS " + item["id"], flush=True)
        except Exception as error:
            failures.append(item["id"])
            certificate = {
                "content_hash": content_hash,
                "review_version": REVIEW_VERSION,
                "passed": False,
                "reviewed_at": datetime.now(timezone.utc).isoformat(),
                "checks": checks,
                "error": str(error),
            }
            print("FAIL " + item["id"] + ": " + str(error), flush=True)
        document["units"][item["id"]] = certificate
        # Preserve completed review evidence if a later runtime is interrupted.
        save_manifest(document)
    for problem in problems:
        if args.only and args.only not in problem["id"]:
            continue
        content_hash = digest(problem)
        old = document["problems"].get(problem["id"], {})
        if (
            not args.force
            and old.get("content_hash") == content_hash
            and old.get("review_version") == REVIEW_VERSION
            and old.get("passed")
        ):
            reused += 1
            continue
        checks = []
        try:
            validate_problem(problem)
            assert set([problem["topic"], *problem["data"].get("additional_topics", [])]) <= topics, (
                "Unknown semantic topic"
            )
            checks.append(
                "Statement, contract, constraints, distinct fixtures, hints, source and semantic topic links validated"
            )
            run(
                "python",
                problem["data"]["solution"],
                problem["data"]["tests"],
                checker=problem["data"].get("checker", "exact"),
            )
            checks.append("Reference solution passes every visible and private fixture in isolated Python runtime")
            certificate = {
                "content_hash": content_hash,
                "review_version": REVIEW_VERSION,
                "passed": True,
                "reviewed_at": datetime.now(timezone.utc).isoformat(),
                "checks": checks,
                "human_reviewed": False,
            }
            checked += 1
            print("PASS " + problem["id"], flush=True)
        except Exception as error:
            failures.append(problem["id"])
            certificate = {
                "content_hash": content_hash,
                "review_version": REVIEW_VERSION,
                "passed": False,
                "reviewed_at": datetime.now(timezone.utc).isoformat(),
                "checks": checks,
                "error": str(error),
            }
            print("FAIL " + problem["id"] + ": " + str(error), flush=True)
        document["problems"][problem["id"]] = certificate
        save_manifest(document)
    print(
        json.dumps(
            {
                "reviewed": checked,
                "unchanged_certificates": reused,
                "runtime_executions": runtime_executions,
                "failed": failures,
            }
        ),
        flush=True,
    )
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
