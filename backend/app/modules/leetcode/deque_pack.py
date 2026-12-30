"""Missing deque challenges; existing FIFO/window questions retain one identity."""

from . import deque_programs as f
from .foundation_pack import make

TOPIC = "roadmap-deques"
PROBLEMS = [
    make(
        "deque-middle",
        "Support both ends and the left middle",
        "Medium",
        f.middle_queue,
        "Implement front, back and middle insertion/removal in constant amortized time using two balanced deques. Repeatedly converting to a list to access the middle violates the intended bound. Keep left at the same length as right or one longer.",
        'operations<=200: ["front",value], ["back",value], ["middle",value], ["pop-front"], ["pop-back"], ["pop-middle"]. Values are signed integers. Insert middle BEFORE index floor(n/2). Pop middle removes index floor((n-1)/2). Empty removal returns null. Return {removed:[values/null],remaining:[values in order]}.',
        [
            (
                {"operations": [["back", 1], ["back", 2], ["middle", 9], ["pop-middle"]]},
                {"removed": [9], "remaining": [1, 2]},
            ),
            ({"operations": [["pop-front"], ["middle", 7], ["pop-back"]]}, {"removed": [None, 7], "remaining": []}),
            (
                {"operations": [["back", 1], ["back", 2], ["back", 3], ["middle", 8]]},
                {"removed": [], "remaining": [1, 8, 2, 3]},
            ),
            (
                {"operations": [["front", 1], ["front", 2], ["pop-middle"], ["pop-front"]]},
                {"removed": [2, 1], "remaining": []},
            ),
            ({"operations": []}, {"removed": [], "remaining": []}),
        ],
        [
            "The boundary between two deques represents the middle.",
            "Use left length = ceil(n/2), right length = floor(n/2).",
            "Move at most one boundary element after each command; before a middle insertion on odd n, move the old left tail to the right.",
        ],
        "O(e) total commands and final serialization",
        "O(e) live state and output",
        [
            "Each endpoint operation changes one deque length by one.",
            "Restoring the size invariant transfers at most one element across the boundary.",
            "The final traversal and all retained removals total O(e).",
        ],
        primary=TOPIC,
    ),
    make(
        "deque-reveal",
        "Arrange a deck for sorted alternating reveals",
        "Medium",
        f.reveal_deck,
        "Arrange distinct cards so repeatedly revealing the front card, then moving the next front card to the back if any remain, reveals cards in increasing order. Construct the original deck by undoing these steps rather than searching permutations.",
        "cards is an array of 0..200 distinct integers in [-1000000,1000000]. Return the required starting deck from front to back.",
        [
            ({"cards": [1, 2, 3, 4]}, [1, 3, 2, 4]),
            ({"cards": []}, []),
            ({"cards": [7]}, [7]),
            ({"cards": [3, 1, 2]}, [1, 3, 2]),
            ({"cards": [-1, 5]}, [-1, 5]),
        ],
        [
            "Process the desired reveal order backward.",
            "Undo front-to-back rotation by moving the last card to the front.",
            "Prepend the next largest unprocessed revealed card after undoing that rotation.",
        ],
        "O(n log(n+1)) sorting plus O(n) deque operations",
        "O(n) sorted copy and deck",
        [
            "Sorting fixes the only desired reveal order.",
            "Each reverse step does at most one rotation-by-one and one prepend.",
            "No permutation enumeration or repeated arbitrary-rank deletion is needed.",
        ],
        primary=TOPIC,
    ),
    make(
        "deque-end-score",
        "Choose exactly k endpoint cards for maximum score",
        "Medium",
        f.end_score,
        "Remove exactly count cards from either end of a sequence and maximize their sum. Negative cards remain part of the score, so stopping early is not allowed. Order of removal does not matter once the counts chosen from each end are fixed.",
        "values has 0..200 integers in [-1000000,1000000]; count is 0..len(values). Return the maximum score achievable by exactly count end removals.",
        [
            ({"values": [1, 2, 3, 4, 5], "count": 2}, 9),
            ({"values": [-3, -8, -2], "count": 2}, -5),
            ({"values": [], "count": 0}, 0),
            ({"values": [4, 100, 3], "count": 2}, 104),
            ({"values": [2, -1, 3], "count": 3}, 4),
        ],
        [
            "Any legal result takes a prefix and a suffix totaling count.",
            "Start with all count picks from the left.",
            "Exchange one left pick for one right pick at each step, tracking the best total.",
        ],
        "O(count+1) score work; JSON input parsing O(n)",
        "O(1) score state beyond input",
        [
            "There are count+1 possible left/right allocations.",
            "The first sum costs O(count); every next allocation changes two terms.",
            "No binary game tree or mutable sequence copy is required.",
        ],
        primary=TOPIC,
    ),
    make(
        "deque-robot-budget",
        "Fit the longest robot window under a nonlinear budget",
        "Hard",
        f.robot_budget,
        "A consecutive group costs max(chargeTimes) + length*sum(runningCosts). Find the greatest affordable length. Nonnegative costs make shrinking a window safe, while a monotonic deque maintains its maximum charge. Prerequisites: two-pointer feasibility, dominance and an amortized proof under a nonlinear cost.",
        "charge and running have equal length 0..200, entries 0..1000000; budget is 0..1000000000000. Return the largest length of an affordable contiguous interval; an empty selection is always allowed and returns zero.",
        [
            ({"charge": [3, 6, 1, 3, 4], "running": [2, 1, 3, 4, 5], "budget": 25}, 3),
            ({"charge": [], "running": [], "budget": 0}, 0),
            ({"charge": [9, 9], "running": [1, 1], "budget": 8}, 0),
            ({"charge": [0, 0, 0], "running": [0, 0, 0], "budget": 0}, 3),
            ({"charge": [2, 3], "running": [1, 2], "budget": 8}, 1),
        ],
        [
            "Maintain a running sum and decreasing deque of charge indices.",
            "If cost exceeds the budget, remove left endpoints until affordable.",
            "Nonnegative costs ensure any interval discarded by that shrink cannot be rescued by a later extension.",
        ],
        "O(n) amortized",
        "O(n) worst-case candidate deque",
        [
            "Right and left indices each advance at most n times.",
            "Every charge index enters and leaves the deque at most once.",
            "Constant-time sum and maximum queries avoid rescanning candidate windows.",
        ],
        primary=TOPIC,
    ),
    make(
        "deque-constrained-count",
        "Count maximum-sum subsequences with bounded index gaps",
        "Hard",
        f.constrained_best,
        "Choose a nonempty subsequence whose consecutive chosen indices differ by at most gap. Return the maximum sum and the number of index-distinct subsequences attaining it. Equal best DP values and zero-sum starts create independent choices that a plain maximum deque would lose. Prerequisites: constrained-subsequence DP, monotonic candidate groups and multiplicity accounting.",
        "values has 1..200 integers in [-1000000,1000000]; gap is 1..200. Return {sum:integer,count:integer modulo 1000000007}. A one-element subsequence is always legal. Different index sets count separately even when values are equal.",
        [
            ({"values": [0, 0, 0], "gap": 1}, {"sum": 0, "count": 6}),
            ({"values": [1, -1, 1], "gap": 2}, {"sum": 2, "count": 1}),
            ({"values": [-2, -2], "gap": 2}, {"sum": -2, "count": 2}),
            ({"values": [2, 0, 2], "gap": 2}, {"sum": 4, "count": 2}),
            ({"values": [5], "gap": 1}, {"sum": 5, "count": 1}),
        ],
        [
            "For an ending index i, extend the best nonnegative DP score in [i-gap,i).",
            "When that score is zero, count both a fresh singleton and every zero-score predecessor.",
            "Group equal candidate scores with expiry indices and a running count sum; pop only strictly worse scores.",
        ],
        "O(n) amortized bounded-word modular operations",
        "O(n) candidate groups and expiry entries",
        [
            "Every ending index creates at most one live candidate entry.",
            "A candidate expires once or is discarded once when a later higher score dominates it.",
            "Equal-score multiplicities are aggregated and subtracted on expiry; final optimum counts are summed over distinct ending indices.",
        ],
        primary=TOPIC,
    ),
]
