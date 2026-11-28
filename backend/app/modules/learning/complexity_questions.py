"""Lesson-specific reasoning questions, independent of presentation templates."""

from .authoring import question as q


def questions(identity):
    bank = {
        "complexity-logarithms": [
            (
                "predict",
                "How often does while n>1: n//=2 iterate for n=9?",
                ["3", "4", "9"],
                "The states are 9→4→2→1, so exactly three integer halvings occur.",
            ),
            (
                "debug",
                "For inclusive bounds lo=4, hi=5, why can lo=mid fail to terminate?",
                [
                    "mid can equal lo, leaving the interval unchanged",
                    "Integer division always rounds upward",
                    "The interval has no candidates",
                ],
                "With mid=(lo+hi)//2 the midpoint is four; assigning lo=mid repeats the same interval.",
            ),
            (
                "complexity",
                "A logarithmic number of comparisons on a linked list implies what total search bound?",
                [
                    "The midpoint traversal cost must also be analyzed",
                    "Guaranteed logarithmic total time",
                    "Guaranteed constant auxiliary memory and time",
                ],
                "Finding successive midpoints through pointer traversal can dominate the comparison count.",
            ),
            (
                "assessment",
                "Why is binary search on an arbitrary unsorted array unsound?",
                [
                    "A comparison cannot justify discarding a whole side",
                    "There is no legal midpoint index",
                    "The array must contain powers of two",
                ],
                "Search needs ordering or another monotone predicate that makes interval elimination correct.",
            ),
            (
                "explain",
                "Why do logarithm bases not change the asymptotic class for fixed bases greater than one?",
                [
                    "Changing the base multiplies by a constant",
                    "Every logarithm has the same exact integer value",
                    "The base is an input-dependent variable",
                ],
                "The change-of-base identity gives log_b n=log_c n/log_c b with a fixed denominator.",
            ),
        ],
        "complexity-recursive-space": [
            (
                "predict",
                "A depth-first binary recursion tree has height h. How many frames can be active on one call path?",
                [
                    "O(h), before counting retained allocations",
                    "All tree nodes simultaneously",
                    "One frame regardless of h",
                ],
                "Ordinary depth-first recursion retains an ancestor path while exploring one subtree at a time.",
            ),
            (
                "debug",
                "Why can a recursive half-size algorithm still need linear auxiliary memory?",
                [
                    "Active calls may retain copied slices or buffers",
                    "Every half-size algorithm has n stack frames",
                    "Recursion eliminates input storage",
                ],
                "Peak memory includes retained allocations as well as the logarithmic chain of frame headers.",
            ),
            (
                "complexity",
                "An iterative scan over an already stored n-element array uses one accumulator. Its auxiliary space is what?",
                [
                    "O(1); total input storage remains O(n)",
                    "O(n) auxiliary because the input exists",
                    "O(log n) because of the loop",
                ],
                "Auxiliary space counts extra working state; total space also includes the representation of the input.",
            ),
            (
                "assessment",
                "Can a Python tail-recursive function assume constant stack space?",
                [
                    "No; tail-call elimination is not guaranteed",
                    "Yes; every return removes all callers",
                    "Only if the function is named factorial",
                ],
                "A source-level tail call does not establish a runtime tail-call optimization guarantee.",
            ),
            (
                "explain",
                "What separate drawings help distinguish recursive time from stack memory?",
                [
                    "The full call tree and the maximum live ancestor path",
                    "Only the root input value",
                    "The output array and its sorted copy",
                ],
                "Total work aggregates across the full call tree, while ordinary stack depth follows the longest active path.",
            ),
        ],
        "complexity-recursion-trees": [
            (
                "predict",
                "In T(n)=2T(n/2)+n, what is the combined nonrecursive cost at internal level i?",
                ["n", "n×2^i", "n/2^i"],
                "There are 2^i nodes, each costing n/2^i; multiplying those quantities gives n.",
            ),
            (
                "complexity",
                "With unit base cases and n=8, what exact cost follows from this recurrence?",
                ["32", "24", "64"],
                "Three internal levels each cost eight, and the eight leaves each contribute one: 24+8=32.",
            ),
            (
                "debug",
                "Why is multiplying n work by n leaves incorrect for the internal work here?",
                [
                    "It assigns a full root-sized cost to every leaf",
                    "Leaves have no base cost",
                    "The tree has only one level",
                ],
                "Subproblem sizes shrink; internal work must be aggregated using each node’s own size, not the root size.",
            ),
            (
                "assessment",
                "Which change invalidates treating the call tree as disjoint subproblems without further analysis?",
                [
                    "Memoization collapses repeated states",
                    "The input length is a power of two",
                    "The unit base case remains one",
                ],
                "When multiple paths reuse a cached subproblem, a tree expansion overcounts the work actually evaluated.",
            ),
            (
                "explain",
                "Why are there log₂n internal levels for power-of-two n?",
                [
                    "Each descent halves the subproblem until its size is one",
                    "Each descent removes one element",
                    "Every binary tree has logarithmic height",
                ],
                "After h descents the size is n/2^h; reaching one gives h=log₂n.",
            ),
        ],
        "complexity-master-theorem": [
            (
                "predict",
                "For T(n)=3T(n/2)+n, what is the critical exponent log_b a?",
                ["log₂3, approximately 1.585", "log₃2, approximately 0.631", "3/2 exactly"],
                "The recurrence creates a=3 children with shrink factor b=2, so the comparison function is n^(log₂3).",
            ),
            (
                "complexity",
                "Which simple Master theorem case applies to 3T(n/2)+n?",
                [
                    "Leaf-dominant: n is polynomially smaller than n^(log₂3)",
                    "Equal-order: n equals n^(log₂3)",
                    "Root-dominant: n is polynomially larger",
                ],
                "The exponent gap log₂3−1 is positive, so the nonrecursive linear work is polynomially smaller.",
            ),
            (
                "debug",
                "Why is T(n)=T(n−1)+n outside the standard Master theorem form?",
                ["The shrink factor is not a fixed b>1", "It has a base case", "Its combining term is positive"],
                "The theorem assumes fixed-ratio subproblems n/b; decrementing the size by one violates that hypothesis.",
            ),
            (
                "assessment",
                "Which condition accompanies the root-dominant polynomial-gap case?",
                ["a f(n/b)≤c f(n) eventually for some c<1", "a must always equal b", "f must be constant"],
                "The regularity condition ensures lower-level combining costs shrink sufficiently relative to the root cost.",
            ),
            (
                "explain",
                "Does a solved time recurrence determine auxiliary space automatically?",
                [
                    "No; depth and retained buffers need separate analysis",
                    "Yes; space always equals time",
                    "Yes; space is always the logarithm of time",
                ],
                "Two implementations can have the same work recurrence while retaining different arrays, caches or call-frame data.",
            ),
        ],
        "complexity-substitution": [
            (
                "predict",
                "For T(0)=0 and T(n)=T(n−1)+n, what is T(4)?",
                ["10", "16", "8"],
                "Expanding gives 1+2+3+4=10; the exact triangular sum is n(n+1)/2.",
            ),
            (
                "explain",
                "What inductive hypothesis proves the exact triangular formula?",
                ["T(n−1)=(n−1)n/2", "T(n−1)=n² for every n", "T(n)=1 by definition"],
                "Substituting the smaller exact expression and adding n yields n(n+1)/2, with the base case checked separately.",
            ),
            (
                "complexity",
                "Why is an outer loop i=1..n with an inner loop of i steps quadratic?",
                [
                    "Its work sums to n(n+1)/2",
                    "Every nested loop is necessarily quadratic",
                    "The inner loop is constant time",
                ],
                "The sum of changing inner bounds has a quadratic dominant term; indentation alone would not justify it.",
            ),
            (
                "debug",
                "Why can an upper-bound induction fail with an unstrengthened guess?",
                [
                    "The algebra may leave a positive lower-order term uncovered",
                    "Induction cannot prove asymptotic bounds",
                    "Constants are forbidden in upper bounds",
                ],
                "A strengthened hypothesis or adjusted constants can absorb leftover terms; the algebra must close, not merely resemble the answer.",
            ),
            (
                "assessment",
                "What two obligations complete a substitution proof?",
                [
                    "Valid base cases and an inductive step preserving the claimed bound",
                    "One benchmark and one chart",
                    "A theorem name and an unchecked guess",
                ],
                "An induction establishes the statement from verified bases and a justified implication for larger permitted inputs.",
            ),
        ],
        "complexity-amortized": [
            (
                "predict",
                "Starting at capacity one, how many old elements are copied over five doubling-array appends?",
                ["7", "5", "15"],
                "The resizes copy 1+2+4 old elements; writes of the five newly appended values are counted separately.",
            ),
            (
                "complexity",
                "What is the cost of the single append that grows a full n-element buffer?",
                [
                    "Theta(n) for copying, despite amortized constant append",
                    "Worst-case Theta(1) in every implementation",
                    "Theta(log n) because capacity doubles",
                ],
                "An amortized sequence bound does not remove the linear latency spike of the individual reallocation.",
            ),
            (
                "debug",
                "A buffer grows by exactly one slot whenever full. What happens over n appends?",
                ["Copies can sum to Theta(n²)", "Copies remain below 2n", "No existing value is ever copied"],
                "The copied sizes are 1+2+…+(n−1), a quadratic total rather than a geometric series.",
            ),
            (
                "assessment",
                "Does the doubling-array amortized argument need a random-input distribution?",
                [
                    "No; it bounds the permitted operation sequence directly",
                    "Yes; array values must be independent",
                    "Yes; every append must be equally likely",
                ],
                "Aggregate, accounting and potential arguments bound sequences without assuming average-case randomness.",
            ),
            (
                "explain",
                "Why can a careless shrinking policy invalidate a simple append-only cost argument?",
                [
                    "Alternating insertions and deletions may trigger repeated grow/shrink copies",
                    "Shrinking guarantees no copy can occur",
                    "Deletions remove the need for capacity",
                ],
                "A sequence that crosses adjacent resize thresholds can thrash; include all permitted operations and use separated thresholds.",
            ),
        ],
    }
    return [q(kind, prompt, choices, 0, explanation) for kind, prompt, choices, explanation in bank[identity]]
