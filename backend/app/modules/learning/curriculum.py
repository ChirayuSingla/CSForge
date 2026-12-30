"""Hierarchical course outlines. An outline entry never pretends to be a published lesson."""

import re

from .content import LESSONS, ROADMAP, SUBJECTS

TIERS = ("beginner", "intermediate", "advanced", "expert")
SUBJECT_CATALOG = [
    *SUBJECTS,
    ("ai", "Artificial Intelligence", "Search, reasoning, planning, learning agents and responsible evaluation."),
    (
        "data-science",
        "Data Science",
        "From questions and data quality to inference, experiments and reproducible delivery.",
    ),
]

# Each module is a coherent sequence. Semicolon-separated entries are topics;
# colon-separated entries supply genuine subtopics rather than duplicate lessons.
COURSES = {
    "os": [
        (
            "Computing and processes",
            "Processes and threads: address spaces, context switches, system calls; CPU scheduling: FCFS, shortest job, round robin, fairness; OS interfaces: kernel mode, user mode, interrupts; Process communication: pipes, shared memory, signals",
        ),
        (
            "Concurrency and memory",
            "Synchronization: critical sections, mutexes, semaphores, condition variables; Deadlocks: resource graphs, prevention, avoidance, recovery; Virtual memory: address translation, page tables, TLB; Paging and segmentation: fragmentation, page faults, replacement policies",
        ),
        (
            "Persistence and performance",
            "File systems: inodes, allocation, directories, journaling; Storage scheduling: disks, SSDs, queues, durability; Concurrent structures: linearizability, atomic operations, lock ordering; Memory allocation: free lists, buddy allocator, slab allocator",
        ),
        (
            "Systems engineering",
            "Kernel architecture: monolithic kernels, microkernels, isolation; Multiprocessor systems: cache coherence, NUMA, scheduling; OS virtualization: containers, namespaces, cgroups; Systems diagnosis: tracing, profiling, contention, failure analysis",
        ),
    ],
    "dbms": [
        (
            "Relational foundations",
            "Relational modeling: relations, keys, constraints, ER diagrams; SQL queries: selection, projection, filtering, ordering; SQL joins: inner joins, outer joins, cardinality; Data modification: insert, update, delete, constraints",
        ),
        (
            "Data integrity and analytical SQL",
            "Normalization: functional dependencies, 1NF, 2NF, 3NF, BCNF; Transactions and ACID: atomicity, isolation, durability, anomalies; Aggregation and grouping: group by, having, aggregate functions; Subqueries and CTEs: correlated queries, recursive CTEs, query composition; Window functions: partitions, ordering, frames, ranking",
        ),
        (
            "Database internals",
            "Indexes: B-trees, composite indexes, covering indexes; Query optimization: plans, selectivity, join algorithms, statistics; Concurrency control: locking, MVCC, serializability, deadlocks; Recovery: write-ahead logging, checkpoints, redo, undo; NoSQL modeling: documents, embedding, referencing, schema evolution",
        ),
        (
            "Distributed data systems",
            "Distributed transactions: two-phase commit, failure handling, consensus boundaries; Replication and sharding: consistency, partition keys, lag, rebalancing; Database engines: buffer pools, LSM trees, compaction, write amplification; MongoDB engineering: aggregation, indexes, transactions, explain plans; Database operations: migrations, backups, recovery tests, capacity planning",
        ),
    ],
    "networks": [
        (
            "Network foundations",
            "Network models: OSI, TCP/IP, encapsulation; IP addressing: IPv4, IPv6, subnetting, CIDR; Link layer: Ethernet, switching, ARP, neighbor discovery; DNS and HTTP: resolution, caching, requests, TLS",
        ),
        (
            "Transport and routing",
            "TCP and UDP: streams, datagrams, framing, reliability; Routing: forwarding, distance vector, link state, BGP; Congestion control: windows, loss, RTT, fairness; Network programming: sockets, partial reads, timeouts, protocols",
        ),
        (
            "Network services and protection",
            "HTTP evolution: HTTP/2, HTTP/3, multiplexing, QUIC; Network security: TLS, certificates, firewalls, authentication; Load balancing: health checks, L4, L7, connection affinity; Network measurement: throughput, latency, jitter, packet capture",
        ),
        (
            "Distributed network reasoning",
            "Datacenter networking: overlays, software-defined networking, service discovery; Transport internals: flow control, congestion algorithms, head-of-line blocking; Resilient protocols: idempotency, retries, backoff, failure detectors; Network diagnosis: MTU, DNS faults, retransmits, queueing",
        ),
    ],
    "oop": [
        (
            "Objects and interfaces",
            "Classes and objects: state, behavior, identity; Encapsulation: invariants, access control, validated operations; Abstraction: contracts, interfaces, implementation hiding; Composition: ownership, delegation, object relationships",
        ),
        (
            "Polymorphism and design",
            "Inheritance: substitution, overriding, base contracts; Polymorphism: dispatch, interfaces, overloads; SOLID principles: responsibilities, interfaces, dependency inversion; Error handling design: exceptions, results, invariants",
        ),
        (
            "Patterns and testing",
            "Design patterns: strategy, observer, factory, adapter; Generics: constraints, variance, reusable abstractions; Domain modeling: aggregates, entities, value objects; Testable object design: seams, fakes, dependency injection",
        ),
        (
            "Architecture and language semantics",
            "Object runtime models: vtables, dispatch, allocation, object layout; Behavioral subtyping: preconditions, postconditions, substitutability; Concurrent object design: immutability, ownership, synchronization; Design evolution: refactoring, coupling, cohesion, tradeoffs",
        ),
    ],
    "architecture": [
        (
            "Digital computer foundations",
            "Data representation: binary, signed integers, floating point; CPU architecture: datapaths, control, ALU; Registers and instructions: ISA, addressing, instruction execution; Logic and arithmetic: circuits, adders, flags",
        ),
        (
            "Memory and execution",
            "Cache and memory hierarchy: locality, cache lines, misses; Pipelining: hazards, forwarding, stalls; Virtual addressing: translation, TLB, protection; Input and output architecture: interrupts, DMA, buses",
        ),
        (
            "Modern processors",
            "Out-of-order execution: dependencies, renaming, retirement; Branch prediction: speculation, predictors, misprediction costs; SIMD and parallelism: vector lanes, throughput, data layout; Cache coherence: false sharing, coherence protocols, atomics",
        ),
        (
            "Performance engineering",
            "Memory consistency models: ordering, fences, language contracts; NUMA systems: placement, interconnects, locality; Microarchitecture analysis: counters, roofline reasoning, bottlenecks; Hardware security: side channels, isolation, mitigations",
        ),
    ],
    "compilers": [
        (
            "Languages and scanning",
            "Compiler pipeline: phases, diagnostics, frontends, backends; Lexical analysis: tokens, maximal munch, source positions; Regular expressions: patterns, character classes, precedence; Finite automata: NFA, DFA, subset construction",
        ),
        (
            "Parsing and meaning",
            "Grammars: context-free grammars, ambiguity, associativity; Parsing and syntax trees: recursive descent, ASTs, precedence; LL and LR parsing: FIRST, FOLLOW, lookahead, parsing tables; Semantic analysis: scopes, symbol tables, types, diagnostics",
        ),
        (
            "Representations and optimization",
            "Intermediate representations: three-address code, control flow graphs, SSA; Dataflow analysis: reaching definitions, liveness, fixed points; Code optimization: constant folding, dead code, common subexpressions; Code generation: instruction selection, register allocation, calling conventions",
        ),
        (
            "Compiler construction",
            "Advanced optimization: alias analysis, loop transforms, dependence; Runtime systems: garbage collection, exceptions, deoptimization; JIT compilation: profiling, specialization, invalidation; Compiler construction project: small language, type checker, interpreter, tests",
        ),
    ],
    "cloud": [
        (
            "Cloud fundamentals",
            "Cloud service models: IaaS, PaaS, SaaS, shared responsibility; Compute and storage: instances, containers, object storage; Networking in the cloud: subnets, routing, load balancing; Cloud reliability: failure models, redundancy, timeouts",
        ),
        (
            "Service development",
            "Container applications: images, configuration, resource limits; Managed data services: consistency, backups, access patterns; Identity and access: least privilege, roles, secret management; Observability: logs, metrics, traces, service objectives",
        ),
        (
            "Scaling and delivery",
            "Distributed service design: replication, partitioning, caching; Event-driven systems: queues, delivery semantics, idempotency; Deployment strategies: rolling updates, canary, rollback; Infrastructure as code: state, drift, reproducibility, review",
        ),
        (
            "Cloud architecture",
            "Resilience engineering: fault injection, recovery, regional outages; Platform engineering: developer workflows, isolation, policy; Cost and capacity modeling: workload estimates, utilization, unit costs; Cloud security architecture: threat models, trust boundaries, incident response",
        ),
    ],
    "software": [
        (
            "Engineering foundations",
            "Requirements and specifications: stakeholders, acceptance criteria, invariants; Version control: commits, branches, reviews, conflict resolution; Testing and regression: unit tests, integration tests, boundaries; Software lifecycle: iterative delivery, feedback, maintenance",
        ),
        (
            "Design and collaboration",
            "API design: contracts, versioning, validation, errors; Software design: modularity, cohesion, coupling, dependency direction; Debugging: reproduction, hypotheses, instrumentation; Data modeling and migrations: schema evolution, compatibility, rollback",
        ),
        (
            "Quality and delivery",
            "Architecture patterns: layered systems, events, services, tradeoffs; Continuous delivery: pipelines, artifacts, rollback, environment parity; Reliability engineering: observability, incident response, error budgets; Performance engineering: benchmarks, profiling, regression analysis",
        ),
        (
            "Technical leadership",
            "Formal reasoning: specifications, invariants, property-based testing; Large-system evolution: compatibility, migrations, deprecation; Engineering economics: risk, technical debt, build versus buy; Professional practice: documentation, ethical decisions, code stewardship",
        ),
    ],
    "security": [
        (
            "Security foundations",
            "Threat modeling: assets, adversaries, trust boundaries; Input validation: allowlists, schemas, resource bounds; Authentication and authorization: identities, sessions, access control; Cryptography fundamentals: hashes, encryption, signatures, randomness",
        ),
        (
            "Application security",
            "Web security: injection, XSS, CSRF, session handling; Secure data access: parameterization, privileges, secrets; Network defense: TLS, certificates, firewalls, segmentation; Secure coding: memory safety, dependencies, error handling",
        ),
        (
            "Defense and operations",
            "Security testing: threat-driven tests, fuzzing, review; Software supply chain: provenance, dependency risks, updates; Incident response: detection, containment, recovery, evidence; System isolation: sandboxes, containers, capabilities, limits",
        ),
        (
            "Advanced security engineering",
            "Protocol security: authentication flows, replay, key rotation; Security architecture: defense in depth, boundaries, failure modes; Privacy engineering: minimization, retention, access auditing; Vulnerability research practice: authorized labs, disclosure, reproducibility",
        ),
    ],
    "ml": [
        (
            "Mathematics and data",
            "Linear algebra for ML: vectors, matrices, projections; Probability and statistics: distributions, expectation, likelihood; Optimization foundations: derivatives, gradients, convexity; ML data preparation: missing data, encoding, scaling, leakage",
        ),
        (
            "Classical machine learning",
            "Supervised learning: linear regression, logistic regression, loss; Model evaluation: splits, metrics, cross-validation, calibration; Unsupervised learning: clustering, PCA, density estimation; Overfitting and evaluation: bias, variance, regularization, leakage",
        ),
        (
            "Modern learning systems",
            "Ensemble learning: bagging, random forests, boosting; Deep learning: backpropagation, activations, optimization; Explainable AI: feature importance, attribution, limitations; ML experimentation: ablations, uncertainty, reproducibility",
        ),
        (
            "Production ML",
            "ML deployment: inference, batch pipelines, versioning; MLOps: lineage, monitoring, drift, retraining; Advanced evaluation: distribution shift, robustness, subgroup performance; Efficient ML: compression, distillation, profiling, serving tradeoffs",
        ),
    ],
    "ai": [
        (
            "Agents and search",
            "Intelligent agents: environments, observations, actions, objectives; State-space search: BFS, DFS, uniform-cost search; Heuristic search: A-star, admissibility, consistency; Game search: minimax, alpha-beta pruning, evaluation",
        ),
        (
            "Knowledge and uncertainty",
            "Logic and reasoning: propositional logic, inference, satisfiability; Knowledge representation: rules, ontologies, graphs; Probabilistic reasoning: Bayes rule, graphical models, inference; Planning: states, actions, preconditions, goals",
        ),
        (
            "Learning and language",
            "Reinforcement learning: MDPs, value functions, exploration; Natural language processing: tokenization, embeddings, sequence models; Generative models: sampling, conditioning, evaluation; AI system evaluation: task design, factuality, robustness",
        ),
        (
            "Responsible AI systems",
            "Language-model systems: retrieval, tools, context, grounded evaluation; Multi-agent reasoning: coordination, communication, failure modes; AI safety engineering: threat models, adversarial input, human oversight; AI governance and ethics: fairness, privacy, uncertainty, accountability",
        ),
    ],
    "data-science": [
        (
            "Questions and data",
            "Data science workflow: questions, measures, provenance, decisions; Data cleaning: missingness, duplicates, types, validation; Exploratory data analysis: distributions, groups, outliers; Statistical foundations: sampling, estimation, uncertainty",
        ),
        (
            "Analysis and inference",
            "Data transformation: joins, grouping, tidy data, pipelines; Statistical inference: confidence intervals, tests, effect sizes; Visualization design: encodings, scales, uncertainty, accessibility; Regression analysis: assumptions, confounding, diagnostics",
        ),
        (
            "Experiments and scalable analysis",
            "Experiment design: randomization, power, interference; Causal inference: DAGs, identification, observational limits; Time series: trends, seasonality, validation, leakage; Data pipelines: partitioning, incremental processing, quality checks",
        ),
        (
            "Scientific and production practice",
            "Reproducible analysis: environments, notebooks, versioned data; Advanced uncertainty: bootstrapping, sensitivity, multiple testing; Decision science: utility, constraints, uncertainty, communication; Data products: monitoring, contracts, privacy, operational ownership",
        ),
    ],
}

DSA_EXTRAS = [
    (
        "Mathematical foundations",
        "beginner",
        "Mathematical foundations: logarithms, sums, proof by induction; Number theory: divisibility, GCD, primes, sieve; Modular arithmetic: residues, exponentiation, inverses; Combinatorics: permutations, combinations, counting, inclusion-exclusion",
    ),
    (
        "Advanced structures",
        "advanced",
        "Balanced trees: AVL trees, red-black trees, rotations, height; Monotonic stacks: next greater, spans, histograms; Coordinate compression: ranking, preserving order, offline processing",
    ),
    (
        "Graph structure",
        "expert",
        "Strongly connected components: Kosaraju, Tarjan, condensation graphs; Bridges and articulation points: low-link values, DFS tree edges; Advanced graph techniques: Euler tours, LCA, flows, matching",
    ),
    (
        "Range query structures",
        "expert",
        "Fenwick trees: prefix queries, point updates, lowbit; Segment trees: range aggregation, point updates, lazy propagation; Sparse tables: idempotent queries, binary lifting, static data",
    ),
]


def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


DSA_SUBTOPICS = {
    "Programming fundamentals": ["problem contracts", "input representation", "tracing state", "testing boundaries"],
    "Variables and data types": ["values and representation", "numeric range", "conversion", "mutability and aliasing"],
    "Loops and conditions": ["Boolean logic", "loop invariants", "termination", "nested and changing bounds"],
    "Functions": ["parameters and return values", "scope", "preconditions", "side effects"],
    "Recursion": ["base cases", "decreasing measures", "call stacks", "recursion trees", "memoization"],
    "Time and space complexity": [
        "input-size models",
        "operation counts",
        "best and worst cases",
        "auxiliary versus total space",
    ],
    "Big-O notation": [
        "O and Ω bounds",
        "Θ tight bounds",
        "little o and ω",
        "logarithmic loops",
        "recurrences",
        "Master theorem",
        "substitution",
        "amortized analysis",
    ],
    "Arrays": ["contiguous representation", "indexing", "scan invariants", "in-place updates", "resizable capacity"],
    "Strings": [
        "encodings and normalization",
        "immutable copying",
        "substring versus subsequence",
        "KMP prefix tables",
        "Z algorithm",
        "verified Rabin-Karp and rolling hashes",
        "character frequencies",
        "palindromes and suffix structures",
    ],
    "Hashing": [
        "hash functions",
        "collisions",
        "chaining and probing",
        "load factor",
        "expected versus worst-case costs",
    ],
    "Frequency counting": ["dense count arrays", "sparse maps", "multisets", "count invariants"],
    "Prefix sums": ["exclusive prefix convention", "range queries", "difference arrays", "two-dimensional prefixes"],
    "Linked lists": [
        "singly and doubly linked nodes",
        "sentinels",
        "reversal",
        "cycle detection",
        "pointer invariants",
    ],
    "Stacks": ["LIFO operations", "expression processing", "call stacks", "monotonic stacks"],
    "Queues": ["FIFO operations", "circular buffers", "breadth-first layers", "queue invariants"],
    "Deques": ["both-end operations", "circular indexing", "monotonic windows", "implementation costs"],
    "Linear search": ["sentinel and bounded scans", "first and last match", "best and worst cases"],
    "Binary search": [
        "inclusive and half-open intervals",
        "lower and upper bounds",
        "monotone predicates",
        "binary search on answers",
    ],
    "Bubble sort": ["adjacent inversions", "early termination", "stability", "quadratic swaps"],
    "Selection sort": ["minimum-prefix invariant", "swap count", "stability tradeoffs"],
    "Insertion sort": ["sorted-prefix invariant", "adaptivity", "stable shifting", "quadratic worst case"],
    "Merge sort": ["divide and merge", "stable merging", "recurrence derivation", "buffer and stack memory"],
    "Quick sort": [
        "partition invariants",
        "pivot selection",
        "randomized expectations",
        "adversarial worst cases",
        "three-way partitioning",
    ],
    "Advanced searching patterns": ["rotated arrays", "exponential search", "parametric search", "selection"],
    "Binary trees": ["node representation", "height and depth", "recursive structure", "diameter"],
    "Binary search trees": ["ordering invariant", "search and updates", "successor and predecessor", "degeneration"],
    "Tree traversal": ["preorder and postorder", "inorder", "level order", "iterative stacks", "Euler tours"],
    "Heaps": ["shape and heap invariants", "sift operations", "linear heap construction", "heap sort"],
    "Priority queues": ["ordered extraction", "lazy deletion", "top-k selection", "event simulation"],
    "Tries": ["prefix nodes", "terminal markers", "alphabet representation", "autocomplete", "space tradeoffs"],
    "Graph representations": [
        "adjacency lists and matrices",
        "directed and undirected edges",
        "weighted graphs",
        "V and E bounds",
    ],
    "BFS": ["discovery on enqueue", "distance layers", "path reconstruction", "multi-source search"],
    "DFS": ["entry and exit times", "iterative and recursive traversal", "cycle detection", "edge classification"],
    "Topological sorting": ["DAG invariants", "Kahn indegrees", "DFS postorder", "cycle detection"],
    "Shortest paths": ["Dijkstra", "Bellman-Ford", "negative cycles", "Floyd-Warshall", "path reconstruction"],
    "Minimum spanning trees": ["cut and cycle properties", "Kruskal", "Prim", "disconnected forests"],
    "Union-Find": ["representative roots", "path compression", "union by size", "amortized bounds"],
    "Greedy algorithms": ["exchange arguments", "stays-ahead proofs", "interval scheduling", "counterexamples"],
    "Dynamic programming": [
        "state definition",
        "transition dependency",
        "memoization and tabulation",
        "space compression",
        "reconstruction",
    ],
    "Backtracking": ["search choices", "undo state", "pruning", "constraint satisfaction", "exponential trees"],
    "Bit manipulation": ["binary representation", "masks", "set-bit iteration", "XOR invariants", "shift limits"],
    "Two pointers": ["sorted pair search", "opposite and forward pointers", "partitioning", "invariants"],
    "Sliding window": [
        "fixed and variable windows",
        "frequency invariants",
        "monotone windows",
        "negative-value pitfalls",
    ],
    "Fast and slow pointers": ["cycle meeting", "cycle entry", "middle-node selection", "proof by modular offsets"],
    "Monotonic stack": ["next greater and smaller elements", "histogram boundaries", "amortized pushes and pops"],
    "Monotonic queue": ["sliding extrema", "candidate dominance", "expiry of indices"],
    "Intervals": ["closed and half-open boundaries", "merging", "sweep events", "scheduling conflicts"],
    "Matrix problems": ["row-major representation", "boundary traversal", "in-place markers", "grid graphs"],
    "Advanced DP": ["bitmask states", "digit DP", "tree DP", "interval DP", "state optimization"],
    "Advanced graph problems": [
        "strong connectivity",
        "low-link structure",
        "lowest common ancestor",
        "network flow",
        "matching",
    ],
}


def curriculum():
    old_ids = {(item["subject_id"], item["title"].lower()): item["id"] for item in LESSONS}
    old_ids.update(
        {
            ("dsa", title.lower()): old_ids.get(("dsa", title.lower()), "roadmap-" + title.lower().replace(" ", "-"))
            for _, titles in ROADMAP
            for title in titles
        }
    )
    subjects = list(SUBJECT_CATALOG)
    modules = []
    topics = []
    seen = set()

    def add_module(subject, title, tier, entries, position):
        module_id = f"{subject}-{slug(title)}"
        module = {
            "id": module_id,
            "subject_id": subject,
            "title": title,
            "tier": tier,
            "position": position,
            "outcomes": [],
        }
        modules.append(module)
        for index, entry in enumerate(entries.split(";")):
            title, _, details = entry.strip().partition(":")
            if not title:
                continue
            identity = old_ids.get((subject, title.lower()), f"{subject}-{slug(title)}")
            if identity in seen:
                continue
            seen.add(identity)
            subtopics = [part.strip() for part in details.split(",") if part.strip()] or (
                DSA_SUBTOPICS.get(title, [title]) if subject == "dsa" else [title]
            )
            objectives = [
                f"Explain {subtopics[0]} using a concrete worked example.",
                f"Implement or analyze {title.lower()} and identify its limits.",
                f"Test assumptions and discuss an interview or real-system application of {title.lower()}.",
            ]
            topics.append(
                {
                    "id": identity,
                    "subject_id": subject,
                    "title": title,
                    "tier": tier,
                    "module_id": module_id,
                    "position": index,
                    "subtopics": subtopics,
                    "objectives": objectives,
                    "prerequisites": [],
                }
            )
            module["outcomes"].append(f"Reason about {title.lower()}.")

    for index, (title, titles) in enumerate(ROADMAP):
        tier = "beginner" if index < 2 else "intermediate" if index < 4 else "advanced" if index < 7 else "expert"
        add_module("dsa", title.split(" · ")[-1], tier, ";".join(titles), index)
    for index, (title, tier, entries) in enumerate(DSA_EXTRAS, 8):
        add_module("dsa", title, tier, entries, index)
    for subject, groups in COURSES.items():
        for index, (title, entries) in enumerate(groups):
            add_module(subject, title, TIERS[index], entries, index)
    for language, name in [("c", "C"), ("cpp", "C++"), ("csharp", "C#"), ("python", "Python"), ("java", "Java")]:
        subject = "language-" + language
        subjects.append(
            (
                subject,
                f"{name} Language Academy",
                f"Learn {name} syntax, implementation, runtime behavior and engineering practice.",
            )
        )
        object_topic = "Opaque types and modular C" if language == "c" else "Objects and polymorphism"
        generic_topic = (
            "Macros and generic C patterns"
            if language == "c"
            else "Templates and generic programming"
            if language == "cpp"
            else "Typing and generic programming"
        )
        groups = [
            (
                "Foundations",
                "Environment and first programs: tools, compilation, entry points, errors; Syntax and expressions: comments, variables, data types, operators; Input and control flow: input, output, conditions, loops; Functions: parameters, returns, scope, contracts",
            ),
            (
                "Implementation",
                f"Arrays and collections: sequences, indexing, iteration, costs; Strings and text: encoding, parsing, formatting; References and recursion: pointers, references, call stack, aliasing; {object_topic}: interfaces, invariants, ownership; Files and modules: file handling, packages, standard library, errors",
            ),
            (
                "Engineering",
                f"Memory management: lifetime, allocation, cleanup; {generic_topic}: constraints, reuse, type safety; Concurrency and asynchronous programming: threads, synchronization, tasks, cancellation; Testing and debugging: assertions, regression tests, debuggers, traces; Design and optimization: patterns, profiling, measured changes",
            ),
            (
                "Runtime expertise",
                "Language and runtime internals: compiler, interpreter, execution model; Memory models: ordering, visibility, atomicity, data races; Advanced language features: metaprogramming, reflection or compile-time techniques; Professional mini-project: design, implementation, tests, documentation",
            ),
        ]
        for index, (title, entries) in enumerate(groups):
            add_module(subject, title, TIERS[index], entries, index)
    # Prerequisites are recommendations, never access-control conditions.
    ids = {t["id"] for t in topics}
    prerequisites = {
        "roadmap-time-and-space-complexity": ["roadmap-loops-and-conditions", "recursion"],
        "big-o": ["roadmap-time-and-space-complexity"],
        "roadmap-strings": ["arrays", "roadmap-loops-and-conditions", "big-o"],
        "hashing": ["arrays", "roadmap-time-and-space-complexity"],
        "roadmap-frequency-counting": ["arrays", "hashing"],
        "prefix-sums": ["arrays", "roadmap-time-and-space-complexity"],
        "roadmap-linked-lists": ["arrays", "roadmap-functions"],
        "stacks": ["arrays", "roadmap-loops-and-conditions"],
        "queues": ["arrays", "roadmap-loops-and-conditions"],
        "roadmap-deques": ["queues", "stacks"],
        "roadmap-variables-and-data-types": ["roadmap-programming-fundamentals"],
        "roadmap-loops-and-conditions": ["roadmap-variables-and-data-types"],
        "roadmap-functions": ["roadmap-loops-and-conditions"],
        "recursion": ["roadmap-functions"],
        "binary-search": ["arrays", "big-o"],
        "merge-sort": ["arrays", "recursion"],
        "bfs": ["queues"],
        "dynamic-programming": ["recursion", "big-o"],
        "sliding-window": ["arrays", "prefix-sums"],
        "compilers-semantic-analysis": ["parsing"],
        "ml-model-evaluation": ["ml-probability-and-statistics"],
    }
    for topic in topics:
        topic["prerequisites"] = [p for p in prerequisites.get(topic["id"], []) if p in ids]
    return {"subjects": subjects, "modules": modules, "topics": topics}
