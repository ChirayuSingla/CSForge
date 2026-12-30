# CSForge

CSForge is a local Windows workspace for studying computer science and preparing for technical interviews. Work through a lesson, write code in the Monaco editor and submit an exercise for grading. SQLite saves your projects, attempts, notes and study plan on your machine. Optional AI features are off by default.

[Run on Windows](#run-on-windows) | [Explore the workspace](#what-you-can-do) | [Architecture](#architecture) | [Screenshots](#screenshots) | [Curriculum coverage](docs/CONTENT_COVERAGE.json)

![Study desk with a suggested topic, two planned study blocks and the seven-day activity chart](docs/screenshots/study-desk.png)

**Try it in two minutes.** Open the suggested topic, take an assessment and return to the dashboard. Add a 25-minute study block and mark it complete. Compare the planner count with your XP history. Press Ctrl+K, search for `binary search` and press Enter to open the first match. These steps work with Docker off.

**What counts as a solve?** A question counts once when your code passes its current judge tests. If the contract or fixtures change, the earlier pass stays in your history and the problem returns to the revision list in Practice. Solving the revised question updates progress while preserving the first-pass XP rule.

**Curriculum coverage.** The catalog contains 348 topics, 100 deep lessons, 271 canonical coding problems and 27 database exercises. Of those topics, 258 still lack a deep lesson or the required DSA practice minimum. See the [coverage audit](docs/CONTENT_COVERAGE.json), [topic backlog](docs/INCOMPLETE_TOPICS.md) and [latest batch](docs/DSA_BATCH_07.md).

## What changed

- **Study desk.** The earliest due review comes first. When nothing is due, the dashboard suggests a weak topic, an introductory Big-O assessment or a practice problem based on your scores. Reviews follow the timezone saved in Settings.
- **Preparation plans.** Scheduling skips unpublished lessons before assigning dates. In a seeded workspace with 19 companies, the company list went from 248 SQL reads to 4. [Measurement details](docs/ENGINEERING_REVIEW.md#measured-database-work)
- **Search.** Ctrl+K ranks exact titles above prefixes and other matches across lessons, problems, companies and saved projects. Enter opens the first result. [Search screenshot](docs/screenshots/workspace-search.png)
- **Academy.** New lessons cover [linked lists, stacks and queues](docs/DSA_BATCH_06.md) and [deques](docs/DSA_BATCH_07.md). A shared exercise has one identity across its lesson and Practice, so switching views preserves your saved solution and first-pass reward.

The Docker-enabled suite collected 423 tests. The first run passed 422. After correcting the planner test fixture, all 74 tests in the affected rerun passed. The [verification record](docs/VERIFICATION.md) covers runtime, browser and fresh-install checks.

[Engineering review and measured query counts](docs/ENGINEERING_REVIEW.md) | [API examples](docs/API.md) | [Verification](docs/VERIFICATION.md)

## Run on Windows

Install Python 3.10 or later, Node.js 22 or later, npm and Git. From PowerShell, clone the repository and run the setup script once. If you already have the source, start in the repository root and run only the setup command.

```powershell
git clone https://github.com/ChirayuSingla/CSForge.git
cd CSForge
.\scripts\setup.ps1
```

After setup, double-click **Start CSForge.cmd** to open the app in your default browser. Closing the tab leaves the background server running. **Stop CSForge.cmd** stops the server started by this launcher. The normal workspace uses `data/local/csforge.db`. AI features are opt-in.

For a foreground server, run `.\scripts\start.ps1` and open [http://127.0.0.1:8000](http://127.0.0.1:8000). Ctrl+C stops that process. Setup installs dependencies and builds the frontend. Later starts work offline.

If PowerShell execution policy blocks scripts, run the equivalent commands in the [Windows guide](docs/WINDOWS.md). No policy change is required.

For code submissions and database exercises, start Docker Desktop in Linux container mode. Build the five language images and the database image once.

```powershell
.\scripts\build-runtimes.ps1
.\scripts\build-databases.ps1
```

Use **Code Lab → Refresh** to detect the images. Build downloads require internet access and several GB of free disk space. Missing Docker or images produce an actionable error; there is no host-execution fallback.

## What you can do

| Workspace | Delivered behavior |
| --- | --- |
| Dashboard | Due reviews, score-based suggestions, daily planner, XP history, current-version solves and personal goals |
| Code Lab | C, C++, C#, Python, Java selection; persistent multiple-file projects; imports, rename/delete, snapshots; Monaco syntax support; Python formatting and static review; colored line findings; original/proposed diff; explicit safe-fix application and undo; original-versus-proposed test runs; compiler/runtime output |
| Learning Academy | 13 academic paths and five language academies, 80 modules, 348 topics; 100 reviewed deep lessons plus 26 preserved introductions; every OS, networks, DBMS and ML topic has a deep chapter; twelve stages, runnable examples, embedded exercises, real grading and revision |
| LeetCode Practice | 271 canonical questions: 154 original standalone problems, 28 attributed MIT-licensed Exercism adaptations and 89 chapter exercises shared with lessons; sixteen DSA topics meet 5/5/5; topic/difficulty/status filters, progressive hints, reference derivations, saved projects and private judge fixtures |
| Database Playground | Real SQLite and MongoDB execution in isolated containers; seeded data, persistent workspace snapshots, query history, schema/results, 16 SQL and 11 MongoDB graded exercises; real indexes and transactions |
| Company Intelligence | 19 named personal workspaces, custom companies, role/source/date/reliability fields, editable preparation topics, target selection, comparison, transparent assessed plan coverage, and scheduled study blocks |
| Interview Arena | Nine conversation focus areas, offline guided follow-ups, optional adaptive AI interviews, timed coding assessments with server deadlines, saved transcripts and feedback |
| Shared tools | Global search (Ctrl+K), personal notes, dark/light themes, local JSON export, validated transactional restore, interactive API documentation |

No official LeetCode content is copied or scraped. Company names identify your targets; default profiles make no verified hiring claims. Guided interview keyword feedback is a reflection aid rather than a correctness score.

## Optional AI

Copy `.env.example` to `.env`, fill in your provider, and restart the backend:

```dotenv
CSFORGE_AI_ENABLED=true
CSFORGE_AI_BASE_URL=https://your-compatible-provider.example/v1
CSFORGE_AI_MODEL=your-model
CSFORGE_AI_API_KEY=your-key
```

The provider must support the OpenAI-compatible `POST /chat/completions` protocol and JSON object mode for review/evaluation. A local compatible server can use `http://127.0.0.1:11434/v1` and an empty API key. Endpoint configuration is server-side; remote endpoints require HTTPS. Keys are never returned to the browser or included in application backups.

AI can review code, teach, ask interview questions, provide Socratic hints, and explain translations among the five languages. Translation is currently text output; it does not automatically create or validate an equivalent project. AI suggestions are labeled unverified, remain separate from saved source, and require explicit application. No external API calls were made during development verification; provider behavior is covered with a local mock transport.

## Development

Terminal 1, from the repository root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

Terminal 2, also from the repository root:

```powershell
npm.cmd --prefix frontend run dev
```

Open [http://127.0.0.1:5173](http://127.0.0.1:5173). Vite proxies `/api` to FastAPI. The production build is served directly by FastAPI on port 8000.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check backend tests execution scripts
.\.venv\Scripts\python.exe scripts/validate-content.py --strict
npm.cmd --prefix frontend run build
```

The runtime tests explicitly skip unavailable Docker images. A green test run with skipped runtimes is not evidence that those languages or database engines executed. See [verification](docs/VERIFICATION.md) for actual results and browser checks. `requirements-lock.txt` records the tested Windows Python environment; `frontend/package-lock.json` locks frontend dependencies. `python scripts/validate-content.py` audits content structure and links without changing personal data.

Existing installations upgrade their schema automatically on restart. Migration 0003 adds publication metadata and a candidate-revision table, for 29 application tables. Reviewed content changes archive prior versions and preserve personal records. Backup version 3 includes publication history; versions 1 and 2 upgrade transactionally. Restart the backend after source changes and rebuild the frontend.

To author and publish a new pack, supply substantive chapter text, worked fixtures, counterexamples, references and a complete exercise solution. Format its source before review because generated console programs include that exact source. Then run:

```powershell
.\.venv\Scripts\python.exe scripts/review-content.py
.\.venv\Scripts\python.exe scripts/validate-content.py --strict --output docs/CONTENT_COVERAGE.json
.\.venv\Scripts\python.exe scripts/publish-local-content.py
.\.venv\Scripts\python.exe scripts/sync-content-status.py
```

Review executes examples and answer fixtures in the isolated runtimes and records exact-hash certificates. Publication backs up the configured local database and verifies personal-record fingerprints. Missing or failed certificates leave candidates unpublished and retain the previous published revision. This is automated validation, not a claim of expert editorial review. The strict audit rejects new topic gaps; [recorded existing debt](docs/CONTENT_BACKLOG.json) is removed only when content and practice requirements are met.

The [execution manifest](docs/EXECUTION_PROGRESS.json) records batch checks and failures. After publication and browser verification, `scripts/checkpoint-content.py --name <batch-id>` saves a source archive, an online SQLite snapshot and SHA-256 manifests under ignored `data/local/checkpoints/`. It records completion only after those files exist; it does not require a Git commit or include secrets.

## Back up and restore

In **Settings**, select **Export backup**. Store the JSON privately. The server reads all tables in one snapshot and validates the result before download. Compact UTF-8 JSON must fit within 10,000,000 bytes. For larger workspaces, stop CSForge and copy the complete `data/local/` directory while the server is stopped.

**Restore backup** checks the file and asks for confirmation. Export your current workspace first. Confirming replaces the local records, including edits made since the backup. The server validates the data again before replacement. The browser refreshes after a successful restore.

## Architecture

React and TypeScript handle the study planner, browser navigation and editor. The Monaco editor loads when you open a project. FastAPI validates commands with Pydantic before SQLAlchemy writes to SQLite. SQLite keeps setup simple for one learner. Docker provides isolated language and database processes for exercises that need execution. External AI is optional and disabled by default.

```mermaid
flowchart LR
  UI[React + TypeScript + Monaco] -->|loopback HTTP| API[FastAPI modular API]
  API --> DB[(SQLite / SQLAlchemy / Alembic)]
  API --> Learning[Assessment + revision + analytics]
  API --> Static[Python AST + isolated Ruff checks]
  API --> Runner[Bounded execution queue]
  Runner --> Containers[Disposable Docker language runtimes]
  API -. explicit AI request .-> Provider[Optional compatible local or remote LLM]
```

The database lives under `data/local/` by default and is excluded from Git. Projects and versions are database records; temporary execution files are copied to a dedicated, read-only container source mount. No user code runs on the FastAPI host. See [architecture and schema](docs/ARCHITECTURE.md), [API guide](docs/API.md), and [security](docs/SECURITY.md).

## Screenshots

The desktop, mobile and search views use an isolated QA database with sample study blocks and assessment data.

[Phone layout](docs/screenshots/study-desk-mobile.png) | [Workspace search](docs/screenshots/workspace-search.png)

![Search results for binary topics and practice problems](docs/screenshots/workspace-search.png)

![Original and suggested Python code in the actual Monaco diff editor](docs/screenshots/code-review.jpg)

Additional views include [the academy](docs/screenshots/academy.jpg), [private test judging](docs/screenshots/practice-judge.jpg) and [light mode](docs/screenshots/settings-light.jpg).

## Limits and next steps

The academy includes the full eight-stage DSA topic outline, but many advanced topics are marked **planned**. The current simulations are authored traces rather than general algorithm simulators. Code execution is batch stdin/stdout, with no shell or debugger. Python has AST/Ruff checks; other languages have compiler diagnostics and optional AI review, without language servers. Memory measurements are unavailable and shown as such. This release has .NET 8, Python 3.12, C17, C++17/20, and OpenJDK 17 images; Java 21 is future work.

Further work includes deeper lessons and simulations, a larger difficulty-balanced problem bank, legitimate activity import, sourced role research and company-question reports, richer adaptive assessment, multi-question coding rounds, a debugger, and independently verified AI integrations. See the [roadmap and acceptance status](docs/STATUS.md).

## License and attribution

Original code and original educational content are available under the [MIT License](LICENSE). Adapted practice material and bundled runtime components retain their own license terms; see [third-party notices](NOTICE.md) and the files in `licenses/`.
