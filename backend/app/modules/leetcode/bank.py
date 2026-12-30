"""One versioned source bank for learning, practice, companies and interviews."""

import ast
import json
from pathlib import Path

from .arrays_pack import ARRAY_PROBLEMS
from .problems import PROBLEMS


def source_problems():
    from .complexity_pack import PROBLEMS as COMPLEXITY_PROBLEMS
    from .deque_pack import PROBLEMS as DEQUE_PROBLEMS
    from .foundation_pack import PROBLEMS as FOUNDATION_PROBLEMS
    from .frequency_pack import PROBLEMS as FREQUENCY_PROBLEMS
    from .functions_pack import PROBLEMS as FUNCTION_PROBLEMS
    from .linear_pack import PROBLEMS as LINEAR_PROBLEMS
    from .loops_pack import PROBLEMS as LOOP_PROBLEMS
    from .prefix_pack import PROBLEMS as PREFIX_PROBLEMS
    from .recursion_pack import PROBLEMS as RECURSION_PROBLEMS
    from .strings_pack import PROBLEMS as STRING_PROBLEMS
    from .types_pack import PROBLEMS as TYPE_PROBLEMS

    path = Path(__file__).with_name("exercism_pack.json")
    licensed = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    result = [
        *PROBLEMS,
        *ARRAY_PROBLEMS,
        *licensed,
        *FOUNDATION_PROBLEMS,
        *TYPE_PROBLEMS,
        *FUNCTION_PROBLEMS,
        *LOOP_PROBLEMS,
        *RECURSION_PROBLEMS,
        *COMPLEXITY_PROBLEMS,
        *STRING_PROBLEMS,
        *FREQUENCY_PROBLEMS,
        *PREFIX_PROBLEMS,
        *LINEAR_PROBLEMS,
        *DEQUE_PROBLEMS,
        *lesson_problems(),
    ]
    # These assignments actually model work, cache/stack effects or dependent
    # loop counts. Reuse one identity across topics rather than clone variants.
    complexity_links = {
        "foundation-functions-call-multiplicity",
        "foundation-functions-memo-cache",
        "foundation-functions-short-circuit",
        "foundation-loops-floor-count",
        "foundation-loops-disjoint-bits",
    }
    result = [
        {
            **row,
            "data": {
                **row["data"],
                "additional_topics": list(
                    dict.fromkeys(
                        [*row["data"].get("additional_topics", []), "big-o", "roadmap-time-and-space-complexity"]
                    )
                ),
            },
        }
        if row["id"] in complexity_links
        else row
        for row in result
    ]
    string_links = {"foundation-integer-interpreter", "foundation-compressed-character"}
    from ..learning.deque_content import SHARED as DEQUE_LINKS

    result = [
        {
            **row,
            "data": {**row["data"], "additional_topics": [*row["data"].get("additional_topics", []), "roadmap-deques"]},
        }
        if row["id"] in DEQUE_LINKS
        else row
        for row in result
    ]
    return [
        {
            **row,
            "data": {
                **row["data"],
                "additional_topics": [*row["data"].get("additional_topics", []), "roadmap-strings"],
            },
        }
        if row["id"] in string_links
        else row
        for row in result
    ]


MEDIUM_MODELS = {
    "roadmap-deques",
    "roadmap-linked-lists",
    "stacks",
    "queues",
    "prefix-sums",
    "hashing",
    "roadmap-frequency-counting",
    "roadmap-strings",
    "ml-ml-data-preparation",
    "ml-unsupervised-learning",
    "ml-deep-learning",
    "ml-explainable-ai",
    "ml-ml-experimentation",
    "os-cpu-scheduling",
    "os-synchronization",
    "deadlocks",
    "os-paging-and-segmentation",
    "os-memory-allocation",
    "networks-ip-addressing",
    "networks-link-layer",
    "dns-http",
    "networks-routing",
    "networks-network-programming",
    "networks-http-evolution",
    "sql-joins",
    "dbms-normalization",
    "dbms-subqueries-and-ctes",
    "dbms-window-functions",
    "dbms-indexes",
    "dbms-concurrency-control",
    "dbms-recovery",
    "dbms-database-engines",
    "dbms-database-operations",
}


def lesson_problem_id(unit_id, task_id):
    return "exercise-" + unit_id.removeprefix("chapter-") + "-" + task_id


def shared_lesson_unit(unit_id):
    return unit_id.startswith(("chapter-", "complexity-"))


def lesson_problems():
    """Expose the same authored model tasks in the shared bank, without variants.

    A lesson and a bank entry refer to one assignment. This adds access paths,
    not extra distinct questions toward a topic's difficulty minimum.
    """
    from ..learning.engine import authored_units, digest

    output = []
    for unit in authored_units():
        if not shared_lesson_unit(unit["id"]):
            continue
        content = unit["content"]
        sections = {s["kind"]: s["body"] for s in content["sections"]}
        for task in content["code_tasks"]:
            if not task.get("reference", {}).get("python"):
                continue
            output.append(
                {
                    "id": lesson_problem_id(unit["id"], task["id"]),
                    "title": unit["title"],
                    "difficulty": "Medium" if unit["topic_id"] in MEDIUM_MODELS else "Easy",
                    "topic": unit["topic_id"],
                    "pattern": unit["title"].split(",")[0],
                    "data": {
                        "source": "Original CSForge lesson exercise",
                        "attribution": "CSForge contributors",
                        "official_leetcode": False,
                        "description": content["summary"] + "\n\n" + sections["motivation"],
                        "contract": "Read one JSON object from stdin and print one JSON result. JSON whitespace and object-key order do not affect judging. Integer expectations match exactly; expected floating results use 1e-9 relative/absolute tolerance. Field-level specifications and bounds follow below."
                        if task.get("checker") == "json"
                        else "Read stdin and write stdout exactly as specified in the exercise contract below. Sample layouts and numeric bounds are part of that contract; do not print interactive prompts.",
                        "constraints": task["instructions"],
                        "examples": [
                            {k: v for k, v in case.items() if k != "hidden"}
                            for case in task["tests"]
                            if not case["hidden"]
                        ],
                        "tests": task["tests"],
                        "hints": [task["concepts"][-1], sections["mistakes"], sections["internals"]],
                        "solution": task["reference"]["python"],
                        "checker": task.get("checker", "exact"),
                        "time_complexity": content["complexity"]["time"],
                        "space_complexity": content["complexity"]["auxiliary_space"],
                        "derivation": content["complexity"]["derivation"],
                        "companies": [],
                        "related": [],
                        "additional_topics": ["roadmap-time-and-space-complexity"]
                        if unit["topic_id"] == "big-o"
                        else ["big-o"]
                        if unit["topic_id"] == "roadmap-time-and-space-complexity"
                        else [],
                        "exercise_type": task["kind"],
                        "languages": list(task["starter"]),
                        "lesson_unit_id": unit["id"],
                        "lesson_task_id": task["id"],
                        "lesson_task_hash": digest(task),
                        "difficulty_basis": "Expected implementation of this bounded model, independently of the lesson skill tier.",
                    },
                }
            )
    return output


def matching_lesson_problem(db, unit, task):
    from ...models.entities import Problem

    if not shared_lesson_unit(unit.id):
        return None
    row = db.get(Problem, lesson_problem_id(unit.id, task["id"]))
    return row if row and lesson_task_matches(row, unit, task) else None


def lesson_task_matches(problem, unit, task):
    from ..learning.engine import digest

    return (
        problem.data.get("lesson_unit_id") == unit.id
        and problem.data.get("lesson_task_id") == task["id"]
        and problem.topic == unit.topic_id
        and problem.data.get("lesson_task_hash") == digest(task)
        and problem.data.get("tests") == task["tests"]
        and problem.data.get("checker", "exact") == task.get("checker", "exact")
    )


def grading_signature(data):
    """A passed attempt proves this specification and fixture set, not future edits."""
    from ..learning.engine import digest

    return digest(
        {
            "checker_version": "2",
            "checker": data.get("checker", "exact"),
            "contract": data.get("contract"),
            "constraints": data.get("constraints"),
            "tests": [{"stdin": t["stdin"], "expected": t["expected"]} for t in data["tests"]],
        }
    )


def validate_problem(problem):
    data = problem["data"]
    assert data.get("checker", "exact") in {"exact", "json", "minimum-coins"}
    assert problem["difficulty"] in {"Easy", "Medium", "Hard"}
    for field in (
        "description",
        "contract",
        "constraints",
        "source",
        "attribution",
        "solution",
        "time_complexity",
        "space_complexity",
    ):
        assert isinstance(data[field], str) and data[field].strip(), "Missing problem field: " + field
    assert len(data["tests"]) >= 3 and len({t["stdin"] for t in data["tests"]}) == len(data["tests"])
    assert all(
        isinstance(t["stdin"], str) and isinstance(t["expected"], str) and type(t["hidden"]) is bool
        for t in data["tests"]
    )
    assert any(t["hidden"] for t in data["tests"]) and sum(not t["hidden"] for t in data["tests"]) >= 2
    assert len(data["hints"]) == 3 and len(set(data["hints"])) == 3
    assert len(data["examples"]) >= 2
    ast.parse(data["solution"])
    if data.get("license"):
        assert data["source_url"].startswith("https://") and data.get("adaptation")
    return problem
