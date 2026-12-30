"""Individually authored chapters for node ownership, LIFO and FIFO invariants."""

from ..code_execution.runtimes import LANGUAGES
from .authoring import ALGORITHMS, complexity, example, implementation, question, task, unit
from .linear_languages import faulty_queues, faulty_stacks, linked_programs, queue_programs, stack_programs

LINKED_SECTIONS = [
    "A linked list represents sequence order with links between node identities. Each node stores a payload and a successor; null marks the end. Physical storage order need not match traversal order. This chapter assumes functions, loops, array indexing and the distinction between a value and an address or object reference. It teaches singly linked rewiring, then compares doubly linked and circular forms. The runnable model reverses complete groups of k nodes, leaving the final incomplete group in its original order.",
    "An array makes indexing cheap but inserting at the front shifts its remaining values. A list can insert or remove after a known predecessor by changing a constant number of links. That qualification matters: searching for the predecessor still costs linear time. Lists are useful when identities must survive reordering, such as recency chains or ready lists. They are usually a poor default for numerical scans because separate allocations and pointer chasing reduce locality. Payload equality never implies that two nodes are the same object.",
    "Keep a sentinel before the first node so head edits use the same rule as internal edits. For each group, first walk k links from before. If null appears, stop before changing anything. Otherwise save after=end.next and reverse the group using previous=after. Before assigning current.next, save following=current.next or the unprocessed suffix becomes unreachable. Reattach before.next=end and move before to the old first node, now the group tail. The invariant is a correct finished prefix, the selected group, and an untouched suffix connected through the saved boundary.",
    "A singly linked node supports forward traversal. A doubly linked node adds prev; inserting x between a and b must establish a.next=x, x.prev=a, x.next=b and b.prev=x, with sentinel or null handling. Removing x joins its two neighbors in both directions. A circular list ends by returning to its chosen head rather than at null, so traversal must stop by identity after one lap. An accidental cycle in a supposedly linear list makes an ordinary while-next loop run forever. Floyd’s two-speed search detects a reachable cycle using constant extra state.",
    "Rewiring a known segment needs only a few cursor references, but it changes ownership obligations. The C example allocates one pool, links addresses inside it, then frees the original pool exactly once after traversal. Freeing an interior pointer or freeing nodes while another head still shares their suffix would be invalid. C++ uses a fixed-size vector whose elements do not move during rewiring; resizing it could invalidate every stored pointer. Java, Python and C# retain object references and use managed memory, which prevents manual free errors but does not prevent logical cycles or accidentally retained objects.",
    "An array or dynamic vector is preferable for random access and cache-friendly iteration. A deque handles end operations without exposing node ownership. A doubly linked chain plus a key-to-node map supports LRU movement after direct lookup. Rank-based block editing needs more structure than ordinary links: an implicit tree with subtree sizes locates a position in logarithmic expected time instead of rescanning from head. Immutable versions share untouched nodes and copy edited paths. Their costs include retained historical versions, unlike a destructive edit that overwrites one chain.",
    "Do not overwrite a successor before saving it. Do not reverse a short final group when the contract requires complete groups only. Never locate a node by payload when repeated values are legal. Check k=1, k>n, an empty input, and a group ending exactly at null. A shared suffix is one set of objects reached by multiple heads; destructively reversing it changes both views. The group program requires a single acyclic, exclusively owned chain. Its temporary sentinel is not part of the result, and every returned node must be reachable exactly once.",
    "Recency caches combine a hash lookup with a doubly linked order: lookup chooses the node, links move it to newest, and the oldest end supplies eviction. Allocators and operating-system intrusive lists may embed links inside existing records to avoid separate wrapper allocation. These uses depend on stable addresses and explicit lifetimes. The practice set also explores identity-aware merging, expiry ordering and historical roots. Those advanced exercises state heap, cycle or tree prerequisites; they are extensions of the ownership model rather than claims that every list operation is constant time.",
    "Interview contract: stdin begins n k, followed by n signed integers; 0<=n<=200, 1<=k<=201, and every payload has magnitude<=1000000. Print the resulting payloads separated by one space, or EMPTY for n=0. Reverse links in every complete group of exactly k nodes; do not merely swap payload fields, and leave a short suffix unchanged. Explain which three boundaries remain saved during reversal. Justify linear time by counting group lookahead separately from link rewrites, and distinguish constant auxiliary cursor space from total storage for n allocated nodes and serialized input.",
]

STACK_SECTIONS = [
    "A stack is a sequence interface with last-in, first-out removal: push adds at the top, pop removes the top, and peek reads it. Its usefulness comes from preserving unfinished work in the reverse order it must be completed. Prerequisites are arrays, loops and invariants. The runnable model augments an ordinary value stack with a second stack of minimum candidates, giving constant-time minimum queries without rescanning all values. The debugging exercise focuses on repeated minimum values, where a strict comparison loses necessary history.",
    "Suppose the live values are [5,2,2]. The minimum is 2 both before and after popping the latest 2. Recording only strict improvements would retain a single 2; removing one equal value would then incorrectly expose 5. Retain every pushed value that is less than or equal to the current minimum. On pop, remove one minimum candidate exactly when the popped value equals that candidate. Equal values represent separate stack entries. The second stack summarizes the minima of the prefixes represented by the live value history.",
    "The value stack holds every unpopped push in insertion order. The candidate stack is nonincreasing from bottom to top, with repeated minima retained. Its top equals the minimum of the value stack whenever nonempty. A push compares once and may append to both structures. A pop removes the value, compares it with the current candidate top, and possibly removes one candidate. A minimum query reads the candidate top. Empty checks must happen before indexing either structure. The C implementation uses two fixed arrays under the q<=200 operation bound; managed examples use growable lists.",
    "Expression processing needs unfinished operands or subtree roots in LIFO order. For postfix subtraction, the first popped operand is the right operand; reversing that order changes the answer. Nested parentheses naturally delimit frames, and recursive function calls use a runtime call stack for return locations and local state. A monotonic stack is a more specialized candidate structure: when a new value dominates earlier candidates, their future answers can be finalized and they are popped. State explicitly whether equality resolves, survives or replaces a candidate, because that choice controls duplicate counting.",
    "Stack push/pop are constant-time with preallocated arrays and amortized constant-time with dynamic arrays whose growth occasionally copies elements. A linked stack avoids bulk reallocation but adds allocation and pointer overhead per entry. The minimum augmentation may retain as many candidates as live values: a decreasing sequence or repeated equal minima triggers a candidate push every time. Its speed does not imply constant total memory. A bounded stack also needs an overflow policy. This teaching program bounds the number of operations, rather than silently claiming that storage is unlimited.",
    "A queue is appropriate when oldest work should run first. A heap is appropriate when priority rather than arrival or recency determines removal. A balanced search tree supports ordered queries and arbitrary deletion that a stack does not provide. For range minima over a static array, sparse tables or segment structures solve a different access pattern. Recomputing min(values) is a reasonable simple baseline for small workloads, but costs linear time per query. The extra candidate stack trades additional linear space for constant-time queries under the restricted push/pop interface.",
    "The supplied faulty program uses value<minimumTop when pushing candidates. Repair it to retain equal minima; do not mask the problem by making every query scan all values. Test repeated minima, increasing pushes, decreasing pushes, empty pops and a full drain followed by fresh pushes. A monotonic-stack loop may contain a nested while yet still run in linear total time when every index enters and leaves at most once. That amortized proof applies to a full sequence of operations; it does not mean that each individual arrival performs constant worst-case work.",
    "Undo/redo systems use two histories: a new action invalidates the old redo branch, while undo and redo move actions between opposite stacks. Parsers use frames to preserve nesting. A matrix rectangle solver converts each row into a histogram and resolves bars through monotonic boundaries. Weighted interval-extrema exercises require an explicit tie rule to assign every interval to exactly one owner. The Boolean expression challenge combines frame reduction with two-state dynamic programming; it computes costs for both results without enumerating all possible edit combinations.",
    "Interview contract: stdin begins q, 0<=q<=200, followed by q operations. P x pushes an integer with magnitude<=1000000 and prints nothing. O pops and prints that value, or EMPTY if no value exists. M prints the minimum, or EMPTY when empty. Print one line for every O or M. Repair duplicate-minimum bookkeeping in any supported language, preserving constant-time queries. Explain the invariant after P 4, P 2, P 2, O, M: the output must be 2 then 2. Count memory for both stacks and distinguish dynamic-array amortization from the fixed-capacity teaching implementation.",
]

QUEUE_SECTIONS = [
    "A queue provides first-in, first-out order: enqueue appends at the back and dequeue removes the oldest entry at the front. Prerequisites are loops, indexing and modulo arithmetic. A circular buffer stores the logical queue inside a fixed array while reusing slots released at the front. The runnable model keeps a head index and a count, so all capacity slots are usable. It reports overflow and underflow explicitly. The debugging task repairs a full check copied from a different representation that unnecessarily sacrifices one slot.",
    "Removing array element zero and shifting all remaining entries costs linear time for every dequeue. A ring instead changes head to (head+1)%capacity and decreases count. For capacity 3, enqueue 10,20,30, dequeue 10, then enqueue 40: physical slots may hold [40,20,30] while logical order is [20,30,40]. Logical position j is stored at (head+j)%capacity. The payload contents of unused slots have no meaning. Count determines which slots belong to the current queue, even if stale values remain in the array.",
    "Maintain 0<=count<=capacity and 0<=head<capacity. Empty means count==0; full means count==capacity. The next insertion slot is (head+count)%capacity. Write there only after confirming space, then increment count. For a successful dequeue, read ring[head], advance head modulo capacity and decrement count. A peek reads the same front without changing either variable. With a count, head can coincide with the next write index in both empty and full states; count distinguishes them. Never combine a one-unused-slot full rule with a counted representation.",
    "A linked queue keeps both head and tail, supporting end operations without shifting; removing its last node must reset both endpoints. A deque supports insertion and removal at both ends. In a monotonic deque, the front expires by position while the back discards dominated candidates, enabling sliding extrema. Breadth-first search uses a FIFO frontier so all distance-d states are processed before distance-d+1 states. A priority queue chooses by key, which changes the removal rule: it is needed for general nonnegative weighted shortest paths rather than ordinary unweighted BFS.",
    "A bounded ring has predictable O(capacity) allocation and constant-time data operations, useful for producer/consumer buffers. This single-threaded model has no synchronization; adding multiple producers requires a separate concurrency design, memory-order rules and overflow policy. A dynamic queue may allocate more storage instead of rejecting an enqueue. A two-stack queue gives amortized constant operations, but a dequeue can transfer the entire input stack. Arbitrarily branching historical queue versions can repeat those transfers, so a linear-history amortized argument cannot simply be reused for persistent branches.",
    "Use a stack for nested unfinished work, a heap for priority scheduling, and a deque for two-ended candidate maintenance. A ring is best when bounded capacity and predictable storage matter. An event scheduler can jump directly to the next arrival instead of iterating through every idle timestamp. For fixed-width medians, a monotonic deque cannot summarize all ranks: a multiset, two balanced heaps or a frequency tree must retain more order information. The practice reference uses offline coordinate compression and a Fenwick count tree, explicitly requiring all values to be known before processing.",
    "The faulty starter declares full at count==capacity-1. That rule belongs to a representation using only read/write indices and leaving one slot unused; it is wrong when a separate count already distinguishes full and empty. Capacity one exposes the error immediately. Test wraparound, overflow without mutation, empty dequeue, peeking without consuming, duplicate payloads and drain/refill cycles. For BFS, mark discovery when enqueuing to avoid duplicate frontier entries. For 0-1 BFS, use distance relaxation and push zero-cost edges to the front rather than permanently treating the first position visit as final.",
    "Network and device buffers use bounded rings with explicit backpressure. Round-robin scheduling uses a ready queue, but simultaneous arrival and requeue ordering must be specified before predicting completion times. Unweighted grid search uses layers to count shortest paths. More complex search must expand the state: heading changes the next turn cost, and a key mask changes which locked doors are traversable. The advanced queue assignments use those complete states, immutable version roots or separable two-dimensional maxima instead of cloning the same FIFO command simulator with larger numeric limits.",
    "Interview contract: stdin begins capacity q, with 1<=capacity<=20 and 0<=q<=200, then q operations. A x enqueues a signed integer of magnitude<=1000000 and prints OK, or FULL with no state change. D dequeues and prints the oldest value, or EMPTY. P peeks and prints the oldest value, or EMPTY, without consuming. Print one line per operation. All capacity slots must be usable. Repair the starter, trace a wraparound by hand, and prove both endpoint operations constant time. Distinguish Theta(capacity) ring storage from input-token and output buffers in the console wrappers.",
]

LINKED_CASES = [
    ("5 2\n1 2 3 4 5\n", "2 1 4 3 5"),
    ("3 4\n7 8 9\n", "7 8 9"),
    ("0 1\n", "EMPTY"),
    ("4 4\n1 2 3 4\n", "4 3 2 1"),
    ("3 1\n2 2 -3\n", "2 2 -3"),
    ("7 3\n1 2 3 4 5 6 7\n", "3 2 1 6 5 4 7"),
]
STACK_CASES = [
    ("5\nP 4\nP 2\nP 2\nO\nM\n", "2\n2"),
    ("3\nM\nO\nM\n", "EMPTY\nEMPTY\nEMPTY"),
    ("8\nP 3\nP 1\nM\nO\nM\nO\nP -2\nM\n", "1\n1\n3\n3\n-2"),
    ("7\nP 5\nP 5\nO\nM\nO\nM\nO\n", "5\n5\n5\nEMPTY\nEMPTY"),
    ("0\n", ""),
    ("4\nP -3\nP 8\nM\nO\n", "-3\n8"),
]
QUEUE_CASES = [
    ("2 7\nA 10\nA 20\nA 30\nD\nA 30\nD\nP\n", "OK\nOK\nFULL\n10\nOK\n20\n30"),
    ("1 5\nA -7\nP\nA 8\nD\nD\n", "OK\n-7\nFULL\n-7\nEMPTY"),
    ("3 8\nA 1\nA 2\nD\nA 3\nA 4\nD\nD\nD\n", "OK\nOK\n1\nOK\nOK\n2\n3\n4"),
    ("2 3\nD\nP\nD\n", "EMPTY\nEMPTY\nEMPTY"),
    ("1 0\n", ""),
    ("1 4\nA 5\nD\nA 5\nD\n", "OK\n5\nOK\n5"),
]


def lessons():
    from ..leetcode.linear_pack import PROBLEMS

    definitions = [
        (
            "roadmap-linked-lists",
            "Linked identities, ownership and group reversal",
            LINKED_SECTIONS,
            linked_programs(),
            LINKED_CASES,
            None,
            "n allocated nodes and requested group width k",
            "Theta(n)",
            "Theta(1) auxiliary cursors beyond existing nodes",
            "Theta(n) nodes and serialized answer; tokenized wrappers also retain O(n) input.",
            [
                "Every complete group is looked ahead exactly k links before its reversal.",
                "Every node in a complete group has its next link rewritten once; the short suffix is inspected at most once.",
                "Across all groups the two scans visit at most 2n links, so T(n)=an+bn+O(1)=Theta(n).",
            ],
            [
                "before points to the sentinel; group [1,2] ends at node 2.",
                "Save after=node 3; reverse links 2→1→3 and attach sentinel→2.",
                "Reverse [3,4] in the same way; node 5 remains because fewer than k nodes remain.",
            ],
            [
                "The lookahead visits 7,8,9 then reaches null before finding four nodes.",
                "No link is overwritten before the complete-group check succeeds.",
                "Return the original sequence 7 8 9.",
            ],
        ),
        (
            "stacks",
            "Duplicate-safe minima and unfinished LIFO work",
            STACK_SECTIONS,
            stack_programs(),
            STACK_CASES,
            faulty_stacks(),
            "q stack operations and maximum live depth d",
            "Theta(q) total; O(1) stack data operations",
            "O(d) candidate minima, plus O(d) value storage",
            "O(q) total in these bounded/tokenized wrappers; fixed C arrays reserve 201 slots each.",
            [
                "Each operation performs at most a constant number of pushes, pops and comparisons.",
                "An array-backed managed list has occasional resizing, but geometric growth gives O(q) total copying.",
                "Candidate depth can equal d for decreasing or repeated minima; total structure storage is O(d), not O(1).",
            ],
            [
                "Push 4: values=[4], minima=[4].",
                "Push 2 twice: values=[4,2,2], minima=[4,2,2].",
                "Pop one 2 removes one minimum copy; M still returns 2.",
            ],
            [
                "Both value and candidate stacks are initially empty.",
                "M and O must check emptiness before reading a top element.",
                "Each of M, O, M prints EMPTY without changing state.",
            ],
        ),
        (
            "queues",
            "Counted circular queues and FIFO boundaries",
            QUEUE_SECTIONS,
            queue_programs(),
            QUEUE_CASES,
            faulty_queues(),
            "q queue commands and a bounded ring capacity c",
            "Theta(q); O(1) per ring operation",
            "Theta(c) ring plus O(1) head/count state",
            "Theta(c+q) including tokenized input/output buffers in wrappers; streaming versions use Theta(c) state.",
            [
                "Each command performs one capacity/empty check and a constant number of index operations.",
                "Insertion index (head+count) mod c and next head (head+1) mod c avoid shifting any queued values.",
                "q commands therefore cost aq+b=Theta(q); the c-slot backing array gives Theta(c) structure space.",
            ],
            [
                "Enqueue 10 and 20 into two slots; count=2 means full.",
                "Reject 30 without changing the ring; dequeue 10 advances head to slot 1.",
                "Enqueue 30 into slot 0; logical order is 20,30 even though physical order is 30,20.",
            ],
            [
                "Capacity one has one usable slot, so A -7 prints OK.",
                "P reads -7 without decrementing count; A 8 must print FULL.",
                "D removes -7; another D sees count zero and prints EMPTY.",
            ],
        ),
    ]
    result = []
    quizzes = {
        "roadmap-linked-lists": [
            (
                "mcq",
                "What does a list link identify?",
                [
                    "A node identity, independent of payload equality",
                    "The smallest payload",
                    "The next array index in every representation",
                    "A sorted position",
                ],
                0,
                "Two nodes can hold equal values and still have different successor relationships.",
            ),
            (
                "debug",
                "What must be saved before current.next is overwritten?",
                ["The original successor", "Only the payload", "The node count squared", "No state"],
                0,
                "Without the original successor, the unprocessed chain may no longer be reachable.",
            ),
            (
                "predict",
                "For n=3,k=2 and values 1 2 3, what is printed?",
                ["2 1 3", "3 2 1", "1 3 2", "2 3 1"],
                0,
                "Only the complete first pair reverses; the remaining one-node suffix stays unchanged.",
            ),
            (
                "complexity",
                "How much cursor space does iterative node reversal need?",
                ["O(1) beyond the nodes", "O(n) recursive frames", "O(n squared) links", "No node storage in total"],
                0,
                "A fixed set of references is live, but n input nodes still occupy linear total space.",
            ),
            (
                "mcq",
                "When is list deletion constant-time?",
                [
                    "When the necessary node/predecessor is already known",
                    "Whenever a payload value is given",
                    "When arbitrary rank access is free",
                    "Only after sorting",
                ],
                0,
                "Locating a predecessor by traversal can still require linear time before the constant link edit.",
            ),
        ],
        "stacks": [
            (
                "mcq",
                "Which item does a stack remove first?",
                ["The most recently pushed live item", "The oldest item", "The global smallest item", "A random item"],
                0,
                "LIFO refers to insertion order, not payload magnitude.",
            ),
            (
                "debug",
                "Why must minimum candidates retain equality?",
                [
                    "Equal minima have independent lifetimes",
                    "It makes the values sorted",
                    "It avoids every allocation",
                    "It changes pop to FIFO",
                ],
                0,
                "Popping one equal minimum must leave the other available as the live minimum.",
            ),
            (
                "predict",
                "After P 4,P 2,P 2,O,M, what are the printed lines?",
                ["2 then 2", "2 then 4", "4 then 2", "EMPTY twice"],
                0,
                "One of the two live minimum copies remains after popping the most recent 2.",
            ),
            (
                "complexity",
                "What is the candidate stack’s worst-case size at depth d?",
                ["O(d)", "O(1) for every sequence", "O(log d) always", "O(d squared)"],
                0,
                "Every decreasing push or repeated minimum may append another candidate.",
            ),
            (
                "mcq",
                "For postfix a b -, which operand pops first?",
                ["b, the right operand", "a, the left operand", "The subtraction symbol", "Both in FIFO order"],
                0,
                "The most recently pushed operand is on top; subtraction must still evaluate a-b.",
            ),
        ],
        "queues": [
            (
                "mcq",
                "In a counted c-slot ring, when is it full?",
                [
                    "count equals c",
                    "head equals zero",
                    "count equals c-1",
                    "head equals the next write index without using count",
                ],
                0,
                "The separate count disambiguates full and empty, allowing every slot to be used.",
            ),
            (
                "debug",
                "What must a rejected enqueue change?",
                ["Nothing in the queue state", "Head only", "Count only", "The oldest payload"],
                0,
                "Overflow is reported without consuming an item or altering logical order.",
            ),
            (
                "predict",
                "Capacity two: A 1,A 2,D,A 3,P. What does P print?",
                ["2", "3", "1", "EMPTY"],
                0,
                "After removing 1, the oldest remaining value is 2 even though insertion wraps to slot zero.",
            ),
            (
                "complexity",
                "Why is ring dequeue constant-time?",
                [
                    "It advances one index modulo capacity",
                    "It shifts every payload",
                    "It sorts pending items",
                    "It traverses all nodes",
                ],
                0,
                "No queued payload moves when the logical front advances.",
            ),
            (
                "mcq",
                "Why mark BFS discovery at enqueue time?",
                [
                    "To avoid duplicate queued states at the same search frontier",
                    "To visit only the greatest distance",
                    "To make weighted edges all free",
                    "To remove the need for neighbors",
                ],
                0,
                "Multiple parents may discover a state before its first dequeue; recording discovery immediately prevents repeated enqueues.",
            ),
        ],
    }
    for (
        topic,
        title,
        sections,
        code,
        cases,
        starter,
        size,
        time,
        space,
        total,
        derivation,
        first,
        second,
    ) in definitions:
        exercise = task(
            "model",
            title + ": implement and verify",
            sections[-1],
            cases,
            sections[6],
            kind="debug" if starter else "write",
            starter=starter
            or {
                lang: "# Implement node rewiring, then print the chain.\n"
                if lang == "python"
                else "// Implement node rewiring, then print the chain.\n"
                for lang in LANGUAGES
            },
            concepts=[title, "Preserve the stated representation invariant at every boundary."],
        )
        exercise["reference"] = code
        result.append(
            unit(
                "chapter-" + topic,
                topic,
                title,
                "intermediate",
                sections[0],
                sections,
                [
                    example(title + ": worked case 1", cases[0][0], first, cases[0][1], sections[2]),
                    example(title + ": worked case 2", cases[1][0], second, cases[1][1], sections[6]),
                ],
                [implementation(lang, source, cases[0][0], cases[0][1], sections[2]) for lang, source in code.items()],
                complexity(
                    size,
                    time,
                    space,
                    total,
                    derivation,
                    "Empty and boundary operations check state before indexing. Worst-case storage is achieved by retaining all input values. Group reversal still inspects a short suffix only once; the ring and fixed-array stack reserve their stated capacities.",
                    "Bounded signed payloads fit 32-bit integers. Allocation, input parsing and serialization are counted separately from data-structure operations; managed list growth is amortized, not a per-call worst-case guarantee.",
                ),
                [question(*q) for q in quizzes[topic]],
                [exercise],
                simulation={
                    "kind": "trace",
                    "cells": [1, 2, 3, 4, 5]
                    if topic == "roadmap-linked-lists"
                    else [4, 2, 2]
                    if topic == "stacks"
                    else [10, 20, 30],
                    "steps": first + second,
                },
                practice=[p["id"] for p in PROBLEMS if p["topic"] == topic],
                references=[ALGORITHMS],
            )
        )
    return result
