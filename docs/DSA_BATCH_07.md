# DSA batch 07: deques

Published 11 December 2026. Continued immediately after the verified linear-structures checkpoint.

## Content and canonical reuse

The new deep chapter explains the double-ended interface, counted ring mapping, backward modulo arithmetic across languages, four endpoint invariants, bounded capacity, alternatives, monotonic dominance/expiry, balanced middle boundaries and 0-1 BFS. It contains two worked cases, a trace, mathematical time/auxiliary/total-space reasoning, five assessment questions and a five-language debugging exercise.

Five new standalone assignments cover a balanced front/middle/back queue, reverse deck construction, exact-count endpoint score selection, a nonlinear robot-window budget, and counting index-distinct optimal bounded-gap subsequences. The inline deque repair adds a sixth canonical question. New questions: **four Medium and two Hard**. Nine existing genuinely related questions are mapped to the deque topic: five FIFO/rotation/prefix-reversal Easy tasks, a monotonic-window Medium task and three deque-based Hard searches/window tasks. The topic has **5 Easy, 5 Medium and 5 Hard** without copying question identities. All nine reused questions retain their exact grading signatures, preserving earlier solve evidence.

## Validation

Initial exact-hash review passed 16 changed records, reusing 355 unchanged certificates, with 19 successful runtime executions. Browser inspection found a real C# nullable-array warning in the input parser; `(char[])null` was corrected to `(char[]?)null`. Targeted review of the affected lesson/question added six successful executions. All 100 lesson and 271 question certificates match current source. No other approved content was regenerated. The final whitespace check also caught an extra blank line emitted by the coverage report generator; its output now ends with exactly one newline, and the check passed after regeneration.

**Ten targeted tests passed, zero skipped**: independent list models for 170 middle/deck/end-score scenarios, 420 exhaustive-interval budget scenarios, exhaustive signed ternary inputs through length six against every eligible index subset, a 100-zero modular counting case, randomized ring transitions, five language-specific faulty-starter checks and private-safe canonical API mappings. The algorithmic references execute in isolated Docker Python. Across this continuation’s two batches, **40 distinct affected tests** passed; across seven recorded batches the cumulative distinct count is 72. Neither figure is a fresh full-suite claim.

Ruff lint/format passed for 122 Python files. Strict structural/debt/hash checks and Git whitespace checks passed. The prior production frontend bundle was reused because no frontend source changed. The existing TestClient deprecation warning remains. No external AI requests were made.

## Browser, compiler and restart evidence

QA used `data/local/qa-dsa-foundations-01.db`, not the personal database. The C# starter failed the odd-capacity sample while capacity one passed, demonstrating why the latter alone cannot detect the direction bug. Two explicit Monaco edits corrected front insertion and the saved source’s nullable separator annotation. All six fixtures passed, with four private inputs/outputs withheld and first-pass coding XP of 25. Final C# compilation reported **zero warnings and zero errors**; an existing nonfatal .NET workload-verification notice remains.

A 100% assessment awarded its first 40 XP. A real server restart preserved the exact 798-byte source, revision-2 coding/assessment evidence and **1 of 1 deep units complete**. Topic mastery is still false until the separate practice requirements are solved. Source SHA-256: `ec314227825684a0eb22d48e779eaa4168607054556637c253483f5409e5770e`. QA project: `lesson-53616d875c096cb43f733e2cf35ed6dd`.

Browser warning/error logs were empty. The observed narrow layout had content width equal to its 703px viewport. The personal academy was refreshed and showed **100 deep lessons / 16 DSA topics at minimum** without any login flow. Actual captures: `deque-07-csharp-graded.jpg`, `deque-07-persisted.jpg` and `deque-07-local-academy.jpg`. A wrapper screenshot failure was resolved using the documented tab screenshot API.

## Personal data and recovery

Publication made an initial backup `pre-content-publication-csforge-20261211-191502-072234.db` and a corrective backup `pre-content-publication-csforge-20261211-191809-661158.db`. Every personal-table fingerprint stayed unchanged. SQLite integrity and foreign-key checks passed. Real export validation accepted **1,860 records / 7,810,125 bytes**, without a restore.

Current actual database: **100 deep lessons, 26 preserved introductions and 271 canonical questions**; **16 DSA topics meet the minimum**. **258 topics remain incomplete, including 47 DSA topics.** Seven batches added 15 deep chapters and 155 canonical entries above the original baseline; ten of those entries expose older complexity assignments through the shared bank.

The personal application stays available at http://127.0.0.1:8000. `Start CSForge.cmd` opens it directly, without GPT login or API keys.

The full source archive, online SQLite snapshot, checksums and completion marker are in [EXECUTION_PROGRESS.json](EXECUTION_PROGRESS.json). The next recorded batch covers the two existing monotonic-stack topic IDs, distinguishing introductory invariants and advanced contributions while preserving canonical question identities. Other DSA topics, language academies, remaining subjects, richer editorial lifecycle states and independent human review remain outstanding.
