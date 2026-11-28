"""Runs INSIDE a disposable Linux container. Not a host execution entry point."""

import json
import os
import resource
import shutil
import signal
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path("/workspace")


def limits(file_limit):
    resource.setrlimit(resource.RLIMIT_FSIZE, (file_limit, file_limit))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def run(command, stdin="", timeout=4):
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        started = time.perf_counter()
        process = subprocess.Popen(
            command,
            cwd=ROOT,
            stdin=subprocess.PIPE,
            stdout=out,
            stderr=err,
            env={
                "PATH": os.environ["PATH"],
                "HOME": "/workspace",
                "DOTNET_CLI_HOME": "/workspace",
                "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
                "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1",
                "DOTNET_NOLOGO": "1",
                "DOTNET_GCHeapHardLimit": "0x10000000",
                "DOTNET_PROCESSOR_COUNT": "1",
                "DOTNET_EnableDiagnostics": "0",
                "DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE": "true",
                "MSBuildEnableWorkloadResolver": "false",
                "XDG_RUNTIME_DIR": "/workspace/.runtime",
                "LANG": "C.UTF-8",
            },
            # CoreCLR reserves a sparse memory-backed double-mapping file for
            # JIT code. Limit actual memory and writable filesystems through
            # Docker, without restricting the sparse JIT reservation size.
            preexec_fn=lambda: limits(
                resource.RLIM_INFINITY if command[0] == "dotnet" else (32_000_000 if timeout > 4 else 262144)
            ),
            start_new_session=True,
        )
        timed_out = False
        try:
            process.communicate(stdin.encode(), timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate()
        elapsed = round((time.perf_counter() - started) * 1000, 2)
        out.seek(0)
        err.seek(0)
        stdout = out.read(65537)
        stderr = err.read(65537)
        return {
            "stdout": stdout[:65536].decode(errors="replace"),
            "stderr": stderr[:65536].decode(errors="replace"),
            "exit_code": process.returncode,
            "timed_out": timed_out,
            "elapsed_ms": elapsed,
            "memory_kb": None,
            "output_truncated": len(stdout) > 65536 or len(stderr) > 65536,
        }


def main():
    payload = json.load(__import__("sys").stdin)
    (ROOT / ".runtime").mkdir(mode=0o700, exist_ok=True)
    # Bind mounts originate on Windows. Copy contents, not directory ownership
    # or mode metadata onto the root-owned tmpfs mount.
    for source in Path("/source").rglob("*"):
        destination = ROOT / source.relative_to("/source")
        if source.is_dir():
            destination.mkdir(parents=True, exist_ok=True)
        elif source.is_file():
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
    language = payload["language"]
    build = None
    if language == "python":
        command = [
            "python3",
            "-I",
            "-c",
            "import runpy,sys; sys.path.insert(0, '/workspace'); runpy.run_path('main.py', run_name='__main__')",
        ]
    elif language in ("c", "cpp"):
        sources = sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob("*.c" if language == "c" else "*.cpp"))
        compiler = "gcc" if language == "c" else "g++"
        standard = "c17" if language == "c" else ("c++17" if payload.get("standard") == "c++17" else "c++20")
        build = run([compiler, f"-std={standard}", "-O2", "-Wall", "-Wextra", *sources, "-o", "program"], timeout=20)
        command = ["./program"]
    elif language == "java":
        sources = sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob("*.java"))
        build = run(["javac", "-J-Xmx256m", *sources], timeout=20)
        command = ["java", "-Xmx128m", "-XX:ActiveProcessorCount=1", "Main"]
    else:
        (ROOT / "NuGet.Config").write_text("<configuration><packageSources><clear /></packageSources></configuration>")
        (ROOT / "Program.csproj").write_text(
            '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings><Nullable>enable</Nullable></PropertyGroup></Project>'
        )
        build = run(
            [
                "dotnet",
                "build",
                "Program.csproj",
                "-o",
                "out",
                "--nologo",
                "--verbosity",
                "quiet",
                "--ignore-failed-sources",
                "--disable-build-servers",
                "-p:UseSharedCompilation=false",
                "-p:NuGetAudit=false",
            ],
            timeout=20,
        )
        command = ["dotnet", "out/Program.dll"]
    if build and (build["exit_code"] != 0 or build["timed_out"]):
        return {
            "compilation": build,
            "tests": [],
            "passed": False,
            "measurement": "Wall clock per process; memory is unavailable.",
        }
    results = []
    for case in payload["tests"]:
        result = run(command, case.get("stdin", ""))
        expected = case.get("expected")
        result["expected"] = expected
        result["passed"] = (
            result["exit_code"] == 0
            and not result["timed_out"]
            and not result["output_truncated"]
            and (expected is None or result["stdout"].strip() == expected.strip())
        )
        results.append(result)
    return {
        "compilation": build,
        "tests": results,
        "passed": all(t["passed"] for t in results),
        "measurement": "Measured wall clock per program process, including language startup, excluding compilation and Docker startup. Memory is unavailable. Not an algorithmic complexity estimate.",
    }


try:
    print(json.dumps(main()))
except Exception as exc:
    print(json.dumps({"passed": False, "tests": [], "error": f"Runner setup failed: {type(exc).__name__}: {exc}"}))
