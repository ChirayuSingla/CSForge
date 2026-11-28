"""Operating-system chapters with explicit assumptions and executable models."""

from . import models_os as m
from .chapter import Model, chapter

REF = [
    {
        "title": "Operating Systems: Three Easy Pieces, University of Wisconsin",
        "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/",
    }
]


def model(fn, contract, cases, steps, time, space, derivation):
    return Model(
        fn,
        contract,
        cases,
        steps,
        time,
        space,
        "n is the number of explicit events or requests; graph models additionally use V vertices and E edges. Input sizes in this exercise are bounded by 1000.",
        derivation,
        "The bound describes the supplied deterministic model. Event order and early rejection may change exact work; it is not a measurement of a real kernel or device. Include stored input and emitted trace rows when calculating total space.",
        "JSON values and identifiers are bounded. Dictionary operations use ordinary expected constant-time hashing; the simulator executes sequentially and does not emulate host scheduling or hardware timing.",
    )


def lessons():
    out = []

    def add(topic, title, tier, sections, spec, core, error):
        out.append(chapter(topic, title, tier, sections, spec, REF, core, error))

    add(
        "processes",
        "Processes, threads and address-space isolation",
        "beginner",
        [
            "A process combines an execution context with an address space and OS-managed resources. Threads within one process share that address space but have separate registers and stacks. A virtual address identifies a location within a process mapping; the same numerical address in another process need not refer to the same physical storage.",
            "Isolation lets independent applications use overlapping address ranges without accidentally overwriting each other. Threads offer cheaper sharing within an application, but shared mutable state requires synchronization. Choosing between processes and threads is therefore a decision about isolation, communication, failure containment and shared ownership.",
            "A context switch saves the current execution state and restores another runnable context. A fork-style process creation gives the child the parent’s logical memory contents; an implementation may defer physical copying through copy-on-write. The exercise models independent dictionaries after fork, so a later child write cannot mutate its parent’s memory.",
            "Use process boundaries when independent failure and protection domains matter. Use threads for cooperating activities that intentionally share objects. A process boundary does not automatically make communication secure: pipes, shared-memory segments and file descriptors still need explicit ownership and validation rules.",
            "Private address spaces provide protection and simplify local reasoning, while crossing them can require serialization or mapping shared pages. Threads avoid some communication copies but allow data races and usually share a failure domain. A faster creation path does not establish that a threaded design has correct synchronization.",
            "Event-driven execution can multiplex many logical activities on fewer threads; shared memory and message passing offer different communication models. Compare the amount of mutable sharing, required parallelism and failure behavior before choosing a process pool, thread pool or asynchronous state machine.",
            "Confusing fork with shared-object aliasing leads to incorrect predictions: changing an ordinary child variable does not change the parent’s logical variable. Conversely, threads can observe shared writes. File descriptors and explicitly shared mappings have their own rules and must not be inferred from the dictionary-only teaching model.",
            "Browsers isolate some workloads in separate processes, services use worker pools, and scientific programs use threads or processes according to sharing and runtime constraints. The exercise focuses on one protection property; it does not reproduce a production operating system’s full process or descriptor model.",
            "Explain which state is shared, which state is saved on a switch, and what remains alive if one activity fails. Trace a parent write, fork and child write before discussing performance. Distinguish the programming abstraction from optimizations such as copy-on-write and from deliberately shared mappings.",
        ],
        model(
            m.process_memory,
            'Read one JSON object containing operations. Start process 0 with zero-filled logical memory. Operations are ["write",pid,key,value], ["fork",parent,child], or ["read",pid,key]. All process identifiers must already exist except a new child; keys are strings. For at most 1000 operations print the read results as a JSON array.',
            [
                (
                    {
                        "operations": [
                            ["write", 0, "x", 7],
                            ["fork", 0, 1],
                            ["write", 1, "x", 9],
                            ["read", 0, "x"],
                            ["read", 1, "x"],
                        ]
                    },
                    [7, 9],
                ),
                ({"operations": [["fork", 0, 2], ["read", 2, "missing"]]}, [0]),
                ({"operations": []}, []),
            ],
            [
                [
                    "Process 0 writes x=7, then its child receives a logical copy.",
                    "The child changes only its own x to 9.",
                    "The two reads return parent 7 and child 9.",
                ],
                [
                    "Fork the initially empty process into child 2.",
                    "No write has introduced the requested key.",
                    "The model’s zero-fill rule returns zero.",
                ],
            ],
            "O(n + total entries copied by fork)",
            "O(total retained process-memory entries)",
            [
                "Each non-fork event performs a bounded number of dictionary operations.",
                "Fork copies every stored key in the parent dictionary; sum those copied sizes across events.",
                "All dictionaries remain live, so peak auxiliary state includes every retained logical process map.",
            ],
        ),
        "A child receives independent logical memory after fork in this model.",
        "A later write to an ordinary child variable necessarily changes the parent variable.",
    )
    add(
        "os-cpu-scheduling",
        "CPU scheduling: response, waiting and fairness",
        "beginner",
        [
            "A scheduler chooses among runnable activities. Completion time is when a job finishes, turnaround is completion minus arrival, and waiting excludes its actual CPU service. These are different metrics. The executable model assumes every job arrives at time zero and has one known CPU burst; that assumption is essential to its arithmetic.",
            "Many jobs compete for limited execution resources, so a policy must trade throughput, latency and fairness. First-come first-served is simple but can place a short job behind a long one. Shortest-job-first improves mean waiting under the stated all-ready known-burst model; it does not predict unknown future bursts perfectly.",
            "FCFS runs jobs in input order. SJF sorts by burst length with input index as the tie-break. Round robin removes the oldest ready job, runs at most one quantum and requeues unfinished work. The model records each completion and subtracts the original burst to obtain waiting time because all arrivals are zero.",
            "Use nonpreemptive policies when switching is expensive or tasks are cooperative and bounded. Use time slicing when responsiveness among runnable jobs matters. Real systems also handle arrivals, I/O blocking, priorities and multicore placement; the simplified exercise must not be used to claim a universal optimal scheduler.",
            "A small round-robin quantum can reduce a ready task’s delay before its next turn but increases switching overhead, which this model excludes. A large quantum approaches FCFS for short bursts. Fairness, mean waiting and deadline satisfaction are distinct objectives and may favor different policies.",
            "Priority scheduling, multilevel feedback queues and deadline-oriented policies incorporate information absent from FCFS. Aging can reduce starvation risk. Compare policies using the same arrival/service workload and explicitly include context-switch cost when translating a teaching trace into a real performance estimate.",
            "Turnaround is not CPU burst length, and waiting is not completion time. Subtracting arrival twice or forgetting unfinished jobs in the round-robin queue corrupts the trace. A policy assuming known service times should not be described as directly available for arbitrary interactive processes.",
            "Request workers, batch queues and interactive runtimes all schedule work, though their preemption and resource models differ. A queueing trace helps explain why an average can improve while one long job waits longer. Tail latency and starvation should be discussed alongside mean completion statistics.",
            "Trace the ready queue and clock after every dispatch. State arrivals, burst knowledge, tie-breaks and switching cost before computing averages. Explain how adding I/O blocking or new arrivals changes the model, rather than memorizing a formula without the scheduling assumptions.",
        ],
        model(
            m.scheduling,
            'Input JSON has bursts (0..100 nonnegative integers), policy "fcfs", "sjf" or "rr", and positive quantum for round robin. All jobs arrive at zero; switching takes no modeled time. Return completion and waiting arrays in original job order. Do not sort the output by execution order.',
            [
                ({"bursts": [4, 2, 1], "policy": "fcfs"}, {"completion": [4, 6, 7], "waiting": [0, 4, 6]}),
                ({"bursts": [4, 2, 1], "policy": "sjf"}, {"completion": [7, 3, 1], "waiting": [3, 1, 0]}),
                ({"bursts": [3, 1], "policy": "rr", "quantum": 1}, {"completion": [4, 2], "waiting": [1, 1]}),
            ],
            [
                [
                    "Run job 0 for four units, completing at time four.",
                    "Run jobs 1 and 2 to times six and seven.",
                    "Subtract bursts [4,2,1] from completion to obtain [0,4,6].",
                ],
                [
                    "Choose burst one first, then burst two, then burst four.",
                    "Their finish times in execution order are one, three and seven.",
                    "Restore original job order to report completion [7,3,1].",
                ],
            ],
            "FCFS Theta(n); SJF O(n log n); RR Theta(n + sum ceil(burst/quantum))",
            "O(n) ready, remaining and output state",
            [
                "FCFS dispatches each job once; SJF adds a comparison sort of n indices.",
                "Round robin performs one queue transition per nonempty quantum slice.",
                "Completion, remaining work and the ready queue each store at most n jobs.",
            ],
        ),
        "Completion and waiting must be returned in the original job order.",
        "Shortest-job-first minimizes every possible scheduling objective under every workload.",
    )
    add(
        "os-os-interfaces",
        "System calls, interrupts and privilege transitions",
        "beginner",
        [
            "A system call is a controlled request to the kernel for an operation such as opening a file or mapping memory. User mode restricts direct access to protected hardware and kernel state. Kernel mode permits additional operations, but kernel code must still validate request parameters and preserve its own invariants.",
            "Applications need shared devices and protected services without receiving unrestricted hardware control. A narrow kernel interface mediates those requests. Separating privilege from application intent lets an invalid request fail without granting the caller the ability to overwrite the operating system.",
            "A system-call instruction enters a defined kernel path, which checks the request, performs permitted work and returns to user execution. An interrupt is an event that transfers control for reasons such as a device notification; it is not the same as a synchronous application call. The trace models only explicit entry and return events.",
            "Use documented OS APIs to request privileged work and handle errors according to their contracts. Do not infer that calling a library function always creates a system call: buffering and runtime services may avoid one. An application cannot safely bypass the validation boundary by choosing its own privilege label.",
            "Central mediation enables protection and resource accounting but adds transition and validation overhead. Reducing crossings through batching can help performance while increasing latency or buffering requirements. A denied device operation is a protection result, not evidence that the hardware is absent.",
            "Memory-mapped I/O, asynchronous submission and user-space services offer alternative interaction designs, with different ownership and protection requirements. Their existence does not eliminate a trusted mechanism for establishing mappings, capabilities or access rights.",
            "Do not confuse a mode transition with a process switch: entering the kernel can continue on behalf of the same process. The teaching event named syscall represents an authorized architectural transition; simply assigning a string in a user program cannot confer real kernel privileges.",
            "Reading a socket, allocating virtual memory and accessing a device involve interfaces that separate callers from privileged implementation. Tracing the boundary can distinguish time spent in application work from time spent waiting for or executing kernel services.",
            "Describe the controlled entry point, argument validation and return path. Explain why a process may enter kernel mode without changing identity. Contrast synchronous faults and system calls with asynchronous interrupts, and state which events a simple teaching model omits.",
        ],
        model(
            m.privileged_calls,
            'Read JSON events, a list of at most 1000 strings: "syscall", "return", or "device". Begin in user mode. A syscall event enters kernel mode and emits "trap"; return enters user mode and emits "resume". A device event emits "allowed" only in kernel mode, otherwise "denied". Print the event log as JSON.',
            [
                (
                    {"events": ["device", "syscall", "device", "return", "device"]},
                    ["denied", "trap", "allowed", "resume", "denied"],
                ),
                ({"events": ["syscall", "return"]}, ["trap", "resume"]),
                ({"events": []}, []),
            ],
            [
                [
                    "The first device event occurs in user mode and is denied.",
                    "A trap enters the modeled kernel state, where the next device event is allowed.",
                    "Return restores user mode, so the last device event is denied.",
                ],
                [
                    "The syscall event records controlled entry into the kernel.",
                    "No device operation occurs during this trace.",
                    "The return event records resumption in user mode.",
                ],
            ],
            "Theta(n)",
            "O(n) output, O(1) transition state",
            [
                "Each event is inspected once and takes one bounded transition.",
                "Only the current mode is retained between events.",
                "The result log has n entries and dominates the stored model output.",
            ],
        ),
        "A privilege transition can serve the same process without a process switch.",
        "A user program can gain actual kernel privileges by assigning a mode string.",
    )
    add(
        "os-process-communication",
        "Pipes, bounded buffers and backpressure",
        "beginner",
        [
            "Interprocess communication transfers information across execution contexts. A pipe offers an ordered byte stream rather than preserving arbitrary application message boundaries. Shared memory exposes common storage and requires an additional protocol for synchronization, ownership and interpreting its contents.",
            "Processes need cooperation while retaining isolation. A bounded channel prevents one producer from consuming unbounded receiver memory, but introduces backpressure when the buffer fills. The sender and receiver must agree on how to distinguish complete application messages from partial transfers.",
            "The model maintains a FIFO buffer with fixed capacity. A write appends one value only if a slot is available; a read removes the oldest value only if one exists. A blocked event records no state change. Real byte-stream reads can return fewer bytes than requested, so production framing must operate over repeated reads.",
            "Use message passing when ownership transfer and explicit interfaces simplify reasoning. Use shared memory for suitable low-copy workloads when synchronization is designed carefully. This model uses indivisible values for clarity; actual pipe semantics involve bytes, endpoint closure and platform-specific atomic-write limits.",
            "Bounded buffering makes resource use predictable and exposes overload. Blocking can create deadlock if both parties wait while holding resources needed by the other side. Nonblocking I/O avoids waiting in the call but moves retry and readiness management into application logic.",
            "Queues, sockets, shared-memory rings and signals serve different communication needs. A signal is a notification mechanism with semantics unlike a reliable application message queue. Choose based on ordering, size, lifetime, access boundaries and the failure behavior required by the protocol.",
            "Do not overwrite unread data when the buffer is full or treat an empty read as a valid zero value. Do not assume one write equals one read at the byte-stream API. Ignoring endpoint closure can leave a receiver waiting forever or confuse end-of-stream with temporary unavailability.",
            "Pipelines connect command stages, worker processes exchange jobs, and servers apply backpressure to prevent overload. Inspect both the queue occupancy and the rate mismatch: a larger queue can defer overload while increasing waiting time, without increasing the receiver’s service capacity.",
            "State the ordering guarantee, capacity, blocking behavior and closure rules before coding. Trace a producer faster than its consumer. Explain framing and partial I/O separately from the logical queue operations, and identify how cancellation or a failed peer releases blocked work.",
        ],
        model(
            m.bounded_pipe,
            'Input JSON contains capacity (1..1000) and up to 1000 events, each ["write",value] or ["read"]. A full write and empty read emit "blocked" and leave state unchanged. Successful writes emit "written"; reads emit the oldest value. Return events and final buffer arrays.',
            [
                (
                    {"capacity": 1, "events": [["write", 7], ["write", 8], ["read"], ["read"]]},
                    {"events": ["written", "blocked", 7, "blocked"], "buffer": []},
                ),
                (
                    {"capacity": 2, "events": [["write", 2], ["write", 3], ["read"]]},
                    {"events": ["written", "written", 2], "buffer": [3]},
                ),
                ({"capacity": 2, "events": []}, {"events": [], "buffer": []}),
            ],
            [
                [
                    "Writing 7 fills the single available slot.",
                    "Writing 8 is blocked and cannot overwrite 7.",
                    "The first read returns 7; the next read is blocked on the empty buffer.",
                ],
                [
                    "Two writes fill the FIFO buffer in order [2,3].",
                    "A read removes the oldest value, 2.",
                    "The final buffer retains only 3.",
                ],
            ],
            "Theta(n)",
            "O(capacity + n) including log",
            [
                "Each queue append or popleft is constant work in a deque.",
                "Every event adds one result to the log.",
                "At most capacity values remain buffered, in addition to n logged outcomes.",
            ],
        ),
        "A blocked operation leaves the bounded buffer unchanged.",
        "One application write always corresponds to exactly one operating-system read.",
    )
    add(
        "os-synchronization",
        "Critical sections and ownership invariants",
        "intermediate",
        [
            "A critical section accesses shared state whose invariant must survive concurrent interleavings. Mutual exclusion allows at most one owner to execute the protected region. A lock is only one synchronization mechanism; condition variables and semaphores have different contracts and cannot be substituted by name alone.",
            "Read-modify-write operations such as incrementing a shared counter may interleave and lose updates. Protecting the invariant makes the transition indivisible at the chosen abstraction level. Synchronization also communicates ordering and visibility requirements, which depend on the language and platform memory model.",
            "The executable model keeps a lock owner and accepts increments only from that owner. Acquiring an already owned lock records blocking; releasing from another thread is denied. This sequential trace represents legal state transitions, not actual simultaneous execution or a full mutex implementation.",
            "Use a critical section when shared mutable state cannot be safely partitioned or replaced by immutable values. Keep protected work bounded and avoid waiting for unrelated resources while holding the lock. Multiple locks require a consistent ownership and acquisition protocol.",
            "A lock can make an invariant easier to establish but introduces contention, waiting and possible deadlock. A fine-grained design may permit more parallelism while becoming harder to verify. Correctness must precede throughput comparisons: a fast run with lost updates is not an equivalent implementation.",
            "Message passing, immutability, thread-local state and atomic primitives can reduce locking in suitable designs. A condition variable waits for a predicate under a related lock; it does not store a permanent truth value. A semaphore counts permissions rather than naming one mutex owner.",
            "Protect every access participating in the invariant, not only writes that appear expensive. Releasing a lock from the wrong owner or using different locks for the same shared state defeats mutual exclusion. A passed small timing test does not establish the absence of races.",
            "Counters, caches and queues need carefully chosen atomic transitions. A cache insertion may need to preserve several fields together, so an atomic integer alone may be insufficient. Instrument contention and queueing only after the synchronization protocol is clearly defined.",
            "Name the invariant and linearization boundary, list shared variables, and show an interleaving that would break an unprotected update. Explain lock ownership, failure cleanup and progress risks. Distinguish a sequential trace check from proof of behavior under a real language memory model.",
        ],
        model(
            m.critical_section,
            "Read JSON events containing [action,thread], where action is acquire, increment or release. The lock begins unowned and the counter is zero. Only the owner may increment or release; a competing acquire is blocked. Thread identifiers are strings, and there are at most 1000 events. Return counter, owner and event log.",
            [
                (
                    {"events": [["acquire", "A"], ["increment", "A"], ["increment", "B"], ["release", "A"]]},
                    {"counter": 1, "owner": None, "events": ["acquired", "incremented", "denied", "released"]},
                ),
                (
                    {"events": [["acquire", "A"], ["acquire", "B"]]},
                    {"counter": 0, "owner": "A", "events": ["acquired", "blocked"]},
                ),
                ({"events": []}, {"counter": 0, "owner": None, "events": []}),
            ],
            [
                [
                    "Thread A acquires the otherwise unowned lock.",
                    "A increments legally; B’s unowned increment is denied.",
                    "A releases, leaving a counter of one and no owner.",
                ],
                [
                    "A acquires the lock without changing the counter.",
                    "B cannot acquire while A remains owner.",
                    "The failed acquire leaves A as owner.",
                ],
            ],
            "Theta(n)",
            "O(n) log and O(1) lock state",
            [
                "Every event performs one owner comparison and at most one state update.",
                "The lock and counter occupy a constant number of model fields.",
                "The event log retains one entry for every request.",
            ],
        ),
        "Only the current owner may perform a protected increment.",
        "Protecting only some accesses with unrelated locks establishes mutual exclusion.",
    )
    add(
        "deadlocks",
        "Deadlocks and wait-for cycles",
        "intermediate",
        [
            "Deadlock is a state in which a set of activities cannot progress because each waits for resources held within that set. Mutual exclusion, hold-and-wait, no forced preemption and circular waiting describe the classical necessary conditions for reusable-resource deadlock.",
            "Resource acquisition is often incremental: a task may hold one lock while requesting another. Without a disciplined protocol, otherwise valid local actions can create a global waiting cycle. Understanding this failure mode guides prevention, detection and recovery rather than treating every slow task as deadlocked.",
            "In a wait-for graph, an edge A→B means A is waiting for B to release a relevant resource. Under the single-instance ownership assumptions, a directed cycle identifies circular waiting. The model detects a cycle by repeatedly removing zero-indegree vertices; a nonempty remainder contains a cycle.",
            "Use wait-for cycle detection when dependencies are accurately observed and ownership fits the model. Multiple instances and richer resource-allocation semantics require additional analysis; a cycle in a general allocation graph need not imply the same conclusion. A timeout alone does not prove a deadlock.",
            "Detection permits flexible acquisition but pays observation and recovery costs. Prevention through a global lock order rules out circular waiting but constrains design. Avoidance requires information about future resource demands, which is often unavailable in general application code.",
            "Acquire resources in a documented order, release before waiting where possible, or redesign ownership through messages. Recovery may cancel a participant and roll back partial work. Starvation and livelock are different progress failures and should not be diagnosed solely from a waiting-cycle picture.",
            "Do not assume that a process making no progress is necessarily in a deadlock. Do not omit a dependency or ignore an unreleased resource after an exception. The exercise’s graph is directed: reversing an edge can change whether the cycle exists.",
            "Database lock managers, concurrent services and build dependencies can expose waiting graphs. A useful incident trace records who owns a resource and who waits for it, so the observed cycle can be reproduced and the recovery consequences assessed.",
            "State the resource-instance assumptions, draw a minimal cycle and describe a policy that prevents it. Compare prevention with detection and cancellation. Explain why a time limit can mitigate user-visible waiting without proving the underlying acquisition protocol correct.",
        ],
        model(
            m.wait_cycle,
            "Input JSON contains vertices (0..1000) and directed edges [u,v], each meaning u waits for v. Use identifiers 0..vertices−1 and at most 5000 edges. Return true if the wait-for graph has a directed cycle, otherwise false. A self-loop is a cycle; an empty graph is not.",
            [
                ({"vertices": 3, "edges": [[0, 1], [1, 2], [2, 0]]}, True),
                ({"vertices": 3, "edges": [[0, 1], [1, 2]]}, False),
                ({"vertices": 1, "edges": [[0, 0]]}, True),
            ],
            [
                [
                    "Every vertex in 0→1→2→0 has positive indegree.",
                    "No zero-indegree vertex can be removed.",
                    "The remaining cycle makes the result true.",
                ],
                [
                    "Remove 0, then 1, then 2 as indegrees drop to zero.",
                    "All vertices are removed.",
                    "No circular wait remains, so the result is false.",
                ],
            ],
            "Theta(V+E)",
            "O(V+E) graph and queue",
            [
                "Constructing adjacency and indegree arrays processes V vertices and E edges.",
                "Every vertex is removed at most once, and each adjacency entry is examined once.",
                "Adjacency storage is O(V+E), with O(V) indegrees and queue entries.",
            ],
        ),
        "A directed waiting cycle is the relevant obstruction under this ownership model.",
        "A timeout or an undirected cycle alone proves this wait-for graph is deadlocked.",
    )
    add(
        "os-virtual-memory",
        "Virtual memory and page translation",
        "intermediate",
        [
            "Virtual memory gives each process a logical address space whose pages map to physical frames or other backing states. Translation separates an application’s address from the storage actually used. Protection and validity information accompany mappings; merely knowing a numerical physical address is not an authorization rule.",
            "The abstraction supports isolation, sparse address spaces and controlled sharing while decoupling programs from physical placement. Paging also permits demand loading, but a missing resident mapping can trigger a costly fault path. These benefits depend on correct mapping and protection management.",
            "For page size P, divide virtual address a into page a//P and offset a mod P. A valid mapping to frame f yields physical address f×P+offset. The exercise returns fault when no page-table entry exists; it omits permission bits, multi-level tables and the distinction between recoverable and invalid faults.",
            "Use page-based reasoning when translation and page residency matter. Do not substitute allocation size for actual resident memory or treat every page fault as an application error. A translation cache can avoid repeated page-table walks, but a hit still must respect access permissions and invalidation rules.",
            "Paging simplifies placement and sharing at the cost of table storage, translation work and possible fragmentation within a final page. Larger pages can reduce translation metadata while increasing allocation granularity. Performance depends on locality, TLB reach and the fault service path.",
            "Segmentation organizes variable-sized logical regions; combinations with paging have existed in hardware designs. Flat physical addressing simplifies translation but gives up key isolation and placement benefits. Compare the abstraction and actual hardware interface rather than assuming all machines expose one design.",
            "Do not multiply by page size twice or drop the offset during translation. An absent entry cannot be treated as frame zero. Physical adjacency does not follow from consecutive virtual pages, and a shared virtual address value in two processes does not imply shared storage.",
            "Memory-mapped files, shared libraries and isolated services depend on virtual mappings. A performance diagnosis may separate translation misses from actual memory accesses and page faults. The tiny model teaches address arithmetic without claiming to measure those hardware or kernel costs.",
            "Derive page and offset from a small numeric address and explain how validity and protection change the result. Then discuss table size, TLB caching and demand paging. Distinguish virtual allocation, residency and physical location when interpreting memory statistics.",
        ],
        model(
            m.translate_addresses,
            'Input JSON contains positive page_size, a page_table object mapping decimal page-number strings to nonnegative frame numbers, and addresses. Use nonnegative addresses and at most 1000 entries/requests. For each address return frame*page_size+offset, or the string "fault" for an unmapped page.',
            [
                ({"page_size": 4, "page_table": {"0": 3, "1": 8}, "addresses": [0, 3, 4, 9]}, [12, 15, 32, "fault"]),
                ({"page_size": 8, "page_table": {"2": 1}, "addresses": [16, 23]}, [8, 15]),
                ({"page_size": 4, "page_table": {}, "addresses": []}, []),
            ],
            [
                [
                    "Addresses zero and three use virtual page zero and offsets zero and three.",
                    "Address four uses page one, which maps to frame eight.",
                    "Address nine uses unmapped page two, so it faults.",
                ],
                [
                    "Divide sixteen and twenty-three by page size eight.",
                    "Both belong to page two, at offsets zero and seven.",
                    "Frame one yields physical addresses eight and fifteen.",
                ],
            ],
            "Theta(n) expected for n address lookups",
            "O(n) output beyond the supplied mapping",
            [
                "Each address performs one quotient/remainder decomposition.",
                "The dictionary mapping supplies one expected constant-cost lookup.",
                "One result is emitted per address; no recursive translation walk is simulated.",
            ],
        ),
        "The page offset is preserved while the page number is translated to a frame.",
        "An absent mapping is equivalent to a valid mapping to physical frame zero.",
    )
    add(
        "os-paging-and-segmentation",
        "Paging, replacement and locality",
        "intermediate",
        [
            "Page replacement chooses which resident page to evict when a fault requires a frame and none is free. FIFO tracks loading order; least-recently-used tracks access recency. Replacement policy is separate from address translation and from the question of whether the faulting access is permitted.",
            "A working set may exceed available frames, so the system needs a repeatable way to reuse storage. A poor policy can evict a page needed immediately afterward. Locality explains why recent behavior is useful, but it does not make future accesses perfectly predictable.",
            "The model stores resident pages in an ordered dictionary. A miss increments faults, evicts the oldest tracked entry if full and adds the new page. An LRU hit moves that page to the most-recent end; a FIFO hit leaves order unchanged. These different hit transitions explain diverging future evictions.",
            "Use a reference trace to compare policies on the same workload and frame budget. A small trace is a teaching example, not a guarantee of production superiority. Real systems may use approximations to recency and must account for dirty-page writeback, shared mappings and concurrent accesses.",
            "FIFO requires simple age tracking but ignores reuse. Exact LRU captures recency but can impose metadata and synchronization overhead at scale. A replacement policy’s fault count alone does not capture all service costs, especially when dirty victims require additional I/O.",
            "Clock-style algorithms approximate recency with reference bits, while an optimal offline policy uses future accesses unavailable to an online system. Segmentation addresses logical variable-sized regions; it is not another eviction ordering for the same fixed-frame cache model.",
            "Do not refresh FIFO order on a hit or forget to refresh LRU order. Count a fault only on a miss, including the initial loads. The trace output materializes every resident-state snapshot, so its memory and output cost exceed the policy’s live cache metadata alone.",
            "Database buffer pools and application caches face related locality questions, though their persistence and eviction semantics differ. Traces make it possible to separate a policy rule from assumptions about actual access patterns and from the cost of recording diagnostic snapshots.",
            "Trace both hits and misses, explain eviction order, and distinguish live cache space from retained trace output. Discuss what changes when access recency is approximated or dirty data must be written. Avoid treating one favorable trace as a universal policy ranking.",
        ],
        model(
            m.page_replacement,
            'Input JSON has frames (1..100), pages (at most 1000 integer page IDs), and policy "fifo" or "lru". Return total faults, final resident order from oldest to newest, and that ordered resident array after every access. FIFO hits retain order; LRU hits move the page to newest.',
            [
                (
                    {"frames": 2, "pages": [1, 2, 1, 3], "policy": "fifo"},
                    {"faults": 3, "resident": [2, 3], "trace": [[1], [1, 2], [1, 2], [2, 3]]},
                ),
                (
                    {"frames": 2, "pages": [1, 2, 1, 3], "policy": "lru"},
                    {"faults": 3, "resident": [1, 3], "trace": [[1], [1, 2], [2, 1], [1, 3]]},
                ),
                ({"frames": 1, "pages": [], "policy": "lru"}, {"faults": 0, "resident": [], "trace": []}),
            ],
            [
                [
                    "Load pages one and two, producing two initial faults.",
                    "The hit on one does not change FIFO loading order.",
                    "Loading three evicts page one and creates the third fault.",
                ],
                [
                    "Load one and two, then move one to newest when it is reused.",
                    "Page two is now the least recently used resident.",
                    "Loading three evicts two, leaving [1,3].",
                ],
            ],
            "O(n*frames) including explicit state snapshots",
            "O(frames) live cache; O(n*frames) retained trace",
            [
                "Each policy transition uses expected constant-time ordered-dictionary operations.",
                "Each recorded snapshot copies up to frames resident IDs.",
                "The n snapshots therefore dominate total emitted work and storage at O(n*frames).",
            ],
        ),
        "An LRU hit refreshes recency, while a FIFO hit preserves loading order.",
        "A cache hit must update FIFO and LRU ordering in exactly the same way.",
    )
    add(
        "os-file-systems",
        "File names, inodes and hard-link lifetime",
        "advanced",
        [
            "A file name is a directory entry that refers to a file object, commonly represented by an inode. Multiple hard links can name one inode. Removing a name changes the directory and link count; it does not mean that every other name for the same contents disappears.",
            "Separating names from objects supports renaming, sharing and independent directory organization. It also explains why a file can remain accessible through another name after an unlink. An application that treats a path string as permanent object identity can mis-handle replacement and race conditions.",
            "The model assigns a fresh inode number on create, copies that number when creating a hard link, and decrements its link count on unlink. A live inode here has at least one directory name. Real kernels also retain open-file references, so unlinking the final name need not immediately reclaim the object.",
            "Use hard links when several names should identify the same file within the supported filesystem. A symbolic link instead stores a path and is resolved through name lookup. Cross-filesystem hard links and hard links to directories are generally restricted; this bounded model does not implement mounts or permissions.",
            "Hard links avoid copying file contents, but they share subsequent mutations and complicate intuitive deletion semantics. Reference counts alone cannot describe all filesystem recovery obligations. Metadata updates, allocation, cached writes and crash consistency require additional ordering and durability mechanisms.",
            "Copying produces independent contents; a symbolic link creates path indirection; a reflink may share physical extents while presenting distinct logical files with copy-on-write. Compare identity and mutation behavior before choosing a mechanism. Journaling and copy-on-write trees address persistence rather than name aliasing alone.",
            "Do not decrement every alias when one name is removed, and do not allocate a fresh inode for a hard link. Distinguish link count from open-handle count. The exercise rejects duplicate names and invalid unlink targets instead of silently overwriting directory entries.",
            "Package managers, deployment tools and backup systems depend on precise path and object behavior. A safe file update often writes a temporary object and renames it into place. Durability additionally depends on the filesystem and synchronization calls; successful name lookup alone proves neither persistence nor crash safety.",
            "Trace create, link and unlink operations with both directory entries and inode reference counts. Explain why two names can expose one file and why an open descriptor may outlive the last name. Then distinguish atomic rename from durable commit and identify which behavior this simulator deliberately excludes.",
        ],
        model(
            m.file_links,
            'Read JSON events, at most 1000 operations: ["create",name], ["link",existing,new_name], or ["unlink",name]. Names are unique when created and must exist when referenced. Inodes start at 0 and increase only on create. Return names mapped to inode IDs and live_inodes counting inodes with positive name counts; open handles are excluded.',
            [
                (
                    {"events": [["create", "a"], ["link", "a", "b"], ["unlink", "a"]]},
                    {"names": {"b": 0}, "live_inodes": 1},
                ),
                ({"events": [["create", "a"], ["unlink", "a"]]}, {"names": {}, "live_inodes": 0}),
                ({"events": []}, {"names": {}, "live_inodes": 0}),
            ],
            [
                [
                    "Creating a assigns inode zero and one name reference.",
                    "Linking b reuses inode zero and raises its count to two.",
                    "Unlinking a leaves b and one live inode.",
                ],
                [
                    "Creating a gives inode zero its first name.",
                    "Removing a reduces the name count to zero.",
                    "No open-handle model retains the inode, so live_inodes is zero.",
                ],
            ],
            "O(n) expected time",
            "O(n) directory and inode records",
            [
                "Each create, link or unlink makes a constant number of expected hash-table operations.",
                "The final live-inode count scans at most n created inode records.",
                "Summing the event scan and final count gives expected O(n) work.",
            ],
        ),
        "A hard link adds a name for an existing inode rather than copying file contents.",
        "Unlinking one hard link automatically removes every name for that inode.",
    )
    add(
        "os-storage-scheduling",
        "Disk request ordering and seek-distance models",
        "advanced",
        [
            "Storage scheduling chooses an order for pending requests. On a rotating disk, seek movement can affect service time. FCFS preserves arrival order; shortest-seek-time-first chooses the nearest pending track. Neither a track-distance sum nor this model describes full device latency or SSD behavior.",
            "Reordering can reduce mechanical movement when requests target different locations, but fairness and deadlines also matter. A stream of nearby requests can starve a distant request under SSTF. A scheduler therefore balances throughput, response variability and service guarantees rather than minimizing one batch distance in isolation.",
            "FCFS walks the supplied request list and accumulates absolute differences from the current head. The model’s SSTF scans all remaining requests for minimum distance, breaks ties by original input position, serves that request and repeats. Requests all exist initially; no new arrivals occur during the simulation.",
            "Use the model to compare ordering policies on a fixed trace and to verify a seek calculation. For live systems include arrival times, queue depth, rotational latency, device firmware and deadlines. Multi-queue block schedulers and SSD controllers introduce concurrency and internal behavior absent from this single-head abstraction.",
            "SSTF can reduce movement for particular batches but provides no universal optimality or starvation bound for online workloads. FCFS is simple and respects arrival order, though it can traverse tracks repeatedly. Scheduling policy cost also differs from simulated hardware movement: the supplied SSTF implementation itself does quadratic selection work.",
            "SCAN sweeps in one direction before reversing, while C-SCAN provides a more uniform directional service pattern. Deadline-oriented policies bound waiting differently. Replacing the repeated nearest scan with an ordered structure changes software cost, but does not by itself establish a stronger fairness guarantee.",
            "After each service update the current head before choosing the next request. Compute absolute movement, not signed displacement. Duplicate track requests remain distinct events with zero additional movement when served consecutively. Tie-breaking must be deterministic so worked examples and reference checks agree.",
            "Storage diagnosis combines request traces, queue time and device metrics. A lower seek sum on a classroom batch is a hypothesis about one component, not evidence that application latency improved. Modern systems may merge adjacent requests, bypass schedulers, or dispatch concurrently to several hardware queues.",
            "Calculate both FCFS and SSTF on the same initial head and requests. Separate algorithmic selection complexity from mechanical distance. Explain a starvation scenario with ongoing arrivals and why that claim cannot be inferred from a finite, all-at-once batch alone.",
        ],
        model(
            m.disk_seek,
            'Read JSON head (nonnegative integer track), requests (at most 1000 nonnegative tracks), and policy "fcfs" or "sstf". All requests are pending initially. Return service order and distance, the sum of absolute head movements. SSTF ties use earliest original request index; repeated tracks remain separate requests.',
            [
                ({"head": 50, "requests": [10, 60, 20], "policy": "fcfs"}, {"distance": 130, "order": [10, 60, 20]}),
                ({"head": 50, "requests": [10, 60, 20], "policy": "sstf"}, {"distance": 60, "order": [60, 20, 10]}),
                ({"head": 5, "requests": [], "policy": "sstf"}, {"distance": 0, "order": []}),
            ],
            [
                [
                    "Move from 50 to 10, adding 40 tracks.",
                    "Continue from 10 to 60, adding 50 tracks.",
                    "Move from 60 to 20, giving total movement 130.",
                ],
                [
                    "Choose 60 first because it is ten tracks from 50.",
                    "From 60 choose 20, forty tracks away.",
                    "Finish at 10 with another ten tracks; total movement is 60.",
                ],
            ],
            "O(n) for FCFS; O(n²) for the supplied SSTF scan",
            "O(n) retained order and pending requests",
            [
                "FCFS visits each of n requests once.",
                "SSTF inspects n, n−1, …, 1 remaining candidates and removes from a Python list.",
                "The arithmetic series and list shifts both fit O(n²); the returned order retains n entries.",
            ],
        ),
        "Seek distance depends on service order and the updated head after every request.",
        "The nearest-request policy guarantees starvation freedom under continuous arrivals.",
    )
    add(
        "os-concurrent-structures",
        "Atomic compare-and-exchange and concurrent invariants",
        "advanced",
        [
            "Compare-and-exchange atomically tests whether one memory location equals an expected value and replaces it only on success. Atomicity applies to that operation, not automatically to an entire multi-step algorithm. A linearizable structure needs a valid sequential interpretation of all its externally visible operations.",
            "A read followed by an ordinary write can lose another thread’s update between the two actions. A conditional atomic update detects an intervening change and allows a retry. It is useful for counters and state transitions, but retry logic, memory visibility and object lifetime remain separate correctness obligations.",
            "Each model operation supplies an expected value and replacement. It compares against the current value, records success, and updates only on a match. The provided list is already a serialization order: it illustrates the atomic transition contract rather than reproducing hardware races, memory reordering or a real lock-free scheduler.",
            "Use compare-and-exchange for small conditional transitions when the platform’s memory model and retry protocol are understood. A lock can be easier to reason about for operations spanning several fields. Lock-free means system-wide progress under its formal assumptions; it does not promise that every individual thread finishes quickly.",
            "Atomic updates can avoid sleeping locks, yet contention may cause repeated failed attempts, cache-line traffic and starvation. The ABA problem arises when a value changes away and back, hiding intervening history from an equality comparison. Tagged pointers and memory reclamation schemes address different parts of this problem.",
            "Mutexes serialize a larger critical section; fetch-add offers a specialized atomic arithmetic operation; immutable snapshots can move coordination to publication. Hazard pointers or epoch schemes protect reclaimed objects. Choose a method based on the invariant and lifetime rules, not solely on whether an instruction is called atomic.",
            "A failed comparison must not store the proposed replacement. Do not assume a successful update makes unrelated non-atomic data safe. The sequential exercise deliberately omits language-specific memory orders, so passing it is evidence of the transition contract and not proof of a production concurrent data structure.",
            "Reference counters, work queues and versioned state machines use atomic primitives with carefully specified ordering. Performance measurements must include failed retries and contention patterns. Testing selected schedules can expose bugs, while a correctness argument still needs an invariant, linearization points and a reclamation policy where objects can disappear.",
            "Trace successes and failures against the latest value, identify the linearization point, and give a counterexample to a read-then-write replacement. Explain ABA and distinguish lock-free, wait-free and starvation-free claims before discussing an implementation’s performance.",
        ],
        model(
            m.compare_exchange,
            "Read JSON initial (integer) and operations (at most 1000 [expected,replacement] integer pairs) in their serialized order. Return value after all operations and success, one boolean per operation. A failed comparison leaves the value unchanged. This exercise models atomic transitions, not real parallel execution or a memory-order protocol.",
            [
                ({"initial": 0, "operations": [[0, 1], [0, 2], [1, 3]]}, {"value": 3, "success": [True, False, True]}),
                ({"initial": 5, "operations": [[4, 9]]}, {"value": 5, "success": [False]}),
                ({"initial": 2, "operations": []}, {"value": 2, "success": []}),
            ],
            [
                [
                    "The first expected zero matches, so store one.",
                    "The second expected zero is stale and fails without writing two.",
                    "The expected one now matches, so the final value becomes three.",
                ],
                [
                    "The current value begins at five.",
                    "Expected four does not match five.",
                    "Record failure and retain the original value five.",
                ],
            ],
            "O(n) serialized transitions",
            "O(n) returned success trace; O(1) live value",
            [
                "Every supplied operation performs one bounded comparison.",
                "A successful comparison additionally performs one assignment.",
                "The n booleans require linear output space even though the simulated atomic value is constant-sized.",
            ],
        ),
        "A compare-and-exchange replacement occurs only when the current value equals the expected value.",
        "A failed compare-and-exchange still writes its proposed replacement.",
    )
    add(
        "os-memory-allocation",
        "First-fit allocation, free lists and fragmentation",
        "advanced",
        [
            "A variable-sized allocator tracks occupied ranges and free holes. First-fit chooses the first address-ordered hole large enough for a request. External fragmentation means total free capacity can exceed a request while no individual free interval is large enough to satisfy it.",
            "Applications allocate and release objects of different sizes and lifetimes. A free list permits reuse without moving existing objects. The challenge is preserving non-overlap, alignment and valid ownership while balancing search cost, metadata and wasted capacity; a free-byte total alone cannot establish that an allocation will succeed.",
            "The model stores holes as start and length pairs. Allocation consumes the beginning of the first sufficient hole and retains any remainder. Freeing reinserts the allocated interval, sorts the holes and merges touching neighbors. Named allocations cannot be duplicated, and freeing an unknown name is invalid.",
            "Use this trace to reason about contiguity and coalescing within a fixed arena. Real allocators must additionally handle alignment, headers, minimum block sizes, concurrency and backing pages. Moving compaction requires reference relocation or indirection and is not available for arbitrary unmanaged pointers.",
            "First-fit avoids an exhaustive best-hole comparison once a fit is found, but it can leave inconvenient small fragments. The simple implementation here sorts after every free, which is suitable for teaching rather than a high-throughput allocator. Fast allocation throughput can also trade off against retained unused memory.",
            "Best-fit chooses a smallest sufficient hole; segregated free lists group size classes; buddy allocators restrict block sizes and split or merge buddies. Slab allocation reuses fixed-size object slots. Compare internal waste, external fragmentation and metadata operations under the application’s actual size and lifetime distribution.",
            "Merge only adjacent ranges, not every pair of free ranges. A failed allocation must leave the free list unchanged. Do not equate free bytes with largest allocatable block, and do not permit a double free to manufacture overlapping free space. All ranges in the model are half-open [start,start+length).",
            "Heap profilers distinguish live objects, allocator-reserved memory and OS-resident pages. An application can release objects without immediately reducing process residency. Fragmentation diagnosis therefore needs size-class and lifetime evidence in addition to total bytes or a single memory-usage graph.",
            "Trace a failure despite sufficient aggregate free space, then show how freeing a neighboring block permits coalescing. Derive cost from the chosen free-list representation and explain which assumptions would change for an ordered tree or segregated bins.",
        ],
        model(
            m.first_fit,
            'Read JSON capacity (1..10000) and at most 1000 events: ["allocate",unique_name,positive_size] or ["free",existing_name]. Allocate first fitting address-ordered hole; return -1 on failure without a state change. Free coalesces adjacent holes. Return addresses of live names, free byte count, largest hole, and per-event start address, -1, or "freed".',
            [
                (
                    {
                        "capacity": 10,
                        "events": [
                            ["allocate", "a", 4],
                            ["allocate", "b", 4],
                            ["free", "a"],
                            ["allocate", "c", 5],
                            ["free", "b"],
                        ],
                    },
                    {"addresses": {}, "free": 10, "largest": 10, "events": [0, 4, "freed", -1, "freed"]},
                ),
                (
                    {
                        "capacity": 8,
                        "events": [["allocate", "a", 3], ["allocate", "b", 3], ["free", "a"], ["allocate", "c", 2]],
                    },
                    {"addresses": {"b": 3, "c": 0}, "free": 3, "largest": 2, "events": [0, 3, "freed", 0]},
                ),
                ({"capacity": 8, "events": []}, {"addresses": {}, "free": 8, "largest": 8, "events": []}),
            ],
            [
                [
                    "Allocate a at zero and b at four, leaving two bytes at the end.",
                    "Free a: six bytes are free but neither hole fits a request for five, so c fails.",
                    "Free b and merge all adjacent intervals into the original ten-byte hole.",
                ],
                [
                    "Allocate three-byte a and b at zero and three.",
                    "Free a, yielding holes [0,3) and [6,8).",
                    "Place two-byte c at zero; the remaining holes have sizes one and two.",
                ],
            ],
            "O(n² log n) upper bound with sorting on frees",
            "O(n) allocation records, holes and event output",
            [
                "At most O(n) holes exist after n operations.",
                "An allocation scans and shifts O(n) list entries; a free sorts up to O(n) holes and merges them.",
                "Up to n sorts give the safe O(n² log n) upper bound for this list implementation, rather than a claim about all first-fit allocators.",
            ],
        ),
        "A contiguous allocation needs one sufficient hole; aggregate free bytes do not guarantee success.",
        "Any request smaller than total free capacity must succeed under first-fit allocation.",
    )
    add(
        "os-kernel-architecture",
        "Kernel service boundaries and explicit cost assumptions",
        "expert",
        [
            "A monolithic kernel places many privileged services within one kernel protection domain. A microkernel moves selected services into separate processes with communication across boundaries. The distinction concerns responsibility and isolation, not a universal claim that one design is always faster or safer.",
            "Service separation can contain certain failures and reduce the most privileged code base. It can also introduce communication, scheduling and copying work. Architectural reasoning begins by naming the trusted components and failure boundaries, then asking which costs are measured and which are only assumed.",
            "The toy cost model charges base units per service and switch units per boundary transition. A nonempty monolithic request has one entry and exit. The microkernel option adds a modeled request-and-reply transition pair per service. These are stipulated accounting rules, not measured syscall or IPC costs for an actual operating system.",
            "Use parameterized models to compare hypotheses and identify sensitive parameters. For a real system inspect the IPC path, batching, shared-memory transport, scheduling and protection changes. A model with a constant switch cost cannot capture cache effects, contention, security checks or asynchronous overlap without additional terms.",
            "A smaller privileged core can simplify some verification and isolation arguments, while additional services still remain part of end-to-end trust. In-kernel calls avoid some crossings but share a larger failure domain. Performance and assurance claims require workload and implementation evidence beyond architectural category names.",
            "Hybrid kernels mix placements; library operating systems and unikernels specialize application environments; capability systems refine authority assignment. These choices address different combinations of deployment, isolation and resource control. Compare actual component boundaries rather than treating labels as precise performance specifications.",
            "Do not report the model’s arbitrary units as milliseconds or benchmark results. Count the initial entry and return only for nonempty work and apply the per-service transition rule consistently. A zero-service request returns zero cost in this exercise because no request crosses a boundary.",
            "Kernel architecture affects driver failures, service upgrades, verification scope and IPC design. A production evaluation combines fault-injection results, trusted-code analysis and realistic performance traces. Faster average latency alone cannot establish whether a service boundary meets the system’s required failure-containment properties.",
            "State the modeled path and costs before calculating totals. Vary service count and crossing cost, explain omitted effects, and propose a measurement that could falsify the model. Distinguish a protection boundary from an ordinary function call and an architectural claim from a benchmark.",
        ],
        model(
            m.kernel_service_cost,
            'Read JSON services (0..1000), architecture "monolithic" or "microkernel", and optional nonnegative base=2 and switch=3 cost units. Nonempty work has two initial transitions; microkernel adds two per service. Return transitions and model_cost=services*base+transitions*switch. Units are hypothetical and do not measure a host OS.',
            [
                ({"services": 2, "architecture": "monolithic"}, {"transitions": 2, "model_cost": 10}),
                ({"services": 2, "architecture": "microkernel"}, {"transitions": 6, "model_cost": 22}),
                ({"services": 0, "architecture": "microkernel"}, {"transitions": 0, "model_cost": 0}),
            ],
            [
                [
                    "Two services cost two base units each.",
                    "A nonempty monolithic request has one entry and one exit.",
                    "The total is 2×2+2×3=10 modeled units.",
                ],
                [
                    "The initial request contributes two transitions.",
                    "Two service request/reply pairs add four transitions.",
                    "The total is 2×2+6×3=22 modeled units.",
                ],
            ],
            "O(1) arithmetic operations in the bounded cost model",
            "O(1) output and auxiliary state",
            [
                "Service work is represented by multiplication rather than simulated in a loop.",
                "Boundary count uses a fixed number of comparisons and arithmetic operations.",
                "With bounded integer values, both output fields are calculated in constant time and space.",
            ],
        ),
        "Architectural cost conclusions depend on the stated path and cost assumptions.",
        "A hypothetical transition cost is a measured latency for every real operating system.",
    )
    add(
        "os-multiprocessor-systems",
        "NUMA placement and locality accounting",
        "expert",
        [
            "In a non-uniform memory access system, access cost can depend on the relationship between a processor and a page’s memory node. Locality concerns placement and access patterns as well as caches. A page is not automatically local to every processor merely because all processors can address it.",
            "Parallel applications can spend substantial time waiting on remote data or moving shared cache lines. Placement policies attempt to align frequently accessed memory with its consumers. This interacts with load balance: keeping every task near one node’s pages may overload that node while leaving other processors idle.",
            "The model maps each page ID to a memory node. Every request supplies a CPU node and page ID; equal nodes incur local_cost and different nodes incur remote_cost. It sums explicit request costs without modeling caches, interconnect topology, bandwidth saturation, migration or concurrent overlap.",
            "Use the exercise for a first accounting pass over a known placement and trace. In real workloads examine first-touch behavior, thread affinity and access sharing before changing NUMA policy. A single global remote penalty is insufficient when topology has several distance classes or contention changes service time.",
            "Local allocation can reduce modeled access cost but complicates capacity balancing and migration. Replication helps read-heavy shared data at a consistency and storage cost. Excessive pinning can reduce scheduler flexibility; moving pages can itself consume memory bandwidth and temporarily interrupt useful work.",
            "Interleaving spreads pages across nodes; preferred-node policies bias placement; automatic balancing may migrate pages or tasks. Data partitioning can reduce sharing altogether. Compare the read/write pattern and migration overhead, and distinguish NUMA locality from false sharing within a cache line.",
            "Resolve page IDs through the placement map for every request rather than assuming the request index identifies a page. Charge each repeated access in this uncached model. Never interpret the sum of arbitrary units as observed wall-clock time when real requests can overlap or be satisfied from caches.",
            "Database buffer pools, graph processing and large in-memory services can be sensitive to memory placement. Performance diagnosis needs per-node traffic, misses, bandwidth and workload context. A remote-access fraction is useful evidence, but its effect depends on which accesses lie on the critical path.",
            "Compute local and remote counts, then derive total modeled cost. Explain what changes under interleaving, migration or replication. State which metrics could distinguish a placement problem from bandwidth saturation or lock contention, and identify the simulator’s deliberately omitted cache behavior.",
        ],
        model(
            m.numa_cost,
            "Read JSON placements mapping page-ID strings to node integers and requests containing at most 1000 [cpu_node,page_id] pairs. Every page must exist. Optional local_cost=1 and remote_cost=4 are nonnegative integer units. Return costs per request and total; repeated accesses are charged independently with no cache model.",
            [
                (
                    {"placements": {"0": 0, "1": 1}, "requests": [[0, 0], [0, 1], [1, 1]]},
                    {"costs": [1, 4, 1], "total": 6},
                ),
                ({"placements": {"0": 0}, "requests": [[1, 0]]}, {"costs": [4], "total": 4}),
                ({"placements": {}, "requests": []}, {"costs": [], "total": 0}),
            ],
            [
                [
                    "CPU node zero accesses page zero locally for one unit.",
                    "The same CPU accesses page one on node one for four units.",
                    "CPU node one accesses page one locally; total cost is six.",
                ],
                [
                    "Page zero is placed on node zero.",
                    "The requesting CPU belongs to node one.",
                    "Charge the remote cost of four units and return total four.",
                ],
            ],
            "O(n) expected time for n requests",
            "O(n) returned costs; O(1) additional live accounting",
            [
                "Each request performs one expected constant-time page-placement lookup.",
                "One node comparison and one cost append follow each lookup.",
                "The final sum and n-element output are linear in the request count.",
            ],
        ),
        "Locality is determined by both the requesting CPU node and the page placement.",
        "A shared address space makes every memory access local to every CPU.",
    )
    add(
        "os-os-virtualization",
        "Virtualization, isolation boundaries and resource quotas",
        "expert",
        [
            "Virtualization presents an abstract machine or environment while controlling access to underlying resources. A virtual machine typically runs a guest kernel behind a hypervisor boundary. Containers commonly share a host kernel while separating selected namespaces and resource accounting; these are different isolation structures.",
            "Sharing hardware improves utilization, but unbounded workloads can interfere through memory, CPU, storage or other shared services. Resource limits provide one layer of control. A quota mechanism must define what is charged, when usage changes and how failed requests affect accounting; naming isolation alone does not bound consumption.",
            "The exercise maintains independent counters for named resources. A nonnegative request is accepted only when the resource exists and the proposed usage remains within its limit. Rejected requests leave usage unchanged. This is a deterministic admission model, not an implementation of cgroups, a hypervisor or time-based CPU scheduling.",
            "Use quotas to reason about bounded allocation and admission policies. Production limits need explicit units, periods, reclaim behavior and failure semantics. CPU bandwidth limits, memory limits and disk quotas operate differently; one cumulative counter cannot faithfully reproduce all of them.",
            "Quotas reduce some forms of interference, yet hard caps may reject useful bursts or leave capacity idle. Shared kernels and devices still expose common failure and contention paths. Isolation claims require an examination of privileges, interfaces and implementation, not just a resource-limit configuration.",
            "Reservations guarantee a minimum allocation; shares influence relative service under contention; rate limits bound events per period; quotas cap an accounted quantity. Admission control and autoscaling act at other layers. Choose a mechanism according to whether the requirement concerns capacity, latency, fairness or containment.",
            "A rejected request must not consume quota. Treat unknown resources and negative amounts according to the explicit contract instead of accidentally creating counters or decrementing usage. Zero-sized requests to a known zero limit are valid here because they remain within the stated bound.",
            "Multi-tenant systems combine authentication, namespace separation, resource control and monitoring. A safe code sandbox additionally restricts capabilities, filesystem access and network access. The quota exercise demonstrates only accounting and should never be presented as a complete isolation boundary for running untrusted programs.",
            "Trace accepted and rejected requests and prove that every usage counter stays between zero and its limit. Explain the boundary between containers and VMs, then distinguish a quota from a reservation or rate limit. Propose additional controls for a concrete multi-tenant workload.",
        ],
        model(
            m.resource_quota,
            "Read JSON limits mapping resource names to nonnegative integer caps and requests of at most 1000 [resource,amount] pairs. Start all usage at zero. Accept only known resources, nonnegative amounts, and updates not exceeding the cap; rejection changes nothing. Return usage and accepted booleans. No quota release or time window is modeled.",
            [
                (
                    {
                        "limits": {"mem": 4, "cpu": 2},
                        "requests": [["mem", 3], ["mem", 2], ["cpu", 2], ["disk", 1], ["cpu", -1]],
                    },
                    {"usage": {"mem": 3, "cpu": 2}, "accepted": [True, False, True, False, False]},
                ),
                ({"limits": {"x": 0}, "requests": [["x", 0]]}, {"usage": {"x": 0}, "accepted": [True]}),
                ({"limits": {}, "requests": []}, {"usage": {}, "accepted": []}),
            ],
            [
                [
                    "Accept memory three, but reject another two because five exceeds four.",
                    "Accept CPU two at the cap; the unknown disk resource is rejected.",
                    "Reject the negative CPU request and retain usage mem=3, cpu=2.",
                ],
                [
                    "The known resource x starts with usage zero and cap zero.",
                    "Adding zero keeps usage within the cap.",
                    "Accept the request and retain usage zero.",
                ],
            ],
            "O(r+n) expected time for r limits and n requests",
            "O(r+n) counters and returned decisions",
            [
                "Initializing one usage counter per limit takes O(r).",
                "Each request uses a bounded number of expected constant-time dictionary lookups and updates.",
                "The n decisions are retained, giving O(r+n) total work and output-inclusive space.",
            ],
        ),
        "Admission must validate a proposed update before changing resource usage.",
        "A rejected quota request should still increase the usage counter.",
    )
    add(
        "os-systems-diagnosis",
        "Trace-based diagnosis and overlapping latency",
        "expert",
        [
            "Systems diagnosis connects observations to a testable explanation of behavior. A span records an interval of work with a start and end. Summed span duration, elapsed wall time and critical-path latency are different quantities, especially when events overlap across threads or devices.",
            "A high-level latency graph identifies a symptom but rarely establishes its cause. Breaking a request into CPU, I/O and waiting spans can expose a bottleneck hypothesis. Instrumentation should preserve units, clock domains and attribution so that an apparent change is not merely sampling or accounting error.",
            "The model sums end−start for every span and groups those durations by kind. It reports the kind with greatest summed duration, breaking ties alphabetically. Overlapping spans are charged separately: the total is deliberately a summed-work measure, not the union of intervals or a reconstructed critical path.",
            "Use aggregation to locate components worth investigating, then inspect ordering, overlap and dependencies before attributing end-to-end latency. Spans from different clocks may require synchronization or causal ordering. Missing instrumentation can make a small measured component appear misleadingly cheap.",
            "Detailed tracing improves attribution but consumes collection, storage and analysis resources. Sampling reduces overhead while changing which conclusions are statistically supported. Aggregate totals can hide tail latency, queueing bursts and heterogeneous requests, so retain enough context to compare similar workloads.",
            "Profiling estimates where execution time is spent; metrics track aggregate rates and distributions; logs describe selected events; traces connect work across a request. Controlled experiments can distinguish competing hypotheses. Each method has different resolution and overhead, and no single graph replaces a causal argument.",
            "Do not add overlapping durations and label the result elapsed time. Reject spans whose end precedes their start. Make tie-breaking explicit and handle an empty trace without inventing a bottleneck. Comparing instrumented and uninstrumented runs also requires accounting for measurement overhead.",
            "Incident diagnosis combines a baseline, a changed symptom and evidence about dependencies or resource contention. A slower endpoint may be waiting for a downstream service rather than consuming CPU. State an observable prediction before changing a setting, then check whether the observed result supports or falsifies that prediction.",
            "Calculate per-kind duration and identify overlap in the worked trace. Explain why summed duration can exceed the observation window, propose a critical-path analysis, and distinguish correlation from a confirmed cause. Include uncertainty and missing spans in the interpretation rather than manufacturing precise conclusions.",
        ],
        model(
            m.latency_trace,
            "Read JSON spans containing at most 1000 [kind,start,end] records. Kind is a string; start and end are bounded integers with end>=start. Return durations grouped by kind, summed_duration across all spans, and largest_component by summed duration with alphabetical ties; return null for an empty trace. Overlap is counted separately, not merged.",
            [
                (
                    {"spans": [["cpu", 0, 3], ["io", 2, 7], ["cpu", 7, 8]]},
                    {"durations": {"cpu": 4, "io": 5}, "summed_duration": 9, "largest_component": "io"},
                ),
                (
                    {"spans": [["b", 0, 2], ["a", 1, 3]]},
                    {"durations": {"b": 2, "a": 2}, "summed_duration": 4, "largest_component": "a"},
                ),
                ({"spans": []}, {"durations": {}, "summed_duration": 0, "largest_component": None}),
            ],
            [
                [
                    "CPU spans contribute three plus one units, totaling four.",
                    "The I/O span contributes five units and overlaps the first CPU span.",
                    "Summed duration is nine, with I/O the largest component; wall time is not nine.",
                ],
                [
                    "Both b and a contribute two duration units.",
                    "The intervals overlap, so the four-unit sum is not elapsed time.",
                    "Alphabetical tie-breaking selects a as largest_component.",
                ],
            ],
            "O(n+k) expected time for n spans and k kinds",
            "O(k) aggregation and returned component totals",
            [
                "Each span performs a subtraction and expected constant-time counter update.",
                "Selecting the largest component scans k recorded kinds once.",
                "The resulting O(n+k) work retains k grouped durations, without storing all input spans again.",
            ],
        ),
        "Overlapping span durations can sum to more than elapsed wall-clock time.",
        "The sum of overlapping span durations always equals end-to-end elapsed time.",
    )
    return out
