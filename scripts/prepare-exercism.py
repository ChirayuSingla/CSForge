"""Adapt licensed literal-value tests without importing/executing upstream Python.

Output is a generated candidate file. Curated explanations, semantic mappings
and isolated execution review are required before any problem is published.
"""

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/import-cache/exercism--python"
SPECS = ROOT / "data/import-cache/exercism--problem-specifications"


def normalized(value):
    if isinstance(value, dict):
        return {str(k): normalized(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [normalized(v) for v in value]
    if isinstance(value, set):
        return sorted((normalized(v) for v in value), key=repr)
    if isinstance(value, bytes):
        return list(value)
    return value


def literal(node):
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in {"set", "list", "tuple"}
        and len(node.args) <= 1
    ):
        value = literal(node.args[0]) if node.args else []
        return {"set": set, "list": list, "tuple": tuple}[node.func.id](value)
    return ast.literal_eval(node)


WRAPPER = """
# CSForge adaptation: a bounded JSON-console interface around the MIT-licensed
# reference functions above. Original source and authors are retained in metadata.
import json as _json
import sys as _sys
def _normalize(value):
    if isinstance(value,dict):return {str(k):_normalize(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)):return [_normalize(v) for v in value]
    if isinstance(value,set):return sorted((_normalize(v) for v in value),key=repr)
    if isinstance(value,bytes):return list(value)
    if not isinstance(value,(str,int,float,bool,type(None))) and hasattr(value,'__iter__'):return [_normalize(v) for v in value]
    return value
_request=_json.load(_sys.stdin)
_methods={METHODS}
try:
    _result=_methods[_request['operation']](*_request.get('args',[]),**_request.get('kwargs',{}))
    _result=_normalize(_result)
except (ValueError,TypeError,IndexError,KeyError,ZeroDivisionError) as _error:
    _result={'error_type':type(_error).__name__}
print(_json.dumps(_result,sort_keys=True,separators=(',',':')))
"""


def prepare():
    config = json.loads((SOURCE / "config.json").read_text(encoding="utf-8"))
    provenance = json.loads((SOURCE / "SOURCE.json").read_text(encoding="utf-8"))
    spec_provenance = json.loads((SPECS / "SOURCE.json").read_text(encoding="utf-8"))
    output = []
    omitted = []
    for item in config["exercises"]["practice"]:
        slug = item["slug"]
        folder = SOURCE / "exercises/practice" / slug
        meta = json.loads((folder / ".meta/config.json").read_text(encoding="utf-8"))
        reference = (folder / ".meta/example.py").read_text(encoding="utf-8")
        tree = ast.parse(reference)
        functions = {
            node.name
            for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_")
        }
        imports = {
            node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module
        } | {
            alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names
        }
        if imports - set(sys.stdlib_module_names):
            omitted.append([slug, "non-stdlib reference dependency"])
            continue
        tests = []
        for filename in meta["files"]["test"]:
            test_tree = ast.parse((folder / filename).read_text(encoding="utf-8"))
            for node in ast.walk(test_tree):
                if not (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "assertEqual"
                    and len(node.args) >= 2
                ):
                    continue
                left, right = node.args[:2]
                call, expected = (left, right) if isinstance(left, ast.Call) else (right, left)
                if (
                    not isinstance(call, ast.Call)
                    or not isinstance(call.func, ast.Name)
                    or call.func.id not in functions
                ):
                    continue
                try:
                    args = [literal(arg) for arg in call.args]
                    kwargs = {arg.arg: literal(arg.value) for arg in call.keywords if arg.arg}
                    request = {"operation": call.func.id, "args": normalized(args), "kwargs": normalized(kwargs)}
                    result = normalized(literal(expected))
                    stdin = json.dumps(request, sort_keys=True, separators=(",", ":"))
                    expected_text = json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False)
                except (ValueError, TypeError, KeyError, SyntaxError):
                    continue
                if len(stdin) > 6000 or len(expected_text) > 6000:
                    continue
                if not any(t["stdin"] == stdin for t in tests):
                    tests.append({"stdin": stdin, "expected": expected_text})
        if len(tests) < 3:
            omitted.append([slug, "fewer than three independent literal-value tests"])
            continue
        # Retain coverage across the source suite rather than repeating examples.
        positions = list(dict.fromkeys([0, 1, *[round(i * (len(tests) - 1) / 7) for i in range(8)]]))[:10]
        tests = [{**tests[index], "hidden": i >= 2} for i, index in enumerate(positions)]
        operations = sorted({json.loads(test["stdin"])["operation"] for test in tests})
        methods = "{" + ",".join(repr(name) + ":" + name for name in operations) + "}"
        program = reference + WRAPPER.replace("{METHODS}", methods)
        ast.parse(program)
        instructions_path = folder / ".docs/instructions.md"
        instructions = (
            instructions_path.read_text(encoding="utf-8")
            if instructions_path.exists()
            else (SPECS / "exercises" / slug / "description.md").read_text(encoding="utf-8")
        )
        output.append(
            {
                "id": "exercism-" + slug,
                "slug": slug,
                "title": slug.replace("-", " ").title(),
                "source_difficulty": item["difficulty"],
                "description": instructions,
                "operations": operations,
                "tests": tests,
                "solution": program,
                "source": "Exercism Python practice, adapted for CSForge",
                "source_url": f"https://github.com/exercism/python/tree/{provenance['commit']}/exercises/practice/{slug}",
                "specification_url": f"https://github.com/exercism/problem-specifications/tree/{spec_provenance['commit']}/exercises/{slug}",
                "license": "MIT",
                "attribution": ", ".join(meta.get("authors", []) + meta.get("contributors", [])),
                "adaptation": "CSForge added a JSON stdin/stdout adapter, selected existing tests and normalised iterable outputs. Source functions are unchanged.",
            }
        )
    target = ROOT / "data/import-cache/exercism-candidates.json"
    target.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"candidate_problems": len(output), "omitted": omitted}, indent=2))


if __name__ == "__main__":
    prepare()
