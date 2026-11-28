from .authoring import complexity, example, implementation, task, unit
from .authoring import question as q


def case_analysis():
    sections = [
        "Best-case, worst-case and expected costs are different functions of input size. For a first-match linear search, inputs of the same length can stop at different positions. Asymptotic notation then bounds the chosen function; Big O itself does not mean worst case, and Omega does not mean best case.",
        "A service may need both a latency guarantee and an estimate for its ordinary workload. Worst-case analysis covers every permitted input, while an expectation answers a probability-model question. Keeping those claims separate prevents a favorable example or an unstated distribution from being presented as a universal performance guarantee.",
        "For a nonempty array with the target first, one equality comparison is sufficient. A target at the last position or absent requires n comparisons. If exactly one target exists and its position is uniformly distributed over n locations, the expected comparisons are (1+2+…+n)/n=(n+1)/2.",
        "Use best and worst cases to describe the range of valid behaviors. Use expected analysis only after specifying what is random: the input distribution, the algorithm’s random choices or both. A uniform target-position model does not describe a workload dominated by missing targets, and measurements should state the actual workload.",
        "Worst-case guarantees protect against unfavorable inputs but may be pessimistic for common use. Expectations can guide throughput planning but conceal tails and depend on assumptions. In this search example the expected and worst costs are both Theta(n), yet their exact comparison counts differ substantially at practical sizes.",
        "An ordered array can support logarithmic binary search, while a constructed hash index supports expected lookup under additional hashing assumptions and storage costs. These alternatives change preprocessing, updates and query semantics. Choosing between them requires a workload model rather than simply comparing the fastest best case.",
        "Do not label a successful first-position search as O(1) for all inputs. Do not average only two selected examples and call that an expected bound. Reading the entire array before searching costs linear input time even when the search itself stops after one comparison; report the measured boundary explicitly.",
        "Cache hit/miss paths, early-exit validation and short-circuit predicates all have input-dependent work. A monitoring dashboard can separately track typical response time and high-percentile delays. Asymptotic analysis helps explain scaling, while an actual distribution and measurements are needed for those numerical operational claims.",
        "State the primitive counted operation, the stopping condition and the permitted input set. Give one best and one worst instance of the same size. If proposing an expected count, name the random variable and distribution, write the weighted sum, and explain whether parsing, preprocessing and output are included.",
    ]
    code = """import sys
v=list(map(int,sys.stdin.read().split())); n,target=v[:2]; a=v[2:2+n]
answer=-1; comparisons=0
for i,value in enumerate(a):
    comparisons+=1
    if value==target:
        answer=i; break
print(answer,comparisons)
"""
    cases = [
        ("4 7\n7 2 3 4\n", "0 1"),
        ("4 7\n1 2 3 7\n", "3 4"),
        ("3 8\n1 2 3\n", "-1 3"),
        ("0 9\n", "-1 0"),
        ("4 2\n1 2 2 2\n", "1 2"),
    ]
    return unit(
        "complexity-cases",
        "big-o",
        "Best, worst and expected case analysis",
        "intermediate",
        sections[0],
        sections,
        [
            example(
                "Same size, different stopping point",
                cases[0][0],
                [
                    "The target is at index zero in a four-element array.",
                    "The first equality succeeds, so no later search comparisons occur.",
                    "Report index zero and one comparison; the displayed parser still read all four values.",
                ],
                cases[0][1],
                sections[6],
            ),
            example(
                "A missing target",
                cases[2][0],
                [
                    "The target 8 differs from each of the three supplied values.",
                    "All three equality comparisons fail before the loop ends.",
                    "Report the missing sentinel −1 and exactly three comparisons.",
                ],
                cases[2][1],
                sections[2],
            ),
        ],
        [implementation("python", code, cases[0][0], cases[0][1], sections[2])],
        complexity(
            "n is the number of stored fixed-width array elements; equality comparisons are counted separately from parsing.",
            "Search best Theta(1), worst Theta(n), expected Theta(n) under the stated uniform-hit model",
            "Theta(1) search state",
            "Theta(n) including parsed input.",
            [
                "The search stops after position k+1 comparisons for a first match at zero-based index k.",
                "The maximum valid comparison count is n, reached by a missing target or a match at the final position.",
                "Under a uniform unique-hit model, sum k for k=1..n and divide by n, giving (n+1)/2.",
            ],
            sections[4],
            sections[3],
        ),
        [
            q(
                "predict",
                "How many comparisons does first-match search make for [4,4,4] and target 4?",
                ["One", "Three", "Zero"],
                0,
                "The first comparison succeeds and the first-match contract stops immediately.",
            ),
            q(
                "complexity",
                "Under a uniform unique-hit position in n=5 elements, what is the expected comparison count?",
                ["3", "5", "1"],
                0,
                "Average the equally likely costs 1,2,3,4,5: their sum 15 divided by five is three.",
            ),
            q(
                "debug",
                "Why is a whole-program best-case claim of constant time wrong for the displayed buffered parser?",
                [
                    "It reads and stores all n values before the search begins",
                    "Integer equality is always linear",
                    "The target has no representation",
                ],
                0,
                "The search may stop early while the parser has already performed length-dependent input work.",
            ),
            q(
                "assessment",
                "Which probability model justifies the expected (n+1)/2 comparison count?",
                [
                    "Exactly one hit whose position is uniform",
                    "Every possible input always has a final-position hit",
                    "Every query is absent",
                ],
                0,
                "The expectation averages first-hit costs under the explicitly uniform unique-hit distribution.",
            ),
            q(
                "explain",
                "Does Big O specify that the analyzed function must be a worst-case cost?",
                [
                    "No; it bounds whichever cost function has been defined",
                    "Yes; it always means the worst input",
                    "No; it always means the best input",
                ],
                0,
                "Notation and input-case selection are separate: define best, worst or expected cost first, then state a bound.",
            ),
        ],
        [
            task(
                "first-match-count",
                "Instrument a search without changing its stopping rule",
                "Read n and target followed by n integers, with 0≤n≤10000 and all values bounded by one million in magnitude. Return the index of the first match, or -1 if missing, followed by the number of equality comparisons actually performed by a left-to-right early-exit search. Do not count the parser as search comparisons.",
                cases,
                sections[6],
            )
        ],
        simulation={"kind": "loop-count", "variant": "linear"},
    )


def exponential_growth():
    sections = [
        "A length-n binary decision vector has 2^n possible assignments because each independent position has two choices. An ordering of n distinct objects has n! possibilities because the first position has n choices, the second n−1, and so on. These are search-space sizes; the work to generate or evaluate each candidate must also be counted.",
        "Combinatorial enumeration can become infeasible even when the input description is short. A subset solver that tries every assignment doubles its candidate count when one item is added. A permutation solver multiplies its leaves by n+1 when another distinct object is introduced. Recognizing this structure guides whether pruning or a different formulation is necessary.",
        "Enumerate subsets by integer masks 0 through 2^n−1. If every candidate scans all n bit positions to reconstruct its selected elements, the algorithm performs n×2^n bit tests, with constant-width masks under this fixture’s small n bound. A permutation recursion chooses one unused item per level, producing n! leaves and depth n.",
        "Use exhaustive enumeration when n is small, exact results are needed, or a tiny reference solver can validate an optimized algorithm. Do not extend the same approach to large n without a resource argument. Constraints such as n≤12 can make a teaching program reasonable; they do not change the algorithm’s asymptotic growth class.",
        "Enumeration is transparent and can provide a useful correctness baseline, but output size alone can impose a large lower bound. Materializing every length-n assignment needs storage proportional to n×2^n; streaming one candidate at a time needs far less auxiliary memory. Time and peak memory depend on what is retained between candidates.",
        "Dynamic programming can merge repeated states, branch-and-bound can prune provably unhelpful regions, and meet-in-the-middle can split some exponential searches into smaller halves. These approaches require problem structure; they do not universally remove combinatorial difficulty. A polynomial approximation may answer a different, explicitly relaxed contract.",
        "Do not drop a factor n from n×2^n when claiming a tight bound for a full per-candidate scan. Do not confuse a compact bitmask with the list of all subsets. Factorial and exponential counts are both fast-growing but different; for sufficiently large n, n! outgrows every fixed-base exponential.",
        "Constraint puzzles, small scheduling instances and exact combinatorial testing use enumeration. An optimized array routine can be checked against a tiny exhaustive oracle before being scaled. Runtime budgets should be estimated from candidate count times candidate-evaluation cost, rather than from the number of source-code loops alone.",
        "Identify the independent choices or shrinking branching factors, then derive the leaf count with a product. Explain evaluation cost per leaf, pruning assumptions and maximum active depth. If a question requests all results, distinguish unavoidable output-size work from avoidable recomputation or retained buffers.",
    ]
    code = """n=int(input())
candidates=0; bit_tests=0
for mask in range(1<<n):
    candidates+=1
    for bit in range(n):
        selected=bool(mask & (1<<bit))
        bit_tests+=1
print(candidates,bit_tests)
"""
    cases = [("0\n", "1 0"), ("3\n", "8 24"), ("1\n", "2 2"), ("5\n", "32 160"), ("10\n", "1024 10240")]
    return unit(
        "complexity-combinatorial-growth",
        "big-o",
        "Exponential and factorial search spaces",
        "advanced",
        sections[0],
        sections,
        [
            example(
                "Three binary choices",
                "n=3",
                [
                    "Choose independently whether to include each of three items.",
                    "There are 2×2×2=8 complete masks, including the empty subset.",
                    "Inspecting all three bit positions for each mask performs 3×8=24 tests.",
                ],
                "8 candidates; 24 bit tests",
                sections[2],
            ),
            example(
                "Four distinct items in order",
                "n=4",
                [
                    "The first position has four choices.",
                    "After one item is used, later positions have three, two and one choices.",
                    "Multiply 4×3×2×1 to obtain 24 permutations; retaining a depth-first path takes four slots.",
                ],
                "24 permutation leaves",
                sections[4],
            ),
        ],
        [implementation("python", code, cases[1][0], cases[1][1], sections[2])],
        complexity(
            "n is the number of binary decisions; the executable fixture restricts n to 0..12 so masks fit a bounded machine-word model.",
            "Theta(n×2^n) bit tests for n≥1",
            "Theta(1) scalar state in this non-materializing enumeration",
            "No candidate list is retained; only input and scalar counters.",
            [
                "Independent binary decisions produce exactly 2^n candidates.",
                "The inner loop checks all n bit positions for every candidate.",
                "Multiplying yields n×2^n tests; emitting full assignment vectors would also require proportional output work.",
            ],
            sections[4],
            sections[3],
        ),
        [
            q(
                "predict",
                "How many subsets does a four-element set have, including the empty subset?",
                ["16", "24", "8"],
                0,
                "Each of four distinct elements has an independent included/excluded choice, giving 2^4=16 subsets.",
            ),
            q(
                "complexity",
                "A full n-position scan for each binary assignment has what tight work bound?",
                ["Theta(n×2^n)", "Theta(2^n/n)", "Theta(n²)"],
                0,
                "There are 2^n candidates and n inspected positions per candidate; both factors are part of the count.",
            ),
            q(
                "debug",
                "Why does a depth-first enumeration need less memory than storing all generated candidates?",
                [
                    "It can discard a candidate after processing it",
                    "It never visits a leaf",
                    "Its output automatically proves polynomial time",
                ],
                0,
                "Peak live working state can be a path or a few scalars even while total emitted or evaluated work is exponential.",
            ),
            q(
                "assessment",
                "How many orderings exist for five distinct objects?",
                ["120", "32", "25"],
                0,
                "The shrinking choices multiply to 5×4×3×2×1=120, unlike the independent binary subset decisions.",
            ),
            q(
                "explain",
                "When can pruning safely skip part of an exact search?",
                [
                    "When a justified condition proves the skipped branch cannot affect the required answer",
                    "Whenever a branch is slow",
                    "Whenever a small random sample looks good",
                ],
                0,
                "Correct pruning preserves the output contract through a bound or invariant; convenience or a few samples do not provide that proof.",
            ),
        ],
        [
            task(
                "enumerate-bit-tests",
                "Count the enumeration you actually perform",
                "Read 0≤n≤12. Enumerate every binary mask from 0 through 2^n−1, and for each mask inspect all n bit positions. Print the candidate count and total bit-test count. Include the empty assignment when n=0. Keep candidate count separate from the amount of work per candidate.",
                cases,
                sections[6],
            )
        ],
        simulation={"kind": "growth"},
    )


def extension_lessons():
    return [case_analysis(), exponential_growth()]
