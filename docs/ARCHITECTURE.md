# Architecture and database

The React frontend calls the FastAPI server on the same local origin. Vite proxies API calls during development. A production frontend build is served from `frontend/dist` by FastAPI. Monaco and its worker are bundled locally, without requiring a CDN during use.

The API is split into workspace, projects, reviews, learning, practice, companies, interviews, and backups routers. Pydantic validates commands at each boundary. Services share SQLite through per-request SQLAlchemy sessions. The server applies Alembic migrations and idempotent starter-content seeding at startup. The initial migration freezes 18 tables rather than importing changing application metadata.

Version 0.2 adds learning-engine and database routers. Frozen migration 0002 adds ten tables, for 28 application tables total. It preserves existing records and does not rewrite the initial migration. Managed lesson content is separate from personal learning evidence and the preserved introductions.

The publication repair adds frozen migration 0003, bringing the schema to **29 application tables**. It adds `publication_state`, review metadata and `published_at` to units, and a `lesson_drafts` table containing exact candidate revisions. Migrations 0001 and 0002 remain frozen.

| Added table | Purpose |
| --- | --- |
| `course_modules` | Subject FK, skill tier, ordering and module outcomes |
| `topic_placements` | Topic/module links, prerequisites, subtopics and objectives |
| `lesson_units` | Versioned, hashed, validated deep content and preserved introductions |
| `content_revisions` | Archived earlier managed unit payloads |
| `lesson_drafts` | Generated/reviewed/published candidate revisions, exact hashes and review evidence |
| `learning_evidence` | Topic/unit stage, context, results, unit revision and elapsed study time |
| `learning_rewards` | Unique first-success reward keys, shared across company contexts |
| `problem_topics` | Semantic many-to-many links to one central problem bank |
| `practice_sessions` | Problem/project context, start time, elapsed time, hints and state |
| `database_workspaces` | Bounded SQLite/MongoDB snapshots with optimistic revision |
| `database_query_attempts` | Query text, result, exercise, context and timestamp |

Deep content follows `schemas/learning.py`: nine unique explanation dimensions, multiple worked examples, typed runnable implementations, explicit complexity assumptions/derivations, distinct quiz prompts, private and visible coding fixtures, database links, references and retrieval prompts. Structural validation does not establish instructional correctness. The authoring audit checks references between content records, while real-runtime tests verify examples and private answer fixtures.

## Publication and the canonical bank

Authored packs assemble actual prose and complete exercise contracts into validated candidates. `review-content.py` checks their relationships and distinct sections, runs every console example and task reference in the restricted runtimes, and runs linked database exercise references on fresh engines. Certificates in `publication_manifest.json` bind those checks to exact payload hashes and a review version. They explicitly record `human_reviewed:false`.

Seeding stages each candidate as generated, recognizes a matching successful certificate as reviewed, then publishes it. A missing, failed, malformed or stale certificate cannot replace a published revision. Successful changes archive old content and increment its revision; first publication time remains stable. Public lesson and grading routes require a published unit, redact answers/private fixtures/references, and provide an explicit solution-reveal endpoint. A curriculum outline never satisfies the completion contract.

`leetcode/bank.py` combines the original problems, licensed Exercism adaptations and canonical chapter tasks. Lesson and practice views refer to the same assignment rather than counting repeated variants. Matching tasks share a stable saved project and one grading/evidence/reward path across lesson, general practice, company contexts and coding interviews. Chapter assignments retain their 25-XP task reward key; original standalone problems retain their own first-success reward key. Company associations are user evidence, not inferred from subject tags.

Question grading signatures bind solved status to the current checker, contract, constraints and fixtures. Historical attempts remain, but changed questions require revalidation and appear as needing revision. Revalidation does not farm a second completion reward. JSON checking ignores layout/key order, compares integer expectations exactly, and uses finite 1e-9 relative/absolute tolerance for expected floats. Console examples may explicitly select that same checker; legacy exact-output examples retain their original serialization and hashes.

## Stored entities

| Table | Purpose / relationships |
| --- | --- |
| `preferences` | General preferences and progressive-hint usage; API keys are absent |
| `projects` | Named projects and fixed language selection |
| `project_files` | Files belonging to a project; unique `(project_id, path)` |
| `code_versions` | Saved file snapshots before each project save |
| `reviews` | Static/AI findings, review source snapshot, explanations and proposals |
| `runs` | Execution results and compiler output associated with a project |
| `subjects` | Learning paths |
| `topics` | Subject FK, curriculum stage, authored lesson/exercise payload or planned status |
| `lesson_attempts` | Topic FK, submitted answers, score and timestamp |
| `revisions` | One scheduled review per topic, interval and previous score |
| `problems` | Original problem statements, examples, reference explanation and judge cases |
| `problem_attempts` | Problem/project FK, verified local judge outcome, hints and results |
| `companies` | Personal target profiles and attributed user-provided preparation information |
| `interviews` | Timed sessions, transcripts and explicitly labeled feedback |
| `activities` | Real event history and XP earned from assessed/verified success |
| `bookmarks` | Unique `(kind, reference)` personal saves |
| `notes` | Personal text notes |
| `planner_tasks` | Dated study blocks and completion states |

Core references use foreign keys, with cascading project-owned records and `SET NULL` on preserved problem attempts. Structured authored lesson content, provider review results, transcripts, test output, and snapshots use JSON columns to preserve their structure. This first version does not split every nested finding or exercise into its own table; it also has no multi-user identity layer. Those changes require explicit future migrations.

```mermaid
erDiagram
  projects ||--o{ project_files : contains
  projects ||--o{ code_versions : preserves
  projects ||--o{ reviews : reviewed
  projects ||--o{ runs : executes
  subjects ||--o{ topics : teaches
  topics ||--o{ lesson_attempts : assessed
  topics ||--o| revisions : schedules
  problems ||--o{ problem_attempts : judged
  projects o|--o{ problem_attempts : implements
```

## Read paths

- **Practice.** The API, dashboard and academy use [practice progress](../backend/app/services/practice.py). SQLite groups retries by problem, status and saved question hash, returning counts and latest timestamps. The service compares the passing hash with the current checker, version, contract, constraints and fixtures. Past attempts remain queryable even if the judge changes.
- **Company plans.** A window function ranks assessments by timestamp and ID within each topic. A second window counts all attempts. The company list combines the latest three scores, topic publication states and question links once per request. Four consecutive scores of 0, 100, 80 and 90 give a topic average of 90. Adding one unassessed topic to the plan gives readiness of 45.
- **Search.** A `UNION ALL` query projects IDs, titles, kinds and routes. Exact titles rank above prefixes, followed by substrings. At most 25 rows cross the database boundary. Arbitrary substring matching still scans the title columns.
- **Calendar.** The learner's timezone determines XP days. Weekly solves cover today and the preceding six dates using the most recent pass for each current question. The due list includes overdue topics and all reviews scheduled before the next local midnight.

## Learning calculations

* First lesson assessment at or above 80%: 40 XP; later passes of the same lesson: zero additional completion XP.
* First all-test pass for a problem: 60 XP; later passes: zero additional completion XP.
* Opening a lesson, creating a project, checking a planner box, or completing an ungraded interview does not earn XP.
* Topic proficiency: mean of the most recent three assessment percentages, ordered by timestamp. Preserved introduction passes remain historical assessment results. New-engine unit completion requires the latest current-revision assessment at 80% or more and every assigned verified coding/database exercise. DSA mastery additionally requires at least five published and solved questions per difficulty.
* Level: `1 + floor(total_xp / 250)`.
* Streak: consecutive local calendar dates with earned learning XP; yesterday can continue an unbroken streak until today's first success. The timezone is configurable and validated using IANA tzdata.
* First passing assessment: revision in 3 days; subsequent passes double the existing interval, up to 30 days; unsuccessful assessments schedule revision in 1 day. Timing is timestamp based; the dashboard includes reviews before the next local midnight, converting that boundary to UTC before comparison.
* Weak topics: assessed topics with last-three average below 80%. Recommendations direct the user to the lowest scores; an unassessed profile recommends a foundation assessment.
* Company plan coverage: equal-weight average of selected topic proficiency, with unassessed topics contributing zero. This is not an estimated chance of being hired and does not infer company hiring statistics.

Recommendations and dashboard achievements are deterministic calculations over saved activity. AI recommendations and calibrated readiness scores for speed, languages, behavioral ability, and hiring outcomes are not implemented.

Deep unit assessment first pass grants 40 XP, each assigned coding task first pass 25 XP, and each database exercise first pass 20 XP. A unique reward key prevents repeated awards across roles. Reflections and page visits grant zero. Company contexts use company ID plus a hash of the normalized role; general knowledge is shared, while context evidence is separate. Content upgrades archive the old payload and retain attempts, but old-revision evidence does not complete a newly revised unit.

Free database queries reconstruct a saved bounded snapshot inside a fresh isolated container and persist it only after success. An atomic `expected_revision` update prevents lost writes from competing tabs. Graded queries reconstruct a separate fixture and verify its result or resulting state, preserving the free-query snapshot. SQL uses in-memory SQLite in the Python container. MongoDB uses a disposable local replica set, without host ports or external network access. These workspace snapshots are distinct from the application's SQLite database.

## Code execution and proposals

The backend validates and writes files into a dedicated temporary directory, mounts it read-only in a disposable container, and selects a fixed trusted runtime command. Compiler and program processes run inside the container. The runner limits output, runtime and working storage; the host also bounds execution concurrency, response size and container lifetime. The container is removed in a `finally` block.

Static review stores the source snapshot. Safe Ruff edits or an AI file proposal can be viewed in a Monaco diff. Applying a suggestion changes the editor buffer and keeps an undo copy. Applying to changed source is rejected; overlapping edits are rejected. Saving preserves the previous database files as a version. Original/proposed test comparison executes both snapshots in fresh containers; results remain measurements rather than theoretical complexity claims.

Backups are versioned JSON covering the application tables. Validation runs file-safety/content/hash checks and reconstructs records in an isolated in-memory SQLite database with foreign keys enabled. Restore replaces records within one transaction and rolls back on error. Export is version 3 with all 29 tables; version 1's original 18-table and version 2's 28-table snapshots upgrade transactionally. Each export opens an explicit SQLite read transaction. This keeps all tables on a single snapshot even when the driver defers transactions for SELECT statements. The request releases its read transaction before running the restore validator in a separate in-memory SQLite database. Export and restore enforce the same 10,000,000-byte compact UTF-8 JSON limit. Published content cannot be edited and simply relabeled through restore. Local databases and user backups must not be committed to Git.

`publish-local-content.py` uses SQLite’s online backup operation before migration/seeding, verifies database integrity and foreign keys, and compares every personal-table fingerprint before and after. It writes a local apply report. Runtime reviews do not touch a learner database. Browser QA uses its own ignored database and never supplies personal completion evidence.
