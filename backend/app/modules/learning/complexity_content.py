from .authoring import complexity, example, implementation, task, unit
from .authoring import question as q
from .complexity_questions import questions as specific_questions


def lessons():
    out = []
    out.append(
        unit(
            "complexity-cost-model",
            "big-o",
            "Input size, operation counts and growth",
            "beginner",
            "Start analysis by naming the input size and cost model. Derive a running-time expression from the operations that actually occur, then separate exact counts from asymptotic bounds and measured execution time.",
            [
                "An input size is a mathematical description of the problem instance: an array may have n elements, a graph has V vertices and E edges, and an integer has b bits. The same program can have different complexity statements depending on which quantity is allowed to grow. The cost model states which primitive operations we count as one step.",
                "An exact millisecond measurement belongs to one machine, runtime, input and execution. Growth analysis lets us compare how resource requirements change as instances become larger. Counting additions in a scan exposes that doubling n approximately doubles this part of the work, even when startup and I/O costs obscure small benchmarks.",
                "For a scan that adds each array value once, there are n additions, n loop-body executions and constant setup work. A detailed implementation might have cost an+b for fixed positive constants. Choosing the dominant term answers a growth question, while retaining constants helps explain measured behavior at practical sizes.",
                "Use operation counting when an algorithm has explicit loops, data-structure operations or recursive calls whose number can be related to input size. Do not assume a line of source is constant time: sorting, string concatenation, arbitrary-precision arithmetic and a database call may hide substantial work.",
                "A simple model makes reasoning tractable and communicates the major scaling risk. It omits caches, allocation, interpreter overhead, contention and external services. State these limits rather than treating the model as an exact stopwatch or reporting an unmeasured speed improvement.",
                "You can count primitive operations, count comparisons only, solve a recurrence, or benchmark representative inputs. These approaches complement one another. A comparison-count model can distinguish searching methods, but it does not account for expensive key comparisons or memory locality unless those costs are added.",
                "Do not mix up value and representation size. A loop from 1 to integer N is linear in N but can be exponential in the bit length of N. Do not discard terms before defining what varies, and do not call a library operation constant merely because its source invocation occupies one line.",
                "In a log processor, n can mean records read, while b measures record length. A scan examining every character costs proportional to total characters, not just record count. In a graph service, both vertices and adjacency entries matter; reporting only O(V) would hide dense-graph work.",
                "An interviewer should be able to tell what you counted, what the input variables mean and why the bound follows. Start with a sentence such as: for n fixed-width integers, this loop performs n additions and uses one accumulator. Then explain whether input parsing and output storage are included.",
            ],
            [
                example(
                    "A five-element sum",
                    "[2, -1, 4, 3, 0]",
                    [
                        "Initialize total to zero; no input value has contributed yet.",
                        "Read each of the five elements once and add it to the accumulator.",
                        "Finish with five additions and total eight; setup did not grow with n.",
                    ],
                    "8; five additions",
                    "The output value and work count are different quantities. Zero and negative values still require one addition each; the number of elements determines this loop count.",
                ),
                example(
                    "Two consecutive scans",
                    "An array of n=4 elements",
                    [
                        "The first scan performs four unit operations over all elements.",
                        "The second independent scan performs another four unit operations.",
                        "Combine the sequential work as 4+4=8, not 4×4=16.",
                    ],
                    "2n = 8 operations",
                    "Sequential work adds. Nested work can multiply, but two loops at the same nesting level do not automatically create a quadratic bound.",
                ),
            ],
            [
                implementation(
                    "python",
                    'n=int(input())\na=list(map(int,input().split())) if n else []\nif len(a)!=n: raise ValueError("expected n values")\ntotal=0\noperations=0\nfor value in a:\n    total+=value\n    operations+=1\nprint(total,operations)\n',
                    "5\n2 -1 4 3 0\n",
                    "8 5",
                    "The explicit counter counts additions in the loop body, not CPU instructions. Reading and storing the input list also costs linear time and space in this implementation.",
                )
            ],
            complexity(
                "n is the number of fixed-width integers supplied in the input sequence.",
                "Theta(n)",
                "Theta(1) for accumulation",
                "Theta(n) including the stored input",
                [
                    "The loop visits indices 0 through n−1, for exactly n iterations.",
                    "Each iteration adds one value and updates a fixed-size counter: constant work in this model.",
                    "Total work is an+b; for sufficiently large n, an dominates the fixed setup term.",
                ],
                "Every valid length-n input is scanned completely, so best, average and worst cases have linear growth for this implementation. The empty input performs setup only.",
                "Fixed-width arithmetic and ordinary sequential input access are assumed; Python integer operations can cost more when integer bit lengths grow.",
            ),
            [
                q(
                    "predict",
                    "How many loop additions does the example perform?",
                    ["1", "5", "8", "25"],
                    1,
                    "The loop adds each of the five elements once, regardless of whether the value is positive, negative or zero.",
                ),
                q(
                    "complexity",
                    "Two separate length-n scans have what tight growth?",
                    ["Theta(1)", "Theta(log n)", "Theta(n)", "Theta(n²)"],
                    2,
                    "Their work adds to 2n plus setup. The constant factor changes exact counts but not linear asymptotic growth.",
                ),
                q(
                    "debug",
                    "Why can treating string concatenation as a unit operation be wrong?",
                    [
                        "It always sorts the string",
                        "It may copy an amount of text that grows",
                        "It cannot appear in a loop",
                        "Strings have no length",
                    ],
                    1,
                    "An operation can hide work proportional to the size of its operands, so the chosen cost model must account for copying.",
                ),
                q(
                    "mcq",
                    "What is the bit length of a positive integer N approximately?",
                    ["N", "log₂ N", "N²", "N!"],
                    1,
                    "Binary representation uses floor(log₂ N)+1 bits; complexity in the numeric value differs from complexity in representation size.",
                ),
                q(
                    "assessment",
                    "What does a measured elapsed time establish?",
                    [
                        "A proof of Big-O",
                        "Timing under the tested conditions",
                        "All future input behavior",
                        "A language-independent speedup",
                    ],
                    1,
                    "A benchmark observes a particular run. It does not prove a general asymptotic bound or behavior on unseen inputs.",
                ),
            ],
            [
                task(
                    "sum-and-count",
                    "Instrument a scan",
                    "Read n and exactly n integers. Print their sum and the number of additions performed by a single complete scan, separated by a space. Handle n=0 without trying to read a missing data line.",
                    [("3\n4 -2 9\n", "11 3"), ("0\n", "0 0"), ("1\n-7\n", "-7 1"), ("4\n0 0 0 0\n", "0 4")],
                    "Count work from executed iterations, not the numerical magnitude of the sum. Verify that an empty input still produces the identity sum and zero loop additions.",
                )
            ],
            simulation={"kind": "loop-count", "variant": "linear"},
            practice=["array-total"],
        )
    )

    out.append(
        unit(
            "complexity-notations",
            "big-o",
            "Big-O, Omega, Theta and strict growth",
            "intermediate",
            "Learn asymptotic notation as quantified statements about functions. Upper bounds, lower bounds, tight bounds and strict separation convey different claims; a familiar Big-O label is only one of these statements.",
            [
                "For eventually nonnegative functions, f is O(g) when some constants c>0 and n₀ make f(n)≤c·g(n) for every n≥n₀. Omega reverses the inequality. Theta requires both bounds. Little-o requires the upper comparison to hold for every c>0 eventually; little-omega expresses the corresponding strict lower growth.",
                "These notations let us distinguish an acceptable upper bound from a tight characterization. A linear scan is O(n²), but that loose statement hides useful information. Saying Theta(n) explains that its work grows proportionally to n from both above and below in the chosen model.",
                "To prove 3n+7 is Theta(n), choose n≥7. Then 3n≤3n+7≤4n, giving fixed positive lower and upper constants. To show n is little-o of n², examine n/n²=1/n, which tends to zero. For 3n+7 compared with n, the ratio tends to 3, so the functions are Theta-related rather than strictly separated.",
                "Use Big-O when only an upper guarantee is established; use Omega for an unavoidable lower cost and Theta for tight growth. Little-o and little-omega express strict asymptotic separation. These statements compare mathematical functions and should not be inferred solely from a finite set of timings.",
                "Notation suppresses constants and lower-order terms to clarify scale. That is useful for growth reasoning but loses crossover information. A huge constant-factor linear algorithm can be slower on all realistic inputs than a carefully engineered alternative with a higher asymptotic bound.",
                "A direct inequality proof works without calculus. Limits of positive function ratios often provide a concise alternative: ratio zero suggests little-o, a finite positive limit suggests Theta, and an infinite limit suggests little-omega. Oscillating ratios need more careful bounds rather than a guessed limit.",
                "Big-O does not mean worst case by definition; it can bound a best-, average- or worst-case function after that function is specified. Also avoid interpreting Omega as best case automatically. The quantifier every sufficiently large n is stronger than observing a few sample values.",
                "Performance contracts may promise an upper bound, while lower-bound arguments explain why every comparison-based solution needs certain work. Strict growth relationships help compare exponential, polynomial and logarithmic resource requirements in algorithms and computational complexity.",
                "When asked whether two implementations are both O(n²), check whether the interviewer actually wants a tight bound. Give an inequality or recurrence justification and specify the case function. If using a limit, explain why it applies and acknowledge any positivity or existence assumptions.",
            ],
            [
                example(
                    "Find explicit constants",
                    "f(n)=3n+7 and g(n)=n",
                    [
                        "Choose a threshold n₀=7 so that the constant seven is no larger than n.",
                        "Bound 3n+7 above by 4n and below by 3n for every n≥7.",
                        "The two fixed inequalities establish both O(n) and Omega(n).",
                    ],
                    "f is Theta(n)",
                    "This proof supplies actual witnesses for the quantified claim. A graph can illustrate the relationship but does not replace inequalities valid for all large inputs.",
                ),
                example(
                    "A strict separation",
                    "f(n)=n and g(n)=n²",
                    [
                        "Divide the functions to form the ratio f(n)/g(n)=1/n.",
                        "As n grows, this ratio becomes smaller than every chosen positive constant.",
                        "Therefore n is little-o of n², a stronger statement than n being O(n²).",
                    ],
                    "n = o(n²)",
                    "Strict separation is about eventual ratios. A small measured sample alone cannot establish the universal eventual condition in the little-o definition.",
                ),
            ],
            [
                implementation(
                    "python",
                    "n=int(input())\nprint(3*n+7, n, n*n)\n",
                    "7\n",
                    "28 7 49",
                    "This program evaluates functions at a finite input to support exploration. The accompanying inequalities and limit argument establish the asymptotic claims; printed values do not constitute a proof.",
                )
            ],
            complexity(
                "n is the mathematical argument of the compared cost functions, not the number of arithmetic expressions printed.",
                "Theta(1) arithmetic operations in this example program",
                "Theta(1) scalar variables",
                "Theta(1) fixed-width model",
                [
                    "The program reads one integer and evaluates a fixed number of expressions.",
                    "Multiplication is counted as one operation only under a fixed-width arithmetic model.",
                    "The functions n and n² describe hypothetical growth; evaluating them once is not itself an n²-iteration algorithm.",
                ],
                "Best and worst operation counts are constant in this abstract arithmetic model. With unbounded integers, multiplication and decimal conversion depend on bit length.",
                "This example distinguishes the cost of evaluating a mathematical function from the function used to describe another algorithm.",
            ),
            [
                q(
                    "mcq",
                    "Which notation states both upper and lower asymptotic bounds?",
                    ["Big-O", "Big-Omega", "Big-Theta", "Only little-o"],
                    2,
                    "Theta combines an eventual constant-factor upper bound and an eventual constant-factor lower bound.",
                ),
                q(
                    "complexity",
                    "Which statement about 3n+7 compared with n is correct?",
                    ["It is little-o(n)", "It is Theta(n)", "It is Theta(n²)", "No constant bounds exist"],
                    1,
                    "For n≥7, 3n≤3n+7≤4n. The positive finite limiting ratio also confirms a tight linear relationship.",
                ),
                q(
                    "debug",
                    "What is wrong with defining Big-O as worst-case runtime?",
                    [
                        "It cannot describe time",
                        "The case function and bound notation are separate choices",
                        "It only applies to memory",
                        "It requires benchmarks",
                    ],
                    1,
                    "Big-O bounds a specified function. That function may describe a best case, an average under a distribution, or a worst case.",
                ),
                q(
                    "assessment",
                    "Which relation holds between n and n²?",
                    ["n is omega(n²)", "n is Theta(n²)", "n is o(n²)", "n² is o(n)"],
                    2,
                    "The ratio n/n² equals 1/n and tends to zero, establishing strict asymptotic separation.",
                ),
                q(
                    "predict",
                    "For n=7, what is 3n+7?",
                    ["21", "24", "28", "49"],
                    2,
                    "Substitution gives 3×7+7=28. This agrees with the chosen upper bound 4n at the proof threshold.",
                ),
            ],
            [
                task(
                    "dominant-count",
                    "Count independent phases",
                    "A program performs n² comparison steps followed by 3n update steps and 7 setup steps. Read n (0≤n≤10000), then print the exact total number of these steps. Explain separately why the total is Theta(n²) for growing positive n.",
                    [("0\n", "7"), ("2\n", "17"), ("10\n", "137"), ("100\n", "10307")],
                    "Sequential phases add: n²+3n+7. The dominant term gives the tight asymptotic growth, while the exact total retains all specified work.",
                )
            ],
            simulation={"kind": "growth"},
        )
    )

    out.extend(logarithmic_and_recurrence_lessons())
    return out


def logarithmic_and_recurrence_lessons():
    specifications = [
        (
            "complexity-logarithms",
            "Logarithmic loops and interval invariants",
            "intermediate",
            [
                "Repeated multiplication or division by a constant changes a value geometrically. The number of transitions before reaching a bound is logarithmic. For integer halving, rounding and the stopping condition determine the exact small-input count, even though the growth class remains logarithmic.",
                "Binary search gains efficiency by discarding a justified fraction of the candidate interval. The comparison count matters because the remaining uncertainty shrinks geometrically. A loop that merely changes its index by one cannot claim this benefit, and an expensive comparison must still be included in the model.",
                "After k integer halvings the remaining value is exactly floor(n/2^k). For while n>1: n//=2, stopping requires floor(n/2^k)<=1, equivalently n<2^(k+1). If 2^h<=n<2^(h+1), the first stopping count is h=floor(log₂ n); n=9 follows 9,4,2,1 in three updates. In contrast, doubling p from one until p>=n requires 2^k>=n, giving ceil(log₂ n) updates and four for n=9. A while n>0 floor-halving loop includes one additional update to zero.",
                "Use logarithmic reasoning when each transition removes a fixed fraction or multiplies scale by a fixed constant. Verify the bound shrinks and the invariant remains valid. Binary search requires ordered or monotone structure; repeated halving alone is not a justification for searching arbitrary unsorted data.",
                "A logarithmic number of iterations can still have expensive bodies or poor data access. Searching a linked list by recomputing a midpoint through traversal does not have the same overall cost as indexing an array. Separate the number of comparisons from the cost of obtaining compared elements.",
                "A direct scan works for unsorted data and is often simpler for very small collections. Hashing offers expected constant lookup after construction for exact keys. Balanced search trees support ordered updates and lookups; binary search on a static array trades update flexibility for compact storage.",
                "Updating lo=mid instead of mid+1 in an inclusive search can leave the interval unchanged. Mixing inclusive and half-open conventions causes missing or repeated candidates. A finite test on a few positive values will not catch an infinite loop unless adjacent bounds and absent targets are exercised.",
                "Database indexes, sorted log segments and range-boundary queries exploit ordered search. In configuration optimisation, a monotone feasibility predicate can support binary search on the answer, provided the monotonicity argument and predicate cost are included.",
                "State the interval convention and invariant before coding. Derive the iteration bound from interval length and account for predicate cost. Explain how duplicates change first-match or last-match searches, then test an empty interval, one item and a target outside the range.",
            ],
            "n=int(input())\ncount=0\nwhile n>1:\n    n//=2\n    count+=1\nprint(count)\n",
            [("1\n", "0"), ("8\n", "3"), ("9\n", "3"), ("1024\n", "10")],
            "Theta(log n) for n≥2",
            "Theta(1)",
            [
                "After k iterations, the remaining integer is floor(n/2^k).",
                "The loop stops once that quantity is at most one.",
                "The exact number of iterations for positive n is floor(log₂ n); constant setup does not change its logarithmic growth.",
            ],
            [
                "Repeatedly divide a positive n by two using integer division until n≤1. Print the number of iterations. Reject n=0 as outside this exercise contract; do not use a floating-point logarithm to count boundary-sensitive iterations.",
                "The counter follows the actual integer loop. Compare powers of two and their immediate neighbours to expose rounding and stopping-condition mistakes.",
            ],
        ),
        (
            "complexity-recursive-space",
            "Recursive calls, auxiliary space and total space",
            "intermediate",
            [
                "A recursive program creates a tree of calls, but simultaneous live stack frames occupy only a path through that tree in ordinary depth-first evaluation. Time depends on total work; auxiliary stack space depends on maximum live depth, plus any retained local allocations.",
                "Confusing total calls with simultaneous frames can overstate memory by an exponential factor. Conversely, ignoring slices or copied arrays can understate auxiliary storage. Space analysis is necessary to predict recursion limits and memory exhaustion even when the arithmetic work seems affordable.",
                "For factorial(n), one recursive call on n−1 is made until the base case. There are n frames at peak under a base case at one. Each frame retains a constant amount of state in a fixed-width model, so stack storage is linear. Iterative accumulation keeps only a few live scalar variables.",
                "Use recursion when the subproblem structure and termination argument are clear, particularly for trees and divide-and-conquer. Prefer an explicit stack or iteration when depth can exceed a runtime limit or when stack overhead matters. Do not assume a language performs tail-call optimisation unless its contract guarantees it.",
                "Recursive structure can make correctness arguments concise, but introduces stack limits and frame overhead. Returning large intermediate values, keeping copies in callers or slicing input at each level adds memory beyond the frames themselves. Tail recursion is a source property, not a universal guarantee of constant-space execution.",
                "An iterative loop can replace a single decreasing chain. An explicit stack can simulate traversal while giving direct control over stored state. Memoization changes repeated-call work but also retains a cache, so its additional storage must be counted separately from recursion depth.",
                "Do not report auxiliary space as total space. The input may already occupy n elements, while the algorithm adds only O(1) state. Do not infer O(log n) recursion space from a divide-and-conquer label if the implementation retains linear-sized buffers or copies across active levels.",
                "Directory traversal, syntax-tree evaluation and dependency exploration use recursive or explicit-stack processing. Runtime engineers must distinguish peak resident memory, allocated bytes over time and asymptotic auxiliary space; these quantities can tell different stories.",
                "Draw the active call chain and list the data each caller retains while waiting. Then draw the complete call tree to reason about time. State whether input and output are counted, and discuss what changes if the implementation uses slices, memoization or an explicit work stack.",
            ],
            "n=int(input())\nstack=list(range(n,0,-1))\nprint(len(stack))\n",
            [("0\n", "0"), ("1\n", "1"), ("6\n", "6"), ("20\n", "20")],
            "Theta(n) for this explicit call-chain model",
            "Theta(n)",
            [
                "The explicit chain contains n pending positive argument values.",
                "Each stored frame model occupies a constant number of fixed-width cells.",
                "Maximum simultaneous storage is proportional to n; total input here is a single scalar.",
            ],
            [
                "Read a nonnegative depth n≤1000 and construct an explicit stack representing pending calls n,n−1,...,1. Print its peak number of entries. Use this model to explain why a recursive factorial chain has linear stack space.",
                "The explicit stack is a teaching model of retained frames. The number of calls and peak depth happen to agree for this chain, but they differ for branching recursion.",
            ],
        ),
        (
            "complexity-recursion-trees",
            "Recurrences and recursion trees",
            "advanced",
            [
                "A recurrence describes a problem-size dependent cost in terms of smaller instances and nonrecursive work. A recursion tree expands that equation into levels, exposing how many nodes occur at each level and how their per-node costs combine.",
                "Recurrences prevent vague claims that every recursive algorithm is exponential. A single shrinking chain, two halved subproblems and two almost-full-sized subproblems have fundamentally different work. Tree expansion connects the source structure to a summation that can be bounded.",
                "For T(n)=2T(n/2)+n on powers of two, level i has 2^i nodes of size n/2^i. Their combined nonrecursive work is n. There are log₂ n internal levels and n constant-work leaves. The total is n log₂ n plus a linear leaf contribution.",
                "Use a recurrence after specifying subproblem sizes, number of calls, base cases and work outside recursion. A recursion tree is useful when level costs follow a recognisable pattern. For irregular sizes or overlapping subproblems, include rounding or caching effects instead of forcing a perfect tree.",
                "A balanced tree drawing clarifies intuition but can conceal floor/ceiling details and expensive copying. Repeated subproblems may produce an exponential tree before memoization but only a polynomial set of distinct states afterward. The model must match the actual implementation.",
                "Direct summation, induction and applicable recurrence theorems provide alternative derivations. For a decrementing recurrence T(n)=T(n−1)+n, sum 1 through n rather than applying a theorem that assumes constant-factor shrinkage.",
                "Do not multiply n work by n leaves when each internal level already accounts for the combined n work. Distinguish node count from work per node. Specify the base case; changing its constant changes exact counts even when it leaves the asymptotic bound unchanged.",
                "Merge sort, divide-and-conquer geometry and recursive transforms can be analysed by aggregating work per level. Dynamic programming optimisations can then be understood as replacing repeated call-tree nodes with one stored result per distinct state.",
                "Derive the recurrence from the code before solving it. Explain the cost at one node, the number of nodes at a level and tree height. If your bound assumes n is a power of two, discuss why floor and ceiling effects do not change the asymptotic result.",
            ],
            'n=int(input())\nif n<1 or n&(n-1): raise ValueError("power of two required")\nwork={1:1}\nsize=2\nwhile size<=n:\n    work[size]=2*work[size//2]+size\n    size*=2\nprint(work[n])\n',
            [("1\n", "1"), ("2\n", "4"), ("4\n", "12"), ("8\n", "32"), ("16\n", "80")],
            "Theta(n log n) for the modeled recurrence",
            "Theta(log n) stack for a buffer-free recursive implementation",
            [
                "At internal level i, 2^i nodes each contribute n/2^i units, giving n per level.",
                "There are log₂ n internal levels until subproblem size reaches one.",
                "The n leaves each contribute one, giving total n log₂ n+n.",
            ],
            [
                "Read a power-of-two n between 1 and 1024. Compute the exact recurrence T(1)=1 and T(n)=2T(n/2)+n, then print T(n). Use integer arithmetic and keep the distinction between evaluating this recurrence and running the modeled algorithm.",
                "For n=8 there are three internal levels of cost 8 plus eight base-case leaves. A formula or dynamic evaluation must match all declared base cases.",
            ],
        ),
        (
            "complexity-master-theorem",
            "Master theorem and its boundary conditions",
            "advanced",
            [
                "For recurrences T(n)=aT(n/b)+f(n) with a≥1 and b>1, the standard Master theorem compares f(n) with n raised to log_b a. The theorem is a tool with hypotheses, not a synonym for solving every recursive program.",
                "Balanced divide-and-conquer recurrences repeatedly create a fixed number of fixed-ratio subproblems. A theorem summarises their recursion-tree sum and makes common analyses concise. Checking its conditions prevents incorrect answers for decrementing, unequal-size or irregular recurrences.",
                "If f is polynomially smaller than n^(log_b a), the leaves dominate. At the equal-order boundary f=Theta(n^(log_b a)), each level contributes comparable work and an extra log factor appears. If f is polynomially larger, the root dominates only with the regularity condition a f(n/b)≤c f(n) for some c<1 eventually.",
                "Use the standard three-case form only when a, b and the comparison satisfy its conditions. T(n)=T(n−1)+n is outside the form. T(n)=2T(n/2)+n/log n does not fit the simple polynomial-gap cases; use a more general theorem or a direct sum.",
                "The theorem compresses a proof but does not explain constants, base-case costs or memory use by itself. A matching time bound does not determine stack depth or temporary buffer storage. Those require separate examination of the implementation.",
                "A recursion tree often makes the relevant comparison intuitive. Substitution with induction can establish a proposed bound directly. Unequal-split recurrences may need other results; using the standard Master theorem without checking its form is worse than a careful elementary sum.",
                "Do not call the root-dominant case merely because f is larger by a logarithmic factor under a theorem requiring a polynomial gap. Do not omit the regularity condition. Also avoid confusing n^(log_b a) with log_b(n^a).",
                "Comparison sorting, recursive matrix algorithms and divide-and-conquer data processing often produce suitable recurrences. The theorem helps choose between approaches before measuring constants, while profiling still matters for implementation-level tradeoffs.",
                "Name a, b and f explicitly, compute the critical exponent, state the applicable case and verify its assumptions. If the recurrence lies outside the theorem, say so and switch methods. A short justified derivation is more valuable than a memorised table of answers.",
            ],
            'n=int(input())\nif n<1 or n&(n-1): raise ValueError("power of two required")\nsize=1\nwork=1\nwhile size<n:\n    size*=2\n    work=3*work+size\nprint(work)\n',
            [("1\n", "1"), ("2\n", "5"), ("4\n", "19"), ("8\n", "65"), ("16\n", "211")],
            "Theta(n^(log₂3)) for T(n)=3T(n/2)+n",
            "Theta(log n) possible recursive stack; buffers must be added separately",
            [
                "Here a=3, b=2 and the critical function is n^(log₂3), approximately n^1.585.",
                "The combining cost f(n)=n is polynomially smaller than the critical function, with a positive exponent gap.",
                "The leaf-dominant case gives Theta(n^(log₂3)); this differs from the two-branch equal-order recurrence in the recursion-tree unit.",
            ],
            [
                "For power-of-two n≤1024, compute T(1)=1 and T(n)=3T(n/2)+n. Output the exact integer cost. Identify a=3 and b=2, and explain why the polynomially smaller combining term leads to the leaf-dominant Master theorem case.",
                "The coded calculation checks the model on finite inputs. Your written reasoning must still identify the theorem hypotheses and distinguish the exact recurrence count from its asymptotic bound.",
            ],
        ),
        (
            "complexity-substitution",
            "Substitution proofs and triangular work",
            "advanced",
            [
                "The substitution method proposes a bound and proves it by induction in a recurrence. Choosing constants and a sufficiently strong inductive hypothesis matters; a plausible algebraic shape is not yet a proof.",
                "Some recurrences do not fit a balanced divide-and-conquer theorem. T(n)=T(n−1)+n models steadily growing work along one chain. An exact sum reveals a quadratic candidate, and induction verifies that candidate for every permitted input.",
                "With T(0)=0, expanding gives T(n)=1+2+...+n=n(n+1)/2. The inductive step assumes T(n−1)=(n−1)n/2 and adds n, obtaining n(n+1)/2. The highest-degree term is n²/2, so the exact expression is Theta(n²).",
                "Use substitution when you can guess a useful bound from a tree, a sum or smaller examples. State the base case and ensure the recurrence reduces toward it. For an asymptotic inequality, choose constants that make the inductive step and initial range work together.",
                "An exact induction proof is strong for this simple recurrence but can become awkward for floors, ceilings or irregular splits. An asymptotic bound may require adding a lower-order corrective term to the hypothesis; omitting that term can make an otherwise correct guess fail in the algebra.",
                "A direct arithmetic-series formula solves this example immediately. A loop counter can enumerate the same triangular work to illustrate it. The Master theorem does not apply because the recursive argument is n−1, not n divided by a fixed constant greater than one.",
                "Do not assume each nested loop executes n times. If the inner bound is i, sum i over the outer range. Do not mistake a failed proof attempt for proof that the target bound is false; the proposed induction hypothesis may simply be too weak.",
                "Triangular work appears when comparing each new item with all previous items, enumerating unordered pairs, or performing insertion-like shifts in a worst case. Counting the relevant pairs can give a cleaner exact derivation than reasoning from indentation alone.",
                "Explain the recurrence or summation, demonstrate the base case, substitute the inductive hypothesis and simplify. Then derive upper and lower bounds from the exact expression. State whether the algorithm is counting ordered pairs, unordered pairs, or pairs including an item with itself.",
            ],
            "n=int(input())\ncount=0\nfor i in range(1,n+1):\n    for _ in range(i): count+=1\nprint(count)\n",
            [("0\n", "0"), ("1\n", "1"), ("4\n", "10"), ("10\n", "55")],
            "Theta(n²)",
            "Theta(1)",
            [
                "The inner loop performs i operations on outer iteration i.",
                "Summing i=1 through n gives n(n+1)/2 rather than n² exact operations.",
                "For n≥1 this lies between n²/2 and n², establishing tight quadratic growth.",
            ],
            [
                "Read 0≤n≤1000 and print the number of iterations of nested loops where i runs from 1 through n and the inner loop runs exactly i times. Derive an arithmetic-series expression and compare a formula implementation with an instrumented loop.",
                "The exact count is triangular rather than square. Check n=0 and n=1 before simplifying the expression to an asymptotic statement.",
            ],
        ),
        (
            "complexity-amortized",
            "Amortized analysis of a dynamic array",
            "expert",
            [
                "Amortized analysis bounds the total cost of a sequence of operations and assigns a per-operation cost from that total. It is not average-case analysis over a random input distribution. A single expensive operation can coexist with a constant amortized bound.",
                "A dynamic array occasionally allocates a larger buffer and copies its stored elements. Charging every append the full current length would overstate the sequence cost, while calling every append worst-case constant would hide the resizing event. Sequence analysis resolves both mistakes.",
                "Consider capacity one, doubling whenever an append finds the array full. Copies over growth events have sizes 1,2,4,...,2^k. This geometric sum is less than 2n for n appends. Add n writes of newly appended values, so the total modeled work is less than 3n.",
                "Use amortized reasoning for a specified sequence and resizing policy, such as a stack with occasional bulk cleanup or a collection that grows geometrically. It does not provide a strict latency bound for each operation. Real-time systems may need deamortization or reserved capacity.",
                "Geometric growth trades unused capacity for fewer reallocations. Constant-factor growth greater than one yields a linear total-copy bound, but a small growth factor increases copying constants. A policy that grows by one slot per append performs a quadratic total amount of copying.",
                "The aggregate method sums actual sequence work. Accounting assigns credits to cheap operations and spends them on expensive ones. The potential method tracks stored progress with an invariant. All require a precise operation model and an argument that charges cover every possible permitted sequence.",
                "Do not confuse amortized O(1) append with worst-case O(1) append. Do not justify the bound by saying resizes are rare without summing their costs. Also include deletions and shrink policies when they are part of the workload, since poor grow/shrink thresholds can cause thrashing.",
                "Resizable vectors, hash-table rehashing and buffered data structures use amortized arguments. Reserving capacity can remove some resize spikes when a workload estimate is known. A benchmark should report tail latency if individual expensive appends matter to the application.",
                "Describe the growth policy, count new writes and copied elements separately, and sum the geometric series. Explain why the argument needs no random distribution. Then distinguish throughput over a sequence from the latency of the append that triggers reallocation.",
            ],
            "n=int(input())\ncapacity=1\nsize=0\ncopies=0\nfor _ in range(n):\n    if size==capacity:\n        copies+=size\n        capacity*=2\n    size+=1\nprint(copies,capacity)\n",
            [("0\n", "0 1"), ("1\n", "0 1"), ("5\n", "7 8"), ("8\n", "7 8"), ("9\n", "15 16")],
            "Theta(n) total modeled work; amortized Theta(1) append",
            "Theta(n) backing storage; Theta(n) peak resize auxiliary copy space in a copying implementation",
            [
                "Capacities grow 1,2,4,..., so each resize copies a power-of-two number of stored elements.",
                "For n appends, the sum of copied elements is less than 2n.",
                "Adding the n new-element writes gives fewer than 3n modeled element writes over the full sequence.",
            ],
            [
                "Read 0≤n≤10000. Simulate n appends with initial capacity 1 and doubling only when full. Print the total existing-element copies and final capacity. Count copied elements separately from the n writes of new values.",
                "The result for n=5 is seven copies and capacity eight: growth copied 1+2+4 elements. A resize-triggering append is expensive even though the sequence has a constant amortized append cost.",
            ],
        ),
    ]
    output = []
    for identity, title, tier, sections, code, cases, time, space, derivation, exercise in specifications:
        first_input, first_output = cases[1]
        second_input, second_output = cases[-1]
        output.append(
            unit(
                identity,
                "big-o",
                title,
                tier,
                sections[0],
                sections,
                [
                    example(
                        "Trace a small instance",
                        first_input,
                        [
                            f"Start with the declared input {first_input.strip()} and the stated base case.",
                            derivation[0],
                            derivation[1],
                        ],
                        first_output,
                        exercise[1],
                    ),
                    example(
                        "Check a boundary or larger instance",
                        second_input,
                        [
                            f"Use input {second_input.strip()} without changing the algorithm contract.",
                            derivation[1],
                            derivation[2],
                        ],
                        second_output,
                        sections[6],
                    ),
                ],
                [implementation("python", code, cases[0][0], cases[0][1], sections[2])],
                complexity(
                    "n is the declared nonnegative problem size; power-of-two exercises explicitly constrain n to positive powers of two.",
                    time,
                    space,
                    "Input plus auxiliary storage as stated; output is a constant number of modeled integers.",
                    derivation,
                    sections[4],
                    sections[3],
                ),
                specific_questions(identity),
                [task(identity + "-code", title + " · implement the model", exercise[0], cases, exercise[1])],
                simulation={
                    "branches": 3 if "master" in identity else 2,
                    "kind": "dynamic-array"
                    if "amortized" in identity
                    else "recursion-tree"
                    if "recursion-trees" in identity or "master" in identity
                    else "loop-count",
                    "variant": "halving"
                    if "logarithms" in identity
                    else "triangular"
                    if "substitution" in identity
                    else "linear",
                },
            )
        )
    return output
