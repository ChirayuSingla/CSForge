import shutil
import subprocess
from time import monotonic

LANGUAGES = {
    "c": {
        "label": "C",
        "file": "main.c",
        "monaco": "c",
        "tool": "gcc",
        "standard": "C17",
        "image": "csforge-c:local",
        "install": "Build the C runtime: docker build -f execution/docker/c.Dockerfile -t csforge-c:local .",
        "template": '#include <stdio.h>\n\nint main(void) {\n    printf("Hello, CSForge!\\n");\n    return 0;\n}\n',
    },
    "cpp": {
        "label": "C++",
        "file": "main.cpp",
        "monaco": "cpp",
        "tool": "g++",
        "standard": "C++20",
        "image": "csforge-cpp:local",
        "install": "Build the C++ runtime: docker build -f execution/docker/cpp.Dockerfile -t csforge-cpp:local .",
        "template": '#include <iostream>\n\nint main() {\n    std::cout << "Hello, CSForge!\\n";\n    return 0;\n}\n',
    },
    "csharp": {
        "label": "C#",
        "file": "Program.cs",
        "monaco": "csharp",
        "tool": "dotnet",
        "standard": ".NET 8",
        "image": "csforge-csharp:local",
        "install": "Build the C# runtime: docker build -f execution/docker/csharp.Dockerfile -t csforge-csharp:local .",
        "template": 'using System;\n\nclass Program {\n    static void Main() {\n        Console.WriteLine("Hello, CSForge!");\n    }\n}\n',
    },
    "python": {
        "label": "Python",
        "file": "main.py",
        "monaco": "python",
        "tool": "python",
        "standard": "Python 3.12",
        "image": "csforge-python:local",
        "install": "Build the Python runtime: docker build -f execution/docker/python.Dockerfile -t csforge-python:local .",
        "template": 'def main():\n    print("Hello, CSForge!")\n\n\nif __name__ == "__main__":\n    main()\n',
    },
    "java": {
        "label": "Java",
        "file": "Main.java",
        "monaco": "java",
        "tool": "javac",
        "standard": "OpenJDK 17",
        "image": "csforge-java:local",
        "install": "Build the Java runtime: docker build -f execution/docker/java.Dockerfile -t csforge-java:local .",
        "template": 'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello, CSForge!");\n    }\n}\n',
    },
}

_cached = None
_cached_at = 0


def runtime_status(refresh=False):
    global _cached, _cached_at
    if _cached and not refresh and monotonic() - _cached_at < 30:
        return _cached
    docker = shutil.which("docker")
    ready = False
    if docker:
        try:
            result = subprocess.run(
                [docker, "info", "--format", "{{.OSType}}"], capture_output=True, text=True, timeout=5
            )
            ready = result.returncode == 0 and result.stdout.strip() == "linux"
        except (OSError, subprocess.TimeoutExpired):
            pass
    languages = []
    for key, item in LANGUAGES.items():
        available = False
        if ready:
            try:
                check = subprocess.run([docker, "image", "inspect", item["image"]], capture_output=True, timeout=5)
                available = check.returncode == 0
            except (OSError, subprocess.TimeoutExpired):
                pass
        languages.append({"id": key, **item, "host_detected": bool(shutil.which(item["tool"])), "available": available})
    _cached = {
        "docker_installed": bool(docker),
        "docker_ready": ready,
        "languages": languages,
        "message": "Linux container engine ready."
        if ready
        else "Start Docker Desktop with Linux containers, then build the CSForge runtime images. Host compilers are never used to run submitted code.",
    }
    _cached_at = monotonic()
    return _cached
