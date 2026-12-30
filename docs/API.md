# API guide

Start the backend and open [Swagger UI](http://127.0.0.1:8000/docs) or [OpenAPI JSON](http://127.0.0.1:8000/openapi.json) for the complete generated request and response schemas.

All mutation requests under `/api` require `X-CSForge-Client: local-workspace`. Browser Origin must match the local UI/API origins. This is a local cross-origin request boundary, not user authentication. JSON is used throughout.

| Area | Endpoints |
| --- | --- |
| Health / settings | `GET /api/health`, `GET/PUT /api/settings`, `GET /api/dashboard` |
| Planner | `POST /api/planner`, `PATCH/DELETE /api/planner/{id}` |
| Notes / saves / search | `GET /api/notes`, `PUT/DELETE /api/notes/{id}`, `GET/POST /api/bookmarks`, `GET /api/search?q=…` |
| Runtimes | `GET /api/runtimes?refresh=true` |
| Projects | `GET/POST /api/projects`, `GET/PUT/DELETE /api/projects/{id}`, `GET /api/projects/{id}/history` |
| Execution | `POST /api/projects/{id}/run`, `POST /api/projects/{id}/compare`, `GET /api/projects/{id}/runs` |
| Review / AI | `POST /api/projects/{id}/review`, `POST /api/projects/{id}/format`, `POST /api/projects/{id}/assist`, `GET /api/ai/status` |
| Academy | `GET /api/academy`, `GET /api/academy/{topic}`, `POST /api/academy/{topic}/assess` |
| Learning engine | `GET /api/learning/catalog`, `/coverage`, `/topics/{id}`, `/units/{id}`; `POST /api/learning/units/{id}/evidence`, `/assess`, `/examples/run` |
| Embedded exercises | `POST /api/learning/units/{id}/tasks/{task}/workspace`, `/run`, `/solution` |
| Databases | `GET /api/databases/exercises`; `POST /api/databases/exercises/{id}/solution`; `GET/POST /api/databases/workspaces`; `GET /api/databases/workspaces/{id}`; `POST /api/databases/workspaces/{id}/query`, `/reset` |
| Practice | `GET /api/problems`, `GET /api/problems/{id}`, `POST /api/problems/{id}/hint`, `/solution`, `/workspace`, `/submit` |
| Companies | `GET/POST /api/companies`, `PUT /api/companies/{id}`, `PATCH /api/companies/{id}/target`, `POST /api/companies/{id}/plan` |
| Interviews | `GET/POST /api/interviews`, `POST /api/interviews/{id}/answer`, `/finish`, `/submit` |
| Backup | `GET /api/backup`, `POST /api/backup/validate`, `POST /api/backup/restore` |

Example PowerShell request:

```powershell
$headers = @{ 'X-CSForge-Client' = 'local-workspace' }
$body = @{ name = 'My Python project'; language = 'python' } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:8000/api/projects -Method Post -Headers $headers -ContentType application/json -Body $body
```

Practice and assessment answers are checked server-side. GET problem endpoints omit judge tests, hints and reference solutions. GET lesson endpoints omit assessment answers and feedback explanations until submission. Practice submission loads the saved project; ordinary Run can execute an unsaved validated buffer. Hidden test output is withheld from judge results.

Typical failures: 404 missing record; 409 planned topic, ended session or expired deadline; 422 invalid input, unsafe file, malformed backup or unavailable operation; 429 another execution is running; 503 missing runtime/provider; 502 invalid provider or runner response; 408 execution deadline. No code is run on the host when a runtime is unavailable.

## Learning and database commands

General learning has no company or prerequisite gate. New topic/unit GET routes optionally accept `company_id` and `role` query parameters. Mutating learning commands accept these same optional context fields in JSON. A context groups learning evidence; the content, assessment history and first-success rewards are shared.

Unit assessment: `{"answers":[0,1,2,0,1],"elapsed_seconds":120}`. Reflections accept a supported reading `stage` and a 20–4000 character `reflection`; clients cannot self-report verified coding evidence. Example execution accepts `{"index":0}`. Embedded workspace creation accepts `{"language":"python"}`. Embedded run accepts `project_id`, validated `files`, `submit` and `elapsed_seconds`; `submit:false` runs visible samples only, while `submit:true` checks private cases and records evidence.

Database creation accepts `{"name":"My notebook","kind":"sql"}` or kind `mongodb`. Query accepts `query` as SQL text or a JSON-encoded structured MongoDB operation, `expected_revision`, optional `exercise_id`, optional `unit_id`, optional context and elapsed time. Reset accepts `expected_revision`. A stale revision returns 409. Failed free queries preserve the saved snapshot; successful free queries atomically save and increment revision. Exercise queries use fresh fixtures and preserve the personal snapshot. Mutation exercises have a private verification query; neither it nor expected rows are returned by exercise-list GET.

MongoDB operation example: `{"operation":"aggregate","collection":"attempts","pipeline":[{"$group":{"_id":"$learner_id","total":{"$sum":"$minutes"}}},{"$sort":{"_id":1}}]}`. Transactions contain `operation:"transaction"` and one to six structured `operations`. JavaScript evaluation and server-side code are disabled.

Practice workspace creation now also returns `practice_session_id`. Hint and submit commands accept `session_id`; submit also accepts optional learning context. The server validates that session, problem, project and context agree. Session elapsed wall time is capped at four hours, and maximum revealed hint level is retained. Existing commands without a session remain compatible.

Backup export uses format `csforge`, version 3 and all 29 tables. Version 1 (18 tables) and version 2 (28 tables) imports are validated and upgraded in the same transaction. Export and restore use a 10,000,000-byte limit on compact UTF-8 JSON. Settings accepts formatted files up to 12 MB before parsing. HTTP 422 indicates a failed validation or size check. Legacy `/academy/{topic}` keeps its published-introduction behavior; the new catalog/topic routes expose outlines without treating them as published deep lessons.

Unit GET includes `publication_state`, review metadata, revision and topic progress. `generated`/`reviewed` candidates cannot be retrieved or graded through published-unit routes. Coverage reports distinguish current deep units, preserved introductions, candidate revisions and actual DSA difficulty counts. `completed_unit_ids` describes current-revision assessment and assigned exercise completion; merely opening the route does not change progress.

Public unit tasks may include `problem_id` linking the same canonical assignment in practice. Workspace creation from either path reuses the saved project. Inline and canonical submissions use the same judge and first-success reward key. General knowledge is shared while company-role evidence retains its context. No company hiring claim is created by a topic mapping.

Examples accept their authored `checker` (`exact` by default or `json`). The same bounded checker is used for review, browser example execution and numerical exercises. JSON comparison ignores whitespace/key order; expected integers remain exact and expected floats use finite 1e-9 relative/absolute tolerance. Standalone runs accept `expected:null` for execution without an assertion; an empty string is an actual empty-output assertion. Sample runs do not award completion.

Problem-list status can be `needs_revision` when a historical pass does not match the current question’s grading signature. Historical source, attempts and rewards remain saved. GET problem/unit payloads do not expose private tests or solutions; solutions remain explicit reveal commands. `GET /api/learning/units/{id}` supplies task comparison notes and references without embedding a private reference program.

## Workspace examples

Run this PowerShell example against a QA workspace. It saves one study block for the date reported by the server.

```powershell
$apiUrl = "http://127.0.0.1:8000/api"
$headers = @{ "X-CSForge-Client" = "local-workspace" }
$day = (Invoke-RestMethod "$apiUrl/dashboard").today
$body = @{ title = "Trace BFS"; date = $day; minutes = 25 } | ConvertTo-Json
$task = Invoke-RestMethod "$apiUrl/planner" -Method Post -Headers $headers -ContentType application/json -Body $body
$task | Select-Object title,minutes,completed | ConvertTo-Json -Compress
```

The new task has these fields.

```json
{"title":"Trace BFS","minutes":25,"completed":false}
```

Search by title with `GET /api/search?q=binary`. The endpoint trims whitespace, requires two characters and uses at most 100 query characters. It returns up to 25 results in a stable order across lessons, practice problems, companies and saved projects. Percent and underscore are literal characters. Use the returned `href` for navigation.

Each saved practice submission contributes to `attempts`. An earlier passing grade for a changed specification yields `needs_revision` until a current pass is recorded. Dashboard `solved` and `weekly_solved` count distinct problems with current passes. The XP ledger records first-pass rewards separately.

`GET /api/backup` returns a validated snapshot. Submit the JSON directly to `POST /api/backup/validate` for a dry run. The response contains `valid` and `records`. Restore replaces local records and rechecks its input before writing.
