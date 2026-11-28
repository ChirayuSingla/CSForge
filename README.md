# CSForge

**A personal, local-first workspace for learning computer science and preparing for technical interviews.**

CSForge combines a persistent learning dashboard, a Monaco coding workspace, an attributed practice library, an interactive academy, personal company preparation plans, and interview practice. It runs on Windows without registration, subscriptions, or cloud hosting. SQLite stores your work locally. External AI is optional and disabled by default.

This is the **v0.2 learning engine with reviewed content batches**. It includes a versioned curriculum, reviewed lesson publication, embedded judged exercises and real database playgrounds. The full course request remains partially delivered: 262 of 348 topics still lack a deep lesson or the required DSA practice minimum. The [latest batch report](docs/DSA_BATCH_05.md), [exact incomplete-topic list](docs/INCOMPLETE_TOPICS.md) and [coverage audit](docs/CONTENT_COVERAGE.json) record the actual content available.

## Run on Windows

Prerequisites: Python 3.10+, Node.js 22+, npm, and optionally Docker Desktop with the Linux container engine for running submitted programs. Host GCC/.NET/Java installations are detected for information; submitted code is always executed in containers.

From PowerShell in this repository:

```powershell
.\scripts\setup.ps1
.\scripts\start.ps1
```

Open **[http://127.0.0.1:8000](http://127.0.0.1:8000)**. Stop with Ctrl+C. Setup installs dependencies and builds the frontend; subsequent starts do not require reinstalling dependencies or an internet connection.

If PowerShell execution policy blocks scripts, run the equivalent commands in the [Windows guide](docs/WINDOWS.md). No policy change is required.

For isolated code execution, start Docker Desktop, then build the five runtime images once:

```powershell
.\scripts\build-runtimes.ps1
.\scripts\build-databases.ps1
```

Use **Code Lab → Refresh** to detect the images. Build downloads require internet access and several GB of free disk space. Missing Docker or images produce an actionable error; there is no host-execution fallback.

## What you can do

| Workspace | Delivered behavior |
| --- | --- |
| Dashboard | Real XP, level, daily streak, weekly XP chart, solved counts, assessed proficiency, configurable goals, study planner, revision queue, assessment-based recommendations, history, and milestone badges |
| Code Lab | C, C++, C#, Python, Java selection; persistent multiple-file projects; imports, rename/delete, snapshots; Monaco syntax support; Python formatting and static review; colored line findings; original/proposed diff; explicit safe-fix application and undo; original-versus-proposed test runs; compiler/runtime output |
| Learning Academy | 13 academic paths and five language academies, 80 modules, 348 topics; 96 reviewed deep lessons plus 26 preserved introductions; every OS, networks, DBMS and ML topic has a deep chapter; twelve stages, runnable examples, embedded exercises, real grading and revision |
| LeetCode Practice | 221 canonical questions: 108 original standalone problems, 28 attributed MIT-licensed Exercism adaptations and 85 chapter exercises shared with lessons; twelve DSA topics meet 5/5/5; topic/difficulty/status filters, progressive hints, reference derivations, saved projects and private judge fixtures |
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

Terminal 2:

```powershell
cd frontend
npm.cmd run dev
```

Open [http://127.0.0.1:5173](http://127.0.0.1:5173). Vite proxies `/api` to FastAPI. The production build is served directly by FastAPI on port 8000.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check backend tests execution/runner.py
cd frontend
npm.cmd run build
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

## Architecture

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

Screenshots in `docs/screenshots/` are captured from the actual local application during verification. Populated example projects and completion evidence belong to a separate QA database, not claimed personal learning progress. The personal database remains unchanged by those tests.

![The clean local dashboard](docs/screenshots/dashboard.jpg)

![Original and suggested Python code in the actual Monaco diff editor](docs/screenshots/code-review.jpg)

More actual views: [academy](docs/screenshots/academy.jpg), [hidden-test judging](docs/screenshots/practice-judge.jpg), [light theme](docs/screenshots/settings-light.jpg), and [mobile layout](docs/screenshots/dashboard-mobile.jpg).

## Limits and next steps

The academy includes the full eight-stage DSA topic outline, but many advanced topics are marked **planned**. The current simulations are authored traces rather than general algorithm simulators. Code execution is batch stdin/stdout, with no shell or debugger. Python has AST/Ruff checks; other languages have compiler diagnostics and optional AI review, without language servers. Memory measurements are unavailable and shown as such. This release has .NET 8, Python 3.12, C17, C++17/20, and OpenJDK 17 images; Java 21 is future work.

Further work includes deeper lessons and simulations, a larger difficulty-balanced problem bank, legitimate activity import, sourced role research and company-question reports, richer adaptive assessment, multi-question coding rounds, a debugger, and independently verified AI integrations. See the [roadmap and acceptance status](docs/STATUS.md).

## License and attribution

Original code and original educational content are available under the [MIT License](LICENSE). Adapted practice material and bundled runtime components retain their own license terms; see [third-party notices](NOTICE.md) and the files in `licenses/`.
