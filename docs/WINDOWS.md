# Windows installation and runtime setup

After the one-time setup, double-click `Start CSForge.cmd` in the project folder. It starts the loopback server, waits for it to be ready, and opens http://127.0.0.1:8000 in your default browser. The server runs in the background after the launcher exits. Double-click `Stop CSForge.cmd` to stop it. After a Windows restart, launch it again before opening a bookmarked local URL. Opening an already running instance does not start a second server. ChatGPT, Codex, GPT login and API keys are not required. The launcher works with spaces in the project path. Stop verifies the recorded PID, creation time, executable and command before stopping only its own server; its PowerShell policy override applies to that process only. Startup errors are saved in `data/local/csforge-server.log`. The manual foreground commands below still stop with Ctrl+C.

Use Python 3.10 or newer and Node 22 or newer from their official distributions. The tested development machine has Python 3.10 and Node 22.16. Docker Desktop is needed only to execute submitted programs. Use its Linux container engine, usually backed by WSL2. There is no need to install GCC, .NET, or Java directly on Windows for CSForge's container execution.

## Manual setup

If PowerShell scripts are restricted, these commands work without changing execution policy:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
cd frontend
npm.cmd ci
npm.cmd run build
cd ..
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

The application is available at http://127.0.0.1:8000. API docs are at http://127.0.0.1:8000/docs. Ctrl+C stops the process. Run from the repository root so `.env` and default relative paths remain predictable. The example `.env` is optional.

## Runtime images

Start the installed Docker Desktop application. Confirm `docker info --format '{{.OSType}}'` prints `linux`. Then run:

```powershell
docker compose --profile runtimes build
```

This only builds images. Do not use `docker compose up` to run the application: these services describe execution images, while FastAPI creates each restricted temporary container itself.

| Language | Runtime | Required entry file | Behavior |
| --- | --- | --- | --- |
| C | Debian GCC / C17 | `main.c` by convention | Compiles all `.c` files into one executable |
| C++ | Debian G++ / C++17 or C++20 | `main.cpp` by convention | Compiles all `.cpp` files; choose standard in editor |
| C# | .NET SDK 8 | `Program.cs` by convention | Generates its own project file and compiles `.cs` files; no external packages |
| Python | Python 3.12 | `main.py` | Isolated interpreter mode with the temporary workspace explicitly on the module path for sibling imports |
| Java | OpenJDK 17 | `Main.java`, public `Main` entry class | Compiles all `.java` files and starts `Main`; default-package projects supported |

Five images are named `csforge-c:local`, `csforge-cpp:local`, `csforge-csharp:local`, `csforge-python:local`, and `csforge-java:local`. Images are never implicitly pulled while running a program. After changing `execution/runner.py` or a Dockerfile, rebuild images and click Refresh in Code Lab.

Each program reads its test input from stdin and writes its answer to stdout. It cannot install dependencies from the network. For custom projects, put the desired input in Code Lab's input panel. For practice, write a full stdin/stdout program matching the displayed contract, then Submit to use all judge cases.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Docker engine unavailable | Start Docker Desktop, wait for the Linux engine, and refresh runtimes |
| Editor ready but runner unavailable | Build the image using the command in Code Lab or the all-runtime script |
| Site cannot be reached / connection failed | Double-click `Start CSForge.cmd`, wait for startup, then reload http://127.0.0.1:8000. If startup fails, inspect `data/local/csforge-server.log` |
| Address already in use | The launcher reuses a healthy CSForge instance. Use `Stop CSForge.cmd` for its managed server or Ctrl+C for a manual foreground server |
| AI unavailable | Check `.env`, model, provider compatibility, and key; restart backend |
| Formatter unavailable | Install Python dependencies into the same `.venv` used by the backend |
| Imported project rejects a filename | Use relative, traversal-free paths with supported source/text extensions |
| C# or Java compilation fails | Inspect compiler output; keep the documented entry class and avoid unsupported external packages |
| Backup exceeds restore limit | JSON export and restore support 10 MB of compact UTF-8 data. For larger workspaces, stop CSForge and copy the complete `data/local/` folder to private storage. |

Defaults intentionally bind to loopback. This application has no network-user authentication and should not be exposed on a LAN or the public internet.

## Learning-engine upgrade and databases

Rebuild the frontend and restart the backend after updating an existing installation. Startup applies additive migration 0002, preserves old records and seeds versioned content. The new academic and language catalog opens through Learning Academy; Code Lab has five “Learn” links. Legacy introductions remain accessible within their topics.

SQLite uses the Python runtime image. Build MongoDB separately:

```powershell
.\scripts\build-databases.ps1
# Equivalent: docker compose --profile databases build mongodb
```

Open Database Playground, create a SQL or MongoDB workspace, and run a free query to load the sample dataset. SQL is SQLite syntax; MongoDB commands are structured JSON operations. Graded exercises run against clean fixtures and do not overwrite your personal dataset. A missing image returns its build command. MongoDB requires additional Docker VM memory and disk space for its image; it exposes no host database port.

For independent UI QA, set `CSFORGE_DATABASE_URL` to a different SQLite path before starting Uvicorn. If port 8000 is occupied, run the QA backend on 8001 and set `CSFORGE_API_PROXY=http://127.0.0.1:8001` in the Vite terminal. The usual application still defaults to port 8000. Do not restore or reset the personal database just to remove QA records.
