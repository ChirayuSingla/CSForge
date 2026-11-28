"""Distinct workload derivation and memory-model implementation challenges."""

from . import complexity_programs as f
from .foundation_pack import make as base_make

TOPICS = ("big-o", "roadmap-time-and-space-complexity")


def make(*args, **kwargs):
    return base_make(*args, primary=TOPICS[0], topics=TOPICS[1:], **kwargs)


PROBLEMS = [
    make(
        "complexity-harmonic-work",
        "Count a harmonic dependent-loop workload",
        "Medium",
        f.harmonic_work,
        "An instrumented algorithm runs i=1..n and then j=i,2i,3i,... while j<=n, performing one unit operation for each inner iteration. Compute its exact operation count without executing all n outer iterations. The denominator changes with i; a rectangular-loop formula or a fixed-divisor floor sum does not model this program.",
        "Field n: integer 0..10000000000. Return sum(floor(n/i), i=1..n), with zero for n=0. The judge requires quotient-block grouping or an equivalent sublinear count algorithm; a direct O(n) scan is too slow at the upper bound.",
        [
            ({"n": 5}, 10),
            ({"n": 0}, 0),
            ({"n": 1}, 1),
            ({"n": 10}, 27),
            ({"n": 100}, 482),
            ({"n": 10000000000}, 231802823220),
        ],
        [
            "The inner loop makes floor(n/i) steps at a fixed i.",
            "If q=n//start, the same quotient continues through end=n//q.",
            "Add q*(end-start+1), then jump to end+1. There are O(sqrt(n)) distinct quotient blocks.",
        ],
        "O(sqrt(n)+1) bounded-word arithmetic in the calculator; modeled loops Theta(n log(n)) for n>=2",
        "Theta(1) bounded words including scalar input and output",
        [
            "For i<=sqrt(n), there are only sqrt(n) indices. For larger i, the quotient is at most sqrt(n), so there are at most another sqrt(n) quotient blocks.",
            "Every block performs constant bounded-word arithmetic; all operation counts fit signed 64 bits under the contract.",
            "The modeled work is the divisor summatory function. Integral bounds on the harmonic sum establish Theta(n log(n)); computing that count need not run the modeled loops.",
        ],
        kind="optimize",
    ),
    make(
        "complexity-alias-memory",
        "Measure live bytes through aliases and releases",
        "Medium",
        f.alias_memory,
        "Trace a reference-counted allocation model and report peak live payload bytes. An alias adds a name for an existing block without allocating a second copy. Dropping a name releases a block only after its final alias disappears. Name count, distinct live blocks and allocated bytes are different quantities; this model excludes allocator metadata, cycles, fragmentation and garbage-collector delay.",
        "Field events: at most 20000 valid events. ['alloc',name,bytes] creates a fresh block; ['alias',new,existing] adds a binding; ['drop',name] removes a binding. New names are currently unbound; referenced names exist. Names contain 1..20 ASCII letters/digits; bytes is 0..1000000000000. A dropped name may later be reused for a distinct block. Return {peak,live,bindings}, counting a block once regardless of aliases and recording peak after each event.",
        [
            (
                {"events": [["alloc", "a", 8], ["alias", "b", "a"], ["drop", "a"], ["alloc", "a", 5], ["drop", "b"]]},
                {"peak": 13, "live": 5, "bindings": 1},
            ),
            ({"events": []}, {"peak": 0, "live": 0, "bindings": 0}),
            (
                {"events": [["alloc", "a", 0], ["alias", "b", "a"], ["drop", "a"], ["drop", "b"]]},
                {"peak": 0, "live": 0, "bindings": 0},
            ),
            (
                {"events": [["alloc", "a", 10], ["drop", "a"], ["alloc", "a", 7]]},
                {"peak": 10, "live": 7, "bindings": 1},
            ),
            (
                {"events": [["alloc", "a", 4], ["alias", "b", "a"], ["alias", "c", "b"], ["drop", "b"]]},
                {"peak": 4, "live": 4, "bindings": 2},
            ),
        ],
        [
            "Give allocations independent identities; a reused name is not a reused block.",
            "Maintain name-to-block bindings and a reference count per live block.",
            "Increase bytes only at allocation and subtract bytes when a block's reference count reaches zero; update peak from the running total.",
        ],
        "O(e) expected dictionary operations for e events",
        "O(v+a) auxiliary bookkeeping for v live bindings and a live blocks; O(e) retained input",
        [
            "Each event changes a bounded number of map entries and counters, rather than rescanning all bindings.",
            "Every live block has at least one live binding; released block metadata is removed.",
            "The calculator stores counters describing the modeled payload. It never actually allocates the possibly terabyte-sized payload blocks; measured host RAM and returned payload bytes are separate.",
        ],
    ),
    make(
        "complexity-merge-distribution",
        "Derive the full merge-sort comparison distribution",
        "Hard",
        f.merge_comparison_distribution,
        "For every permutation of 1..n, run this precise merge sort: split a size-s sequence into the first floor(s/2) entries and the remaining entries, recursively sort both halves, then compare front elements until either half is empty and append its remainder without further comparisons. Return how many permutations produce each exact total comparison count. Do not enumerate n! permutations. This asks for the whole exact distribution, not only a worst-case label or the cost for one input. Prerequisites: combinatorial interleavings, recurrence distributions and polynomial convolution.",
        "Field n: integer 0..35. Return ascending [comparison_count,permutation_count] pairs for counts with positive multiplicity. Counts are exact integers; no modulus or floating rounding is allowed. For n=0 the empty permutation contributes [0,1]. All n! permutations are equally represented; no statement about measured runtime is implied.",
        [
            ({"n": 3}, [[2, 2], [3, 4]]),
            ({"n": 0}, [[0, 1]]),
            ({"n": 1}, [[0, 1]]),
            ({"n": 2}, [[1, 2]]),
            ({"n": 4}, [[4, 8], [5, 16]]),
            ({"n": 5}, [[5, 4], [6, 20], [7, 48], [8, 48]]),
            (
                {"n": 16},
                [
                    [32, 32768],
                    [33, 786432],
                    [34, 9437184],
                    [35, 76021760],
                    [36, 462880768],
                    [37, 2267283456],
                    [38, 9284485120],
                    [39, 32653443072],
                    [40, 100486873088],
                    [41, 273254711296],
                    [42, 657202872320],
                    [43, 1386203840512],
                    [44, 2516538359808],
                    [45, 3820838977536],
                    [46, 4652028395520],
                    [47, 4232639938560],
                    [48, 2519098982400],
                    [49, 719742566400],
                ],
            ),
        ],
        [
            "For sorted halves of sizes l and r, an interleaving of their relative ranks determines the merge comparison count.",
            "A merge stops after k comparisons when the kth consumed item exhausts one side. Count choices for the preceding k-1 items, with the other side still nonempty.",
            "Use M(l,r,k)=C(k-1,l-1) when k>=l and k-l<r, plus C(k-1,r-1) when k>=r and k-r<l. Convolve M with the two child distributions and memoize by size. These interleavings already choose the rank sets: do not multiply by another C(l+r,l).",
        ],
        "O(n^3 log(n+1)^2) exact-integer arithmetic upper bound for the memoized distribution DP",
        "O(n log(n+1)) distribution cells plus exact-count bits; recursion depth O(log(n+1))",
        [
            "At size s, comparison-count ranges are O(s log(s+1)); combining both child ranges with up to s merge lengths gives a safe O(s^3 log(s+1)^2) arithmetic bound.",
            "Only floor/ceiling halving sizes occur. At most two sizes occur at each level, so the geometric sum of these cubic work bounds is dominated by the top levels.",
            "Interleaving counts sum to C(l+r,l); multiplying by l! and r! makes all counts sum to n!, an independent conservation check. Exact-integer operations and storage grow with up to O(n log(n+1)) count bits.",
        ],
    ),
    make(
        "complexity-expression-peak",
        "Choose an evaluation order for minimum peak memory",
        "Hard",
        f.evaluation_peak,
        "A pure binary expression tree can evaluate either child first. Minimize peak simultaneously live payload bytes under an explicit allocation contract, then output the deterministic locally optimal postorder. A finished child retains its output until the parent combines. During combination, both child outputs, the new parent output and the parent's temporary scratch all coexist; afterwards children and scratch are released. Outputs are never recomputed and child evaluations cannot interleave. Prerequisites: tree dynamic programming and live-memory accounting.",
        "Field nodes: 1..400 objects {left,right,size,scratch}. Leaves have both children null; internal nodes have two distinct lower-index children. The structure is one rooted tree, every nonroot has one parent, root is the final index. Sizes/scratch are integers 0..1000000. A leaf's peak is size+scratch. Return {peak,order}, listing all node indices in a depth-first postorder. At EVERY internal node choose the child order with the smaller locally achievable peak; on equality choose left first. This recursive local tie policy defines order even when the root peak alone admits other schedules. Scalar input/algorithm metadata is excluded from modeled payload bytes.",
        [
            (
                {
                    "nodes": [
                        {"left": None, "right": None, "size": 9, "scratch": 0},
                        {"left": None, "right": None, "size": 1, "scratch": 9},
                        {"left": 0, "right": 1, "size": 1, "scratch": 0},
                    ]
                },
                {"peak": 11, "order": [1, 0, 2]},
            ),
            ({"nodes": [{"left": None, "right": None, "size": 5, "scratch": 2}]}, {"peak": 7, "order": [0]}),
            (
                {
                    "nodes": [
                        {"left": None, "right": None, "size": 2, "scratch": 0},
                        {"left": None, "right": None, "size": 2, "scratch": 0},
                        {"left": 0, "right": 1, "size": 1, "scratch": 0},
                    ]
                },
                {"peak": 5, "order": [0, 1, 2]},
            ),
            (
                {
                    "nodes": [
                        {"left": None, "right": None, "size": 0, "scratch": 0},
                        {"left": None, "right": None, "size": 0, "scratch": 0},
                        {"left": 0, "right": 1, "size": 0, "scratch": 10},
                    ]
                },
                {"peak": 10, "order": [0, 1, 2]},
            ),
        ],
        [
            "A subtree can be summarized by its minimum internal peak and its retained output size.",
            "Left-first requires max(peakL, sizeL+peakR, sizeL+sizeR+sizeParent+scratchParent). Derive the symmetric right-first expression.",
            "Process lower-index children before parents, save the better order with the required local tie rule, then reconstruct iteratively. Smaller child peaks never worsen a parent, which justifies the DP's optimal substructure.",
        ],
        "Theta(n) bounded-word DP and reconstruction for n nodes",
        "Theta(n) auxiliary DP/explicit traversal state and output order; Theta(n) total retained input",
        [
            "Each node needs two max expressions and one comparison after its children have been solved.",
            "The two candidate peaks enumerate the only permitted noninterleaving child orders. All retained outputs crossing the boundary have fixed sizes, independent of the child's internal schedule.",
            "A postorder traversal emits every node once. The model's byte peak can be much larger than the calculator's O(n) metadata storage; do not confuse these resource functions.",
        ],
    ),
    make(
        "complexity-stable-quick-work",
        "Count stable first-pivot quick-sort comparisons in linear time",
        "Hard",
        f.stable_quick_work,
        "Predict the exact work of first-pivot quick sort on a permutation without carrying out quadratic partitioning. At each nonempty call choose its first entry as pivot, compare each remaining entry to that pivot exactly once, and form smaller/larger child sequences while preserving their relative input order. Recurse left and right. Return total pivot comparisons and the maximum simultaneously active nonempty calls in an ordinary depth-first execution. The stable partition rule fixes future pivots; swapping in-place partition schemes need not produce this same tree. Prerequisites: Cartesian trees, monotonic stacks and ancestor counting.",
        "Field permutation: 0..5000 entries, a permutation of 1..n. Return {comparisons,height}; empty input has both zero and a singleton has height one. The calculator must run in O(n) time and O(n) space; expected-random pivot assumptions do not replace the exact result. Height counts nonempty calls, omitting empty base-case invocations.",
        [
            ({"permutation": [2, 1, 3]}, {"comparisons": 2, "height": 2}),
            ({"permutation": []}, {"comparisons": 0, "height": 0}),
            ({"permutation": [1]}, {"comparisons": 0, "height": 1}),
            ({"permutation": [1, 2, 3, 4, 5]}, {"comparisons": 10, "height": 5}),
            ({"permutation": [3, 1, 4, 2]}, {"comparisons": 4, "height": 3}),
            ({"permutation": [3, 2, 1, 5, 4]}, {"comparisons": 6, "height": 3}),
            ({"permutation": list(range(1, 5001))}, {"comparisons": 12497500, "height": 5000}),
        ],
        [
            "Within any value interval, stable first-pivot partitioning chooses the member with the earliest original position.",
            "Put values in sorted order and use original positions as priorities. The recursion tree is their min-Cartesian tree, constructible with a monotonic stack.",
            "Each key is compared once with every ancestor pivot. Sum node depths for exact comparisons and take maximum depth+1 for height; traverse iteratively to handle a degenerate sorted input.",
        ],
        "Theta(n+1) bounded-word work in the calculator; modeled quick sort may take Theta(n^2)",
        "Theta(n+1) tree, position map and explicit traversal state including retained input",
        [
            "Mapping values to positions takes n writes. Every value is pushed once and popped at most once in Cartesian-tree construction, giving linear aggregate stack work.",
            "Each ancestor comparison contributes exactly one unit to the descendant's depth; summing depths equals sum(subtree_size-1) without materializing each partition.",
            "A final traversal visits each of n nodes once. Sorted input produces height n and n(n-1)/2 modeled comparisons, while this calculator remains linear.",
        ],
        kind="optimize",
    ),
]
