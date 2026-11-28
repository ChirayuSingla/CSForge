"""Real container checks: each image is independently tested or explicitly skipped."""

import pytest

from backend.app.modules.code_execution.runner import execute
from backend.app.modules.code_execution.runtimes import LANGUAGES, runtime_status
from backend.app.modules.leetcode.problems import PROBLEMS


@pytest.mark.parametrize("language", list(LANGUAGES))
def test_real_runtime(language):
    status = runtime_status()
    runtime = next(r for r in status["languages"] if r["id"] == language)
    if not runtime["available"]:
        pytest.skip(f"{language}: Linux Docker engine or runtime image unavailable")
    result = execute(
        language,
        [{"path": runtime["file"], "content": runtime["template"]}],
        [{"stdin": "", "expected": "Hello, CSForge!"}],
    )
    assert result["passed"], result


def test_python_timeout_and_network_restriction():
    status = runtime_status()
    if not next(r for r in status["languages"] if r["id"] == "python")["available"]:
        pytest.skip("Python Docker runtime unavailable")
    result = execute("python", [{"path": "main.py", "content": "while True: pass"}], [{"stdin": "", "expected": ""}])
    assert result["tests"][0]["timed_out"]
    result = execute(
        "python",
        [{"path": "main.py", "content": "import socket\nsocket.create_connection(('1.1.1.1', 80), timeout=1)"}],
        [{"stdin": "", "expected": ""}],
    )
    assert not result["passed"]


@pytest.mark.parametrize("problem", PROBLEMS, ids=[p["id"] for p in PROBLEMS])
def test_original_reference_solutions_against_real_judge(problem):
    if not next(r for r in runtime_status()["languages"] if r["id"] == "python")["available"]:
        pytest.skip("Python Docker runtime unavailable")
    result = execute(
        "python",
        [{"path": "main.py", "content": problem["data"]["solution"]}],
        [{"stdin": t["stdin"], "expected": t["expected"]} for t in problem["data"]["tests"]],
    )
    assert result["passed"], result


@pytest.mark.parametrize("language", list(LANGUAGES))
def test_compile_errors_or_python_runtime_errors(language):
    runtime = next(r for r in runtime_status()["languages"] if r["id"] == language)
    if not runtime["available"]:
        pytest.skip(f"{language} Docker runtime unavailable")
    broken = {
        "python": "raise ValueError('deliberate runtime test')",
        "c": "#error deliberate compile test",
        "cpp": "#error deliberate compile test",
        "java": "public class Main { this is invalid; }",
        "csharp": "class Program { this is invalid; }",
    }
    result = execute(
        language, [{"path": runtime["file"], "content": broken[language]}], [{"stdin": "", "expected": None}]
    )
    assert not result["passed"]
    if language == "python":
        assert result["tests"][0]["exit_code"] != 0
        assert "ValueError" in result["tests"][0]["stderr"]
    else:
        assert result["compilation"]["exit_code"] != 0


def test_output_limit_and_source_readonly():
    if not next(r for r in runtime_status()["languages"] if r["id"] == "python")["available"]:
        pytest.skip("Python Docker runtime unavailable")
    result = execute(
        "python", [{"path": "main.py", "content": "print('x' * 1000000)"}], [{"stdin": "", "expected": None}]
    )
    assert not result["passed"]
    assert len(result["tests"][0]["stdout"]) <= 65536
    result = execute(
        "python",
        [{"path": "main.py", "content": "open('/source/main.py', 'w').write('changed')"}],
        [{"stdin": "", "expected": None}],
    )
    assert not result["passed"]


@pytest.mark.parametrize("language", list(LANGUAGES))
def test_real_stdin_and_custom_cases(language):
    runtime = next(r for r in runtime_status()["languages"] if r["id"] == language)
    if not runtime["available"]:
        pytest.skip(f"{language} Docker runtime unavailable")
    sources = {
        "python": "print(int(input()) * 2)",
        "c": '#include <stdio.h>\nint main(void){long long x; if(scanf("%lld",&x)==1) printf("%lld\\n",x*2); return 0;}',
        "cpp": '#include <iostream>\nint main(){long long x; std::cin>>x; std::cout<<x*2<<"\\n";}',
        "csharp": "using System; class Program {static void Main(){long x=long.Parse(Console.ReadLine()!);Console.WriteLine(x*2);}}",
        "java": "import java.util.Scanner; public class Main {public static void main(String[] args){long x=new Scanner(System.in).nextLong();System.out.println(x*2);}}",
    }
    result = execute(
        language,
        [{"path": runtime["file"], "content": sources[language]}],
        [{"stdin": "42\n", "expected": "84"}, {"stdin": "-7\n", "expected": "-14"}],
    )
    assert result["passed"], result


def test_python_multiple_files():
    if not next(r for r in runtime_status()["languages"] if r["id"] == "python")["available"]:
        pytest.skip("Python Docker runtime unavailable")
    result = execute(
        "python",
        [
            {"path": "main.py", "content": "from helper import twice\nprint(twice(9))"},
            {"path": "helper.py", "content": "def twice(n): return 2*n"},
        ],
        [{"stdin": "", "expected": "18"}],
    )
    assert result["passed"], result
