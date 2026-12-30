"""Double-ended access, wraparound, dominance and balanced middle boundaries."""

from .authoring import ALGORITHMS, complexity, example, implementation, question, task, unit
from .deque_languages import deque_programs, faulty_deques

SECTIONS = [
    "A deque is a double-ended queue: it inserts and removes at both front and back. Restricting it to back insertion and front removal gives FIFO; restricting both actions to one end gives LIFO. Prerequisites are counted circular queues, stacks and modulo indexing. The extra interface matters when old candidates expire at one end while new candidates dominate at the other, or when work must be restored to the front. This chapter implements four endpoints in a bounded ring before studying algorithmic uses of deques.",
    "A queue’s head normally moves forward only. Prepending requires moving it backward while preserving every existing item’s logical position. With capacity c and live count s, logical item j is at (head+j)%c. A front insertion first moves head to (head+c-1)%c, then writes the new value and increments s. A back insertion writes (head+s)%c before incrementing. Front removal reads head before advancing it; back removal reads (head+s-1)%c before decrementing. These operations never shift the remaining payloads.",
    "The representation invariant is 0<=s<=c, with a valid head whenever c>0. Full and empty checks happen before any index or size change. All c slots are usable because s distinguishes empty from full. Prepending 10, appending 20 and prepending 5 in a three-slot ring produces logical order [5,10,20], even though physical slots wrap. Removing from the back returns 20 and leaves head unchanged. Removing from the front returns 5 and advances head. Each transition must preserve both the order mapping and the count bound.",
    "The program uses an array-backed ring, not a general resizable collection. Python collections.deque is a general double-ended container; this lesson implements the indexing manually to expose the invariant. A linked doubly ended structure needs head and tail plus both neighbor links, while a segmented deque can grow without moving all elements. A circular list is a different representation: its nodes link around a cycle instead of using modulo array positions. Ordinary deque operations do not provide constant-time arbitrary rank access or arbitrary removal by payload.",
    "A fixed ring reserves Theta(c) words and gives constant worst-case endpoint work, but rejects insertion when full. Dynamic resizing can offer amortized constant insertion at the cost of occasional copying; it is not part of this executable contract. Languages disagree about negative remainder. Python computes (-1)%c as a nonnegative index for c>0, while C, C++, C# and Java can retain a negative remainder. Adding c before subtracting one keeps the numerator nonnegative in every version. The input capacity bound also avoids arithmetic overflow in those index expressions.",
    "Deque algorithms often combine two different reasons to remove candidates. In a sliding maximum, the oldest index expires at the front; a newer value at least as large dominates older tails at the back because it lasts longer and cannot produce a smaller maximum. Store indices so expiration is testable even when values repeat. Each index enters once and leaves once, giving linear aggregate work. For a middle queue, two balanced deques keep the middle at their boundary; moving a single boundary item restores their size invariant after each operation.",
    "The faulty starter moves head forward for a front insertion. Capacity one or two can accidentally hide this because the two directions coincide modulo that capacity; use at least three slots to expose it. Do not update head for a rejected full insertion, and do not decrement count before checking an empty removal. Preserve input order through wraparound rather than printing physical storage. In 0-1 BFS, appendleft is reserved for zero-cost relaxations and append for unit-cost relaxations; treating a deque as an ordinary FIFO queue loses the distance-ordering argument.",
    "A work scheduler can prioritize newly urgent work by adding it to the front while preserving FIFO at the back. Offline deck reconstruction reverses a front-to-back rotation using back-to-front movement. Two-dimensional window maxima apply one-dimensional monotonic deques across rows and then columns. Signed-prefix shortest-interval search uses a deque of nondominated prefix boundaries. These are distinct assignments already present in the canonical bank and are shared here rather than copied. The new budget and constrained-subsequence exercises add nonlinear feasibility and equal-score multiplicity, respectively.",
    "Interview contract: stdin starts capacity q, with 1<=capacity<=20 and 0<=q<=200. Then L x prepends and R x appends a signed integer of magnitude<=1000000; each prints OK, or FULL without mutation. F removes/prints the front, B removes/prints the back; either prints EMPTY on underflow. Print one line per command and use every allocated slot. Repair the front insertion’s index direction in any language. Trace an odd capacity, full rejection, alternating endpoints and drain/refill. Explain constant endpoint work separately from tokenized input and output storage.",
]

CASES = [
    ("3 9\nL 10\nR 20\nL 5\nR 30\nB\nF\nL 7\nF\nF\n", "OK\nOK\nOK\nFULL\n20\n5\nOK\n7\n10"),
    ("1 5\nL -2\nR 9\nB\nF\nL 4\n", "OK\nFULL\n-2\nEMPTY\nOK"),
    ("4 8\nR 1\nR 2\nL 0\nB\nL -1\nF\nB\nF\n", "OK\nOK\nOK\n2\nOK\n-1\n1\n0"),
    ("3 3\nF\nB\nF\n", "EMPTY\nEMPTY\nEMPTY"),
    ("3 0\n", ""),
    ("3 6\nL 1\nL 2\nL 3\nB\nB\nB\n", "OK\nOK\nOK\n1\n2\n3"),
]

# Access patterns are genuine subsets of deque operations; no new question IDs.
SHARED = [
    "foundation-linear-service",
    "foundation-linear-interleave",
    "foundation-linear-unique-stream",
    "foundation-linear-elimination",
    "foundation-linear-reverse-prefix",
    "foundation-linear-extrema",
    "foundation-linear-turns",
    "foundation-linear-rectangle-max",
    "foundation-prefix-shortest-threshold",
]


def lesson():
    from ..leetcode.deque_pack import PROBLEMS

    code = deque_programs()
    exercise = task(
        "model",
        "Repair front insertion in a bounded deque",
        SECTIONS[-1],
        CASES,
        SECTIONS[6],
        kind="debug",
        starter=faulty_deques(),
        concepts=["Deque index direction", "Logical item j lives at (head+j) modulo capacity."],
    )
    exercise["reference"] = code
    traces = [
        [
            "Prepend 10, append 20, prepend 5: logical order is [5,10,20] at count three.",
            "Reject 30 without changing order; B returns 20, then F returns 5.",
            "Prepend 7 to [10], then front removals return 7 and 10.",
        ],
        [
            "The single slot accepts L -2 and rejects R 9 as full.",
            "B removes -2; the following F reports EMPTY without changing indices.",
            "The released slot can accept L 4 again.",
        ],
    ]
    quizzes = [
        question(
            "mcq",
            "Which operations define a deque?",
            [
                "Insertion and removal at both ends",
                "Only sorted extraction",
                "Arbitrary rank removal in constant time",
                "Only front removal",
            ],
            0,
            "The deque interface exposes both endpoints but does not promise arbitrary-index operations.",
        ),
        question(
            "debug",
            "Which front insertion formula works across all five languages?",
            [
                "(head+capacity-1)%capacity",
                "(head-1)%capacity without checking language rules",
                "head+1 without modulo",
                "head+size before decrement",
            ],
            0,
            "Adding capacity first keeps the numerator nonnegative when head is zero.",
        ),
        question(
            "predict",
            "For capacity three, R 1,R 2,L 0,B,F, what do the removals print?",
            ["2 then 0", "0 then 2", "1 then 2", "EMPTY twice"],
            0,
            "The live order becomes [0,1,2], so its back is 2 and its front is 0.",
        ),
        question(
            "complexity",
            "Why is a sliding-maximum deque linear over n arrivals?",
            [
                "Each index enters once and leaves at most once",
                "Every while loop has one iteration",
                "Arbitrary deletion is free",
                "All inputs are already sorted",
            ],
            0,
            "Aggregate pushes and removals are bounded by n even if one arrival pops many tails.",
        ),
        question(
            "select-structure",
            "What do two balanced deques expose at their shared boundary?",
            [
                "The sequence middle",
                "Only the globally smallest payload",
                "Every sorted rank simultaneously",
                "A random element",
            ],
            0,
            "Keeping their lengths equal or left one longer places the chosen middle at a known endpoint.",
        ),
    ]
    return unit(
        "chapter-roadmap-deques",
        "roadmap-deques",
        "Deque endpoints, circular indices and candidate dominance",
        "intermediate",
        SECTIONS[0],
        SECTIONS,
        [
            example("Odd-capacity wraparound", CASES[0][0], traces[0], CASES[0][1], SECTIONS[2]),
            example("Single usable slot", CASES[1][0], traces[1], CASES[1][1], SECTIONS[6]),
        ],
        [implementation(lang, source, CASES[0][0], CASES[0][1], SECTIONS[2]) for lang, source in code.items()],
        complexity(
            "q deque commands and c allocated ring slots",
            "Theta(q) command work; O(1) worst-case endpoint operations",
            "Theta(c) ring plus O(1) cursors",
            "Theta(c+q) with retained tokenized input and output; streaming wrappers retain Theta(c) structure state.",
            [
                "An accepted insertion or removal reads/writes at most one payload and updates at most two scalars.",
                "Modulo arithmetic maps logical endpoints directly to slots, without copying live elements.",
                "T(q)=aq+b=Theta(q); the fixed c-slot ring uses Theta(c) storage independently of live count.",
            ],
            "Full rejection and empty removal perform constant checks. Odd capacity detects direction errors that capacities one and two can hide. Resizing and concurrent access are outside this program.",
            "Capacity is positive and at most twenty; payloads and index expressions fit signed 32-bit arithmetic. Text parsing and serialization add work proportional to input/output bytes.",
        ),
        quizzes,
        [exercise],
        simulation={"kind": "trace", "cells": [5, 10, 20], "steps": traces[0] + traces[1]},
        practice=[*SHARED, *[p["id"] for p in PROBLEMS]],
        references=[ALGORITHMS],
    )
