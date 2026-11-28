"""Recursive problems complement the shared interpreter/structural hard tasks."""

from . import recursion_programs as f
from .foundation_pack import make as base_make


def make(*args, **kwargs):
    return base_make(*args, primary="recursion", **kwargs)


PROBLEMS = [
    make(
        "recursion-call-frames",
        "Reconstruct call entry and return order",
        "Easy",
        f.call_frame_trace,
        "Produce the exact trace of a recursive suffix computation. visit(i) first records enter i; at i==n its result is zero, otherwise it calls visit(i+1) once and adds values[i]. It then records return i result. The entry sequence and return sequence have different orders. Write a program that reconstructs both, rather than returning only the final sum.",
        "Field values: at most 100 integers with absolute value<=1000000. Return {result,trace}; enter records are ['enter',index] and returns ['return',index,result]. Include the base call at index n. The result is visit(0).",
        [
            (
                {"values": [2, 3]},
                {
                    "result": 5,
                    "trace": [
                        ["enter", 0],
                        ["enter", 1],
                        ["enter", 2],
                        ["return", 2, 0],
                        ["return", 1, 3],
                        ["return", 0, 5],
                    ],
                },
            ),
            ({"values": []}, {"result": 0, "trace": [["enter", 0], ["return", 0, 0]]}),
            (
                {"values": [-4]},
                {"result": -4, "trace": [["enter", 0], ["enter", 1], ["return", 1, 0], ["return", 0, -4]]},
            ),
            ({"values": [0]}, {"result": 0, "trace": [["enter", 0], ["enter", 1], ["return", 1, 0], ["return", 0, 0]]}),
        ],
        [
            "A caller’s return event occurs only after its child returns.",
            "The base call also has an entry and return event.",
            "Maintain one frame per index, record descent before the child call and the computed suffix result while unwinding.",
        ],
        "Theta(n) calls and trace entries",
        "Theta(n) stack and trace output",
        [
            "There are n+1 calls and exactly 2(n+1) trace records.",
            "Every nonbase frame performs one addition after the child returns.",
            "The maximum live call chain includes all n+1 frames, even though each frame stores only constant local state.",
        ],
    ),
    make(
        "recursion-split-depths",
        "Trace balanced subdivision depths",
        "Easy",
        f.balanced_leaf_depths,
        "Recursively divide a segment of positive integer length into floor(length/2) and the remaining length until every leaf has length one. Return leaf depths in left-to-right order. Depth counts edges from the root, so an initial segment of length one has a leaf at depth zero. Uneven splits can produce different leaf depths.",
        "Field size: integer 1..512. Return exactly size leaf depths. Always recurse into the floor half first, and the ceil half second.",
        [
            ({"size": 5}, [2, 2, 2, 3, 3]),
            ({"size": 1}, [0]),
            ({"size": 2}, [1, 1]),
            ({"size": 3}, [1, 2, 2]),
            ({"size": 4}, [2, 2, 2, 2]),
        ],
        [
            "Carry the depth as a recursive argument.",
            "A length-one segment emits a depth and makes no children.",
            "For a larger length, recurse on floor half and the remainder with depth+1, preserving left-to-right order.",
        ],
        "Theta(n) tree visits for n leaves",
        "Theta(n) output and O(log n) active stack",
        [
            "Every internal node has two children, so n leaves imply 2n-1 total nodes.",
            "Constant work per node gives linear total work, despite logarithmic height.",
            "Only one root-to-leaf chain is live at a time; emitted leaf depths require linear output storage.",
        ],
    ),
    make(
        "recursion-nested-depth",
        "Measure recursive container depth",
        "Easy",
        f.nested_depth,
        "Find the maximum nesting depth of a value containing integers and lists. An integer has depth zero. A list has depth one plus the maximum depth of its children, with maximum zero for an empty child set. Therefore an empty list still contributes one level. A wide flat list and a deeply nested single item have different depth despite similar element counts.",
        "Field value is an integer or recursively nested list, at most 1000 total nodes and list depth<=100. Integers have magnitude<=1000000; Boolean values and other JSON types are excluded. Return one nonnegative depth.",
        [
            ({"value": [1, [2, []]]}, 3),
            ({"value": []}, 1),
            ({"value": 7}, 0),
            ({"value": [[[]]]}, 3),
            ({"value": [1, 2, 3]}, 1),
        ],
        [
            "Use the type of the current node to decide its base case.",
            "For a list, recursively inspect all children and retain their maximum.",
            "Add the current list’s one level, including for an empty list.",
        ],
        "Theta(N) for N visited integer/list nodes",
        "O(d) recursive stack for nesting depth d",
        [
            "Every tree node is visited once, regardless of whether it raises the maximum depth.",
            "The maximum operation streams over child results without retaining all results.",
            "Auxiliary space follows the deepest live recursion chain, not the total tree width.",
        ],
    ),
    make(
        "recursion-hanoi",
        "Generate a legal three-peg transfer",
        "Easy",
        f.hanoi_moves,
        "Generate the canonical recursive solution moving n ordered disks from peg A to peg C using B. A legal move transfers one exposed disk and never puts a larger disk on a smaller one. Follow the recursive decomposition: move n-1 to the spare peg, move the largest to the target, then move n-1 from spare to target.",
        "Field disks: integer 0..8. Return ordered [source,target] peg pairs using A,B,C. Use the stated canonical recursion, not an arbitrary different legal sequence. Zero disks returns an empty move list.",
        [
            ({"disks": 2}, [["A", "B"], ["A", "C"], ["B", "C"]]),
            ({"disks": 0}, []),
            ({"disks": 1}, [["A", "C"]]),
            ({"disks": 3}, [["A", "C"], ["A", "B"], ["C", "B"], ["A", "C"], ["B", "A"], ["B", "C"], ["A", "C"]]),
        ],
        [
            "The zero-disk call emits nothing.",
            "The spare and target roles change between the two recursive calls.",
            "Use transfer(n-1,source,spare,target), emit source->target, then transfer(n-1,spare,target,source).",
        ],
        "Theta(2^n) move generation",
        "Theta(2^n) move output plus O(n) stack",
        [
            "The move recurrence is M(n)=2M(n-1)+1 with M(0)=0.",
            "Adding one to both sides yields M(n)+1=2^n, hence 2^n-1 emitted moves.",
            "The active recursive chain has depth n+1; retaining every move dominates total output storage.",
        ],
    ),
    make(
        "recursion-obstacle-paths",
        "Memoize paths around blocked cells",
        "Medium",
        f.obstacle_paths,
        "Count routes from the top-left to the bottom-right of a rectangular grid using only right or down moves. Blocked cells cannot be visited, including either endpoint. A naive recursive tree repeats the same suffix subproblem through many prefixes; memoize results by cell rather than by the whole path taken to reach it.",
        "Field grid: 1..30 rows and 1..30 columns of 0 (open) or 1 (blocked), rectangular. Return the exact number of right/down paths. An open one-cell grid has one empty-move path; a blocked one has zero.",
        [
            ({"grid": [[0, 0], [0, 0]]}, 2),
            ({"grid": [[0, 1], [0, 0]]}, 1),
            ({"grid": [[1]]}, 0),
            ({"grid": [[0]]}, 1),
            ({"grid": [[0, 0, 0], [0, 1, 0], [0, 0, 0]]}, 2),
        ],
        [
            "The answer from a cell depends only on its coordinates and the fixed obstacle grid.",
            "A blocked/out-of-bounds state returns zero; an open destination returns one.",
            "Cache count(r,c)=count(r+1,c)+count(r,c+1) so each grid position is completed at most once.",
        ],
        "O(rc) memoized subproblems",
        "O(rc) memo and O(r+c) recursive depth",
        [
            "There are rc in-grid states plus boundary states, each with two transitions.",
            "Memoization replaces an exponential path-prefix tree with a bounded state graph.",
            "A live call path increases row or column at each step, so its depth is O(r+c), while cached results require O(rc) entries.",
        ],
    ),
    make(
        "recursion-unique-subsets",
        "Backtrack unique multiset subsets",
        "Medium",
        f.unique_subsets,
        "Enumerate every distinct subset of a sequence that may contain duplicate values. Each input occurrence may be selected at most once, but equal-valued selections must not create duplicate output subsets. Sort values within each subset and return subsets in lexicographic order, placing a prefix before its extensions. Do not deduplicate only after producing an unnecessarily large duplicate search output.",
        "Field values: at most 10 integers in [-20,20]. Return an array of unique nondecreasing subset arrays, lexicographically ordered. The empty subset is always included, so empty input returns [[]].",
        [
            ({"values": [2, 1, 2]}, [[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]),
            ({"values": []}, [[]]),
            ({"values": [-1, -1]}, [[], [-1], [-1, -1]]),
            ({"values": [0, 0]}, [[], [0], [0, 0]]),
            ({"values": [1, 2]}, [[], [1], [1, 2], [2]]),
        ],
        [
            "Sort the input to make equal alternatives adjacent.",
            "At a given recursion depth, skip a value equal to the immediately preceding candidate, but allow it at a deeper selection level.",
            "Append a snapshot of the current choice list, recurse after each choice, and undo the choice before trying the next one.",
        ],
        "O(n log n+n*2^n) worst case including output copying",
        "O(n*2^n) worst-case output plus O(n) path/stack",
        [
            "Sorting costs O(n log n). Without duplicates there are 2^n subsets.",
            "Copying each chosen path costs its length, so output work can total Theta(n*2^n).",
            "Duplicate pruning reduces actual branches; mutable path snapshots are essential so later undo does not alter saved outputs.",
        ],
    ),
    make(
        "recursion-parentheses",
        "Generate balanced parentheses by prefix invariants",
        "Medium",
        f.balanced_parentheses,
        "Generate all balanced strings containing n pairs of parentheses. A valid prefix never contains more closing than opening parentheses. Use that invariant to prune impossible choices during generation rather than enumerating all 2^(2n) binary strings and validating afterward. Return every answer in lexicographic order, with '(' before ')'.",
        "Field pairs: integer 0..7. Return the ordered array of balanced strings. Zero pairs has one valid empty string, so return [''], not an empty answer array.",
        [
            ({"pairs": 2}, ["(())", "()()"]),
            ({"pairs": 0}, [""]),
            ({"pairs": 1}, ["()"]),
            ({"pairs": 3}, ["((()))", "(()())", "(())()", "()(())", "()()()"]),
            (
                {"pairs": 4},
                [
                    "(((())))",
                    "((()()))",
                    "((())())",
                    "((()))()",
                    "(()(()))",
                    "(()()())",
                    "(()())()",
                    "(())(())",
                    "(())()()",
                    "()((()))",
                    "()(()())",
                    "()(())()",
                    "()()(())",
                    "()()()()",
                ],
            ),
        ],
        [
            "Track how many opens and closes have already been used.",
            "Add '(' only while opens<n, and ')' only while closes<opens.",
            "Try the opening branch first and snapshot a length-2n prefix only when all closes have been placed.",
        ],
        "O(n*C_n) output-sensitive work, C_n the nth Catalan number",
        "Theta(n*C_n) stored output and O(n) live prefix/stack",
        [
            "There are C_n valid complete strings, each containing 2n characters.",
            "Prefix pruning visits only extendable balanced prefixes rather than all binary strings.",
            "Writing the required outputs already costs Theta(n*C_n); the single live search path has length at most 2n.",
        ],
    ),
]
