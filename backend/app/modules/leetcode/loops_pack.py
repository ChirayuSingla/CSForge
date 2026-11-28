"""Missing loop practice complements the ten existing licensed exercises."""

from . import loop_programs as f
from .foundation_pack import make as base_make


def make(*args, **kwargs):
    return base_make(*args, primary="roadmap-loops-and-conditions", **kwargs)


PROBLEMS = [
    make(
        "loops-simultaneous",
        "Sweep simultaneous half-open windows",
        "Medium",
        f.simultaneous_windows,
        "Find the greatest number of simultaneously active half-open windows and the earliest time it occurs. Every window includes its start and excludes its end. Events at the same time must be processed together, so an ending window and a starting one do not create a fictitious overlap. Optimize an all-pairs or per-time-tick approach into a sorted event sweep.",
        "Field intervals: at most 10000 [start,end] integer pairs, -1000000000<=start<end<=1000000000. Return {maximum,earliest}; empty input returns maximum 0 and earliest null. Time is continuous between event coordinates; no bounded coordinate-sized array may be allocated.",
        [
            ({"intervals": [[1, 4], [2, 5], [4, 6]]}, {"maximum": 2, "earliest": 2}),
            ({"intervals": [[1, 3], [3, 5]]}, {"maximum": 1, "earliest": 1}),
            ({"intervals": []}, {"maximum": 0, "earliest": None}),
            ({"intervals": [[0, 1], [0, 1]]}, {"maximum": 2, "earliest": 0}),
            ({"intervals": [[-3, -1], [-2, 0]]}, {"maximum": 2, "earliest": -2}),
        ],
        [
            "Convert each interval into +1 at its start and -1 at its end.",
            "Sort events and combine all deltas at the same coordinate before checking the maximum.",
            "Update earliest only on a strictly greater active count, preserving the first occurrence of a tied maximum.",
        ],
        "O(n log n) sorting plus Theta(n) sweep",
        "Theta(n) event storage",
        [
            "There are exactly 2n events.",
            "Comparison sorting costs O(n log n), while the grouped sweep visits each event once.",
            "Coordinate magnitudes do not affect allocated storage or create a loop over every possible time.",
        ],
        kind="optimize",
    ),
    make(
        "loops-floor-count",
        "Count dependent-loop iterations algebraically",
        "Hard",
        f.floor_iterations,
        "Compute the number of times the body of a dependent nested loop executes, without running it. The original loop is:\n\n```python\ncount = 0\nfor i in range(n):\n    for j in range((a*i+b)//m):\n        count += 1\n```\n\nThe inner bound is a floor of an affine function, so replacing it by its value at n or by a floating average is incorrect. Use quotient extraction and a Euclidean lattice-count reduction.",
        "Fields n: integer 0..1000000000; m: integer 1..1000000000; a: integer 0..m; b: integer 0..1000000000. Return the exact sum of floor((a*i+b)/m) for i=0..n-1. The result and the reference’s arranged nonnegative terms fit signed 64-bit range under these bounds. Do not perform n iterations.",
        [
            ({"n": 5, "a": 2, "b": 0, "m": 3}, 5),
            ({"n": 4, "a": 2, "b": 4, "m": 3}, 8),
            ({"n": 0, "a": 3, "b": 7, "m": 3}, 0),
            ({"n": 1, "a": 0, "b": 7, "m": 3}, 2),
            ({"n": 1000000000, "a": 1, "b": 0, "m": 1}, 499999999500000000),
            ({"n": 1000000000, "a": 0, "b": 1000000000, "m": 1}, 1000000000000000000),
        ],
        [
            "Extract a//m times the triangular sum of i and b//m times n, then reduce a and b modulo m.",
            "After those reductions, interchange the remaining lattice-count axes using height=a*n+b.",
            "Set n=height//m and b=height%m, swap a and m, and repeat until height<m; perform triangular multiplication in a safe order.",
        ],
        "O(log(m+1)) Euclidean reduction stages under bounded-word arithmetic",
        "Theta(1) scalar state",
        [
            "Quotient extraction accounts for whole multiples of m with arithmetic series, replacing enormous inner loops.",
            "The remaining slope/modulus pair follows Euclidean-style swaps and remainders.",
            "The number of reduction stages is logarithmic in the initial modulus, and each stage retains only a fixed set of bounded integers.",
        ],
        kind="optimize",
    ),
    make(
        "loops-disjoint-bits",
        "Count filtered nested loops by bit prefixes",
        "Hard",
        f.disjoint_bit_pairs,
        "A nested loop considers i in [0,n) and j in [0,m), incrementing a counter only when i&j is zero. Return the count modulo 1000000007 without enumerating either range. The filtering condition couples the two loop indices at each bit; multiplying two independent single-index counts loses that dependency.",
        "Fields n,m: integers 0..1000000000000000000. Return the number of ordered pairs (i,j) with 0<=i<n,0<=j<m and (i&j)==0, modulo 1000000007. Either empty range yields zero. This advanced extension requires fixed-prefix digit DP.",
        [
            ({"n": 2, "m": 2}, 3),
            ({"n": 3, "m": 3}, 7),
            ({"n": 4, "m": 4}, 9),
            ({"n": 8, "m": 8}, 27),
            ({"n": 0, "m": 9}, 0),
            ({"n": 1, "m": 1000000000000000000}, 49),
            ({"n": 1 << 59, "m": 1 << 59}, pow(3, 59, 1000000007)),
        ],
        [
            "Convert exclusive bounds into inclusive maxima n-1 and m-1.",
            "A bit position allows pairs 00,01,10 but not 11.",
            "Track whether each chosen prefix is still tight to its maximum, propagate counts over those four tightness states, and reduce counts modulo the required modulus.",
        ],
        "O(log(n+m+1)) fixed-state transitions",
        "Theta(1) DP state count",
        [
            "At most four tightness states exist at any bit position.",
            "Each state tries a bounded number of bit pairs, over at most 60 positions.",
            "Modulo arithmetic keeps all retained counts bounded; no n-by-m grid is created.",
        ],
        kind="optimize",
    ),
    make(
        "loops-arrow-repair",
        "Repair control flow to reach a terminal cell",
        "Hard",
        f.minimum_arrow_repairs,
        "Each grid cell contains a direction followed by an executing agent. Starting at the top-left, the agent should reach the bottom-right, where execution stops without reading that cell’s direction. You may permanently rewrite a cell’s arrow at cost one per changed cell. Find the minimum number of rewrites. Existing arrows can lead outside the grid or into loops; greedily following them until failure is insufficient. This advanced extension requires 0-1 shortest paths.",
        "Field grid: 1..50 equal-length strings of 1..50 characters from R,D,L,U. A rewrite may choose any of those directions. Return the minimum changed-cell count allowing execution from (0,0) to (rows-1,columns-1). No diagonal or out-of-grid movement is allowed on the successful execution.",
        [
            ({"grid": ["RD", "LL"]}, 0),
            ({"grid": ["RR", "UL"]}, 1),
            ({"grid": ["R"]}, 0),
            ({"grid": ["LL", "UU"]}, 2),
            ({"grid": ["D", "D", "U"]}, 0),
            ({"grid": ["ULR"]}, 2),
            ({"grid": ["RRD", "DLL", "RRU"]}, 0),
        ],
        [
            "Treat a move agreeing with the current arrow as cost zero and another valid move as cost one.",
            "A minimum nonnegative-cost route can be chosen without repeated cells, so per-edge deviations correspond to distinct rewritten cells.",
            "Use a deque: relax zero-cost moves at the front and one-cost moves at the back, settling each cell at its minimum cost.",
        ],
        "O(rc) 0-1 BFS over at most four edges per cell",
        "O(rc) distances, settled flags and deque",
        [
            "The implicit graph has rc vertices and at most 4rc directed valid moves.",
            "A 0-1 deque maintains nondecreasing distance order, and settled cells need no repeated outgoing scan.",
            "The graph representation is implicit; auxiliary arrays and queue remain linear in cell count.",
        ],
        kind="optimize",
    ),
]
