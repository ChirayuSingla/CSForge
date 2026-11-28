# Learning engine overhaul

Audit and implementation log, 4 November 2026. This extends the existing application and preserves its projects, assessments, company profiles and history.

This is the historical v0.2 record. Its content counts are superseded by the [publication repair report](PUBLICATION_FIX.md) and [current coverage](CONTENT_COVERAGE.json).

## Audit of v0.1

* 26 published lessons across 11 subjects: DSA 12; OS, DBMS, networks and OOP 2 each; architecture, compilers, cloud, software engineering, security and ML 1 each. AI and Data Science are absent.
* The DSA outline has 38 unpublished topics. Planned topics return HTTP 409. This is a content-availability restriction, not a requirement to select a company or curriculum; the existing API has no company gate.
* Lessons contain brief paragraphs, one example, an authored linear trace and five multiple-choice questions. They lack a reusable schema for deep explanation, prerequisites, multiple implementations, complexity derivation, coding tasks, sources and publication quality.
* There are no module/subtopic records, skill tiers, learning-stage evidence or separate company-context progress. Mastery currently means a quiz score of 80%, without demonstrating an implementation.
* Only ten original coding problems exist, with no Hard tier. None of the DSA topics meets the requested five Easy/five Medium/five Hard requirement. Statements lack separate input/output fields and detailed derivations.
* Coding practice opens a separate Code Lab route; the lesson cannot execute or judge code inline. Attempt durations and problem revision schedules are absent.
* Code Lab selects five runtimes but contains no structured language learning. SQL and real MongoDB playgrounds are absent.
* Content seeding inserts missing rows only. It never upgrades an existing lesson, so source corrections do not reach an existing local database.
* Company profiles are explicitly personal/unverified preparation plans. Their general learning scores are shared, but there is no separate record of company-oriented work or role-specific learning evidence.

## Implementation sequence

1. Versioned content contracts, curriculum hierarchy, validated publishing/upgrades, quality/coverage auditing, migrations and backward-compatible progress.
2. Detailed lesson delivery, independent subject/tier browsing, shared company context, embedded coding and learning-stage evidence.
3. Complexity masterclass and interactive operation-count/recurrence activities; original graded practice with auditable difficulty coverage.
4. Language learning inside Code Lab and real isolated SQL/MongoDB workspaces with sample data, exercises, results and persistence.
5. Content/reference validation, migration and integration tests, browser verification, and precise completion reporting.

The requested fifteen distinct high-quality coding problems per DSA topic is a publication requirement, not a reason to manufacture repetitive questions. Coverage must be calculated from actual linked problems, with shortages displayed and documented. A curriculum outline is not a completed course.

## Progress

The v0.2 engine upgrade is implemented. The complete content request remains partially delivered. No course outline or question variant has been counted as a completed deep lesson.

| Item | Before | After |
| --- | --- | --- |
| Academic subjects | 11 | 13, plus five separate language academies |
| Curriculum hierarchy | Subject → topic | Subject → module → topic → deep units; subtopics, objectives and recommended prerequisites |
| Modules / mapped topics | No module records | 80 modules / 348 mapped topics, across beginner/intermediate/advanced/expert |
| Published content | 26 brief lessons | The same 26 introductions preserved, plus 21 deep units |
| Complexity | One brief Big-O lesson | Ten deep complexity units, individually authored questions and interactive derivations |
| Coding bank | Ten questions; zero Hard | 24 distinct original questions; five Hard; arrays have 6 Easy / 5 Medium / 5 Hard |
| DSA topics meeting the 5/5/5 minimum | 0 | 1: arrays; remaining gaps are reported per topic |
| Inline practice | Separate Code Lab route | Embedded Monaco editor, saved projects, sample runs and backend-held tests |
| Language learning | Runtime selection only | Four-tier maps and a deep beginner unit for each of five languages |
| Database execution | Absent | Real isolated SQLite and MongoDB, persistent workspace snapshots, query history, 27 exercises |
| Progress | Quiz pass marked mastery | Current-revision unit assessment and every assigned verified exercise; DSA additionally needs five solved questions at each difficulty |
| Company learning | Shared assessment scores | Shared knowledge/rewards plus separate company+normalized-role evidence; optional context on every new entry point |
| Content updates | Insert-only seeding | Content hashes, revision increments, archived prior versions, stable unit/topic identifiers |
| Backup / migration | 18 tables, version 1 | Ten additive tables; version 2 export and transactional version 1 upgrade |

## Content actually delivered

The complexity pack covers input models and dominant terms; O, Ω, Θ, little o and little ω; best/worst/expected analysis; logarithmic loops; auxiliary and total space; recursion trees; three Master theorem cases and hypotheses; substitution/induction; amortized array growth; exponential and factorial search spaces. Its counters expose modeled operations rather than invented runtime measurements.

Additional deep units cover array representation and invariants, C/C++/C#/Python/Java input/control flow with language-specific semantics, relational joins and query granularity, MongoDB modeling/pipelines, one batch gradient update, BFS planning, and mean/median interpretation. Each deep unit includes nine explanation dimensions, two worked examples, runnable code, a derivation, at least five distinct reasoning questions, an actual coding/database assignment, references and retrieval prompts.

The array bank adds fourteen distinct tasks: first minimum position, rotation, run encoding, sorted compaction, maximum subarray, product except self, zero propagation, interval merging, unique three-sum, trapped water, missing positive, histogram rectangles, inversion counting and rolling lower medians. Existing questions remain available, including the sum problem and a two-sum task. New programs are tested against visible and hidden edge fixtures.

SQL exercises cover selection/filtering, joins, grouping/HAVING, subqueries, CTEs, windows, unmatched rows, insert/update/delete, views, indexes, rollback and recursive CTEs. MongoDB exercises cover filters/projections, embedded arrays, aggregation, writes/deletes, unwind, lookup, indexes and a real multi-document transaction. Each submission starts from a fresh fixture; mutation grading reads actual resulting state. Free queries persist a separate personal snapshot.

## Completion, upgrades and validation

Reflections record study stages with `verified=false` and zero XP. Examples and sample-only runs do not complete an exercise. All-test submission records verified results and bounded elapsed study time. A unit completes only after its latest current-revision assessment passes and every assigned task/database exercise passes for that revision. A DSA topic additionally needs published and solved minimum counts in all three difficulties. Earlier attempts remain in history after a content upgrade.

Managed lessons upgrade when their validated content hash changes, archiving the previous version. Preserved v0.1 introductions remain unmanaged. Migration 0002 only adds tables and references; it does not erase existing projects or assessments. A pre-overhaul SQLite backup was made under ignored local data. Browser QA uses its own database, and no test restores or resets the personal database.

`python scripts/validate-content.py --output docs/CONTENT_COVERAGE.json` checks structure, identifiers, practice/database links, runnable Python syntax, quiz uniqueness, typed private/visible fixtures and trace shapes. It reports zero repeated question prompts in the current deep pack. Structural checks do not certify pedagogy; fixture execution is verified separately with the real-runtime tests. CI explicitly reports skipped unavailable images; a skipped engine is not execution evidence.

## Remaining requirements

Most of the 348 mapped topics are outlines or preserved introductions. Full academic and language courses at all four tiers remain unfinished. Only arrays currently meets the distinct 5/5/5 coding minimum. There is no native breakpoint debugger, ER drawing tool, large database workspace, sourced company question-frequency database, or complete set of subject-specific simulations. The shared bank is used by general practice, company plans and existing timed interviews, but mixed multi-question interview rounds remain future work.

These gaps are exposed in the UI and the machine-readable coverage report. Remaining work is substantial content authoring and review; the application does not manufacture repetitive material to claim that the brief is fully complete.
