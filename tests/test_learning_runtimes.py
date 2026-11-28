import pytest

from backend.app.modules.code_execution.runner import execute
from backend.app.modules.code_execution.runtimes import runtime_status
from backend.app.modules.learning.engine import authored_units
from backend.app.modules.leetcode.arrays_pack import ARRAY_PROBLEMS
from backend.app.modules.leetcode.judging import execute_problem

IMPLEMENTATIONS = [
    (unit["id"], item)
    for unit in authored_units()
    for item in unit["content"]["implementations"]
    if item["language"] not in {"sql", "mongodb"}
]


@pytest.fixture(autouse=True)
def require_program_runtime(request):
    item = request.node.callspec.params.get("item", {"language": "python"})
    language = item["language"]
    if not next(r for r in runtime_status()["languages"] if r["id"] == language)["available"]:
        pytest.skip(f"{language}: isolated Docker runtime unavailable; build runtime images for execution acceptance")


@pytest.mark.parametrize(
    "identity,item", IMPLEMENTATIONS, ids=[identity + "-" + item["language"] for identity, item in IMPLEMENTATIONS]
)
def test_authored_examples_use_real_language_runtimes(identity, item):
    result = execute_problem(
        {
            "data": {
                "checker": item.get("checker", "exact"),
                "tests": [{"stdin": item["stdin"], "expected": item["expected"]}],
            }
        },
        item["language"],
        [{"path": item["filename"], "content": item["code"]}],
    )
    assert result["passed"], result


@pytest.mark.parametrize("problem", ARRAY_PROBLEMS, ids=[p["id"] for p in ARRAY_PROBLEMS])
def test_distinct_array_reference_solutions(problem):
    result = execute(
        "python",
        [{"path": "main.py", "content": problem["data"]["solution"]}],
        [{"stdin": t["stdin"], "expected": t["expected"]} for t in problem["data"]["tests"]],
    )
    assert result["passed"], result
