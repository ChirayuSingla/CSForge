# CSForge engineering review

The review covered the source tree, release and setup scripts, router and service boundaries, SQLAlchemy models and migrations, content publication, workspace navigation, dependency manifests, existing verification records and tests. Content checks cover structure and publication evidence. Expert editorial review of all 348 topics remains outside those checks.

## Findings in priority order

| Priority | Finding | Decision and evidence |
| --- | --- | --- |
| Critical | A restore replaces the learner's only local workspace. The original exporter read the tables separately and could offer a file the restore validator would reject. | Read one SQLite snapshot, release its transaction, then run the same validator used by restore. Exercise v1, v2 and v3, invalid rows, foreign keys, size limits and a browser round trip. |
| High | The dashboard counted historical judge passes after questions changed. Practice and topic mastery compared versions. | Use a shared progress calculation. A regression test changes a saved problem, checks all-time and weekly solves, then regrades it and checks the original XP. |
| High | Company preparation repeatedly loaded the full curriculum. Search loaded ORM records including problem test data just to compare names. | Batch the shared company data and project only the fields needed for search. The company regression adds 30 plans and enforces a four-statement budget. |
| Medium | A learner's calendar and the UTC date could disagree. An unavailable priority could leave today's company plan empty. | Convert next local midnight to UTC and filter unpublished topics before assigning dates. Test the last second before midnight and the first second after it. |
| Medium | The search dialog could display an older error after a new search. It reported zero matches while a request was pending. | Cancel obsolete requests and distinguish waiting, empty and failed states. Exercise keyboard focus, failure recovery and navigation in Chrome. |
| Medium | The frontend lockfile triggered four npm advisories. A curriculum regression test expected a single qualifying DSA topic regardless of later publications. | Refresh compatible locked versions and derive the count from the five-per-difficulty rule. Keep assertions on distinct prompts, patterns, array coverage and a known gap. |
| Cosmetic | The hero repeated a static message and an adjacent card repeated the same recommendation. Small status labels competed with study tasks. | Use the first due review, or the lowest assessed score, as the main action. Show today's planner and review queue alongside it. |

## Measured database work

The same seed and an empty learner history were used in both runs. The baseline used Git revision 7cdc4f6 copies of the workspace and companies routers, analytics and connection setup, with the same in-progress curriculum. The comparison counted SELECT statements using SQLAlchemy's `before_cursor_execute` event after startup. Both API requests returned HTTP 200. These counts apply to this fixture.

| Request | Previous reads | Current reads | Validation |
| --- | ---: | ---: | --- |
| `GET /api/companies` with 19 companies | 248 | 4 | Four reads with 30 more companies in the regression fixture |
| `GET /api/search?q=binary` | 4 | 1 | Literal substring search, stable ties and a 25-row cap |

The previous company route loaded all lesson units, practice records and mapping rows inside the company loop, then fetched individual topics. The current route builds a request-local dictionary from a score query, a topic projection and a problem join, then loads the companies. It assembles each roadmap in priority order and puts unassessed topics first. This costs memory proportional to topics and problem links for a single request. It avoids cache invalidation across edits. The JSON response still contains a separate roadmap for each company.

Search still does linear work in the number of titles. The database now ranks results across all four categories before limiting them. Exact matches take priority over prefixes and other substrings. With this catalog size a full-text index would introduce a separate update path and different substring behavior. For a substantially larger practice library, measure search again using a copy of a representative database before choosing an index.

## Walk through a revised question

1. In [the submission route](../backend/app/api/practice.py), follow a successful submission from the saved project to the judge result and its saved question hash.
2. In [the shared progress service](../backend/app/services/practice.py), inspect the grouped attempt count, historical pass and latest matching pass. The query projects a JSON field, so test output stays out of the summary. It still scans attempt history.
3. In [the dashboard](../backend/app/services/analytics.py), inspect the seven local dates and count distinct current solves. In [the learning engine](../backend/app/modules/learning/engine.py), follow only the problems linked to the selected topic.
4. Run the current-version regression in [the Code Lab tests](../tests/test_codelab.py). It changes the constraints in an isolated database. A previous pass yields `needs_revision`. A new current pass restores the solved count without paying XP twice.

A problem signature binds the current checker version, checker mode, contract, constraints and input/output pairs. Scoring by current specification makes the counter decrease when a question changes. History and XP preserve the earlier achievement. The seven-day goal counts a problem at most once, including a repeat pass during the window.

## Data integrity and trade-offs

The read transaction prevents a cross-table snapshot from mixing records from different saves. Validation reconstructs a separate SQLite database with foreign-key checks before the file is offered. This costs an extra validation pass and memory proportional to the snapshot. The portable format supports up to 10,000,000 bytes of compact UTF-8 JSON. A fresh QA export was 5,235,571 bytes. Content and personal work share that allowance. A future format could carry a catalog revision plus personal records and preserve any referenced historical content.

The application assumes a single trusted local user. It binds to loopback and checks the client header and browser origin on writes. A second local process can send the same header. Network service deployment would require separate identity, authorization, storage isolation and execution capacity decisions. The exercise runner depends on Docker and the installed images. The optional AI provider is disabled by default. Its responses are suggestions and its evaluation remains separate from the judge.

## Reproduce the regression checks

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_workspace.py -k "company_query or midnight or snapshot"
.\.venv\Scripts\python.exe -m pytest -q tests/test_codelab.py -k "submission"
```

## Remaining work

1. **Storage.** Exercise export and restore at larger sizes, define import compatibility for historical content, and measure peak memory before changing the portable limit.
2. **Progress.** The dashboard converts activity timestamps in Python for IANA timezone support. Long histories still incur a scan. Test realistic multi-year histories before adding a daily rollup or migration.
3. **Delivery.** The source CI job can skip Docker coverage. An image-enabled acceptance job should report skips independently from passing runtime checks. The editor remains the largest production chunk.
4. **Content.** The [coverage audit](CONTENT_COVERAGE.json) records 258 incomplete topics. Judge fixtures provide repeatable evaluation but require independent editorial checks for ambiguous specifications and incomplete boundary cases.
