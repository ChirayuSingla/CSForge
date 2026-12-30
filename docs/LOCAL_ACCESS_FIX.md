# Local access repair — 13 December 2026

The reported unreachable site had no process listening on local port 8000. The prior launcher tied Uvicorn to a console lifetime; a saved URL cannot reach an application whose server has stopped.

The default launcher now starts a detached background process, waits for readiness, writes diagnostics to `data/local/csforge-server.log`, and reuses an existing healthy CSForge instance. A file lock serializes overlapping launches. Server PID, workspace and launch time are recorded locally. `Stop CSForge.cmd` verifies process creation time, executable, command and child identities before stopping its owned server tree. Foreground development remains available through `scripts/start.ps1` or `open-local.py --foreground`.

The frontend replaces a raw fetch failure with an actionable instruction to start CSForge and reload. The README and Windows setup instructions describe the new process lifetime. After restarting Windows, double-click `Start CSForge.cmd` again; no automatic Windows startup task was installed.

Validation: six focused launcher tests passed; Ruff checks and the TypeScript/Vite production build passed. Real Stop → Start → reuse checks passed. The launcher process exited while the server remained reachable. Health, root, Academy route and Academy API returned HTTP 200. The user's existing browser tab was refreshed and showed 100 deep lessons / 16 DSA topics at minimum, with no failed-fetch text or browser warning/error logs. The canonical bank remains at 271 questions. No database reset or restore occurred.

Actual browser capture: `docs/screenshots/local-access-restored.jpg`. The fix's source/SQLite checkpoint is recorded in `docs/EXECUTION_PROGRESS.json`. The separate content roadmap remains unchanged.
