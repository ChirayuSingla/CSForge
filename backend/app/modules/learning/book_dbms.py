"""Relational chapters with real SQLite examples and linked SQL practice."""

from . import models_dbms as m
from .chapter import Model, chapter

SQLITE = {"title": "SQLite SQL language reference", "url": "https://www.sqlite.org/lang.html"}
SCHEMA = {
    "title": "MIT 6.830: schema design readings",
    "url": "https://ocw.mit.edu/courses/6-830-database-systems-fall-2010/pages/readings/lec3/",
}


def spec(fn, contract, cases, steps, time, space, derivation, size):
    return Model(
        fn,
        contract,
        cases,
        steps,
        time,
        space,
        size,
        derivation,
        "The bound accounts for the reference representation and materialized output. SQL optimizer choices and temporary structures can change exact work; a semantic query does not promise a particular physical plan. Empty inputs and NULL values follow the stated SQLite query rules.",
        "Input identifiers and scalar values obey the exercise bounds. SQLite examples create fresh in-memory tables inside the isolated Python runtime; their fixtures are separate from the shared SQL playground. Algorithmic models explicitly state which transaction or dependency behavior they represent.",
    )


def lessons():
    out = []

    def add(topic, title, tier, sections, model, core, error, exercises=(), references=None):
        item = chapter(topic, title, tier, sections, model, references or [SQLITE], core, error)
        item["content"]["database_exercises"] = list(exercises)
        out.append(item)

    add(
        "dbms-relational-modeling",
        "Relations, candidate keys and referential constraints",
        "beginner",
        [
            "A relation describes tuples over named attributes, while a relational schema states the attributes and integrity rules that legal instances must satisfy. A candidate key is a minimal set of attributes that identifies a tuple. SQL tables provide practical relational storage but can contain duplicates unless the declared constraints prevent them.",
            "Separating entities and relationships lets a system store facts once and connect them through stable identifiers. Without database-enforced keys, duplicate identities can silently multiply joins. A foreign key protects a reference relationship even when several application paths or concurrent clients write the database.",
            "The reference creates department IDs as a primary key and employee IDs as another primary key. Each employee has a non-null department reference to an existing department. SQLite foreign-key enforcement is enabled before insertion. A duplicate primary key or an orphan employee makes the proposed instance invalid.",
            "Use a relation for a well-defined set of facts and choose keys from the business identity requirements. A surrogate key can simplify references but does not replace a needed uniqueness rule on a natural identifier. Model optional relationships explicitly: a nullable foreign key and a mandatory non-null relationship have different legal states.",
            "Constraints prevent invalid states at the storage boundary, while maintaining indexes and checking references adds write work. A schema that is too permissive shifts integrity checks into every caller; an overly restrictive schema can reject legitimate business states. Entity and relationship cardinalities must therefore be justified from domain rules.",
            "An ER model emphasizes entities, attributes and cardinalities before mapping them to tables. A join table represents many-to-many relationships through references to both endpoints. Document storage can embed related data under different access and consistency tradeoffs, but changing representation does not eliminate the need to define identity and ownership.",
            "Do not infer a functional dependency merely because today’s sample rows happen to contain unique values. A foreign key is not the same as a unique key on its referencing column. In SQLite, configuring foreign-key enforcement on the connection is a real requirement, so declaring REFERENCES without checking that setting is insufficient evidence.",
            "Account ownership, course enrollment and order-line schemas rely on stable keys and explicit relationships. Schema tests should include duplicate IDs, missing parents and valid multiple children per parent. A diagram supports review, while actual constraint enforcement proves which proposed instances the running database accepts.",
            "Identify candidate keys and relationship cardinalities before writing CREATE TABLE. Explain why two employees may reference one department, why a missing department is invalid here, and how an optional relationship changes the schema. Distinguish logical identity, a chosen primary key and the physical index used to enforce it.",
        ],
        spec(
            m.relational_constraints,
            'Read JSON departments (at most 1000 distinct intended integer IDs) and employees (at most 1000 [employee_id,department_id] rows). IDs are nonnegative integers <=10000. A department ID and employee ID must each be unique, and every employee must reference an existing department. Return {"valid":true} exactly when all primary-key, non-null and foreign-key constraints accept the proposed instance; otherwise return false in valid.',
            [
                ({"departments": [1, 2], "employees": [[10, 1], [11, 1]]}, {"valid": True}),
                ({"departments": [1], "employees": [[10, 2]]}, {"valid": False}),
                ({"departments": [1, 1], "employees": []}, {"valid": False}),
            ],
            [
                [
                    "Insert distinct departments one and two.",
                    "Employee IDs ten and eleven are distinct and both reference existing department one.",
                    "All declared constraints hold, so valid is true.",
                ],
                [
                    "Insert the sole department one.",
                    "Employee ten references department two, which is absent.",
                    "Enabled foreign-key enforcement rejects the instance.",
                ],
            ],
            "O((d+e) log(d+e+1)) comparison-work upper bound for indexed key checks",
            "O(d+e) in-memory tables and indexes",
            [
                "Insert d department keys into an indexed primary-key structure.",
                "Each of e employees needs its own key check and a parent-key lookup.",
                "Using logarithmic indexed-key operations gives the stated upper bound, while stored table/index state grows linearly.",
            ],
            "d is the number of department rows and e the number of employee rows; database page and I/O constants are abstracted.",
        ),
        "A foreign key restricts references to legal parent identities; it does not require one child per parent.",
        "A foreign key always makes its referencing column unique.",
        references=[
            SQLITE,
            {"title": "SQLite foreign-key enforcement", "url": "https://www.sqlite.org/foreignkeys.html"},
        ],
    )
    add(
        "sql-joins",
        "Join cardinality, matching and NULL extension",
        "beginner",
        [
            "A join combines rows according to a predicate. An inner join emits matching pairs, so one left row can appear several times when several right rows match. A left outer join also emits an unmatched left row with NULLs for the right side. Join cardinality follows matches and constraints, not a promise that output length equals either input length.",
            "Related facts often belong in separate tables, such as a person and their orders. Joining reconstructs the requested view without storing every combination redundantly. Reasoning about multiplicity is essential because a correct-looking total can be inflated when one-to-many relationships are joined before aggregation.",
            "The reference loads left entities and right rows that carry an owner ID. It matches r.owner=l.id and returns left ID, name and right amount. LEFT JOIN preserves a left entity with no matching right row. ORDER BY left ID and right ID establishes a deterministic presentation without claiming that tables have an inherent row order.",
            "Use inner joins when the result requires a matching related row, and left joins when absence itself must remain visible. Put conditions in ON or WHERE according to the intended unmatched-row behavior. A WHERE condition rejecting NULL right values can remove the rows that an outer join had preserved.",
            "Normalized storage reduces repeated entity facts, while joins add matching and potentially large intermediate results. A key constraint can prove at-most-one matching row on one side; without it, repeated matches are legal. Indexes and join algorithms affect physical cost while the logical predicate determines correctness.",
            "EXISTS answers whether a match exists without requesting every matching pair. A correlated subquery can express related conditions, while an explicit join often makes multiplicity easier to inspect. Aggregating the many side before joining can prevent accidental multiplication when the desired output is one summary per entity.",
            "Do not join unrelated name strings when stable identifiers define the relationship. Do not replace ON with an omitted condition and accidentally form a Cartesian product. COUNT(*) over a left-joined result counts its null-extended row; count an appropriate non-null right identifier when measuring actual matches.",
            "Reports, billing summaries and access-control views use joins across several cardinalities. Verify a tiny fixture containing one-to-zero, one-to-one and one-to-many cases before optimizing. An execution plan helps explain work, but a fast incorrect join still produces incorrect business results.",
            "Predict the output row count before executing the query, then justify every matched or null-extended row. Explain how a right-side WHERE predicate changes a left join and how a uniqueness constraint changes cardinality. Separate the logical join from nested-loop, hash or merge physical strategies.",
        ],
        spec(
            m.joined_rows,
            'Read JSON left rows [id,name], right rows [right_id,owner_id,amount], and mode "inner" or "left". Each side has at most 1000 rows and unique nonnegative IDs <=10000. Amounts are integer or null. Match owner_id to left id and return [left_id,name,amount] rows ordered by left ID then matching right ID. LEFT mode emits one null-amount row for each unmatched left entity.',
            [
                (
                    {"left": [[1, "Ada"], [2, "Lin"]], "right": [[10, 1, 7], [11, 1, 9]], "mode": "inner"},
                    [[1, "Ada", 7], [1, "Ada", 9]],
                ),
                (
                    {"left": [[1, "Ada"], [2, "Lin"]], "right": [[10, 1, 7]], "mode": "left"},
                    [[1, "Ada", 7], [2, "Lin", None]],
                ),
                ({"left": [], "right": [], "mode": "left"}, []),
            ],
            [
                [
                    "Left entity one matches right rows ten and eleven.",
                    "Emit two pairs for Ada because both matches are valid.",
                    "Entity two has no match and inner join omits it.",
                ],
                [
                    "Ada matches right row ten and emits amount seven.",
                    "Lin has no matching right row.",
                    "LEFT JOIN retains Lin with a null right amount.",
                ],
            ],
            "O((l+r) log(l+r+1)+l*r+k log(k+1)) conservative comparison-work upper bound",
            "O(l+r+k) stored rows and materialized join output",
            [
                "Load indexed identity columns for l left and r right rows.",
                "A basic nested-loop strategy can inspect l*r candidate pairs, although SQLite may choose an indexed plan.",
                "Materializing and ordering k output rows can add O(k log(k+1)); the bound does not assert a specific optimizer plan.",
            ],
            "l and r are input row counts, and k is the number of returned matched or null-extended rows.",
        ),
        "A join emits matching pairs, so multiple matches can repeat a left entity.",
        "An inner join must return exactly one result per left row.",
        ("sql-join", "sql-left-join"),
    )
    add(
        "dbms-data-modification",
        "Data modification, constraints and statement recovery",
        "beginner",
        [
            "INSERT adds rows, UPDATE changes rows selected by a predicate, and DELETE removes selected rows. Each operation must preserve the database’s declared constraints. A statement that matches no row can be a successful no-op; that differs from a rejected statement that violates a primary key or another integrity rule.",
            "Applications need a predictable way to change state without leaving partial invalid results. Parameter binding separates values from SQL syntax and avoids constructing a different statement from user text. Transaction boundaries decide which collection of statements succeeds or is rolled back together.",
            "The reference stores people by unique ID. Each requested modification executes under a savepoint; a constraint failure rolls back that request to its savepoint and increments rejected. Earlier accepted modifications remain in the working transaction. The final query reports current rows in ID order, without pretending that an in-memory exercise is durable storage.",
            "Use explicit WHERE predicates for targeted changes and inspect affected-row semantics when the caller needs to know whether an identity existed. Decide whether a batch should be all-or-nothing or permit isolated rejections. The savepoint behavior here deliberately chooses per-request rejection within one working session.",
            "Database constraints centralize integrity, while savepoints add state-management work and require careful error handling. Very large modification transactions can retain locks or grow journals. Splitting a batch improves bounded work but changes atomicity, so performance tuning must preserve the application’s required failure semantics.",
            "An upsert can express insert-or-update behavior under a specified conflict target; it is not equivalent to silently ignoring every error. A staging table can validate a batch before applying it. Optimistic version predicates can prevent overwriting concurrent changes that a caller did not observe.",
            "Do not omit WHERE from an intended single-row UPDATE or DELETE. A duplicate primary key should not overwrite the existing row unless an explicit supported conflict rule says so. Rolling back the entire connection after one failed request would lose earlier accepted work under this exercise’s savepoint contract.",
            "Administrative tools and import jobs need both an integrity policy and a rejection report. Test duplicate identities, nonexistent update targets and delete operations that match nothing. Keep a record of rejected input at the application boundary without conflating a rejected row with a committed database mutation.",
            "Trace a batch containing a successful insert and a duplicate-key failure, then explain which state survives. Compare statement rollback, savepoint rollback and whole-transaction rollback. Show why parameter binding matters and how a version condition could protect an update from lost changes.",
        ],
        spec(
            m.modify_rows,
            'Read JSON initial as [id,name] rows with distinct IDs and operations of at most 1000 ["insert",id,name], ["update",id,name] or ["delete",id]. IDs are nonnegative integers <=10000 and names are non-null strings <=100 characters. Reject duplicate-key inserts without changing existing rows; update/delete of an absent ID are no-ops. Return rows ordered by id and rejected constraint-failure count. Earlier accepted requests survive a later rejected request.',
            [
                (
                    {
                        "initial": [[1, "Ada"]],
                        "operations": [["insert", 2, "Lin"], ["update", 1, "Ada L"], ["delete", 2]],
                    },
                    {"rows": [[1, "Ada L"]], "rejected": 0},
                ),
                (
                    {"initial": [[1, "Ada"]], "operations": [["insert", 1, "Other"]]},
                    {"rows": [[1, "Ada"]], "rejected": 1},
                ),
                ({"initial": [], "operations": [["delete", 9]]}, {"rows": [], "rejected": 0}),
            ],
            [
                [
                    "Insert Lin with unused ID two.",
                    "Update Ada’s name at ID one without changing identity.",
                    "Delete ID two; only the updated Ada row remains.",
                ],
                [
                    "ID one is already occupied by Ada.",
                    "The new insert violates its primary key and is rolled back to the request savepoint.",
                    "Preserve Ada and report one rejected request.",
                ],
            ],
            "O((n+q) log(n+q+1)+n) indexed-operation upper bound",
            "O(n+q) upper bound for table and working transaction state",
            [
                "Load n initial keyed rows into the in-memory table.",
                "Each of q modifications performs a bounded number of indexed key operations and savepoint statements.",
                "The final primary-key ordered read scans the retained rows; physical page and journaling constants are not measured here.",
            ],
            "n is the initial row count and q the number of requested modifications; names are bounded strings.",
        ),
        "A rejected constrained statement and a valid statement matching no rows have different outcomes.",
        "Every update of an absent ID is necessarily a constraint violation.",
        ("sql-insert", "sql-update", "sql-delete"),
    )
    add(
        "dbms-normalization",
        "Functional dependencies, closures and lossless decomposition",
        "intermediate",
        [
            "A functional dependency X→Y states that equal X values require equal Y values in every legal instance. Attribute closure X+ contains every attribute implied by X under the stated dependencies. Candidate keys are minimal attribute sets whose closure covers the relation; observed uniqueness in one sample does not establish a dependency.",
            "Repeated facts can create update, insertion and deletion anomalies. For example, storing DepartmentName with every EmployeeID repeats a department fact when DepartmentID determines DepartmentName. Normalization analyzes these dependencies so that schema boundaries reflect which facts depend on which identifiers.",
            "The closure algorithm starts with the supplied attributes and repeatedly applies a dependency whenever its left side is already included. Add its right side and continue until a full pass adds nothing. Termination follows because the closure only grows within a finite attribute universe; this computes implications, not a physical database index.",
            "Use closure to test superkeys, compare candidate keys and reason about decomposition. First normal form concerns the chosen atomic attribute domains; second normal form excludes partial dependencies of non-prime attributes on candidate keys; third normal form applies its superkey-or-prime-attribute condition to nontrivial dependencies. State the candidate keys before using these definitions.",
            "BCNF requires every nontrivial determinant to be a superkey. Decomposing can reduce redundancy but introduces joins and may not preserve every dependency in a directly enforceable form. A decomposition must be checked for lossless reconstruction; splitting tables simply because they are large does not establish that property.",
            "A dependency-preserving 3NF design can be preferable when enforcing all dependencies locally is important, even when a BCNF decomposition would require additional cross-table checks. Deliberate denormalization can improve selected reads at a maintenance and consistency cost. It should follow measured access needs and an explicit update protocol.",
            "Do not equate a primary key declaration with the complete set of candidate keys, and do not assume every transitive-looking arrow violates 3NF without checking prime attributes. Closure must apply dependencies transitively until a fixed point; a single pass can miss consequences when dependencies are presented in an inconvenient order.",
            "Schema review connects formal dependencies to business rules and actual write paths. A department fact can be stored once and referenced by many employees, reducing conflicting copies. Migration planning must preserve data and constraints while changing representation, and tests should verify that the reconstructed view retains the intended facts.",
            "Compute a closure step by step, identify a minimal key and explain a concrete anomaly. For a proposed split, discuss lossless join and dependency preservation separately. State the exact 3NF or BCNF condition being checked instead of using a slogan that ignores candidate-key and prime-attribute details.",
        ],
        spec(
            m.dependency_closure,
            "Read JSON attributes (initial attribute-name strings) and dependencies as [[left_attributes],[right_attributes]] pairs. At most 50 distinct names and 100 dependencies; names are nonempty strings <=20 characters. Repeatedly apply every dependency whose entire left side is in the closure. Return the final closure sorted lexicographically. Empty determinants are allowed and can imply attributes.",
            [
                ({"attributes": ["A"], "dependencies": [[["B"], ["C"]], [["A"], ["B"]]]}, ["A", "B", "C"]),
                ({"attributes": ["A"], "dependencies": [[["A", "B"], ["C"]]]}, ["A"]),
                ({"attributes": [], "dependencies": [[[], ["K"]]]}, ["K"]),
            ],
            [
                [
                    "Start with closure {A}; B→C cannot apply yet.",
                    "Apply A→B and add B.",
                    "A later pass applies B→C, reaching the fixed point {A,B,C}.",
                ],
                [
                    "Start with the single known attribute A.",
                    "The determinant {A,B} is not contained in the closure because B is missing.",
                    "No dependency applies, so the closure remains {A}.",
                ],
            ],
            "O(a²*f) conservative expected set-work upper bound",
            "O(a) auxiliary closure beyond the input dependencies",
            [
                "A successful pass adds at least one of a possible attributes, so at most a growing passes are needed.",
                "Each pass checks f dependency determinants, each containing at most a attributes.",
                "Expected constant-time set membership gives O(a²*f) as a safe bound for this straightforward fixed-point implementation.",
            ],
            "a is the number of distinct attributes in the dependency universe and f the number of dependencies.",
        ),
        "Attribute closure applies dependencies until no new implied attributes can be added.",
        "One left-to-right dependency pass always computes complete transitive closure.",
        references=[SCHEMA],
    )
    add(
        "transactions",
        "Transaction boundaries, rollback and committed state",
        "intermediate",
        [
            "A transaction groups work under a database’s commit and rollback rules. Atomicity means its changes are accepted together or removed together within the stated failure model. Consistency refers to preserving the application’s declared invariants, isolation controls concurrent observations, and durability concerns retaining committed results through supported failures.",
            "A multi-step operation can expose invalid intermediate state if its updates become independently visible. A transfer, for example, should not permanently apply only one side. Transactions provide a boundary for that reasoning, while the application still has to express the correct statements and choose an isolation level that protects its invariant.",
            "The exercise maintains committed and pending balances. BEGIN copies committed state into a working transaction, ADD changes only pending state, COMMIT publishes it, and ROLLBACK or the modeled crash discards pending work. This single-transaction state machine illustrates visibility boundaries without simulating concurrent schedules or a real recovery journal.",
            "Use a transaction when several related writes form one logical operation or a read-modify-write invariant needs protection. Keep the boundary explicit and handle retries according to the database’s failure semantics. A returned client timeout can be ambiguous about whether a remote COMMIT completed, so application protocols may also require operation IDs or reconciliation.",
            "Transactions simplify atomic state changes but can hold locks, retain versions or grow logs while work remains active. Stronger isolation can reject or block more concurrent operations. Long external calls inside a transaction can extend contention and create failure coupling; the boundary should include database work needed for the invariant, with external effects handled deliberately.",
            "Savepoints allow partial rollback within a transaction but do not create an independent durable commit of their own. Optimistic version checks detect selected conflicts; durable outbox patterns coordinate database state with later external delivery. None of these mechanisms makes an incorrect business update correct merely by adding BEGIN and COMMIT.",
            "Do not treat pending state as committed before COMMIT. A successful statement is not necessarily a successful transaction, and a rollback should not undo an earlier committed transaction. Durability also depends on the engine, filesystem and synchronization configuration; the in-memory model assumes committed state survives its abstract crash event.",
            "Order processing and configuration changes often need several constrained statements plus a clear commit result. The linked SQL playground exercise executes real transaction statements against a fresh fixture. A restore rehearsal and failure test are still needed before claiming that a production storage configuration meets its recovery requirements.",
            "Trace two transactions around a rollback or crash and identify exactly which balance survives. Distinguish atomicity, isolation and durability with separate failure examples. Explain how an ambiguous commit response changes retry design and why a savepoint release is not an independent disk durability guarantee.",
        ],
        spec(
            m.transaction_balance,
            'Read JSON initial (integer balance with absolute value <=1000000) and at most 1000 events ["begin"], ["add",signed_amount], ["commit"], ["rollback"] or ["crash"]. No nested transactions; add/commit require an active transaction. Begin copies committed balance; add changes pending only; commit publishes pending; rollback/crash discards pending. Return committed balance and pending value or null. An unfinished transaction remains pending.',
            [
                (
                    {"initial": 10, "events": [["begin"], ["add", 5], ["commit"], ["begin"], ["add", -3], ["crash"]]},
                    {"balance": 15, "pending": None},
                ),
                ({"initial": 10, "events": [["begin"], ["add", 5], ["rollback"]]}, {"balance": 10, "pending": None}),
                ({"initial": 0, "events": [["begin"], ["add", 4]]}, {"balance": 0, "pending": 4}),
            ],
            [
                [
                    "Begin from ten, add five and commit fifteen.",
                    "A new transaction tentatively subtracts three, leaving committed state unchanged.",
                    "The modeled crash discards that pending twelve and preserves committed fifteen.",
                ],
                [
                    "Begin with committed balance ten and copy it into pending state.",
                    "Add five only to the pending transaction.",
                    "Rollback discards pending fifteen, leaving committed ten.",
                ],
            ],
            "O(n) bounded state transitions",
            "O(1) live balances and fixed-size result",
            [
                "Each of n events performs a bounded state check and assignment or addition.",
                "No list of prior balance versions or event results is retained by this model.",
                "The two final balance fields use constant auxiliary and output space under the bounded-integer assumptions.",
            ],
            "n is the number of transaction events; the model serializes one active transaction and abstracts physical recovery I/O.",
        ),
        "Only COMMIT moves tentative transaction changes into the modeled committed state.",
        "Rolling back a later transaction also removes every earlier committed transaction.",
        ("sql-transaction",),
        [
            SQLITE,
            {
                "title": "SQLite atomic commit and failure assumptions",
                "url": "https://www.sqlite.org/atomiccommit.html",
            },
        ],
    )
    add(
        "dbms-aggregation-and-grouping",
        "Grouping, NULLs and aggregate cardinality",
        "intermediate",
        [
            "An aggregate summarizes a set of rows. GROUP BY partitions input into groups before computing one result per group; HAVING filters those group results. COUNT(*) counts rows, while COUNT(expression) counts non-null expression values. These distinctions matter when data is missing or a prior outer join adds a null-extended row.",
            "Applications need summaries such as attempts per learner or total value per category without copying every detail into the result. Grouping expresses the aggregation boundary explicitly. Correct totals depend on the rows entering that boundary, so join multiplication and filtering order must be understood before interpreting an aggregate.",
            "The reference groups measurements by category and returns category, row count, non-null value count and sum. NULL values still belong to their group but do not contribute to COUNT(value) or SUM(value). A group containing only NULL values has a null sum in this query; no groups are invented for an empty input table.",
            "Use WHERE to filter input rows before grouping and HAVING to filter aggregates after grouping. Decide whether the result should show categories with no measurements; that may require a separate category table and an outer join. Replacing a null sum with zero through COALESCE is an explicit reporting choice rather than the native SUM result.",
            "Database aggregation can reduce returned data dramatically, but grouping may require hashing, sorting or temporary storage. Many distinct group keys can make memory or spill behavior significant. A smaller output row count does not prove that the engine read fewer input rows or used an index effectively.",
            "Window aggregates retain individual rows while attaching contextual totals, unlike GROUP BY’s collapse to group results. Pre-aggregating a many-side table can prevent inflated summaries after a later join. Materialized summaries trade read work for refresh and consistency obligations that must be defined separately.",
            "Do not treat COUNT(*) and COUNT(value) as interchangeable when value can be NULL. A non-grouped selected column needs valid query semantics rather than a guess about which group member will be returned. Order the final result explicitly when examples or callers require stable presentation.",
            "Dashboards and reports often combine counts, missing-data indicators and totals. Showing row_count next to measured_count can make data completeness visible. Tests should include an all-null group, several rows in one group and an empty input, rather than only a fixture in which every aggregate happens to agree.",
            "Calculate the four returned fields for each group and explain why their counts differ. Compare WHERE with HAVING and GROUP BY with a window aggregate. Then show how joining another one-to-many table before grouping could multiply the total even though the aggregate syntax itself is valid.",
        ],
        spec(
            m.grouped_values,
            "Read JSON rows containing at most 1000 [category,value] measurements. Category is a string <=50 characters or null; value is an integer with absolute value <=1000000 or null. Return [category,COUNT(*),COUNT(value),SUM(value)] per group in SQLite ascending category order (null first). An all-null value group has null sum; empty input returns an empty list.",
            [
                ({"rows": [["A", 2], ["A", None], ["B", 3]]}, [["A", 2, 1, 2], ["B", 1, 1, 3]]),
                ({"rows": [["A", None]]}, [["A", 1, 0, None]]),
                ({"rows": []}, []),
            ],
            [
                [
                    "Category A has two rows but only one non-null measurement.",
                    "Its sum is two; category B has one row and sum three.",
                    "Return both category summaries in ascending category order.",
                ],
                [
                    "The sole row forms category A’s group.",
                    "COUNT(*) includes it while COUNT(value) excludes its null value.",
                    "No non-null input contributes to SUM, so the sum is null.",
                ],
            ],
            "O(n log(n+1)) sorting/grouping comparison-work upper bound",
            "O(n) stored rows, grouping state and materialized output",
            [
                "Load n measurements into the fresh table.",
                "A sorting-based grouping strategy can order the rows in O(n log(n+1)) work; the physical plan is engine-dependent.",
                "One aggregate pass and at most n group outputs add linear work and storage.",
            ],
            "n is the number of input measurements; category text and integer widths are bounded by the exercise contract.",
        ),
        "COUNT(*) counts rows while COUNT(value) excludes rows whose value expression is NULL.",
        "An all-NULL group has the same COUNT(value) as COUNT(*).",
        ("sql-group", "sql-having"),
    )
    add(
        "dbms-subqueries-and-ctes",
        "CTE composition and cycle-safe recursive reachability",
        "intermediate",
        [
            "A subquery expresses a query within another statement, while a common table expression names a query result for use within one statement. A recursive CTE combines an anchor with repeated recursive expansion. These constructs describe query semantics and scope; they do not automatically promise a particular materialization or execution strategy.",
            "Breaking a complex statement into named logical steps can make its intent easier to review. Recursive queries can express hierarchies and graph reachability without moving every traversal into application code. Correctness still requires a termination rule, especially when the underlying relationship contains a cycle.",
            "The reference anchors reachable vertices with the start value and repeatedly joins known vertices to outgoing edges. UNION, rather than UNION ALL, suppresses already generated vertex rows in this query, so a cycle does not create an endless sequence of identical reachable vertices. The final SELECT sorts the unique reachable IDs.",
            "Use EXISTS when the desired result is an existence condition and a CTE when naming intermediate logic improves clarity. Correlated subqueries refer to an outer row and can perform repeated work depending on the plan. Recursive reachability requires distinguishing a vertex set from path enumeration, because there can be many paths to one vertex.",
            "Named composition improves readability but is not a guarantee of faster execution. Recursive deduplication retains state, and path-oriented recursion can expand dramatically. Engine-specific optimization and materialization rules affect work, so inspect the plan and test realistic cardinalities after establishing the semantic result.",
            "An explicit iterative breadth-first search with adjacency lists can offer a straightforward O(V+E) graph algorithm. A recursive CTE keeps computation near stored relationships and integrates with SQL. Temporary tables or closure tables trade write maintenance and storage for different repeated-read costs.",
            "Do not replace UNION with UNION ALL in this cyclic vertex-set query and assume termination is unchanged. Adding depth or path columns can make previously duplicate rows distinct and alter the termination argument. IN and NOT IN also require deliberate NULL reasoning; EXISTS expresses a different predicate structure.",
            "Organization charts, dependency graphs and access hierarchies use recursive relationships. Tests should include a cycle, a disconnected component and an isolated start vertex. A shortest-path or path-count task needs additional logic and cannot be inferred from this query’s set of reachable vertices alone.",
            "Identify the anchor and recursive term, trace the fixed point and justify termination on a cycle. Explain why the start vertex is reachable from itself and why the result contains vertices rather than every path. Compare a SQL plan with an adjacency-list algorithm without assigning the graph algorithm’s bound to every possible SQL execution plan.",
        ],
        spec(
            m.recursive_reachability,
            "Read JSON edges as at most 1000 directed [source,destination] pairs and start as an integer vertex ID, all IDs 0..99. Return sorted unique vertices reachable from start, including start by a zero-edge path. Cycles and duplicate edges are allowed. Implement the reference using a recursive SQLite CTE with UNION deduplication, or an equivalent correct algorithm.",
            [
                ({"edges": [[0, 1], [1, 2], [2, 0]], "start": 0}, [0, 1, 2]),
                ({"edges": [[0, 1], [2, 3]], "start": 2}, [2, 3]),
                ({"edges": [], "start": 7}, [7]),
            ],
            [
                [
                    "The anchor inserts vertex zero.",
                    "Recursive expansion discovers one, then two.",
                    "The edge back to zero produces an existing vertex, so UNION suppresses it and the fixed point is [0,1,2].",
                ],
                [
                    "The anchor starts in component two.",
                    "Its outgoing edge discovers vertex three.",
                    "The disconnected edge zero-to-one contributes nothing, so return [2,3].",
                ],
            ],
            "O(V*E+V log(V+1)+E log(E+1)) conservative SQL-work upper bound",
            "O(V+E) stored edges and deduplicated reachable vertices",
            [
                "At most V distinct reachable vertex rows enter the recursive vertex set.",
                "A conservative execution can scan E edges per expanded vertex; an indexed plan may avoid those full scans.",
                "Duplicate tracking, optional index building and final ordering contribute logarithmic factors; the query’s actual plan must be inspected before claiming a tighter engine bound.",
            ],
            "V is the number of distinct reachable or supplied vertices and E the edge count; the exercise limits vertex IDs to 0..99.",
        ),
        "The recursive query computes a deduplicated reachable-vertex set with an explicit termination argument.",
        "Replacing UNION with UNION ALL preserves termination on every cyclic graph.",
        ("sql-subquery", "sql-cte", "sql-recursive"),
        [SQLITE, {"title": "SQLite ordinary and recursive CTE rules", "url": "https://www.sqlite.org/lang_with.html"}],
    )
    add(
        "dbms-window-functions",
        "Window partitions, peer ranks and deterministic row numbers",
        "intermediate",
        [
            "A window function computes a value in a row’s context while retaining that row. PARTITION BY divides the input into independent contexts; the window ORDER BY defines ordering inside each context. RANK gives peers the same rank with gaps afterward, DENSE_RANK omits those gaps, and ROW_NUMBER assigns individual positions.",
            "Reports often need each person’s score alongside a cohort rank or running total. GROUP BY would collapse rows into one result per group, losing individual detail. Windows add context without that collapse, but the partition, ordering and frame must match the question being asked.",
            "The reference ranks scores descending within each cohort. RANK and DENSE_RANK use score alone so equal scores remain peers. ROW_NUMBER additionally orders equal scores by ID for deterministic positions. A separate final ORDER BY id controls presentation; the order used by a window does not automatically order the statement’s output.",
            "Use ranking functions for per-partition positions and window aggregates for running or partition-wide summaries. Frame clauses govern aggregate windows, and ROWS versus RANGE can produce different behavior around peers. Ranking peer definitions and an aggregate’s frame are related ordering concepts but should not be treated as interchangeable rules.",
            "Windows preserve detail and can express queries clearly, while sorting and partition state consume work and memory. Several incompatible window orderings can require additional sorting. An index may help a particular ordering, but no syntax-level claim guarantees that every window query is a single cheap scan.",
            "A grouped summary joined back to detail can attach a partition total but needs separate logic for ranking or running context. Correlated subqueries can express comparisons at a potential repeated-work cost. Compare the intended per-row result and execution plan rather than choosing a construct solely because it appears shorter.",
            "Do not add ID to the RANK ordering if equal scores are intended to tie, because the extra key would split peers. Conversely, omitting a tie-breaker from ROW_NUMBER can make peer positions nondeterministic. Keep final result ordering explicit, and state the aggregate frame instead of assuming every ordered window means the entire partition.",
            "Leaderboards, cohort reports and event-sequence analysis frequently combine several window definitions. Tests should include ties, separate cohorts and scores presented in an input order different from rank order. A syntactically valid ranking query can still violate the intended peer or tie-breaking rule.",
            "Predict RANK, DENSE_RANK and ROW_NUMBER for tied scores, then explain each difference. Separate partitioning, window order, aggregate frame and final output order. Show how adding a tie-breaker can fix row numbering while incorrectly changing a peer-rank definition.",
        ],
        spec(
            m.window_ranks,
            "Read JSON rows as at most 1000 [id,cohort,score] records with unique integer IDs 0..10000, cohort strings <=50 characters, and non-null integer scores with absolute value <=1000000. Return [id,rank,dense_rank,row_number] ordered by id. Rank scores descending within cohort; score alone defines rank peers, while row_number breaks equal-score ties by ascending id.",
            [
                (
                    {"rows": [[1, "a", 10], [2, "a", 10], [3, "a", 5], [4, "b", 7]]},
                    [[1, 1, 1, 1], [2, 1, 1, 2], [3, 3, 2, 3], [4, 1, 1, 1]],
                ),
                ({"rows": [[1, "x", 8], [2, "x", 9]]}, [[1, 2, 2, 2], [2, 1, 1, 1]]),
                ({"rows": []}, []),
            ],
            [
                [
                    "IDs one and two tie on score ten in cohort a, receiving rank one and dense rank one.",
                    "Score five follows two peers, so ID three receives rank three, dense rank two and row number three.",
                    "Cohort b starts its own ranking at one for ID four.",
                ],
                [
                    "Within cohort x, ID two’s score nine precedes ID one’s score eight.",
                    "ID two receives all position values one, while ID one receives two.",
                    "The final presentation sorts by ID, so the row for ID one is displayed first despite its lower score.",
                ],
            ],
            "O(n log(n+1)) sorting-work bound for the fixed set of window orderings",
            "O(n) table, sort/partition state and returned rows",
            [
                "Load n keyed score records.",
                "The fixed number of partition/order specifications can each require O(n log(n+1)) sorting.",
                "Computing rank transitions and emitting n fixed-width result rows then adds linear work and output storage.",
            ],
            "n is the number of input score rows; the query uses a fixed number of window definitions and bounded scalar keys.",
        ),
        "Peer ranks use the score ordering, while deterministic row numbering can use an additional ID tie-breaker.",
        "Adding a unique ID to every RANK ordering preserves all equal-score ties.",
        ("sql-window",),
        [
            SQLITE,
            {"title": "SQLite window definitions and ranking", "url": "https://www.sqlite.org/windowfunctions.html"},
        ],
    )
    add(
        "dbms-indexes",
        "Composite index order, range seeks and covering data",
        "advanced",
        [
            "An index stores search keys in a structure that supports selected access paths. A composite ordered index compares its columns lexicographically, so equality on a leading category followed by a score range describes one contiguous interval. An index is separate from the logical relation and must be maintained as indexed data changes.",
            "Scanning every row for a selective query wastes work when only a small interval can match. An ordered access path can locate the interval boundary and then visit matching entries. The useful cost includes both the seek and the matches returned; finding the first position is not the entire cost of producing a large result.",
            "The reference sorts category, score and ID tuples, uses lower and upper binary-search bounds, and returns IDs from the selected slice. It models index ordering with a Python array, not a B-tree’s page splits, latches or persistence. The ID is present in each tuple, so this particular output is covered by the modeled index data.",
            "Use a composite order that matches important equality, range and ordering needs. An index on category then score is not interchangeable with score then category for every query. Additional selected columns can require table-row lookups unless the access path covers them; predicate shape and collation also affect usability.",
            "Indexes can reduce selected reads and sorting, but consume space and add write-maintenance work. Adding every conceivable column combination is costly and can leave redundant paths. B-tree fanout affects page-level I/O, while this in-memory comparison model counts element comparisons and output copies instead of disk reads.",
            "A hash access path targets equality rather than ordered ranges. Partial indexes cover a predicate-defined subset, and expression indexes represent selected computed keys where supported. A table scan can be the better plan for a large matching fraction, especially when separate row fetches would dominate.",
            "Include matching output rows in the cost and use inclusive range boundaries consistently. Do not claim a suffix-only predicate is always a single efficient contiguous seek in a leading-column index. Adding a covering field changes storage and write cost, even when it avoids an extra row lookup.",
            "Search endpoints and reports often combine a tenant or category equality with a time or score interval. Review real predicates and ordering together, then inspect plans and measure the workload. An index existing in the schema is not proof that the selected query uses it or benefits from it.",
            "Derive both range boundaries, explain why the selected interval is contiguous and count returned entries. Compare a B-tree’s page-access model with the array model. Describe how column order, selectivity and covering data change a practical index decision.",
        ],
        spec(
            m.composite_ranges,
            "Read JSON rows [id,category,score] with distinct IDs 0..10000, at most 1000 rows, category strings <=50 characters and bounded integer scores. Queries are at most 1000 [category,low,high] intervals with low<=high. Return matching ID arrays ordered by category/score/id index order, including both score endpoints. Build the sorted index once; absent categories return empty arrays.",
            [
                (
                    {
                        "rows": [[1, "A", 5], [2, "B", 7], [3, "A", 2], [4, "A", 5]],
                        "queries": [["A", 3, 5], ["B", 0, 10], ["A", 6, 9]],
                    },
                    [[1, 4], [2], []],
                ),
                ({"rows": [], "queries": [["A", 1, 2]]}, [[]]),
                ({"rows": [[1, "A", 5]], "queries": [["A", 5, 5]]}, [[1]]),
            ],
            [
                [
                    "Sort A’s entries as score two/ID three, then score five/IDs one and four.",
                    "The inclusive A range three through five selects IDs one and four; B’s range selects ID two.",
                    "A’s range six through nine contains no index entry.",
                ],
                [
                    "The built index contains no entries.",
                    "Both binary-search boundaries for category A are zero.",
                    "Return one empty result array for the single query.",
                ],
            ],
            "O(n log(n+1)+q log(n+1)+k) comparison and output work",
            "O(n+k+q) index tuples and materialized query results",
            [
                "Sorting n composite keys builds the array index in O(n log(n+1)) comparisons.",
                "Two binary searches per query take O(log(n+1)) comparisons.",
                "Copying k matched IDs across q result arrays adds O(k+q) output work and storage.",
            ],
            "n is the indexed row count, q the number of range queries and k the total number of returned ID occurrences.",
        ),
        "A leading equality and following range can identify a contiguous interval in a compatible composite key order.",
        "Every permutation of composite index columns supports exactly the same range seeks.",
        ("sql-index",),
        [
            SQLITE,
            {"title": "SQLite composite and covering access paths", "url": "https://www.sqlite.org/queryplanner.html"},
        ],
    )
    add(
        "dbms-query-optimization",
        "Join selectivity, cardinality and analytic cost comparisons",
        "advanced",
        [
            "A query optimizer chooses a physical plan that implements a logical statement. Join order, access paths and algorithms can change work while preserving the result. Cardinality estimates predict how many rows intermediate operators produce; selectivity describes the fraction surviving a predicate under a stated data distribution.",
            "A logically short query can create a huge intermediate result or repeatedly scan a large input. Estimating row counts and operator work helps identify why a plan is expensive. Optimization begins with a correct query and meaningful workload measurements; changing semantics to make a query faster is not a valid plan improvement.",
            "The exercise compares two simple analytic counts for an equality join. A naive full nested comparison checks l*r key pairs. Building a hash frequency map from the right and probing once per left visits r+l keys and counts matching pairs through multiplicities. The program computes these counts; it does not run two database plans or report benchmark timing.",
            "Use a cost model to compare candidate strategies and identify sensitive cardinalities. A real hash join also pays for memory, hashing and emitted rows, and may spill when its build side does not fit. Index nested-loop and merge strategies have different useful conditions; no one algorithm wins every workload.",
            "Statistics make better plans possible but can be stale or miss correlated predicates. An estimated small intermediate can become a large actual result, changing memory and I/O behavior. Comparing estimated and actual row counts is often more informative than treating a displayed optimizer cost as literal elapsed milliseconds.",
            "Predicate pushdown can reduce rows earlier when the transformation preserves semantics. Pre-aggregation can reduce join multiplicity for an intended summary; a suitable index can support selective probes. Materialized results trade repeated query work for refresh, storage and consistency costs that must be included in the workload comparison.",
            "Do not deduplicate join keys unless the query semantics permit it. Two left copies of a key and three right copies produce six pairs. A smaller count of build/probe visits does not include every output or resource cost, and an optimizer’s chosen algorithm cannot be inferred from the SQL keyword JOIN alone.",
            "Performance work combines an explain plan, representative parameter values, actual cardinalities and resource measurements. A query tuned for one rare key can perform badly for a common key. Retain correctness checks and compare the full workload before applying hints or permanently changing index configuration.",
            "Calculate pair count from key frequencies, derive naive and hash visit counts, and list omitted physical costs. Explain how a bad cardinality estimate can select the wrong strategy. Distinguish an analytic operator count, a cost-model estimate and an observed benchmark.",
        ],
        spec(
            m.equality_join_cost,
            "Read JSON left and right arrays containing at most 1000 bounded integer join keys each, with duplicates allowed. Return matches (number of equal-key row pairs), nested_pair_checks=len(left)*len(right), and hash_build_and_probe_visits=len(left)+len(right). These are analytic comparison/visit counts, not measured timings; the reference counts matches with a right-side frequency map.",
            [
                (
                    {"left": [1, 1, 2], "right": [1, 3]},
                    {"matches": 2, "nested_pair_checks": 6, "hash_build_and_probe_visits": 5},
                ),
                ({"left": [], "right": [1]}, {"matches": 0, "nested_pair_checks": 0, "hash_build_and_probe_visits": 1}),
                (
                    {"left": [2], "right": [2, 2]},
                    {"matches": 2, "nested_pair_checks": 2, "hash_build_and_probe_visits": 3},
                ),
            ],
            [
                [
                    "Three left rows and two right rows imply six naive candidate comparisons.",
                    "The right frequency of one is one, matching both left occurrences of one.",
                    "The hash strategy visits two build keys and three probe keys, totaling five.",
                ],
                [
                    "There are no left rows to probe or pair.",
                    "The stipulated hash accounting still visits the one right build key.",
                    "Return zero matches, zero nested checks and one build/probe visit.",
                ],
            ],
            "O(l+r) expected counting time in the supplied frequency-map program",
            "O(u) frequency entries and O(1) aggregate output",
            [
                "Build right-key frequencies in O(r) expected hash operations.",
                "Probe one frequency for each of l left rows, adding its matching multiplicity.",
                "The nested count is calculated by multiplication rather than executing l*r comparisons; u distinct right keys bound retained map state.",
            ],
            "l and r are input key counts and u the number of distinct right keys; the result counts pairs without materializing them.",
        ),
        "Equivalent logical queries can have different physical costs depending on cardinality, selectivity and access paths.",
        "An analytic hash visit count is a complete elapsed-time benchmark of every database join.",
    )
    add(
        "dbms-concurrency-control",
        "MVCC snapshots, visibility and serializability limits",
        "advanced",
        [
            "Concurrency control determines which interleaved database operations are permitted and observed. Locking coordinates access through held permissions, while multi-version concurrency control retains versions and applies visibility rules. A consistent snapshot answers which committed versions a transaction may read; it is not automatically a proof that every concurrent outcome is serializable.",
            "Concurrent readers and writers need a defined view rather than arbitrary mixtures of partially applied work. Versions can let a reader observe an older consistent state while later commits proceed. Write conflicts and invariants spanning several rows still require a concurrency policy beyond merely retaining historical values.",
            "The model receives only committed versions with commit timestamps. For each snapshot/key query, it returns the value with greatest timestamp no later than that snapshot. A future version is invisible, and a key with no visible version returns null. The reference uses a simple scan to make the visibility rule explicit rather than implementing a production version index.",
            "Use snapshot reasoning to trace stable reads and explain why a later commit need not change an existing transaction’s view. Read-committed and repeatable snapshot semantics differ across engines. Write-skew examples show why transactions updating different rows can violate a shared invariant under some snapshot policies without a direct same-row write conflict.",
            "Retained versions improve reader flexibility but consume space and require cleanup coordinated with active snapshots. Locks can block or deadlock while optimistic validation can abort and retry. Stronger guarantees have workload-dependent costs, and a nonblocking read does not establish wait-free progress for the whole transaction.",
            "Strict two-phase locking can enforce serializable schedules under its assumptions; serializable snapshot techniques detect additional dangerous dependency patterns. Explicit predicate or application-level invariant locking offers another route. Version conditions protect selected updates but should not be generalized to every multi-row invariant without analysis.",
            "Do not read the newest version regardless of snapshot time, and do not expose uncommitted versions under the committed-only contract. The simulator omits deletes, transaction-local writes and commit conflict detection. Passing its visibility cases is not evidence that a real workload is free of write skew or lost updates.",
            "Inventory, reservations and quota systems need invariants stated across the rows that competing transactions may change. Reproduce a small concurrent schedule, identify read/write dependencies and test the chosen database isolation mode. Production diagnostics must distinguish a serialization retry from an integrity error or a failed network response.",
            "Select visible versions for several snapshot times, then construct a schedule that a snapshot alone does not make serializable. Compare blocking, version retention and retry costs. State the engine-specific isolation contract rather than assuming identical behavior from a shared isolation-level name.",
        ],
        spec(
            m.snapshot_reads,
            "Read JSON versions as at most 1000 [committed_at,key,value] records and queries as at most 1000 [snapshot_time,key] pairs. Timestamps are nonnegative integers, each key has unique commit timestamps, and values are bounded integers. Return the latest value committed at or before each query time, or null if absent. All supplied versions are committed; deletes, own writes and conflict detection are excluded.",
            [
                (
                    {"versions": [[0, "x", 1], [5, "x", 2], [3, "y", 7]], "queries": [[2, "x"], [5, "x"], [4, "y"]]},
                    [1, 2, 7],
                ),
                ({"versions": [[4, "x", 9]], "queries": [[3, "x"]]}, [None]),
                ({"versions": [], "queries": [[0, "missing"]]}, [None]),
            ],
            [
                [
                    "Snapshot two cannot see x’s commit at five, so it reads value one.",
                    "Snapshot five includes that commit and reads value two.",
                    "Snapshot four sees y’s commit at three and reads seven.",
                ],
                [
                    "The only x version commits at time four.",
                    "The requested snapshot is time three.",
                    "No supplied version is visible, so return null.",
                ],
            ],
            "O(v*q) version checks in this deliberately simple scan",
            "O(q) output values and O(1) per-query scan state",
            [
                "Each of q queries scans all v supplied version records.",
                "A matching visible record replaces the current result only when its commit timestamp is newer.",
                "No version index is built; one result per query gives O(q) output storage beyond the input.",
            ],
            "v is the number of committed version records and q the number of visibility queries.",
        ),
        "Snapshot visibility selects a committed version according to the snapshot boundary.",
        "Seeing a consistent snapshot alone proves every concurrent multi-row invariant is serializable.",
        references=[SCHEMA],
    )
    add(
        "dbms-recovery",
        "Committed redo, write-ahead rules and checkpoint boundaries",
        "advanced",
        [
            "Recovery reconstructs a valid database state after supported failures. A write-ahead log records information needed before related persistent data changes can make recovery depend on that information. Redo reapplies accepted changes, while undo removes effects that must not remain; the precise algorithm depends on the engine’s storage and commit rules.",
            "A process or machine can stop between individual writes, so a group of logical changes cannot rely on all pages reaching storage together by accident. A durable recovery protocol defines which records and decisions survive and how interrupted work is classified. A checkpoint bounds selected recovery work but does not replace the need for a correct log or backup strategy.",
            "The exercise is a transaction-level redo model: PUT records collect tentative key/value changes under an ID, and COMMIT applies that transaction’s collected changes to reconstructed state. At the simulated crash after the last log record, transactions without a commit are discarded. It does not implement page LSNs, physiological logging or an engine’s exact WAL file format.",
            "Use log traces to reason about committed versus incomplete work and the order of recovery decisions. A production durability claim must include the engine, synchronization settings and failure model. SQLite rollback-journal and WAL modes use different concrete mechanisms; the generic redo exercise should not be presented as a byte-for-byte description of either implementation.",
            "Logging adds write and retention work while allowing recovery from interrupted data-page updates. Checkpointing can move work between normal operation and restart. Long-lived readers or recovery requirements may delay reclamation, so measuring only the main database file can miss retained log space.",
            "Shadow paging or copy-on-write structures publish new roots rather than overwriting all old state in place. Backups and replication address other failure and recovery requirements, though they still need consistency and restore protocols. A replica can reproduce accidental writes, so it does not automatically replace a historical backup.",
            "Do not redo an uncommitted transaction merely because its PUT records appear in the log. Conversely, do not erase an earlier committed result when a later incomplete transaction touches the same key. The model’s commit-order semantics and unique transaction IDs are explicit simplifications rather than universal recovery rules.",
            "Recovery testing should interrupt representative operations, reopen the database and check both structural integrity and application invariants. Restore tests should use an isolated destination and verify meaningful records. The application’s own publication update uses online SQLite backups and fingerprint comparisons instead of treating a copied filename as proof of a usable backup.",
            "Replay a log with committed and incomplete transactions, then identify what survives. State the write-ahead dependency, distinguish checkpointing from committing, and explain which failure assumptions are needed before a successful COMMIT can support a durability claim.",
        ],
        spec(
            m.committed_redo,
            'Read JSON initial mapping string keys to integer values and log with at most 1000 ["put",transaction_id,key,value] or ["commit",transaction_id] records. Transaction IDs are not reused after commit. Reconstruct by collecting writes per transaction and applying them at its commit in log order. At end discard all uncommitted collections. Return state and sorted discarded transaction IDs. This is a logical redo model, not an actual WAL decoder.',
            [
                (
                    {"initial": {"x": 1}, "log": [["put", "a", "x", 2], ["commit", "a"], ["put", "b", "x", 9]]},
                    {"state": {"x": 2}, "discarded": ["b"]},
                ),
                (
                    {
                        "initial": {},
                        "log": [["put", "a", "x", 1], ["put", "b", "x", 2], ["commit", "b"], ["commit", "a"]],
                    },
                    {"state": {"x": 1}, "discarded": []},
                ),
                ({"initial": {}, "log": []}, {"state": {}, "discarded": []}),
            ],
            [
                [
                    "Transaction a stages x=2 and then commits, so reconstructed x becomes two.",
                    "Transaction b stages x=9 without a commit record.",
                    "At the crash boundary discard b and retain x=2.",
                ],
                [
                    "Transaction b commits x=2 before a commits.",
                    "The model then applies a’s committed x=1 according to its stated commit-order rule.",
                    "No pending transaction remains, and reconstructed x is one.",
                ],
            ],
            "O(n+u log(u+1)) expected replay and final pending-ID sort",
            "O(k+n) reconstructed keys and pending write records",
            [
                "Each of n log records causes expected hash-map updates; each staged key write is applied at most once.",
                "The reconstructed state contains at most k initial or committed keys.",
                "Sorting u incomplete transaction IDs contributes the final O(u log(u+1)) term.",
            ],
            "n is the log-record count, k the reconstructed key count and u the number of incomplete transaction IDs.",
        ),
        "A recovery decision must distinguish committed transactions from merely present update records.",
        "Every update found anywhere in a recovery log must be made visible after restart.",
        references=[
            SQLITE,
            {"title": "SQLite write-ahead logging and checkpoint behavior", "url": "https://www.sqlite.org/wal.html"},
        ],
    )
    add(
        "dbms-distributed-transactions",
        "Prepare votes, atomic commit and uncertain participants",
        "expert",
        [
            "A distributed atomic-commit protocol coordinates one transaction across several participants. In two-phase commit, participants first report whether they can prepare, then learn a global commit or abort decision. Atomic commitment concerns a shared transaction outcome; consensus and replicated leadership address related but distinct agreement and availability questions.",
            "Independent local commits can leave a cross-system operation partially applied. A coordinator needs a protocol for collecting durable readiness and distributing one outcome. The difficult cases occur when messages or processes fail after some participants have prepared, because they may hold resources while the global decision is uncertain.",
            "The exercise models only a coordinator’s vote rule. Any explicit no vote permits abort; all named participants voting yes permits commit; otherwise the result is undecided. A missing vote is not invented as yes. The model does not persist a decision, send messages, recover a coordinator or resolve a prepared participant after a network partition.",
            "Use prepare/commit mechanisms only with a transaction manager and a defined operational recovery process. An uncertain participant cannot safely choose a contradictory outcome merely to clear a timeout after a commit decision may exist elsewhere. Real prepared transactions can retain resources and require monitoring and explicit completion procedures.",
            "Coordination can preserve atomic outcome but add latency, retained locks and blocking under failures. Replicating coordinator state can improve selected failure behavior while adding its own protocol. No single successful vote trace proves nonblocking progress or tolerance of every partition and failure combination.",
            "A saga represents a sequence of local transactions with compensating actions and different visibility/rollback semantics. An outbox can coordinate local state with later message delivery under an explicit consumer protocol. Choosing either alternative requires acknowledging that compensation or eventual processing is not identical to a single isolated atomic transaction.",
            "Do not commit from a majority of yes votes when the contract requires all participants. Do not treat lack of a response as proof that a participant voted no or that a prior decision never became durable. A vote-collection exercise is not a replacement for the durability and recovery phases of an implemented protocol.",
            "Cross-shard operations and integration systems need a failure matrix covering prepare, decision persistence and delivery. Operators must know how to inspect and finish prepared work without creating inconsistent outcomes. A local database’s PREPARE command is a building block for an external coordinator rather than a complete distributed transaction service by itself.",
            "Trace yes, no and missing votes, then describe a coordinator failure after preparation. Distinguish atomic commitment from consensus and a saga from rollback. State which records must be durable and which participant states remain uncertain under the proposed failure.",
        ],
        spec(
            m.prepare_decision,
            'Read JSON participants (1..100 distinct nonempty names) and votes mapping some participant names to "yes" or "no". Return "abort" if any named participant votes no, "commit" if every named participant votes yes, otherwise "undecided". Ignore unrelated vote-map entries. This evaluates an abstract prepare-vote rule only and performs no distributed writes or recovery.',
            [
                ({"participants": ["a", "b"], "votes": {"a": "yes", "b": "yes"}}, "commit"),
                ({"participants": ["a", "b"], "votes": {"a": "yes"}}, "undecided"),
                ({"participants": ["a", "b"], "votes": {"a": "no"}}, "abort"),
            ],
            [
                [
                    "Read a’s yes vote and b’s yes vote.",
                    "Every required participant is ready and no participant voted no.",
                    "The modeled coordinator rule returns commit.",
                ],
                [
                    "Read a’s yes vote.",
                    "Participant b has no recorded vote.",
                    "Readiness is incomplete, so the result remains undecided.",
                ],
            ],
            "O(p) expected vote-map work for p named participants",
            "O(1) auxiliary decision state beyond supplied participants and votes",
            [
                "The no-vote check visits at most p participant names.",
                "If no no vote exists, the all-yes check visits at most p names.",
                "Two bounded passes produce O(p) work without retaining another participant list.",
            ],
            "p is the number of required participants; the model omits message latency, durable logging and failure recovery.",
        ),
        "The abstract commit rule requires readiness from every required participant.",
        "A majority of yes votes is sufficient for this two-phase atomic-commit rule.",
        references=[
            {
                "title": "PostgreSQL 16: prepare transaction and transaction-manager requirements",
                "url": "https://www.postgresql.org/docs/16/sql-prepare-transaction.html",
            }
        ],
    )
    add(
        "dbms-replication-and-sharding",
        "Replica freshness, partition keys and explicit read contracts",
        "expert",
        [
            "Replication stores related copies of data, while sharding partitions responsibility for data across nodes. A replica can lag a newer committed value, and a partition key determines where a record or request belongs. These mechanisms solve different capacity and availability problems and require explicit consistency, routing and recovery policies.",
            "Replicas can support additional reads or recovery options, but serving from a lagging copy may violate a caller’s freshness requirement. Shards distribute storage and work, yet a hot key can remain concentrated even when key counts look balanced. A scalable design begins with the access pattern and invariants rather than a node-count diagram.",
            "The model gives each node a version and value. A read includes a minimum acceptable version: a known node below that version reports stale without serving its value, while an unknown node reports unavailable. This is a version-floor policy, not a complete implementation of linearizability, leader election or shard routing.",
            "Use version tokens to express selected session requirements such as reading at least an observed version, provided the application defines how those versions relate to commits. Route by a stable partition-key policy and plan for membership changes. Hash-modulo placement can move many keys when shard count changes, requiring a data migration and routing transition.",
            "Replication trades storage, network work and coordination for availability or read options under its protocol. Sharding adds routing, rebalancing and cross-partition operation costs. Quorum intersection can be part of a consistency argument but is not by itself a universal proof of linearizable behavior under every version and failure protocol.",
            "Range sharding supports ordered locality but can concentrate sequential writes; hash partitioning spreads selected key patterns but complicates range access. Consistent-hash schemes can limit remapping under membership changes with their own balance assumptions. A single key’s workload may still require application-level partitioning or caching.",
            "Do not label a successfully returned old value fresh merely because the replica answered. Do not silently lower a caller’s required version after a timeout. The primary label in this exercise is just a configured node entry; it does not prove that a safe replicated leadership or failover protocol has run.",
            "Read-after-write user experiences and multi-region services need consistency policies that match their invariants. Observe replica lag, request version requirements, hot partitions and rebalancing progress separately. A healthy cluster-wide average can conceal a stale replica or one saturated shard.",
            "Trace a read that rejects a stale replica and compare it with a request accepting an older version. Explain replication versus sharding, evaluate a partition key and describe a safe routing change during rebalancing. State the exact consistency claim supported by the proposed protocol.",
        ],
        spec(
            m.replica_reads,
            'Read JSON primary {version,value}, replicas mapping node names other than "primary" to {version,value}, and at most 1000 [node_name,minimum_version] requests. Versions are nonnegative integers and values bounded strings. Known nodes below the required version return {status:"stale",value:null}; unknown nodes return unavailable/null; otherwise return ok and that node’s value. Do not silently fall back or lower the requested version.',
            [
                (
                    {
                        "primary": {"version": 5, "value": "new"},
                        "replicas": {"r": {"version": 3, "value": "old"}},
                        "requests": [["r", 4], ["primary", 4]],
                    },
                    [{"status": "stale", "value": None}, {"status": "ok", "value": "new"}],
                ),
                (
                    {
                        "primary": {"version": 5, "value": "new"},
                        "replicas": {"r": {"version": 3, "value": "old"}},
                        "requests": [["r", 2]],
                    },
                    [{"status": "ok", "value": "old"}],
                ),
                (
                    {"primary": {"version": 1, "value": "v"}, "replicas": {}, "requests": [["missing", 0]]},
                    [{"status": "unavailable", "value": None}],
                ),
            ],
            [
                [
                    "Replica r has version three, below the requested floor four, so refuse its old value.",
                    "The primary entry has version five, meeting floor four.",
                    "Return stale/null for r and ok/new for primary.",
                ],
                [
                    "The request explicitly permits version two or later.",
                    "Replica version three meets that requirement even though primary is newer.",
                    "Return the replica’s old value with status ok under this weaker stated read contract.",
                ],
            ],
            "O(r+q) expected node-map construction and read checks",
            "O(r+q) node map and returned read results",
            [
                "Copy r replica entries and the primary entry into the lookup map.",
                "Each of q requests performs an expected constant-time node lookup and one version comparison.",
                "One result per request adds O(q) output storage to the O(r) copied node map.",
            ],
            "r is the number of configured replicas and q the number of requested reads; no network or replication timing is simulated.",
        ),
        "A read’s freshness must be evaluated against its explicit version requirement.",
        "Any replica response is necessarily as fresh as the newest primary value.",
    )
    add(
        "dbms-database-engines",
        "LSM versions, tombstones and complete compaction",
        "expert",
        [
            "A storage engine translates logical reads and writes into persistent structures, caches and recovery work. B-tree families maintain ordered page structures; LSM designs buffer and merge sorted runs over time. A memtable and its flush policy affect the write path, while compaction reconciles stored versions and reorganizes data.",
            "Appending and batching writes can improve selected storage patterns, but retaining multiple runs creates read and space costs. Tombstones record deletions so that an older value does not reappear from another run. The engine must preserve visibility rules across flushes, compaction and concurrent readers rather than merely concatenate sorted files.",
            "The exercise receives runs from newest to oldest and keeps the first version of each key. A null value is a tombstone. Because the contract supplies all older history and assumes no old snapshots remain, the final complete compacted output can omit those deleted keys. The implementation collects keys in memory and sorts the survivors; it is not a streaming production compactor.",
            "Use complete-compaction traces to understand version precedence and deletion barriers. A partial compaction cannot generally drop a tombstone if an older value remains outside the merged inputs. Snapshot retention can also require preserving versions that the newest-state-only exercise intentionally excludes.",
            "LSM systems balance write amplification, read amplification and space amplification through policies and workload choices. Compaction consumes background I/O and CPU and may contend with foreground traffic. B-tree updates have different locality and maintenance costs; the better choice depends on workload, device and implementation rather than a universal category ranking.",
            "Bloom filters can avoid selected unnecessary run lookups but have false positives and do not replace correctness checks. Leveled and tiered compaction arrange different overlap and rewrite tradeoffs. Buffer pools and caches affect reads for several engine families, while logs address recovery rather than simply making a lookup faster.",
            "Do not let a newer tombstone disappear before checking older history or an old value can be resurrected. Do not reverse the run precedence. The reference’s dictionary deduplication and final sort have their own memory cost; calling the inputs sorted does not make this particular implementation a constant-memory merge.",
            "Operational tuning observes write stalls, cache effectiveness, pending compaction, file counts and device capacity. A high ingest rate can be unsustainable if compaction debt accumulates. Evaluate steady-state behavior and recovery requirements rather than reporting a short buffering burst as the long-term write capacity.",
            "Trace conflicting versions and a tombstone across several runs, then explain when deletion can be physically dropped. Derive the supplied compactor’s sort and retention cost and compare it with a k-way streaming merge. Separate foreground write speed from the background work required to sustain it.",
        ],
        spec(
            m.compact_runs,
            "Read JSON runs, at most 100 arrays of [string_key,integer_value_or_null] pairs, ordered newest run first. Each run has unique keys in ascending order; total entries <=1000. First occurrence across runs wins. Null is a tombstone. Return surviving [key,value] pairs sorted by key. All older history is supplied and no retained snapshots require old versions, so final tombstones may be omitted.",
            [
                ({"runs": [[["a", None], ["b", 4]], [["a", 1], ["b", 2], ["c", 3]]]}, [["b", 4], ["c", 3]]),
                ({"runs": [[["x", 2]], [["x", 1]]]}, [["x", 2]]),
                ({"runs": []}, []),
            ],
            [
                [
                    "The newest a entry is a tombstone, so the older value one cannot survive.",
                    "The newest b value four replaces older b value two.",
                    "Key c has no newer version and survives as three; sort survivors b,c.",
                ],
                [
                    "Read newest x=2 first and record it.",
                    "The later encountered x=1 belongs to an older run and is ignored.",
                    "Return the one surviving x=2 entry.",
                ],
            ],
            "O(n+u log(u+1)) expected collection and key sorting",
            "O(u) latest-version map and compacted output",
            [
                "Visit n supplied run entries and insert each previously unseen key with expected constant-time hashing.",
                "At most u distinct keys enter the newest-version map.",
                "Sorting those u keys costs O(u log(u+1)); filtering tombstones and producing output is linear in u.",
            ],
            "n is the total run-entry count and u the distinct key count; the program assumes complete history and no old-snapshot retention.",
        ),
        "A tombstone suppresses older values and can be dropped only when the stated history and snapshot conditions make that safe.",
        "Every tombstone can be discarded from any partial compaction without examining older data.",
    )
    add(
        "dbms-mongodb-engineering",
        "Multikey associations, pipeline cardinality and explain reasoning",
        "expert",
        [
            "MongoDB stores BSON documents and supports indexes, aggregation stages and transactions under defined engine rules. An indexed array can contribute multiple index associations for one document. Aggregation stages can preserve, collapse or expand cardinality, so understanding the document shape at each stage is essential before interpreting a pipeline result or plan.",
            "A query that searches tags or joins related collections needs an access path and a predictable result shape. A document-oriented schema does not remove the cost of large arrays, unbounded fanout or poorly selective predicates. Explain information helps connect an intended access pattern to the engine’s actual work.",
            "The offline model emits distinct present-tag/document-ID associations, deduplicating repeated copies of one tag within the same document. The same tag in different documents still produces separate associations. Missing or empty tags emit none under this association-view contract; it deliberately omits MongoDB’s full missing-value, BSON key and compound-multikey encoding behavior.",
            "Use array indexes for supported predicates and inspect the rules for compound multikey indexes and array matching. Within a pipeline, a selective match can reduce later work when reordering preserves meaning. UNWIND expands array elements, GROUP collapses groups and LOOKUP can add relationship fanout; verify cardinality before computing totals.",
            "Additional index entries accelerate selected access patterns while consuming storage and write maintenance proportional to represented keys. Large arrays can create many entries for one document. Multi-document transactions support required atomic operations at a coordination and resource cost; embedding can make selected updates local but can also create large or hot documents.",
            "Embedding and referencing address different ownership and access patterns. A separate tag-association collection gives explicit relationship documents with its own update obligations. Covered queries, projection choices and suitable compound indexes can reduce fetched data, but should be evaluated against real query semantics and plans.",
            "Do not globally deduplicate a tag and lose distinct matching documents. Do not assume a model that skips missing arrays reproduces every physical MongoDB index rule. An index existing in metadata does not prove that a particular pipeline used it; examine the relevant engine explanation and actual cardinalities.",
            "The linked playground exercises run real MongoDB aggregation, lookup, indexes and transactions against fresh fixtures. Keep those results distinct from the Python association model. Production diagnosis should compare documents and keys examined, output cardinality, memory/spill behavior and the workload’s mutation rate.",
            "Trace repeated array tags within and across documents, then describe how UNWIND changes a later count. Explain the difference between an association view and complete engine key encoding. Interpret a plan in terms of examined work and returned results rather than treating the presence of an index as a performance guarantee.",
        ],
        spec(
            m.tag_associations,
            "Read JSON documents, at most 1000 objects with unique nonnegative integer _id and optional tags arrays of ASCII strings. At most 1000 total tag occurrences. Return sorted [tag,document_id] associations, deduplicating a repeated tag only within the same document. Missing or empty tags produce no association. This is a present-tag view, not complete MongoDB physical index encoding.",
            [
                (
                    {"documents": [{"_id": 1, "tags": ["a", "b", "a"]}, {"_id": 2, "tags": ["b"]}, {"_id": 3}]},
                    [["a", 1], ["b", 1], ["b", 2]],
                ),
                ({"documents": [{"_id": 3, "tags": []}]}, []),
                ({"documents": [{"_id": 1, "tags": ["x"]}, {"_id": 2, "tags": ["x"]}]}, [["x", 1], ["x", 2]]),
            ],
            [
                [
                    "Document one contributes a/1 and b/1; its repeated a adds no second identical association.",
                    "Document two contributes the separate b/2 association.",
                    "Document three has no tags, so sort and return the three present associations.",
                ],
                [
                    "The document has an explicitly empty tag array.",
                    "There is no present tag/document pair to add.",
                    "Return an empty association list under this model’s stated contract.",
                ],
            ],
            "O(d+t+u log(u+1)) expected association collection and sorting",
            "O(u) distinct associations and returned entries",
            [
                "Visit d documents and their t total tag occurrences.",
                "A set deduplicates each tag/ID pair in expected constant time, retaining u distinct pairs.",
                "Sorting and serializing those pairs adds O(u log(u+1)) comparison work and O(u) output storage.",
            ],
            "d is the document count, t the number of supplied tag occurrences and u the number of distinct tag/document pairs.",
        ),
        "Repeated array values can share one association within a document while the same value still refers to several documents.",
        "One tag value can belong to only one document in a multikey association view.",
        ("mongo-unwind", "mongo-lookup", "mongo-index", "mongo-transaction"),
        [
            {
                "title": "MongoDB multikey index semantics",
                "url": "https://www.mongodb.com/docs/manual/core/indexes/index-types/index-multikey/",
            }
        ],
    )
    add(
        "dbms-database-operations",
        "Online backups, restore rehearsals and migration compatibility",
        "expert",
        [
            "Database operations turns correctness requirements into repeatable maintenance and recovery procedures. A backup is useful when a consistent retained state can actually be restored under the intended failure scenario. A schema migration changes representation while application versions and existing records may still depend on earlier shapes.",
            "A file that exists under a backup name is not proof that it contains a consistent recoverable database. Copying only a live SQLite main file can omit relevant state in journal or WAL configurations. Restore rehearsals reveal missing files, incompatible schemas and incorrect assumptions before an incident makes the recovery path urgent.",
            "The reference uses SQLite’s backup API to copy a committed in-memory database to a separate snapshot connection, mutates the source, restores the snapshot into a fresh destination and compares meaningful rows. It commits before backup to establish a clear source state. No personal database is opened, and this exercise does not measure disk durability or off-host retention.",
            "Use supported consistent backup mechanisms and restore into an isolated destination for verification. Define recovery point and recovery time objectives from application needs, then test whether retention and restoration procedures meet them. Keep access control, encryption and retention requirements aligned with the sensitivity and lifetime of stored data.",
            "Backups consume storage and transfer resources, while frequent checkpoints or snapshots can change I/O behavior. A small recovery-point gap does not guarantee a short restore time. Verification work adds cost but exposes failures that a successful copy command cannot detect, including relational inconsistencies or missing application-level records.",
            "Expand-and-contract migrations can add a compatible field, backfill it, switch readers/writers and later remove old structure. A single destructive schema change can break an older application process still running. Logical exports, physical snapshots and replicas provide different portability and recovery tradeoffs rather than interchangeable guarantees.",
            "Do not restore a test snapshot over a personal database merely to demonstrate success. Do not equate an integrity check with validation of every business invariant. Rehearse schema-version upgrades and rollback or forward-repair procedures, and preserve stable identities so attempts, references and user-owned records remain connected.",
            "CSForge’s content publication update backs up the configured database, applies additive migrations and compares personal-record fingerprints before and after seeding. The exercise demonstrates the smaller core backup/restore mechanism using isolated SQLite connections. Operational evidence should record which database, revision, checks and recovery destination were actually verified.",
            "Explain what consistency boundary a backup captures, perform a restore rehearsal and verify selected records. Distinguish recovery point from recovery time, design a compatible migration sequence and identify what a structural integrity check cannot prove about application behavior.",
        ],
        spec(
            m.restore_rehearsal,
            "Read JSON rows as at most 1000 [id,value] pairs with distinct nonnegative integer IDs <=10000, and updates as at most 1000 [id,new_value] pairs. Values are bounded integers. Create a committed SQLite database, snapshot it with the backup API, apply updates (absent IDs are no-ops), and restore the snapshot into a separate connection. Return before, after_mutation and restored row arrays, each ordered by ID.",
            [
                (
                    {"rows": [[1, 10], [2, 20]], "updates": [[1, 99]]},
                    {
                        "before": [[1, 10], [2, 20]],
                        "after_mutation": [[1, 99], [2, 20]],
                        "restored": [[1, 10], [2, 20]],
                    },
                ),
                ({"rows": [], "updates": [[9, 5]]}, {"before": [], "after_mutation": [], "restored": []}),
                (
                    {"rows": [[1, 5]], "updates": [[1, 0], [1, -2]]},
                    {"before": [[1, 5]], "after_mutation": [[1, -2]], "restored": [[1, 5]]},
                ),
            ],
            [
                [
                    "Commit the original two rows and copy them to a separate snapshot connection.",
                    "Update ID one to 99 in the source database.",
                    "Restore the snapshot to a new destination and verify that ID one is ten again there.",
                ],
                [
                    "Commit an empty source table and take its snapshot.",
                    "Updating missing ID nine changes no row.",
                    "The independent restore remains an empty but valid table.",
                ],
            ],
            "O((n+q) log(n+2)) indexed-work upper bound plus linear database copies",
            "O(n) source, snapshot, recovered database and returned row copies",
            [
                "Load n keyed rows and apply q indexed updates in the source database.",
                "Copying the bounded database state into snapshot and recovered connections adds linear page/row work in this model.",
                "Three ordered row reads and outputs remain O(n); constant page overhead and actual storage-device timing are excluded.",
            ],
            "n is the source row count and q the update count; all databases are fresh in-memory connections in the isolated runtime.",
        ),
        "A restore rehearsal verifies a consistent retained snapshot in a separate destination using meaningful data checks.",
        "The existence of a backup filename alone proves that the database can be recovered correctly.",
        references=[
            SQLITE,
            {
                "title": "Python 3.12 SQLite online backup API",
                "url": "https://docs.python.org/3.12/library/sqlite3.html#sqlite3.Connection.backup",
            },
        ],
    )
    return out
