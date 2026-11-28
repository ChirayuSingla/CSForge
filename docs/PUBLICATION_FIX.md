# Learning Academy publication repair

Implementation and audit report, 4 November 2026. **The publication pipeline is repaired; the full requested curriculum is still incomplete.** Published material is counted separately from outlines, legacy introductions and candidate history.

## Verified root cause

The personal database initially contained 18 subject paths, 80 modules and 348 topics, but only 42 lesson-unit rows: 26 preserved introductions and 16 deep units. Source already contained 21 deep units. Most topic records therefore had no substantive lesson to retrieve, and the running process had not loaded five newer source units. The missing material was not a hidden unpublished bulk dataset or a frontend-only status error.

The initial bank contained 24 original coding questions and 24 topic mappings. The hierarchy was much larger than its authored content. No existing bulk AI lesson-generation pipeline had populated the missing chapters. Changing availability labels would have misrepresented that state. An initial non-destructive SQLite snapshot is retained locally as `data/local/pre-publication-fix-20261104-133046.db`.

## Content delivered and current counts

| Measure | Initial personal database | Reviewed source after repair |
| --- | ---: | ---: |
| Subject paths | 18 | 18: 13 academic and five language paths |
| Modules / topics audited | 80 / 348 | 80 / 348 |
| Deep lesson units | 16 live; 21 in source | **85** |
| Distinct topics with a deep lesson | — | **76** |
| Preserved introductions | 26 | **26**, excluded from deep counts |
| Canonical coding questions | 24 | **116** |
| Real database exercises | 27 | **27**, additional to coding questions |
| Topics meeting the content minimum | — | **75** |
| Topics still below the content minimum | — | **273** |
| Topics with no deep lesson | — | **272** |
| DSA topics meeting five per difficulty | 1 | **1 of 63** |

Sixty-four new deep chapters were authored: 16 OS, 16 networks, 17 DBMS and 15 ML. The existing 21 units remain, including ten complexity lessons, arrays, five language introductions, two database lessons, ML optimization, AI search and data-science summaries. Thus every mapped OS topic (16), networks topic (16), DBMS topic (19) and ML topic (16) now has a deep chapter across the four curriculum tiers. This is not a claim that one chapter exhaustively teaches every mapped subtopic.

Chapters contain nine distinct explanation dimensions covering meaning, motivation, mechanisms, use and limits, tradeoffs, alternatives, mistakes, applications and interview reasoning; they also include two worked examples, complete implementations, a step trace, explicit input/output contracts, cost derivations, assessments, revision prompts and an actual judged assignment. The model exercises state their boundaries: a simulated protocol or scheduler is not presented as a real network or kernel implementation. ML procedures use local finite numerical inputs and do not require datasets, packages or remote training services.

The 116-question bank contains 24 original problems, 28 MIT-licensed Exercism adaptations and the same 64 chapter assignments exposed through a shared canonical bank. Assignments are counted once across entry points. Current difficulty totals are 65 Easy, 46 Medium and five Hard. Arrays has eight Easy, eight Medium and five Hard mapped questions. No chapter’s curriculum tier is converted into a misleading Hard rating, and MCQs do not count toward the coding minimum.

The existing ten complexity units teach operation counting, linear/nested/logarithmic loops, recurrences, recursion stack and auxiliary/total storage with explicit assumptions and case analysis. They are not duplicated across DSA topics as substitute lessons. The remaining DSA lessons and distinct practice packs still need authoring.

## Database and publication changes

Migration **0003** adds unit publication state, review metadata and publication timestamp, plus `lesson_drafts` for candidate revisions. The schema has 29 application tables; migrations 0001 and 0002 remain frozen. Candidate counts include historical content versions and must not be reported as unique published lesson counts.

The local workflow is:

1. Author real explanations, worked cases, implementation, assessment counterexamples, sources and exercise fixtures. Format source before review because reference programs include its exact text.
2. Validate schema, uniqueness and relationships. Missing content does not become a published outline.
3. Run `scripts/review-content.py`. It executes console examples and task references against visible/private fixtures inside CSForge’s restricted Docker runtimes and executes linked SQL/MongoDB answer fixtures on real isolated engines.
4. Save successful exact-hash certificates with a review version and timestamp. These certify automated checks, explicitly **not human/expert editorial review**.
5. Seed generated candidates, promote matching certificates to reviewed, then publish. Missing, failed, malformed or stale certificates cannot replace the last published revision.
6. Archive superseded content, increment revision and preserve personal source, attempts, notes and rewards. Current-revision assessments and every assigned coding/database task are required for completion.

`scripts/publish-local-content.py` creates a uniquely named SQLite backup, migrates and seeds, compares fingerprints of all personal tables, and checks database integrity and foreign keys. Its ignored `data/local/*-publication-apply.json` report records the exact database, backup, counts and preservation checks. No personal database is reset or replaced by the QA database.

Backup export is version 3 with all 29 tables. Version 1/2 snapshots upgrade transactionally; published payload/hash tampering is rejected. The restore limit remains 10 MB. Runtime reviews and tests use separate databases.

## Shared practice and progress

General Academy, practice, company plans and coding interviews read one bank and semantic topic mapping. A chapter assignment and its practice page reuse one stable saved project and one judge. Shared submissions produce the same general evidence plus the selected company-role context. Reward keys prevent a second award when the same exercise is passed through another screen. No company hiring association or frequency is invented.

Question grading signatures include the checker, contract, constraints and fixtures. Old attempts remain visible, but changes require revalidation before current solved status. Samples and runnable examples award no completion. Private outputs and reference fields are withheld; solutions have explicit reveal commands.

Exact-output and JSON checking are explicit. JSON layout/key order do not affect results; expected integers remain exact, expected floats use finite 1e-9 relative/absolute tolerance, and invalid/non-finite outputs fail. A minimum-coin witness checker accepts different valid optimal coin combinations. Numerical console examples use the same checker as their assignment, avoiding false failures caused by ordinary float serialization.

## Frontend verification and safeguards

The catalog/topic views distinguish published deep chapters, preserved introductions and real gaps. Lesson stages render Markdown, tables and locally bundled math fonts. Coding practice links to the same saved Code Lab project and canonical question; source attribution and supported language choices are shown. The mobile lesson stage grid was corrected after a real overflow measurement (425px content in a 375px viewport); the repeated check measured 375px content and viewport.

On a separate QA database, a hand-written CIDR solution passed both visible samples and a private fixture. The shared question reopened that same saved project, passed all fixtures and awarded **zero additional XP** after the inline pass. A 100% current-revision assessment then produced **1 of 1 deep units complete**. After stopping and restarting the QA server, a fresh browser tab showed the same completion and evidence. The personal database received none of these QA attempts.

The licensed Darts exercise displayed its MIT attribution, pinned source and local SVG. The new ML evaluation example was checked through the lesson’s Run action. Screenshots are stored under `docs/screenshots/publication-*.jpg`; [the verification log](VERIFICATION.md) records final test outcomes.

The full suite finished with **236 passed, zero skipped**, in 589.55 seconds, with one existing Starlette/HTTPX deprecation warning. Ruff lint/format, strict content validation, TypeScript and production build passed. The normal personal server’s real HTTP API reports 85 deep units and 116 questions. Its version-3 backup has 29 tables and 1,425 records (5,665,495 JSON bytes) and passed read-only validation. Final publication preserved every personal-table fingerprint and created `pre-content-publication-csforge-20261104-225426-673511.db`. Its 152 generated/reviewed candidate rows include historical versions; there are **85 current deep units**, not 152.

## Remaining content

| Path | Topics lacking a deep lesson | Topics below content minimum |
| --- | ---: | ---: |
| DSA | 61 | 62, including Big-O practice debt |
| OOP, architecture, compilers, cloud, software engineering, security | 16 each | 16 each |
| Artificial Intelligence | 15 | 15 |
| Data Science | 15 | 15 |
| C, C++, C#, Python and Java academies | 17 each | 17 each |
| OS, networks, DBMS and ML | 0 | 0 under the current structural minimum |
| **Total** | **272** | **273** |

Every incomplete title and ID is listed in [INCOMPLETE_TOPICS.md](INCOMPLETE_TOPICS.md); the [coverage JSON](CONTENT_COVERAGE.json) gives per-topic lessons and difficulty counts. `CONTENT_BACKLOG.json` records existing debt. Strict validation rejects newly introduced gaps and changed content without matching review certificates. It does not hide or automatically excuse new debt.

The final request that every topic offer a complete educational experience is **not yet satisfied**. Most DSA topics still need genuinely distinct 5/5/5 packs, and the remaining academic/language chapters require original substantive material. The UI continues to report these gaps truthfully. Publication infrastructure and automated execution checks cannot substitute for authoring or expert instructional review.

## Source provenance

Exercism Python revision `6105f6d9d3ef66ce3d5c8f529d2882af3d76b706` and problem-specifications revision `c16d0a21919041be7ec054ec9d3e80549eb8d5f9` are pinned in the import scripts and source records. Full MIT copyright/permission notices are retained in `licenses/`; modified integer arithmetic, cipher assembly and the local Darts illustration are described per record and in `NOTICE.md`. Library Checker material was cached for inspection but is not counted as published content. No proprietary LeetCode dataset or unsupported company report was imported.
