"""Original cumulative, difference-array and multidimensional practice."""

from . import prefix_programs as f
from .foundation_pack import make as base_make


def make(*args, **kwargs):
    row = base_make(*args, primary="prefix-sums", **kwargs)
    row["data"]["difficulty_basis"] = "Local implementation and proof effort under the stated resource contract."
    return row


VALUES = "Field values: 0..6000 integers in [-100000,100000]. "
PROBLEMS = [
    make(
        "prefix-lead-changes",
        "Count cumulative lead changes across ties",
        "Easy",
        f.lead_changes,
        "Each round awards points to two teams. Compare cumulative scores after each round. Count switches between nonzero leaders, ignoring any tied rounds between them; the first leader is not a switch.",
        "Field rounds: 0..2000 pairs [a,b], 0<=a,b<=10000. Return {switches,final}, where final is total a minus total b.",
        [
            ({"rounds": [[3, 0], [0, 3], [0, 2], [5, 0]]}, {"switches": 2, "final": 3}),
            ({"rounds": []}, {"switches": 0, "final": 0}),
            ({"rounds": [[2, 2], [0, 0]]}, {"switches": 0, "final": 0}),
            ({"rounds": [[0, 4], [1, 0]]}, {"switches": 0, "final": -3}),
            ({"rounds": [[1, 0], [0, 3], [2, 0]]}, {"switches": 1, "final": 0}),
        ],
        [
            "Maintain the running difference of scores.",
            "A zero difference does not erase the previous leader.",
            "Compare each nonzero sign to the last nonzero sign, excluding the initial unset state.",
        ],
        "Theta(n+1) round work",
        "Theta(1) running state beyond input",
        [
            "Each round changes one cumulative difference.",
            "Only its sign affects the switch count.",
            "Previous sign and result counters are constant-sized.",
        ],
    ),
    make(
        "prefix-equilibrium",
        "Find the first balanced pivot index",
        "Easy",
        f.equilibrium,
        "Find an index with equal sums strictly to its left and strictly to its right. The pivot's own value belongs to neither side. Negative values are allowed and cannot be treated as a monotone sum.",
        VALUES + "Return the smallest qualifying zero-based index, or -1. An empty side sums to zero.",
        [
            ({"values": [3, -1, 2, 2]}, 2),
            ({"values": []}, -1),
            ({"values": [9]}, 0),
            ({"values": [1, 2]}, -1),
            ({"values": [0, 0]}, 0),
            ({"values": [-1, 0, -1]}, 1),
        ],
        [
            "Start with the whole total on the right.",
            "Remove the current value before comparing left and right.",
            "After checking, transfer the current value into the left sum.",
        ],
        "Theta(n+1) including initial total",
        "Theta(1) scalar state",
        [
            "One pass finds the total.",
            "One ordered pass compares two maintained side sums.",
            "No per-index slicing or prefix array is required.",
        ],
    ),
    make(
        "prefix-invert",
        "Recover increments from exclusive prefix checkpoints",
        "Easy",
        f.increments,
        "An exclusive prefix checkpoint at boundary i contains the sum of the first i original values. Recover the original signed changes from the checkpoint list, including zero changes and decreases.",
        "Field totals: 1..3001 integers with totals[0]=0 and absolute values<=1000000000000. Return the original length-(len(totals)-1) integer list.",
        [
            ({"totals": [0, 5, 2, 2, 9]}, [5, -3, 0, 7]),
            ({"totals": [0]}, []),
            ({"totals": [0, -4, -10]}, [-4, -6]),
            ({"totals": [0, 1000000000000, -1000000000000]}, [1000000000000, -2000000000000]),
        ],
        [
            "Adjacent checkpoints differ by one original value.",
            "Subtract the earlier total from the later total.",
            "Preserve negative differences; the first checkpoint is a boundary, not an original value.",
        ],
        "Theta(n+1) work for n increments",
        "Theta(n) output and constant additional state",
        [
            "There is one subtraction per adjacent pair.",
            "No previous original values need to be reconstructed to compute a difference.",
            "Each returned value occupies one bounded-width integer slot.",
        ],
    ),
    make(
        "prefix-boundary-threshold",
        "Locate the first prefix that reaches each target",
        "Easy",
        f.threshold_boundaries,
        "Given nonnegative contributions, find the smallest number of entries needed to reach or exceed each target. Zero-valued entries can repeat a cumulative total. A target of zero is already satisfied before reading any entries.",
        "Fields values: 0..5000 integers in [0,100000]; targets: 0..1000 integers in [0,1000000000000]. Return one boundary count 0..n per target, or -1 when unreachable.",
        [
            ({"values": [0, 2, 0, 3], "targets": [0, 1, 2, 3, 5, 6]}, [0, 2, 2, 4, 4, -1]),
            ({"values": [], "targets": [0, 4]}, [0, -1]),
            ({"values": [0, 0], "targets": [1, 0]}, [-1, 0]),
            ({"values": [1, 2, 3], "targets": []}, []),
            ({"values": [5, 5], "targets": [9, 10, 11]}, [2, 2, -1]),
        ],
        [
            "Include the empty prefix at index zero.",
            "Nonnegative additions make the totals nondecreasing.",
            "Use a lower-bound search for each target, returning the first boundary even when totals repeat.",
        ],
        "O(n+q log(n+1)+q) for q queries",
        "O(n+q) prefix and output",
        [
            "Build the cumulative array once.",
            "Each lower bound halves a nondecreasing search range.",
            "Preprocessing and query output are separate from the logarithmic search.",
        ],
    ),
    make(
        "prefix-best-burst",
        "Find the strongest fixed-width burst with earliest tie",
        "Easy",
        f.best_burst,
        "Choose a contiguous block of exactly the given width with maximum signed total. Return its first position and sum. An all-negative input still has a best full-width block.",
        "Field values: 1..6000 integers in [-100000,100000]; width in 1..len(values). Return {start,sum}; ties choose the earliest zero-based start.",
        [
            ({"values": [-4, -2, -3, -2], "width": 2}, {"start": 1, "sum": -5}),
            ({"values": [0], "width": 1}, {"start": 0, "sum": 0}),
            ({"values": [1, 1, 1], "width": 1}, {"start": 0, "sum": 1}),
            ({"values": [2, -5, 4], "width": 3}, {"start": 0, "sum": 1}),
            ({"values": [3, -2, 2, 6], "width": 2}, {"start": 2, "sum": 8}),
        ],
        [
            "Initialize from the first actual width-sized block.",
            "A one-position shift adds one value and subtracts one value.",
            "Replace the answer only when the new sum is strictly greater.",
        ],
        "Theta(n) input and rolling work",
        "Theta(1) extra state beyond input",
        [
            "The initial block costs width additions.",
            "Each of n-width shifts performs fixed arithmetic.",
            "Retain one running sum and best position instead of all window sums.",
        ],
    ),
    make(
        "prefix-signed-target-count",
        "Count signed intervals matching an exact total",
        "Medium",
        f.signed_target_count,
        "Count all nonempty contiguous intervals whose signed sum equals the target. Repeated cumulative totals represent different start boundaries. A positive-only sliding-window rule does not apply when negative values can occur.",
        VALUES + "Field target: integer in [-1000000000000,1000000000000]. Return the exact number of index intervals.",
        [
            ({"values": [2, -1, 2, -1], "target": 1}, 3),
            ({"values": [0, 0, 0], "target": 0}, 6),
            ({"values": [], "target": 0}, 0),
            ({"values": [-2, 1, -2], "target": -1}, 2),
            ({"values": [1, 1, 1], "target": 5}, 0),
        ],
        [
            "The interval sum is the difference between two exclusive prefixes.",
            "For current prefix p, earlier starts need prefix p-target.",
            "Seed prefix zero once, query its earlier counts before adding the current prefix.",
        ],
        "O(n) expected map work",
        "O(n) distinct prefix counts",
        [
            "Every end boundary computes one running total.",
            "Each matching earlier boundary gives one distinct nonempty interval.",
            "A frequency map preserves multiplicity without listing all pairs.",
        ],
    ),
    make(
        "prefix-budget-square",
        "Find the largest square within a blocked-cell budget",
        "Medium",
        f.largest_budget_square,
        "A binary grid has blocked cells marked one. Find the largest square containing at most the given number of blocked cells. Break equal-size ties by smallest top row and then smallest left column.",
        "Fields grid: rectangular binary matrix with 0..40 rows/columns; budget: nonnegative integer<=1600. Return {side,row,col}; when no nonempty square qualifies return {side:0,row:null,col:null}.",
        [
            ({"grid": [[1, 0, 1], [0, 0, 0], [1, 0, 0]], "budget": 0}, {"side": 2, "row": 1, "col": 1}),
            ({"grid": [[1, 1], [1, 1]], "budget": 4}, {"side": 2, "row": 0, "col": 0}),
            ({"grid": [[], []], "budget": 0}, {"side": 0, "row": None, "col": None}),
            ({"grid": [[1]], "budget": 0}, {"side": 0, "row": None, "col": None}),
            ({"grid": [[0, 0, 0]], "budget": 0}, {"side": 1, "row": 0, "col": 0}),
        ],
        [
            "Build a padded 2D prefix table of blocked cells.",
            "Check a proposed side in O(rows*cols) by testing each square in constant time.",
            "Nonnegative cells make existence monotone in side length. Binary search the side and retain the earliest feasible position.",
        ],
        "O((R+1)(C+1) log(min(R,C)+2)) work",
        "O((R+1)(C+1)) table",
        [
            "Four prefix corners give each blocked-cell count.",
            "A contained smaller square cannot have more blocked cells.",
            "Binary search needs logarithmically many square-size checks.",
        ],
        helpers=(f.summed_area, f.rectangle_sum),
    ),
    make(
        "prefix-diamond-total",
        "Sum Manhattan neighborhoods using a rotated prefix table",
        "Medium",
        f.diamond_totals,
        "For each query center and radius, sum cells whose Manhattan distance from the center is at most the radius. Clip to the original grid. Signed values are allowed. Avoid scanning the entire neighborhood for every query.",
        "Fields grid: rectangular 1..40 rows/columns of integers in [-100000,100000]; queries: 0..1500 [row,col,radius], valid center and radius 0..10000. Return one exact sum per query.",
        [
            (
                {"grid": [[1, 2, 3], [4, 5, 6]], "queries": [[0, 1, 1], [1, 0, 0], [0, 0, 10], [1, 2, 1]]},
                [11, 4, 21, 14],
            ),
            ({"grid": [[-4]], "queries": [[0, 0, 3]]}, [-4]),
            ({"grid": [[0, 7], [9, 50]], "queries": [[0, 0, 1]]}, [16]),
            ({"grid": [[8]], "queries": []}, []),
        ],
        [
            "Map each cell to u=row+col and v=row-col plus a fixed offset.",
            "Manhattan distance becomes max(abs(du),abs(dv)); unused parity cells contribute zero.",
            "Build a prefix table on the rotated lattice and query a clipped axis-aligned square.",
        ],
        "Theta((R+C)^2+q) table and query work",
        "Theta((R+C)^2+q) retained table/output",
        [
            "The transformed lattice has side R+C-1.",
            "Each valid original cell maps to exactly one lattice cell.",
            "Four prefix values give each clipped square's total.",
        ],
        helpers=(f.summed_area, f.rectangle_sum),
    ),
]

PROBLEMS.extend(
    [
        make(
            "prefix-bounded-sum-count",
            "Count intervals with both length and sum bounds",
            "Hard",
            f.bounded_sum_count,
            "Count nonempty intervals whose lengths and signed sums both lie in specified inclusive ranges. The sum condition cannot be enforced with a positive-only sliding window. Maintain only earlier prefixes at currently eligible distances. Prerequisites: coordinate compression, active multiplicities and Fenwick prefix counts.",
            VALUES
            + "Fields min_length,max_length: 1<=min_length<=max_length<=6000; low<=high in [-1000000000000,1000000000000]. Return exact interval count. Require O(n log(n+1)+1) work and O(n+1) space.",
            [
                ({"values": [1, -1, 2, 0], "min_length": 2, "max_length": 3, "low": 0, "high": 2}, 5),
                ({"values": [], "min_length": 1, "max_length": 2, "low": 0, "high": 0}, 0),
                ({"values": [0, 0, 0], "min_length": 1, "max_length": 2, "low": 0, "high": 0}, 5),
                ({"values": [-2, 3, -2], "min_length": 2, "max_length": 3, "low": -1, "high": 0}, 1),
                ({"values": [2, 2], "min_length": 3, "max_length": 4, "low": 0, "high": 10}, 0),
                ({"values": [-1, -1], "min_length": 1, "max_length": 2, "low": -2, "high": -1}, 3),
            ],
            [
                "At end e, eligible starts are e-max_length through e-min_length.",
                "Compress all prefix values. Insert the newest eligible prefix and remove the expired one as e advances.",
                "Sum active counts in the closed value range [P[e]-high,P[e]-low] using two Fenwick prefix queries.",
            ],
            "O(n log(n+1)+1) bounded-word work",
            "O(n+1) prefix values, ranks and Fenwick cells",
            [
                "Each prefix enters/exits the active set at most once.",
                "Value lower/upper bounds and rank counts take logarithmic work per endpoint.",
                "Equal prefix values share a rank while separate positions contribute multiplicity.",
            ],
            helpers=(f.bit_add, f.bit_prefix),
        ),
        make(
            "prefix-shortest-threshold",
            "Find the shortest signed interval above a threshold and minimum width",
            "Hard",
            f.shortest_threshold,
            "Find a shortest nonempty interval with signed total at least target and length at least min_length. Break ties by earliest start. The minimum length delays when a prefix boundary can enter consideration; dropping later starts too soon can miss the best valid interval. Prerequisites: monotonic deques and prefix dominance.",
            VALUES
            + "Fields min_length: 1..6000, target in [-1000000000000,1000000000000]. Return [start,end] using half-open bounds, or null. Require linear work.",
            [
                ({"values": [2, -1, 2, 1], "min_length": 2, "target": 3}, [2, 4]),
                ({"values": [], "min_length": 1, "target": 0}, None),
                ({"values": [-5, -1, -2], "min_length": 2, "target": -3}, [1, 3]),
                ({"values": [3, 0, 3, 0], "min_length": 2, "target": 3}, [0, 2]),
                ({"values": [2, 2], "min_length": 3, "target": 1}, None),
                ({"values": [1, -5, 4], "min_length": 1, "target": 4}, [2, 3]),
            ],
            [
                "At each end, the newly eligible start is end-min_length.",
                "If a later eligible start has a no-larger prefix, it dominates the older start for every future end.",
                "Keep increasing prefix values in a deque. Pop feasible starts at the front after considering their first valid end, and compare length then start.",
            ],
            "Theta(n+1) prefix and aggregate deque work",
            "O(n+1) prefix values and candidate indices",
            [
                "Every start is inserted once and removed at most once.",
                "A dominated older start can only give a longer interval and no better sum.",
                "Once a start is feasible at an end, later ends only lengthen that same start's candidate.",
            ],
        ),
        make(
            "prefix-best-rectangle-limit",
            "Find the largest signed rectangle total no greater than a limit",
            "Hard",
            f.best_rectangle_below,
            "Find the maximum sum among nonempty axis-aligned subrectangles whose total is at most limit. Cells may be negative, so extending a rectangle can reduce its sum. Avoid enumerating all four boundaries. Prerequisites: row compression, ordered prefix candidates and rank selection.",
            "Fields grid: rectangular 0..30 rows and 0..60 columns with values in [-100000,100000]; limit in [-1000000000000,1000000000000]. Return the best feasible sum or null. Target O(s^2*l*log(l+1)+RC+1), s=min(R,C), l=max(R,C).",
            [
                ({"grid": [[2, -1], [1, 3]], "limit": 4}, 4),
                ({"grid": [], "limit": 0}, None),
                ({"grid": [[4, 5]], "limit": 3}, None),
                ({"grid": [[-2, -3], [-1, -4]], "limit": -4}, -4),
                ({"grid": [[1, 2], [3, 4]], "limit": 8}, 7),
                ({"grid": [[3, 3], [-2, -2]], "limit": 2}, 2),
            ],
            [
                "Fix both boundaries along the shorter dimension, accumulating a compressed line along the longer dimension.",
                "For current prefix p, the best earlier prefix is the smallest already-seen value at least p-limit.",
                "Compress the line's prefixes and store multiplicities in a Fenwick tree. Count ranks below the lower bound and select the next occupied rank.",
            ],
            "O(s^2*l*log(l+1)+RC+1) work",
            "O(RC+l+1) retained grid/optional transpose and rank state",
            [
                "There are O(s^2) bands; each band updates l totals.",
                "Within a band, sorting prefix coordinates and processing l ordered queries costs O(l log(l+1)).",
                "Earlier-prefix insertion order ensures every selected interval is nonempty. Hitting limit is globally optimal.",
            ],
            helpers=(f.bit_add, f.bit_prefix, f.bit_select),
        ),
        make(
            "prefix-sparse-rectangle-cover",
            "Sum signed rectangle weights at sparse query points",
            "Hard",
            f.sparse_cover,
            "Each half-open rectangle adds its weight to every covered point in a vast coordinate plane. Return total weight at each supplied point without allocating a dense grid. Points and rectangles may repeat; negative weights are allowed. Prerequisites: sweep events and compressed difference arrays.",
            "Fields rectangles: at most 500 [x0,y0,x1,y1,w], x0<=x1 and y0<=y1, coordinates in [-1000000000,1000000000], w in [-1000000,1000000]; points: at most 1000 [x,y] in the same coordinate range. Cover iff x0<=x<x1 and y0<=y<y1. Return sums in point order.",
            [
                (
                    {
                        "rectangles": [[0, 0, 3, 2, 5], [1, -1, 2, 3, -2]],
                        "points": [[0, 0], [1, 1], [2, 1], [3, 1], [1, 2], [1, 3], [1, -1]],
                    },
                    [5, 3, 5, 0, -2, 0, -2],
                ),
                ({"rectangles": [], "points": [[-1000000000, 1000000000]]}, [0]),
                ({"rectangles": [[0, 0, 0, 2, 99]], "points": [[0, 1]]}, [0]),
                (
                    {"rectangles": [[0, 0, 1, 1, 2], [1, 0, 2, 1, 7]], "points": [[0, 0], [1, 0], [2, 0], [1, 1]]},
                    [2, 7, 0, 0],
                ),
                ({"rectangles": [[-2, -2, 2, 2, 4]], "points": []}, []),
            ],
            [
                "Convert each rectangle into an addition event at x0 and a subtraction event at x1.",
                "Compress only query y values; lower bounds map a y interval to a half-open rank range.",
                "Sweep query x in sorted order and process all events with event.x<=x. Add signed endpoints to a Fenwick difference table and query its prefix at the point's y rank.",
            ],
            "O((r+q) log(r+q+1)+1) work",
            "O(r+q+1) events, ranks and output",
            [
                "Sorting and coordinate compression depend on event/point counts rather than coordinate magnitudes.",
                "Each event uses two signed difference updates; each point uses one prefix query.",
                "Process simultaneous x events before querying so right boundaries are correctly excluded.",
            ],
            helpers=(f.bit_add, f.bit_prefix),
        ),
        make(
            "prefix-persistent-difference",
            "Query branching range-add ledgers without copying the array",
            "Hard",
            f.persistent_difference,
            "A huge zero-initialized ledger has immutable versions. Each range addition derives a new version from any existing one; each query asks the sum of a half-open range in an existing version. Preserve old versions and avoid allocating size elements. Prerequisites: persistent trees, differences and weighted cumulative sums.",
            "Fields size: 1..1000000000; operations: at most 1000 ['add',base,l,r,delta] or ['sum',version,l,r], existing version IDs, 0<=l<=r<=size and delta in [-1000000,1000000]. Version 0 is all zero. Every add appends a version, including empty updates. Return exact query sums. Require logarithmic path copying and queries.",
            [
                (
                    {
                        "size": 5,
                        "operations": [
                            ["sum", 0, 0, 5],
                            ["add", 0, 1, 4, 3],
                            ["sum", 1, 0, 5],
                            ["add", 1, 2, 5, -1],
                            ["sum", 2, 2, 5],
                            ["sum", 1, 2, 5],
                            ["add", 0, 0, 2, 4],
                            ["sum", 3, 0, 4],
                            ["sum", 0, 0, 5],
                        ],
                    },
                    [0, 9, 3, 6, 8, 0],
                ),
                (
                    {
                        "size": 1,
                        "operations": [
                            ["add", 0, 0, 1, 5],
                            ["sum", 1, 0, 1],
                            ["add", 1, 0, 1, -5],
                            ["sum", 2, 0, 1],
                            ["sum", 1, 0, 1],
                        ],
                    },
                    [5, 0, 5],
                ),
                ({"size": 3, "operations": [["add", 0, 3, 3, 7], ["sum", 1, 0, 3], ["sum", 0, 2, 2]]}, [0, 0]),
                (
                    {
                        "size": 1000000000,
                        "operations": [
                            ["add", 0, 1, 999999999, 2],
                            ["sum", 1, 0, 1000000000],
                            ["sum", 1, 999999998, 1000000000],
                        ],
                    },
                    [1999999996, 2],
                ),
                ({"size": 7, "operations": []}, []),
            ],
            [
                "An addition on [l,r) changes D[l] by delta and D[r] by -delta, ignoring D[size].",
                "For prefix length x, each D[i] with i<x contributes (x-i)*D[i]. Store both sum(D[i]) and sum(i*D[i]) in sparse tree nodes.",
                "Path-copy at most two root paths per update. Subtract two weighted prefix totals to query any version without modifying it.",
            ],
            "O(q log(size+1)+1) total work for q operations",
            "O(q log(size+1)+1) persistent nodes and roots",
            [
                "A range change touches at most two difference coordinates.",
                "Each prefix query visits a boundary path and disjoint complete siblings; weighted sums yield exact totals.",
                "Reusing untouched branches leaves historical roots valid. Zero aggregate sum alone is not an empty subtree.",
            ],
        ),
    ]
)
