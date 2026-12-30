# Verification record

## Workspace engineering review

Use the [engineering review](ENGINEERING_REVIEW.md) for the rationale, SQL counts, limitations and code walkthrough. The screenshots and restore checks used a QA database populated with two sample planner tasks and a Big-O assessment. No personal progress is included.

| Check | Observed result |
| --- | --- |
| Setup in a separate temporary checkout | The Windows setup script created a virtual environment, installed Python dependencies, ran `npm ci` and built the UI. A second clean install used the updated lockfile. `pip check` found no broken requirements. |
| Dependency audit | The first npm install reported four advisories. Compatible lockfile updates followed by npm install and audit reported zero. No new runtime dependencies were added to the project. |
| Full Docker suite | The full run collected 423 cases. 422 passed and the new planner fixture failed because both chosen lessons were available. I made the unavailable lesson explicit in the fixture. The Docker-enabled rerun passed all 74 cases across workspace, Code Lab, publication, learning engine, shared exercises and deques, including the corrected case. Across these runs all 423 distinct cases passed. |
| Runtime scope | The suite exercised Python, C, C++, C#, Java, SQL and MongoDB using the preinstalled local images. A separate sandboxed run skipped 331 tests without Docker access. AI tests used the local mocked transport. |
| Fresh environment | 47 tests passed across workspace, Code Lab and learning-engine modules. The dependency versions selected from the Python ranges produce upstream deprecation warnings in the test client. |
| Static checks | Ruff passed across backend, tests, execution and scripts. The strict curriculum audit passed structural and publication checks. Coverage remains partial. |
| Production frontend | TypeScript and Vite passed. Main JS measured 846.15 kB and the separately loaded editor 3,334.81 kB before gzip. |
| Responsive layout | Chrome fitted the dashboard at viewport widths of 320, 390, 768, 1024 and 1440 CSS pixels. Also checked the light theme, sidebar navigation and the dark theme. |
| Search | Ctrl+K focused the search input. Changing terms cleared previous links. Escape closed the dialog. A simulated 503 surfaced an error. The next search opened the matching company with Enter. |
| Study planner and academy | Added and completed a block, reloaded the page, verified persistence and removed the test block. A 20% sample assessment changed the dashboard to suggest revisiting Big-O. The link opened the correct topic. |
| Backup | Exported a 5,236,275-byte JSON download, cancelled after validation, selected the same file again, accepted replacement and verified planner persistence. An unsupported file produced a visible validation error. |
| Application source checks | The snapshot transaction, Unicode size boundaries, query count, curriculum count, current judge signature and timezone tests are in the repository. |

### Reproduce the checks

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m ruff check backend tests execution scripts
.\.venv\Scripts\python.exe scripts/validate-content.py --strict
.\.venv\Scripts\python.exe -m pytest tests -q -rs
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
```

For runtime acceptance, start Docker Desktop in Linux container mode and follow [the image setup](../README.md#run-on-windows) first. The default CI job can skip image-dependent cases. Run the [workspace regression tests](../tests/test_workspace.py) to reproduce the company query budget and snapshot assertions.

### Browser checks on a fresh database

Run these commands in a separate terminal after building the UI. Run from the repository root with the normal server and Vite stopped. The QA directory is ignored by Git.

```powershell
$qaPath = Join-Path $PWD ("test-results/browser-" + [guid]::NewGuid().ToString("N"))
$env:CSFORGE_DATA_DIR = $qaPath
$env:CSFORGE_DATABASE_URL = "sqlite:///$qaPath/browser.db"
$env:CSFORGE_AI_ENABLED = "false"
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 5173
```

Open [the QA workspace](http://127.0.0.1:5173). Confirm the fresh planner is empty before creating records. Create a note, download a backup, edit the note and open the file twice. Cancel the first replacement and verify the edit. Approve the second replacement and verify the saved text. Import `{}` and verify the error and retained note. Close the QA server with Ctrl+C and close its PowerShell window afterward.

## Local availability repair: 13 December 2026

Six launcher tests, Ruff and the frontend production build passed. Real background startup, ownership-checked stop and reuse passed. The server remains running after the launcher exits. Local root, Academy, health and catalog endpoints returned HTTP 200; the existing browser tab reloaded successfully with no failed-fetch text or warning/error logs. Current published coverage remains 100 deep lessons / 271 canonical questions. No database reset or restore. See [local access fix](LOCAL_ACCESS_FIX.md) and `local-access-restored.jpg`.

## Deque publication and clean C# compiler: 11 December 2026

**10 new targeted tests passed, zero skipped**, bringing this continuation to 40 distinct affected checks. They cover independent middle/deck models, exhaustive eligible index subsets, nonlinear-budget brute force, randomized four-endpoint rings, five negative starters and canonical/private-safe API mappings. Initial review: 16 changed records, 355 unchanged certificates reused, 19 successful executions. Browser-discovered nullable cast warning corrected and re-reviewed with six targeted executions. All 100 lesson / 271 question certificates now match. Ruff lint/format passed for 122 files; strict/hash/debt and whitespace checks passed. No frontend rebuild was needed.

The actual C# browser starter failed at capacity three, passed at capacity one, and after two Monaco corrections passed six fixtures with four private outputs withheld. Compiler result: zero warnings/errors, with the known nonfatal .NET workload notice. A 100% assessment and real QA restart retained exact 798-byte source SHA `ec314227825684a0eb22d48e779eaa4168607054556637c253483f5409e5770e`, revision-2 evidence and one completed unit. No browser warning/error logs or horizontal overflow. Actual screenshots: `deque-07-csharp-graded.jpg`, `deque-07-persisted.jpg`, `deque-07-local-academy.jpg`.

All personal-table fingerprints remained unchanged; integrity/FK checks passed. Corrective backup: `pre-content-publication-csforge-20261211-191809-661158.db`. Real backup validation accepted 1,860 records / 7,810,125 bytes without restoring. Actual coverage: 100 deep lessons, 26 introductions, 271 canonical questions, 16 DSA topics at minimum; 258 incomplete topics including 47 DSA. The personal app remains available on port 8000 without GPT login. See [batch 07](DSA_BATCH_07.md) and [checkpoint manifest](EXECUTION_PROGRESS.json). Historical full-suite figures below remain historical.


## Linear structures, local launcher: 11 December 2026

**30 affected tests passed, zero skipped:** 19 new independent-oracle/negative-starter/API checks and 11 existing shared-exercise/output-checker regressions. The exact-hash review approved 47 changed records; 317 earlier certificates were reused. All 15 new C/C++/C#/Python/Java lesson programs and every new question reference passed isolated execution. The draft weighted-range fixture expected 15 rather than 12; corrected and verified against independent exhaustive enumeration. Ruff lint/format (117 files), strict content checks and Git whitespace checks passed. An existing TestClient deprecation warning remains. Production frontend reused; no frontend source edits.

Separate QA browser work reproduced a duplicate-minimum failure, repaired one comparison in Monaco, passed six judge cases with four private outputs withheld, and scored 100% on assessment. A real QA restart retained identical source SHA `a3ba005da80b6579c601b1d97b76c765a280996a427e7c9fc0c2ea7863e47a76`, current revision evidence and one completed deep unit. The C list and Java ring examples passed; the queue trace advanced. No browser warnings/errors. The personal academy opened directly without login. Actual captures: `linear-06-local-academy.jpg`, `linear-06-linked-complexity.jpg`, `linear-06-stack-workspace.jpg`, `linear-06-stack-persisted.jpg`.

The local launcher was tested starting the server and reusing the same instance. Core UI/API access works without authentication or AI keys. Personal publication preserved every personal-table fingerprint and saved `pre-content-publication-csforge-20261211-180405-393215.db`; integrity/FK checks passed. Real export validation accepted 1,835 records / 7,665,162 bytes without restoring. Actual local coverage: 99 deep lessons, 26 introductions, 265 canonical questions, 15 DSA topics at minimum, 259 incomplete topics including 48 DSA. See [batch 06](DSA_BATCH_06.md) and [checkpoint manifest](EXECUTION_PROGRESS.json). Historical full-suite results below remain historical.


## Prefix-sum batch: 6 November 2026

All **96 deep lessons and 221 questions** have current exact-hash certificates. The changed-content review passed 15 records using 18 isolated executions, reusing 302 unchanged certificates. All five language implementations and fourteen new references passed. Five affected tests passed (four independent oracles and the two-stage publication/API check), bringing the five-batch unique total to 43. A test-file lint finding was fixed by formatting. Ruff, formatting, Git whitespace and strict source/debt checks passed. The existing frontend build was reused.

Actual browser QA compiled and graded a handwritten C# rectangle ledger, passed all seven tests with five private outputs withheld, and awarded first-pass 25 XP. A 100% assessment awarded first-pass 40 XP. The C# source, grade, assessment and 1 of 1 complete unit persisted after restart; topic mastery remained incomplete. Browser warning/error logs were empty. The personal catalogue displayed 96 published lessons and twelve DSA topics at the practice minimum. Personal data fingerprints, SQLite integrity and foreign-key checks passed; the backup payload validates 1,741 records / 7,496,810 bytes. See [batch 05](DSA_BATCH_05.md) and [checkpoint manifest](EXECUTION_PROGRESS.json).

## Hashing and frequency batch: 6 November 2026

All **95 deep lessons and 207 questions** have current certificates. Sixteen records passed the main changed-content review; a Windows carriage-return fixture initially failed the Python frequency reference. The parser correction passed the two-record, five-language rerun. All ten chapter implementations and all 16 new references passed isolated execution. Nine affected tests passed, bringing the four-batch total to 38 unique tests. Ruff/format and strict structure/debt gates passed. This batch reused the frontend bundle.

Browser QA confirmed the real tombstone counterexample, a one-line Monaco repair, all six passing judge cases with four private outputs withheld, and first-pass 25 XP. The repaired source and current coding evidence persisted through an actual QA restart. The frequency trace advanced and its live sample returned the expected window statistics. Browser warning/error logs were empty. Personal data remained unchanged; integrity and foreign-key checks passed. The backup API validated 1,711 records / 7,383,558 bytes. The personal DSA catalogue shows 95 deep lessons and eleven topics at the practice minimum. See [batch 04](DSA_BATCH_04.md) and [checkpoints](EXECUTION_PROGRESS.json).

## Strings batch: 6 November 2026

All **93 deep lessons and 191 questions** have current matching certificates. The main string review passed nine new/changed records with 15 isolated executions; targeted source corrections required 21 additional executions. Ten five-language chapter programs and every new/revised reference passed. Two independent oracle checks, the string API check and two previous-batch API regressions passed. Across the three batches there are 29 unique affected test passes, not a fresh full-suite run. Ruff/format and strict structural/debt gates pass. Two necessary responsive-layout production builds passed.

Actual browser QA verified worked collisions/overlaps, the C example without compiler warnings, all seven KMP judge cases, private-output withholding, first-pass 25 XP and current-revision source/evidence persistence after a real restart. The shared practice page shows the same passed attempt. Since no string assessment was submitted, the UI correctly reports 0 of 2 units complete. Desktop content/available widths match at 1,265px, and narrow content widths match at 345px; two-digit stage labels stay on one line. Browser warning/error logs were empty. Screenshots: `strings-03-collision.jpg`, `strings-03-graded.jpg`, `dsa-current-academy.jpg`.

The personal app contains 93 deep lessons, 26 introductions, 191 questions and nine DSA topics at the content minimum; 265 topics remain incomplete. Personal fingerprints and database/FK integrity passed. Its export validates 1,661 records / 7,127,454 bytes. Final prepublication backup: `pre-content-publication-csforge-20261106-213616-872138.db`. See [batch 03](DSA_BATCH_03.md) and [checkpoint manifest](EXECUTION_PROGRESS.json).

## Complexity batch: 5 November 2026

All **91 deep lessons and 186 questions** have matching review certificates. All eleven complexity chapters now support five languages. The changed-content review passed 32 records using 75 isolated executions, plus five executions for the later floor-halving correction. Sixteen affected checks passed (three new independent oracles, one new API/shared-workspace check and twelve existing checks). These overlap the earlier batch; they are not a fresh full-suite result. Ruff and strict source/debt validation passed. No frontend change or rebuild was needed.

Actual browser QA verified a handwritten insertion-count solution against all seven fixtures, hidden-output withholding, first-pass 25 XP, a 100% assessment with first-pass 40 XP, and persistence after a real restart. A C# recurrence example ran successfully in the retained Master theorem lesson. Its zero-error build included an existing nonfatal .NET workload-check notice. Browser warning/error logs were empty. Captures: `complexity-02-judged.jpg` and `complexity-02-persisted.jpg`. These records belong only to the separate QA database.

The personal database retains all personal fingerprints and passes integrity/FK checks. It contains 91 deep lessons, 26 introductions, 186 questions and eight DSA topics at the practice minimum. The synchronized audit leaves 266 incomplete topics. The final export validates 1,639 records / 6,618,965 bytes without importing records. The final prepublication backup is `pre-content-publication-csforge-20261105-234050-684744.db`. See [batch 02](DSA_BATCH_02.md) and [persistent checkpoints](EXECUTION_PROGRESS.json).

## DSA foundation batch: 5 November 2026

The first five requested DSA foundation topics are published. All 90 deep units and 170 canonical questions have matching successful exact-hash certificates. Changed-content review executed the 25 new five-language implementations and every new question's visible/private fixtures in actual isolated runtimes; unchanged certificates were reused. Within each review run an implementation already tested against a superset of the same cases is reused for its worked example.

Affected checks: **22 unique tests passed**, covering the foundation API, all five faulty loop starters, five independent mathematical/oracle checks and existing shared-assignment/output-checker behavior. The API/shared/checker subset was rerun after the practice-title response change and passed (12 tests). These reruns are not added to the unique total. The 236-test full suite below was run on 4 November; no fresh full-suite claim is made here. Ruff lint/format, strict structural/debt checks and the one necessary TypeScript/Vite production build passed. No external AI requests were made.

Browser QA used `data/local/qa-dsa-foundations-01.db` on port 5173. It verified the first chapter's five language implementations and real example execution; boundary worked cases, recurrence/space derivations, difficulty-labelled practice links; the faulty loop starter's two sample failures; a manually repaired saved source passing both samples and all six judge fixtures; withheld private outputs; and a 100% current-revision assessment. Grading awarded its first 25 XP and assessment its first 40 XP. An actual server restart preserved the source, coding pass, assessment and **1 of 1 deep units complete**. Topic mastery remains incomplete until the separate difficulty-balanced question requirements are solved. Final browser warning/error logs were empty. Captures: `dsa-foundations-program.jpg`, `dsa-foundations-debug-samples.jpg`, `dsa-foundations-graded.jpg` and `dsa-foundations-persisted.jpg`.

The personal application on port 8000 contains 90 deep lessons, 26 introductions and 170 questions. All personal-table fingerprints are unchanged; integrity and foreign-key checks passed. The backup API validates **1,557 records / 6,120,272 bytes** without importing them. Publication preserved `pre-content-publication-csforge-20261105-231308-818653.db`. The synchronized audit records six DSA topics at the content minimum and 268 incomplete topics.

Resolved issues: the first API assertion read prerequisites from the wrong response field; another API run began before certificate review completed and correctly encountered withheld content; multiplication signs were incorrectly interpreted as Markdown emphasis; two import-order findings were corrected. Dependent API checks now follow review completion. None remains a failing check. See [batch report](DSA_BATCH_01.md) and [checkpoint manifest](EXECUTION_PROGRESS.json) for recoverable artifacts. Automated review does not claim independent human editorial approval.

## Publication repair: 4 November 2026

The complete final suite passed: **236 tests, zero skipped, 589.55 seconds**. One existing Starlette/HTTPX TestClient deprecation warning remains. Runtime tests executed the actual local C, C++, C#, Python, Java, SQLite and MongoDB environments; these results do not describe the CI job that intentionally lacks runtime images.

| Check | Result |
| --- | --- |
| Full backend/API/security/persistence/runtime suite | 236 passed, zero skips |
| Exact-hash publication review | All 85 deep units and 116 canonical questions have matching successful certificates; unchanged certificates reused only for identical hashes |
| Coverage and debt gate | All 348 topics audited; strict validation passed; no repeated deep-quiz prompts; 273 existing incomplete topics remain explicit |
| Subject availability | Real API verifies all 16 OS, 16 networks, 19 DBMS and 16 ML topics have a published deep chapter; tests check actual sections, examples and embedded practice |
| Reference execution | Console examples across all five languages, every new task’s visible/private fixtures, licensed Python references, and all 27 real-engine database exercise answers passed |
| Numerical example regression | Lesson Run accepts a valid float result such as 0.21749999999999997 against 0.2175 through the declared JSON checker; no progress awarded |
| Publication failure paths | Missing, failed, stale and malformed certificates cannot publish or replace a valid revision; unpublished lessons cannot retrieve, grade or record database evidence |
| Shared practice | One assignment/workspace/reward across Academy, practice, company contexts and coding interviews; current grading signature controls solved status; hidden fixtures are redacted |
| Migration and snapshots | Additive 0003, version-3 round trip, version-1/2 upgrades, revision preservation and published-content tamper rejection passed |
| Personal application | Normal server on port 8000 restarted with 85 deep lessons, 26 introductions and 116 questions; all personal-table fingerprints unchanged; SQLite integrity and FK checks passed |
| Real personal backup API | Version 3, 29 tables, 1,425 records, 5,665,495 bytes; `/backup/validate` returned valid without restoring or replacing records |
| Static checks | Ruff lint and format checks passed for backend/tests/execution/scripts; strict TypeScript and Vite production build passed; Git whitespace check passed |

Browser QA used only `data/local/qa-publication-v03.db`, served on port 5173. A manually written CIDR solution passed its two samples and private test, persisted through navigation and reopened as the same canonical practice project. Its shared-bank submission awarded zero extra XP after the inline exercise’s first 25-XP pass. A 100% current-revision assessment awarded its first 40 XP and produced **1 of 1 deep units complete**. The server was stopped and restarted, and a fresh browser tab showed the same completion, coding evidence and assessment. The test project, source, attempts and rewards remained in the QA database; personal application records were never used for those checks.

Actual browser rendering covered lesson prose, worked examples, locally rendered math, canonical question contracts, hidden-output withholding, licensed MIT attribution and the offline Darts SVG. Mobile QA found a real stage-grid overflow (425px content vs 375px viewport), corrected it, then measured matching 375px content/viewport with the completed lesson visible. Temporary viewport changes were reset. The new ML evaluation chapter’s real Run action passed and displayed its float output. Final clean-page diagnostics showed no browser warnings/errors.

Evidence screenshots: `publication-cidr-examples.jpg`, `publication-shared-judge.jpg`, `publication-progress.jpg`, `publication-licensed-practice.jpg`, `publication-lesson-mobile.jpg` and `publication-ml-example.jpg`. These are application captures from separate QA records; the completion screenshot is a test, not personal learning progress. The QA server is stopped after verification; the personal app remains available on port 8000.

The final production frontend was also opened on the personal server: `publication-academy.jpg` records 85 published deep lessons and the truthful outline distinctions; `publication-ml-catalog.jpg` records ML’s available chapters. These read-only checks created no personal study evidence. The final numerical-example regression was rerun after adding its explicit missing-runtime CI skip and passed again; it is already included in the 236-test total, not counted as a 237th independent test.

The initial snapshot `pre-publication-fix-20261104-133046.db` is preserved. The final personal apply created `pre-content-publication-csforge-20261104-225426-673511.db`; the exact apply report is ignored under `data/local/csforge-publication-apply.json`. No database was reset. Current coverage and limitations are in [PUBLICATION_FIX.md](PUBLICATION_FIX.md) and [INCOMPLETE_TOPICS.md](INCOMPLETE_TOPICS.md). Passing execution and structural checks do not certify exhaustive instructional coverage or human editorial review.

## v0.2 overhaul: 4 November 2026

All backend/API/runtime tests use temporary databases. Browser QA uses a separate ignored SQLite database, not the personal application database. A pre-overhaul backup was preserved without restoring or resetting personal records. The existing service occupying port 8000 was left alone; the owned QA backend used port 8001 and the Vite proxy used port 5173.

| Check | Result |
| --- | --- |
| Complete expanded backend/API/security/database/runtime suite | **147 passed, zero skipped**, one existing Starlette/HTTPX deprecation warning |
| Final workspace-idempotency regression and learning-engine suite | **11 passed**, including two concurrent requests returning the same project, rename/source preservation, strict completion and backup upgrade |
| Final fixture contract check | Array-product declared bounds aligned with its examples; its reference execution passed again |
| Authored content audit | 21 deep units, 80 modules, 348 topics, 24 coding problems, 27 database exercises; valid links and no repeated deep-quiz prompts |
| Real database answer fixtures | All 16 SQL and 11 MongoDB exercise references executed, including indexes and transactions |
| Original programming references | Existing and new array reference programs passed their visible/hidden test sets in Docker |
| Language implementations | Deep-unit examples ran in their actual C/C++/C#/Python/Java containers |
| Static checks | Ruff passed; strict TypeScript and Vite production build passed; Git whitespace check passed |
| Content persistence | Migration, revision archival, preserved introductions/history, version-2 backup round trip and transactional version-1 upgrade passed |
| Browser inline coding | Starter passed visible samples and failed hidden negative-value cases; repaired source passed every case and persisted across stage navigation |
| Browser databases | Free SQL join saved revision 1; graded SQL join and real MongoDB aggregation passed on fresh fixtures; history persisted |

Browser diagnostics identified a JSON worker-routing error and model-disposal errors during development. Dedicated Monaco workers and explicit widget/model ownership corrected them. After a clean reload, JSON completion and editor navigation were checked again. Screenshots from the QA work are in `docs/screenshots/learning-inline.png`, `database-sql.png` and `database-mongodb.png`.

The built frontend was also opened through FastAPI's static serving path. The catalog displayed 21 deep lessons and preserved the outline/introduction distinctions. A narrow viewport check confirmed no page-level horizontal overflow; the subject picker scrolls within its own row. The temporary viewport override is reset after QA. Dedicated editor workers are bundled locally, including JSON, HTML, CSS and TypeScript; running the app does not need a CDN.

The acceptance suite now contains one additional concurrency regression after the 147-test complete run. Its entire affected learning suite passed independently; tests are not counted twice as independent acceptance cases. The course library is still incomplete: only arrays meets the requested 5/5/5 DSA practice minimum, and most outlined topics need detailed content. These are content gaps, not skipped or claimed passing tests.

## Historical v0.1 verification

Verified on the local Windows development machine on 3 November 2026. Tests use isolated temporary databases. The browser verification uses disposable app records; the initial clean state was restored after comparing the exact changes and preserving a complete recoverable backup under the ignored `data/local/` directory.

## Results

| Check | Actual result |
| --- | --- |
| Full Python/API/database/security/runtime suite | **63 passed, zero skipped** |
| Real Docker runtime suite | **28 passed**, including all five languages |
| Python Ruff source checks | Passed |
| Strict TypeScript and Vite production build | Passed |
| npm dependency installation audit | 150 packages audited, zero vulnerabilities reported at install time |
| Production frontend served directly by FastAPI | HTTP 200 at `/`; API health and all five runtime image detections passed |
| Actual output regression comparison | Original `print(10)` and proposed `print(11)` executed in fresh containers; backend correctly reported a regression |
| Database process restart | A separate Uvicorn process saved a project and note, stopped, restarted against the same temporary database, and recovered both |
| Backup round trip | Export, schema validation, restore and persistence passed; malformed, unsafe-path, and dangling-reference backups rejected without changing current records |
| Browser workflows | Passed as detailed below |

One dependency deprecation warning remains: the installed Starlette test client warns about HTTPX compatibility and suggests a future `httpx2` migration. It does not affect the passing application tests. No live external AI provider was contacted. AI protocol, schema validation, key handling, and remote-plaintext rejection were tested using an in-memory HTTPX mock transport.

The most recent production build was rebuilt after theme, preference-refresh, bookmark-display, render-error fallback, and diff-editor lifecycle improvements. The diff editor detaches its models before disposing them. A separate disposable QA database was used to verify repeated comparison toggling and navigation with no production-origin console errors; the clean personal database was independently confirmed unchanged. Source remains split into an initial application chunk and a lazy Monaco/Code Lab chunk; Monaco's size is expected and it is bundled locally.

## What the tests establish

* Dashboard starts with zero XP, solved problems and streak. Completing planner tasks alone does not award learning credit.
* Preferences and study blocks persist. Notes, bookmarks, projects, files and snapshots persist. Project-owned records are cleaned up through foreign keys.
* All 26 published lessons can be read and assessed. Answer keys are withheld from initial lesson responses. Submitted choices are validated and graded on the backend. Repeated passes do not duplicate completion XP, and revision schedules update.
* All five languages can create/save/reopen projects. Invalid paths, unsupported extensions, case-insensitive duplicate paths and oversized source are rejected.
* Python review identifies syntax errors, undefined names, potential dynamic-evaluation risk and safe unused-import edits without running source. Formatting changes are returned as an unsaved proposal.
* Missing Docker/runtime fails closed. Real C, C++, C#, Python and Java starters execute correctly; positive and negative custom stdin cases pass in each language. C++20 is the exercised default; C++17 is selectable but was not separately benchmarked.
* Each compiled language returns deliberate compiler errors; Python returns runtime exceptions. Multi-file Python imports work inside the temporary workspace.
* All ten original Python reference programs pass their complete sample and hidden judge test sets in Docker. This verifies the reference implementations and configured cases, not every possible algorithm or translation.
* A nonterminating Python program is timed out, networking is unavailable, excessive output is bounded, and `/source` cannot be modified. This is behavioral coverage of enforced limits, not an independent container-escape audit.
* Submissions use backend-held tests; hidden outputs are withheld. A problem is marked solved only after all judge cases pass. Completion XP is awarded once under the tested sequential flow.
* Comparison reports changed outputs even when no expected output was provided. Successful sample comparison does not prove general semantic equivalence.
* Company plans use real assessment data, have explicit unverified-source labels, and deduplicate scheduled study blocks.
* Guided interviews save responses, produce a follow-up, preserve feedback and history, and never invent a correctness score. Expired coding assessments reject submission before code execution.
* Malicious browser Origins, incorrect mutation headers and untrusted Host headers are rejected.

## Browser checks

The actual React application was operated through the browser, first via Vite and finally from the production FastAPI origin on port 8000:

1. Inspected the clean dashboard and its real zero-data state.
2. Opened Big-O, advanced the interactive trace, completed all five exercises, observed 100%, first-pass 40 XP and a scheduled revision date.
3. Created a Python project, edited Monaco source, saved, reviewed its unused import, and inspected the original/proposed diff.
4. Ran original and proposed snapshots in separate containers and observed matching output. Independently verified a deliberate output regression through the final comparison API.
5. Selected a target company, opened its profile and roadmap, and created eight actual study blocks. The profile explicitly identified unverified hiring information.
6. Started a guided DSA interview, submitted a concrete explanation, observed a relevant follow-up, finished and reviewed the saved keyword reflection.
7. Filtered the original problem library to Easy, bookmarked a problem, opened it in Code Lab, submitted a complete Python program, passed all five judge cases, and observed first-pass 60 XP.
8. Saved the light theme and inspected the settings interface.
9. Restored the inspected pre-test baseline with an exact-state guard and a full current-state backup, then confirmed zero QA XP/problems/projects remained.
10. Loaded the compiled app directly from port 8000 and inspected the clean dashboard. At a 390×844 responsive viewport, measured content width equaled the viewport's layout width; no page-level horizontal overflow was present. The temporary viewport override was reset afterward.

Actual screenshots are in `docs/screenshots/` and linked from the README. The screenshots are captures of working UI, not design mockups. Code Lab and judge examples show disposable verification code.

## Reproduce

With Docker Desktop running and all five images built:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest tests/test_runtimes.py -q
.\.venv\Scripts\python.exe -m ruff check backend tests execution/runner.py
cd frontend
npm.cmd ci
npm.cmd run build
```

When runtime images are missing, corresponding tests explicitly skip. Inspect skip counts before claiming language-execution acceptance. GitHub's fast source-check workflow does not build the runtime images and consequently may skip those cases.
