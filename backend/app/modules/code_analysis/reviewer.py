import ast
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def finding(path, line, end, category, severity, certainty, title, explanation, recommendation, concept, edits=None):
    return {
        "id": hashlib.sha256(f"{path}:{line}:{title}".encode()).hexdigest()[:16],
        "file": path,
        "line": line,
        "end_line": end,
        "category": category,
        "severity": severity,
        "certainty": certainty,
        "title": title,
        "explanation": explanation,
        "why": explanation,
        "recommendation": recommendation,
        "impact": "Review the change and rerun representative tests before accepting it.",
        "concept": concept,
        "edits": edits or [],
        "source": "Static analysis",
    }


def review(files, language):
    findings = []
    max_depth = 0
    if language == "python":
        for file in files:
            if not file["path"].endswith(".py"):
                continue
            path, source = file["path"], file["content"]
            try:
                tree = ast.parse(source)
            except SyntaxError as error:
                findings.append(
                    finding(
                        path,
                        error.lineno or 1,
                        error.end_lineno or error.lineno or 1,
                        "bug",
                        "error",
                        "definite",
                        "Invalid Python syntax",
                        error.msg,
                        "Correct the syntax before running this file.",
                        "Parsing",
                    )
                )
                continue

            def depth(node, level=0):
                current = level + isinstance(node, (ast.For, ast.While, ast.AsyncFor, ast.comprehension))
                return max([current] + [depth(child, current) for child in ast.iter_child_nodes(node)])

            max_depth = max(max_depth, depth(tree))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec"}:
                    findings.append(
                        finding(
                            path,
                            node.lineno,
                            node.end_lineno,
                            "security",
                            "warning",
                            "potential",
                            "Dynamic code evaluation",
                            "If this value can be influenced by untrusted input, it can run arbitrary Python code.",
                            "Use a parser or explicit dispatch table suited to the input format.",
                            "Input validation",
                        )
                    )
            with tempfile.TemporaryDirectory(prefix="csforge-review-") as directory:
                target = Path(directory) / "review.py"
                target.write_text(source, encoding="utf-8")
                try:
                    result = subprocess.run(
                        [
                            sys.executable,
                            "-m",
                            "ruff",
                            "check",
                            "--isolated",
                            "--no-cache",
                            "--output-format=json",
                            "--select",
                            "E9,F401,F821,B006,E711",
                            str(target),
                        ],
                        capture_output=True,
                        text=True,
                        timeout=8,
                    )
                    diagnostics = json.loads(result.stdout)
                except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
                    diagnostics = []
                for diagnostic in diagnostics:
                    code = diagnostic["code"]
                    fix = diagnostic.get("fix")
                    edits = fix["edits"] if fix and fix.get("applicability") == "safe" else []
                    findings.append(
                        finding(
                            path,
                            diagnostic["location"]["row"],
                            diagnostic["end_location"]["row"],
                            "bug" if code in {"F821", "B006"} else "maintainability",
                            "error" if code == "F821" else "warning",
                            "potential" if code in {"F821", "B006"} else "style",
                            f"{code}: {diagnostic['message']}",
                            f"Ruff reports {code}. Static checks do not prove runtime behavior.",
                            fix["message"]
                            if fix
                            else "Inspect the indicated expression and check its intended behavior.",
                            code,
                            edits,
                        )
                    )
    complexity = {
        "time": "Undetermined",
        "space": "Undetermined",
        "confidence": "No general proof",
        "explanation": "Static checks cannot infer general algorithmic complexity. Inspect input growth, recursion, library calls, and data structures. No benchmark has been run.",
    }
    if max_depth:
        complexity["explanation"] = (
            f"Observed maximum syntactic loop nesting: {max_depth}. This does not establish Big-O: bounds can be constant, dependent, logarithmic, or data-dependent. "
            + complexity["explanation"]
        )
    return {
        "findings": findings,
        "complexity": complexity,
        "summary": f"{len(findings)} static finding(s). "
        + (
            "Python AST and Ruff checks completed."
            if language == "python"
            else "Language-specific static analysis is not configured. Use compiler output or request an optional AI review."
        ),
        "verification": "Suggestions are unverified until you test them. No code was executed during this review.",
    }
