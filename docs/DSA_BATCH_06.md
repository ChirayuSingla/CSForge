# DSA batch 06: linked lists, stacks and queues

Published 11 December 2026. This batch continues the previous checkpoint and preserves all earlier approved content and personal learning records.

## Delivered content

Three new deep chapters explain linked identities/ownership and complete-group reversal, duplicate-safe minimum stacks, and counted circular queues. Each includes nine explanation dimensions, two concrete worked cases, an authored trace, mathematical time/auxiliary/total-space reasoning, five assessment questions and a canonical judged exercise. All three have complete C, C++, C#, Python and Java programs, with all 15 implementations executed in the real runtime images.

The original practice pack adds **41 standalone questions plus three inline exercises: 14 Easy, 15 Medium and 15 Hard**. Linked lists and queues each have 5/5/5. Stacks has 6/5/5, retaining both older bracket exercises. Those older bracket questions overlap in concept; the four new Easy assignments plus one bracket assignment still provide five distinct Easy tasks without relying on that overlap.

The advanced assignments include constant-space cyclic intersection, merging aliased sorted chains, weighted expiring LRU, mutable ranked splicing, immutable sequence versions, weighted subarray extrema, variable-width water basins, quota-constrained subsequences, Boolean edit-cost frames, branching queues, direction-aware 0-1 BFS, rectangular maxima, key-state BFS and FIFO medians. Prerequisites, output semantics, complexity assumptions and limitations are explicit. SHA-derived treap priorities model expected balance; worst-case bounds remain stated. No company frequency or official platform difficulty is asserted.

## Validation and observed corrections

Runtime review passed **47 changed records**, reusing 317 unchanged certificates. The initial pass approved 46 records and completed 55 successful runtime executions; a corrected fixture required one additional successful execution. The weighted-range sample [1,3,2] had an incorrect draft expectation of 15; enumerating the three nonzero contributions gives 4+2+6=12. The fixture was corrected before publication. All 99 lesson and 265 question certificates now match their exact source hashes.

**30 affected tests passed with zero skips**: 19 new tests and 11 existing shared-workspace/output-checker regressions. The new checks cover exhaustive functional graphs through four nodes, 130 mutable/persistent sequence scenarios and alias graphs, 150 weighted expiry-cache histories, exhaustive small signed interval arrays, randomized histogram/water/quota problems, 110 Boolean edit enumerations, 120 branching-queue/spatial/order-statistic scenarios, group-reversal cases, ten negative five-language starter checks, publication/private-fixture mappings and no-login local access. Tests execute algorithms in the existing isolated Python image rather than running user programs on the host.

Ruff lint and formatting passed for 117 Python files; strict structural, exact-hash/debt checks and Git whitespace checks passed. No frontend source changed, so the previously built production bundle was reused. One existing Starlette/HTTPX TestClient deprecation warning remains. The historical 236-test full suite was not rerun or relabelled as a current result. Across six content batches, 62 distinct affected tests have been recorded; that cumulative number is not the size of a fresh full-suite run.

## Browser and restart verification

The separate QA database reproduced the stack starter output `2,4` instead of `2,2`. Editing exactly `<` to `<=` in Monaco passed all six judge cases, withheld four private fixture outputs, and awarded the first 25 XP. A 100% assessment awarded the first 40 XP. A real QA server restart preserved the exact 551-byte source, revision-1 coding/assessment evidence and **1 of 1 deep units complete**. The topic remains unmastered because only one Medium question was solved.

Saved source SHA-256: `a3ba005da80b6579c601b1d97b76c765a280996a427e7c9fc0c2ea7863e47a76`. QA project: `lesson-ffafa38fa5802de0acb72ebb720411c2`.

Browser checks also ran the C linked reversal and Java circular queue examples, inspected all five language implementations, advanced the queue trace, rendered the linked complexity derivation, and opened the personal academy directly without login. Final browser warning/error logs were empty. Captures are `linear-06-local-academy.jpg`, `linear-06-linked-complexity.jpg`, `linear-06-stack-workspace.jpg` and `linear-06-stack-persisted.jpg`; all are actual application captures. QA evidence belongs to the separate test database.

## Local access

`Start CSForge.cmd` now starts the installed application and opens the default browser, without GPT login, ChatGPT, Codex or API keys. It reuses a healthy CSForge instance and checks API identity before reusing port 8000. Its console stays open while a newly launched server runs; Ctrl+C stops it. No PowerShell execution-policy change is required. The application remains loopback-only, and external AI remains optional.

## Publication and recovery

Personal publication saved `data/local/pre-content-publication-csforge-20261211-180405-393215.db`. Every personal-table fingerprint stayed unchanged: preferences 1, companies 19, activities 3, with no personal projects, submissions or learning evidence introduced. SQLite integrity and foreign-key checks passed. Real backup export/validation accepted **1,835 records / 7,665,162 bytes** without a restore.

The local database now contains **99 deep lessons, 26 preserved introductions and 265 canonical questions**. Fifteen DSA topics meet the recorded minimum. **259 topics remain incomplete, including 48 DSA topics.** Six batches have added 14 deep chapters and 149 canonical entries over the original baseline, including ten old complexity assignments newly exposed through the shared bank.

The recoverable source archive, SQLite snapshot, SHA manifests and completion marker are recorded in [EXECUTION_PROGRESS.json](EXECUTION_PROGRESS.json). Source checkpoints now include the Windows launcher. The next batch covers deques and the two preserved monotonic-stack curriculum IDs, reusing related canonical questions rather than cloning them. Remaining DSA, language depth, academic chapters, richer editorial lifecycle states and independent human review are still outstanding.
