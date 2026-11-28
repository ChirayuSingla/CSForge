"""Authored deep units. Unwritten curriculum topics remain explicit outlines."""

from .authoring import MONGO, SQLITE, complexity, example, implementation, task, unit
from .authoring import question as q
from .language_content import LANGUAGES_CONTENT


def arrays_unit():
    sections = [
        "An array is an indexed sequence whose logical positions run from zero to n−1. A contiguous fixed-width representation locates element i at base+i×width. Python lists instead store a contiguous array of object references, so the pointed-to objects need not be contiguous. The access contract and representation must be distinguished.",
        "Indexed storage makes repeated positional reads cheap and traversal predictable. A single scan can aggregate a batch without storing a second copy, while prefix information can answer repeated queries. Arrays exist because dense, ordered data benefits from locality and a simple address rule; arbitrary insertion near the front remains expensive.",
        "During a left-to-right scan, maintain an invariant about the processed prefix. For running maxima, before iteration i the state is the greatest element in positions 0 through i−1. Reading a[i] and replacing the state only when larger preserves that invariant. Initialize from the first element for nonempty input; zero is not a valid universal maximum.",
        "Use arrays when positional access, compact iteration or interoperability with numeric libraries matters. Use a linked structure when stable node identity and local splicing dominate; use a map when the key space is sparse. A streaming maximum does not need random access at all, so retaining the entire sequence is optional for that operation.",
        "An array provides constant-cost indexed access under a fixed-width RAM model and good spatial locality. Resizable arrays reserve capacity and occasionally copy elements, trading unused space for amortized append efficiency. Removing a front element can shift n−1 entries; a convenient API does not make this operation constant time.",
        "A linked list replaces arithmetic addressing with pointer traversal, reducing locality and making indexed access linear. A deque supports efficient operations at both ends. A hash map handles sparse keys with expected lookup bounds under hashing assumptions. Prefix arrays spend linear additional space to avoid repeated range scans on static data.",
        "Common errors include accessing index n, initializing maxima to zero for all-negative input, confusing capacity with length, and mutating a container while using stale iterators. An empty sequence needs a specified output contract. In fixed-width languages, an index multiplication or numeric aggregation can overflow even if each individual value fits.",
        "Arrays underpin image pixels, telemetry batches, compiler token streams and database execution vectors. A running maximum can track a high-water mark in a sensor stream. The same invariant generalizes to prefix minima and running sums, while range queries require a different retained summary because a maximum cannot be subtracted like a sum.",
        "Start an interview explanation with the input and output contract, then give a loop invariant and boundary examples. For a scan, prove each element is visited once and explain whether the input is stored or streamed. If updates or repeated queries are added, reconsider the representation rather than keeping the original complexity claim.",
    ]
    code = """import sys
v=list(map(int,sys.stdin.read().split()))
n=v[0]; a=v[1:1+n]
best=None; out=[]
for x in a:
    if best is None or x>best: best=x
    out.append(str(best))
print(' '.join(out))
"""
    return unit(
        "arrays-invariants",
        "arrays",
        "Arrays, representation and scan invariants",
        "beginner",
        sections[0],
        sections,
        [
            example(
                "Scan mixed values",
                "4\n3 -2 5 4",
                [
                    "Initialize the state from 3, so the first prefix maximum is 3.",
                    "The next value −2 cannot exceed 3; reading 5 raises the state to 5.",
                    "The last value 4 leaves the state unchanged; emit one maximum per prefix.",
                ],
                "3 3 5 5",
                sections[2],
            ),
            example(
                "Expose the initialization bug",
                "3\n-8 -3 -9",
                [
                    "A zero-initialized maximum would invent a value absent from the input.",
                    "Initialize from −8, then replace it with −3 on the second iteration.",
                    "The final −9 does not increase the maximum; the result retains negative values.",
                ],
                "-8 -3 -3",
                sections[6],
            ),
        ],
        [implementation("python", code, "4\n3 -2 5 4\n", "3 3 5 5", sections[2])]
        + [
            implementation(
                lang,
                data["code"],
                "3\n4 -2 9\n",
                "11",
                "This language comparison implements a sum scan rather than running maxima. " + sections[0],
            )
            for lang, data in LANGUAGES_CONTENT.items()
            if lang != "python"
        ],
        complexity(
            "n is the number of array values; each value is bounded by one million in the graded exercise.",
            "Theta(n)",
            "Theta(1) aggregation state; Theta(n) buffered output",
            "Theta(n) with the displayed input parser and output list.",
            [
                "Reading the n values takes n conversions and retains n parsed integers.",
                "The loop performs one comparison and at most one assignment per value.",
                "The displayed program stores n output strings; a streaming writer can avoid that output buffer.",
            ],
            sections[4],
            sections[8],
        ),
        [
            q(
                "predict",
                "What are the running maxima of [-4, -7, -1]?",
                ["-4 -4 -1", "0 0 0", "-4 -7 -1"],
                0,
                "The state describes the maximum of the processed prefix, including negative values.",
            ),
            q(
                "debug",
                "Why is best=0 an invalid initialization for general integers?",
                [
                    "It produces an invented maximum when every value is negative",
                    "It always overflows",
                    "It prevents constant-time indexing",
                ],
                0,
                "Zero is not an identity for maximum over arbitrary signed values; use the first element or an explicit empty state.",
            ),
            q(
                "complexity",
                "Deleting the first element of a contiguous dynamic array usually costs what?",
                [
                    "Linear work to shift later elements",
                    "Constant work in every implementation",
                    "Logarithmic work from binary search",
                ],
                0,
                "Preserving order in contiguous storage generally requires shifting the remaining elements one position.",
            ),
            q(
                "select-structure",
                "Which requirement favors a deque over a basic contiguous array?",
                [
                    "Frequent insertion and removal at both ends",
                    "Only repeated indexed reads",
                    "Dense matrix arithmetic",
                ],
                0,
                "A deque is designed for efficient end operations; its representation trades off other access and locality properties.",
            ),
            q(
                "assessment",
                "What must the invariant describe immediately before iteration i?",
                [
                    "The maximum among positions strictly before i",
                    "The value at the final position only",
                    "The capacity of the allocation",
                ],
                0,
                "The processed-prefix invariant provides both an induction step and a direct correctness argument at termination.",
            ),
        ],
        [
            task(
                "prefix-maxima",
                "Repair a maximum scan",
                "Read n followed by n signed integers, with 0≤n≤10000 and |a[i]|≤1000000. Print the maximum for each nonempty prefix, separated by spaces. For n=0 print an empty line. Repair the initialization bug and handle the empty input sequence.",
                [
                    ("4\n3 -2 5 4\n", "3 3 5 5"),
                    ("0\n", ""),
                    ("3\n-8 -3 -9\n", "-8 -3 -3"),
                    ("1\n-5\n", "-5"),
                    ("4\n2 2 1 9\n", "2 2 2 9"),
                ],
                sections[6],
                kind="debug",
                starter={"python": code.replace("best=None", "best=0").replace("best is None or ", "")},
            )
        ],
        simulation={
            "kind": "array",
            "cells": [3, -2, 5, 4],
            "steps": [
                "Before the scan, no prefix has been processed.",
                "After index 0 the maximum is 3.",
                "After index 1 the maximum is still 3.",
                "After index 2 the maximum becomes 5.",
                "After index 3 the maximum remains 5.",
            ],
        },
        practice=[
            "array-total",
            "array-min-index",
            "array-rotate",
            "array-runs",
            "array-dedupe",
            "array-kadane",
            "array-product",
            "array-zero-matrix",
            "array-intervals",
            "array-three-sum",
            "array-rain",
            "array-missing",
            "array-histogram",
            "array-inversions",
            "array-window-median",
        ],
    )


def sql_unit():
    sections = [
        "A relational database represents facts in tables with named columns and constraints. A query describes a resulting relation; its logical meaning does not specify one physical algorithm. In this playground, learners has one row per learner and attempts references learners through learner_id, making one-to-many joins explicit and reproducible.",
        "Separating learners from attempts avoids repeating a person’s name and track in every attempt. Keys identify entities, foreign keys describe references, and queries reconstruct views when needed. This separation makes updates consistent, but it requires reasoning about joins, missing matches and the cardinality of intermediate results.",
        "Reason logically from FROM and JOIN through WHERE, grouping, HAVING, projection and ordering. An inner join emits one row for every matching pair. GROUP BY changes granularity; a window function annotates rows without collapsing them. SQL NULL uses three-valued logic, so WHERE keeps only predicates that evaluate to true.",
        "Use joins to combine related entities and aggregates to summarize groups. Use a CTE to name an intermediate query and a window function for ranks or running values that preserve row identity. Avoid joining unrelated keys or applying a row predicate after aggregation without checking its meaning; ambiguous order must be resolved with ORDER BY.",
        "Declarative queries permit an optimizer to choose scans, indexes and join algorithms. Indexes can reduce reads for selective predicates but add write and storage costs. An index does not change the required logical answer. The tiny fixture is useful for correctness; timing a few rows cannot establish a production performance improvement.",
        "A correlated subquery can express a relation that also has a join formulation, with different readability and planner behavior. Denormalized tables reduce some joins while duplicating facts. Materialized results trade freshness and write complexity for faster reads; an ordinary view stores a query definition rather than its rows.",
        "COUNT(*) on a left join counts its preserved unmatched row, whereas COUNT(attempts.id) ignores the NULL id. Filtering a right-table column in WHERE can accidentally remove unmatched rows. UPDATE without a deliberate predicate affects every matching row, and a transaction must be closed explicitly in the same playground run.",
        "Applications include analytics, reporting, inventory and transactional systems. A learning dashboard can aggregate minutes by learner, rank attempts within each learner and retain learners with no attempts. These are different output granularities; choosing the relation first makes the query easier to verify than guessing syntax.",
        "Explain the schema, key constraints and expected output rows before optimizing. Trace a small join by hand, distinguish WHERE from HAVING, and discuss NULL handling. For a performance question, ask about table sizes, selectivity and indexes, then inspect an execution plan instead of claiming that every join is quadratic.",
    ]
    query = "SELECT l.name, SUM(a.minutes) AS total FROM learners l JOIN attempts a ON a.learner_id=l.id GROUP BY l.id,l.name ORDER BY l.id;"
    return unit(
        "sql-relations",
        "dbms-sql-queries",
        "Relational queries, joins and result granularity",
        "intermediate",
        sections[0],
        sections,
        [
            example(
                "Aggregate a one-to-many relation",
                "Ada has attempts of 20 and 35 minutes; Lin has one of 25.",
                [
                    "Join each attempt to exactly one learner through its key.",
                    "Group the joined pairs by learner identity.",
                    "Sum minutes within each group and order the projected rows.",
                ],
                "Ada 55; Lin 25",
                sections[2],
            ),
            example(
                "Preserve an unmatched learner",
                "Noor has no attempt rows.",
                [
                    "Start with learners and use LEFT JOIN so Noor is retained.",
                    "The unmatched pair has NULL attempt columns.",
                    "COUNT(a.id) yields zero while COUNT(*) would count the preserved row.",
                ],
                "Noor 0",
                sections[6],
            ),
        ],
        [implementation("sql", query, "", None, sections[2])],
        complexity(
            "L is the learner count, A the attempt count, and J the number of emitted joined rows.",
            "Plan-dependent: indexed probes, scans or other join algorithms",
            "Plan-dependent grouping, sorting and temporary state",
            "Stored tables plus indexes and query working state.",
            [
                "The logical join emits J matching pairs; any materialized output requires at least proportional output work.",
                "An index on attempts.learner_id may permit probes, while a scan plan may be cheaper for a broad query.",
                "Grouping and ORDER BY may need additional structures; use EXPLAIN QUERY PLAN to inspect this SQLite execution.",
            ],
            sections[4],
            sections[8],
        ),
        [
            q(
                "predict",
                "Ada has two attempts. How many rows does an ungrouped inner join emit for Ada?",
                ["Two", "One regardless of matches", "Zero"],
                0,
                "An inner join emits every matching learner-attempt pair, so two attempts produce two rows.",
            ),
            q(
                "debug",
                "Which count gives zero for an unmatched learner after a left join?",
                ["COUNT(a.id)", "COUNT(*)", "COUNT(l.name)"],
                0,
                "The preserved learner row has NULL attempt id; COUNT(column) ignores NULL while COUNT(*) counts that row.",
            ),
            q(
                "mcq",
                "Which clause filters already aggregated groups?",
                ["HAVING", "WHERE before grouping", "ORDER BY"],
                0,
                "HAVING evaluates predicates on groups; WHERE filters input rows before those groups are formed.",
            ),
            q(
                "assessment",
                "How does ROW_NUMBER differ from GROUP BY?",
                [
                    "It annotates rows without collapsing the partition",
                    "It always reduces each partition to one row",
                    "It creates a persistent index",
                ],
                0,
                "Window functions compute across a partition while retaining individual output rows.",
            ),
            q(
                "complexity",
                "Why can the same SQL query have different runtime costs?",
                [
                    "The optimizer may select different physical plans for different data and indexes",
                    "SQL promises one fixed nested-loop algorithm",
                    "Column names determine asymptotic bounds",
                ],
                0,
                "Logical results are specified separately from physical access paths, and plan costs depend on actual data and indexes.",
            ),
        ],
        database_exercises=[
            "sql-select",
            "sql-filter",
            "sql-join",
            "sql-group",
            "sql-having",
            "sql-subquery",
            "sql-cte",
            "sql-window",
            "sql-left-join",
            "sql-insert",
            "sql-update",
            "sql-delete",
            "sql-view",
            "sql-index",
            "sql-transaction",
            "sql-recursive",
        ],
        references=[SQLITE],
    )


def mongo_unit():
    sections = [
        "MongoDB stores BSON documents in collections. A document can contain arrays and nested objects, so related values may be embedded rather than placed in separate rows. The fixture embeds a learner’s skills and references learners from attempts by learner_id. Both patterns are real modeling choices with different update and read behavior.",
        "Embedding can retrieve a bounded, frequently read aggregate in one document access, while references avoid unbounded duplication and independent update conflicts. The choice starts with access patterns and ownership. Documents do not remove the need for schema decisions, validation, indexes or reasoning about consistency.",
        "A find operation applies a filter, projection, sort and limit. An aggregation pipeline transforms a stream stage by stage: match selects documents, unwind expands array elements, group changes granularity and lookup joins referenced collections. A projection that excludes _id must say so explicitly when a name-only result is required.",
        "Embed small values that share ownership and are usually read together. Reference independently growing entities or relationships with many-to-many reuse. Use aggregation when transformations naturally compose; avoid allowing a single parent document to grow without a bound. The editor accepts structured JSON operations rather than executing user JavaScript.",
        "A flexible document shape makes some evolving application data convenient, but consistency rules still need enforcement. Indexes accelerate supported access patterns while increasing write and storage work. The isolated replica set supports real transactions, although this small exercise environment cannot model a distributed cluster’s availability or latency.",
        "A relational design can normalize the same learner and attempt facts and join them explicitly. An embedded design can avoid one read at the cost of duplicating changing data. A computed summary can speed reads but must be updated reliably. Compare consistency, cardinality and dominant queries instead of choosing a database by document syntax alone.",
        "An update needs an intentional filter and update operators such as $set. A missing filter can affect every document. Unwind multiplies rows, so later sums may double-count parent fields. Grouped output order is unspecified until sorted, and a successful write acknowledgement is different from a query of the resulting persisted state.",
        "Product catalogs, user profiles and event metadata often contain bounded nested structures that map naturally to documents. Analytical pipelines can count skills or join attempt results to profiles. The fixture supports both, allowing a direct comparison of embedding for skills and referencing for an independently growing attempt history.",
        "Discuss an example access pattern, document size growth, index choice and update boundaries. For a pipeline, state the shape and cardinality after every stage. For a transaction, explain which multi-document invariant requires atomicity and distinguish that requirement from the atomic update already available within one document.",
    ]
    query = '{"operation":"aggregate","collection":"attempts","pipeline":[{"$group":{"_id":"$learner_id","total":{"$sum":"$minutes"}}},{"$sort":{"_id":1}}]}'
    return unit(
        "mongo-documents",
        "dbms-nosql-modeling",
        "Document modeling and aggregation pipelines",
        "intermediate",
        sections[0],
        sections,
        [
            example(
                "Unwind an embedded array",
                "Ada has [arrays, search]; Sam has [arrays, graphs].",
                [
                    "Unwind each learner’s skills into separate documents.",
                    "Group by the resulting skill value and count each document.",
                    "Sort by skill name to produce a deterministic result.",
                ],
                "arrays:2, graphs:1, search:1",
                sections[2],
            ),
            example(
                "Reference an independent history",
                "Learner 1 is referenced by attempt 1 and attempt 2.",
                [
                    "Keep the bounded profile separate from an expanding attempt collection.",
                    "Use lookup on learner _id and attempt learner_id to collect matches.",
                    "Project the name and size of the joined array for a per-learner summary.",
                ],
                "Ada:2",
                sections[6],
            ),
        ],
        [implementation("mongodb", query, "", None, sections[2])],
        complexity(
            "D is the input document count; U is the number after array expansion; G is the group count.",
            "Plan- and pipeline-dependent; at least proportional to examined and emitted data",
            "Grouping and sorting state depends on G and retained fields",
            "Documents and indexes plus temporary pipeline state.",
            [
                "An unindexed match may examine D documents, while a supported selective index can reduce examined documents.",
                "Unwind emits U documents, which may be much larger than D when arrays are long.",
                "Grouping retains group state and sorting may add G log G comparisons; inspect explain for the actual access path.",
            ],
            sections[4],
            sections[8],
        ),
        [
            q(
                "select-structure",
                "Which relation is most suitable for bounded embedding in this fixture?",
                [
                    "A learner’s small skills list",
                    "An indefinitely growing cross-user attempt log",
                    "Every unrelated learner profile",
                ],
                0,
                "A small, co-owned list often shares a read and update boundary with its parent; unbounded independent growth favors separate documents.",
            ),
            q(
                "predict",
                "Two documents contain arrays of lengths 2 and 3. What can unwind emit?",
                ["Five documents when all array elements are retained", "Exactly two documents", "Exactly one group"],
                0,
                "Unwind emits one pipeline document per array element; the stream cardinality changes before subsequent stages.",
            ),
            q(
                "debug",
                "Why might a name-only find still return _id?",
                [
                    "MongoDB includes _id unless the projection explicitly excludes it",
                    "Sort inserts _id into every projection",
                    "A name field cannot be projected",
                ],
                0,
                "An inclusion projection retains _id by default; use _id:0 when the output contract requests only name.",
            ),
            q(
                "assessment",
                "What does a successful update acknowledgement establish?",
                [
                    "The write was processed; a separate state query verifies the intended resulting values",
                    "Every application invariant is necessarily correct",
                    "An index was automatically selected",
                ],
                0,
                "Acknowledgement and semantic verification are different; grading mutation exercises queries the resulting document state.",
            ),
            q(
                "mcq",
                "When is a multi-document transaction useful?",
                [
                    "When one invariant requires several document changes to commit atomically",
                    "For every read projection",
                    "To remove all need for indexes",
                ],
                0,
                "Transactions make a group of changes atomic but add coordination cost; single-document updates already have their own atomicity boundary.",
            ),
        ],
        database_exercises=[
            "mongo-find",
            "mongo-array",
            "mongo-group",
            "mongo-match",
            "mongo-insert",
            "mongo-update",
            "mongo-delete",
            "mongo-unwind",
            "mongo-lookup",
            "mongo-index",
            "mongo-transaction",
        ],
        references=[MONGO],
    )


def systems_lessons():
    return [arrays_unit(), sql_unit(), mongo_unit()]
