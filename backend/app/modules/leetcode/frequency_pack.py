"""Distinct count-based questions shared by frequency counting and hashing."""

from . import frequency_programs as f
from .foundation_pack import make as base_make


def make(*args, **kwargs):
    row = base_make(*args, primary="roadmap-frequency-counting", topics=("hashing",), **kwargs)
    row["data"]["difficulty_basis"] = (
        "Local reasoning and implementation effort under the stated resource model. Original CSForge assignment; no platform or company rating is claimed."
    )
    return row


VALUES = "Field values: 0..6000 integers in [-100000,100000]. "
PROBLEMS = [
    make(
        "frequency-first-unique",
        "Find the first occurrence with multiplicity one",
        "Easy",
        f.first_unique,
        "Return the earliest original index of a value that occurs exactly once in the entire sequence. A value unique in a prefix can be disqualified later. Negative values are valid labels; the result is an index.",
        VALUES + "Return a zero-based index or -1 if there is no qualifying value.",
        [
            ({"values": [4, 5, 4, 7, 5]}, 3),
            ({"values": []}, -1),
            ({"values": [2, 2]}, -1),
            ({"values": [0, -1, 0, 2]}, 1),
            ({"values": [1]}, 0),
        ],
        [
            "Count the complete input before choosing an answer.",
            "Scan original sequence order.",
            "Return the first index whose count is exactly one.",
        ],
        "O(n) expected hash operations",
        "O(d) counters for d distinct values",
        [
            "One counting pass processes each occurrence.",
            "A second pass selects the earliest index.",
            "A label retains one counter regardless of its multiplicity.",
        ],
    ),
    make(
        "frequency-inventory",
        "Reconcile stock and demand multisets",
        "Easy",
        f.inventory_reconcile,
        "Each available occurrence is one unit of stock and each demand occurrence requests one unit. Return both unused stock and unmet demand. Set membership cannot tell one available unit from several requested units.",
        "Fields available and demand: 0..1000 ASCII lowercase labels each, length 1..20 per label. Return {leftover,short}; each list contains [label,positive_count] pairs in ascending label order.",
        [
            (
                {"available": ["a", "b", "a"], "demand": ["a", "c", "c"]},
                {"leftover": [["a", 1], ["b", 1]], "short": [["c", 2]]},
            ),
            ({"available": [], "demand": []}, {"leftover": [], "short": []}),
            ({"available": ["aa", "aa"], "demand": ["aa", "aa"]}, {"leftover": [], "short": []}),
            ({"available": [], "demand": ["z", "a", "z"]}, {"leftover": [], "short": [["a", 1], ["z", 2]]}),
        ],
        [
            "Count the two lists independently.",
            "The sign of stock minus demand selects the output.",
            "Keep positive magnitudes and sort the reported labels.",
        ],
        "O(n+m+d log(d+1)) expected work for d keys",
        "O(d) counters and output beyond input",
        [
            "Every occurrence updates a counter once.",
            "Differences handle all distinct labels.",
            "Sorting at most d reported labels provides deterministic order.",
        ],
    ),
    make(
        "frequency-histogram",
        "Build a histogram of multiplicities",
        "Easy",
        f.frequency_histogram,
        "Count how many different labels have each positive occurrence count. Labels occurring twice contribute to a different bucket from singletons. Return a histogram of the first table's values.",
        VALUES
        + "Return ascending [frequency,number_of_distinct_labels_with_that_frequency] pairs. Exclude zero frequencies.",
        [
            ({"values": [1, 1, 2, 3, 3, 3]}, [[1, 1], [2, 1], [3, 1]]),
            ({"values": []}, []),
            ({"values": [0, 0, 1, 1]}, [[2, 2]]),
            ({"values": [-1, 2, 3]}, [[1, 3]]),
            ({"values": [9, 9, 9]}, [[3, 1]]),
        ],
        [
            "Build one count per label.",
            "Traverse the count values to build the second map.",
            "Sort only occupied frequency buckets.",
        ],
        "O(n+d+b log(b+1)) expected work for d labels and b buckets",
        "O(d+b) maps and output",
        [
            "The first map has d entries.",
            "Each distinct label contributes one item to the second histogram.",
            "Only b occupied buckets need sorting.",
        ],
    ),
    make(
        "frequency-transition",
        "Find the most frequent ordered transition",
        "Easy",
        f.transition_mode,
        "Treat adjacent pairs as ordered transitions, including repeated-value transitions. Return the most common transition with a numeric lexicographic tie break. Endpoint totals do not retain adjacency.",
        VALUES
        + "Return {transition:[first,second],count} or null if fewer than two values. Ties use smallest first value, then smallest second.",
        [
            ({"values": [1, 2, 1, 2, 3]}, {"transition": [1, 2], "count": 2}),
            ({"values": [2, 1, 0]}, {"transition": [1, 0], "count": 1}),
            ({"values": []}, None),
            ({"values": [-1, -1, -1]}, {"transition": [-1, -1], "count": 2}),
            ({"values": [7]}, None),
        ],
        [
            "Use an ordered pair as the key.",
            "Count n-1 adjacent pairs.",
            "Scan distinct pairs using descending count then ascending pair.",
        ],
        "O(n) expected work",
        "O(n) retained input, sliced iterable and distinct transition counts",
        [
            "Count each adjacent pair once.",
            "A linear best-so-far pass implements the tie rule.",
            "The returned pair and count are fixed-size data.",
        ],
    ),
    make(
        "frequency-disjoint-pairs",
        "Pack disjoint equal-label pairs and report leftovers",
        "Easy",
        f.disjoint_pairs,
        "Pack the maximum number of pairs with two equal labels, using each occurrence at most once. Three occurrences yield one usable pair, since choosing one pair consumes two items.",
        VALUES + "Return {pairs:integer,leftovers:[sorted labels]}. Each label with odd multiplicity leaves one item.",
        [
            ({"values": [1, 2, 1, 3, 3, 3]}, {"pairs": 2, "leftovers": [2, 3]}),
            ({"values": []}, {"pairs": 0, "leftovers": []}),
            ({"values": [1, 1, 1, 1]}, {"pairs": 2, "leftovers": []}),
            ({"values": [-1, 1]}, {"pairs": 0, "leftovers": [-1, 1]}),
            ({"values": [-2, -2, -2]}, {"pairs": 1, "leftovers": [-2]}),
        ],
        [
            "Different labels cannot share a pair.",
            "Multiplicity f gives floor(f/2) pairs.",
            "Add the pair counts and sort only labels with odd multiplicity.",
        ],
        "O(n+r log(r+1)) expected work for r leftovers",
        "O(d+r) counts and output",
        [
            "Counting partitions occurrences by exact label.",
            "Floor(f/2) is achievable and optimal within a label.",
            "Sorting work depends on the leftovers.",
        ],
    ),
    make(
        "frequency-anagram-groups",
        "Group input positions by exact anagram signature",
        "Medium",
        f.anagram_positions,
        "Group word positions with identical letter multiplicities. Preserve the first appearance of every group and input order inside it. Identical words still contribute separate positions. Use an exact signature rather than accepting a finite fingerprint as equality.",
        "Field words: 0..3000 lowercase ASCII strings, each length 0..20, total length<=20000. Return lists of zero-based positions, groups ordered by their first position. Do not sort each word's letters.",
        [
            ({"words": ["lead", "dale", "cat", "deal", "act", "dog"]}, [[0, 1, 3], [2, 4], [5]]),
            ({"words": []}, []),
            ({"words": ["", "a", ""]}, [[0, 2], [1]]),
            ({"words": ["a", "aa", "aa", "a"]}, [[0, 3], [1, 2]]),
            ({"words": ["abc", "ab", "bca", "cba"]}, [[0, 2, 3], [1]]),
        ],
        [
            "A 26-entry count vector determines a lowercase anagram class.",
            "Make the signature immutable before using it as a key.",
            "Append positions and preserve group creation order.",
        ],
        "O(B+26n) expected work for B characters and n words",
        "O(26g+n) signatures and output",
        [
            "Each character increments one counter.",
            "Hashing and comparing a 26-cell signature is bounded per word.",
            "Each position is saved once in its group.",
        ],
    ),
    make(
        "frequency-equal-prefix",
        "Find an equal-frequency prefix and count valid deletions",
        "Medium",
        f.equal_after_delete,
        "Find the longest nonempty prefix from which deleting exactly one occurrence leaves equal positive label frequencies. Count the distinct original positions that can be deleted from that prefix. An empty remainder is valid. Two deletions producing the same bag still count separately.",
        VALUES
        + "Return {length,deletions}, both zero for empty input. Count deletions only for the longest prefix. Require one left-to-right pass with expected O(n) map work.",
        [
            ({"values": [-2, 4, -2, 4, 8, 9, 9, 8]}, {"length": 7, "deletions": 1}),
            ({"values": [1, 1, 2]}, {"length": 3, "deletions": 3}),
            ({"values": []}, {"length": 0, "deletions": 0}),
            ({"values": [5, 5, 5]}, {"length": 3, "deletions": 3}),
            ({"values": [1, 2, 3, 4]}, {"length": 4, "deletions": 4}),
            ({"values": [1, 1, 1, 2, 2, 2, 3, 3, 3]}, {"length": 7, "deletions": 1}),
        ],
        [
            "Track label counts and occupancy of positive count buckets.",
            "A valid deletion removes a singleton or reduces the unique top count; handle all singletons directly.",
            "Use weighted bucket totals to test each condition. Count every position of a qualifying highest-frequency label plus any qualifying singleton.",
        ],
        "O(n) expected map operations",
        "O(d) label counts and occupied buckets",
        [
            "One update moves a label between at most two buckets.",
            "Reducing unique top count m requires the prefix length to equal m+(m-1)*bucket[m-1].",
            "Removing a singleton requires all other occurrences in the top bucket; the two deletion classes are disjoint.",
        ],
    ),
    make(
        "frequency-cross-loads",
        "Count four-way load matches with multiplicity",
        "Medium",
        f.equal_load_quadruples,
        "Choose one position from each of four independent lists. Count choices satisfying a+b=c+d+offset. Values repeated at different positions remain different choices. Avoid constructing all quadruples.",
        "Fields a,b,c,d: lists of 0..250 integers in [-100000,100000]; offset in the same range. Return exact number of position quadruples with a[i]+b[j]=c[k]+d[l]+offset.",
        [
            ({"a": [1, 1], "b": [2], "c": [0, 1], "d": [3, 2], "offset": 0}, 4),
            ({"a": [1], "b": [2], "c": [0], "d": [0], "offset": 3}, 1),
            ({"a": [], "b": [1], "c": [0], "d": [0], "offset": 0}, 0),
            ({"a": [0, 0], "b": [0, 0], "c": [0, 0], "d": [0, 0], "offset": 0}, 16),
            ({"a": [-2], "b": [3], "c": [4], "d": [-1], "offset": -2}, 1),
        ],
        [
            "Split into left and right pairs.",
            "Count each left-pair sum with multiplicity.",
            "For each right pair add the stored count at right_sum+offset.",
        ],
        "O(|a||b|+|c||d|) expected map work",
        "O(s) distinct left sums",
        [
            "Two pair loops replace the four-list product.",
            "One lookup counts all compatible left pairs.",
            "Only sum multiplicities are stored.",
        ],
    ),
    make(
        "frequency-one-odd",
        "Count intervals with exactly one odd multiplicity",
        "Medium",
        f.exactly_one_odd,
        "Count nonempty contiguous intervals with exactly one symbol of odd multiplicity. Every other symbol must have even multiplicity, including zero. Count occurrences of intervals rather than distinct masks.",
        "Field values: 0..12000 integers in 0..19. Return exact count of nonempty intervals whose frequency parity mask has exactly one set bit.",
        [
            ({"values": [0, 0, 1]}, 4),
            ({"values": []}, 0),
            ({"values": [0, 1, 0]}, 4),
            ({"values": [19, 19, 19]}, 4),
            ({"values": [1, 2, 3]}, 3),
            ({"values": [0, 0, 0, 0]}, 6),
        ],
        [
            "Toggle one parity bit per symbol.",
            "An interval's parity is the XOR of bounding prefix masks.",
            "Sum frequencies of previous masks differing by one bit, then insert the new prefix.",
        ],
        "O(20n) expected map work",
        "O(min(n+1,2^20)) prefix-mask counts",
        [
            "Every input symbol updates one bit.",
            "Twenty neighboring masks cover exactly the one-bit differences.",
            "Counting prior occurrences avoids comparing every pair of prefixes.",
        ],
    ),
]

PROBLEMS.extend(
    [
        make(
            "frequency-extrema",
            "Maintain exact positive frequency extrema under updates",
            "Hard",
            f.frequency_extrema,
            "Maintain a changing multiset of labels. Increment or decrement one label at a time and answer the smallest and largest positive multiplicities without scanning labels, sorting, or keeping stale heap entries. Prerequisites: hash maps and doubly linked ordered buckets.",
            "Field operations: at most 2000 events ['inc',key], ['dec',key], or ['?']; keys are 1..12 lowercase ASCII letters. Decrementing an absent key does nothing. Each query returns [minimum_positive_count,maximum_positive_count], or [0,0] when empty. Return answers in order. Require O(1) expected map/pointer work per event.",
            [
                (
                    {
                        "operations": [
                            ["?"],
                            ["inc", "a"],
                            ["inc", "b"],
                            ["inc", "a"],
                            ["?"],
                            ["dec", "b"],
                            ["?"],
                            ["dec", "a"],
                            ["?"],
                            ["dec", "a"],
                            ["?"],
                        ]
                    },
                    [[0, 0], [1, 2], [2, 2], [1, 1], [0, 0]],
                ),
                ({"operations": []}, []),
                ({"operations": [["dec", "x"], ["?"]]}, [[0, 0]]),
                (
                    {
                        "operations": [["inc", "a"]] * 5
                        + [["inc", "b"]]
                        + [["inc", "c"]] * 3
                        + [["dec", "a"]] * 2
                        + [["?"]]
                    },
                    [[1, 3]],
                ),
                (
                    {
                        "operations": [
                            ["inc", "a"],
                            ["inc", "a"],
                            ["inc", "b"],
                            ["inc", "b"],
                            ["dec", "b"],
                            ["?"],
                            ["dec", "b"],
                            ["?"],
                        ]
                    },
                    [[1, 2], [2, 2]],
                ),
            ],
            [
                "Index current key counts and keep only occupied count buckets.",
                "A count changes by one, so a newly occupied bucket is adjacent to the old one, or next to the sentinel at count one.",
                "Move the bucket membership, unlink the old bucket when empty, and read both extrema from sentinel neighbors.",
            ],
            "O(q) expected work for q events, O(1) expected each",
            "O(d+b) active labels/buckets plus input/output",
            [
                "An event touches one key and at most two bucket populations.",
                "Adjacent insertions need no search through sorted counts.",
                "Removing empty buckets bounds live metadata by active labels rather than update history.",
            ],
        ),
        make(
            "frequency-offline-pairs",
            "Answer offline equal-pair counts in many ranges",
            "Hard",
            f.range_equal_pairs,
            "Count unordered pairs of distinct positions with equal labels in each half-open range. Preserve answer order but choose a different processing order to reuse a changing frequency table. Rebuilding each large overlapping range is outside the intended bound. Prerequisites: offline square-root ordering and reversible count updates.",
            "Fields values: 0..3000 integers in [-100000,100000]; queries: at most 2500 pairs [l,r] with 0<=l<=r<=n. Return one exact count per range in input order, counting only i<j. Target O((n+q)*sqrt(max(1,n))+q log(q+1)) expected map work.",
            [
                ({"values": [1, 2, 1, 1, 2], "queries": [[0, 5], [1, 4], [2, 2], [0, 1], [3, 5]]}, [4, 1, 0, 0, 0]),
                ({"values": [], "queries": [[0, 0]]}, [0]),
                ({"values": [0, 0, 0, 0], "queries": [[2, 4], [0, 4], [1, 4], [0, 0]]}, [1, 6, 3, 0]),
                ({"values": [-3, 4, -3], "queries": [[0, 3], [0, 2], [1, 3]]}, [1, 0, 0]),
                (
                    {"values": [7] * 3000, "queries": [[i, 3000] for i in range(2500)]},
                    [(3000 - i) * (2999 - i) // 2 for i in range(2500)],
                ),
            ],
            [
                "Adding to a count c creates c pairs. Removing one destroys its new count after decrement.",
                "Sort queries by blocks of left endpoints, then monotone right endpoints inside each block.",
                "Move one half-open interval to each target, extending before discarding. Save answers at original query indices.",
            ],
            "O((n+q)*sqrt(max(1,n))+q log(q+1)) expected work",
            "O(n+q) active counts, order and output",
            [
                "With block width B, left motion costs O(qB+n), right motion O(n^2/B+n).",
                "Choose B near sqrt(n), and update a frequency map per endpoint move.",
                "Keep one interval table, plus query order and answers.",
            ],
        ),
        make(
            "frequency-subtree-modes",
            "Aggregate all subtree mode counts without copying each table",
            "Hard",
            f.subtree_modes,
            "For every tree node, return its subtree's maximum label frequency and the sum of distinct labels tied at that frequency. Negative labels are valid. Reuse child tables instead of retaining a full map for every subtree. Prerequisites: postorder and small-to-large merging.",
            "Fields labels: 1..1600 integers in [-100000,100000]; parents has n-1 entries, parents[i-1] in 0..i-1 for node i>0. Root is 0. Return [maximum_frequency,sum_of_tied_labels] for nodes 0..n-1. Require O(n log(n+1)) expected map work and O(n) live entries.",
            [
                ({"parents": [0, 0, 1, 1], "labels": [2, 1, 2, 3, 1]}, [[2, 3], [2, 1], [1, 2], [1, 3], [1, 1]]),
                ({"parents": [], "labels": [-5]}, [[1, -5]]),
                ({"parents": [0, 0], "labels": [-3, -4, -3]}, [[2, -3], [1, -4], [1, -3]]),
                ({"parents": [0, 1, 2], "labels": [3, 2, 1, 4]}, [[1, 10], [1, 7], [1, 5], [1, 4]]),
                ({"parents": [0, 0, 0], "labels": [-1, -2, -3, -4]}, [[1, -10], [1, -2], [1, -3], [1, -4]]),
            ],
            [
                "Descending node index is valid postorder here.",
                "Reuse the largest child dictionary and its peak count/tie sum. Merge other child maps and release them.",
                "When a key exceeds the current maximum, reset the tie sum to that key. When it reaches the maximum, add it once.",
            ],
            "O(n log(n+1)) expected dictionary work",
            "O(n) live map entries, tree metadata and output",
            [
                "A merge touches at most the smaller dictionary size, no larger than either group's represented occurrence weight.",
                "Charge to the smaller occurrence group, which at least doubles in weight; each occurrence can be charged O(log n) times.",
                "Save scalar child answers and release consumed maps; live groups represent disjoint occurrences.",
            ],
        ),
        make(
            "frequency-bounded-distinct",
            "Count length-bounded intervals with exactly K distinct labels",
            "Hard",
            f.bounded_distinct,
            "Count nonempty contiguous intervals with exactly k distinct labels and length in [lo,hi]. Identical contents at different positions count separately. Apply both conditions without quadratic enumeration. Prerequisites: monotone window boundaries and at-most subtraction.",
            VALUES
            + "Fields k: 0..6000; 1<=lo<=hi<=6000. Return exact count, with k=0 giving zero. Require O(n) expected map work and O(n) storage.",
            [
                ({"values": [1, 2, 1, 2, 3], "k": 2, "lo": 2, "hi": 3}, 6),
                ({"values": [], "k": 1, "lo": 1, "hi": 5}, 0),
                ({"values": [1, 1, 1], "k": 1, "lo": 2, "hi": 2}, 2),
                ({"values": [1, 2, 3], "k": 3, "lo": 1, "hi": 2}, 0),
                ({"values": [1, 2, 3], "k": 3, "lo": 3, "hi": 3}, 1),
                ({"values": [1], "k": 0, "lo": 1, "hi": 1}, 0),
                ({"values": [1, 2] * 3000, "k": 2, "lo": 2, "hi": 3}, 11997),
            ],
            [
                "Subtract at-most k-1 from at-most k using the same length range.",
                "For each right endpoint shrink until at most the limit of nonzero counts remain.",
                "Intersect allowed starts [left,right] with [right-hi+1,right-lo+1] and add its nonnegative size.",
            ],
            "O(n) expected work over both passes",
            "O(d) active counts beyond input",
            [
                "Each right and left endpoint moves at most n times per pass.",
                "Removing zero counts makes map size equal to distinct count; length becomes a constant-time interval intersection.",
                "At-most subtraction isolates exactly k without storing matching intervals.",
            ],
        ),
        make(
            "frequency-persistent-bags",
            "Compare branching multiset versions by exact canonical IDs",
            "Hard",
            f.versioned_bags,
            "Build immutable multiset versions. A set derives a new version from any existing version by replacing one label's multiplicity. Compare two full versions for exact equality without copying their complete maps or trusting fingerprints. Prerequisites: path copying, coordinate compression and structural interning.",
            "Field operations: at most 1500 events. Version 0 is empty. ['set',base,label,count] appends a new version from existing base; label in [-1000000,1000000], count 0..1000000, zero removes it. ['equal',a,b] compares existing versions. Return query booleans in order. Target logarithmic path copying per update and constant-time equality after preprocessing.",
            [
                (
                    {
                        "operations": [
                            ["set", 0, 7, 2],
                            ["set", 0, 8, 2],
                            ["equal", 1, 2],
                            ["set", 1, 8, 2],
                            ["set", 2, 7, 2],
                            ["equal", 3, 4],
                            ["set", 4, 7, 0],
                            ["equal", 5, 2],
                            ["equal", 0, 1],
                        ]
                    },
                    [False, True, True, False],
                ),
                ({"operations": [["equal", 0, 0]]}, [True]),
                (
                    {
                        "operations": [
                            ["set", 0, -1, 2],
                            ["set", 1, -1, 2],
                            ["equal", 1, 2],
                            ["set", 2, -1, 0],
                            ["equal", 0, 3],
                            ["equal", 1, 3],
                        ]
                    },
                    [True, True, False],
                ),
                (
                    {
                        "operations": [
                            ["set", 0, 4, 1],
                            ["set", 1, 5, 1],
                            ["set", 2, 4, 2],
                            ["equal", 1, 2],
                            ["equal", 2, 3],
                            ["equal", 1, 1],
                        ]
                    },
                    [False, False, True],
                ),
                ({"operations": []}, []),
            ],
            [
                "Compress all assignable labels once so versions share one coordinate tree.",
                "Copy only the changed leaf's root path. Intern each node by the exact (level,left_id,right_id) tuple.",
                "One zero sentinel handles empty subtrees. Canonical leaf counts and child IDs prove equal roots mean equal bags, independent of update order.",
            ],
            "O(u log(u+1)+q log(u+1)+q) expected work, constant-time equality",
            "O(q log(u+1)+u+q) canonical nodes, roots and output",
            [
                "An update visits one node per level of a fixed coordinate partition.",
                "Full key equality resolves interning-map collisions, giving exact canonical IDs.",
                "Unchanged branches are shared and each update allocates at most one new node per level.",
            ],
        ),
    ]
)
