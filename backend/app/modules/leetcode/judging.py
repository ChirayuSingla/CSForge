"""Bounded output checkers. Submitted programs still run only inside Docker."""

import json
import math

from ..code_execution.runner import execute


def json_value(text):
    def invalid(_value):
        raise ValueError("Non-finite JSON number")

    return json.loads(text, parse_constant=invalid)


def same_json(left, right):
    if type(left) in (int, float) and type(right) in (int, float):
        if type(right) is int:
            return (
                left == right if type(left) is int else math.isfinite(left) and left.is_integer() and int(left) == right
            )
        return math.isfinite(left) and math.isfinite(right) and math.isclose(left, right, rel_tol=1e-9, abs_tol=1e-9)
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(same_json(left[k], right[k]) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(same_json(a, b) for a, b in zip(left, right))
    return left == right


def accepted(checker, stdin, actual, expected):
    try:
        result, target = json_value(actual), json_value(expected)
        if checker == "minimum-coins" and isinstance(target, list):
            request = json_value(stdin)
            coins, amount = request["args"]
            return (
                isinstance(result, list)
                and len(result) == len(target)
                and all(type(c) is int and c > 0 and c in coins for c in result)
                and sum(result) == amount
            )
        return same_json(result, target)
    except (ValueError, KeyError, TypeError, RecursionError, OverflowError):
        return False


def execute_problem(problem, language, files, standard="default"):
    data = problem["data"]
    checker = data.get("checker", "exact")
    tests = data["tests"]
    result = execute(
        language,
        files,
        [{"stdin": t["stdin"], "expected": t["expected"] if checker == "exact" else None} for t in tests],
        standard,
    )
    if checker != "exact":
        for row, case in zip(result.get("tests", []), tests):
            row["passed"] = bool(row.get("passed")) and (
                case["expected"] is None or accepted(checker, case["stdin"], row.get("stdout", ""), case["expected"])
            )
            row["expected"] = case["expected"]
        result["passed"] = len(result.get("tests", [])) == len(tests) and all(
            t["passed"] for t in result.get("tests", [])
        )
    return result
