"""Original, executable introductions to three academic learning paths."""

from .authoring import complexity, example, implementation, task, unit
from .authoring import question as q


def ml_unit():
    sections = [
        "Supervised regression fits a numerical prediction rule to labeled examples. In this deliberately small model, prediction is w×x with one trainable weight and no intercept. Define J(w)=sum((w×x−y)²)/(2n); the factor one-half simplifies its derivative, and does not turn training loss into an estimate of deployment quality.",
        "A parameterized rule compresses patterns in examples into a reusable prediction function. An optimization objective states which errors training penalizes. Separating the model, objective, optimization method and evaluation protocol prevents a common mistake: assuming that a decreasing training objective necessarily means useful generalization.",
        "For one example, the derivative of (w×x−y)²/2 is (w×x−y)×x by the chain rule. Average over n examples to obtain g=sum((w×x−y)×x)/n. A batch gradient step updates w to w−ηg using all residuals computed from the old weight; the learning rate η determines the step size.",
        "Use this model to understand differentiable fitting and test gradient arithmetic. A through-origin line is suitable only when that structural restriction makes sense; many datasets require an intercept or richer features. A single step need not improve loss for an arbitrary learning rate, and a correct gradient does not repair unsuitable data.",
        "Squared loss is smooth and yields a convex objective for this linear model, making optimization behavior interpretable. It strongly penalizes large residuals and is sensitive to outliers. Feature scale affects curvature and the stable learning-rate range, so a value suitable for one dataset may diverge on another.",
        "A closed-form least-squares solution can solve this one-weight problem directly when the feature sum of squares is nonzero. Absolute-error loss is more robust to some outliers but is nonsmooth at zero. Stochastic and mini-batch updates use subsets of examples, trading gradient variance against per-step computational cost.",
        "Do not update w halfway through the batch while describing the result as a batch gradient. Do not fit preprocessing on held-out examples. Distinguish the residual sign from its squared loss, divide by n consistently, and compute the reported post-update loss using the new weight rather than the stale residuals.",
        "Linear regression supplies simple baselines for sensor calibration and numerical forecasting. The same gradient workflow extends to multiple features and differentiable networks, but data assumptions, regularization and evaluation become more important. This exercise checks arithmetic only; a production workflow also needs held-out evaluation and monitoring.",
        "Explain the hypothesis class, loss and derivative before naming an optimizer. Work one update by hand, describe how feature scaling affects the gradient, and discuss train/validation/test separation. If training and validation behavior diverge, investigate leakage, overfitting and distribution differences rather than adding optimization steps blindly.",
    ]
    code = """import sys
v=list(map(float,sys.stdin.read().split())); n=int(v[0]); w,eta=v[1:3]
pairs=[(v[3+2*i],v[4+2*i]) for i in range(n)]
gradient=sum((w*x-y)*x for x,y in pairs)/n
w=w-eta*gradient
loss=sum((w*x-y)**2 for x,y in pairs)/(2*n)
print(f'{w:.6f} {loss:.6f}')
"""
    cases = [
        ("2 0 0.1\n1 2\n2 4\n", "0.500000 2.812500"),
        ("1 2 0.5\n1 1\n", "1.500000 0.125000"),
        ("1 3 0\n2 1\n", "3.000000 12.500000"),
        ("2 0 1\n0 2\n0 -2\n", "0.000000 2.000000"),
    ]
    return unit(
        "ml-batch-gradient",
        "ml-optimization-foundations",
        "Derive and implement one batch gradient step",
        "beginner",
        sections[0],
        sections,
        [
            example(
                "Two labeled examples",
                cases[0][0],
                [
                    "At w=0 the residuals for x=1 and x=2 are −2 and −4.",
                    "The average residual-times-feature is (−2−8)/2=−5; with η=0.1 the new weight is 0.5.",
                    "Recompute residuals −1.5 and −3; divide their squared sum by 2n=4.",
                ],
                cases[0][1],
                sections[2],
            ),
            example(
                "A disabled optimizer step",
                cases[2][0],
                [
                    "The old weight predicts 6 for x=2, while the label is 1.",
                    "A zero learning rate leaves w=3 despite the nonzero gradient.",
                    "The post-step half squared residual is 25/2=12.5.",
                ],
                cases[2][1],
                sections[6],
            ),
        ],
        [implementation("python", code, cases[0][0], cases[0][1], sections[2])],
        complexity(
            "n is the number of labeled pairs; this model has exactly one fixed-width floating-point weight.",
            "Theta(n) per batch update",
            "Theta(1) gradient state beyond the stored examples",
            "Theta(n) for the displayed parsed examples.",
            [
                "The gradient visits n pairs and computes a constant number of scalar operations each.",
                "The post-update objective makes a second n-pair pass.",
                "The two sequential scans add to linear work; a d-feature extension requires accounting for d.",
            ],
            sections[4],
            sections[3],
        ),
        [
            q(
                "predict",
                "For residual −2 at feature x=3, what contribution enters the gradient sum?",
                ["−6", "4", "−2"],
                0,
                "The derivative contribution is residual times feature, not the squared residual or the residual alone.",
            ),
            q(
                "debug",
                "Which weight must every residual use when computing one batch gradient?",
                [
                    "The same weight before the update",
                    "A new weight updated after every example",
                    "An evaluation-set fitted weight",
                ],
                0,
                "A batch gradient evaluates the full objective derivative at one parameter state; per-example updates define a different optimization method.",
            ),
            q(
                "mcq",
                "Does one gradient step always reduce this objective for every positive learning rate?",
                [
                    "No; an excessively large step can increase it",
                    "Yes, differentiability guarantees any step",
                    "Only when labels are integers",
                ],
                0,
                "Gradient direction is local; the learning rate must respect the objective curvature and feature scale.",
            ),
            q(
                "assessment",
                "Why keep evaluation examples outside preprocessing and fitting?",
                [
                    "To estimate behavior on examples excluded from learning decisions",
                    "To increase the training objective",
                    "To ensure every dataset is perfectly linear",
                ],
                0,
                "Using held-out data to fit preprocessing or tune parameters leaks information and can make evaluation overly optimistic.",
            ),
            q(
                "complexity",
                "What changes if each example has d dense features?",
                [
                    "Gradient work generally becomes proportional to n×d",
                    "The batch remains constant time",
                    "Only the number of labels matters",
                ],
                0,
                "Each example contributes a d-dimensional gradient, so input dimensionality is part of the operation count.",
            ),
        ],
        [
            task(
                "one-batch-step",
                "Compute the update and its new loss",
                "Read n, initial weight w and learning rate eta, followed by n pairs x y. Use 1≤n≤1000, |x|,|y|,|w|≤10 and 0≤eta≤1. Compute one batch gradient step for J=sum((w*x-y)^2)/(2n). Print the new weight and its post-step loss with six digits after the decimal point.",
                cases,
                sections[6],
            )
        ],
        references=[
            {
                "title": "Stanford CS229 lecture notes: linear regression and LMS",
                "url": "https://cs229.stanford.edu/notes2022fall/main_notes.pdf",
            }
        ],
    )


def ai_unit():
    sections = [
        "A state-space search problem specifies an initial state, legal actions, a transition model and a goal test. A graph representation merges paths that reach the same state. Breadth-first graph search expands a FIFO frontier so states discovered after d actions precede states discovered after d+1 actions.",
        "An agent can plan without learning a statistical model when the transition rules are already known. Search turns a desired goal into a sequence of legal actions. Explicitly defining state is essential: two descriptions that look similar may require different future actions, so an incomplete state representation can invalidate an otherwise correct search.",
        "Initialize the frontier with the start state at distance zero and mark it discovered immediately. Remove the oldest frontier state, examine each legal neighbor and enqueue undiscovered neighbors with distance one larger. The FIFO order preserves distance layers; marking on enqueue avoids repeated copies of a state in the frontier.",
        "Use BFS for minimum-action paths when every action has equal cost and the reachable graph fits in memory. Different action costs require a cost-sensitive strategy such as uniform-cost search. An infinite branching space or a huge shallow frontier may exhaust resources before reaching a goal; completeness needs explicit assumptions.",
        "BFS gives a shortest path in edge count for equal-cost actions and is straightforward to verify. Its frontier can be very large, unlike depth-first traversal’s narrow active path. The explicit finite-graph O(V+E) bound and an implicit search tree’s exponential-in-depth bound describe different representations and should not be confused.",
        "Depth-first search can find some solution with smaller frontier memory but need not minimize action count. Uniform-cost search uses accumulated costs rather than FIFO depth. A* adds a heuristic estimate and needs appropriate conditions for optimality; a heuristic does not excuse incorrect duplicate-state handling.",
        "Marking a state only when removing it can enqueue it many times. A search tree without a discovered-state set can loop through cyclic transitions. An arbitrary tie order changes which shortest path is found, but not its length. A goal equal to the start has distance zero and needs no action.",
        "Puzzle solvers, navigation in uniform grids and dependency exploration use state-space search. A robot’s state may include orientation and remaining battery as well as position, because those fields affect legal transitions. The modeling decision can dominate algorithm choice by determining the number of distinct reachable states.",
        "Identify the state, actions, goal and action-cost assumptions first. Prove the frontier processes nondecreasing distances and explain why first discovery is final under equal edge costs. Then discuss memory, disconnected goals, cycles and what must change when edges have different weights.",
    ]
    code = """import sys
from collections import deque
v=list(map(int,sys.stdin.read().split())); n,m,s,t=v[:4]; graph=[[] for _ in range(n)]
for i in range(m):
    a,b=v[4+2*i:6+2*i]; graph[a].append(b); graph[b].append(a)
distance=[-1]*n; distance[s]=0; frontier=deque([s])
while frontier:
    node=frontier.popleft()
    for neighbor in graph[node]:
        if distance[neighbor]==-1:
            distance[neighbor]=distance[node]+1; frontier.append(neighbor)
print(distance[t])
"""
    cases = [
        ("4 3 0 3\n0 1\n1 2\n2 3\n", "3"),
        ("3 1 0 2\n0 1\n", "-1"),
        ("1 0 0 0\n", "0"),
        ("4 4 0 3\n0 1\n1 2\n2 0\n2 3\n", "2"),
    ]
    return unit(
        "ai-breadth-first-planning",
        "ai-state-space-search",
        "State-space modeling and shortest-action planning",
        "beginner",
        sections[0],
        sections,
        [
            example(
                "Plan across a chain",
                cases[0][0],
                [
                    "Discover state 0 at depth zero.",
                    "FIFO expansion discovers 1, then 2, then 3 on successive layers.",
                    "The first discovered goal has three edges on its shortest path.",
                ],
                "3",
                sections[2],
            ),
            example(
                "Handle an unreachable goal",
                cases[1][0],
                [
                    "Only states 0 and 1 are connected by the supplied transition.",
                    "The frontier empties after both reachable states have been expanded.",
                    "State 2 retains its undiscovered distance −1, which represents failure.",
                ],
                "-1",
                sections[6],
            ),
        ],
        [implementation("python", code, cases[0][0], cases[0][1], sections[2])],
        complexity(
            "V is the number of explicit graph states; E is the number of undirected edges stored twice in adjacency lists.",
            "O(V+E)",
            "O(V) distances and frontier beyond the graph",
            "O(V+E) adjacency representation and working state.",
            [
                "Each state is enqueued at most once because discovery is recorded on enqueue.",
                "Each stored adjacency entry is examined at most once when its source is expanded.",
                "Distance storage and a frontier of at most V states require linear auxiliary space.",
            ],
            sections[4],
            sections[3],
        ),
        [
            q(
                "select-structure",
                "Which frontier policy preserves equal-cost distance layers?",
                ["FIFO queue", "LIFO stack", "Random removal"],
                0,
                "FIFO processes every earlier depth layer before newly discovered states in the next layer.",
            ),
            q(
                "predict",
                "The initial state already satisfies the goal. What is its shortest action count?",
                ["Zero", "One", "Unreachable"],
                0,
                "A path containing no actions remains at the initial goal state and has distance zero.",
            ),
            q(
                "debug",
                "When should a state be marked discovered in graph BFS?",
                [
                    "When first enqueued",
                    "Only after all search paths finish",
                    "Every time a different parent reaches it",
                ],
                0,
                "Marking on enqueue prevents redundant frontier copies and preserves the first-discovery shortest-distance argument.",
            ),
            q(
                "assessment",
                "Why can basic BFS give the wrong cheapest route with unequal action costs?",
                [
                    "It minimizes edge count, not total edge weight",
                    "It ignores every goal test",
                    "It cannot represent a cycle",
                ],
                0,
                "FIFO depth order corresponds to number of actions. Uniform-cost search prioritizes accumulated cost instead.",
            ),
            q(
                "complexity",
                "Why can an implicit search space need exponential frontier memory?",
                [
                    "The number of distinct states at depth d can grow like branching_factor^d",
                    "Every queue operation is exponential",
                    "Explicit adjacency lists always use constant memory",
                ],
                0,
                "The O(V+E) finite-graph bound still depends on how many states exist; an implicit tree may generate exponentially many.",
            ),
        ],
        [
            task(
                "shortest-actions",
                "Find a shortest equal-cost plan",
                "Read V E start goal followed by E undirected edges u v. States are integers 0..V−1, with 1≤V≤1000 and 0≤E≤5000. Every edge costs one action. Print the shortest action count or -1 if the goal is unreachable. Include a discovered-state structure so cycles terminate.",
                cases,
                sections[6],
            )
        ],
        references=[
            {
                "title": "UC Berkeley CS188: uninformed state-space search",
                "url": "https://inst.eecs.berkeley.edu/~cs188/textbook/search/uninformed.html",
            }
        ],
    )


def data_science_unit():
    sections = [
        "Exploratory data analysis starts with the question, observation unit, collection process and data quality before summarizing values. The arithmetic mean measures total divided by count; the median divides ordered observations in half. They describe different aspects of location and can diverge when data are skewed or contain extreme values.",
        "A single average can hide measurement errors, subgroups and long tails. Comparing location summaries helps identify which picture of a dataset a decision is using. A mean is relevant to totals and additive budgets, while a median describes a central observation; neither automatically answers a causal or forecasting question.",
        "For n values, the mean is sum(x)/n. Sort the observations to define the median: take the middle value for odd n, or average the two central values for even n. This definition concerns observed data. Population inference additionally needs a sampling model and uncertainty analysis that a summary calculation alone cannot supply.",
        "Use these summaries after checking units, missingness and the population represented. A median is resistant to a small number of extreme observations but discards information about their magnitude. A mean reflects every value and may be pulled far from a typical observation; that sensitivity can be appropriate when total cost is the target.",
        "Mean and median are compact and easy to communicate, but both conceal shape, dispersion and subgroup differences. Two datasets can share both while having very different tails. Inspect a plot and a spread measure alongside them. A small fixture tests the implementation, not whether an observed sample represents a larger population.",
        "A trimmed mean reduces some extreme-value influence while retaining additive information from the remaining data. Quantiles and histograms reveal more distribution structure. Grouped summaries can expose heterogeneity, although selecting groups after inspecting outcomes risks misleading narratives and requires a documented analysis plan.",
        "Do not treat a missing value as zero unless that encoding is justified by the data-generating process. Do not average group means without accounting for group sizes when the desired quantity is the overall mean. A mean-median gap can suggest skew or outliers, but it does not diagnose their cause or justify deleting inconvenient observations.",
        "Study-time, latency and household-income datasets often have unequal tails, making location choice consequential. Service teams may need both mean resource use for capacity planning and latency quantiles for user experience. Reproducible analysis records data provenance, filters and units so a numerical result can be audited.",
        "Clarify the observation unit and decision before selecting a statistic. Compute a tiny example, describe outlier sensitivity, and explain what the summaries cannot establish. If asked whether a result generalizes, discuss sampling, dependence, missingness and uncertainty rather than presenting descriptive arithmetic as a proof.",
    ]
    code = """import sys
v=list(map(int,sys.stdin.read().split())); n=v[0]; a=sorted(v[1:1+n])
mean=sum(a)/n
median=float(a[n//2]) if n%2 else (a[n//2-1]+a[n//2])/2
print(f'{mean:.6f} {median:.6f}')
"""
    cases = [
        ("3\n1 2 30\n", "11.000000 2.000000"),
        ("4\n-2 0 2 8\n", "2.000000 1.000000"),
        ("1\n-7\n", "-7.000000 -7.000000"),
        ("4\n5 5 5 5\n", "5.000000 5.000000"),
    ]
    return unit(
        "data-location-and-outliers",
        "data-science-exploratory-data-analysis",
        "Mean, median and the limits of a summary",
        "beginner",
        sections[0],
        sections,
        [
            example(
                "A tail changes the mean",
                cases[0][0],
                [
                    "Order the observations as 1,2,30.",
                    "The total is 33 over three observations, so the mean is 11.",
                    "The central observation is 2; the large final value changes the mean much more than the median.",
                ],
                cases[0][1],
                sections[4],
            ),
            example(
                "An even-sized sample",
                cases[1][0],
                [
                    "Order the four observations as −2,0,2,8.",
                    "Average the middle pair 0 and 2 to get median 1.",
                    "The total 8 over four values gives mean 2; the two statistics answer different location questions.",
                ],
                cases[1][1],
                sections[2],
            ),
        ],
        [implementation("python", code, cases[0][0], cases[0][1], sections[2])],
        complexity(
            "n is the number of supplied nonmissing integer observations; each absolute value is at most one million.",
            "O(n log n) for the displayed sorting-based median",
            "O(n) sorting and parsed storage",
            "O(n) retained observations and sorting workspace.",
            [
                "Parsing and summing inspect n bounded values and take linear work.",
                "Comparison sorting dominates at O(n log n) in the worst case.",
                "After sorting, selecting one or two central values is constant work; selection algorithms can avoid full sorting when appropriate.",
            ],
            sections[4],
            sections[3],
        ),
        [
            q(
                "predict",
                "For observations [1,2,30], which mean and median are correct?",
                ["Mean 11 and median 2", "Mean 2 and median 11", "Both equal 11"],
                0,
                "The sum is 33 and the count is three; the ordered middle observation is 2.",
            ),
            q(
                "debug",
                "Why is averaging two group means without weights potentially wrong?",
                [
                    "The groups may contain different numbers of observations",
                    "Every group mean is a median",
                    "A mean cannot be negative",
                ],
                0,
                "An overall arithmetic mean weights each observation equally, so group contributions must reflect their counts.",
            ),
            q(
                "assessment",
                "Does a descriptive mean prove that changing a feature causes the outcome?",
                [
                    "No; causal reasoning needs additional design or assumptions",
                    "Yes, if the sample is sorted",
                    "Only if the mean equals the median",
                ],
                0,
                "Descriptive arithmetic does not identify an intervention effect; confounding and selection can produce associations.",
            ),
            q(
                "mcq",
                "Why should missing values not automatically be replaced by zero?",
                [
                    "Zero may represent a real measurement different from missingness",
                    "It always increases the sample mean",
                    "Median requires every missing value to be zero",
                ],
                0,
                "Encoding missingness as a real zero changes the distribution and can bias the question being answered.",
            ),
            q(
                "complexity",
                "Which step dominates this implementation’s worst-case operation bound?",
                ["Sorting the observations", "Reading the final middle element", "Printing two formatted values"],
                0,
                "Comparison sorting has O(n log n) worst-case work; summing is linear and selecting central sorted positions is constant.",
            ),
        ],
        [
            task(
                "describe-location",
                "Calculate two location summaries",
                "Read n followed by n observed integers, with 1≤n≤10000 and |x|≤1000000. There are no missing values in this coding fixture. Print the arithmetic mean and the conventional median with six digits after the decimal point. Do not confuse the even-sample median with either single middle element.",
                cases,
                sections[6],
            )
        ],
        references=[
            {
                "title": "NIST/SEMATECH e-Handbook: measures of location",
                "url": "https://www.itl.nist.gov/div898/handbook/eda/section3/eda351.htm",
            }
        ],
    )


def foundations_lessons():
    return [ml_unit(), ai_unit(), data_science_unit()]
