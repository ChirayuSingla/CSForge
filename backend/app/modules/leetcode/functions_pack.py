"""Function questions spanning calling, effects, reuse and binding semantics."""

from . import function_programs as f
from .foundation_pack import make as base_make

TOPIC = "roadmap-functions"


def make(*args, **kwargs):
    return base_make(*args, primary=TOPIC, **kwargs)


PROBLEMS = [
    make(
        "functions-composition",
        "Distinguish composition order",
        "Easy",
        f.affine_order,
        "Two pure functions are f(t)=a*t+b and g(t)=c*t+d. Compute f(g(x)) and g(f(x)) in that order. Function application is not generally commutative even when both functions are linear plus a constant. Use the supplied arguments without changing their bindings.",
        "Fields a,b,c,d,x: integers with absolute value<=1000000. Return [f(g(x)),g(f(x))]. All resulting magnitudes fit signed 64-bit range.",
        [
            ({"a": 2, "b": 1, "c": 3, "d": 4, "x": 5}, [39, 37]),
            ({"a": 1, "b": 0, "c": 1, "d": 0, "x": -7}, [-7, -7]),
            ({"a": 0, "b": 3, "c": 2, "d": 1, "x": 9}, [3, 7]),
            ({"a": -1, "b": 0, "c": 1, "d": 2, "x": 4}, [-6, -2]),
        ],
        [
            "Evaluate the inner function first.",
            "Retain both function definitions rather than replacing one result for both compositions.",
            "Return a*(c*x+d)+b, then c*(a*x+b)+d.",
        ],
        "Theta(1) bounded-word arithmetic",
        "Theta(1)",
        [
            "There are four scalar function evaluations with fixed arithmetic.",
            "No numeric input controls a repetition count.",
            "Both returned numbers and all local scalar bindings occupy constant space.",
        ],
    ),
    make(
        "functions-copy-update",
        "Return an update without changing the caller",
        "Easy",
        f.copied_update,
        "Implement an update helper that returns a changed sequence while preserving the caller’s original sequence. The result reports both values so aliasing mistakes are visible. Assigning a second name to the same mutable list is not a copy; a write through either name would affect the reported original.",
        "Fields values: 1..1000 integers with absolute value<=1000000; index: valid zero-based position; replacement: integer with absolute value<=1000000. Return {original,updated}, with only updated[index] replaced and original unchanged.",
        [
            ({"values": [1, 2, 3], "index": 1, "replacement": 9}, {"original": [1, 2, 3], "updated": [1, 9, 3]}),
            ({"values": [5], "index": 0, "replacement": 5}, {"original": [5], "updated": [5]}),
            ({"values": [0, -1], "index": 0, "replacement": 7}, {"original": [0, -1], "updated": [7, -1]}),
            ({"values": [2, 2], "index": 1, "replacement": 0}, {"original": [2, 2], "updated": [2, 0]}),
        ],
        [
            "Separate an object copy from an additional reference to that object.",
            "Copy the sequence before assigning the selected element.",
            "Return the unchanged input sequence and independent updated sequence; scalar element values need no recursive object copy here.",
        ],
        "Theta(n) copying",
        "Theta(n) updated sequence beyond stored input",
        [
            "Preserving all n positions in a new sequence requires copying n scalar entries.",
            "Changing one selected entry is constant work after that copy.",
            "Input elements are integers, so a shallow sequence copy is sufficient for this stated contract.",
        ],
    ),
    make(
        "functions-fold-direction",
        "Fold a non-associative callback",
        "Easy",
        f.directional_fold,
        "The combine callback is combine(left,right)=2*left+right. Compute both a left fold and a right fold over the same sequence using the supplied initial value. Because the callback is not associative, parenthesization and which argument receives the accumulator matter. Do not implement both folds as the same forward loop.",
        "Fields values: at most 50 integers in [-1000,1000]; initial: integer in [-1000,1000]. left is combine(...combine(combine(initial,x0),x1)...,xn-1); right is combine(x0,combine(x1,...combine(xn-1,initial))). Empty folds equal initial. Return {left,right}.",
        [
            ({"values": [1, 2], "initial": 0}, {"left": 4, "right": 6}),
            ({"values": [], "initial": 7}, {"left": 7, "right": 7}),
            ({"values": [3], "initial": 2}, {"left": 7, "right": 8}),
            ({"values": [-1, 2], "initial": 1}, {"left": 4, "right": 3}),
        ],
        [
            "For the left fold, place the accumulator in the first callback position.",
            "For the right fold, iterate backward and place the accumulator second.",
            "Trace combine(combine(0,1),2)=4 versus combine(1,combine(2,0))=6.",
        ],
        "Theta(n) callback evaluations",
        "Theta(1) fold accumulators beyond input",
        [
            "Each fold makes exactly n callback invocations.",
            "The shown implementation iterates over input in both directions without constructing a reversed copy.",
            "Only two scalar accumulators are retained; the stated length/value bounds keep results within signed 64-bit range.",
        ],
    ),
    make(
        "functions-predicate",
        "Partition through a pure predicate",
        "Easy",
        f.predicate_partition,
        "Use an accepts(value) predicate that returns whether value<threshold to split a sequence. Preserve input order separately in accepted and rejected outputs, and do not mutate the input. The threshold belongs to the predicate’s surrounding contract; equality is rejected because the comparison is strict.",
        "Fields values: at most 10000 integers with absolute value<=1000000; threshold in the same range. Return {passed:[values<threshold],rejected:[values>=threshold]} with stable order and duplicate occurrences preserved.",
        [
            ({"values": [3, 1, 3, -1], "threshold": 3}, {"passed": [1, -1], "rejected": [3, 3]}),
            ({"values": [], "threshold": 0}, {"passed": [], "rejected": []}),
            ({"values": [1], "threshold": 1}, {"passed": [], "rejected": [1]}),
            ({"values": [0, 0], "threshold": 1}, {"passed": [0, 0], "rejected": []}),
        ],
        [
            "A predicate supplies a Boolean decision, not a new element value.",
            "Append each occurrence to exactly one output list.",
            "Invoke the same strict predicate for every value and avoid sorting either result.",
        ],
        "Theta(n)",
        "Theta(n) returned occurrences",
        [
            "Each input occurrence causes one predicate call and one append.",
            "The combined output lengths equal n, providing both a linear work and output-size bound.",
            "The original input remains unchanged; only predicate/loop state is constant auxiliary state.",
        ],
    ),
    make(
        "functions-binding",
        "Bind an explicit call contract",
        "Medium",
        f.bind_call,
        "Bind positional and named arguments to a declared ordered parameter list. Apply defaults only to still-unbound parameters. Reject duplicate assignment even when the repeated values agree. This is an explicitly specified language-neutral binding model; C does not acquire keyword arguments merely because this simulator supports them.",
        "Fields parameters: at most 30 unique names; defaults: map from any subset of those names to integers; positional: integer list; keywords: ordered [name,value] pairs, allowing repeats. Values have magnitude<=1000000, names<=20 lowercase characters. First reject excess positional arguments, then process keywords in order (unknown name before duplicate check), then fill defaults or reject the first missing parameter. Return {arguments:[values in parameter order]} or {error:'too many positional'|'unknown argument'|'duplicate argument'|'missing argument'}.",
        [
            (
                {"parameters": ["x", "y"], "defaults": {"y": 5}, "positional": [2], "keywords": []},
                {"arguments": [2, 5]},
            ),
            (
                {"parameters": ["x", "y"], "defaults": {}, "positional": [1], "keywords": [["y", 7]]},
                {"arguments": [1, 7]},
            ),
            (
                {"parameters": ["x"], "defaults": {}, "positional": [1], "keywords": [["x", 1]]},
                {"error": "duplicate argument"},
            ),
            (
                {"parameters": ["x"], "defaults": {}, "positional": [1, 2], "keywords": []},
                {"error": "too many positional"},
            ),
            (
                {"parameters": ["x"], "defaults": {}, "positional": [], "keywords": [["z", 2]]},
                {"error": "unknown argument"},
            ),
            ({"parameters": ["x"], "defaults": {}, "positional": [], "keywords": []}, {"error": "missing argument"}),
            (
                {"parameters": ["x"], "defaults": {}, "positional": [], "keywords": [["x", 1], ["x", 2]]},
                {"error": "duplicate argument"},
            ),
        ],
        [
            "Create positional bindings in declaration order.",
            "Keep a membership set of allowed names and reject a second binding of any already-bound name.",
            "After keyword processing, walk parameters once to apply defaults and produce the ordered argument vector.",
        ],
        "O(p+k) expected dictionary work",
        "O(p) bound parameter state and output",
        [
            "Indexing p parameter names and attaching positional values is linear in p.",
            "Each of k keywords performs expected constant-time validation and insertion.",
            "A final p-parameter pass fills defaults and assembles output without scanning the keyword list again.",
        ],
    ),
    make(
        "functions-call-multiplicity",
        "Count calls in a shared acyclic definition graph",
        "Medium",
        f.invocation_counts,
        "A function definition lists the helper calls executed by every invocation. Repeated child names mean repeated calls, and shared helpers are not memoized by the modeled program. Compute invocation counts without expanding the potentially exponential call tree. Use the acyclic definition graph to propagate multiplicities; do not confuse one definition with one execution.",
        "Fields definitions: map of 1..60 unique names to lists of at most four declared helper names, guaranteed acyclic; root: declared name. Every invocation executes every listed helper once in listed multiplicity. Return a map for reachable names only, including root count one. Counts are exact integers and may exceed 64 bits.",
        [
            ({"definitions": {"f": ["g", "g"], "g": ["h"], "h": []}, "root": "f"}, {"f": 1, "g": 2, "h": 2}),
            ({"definitions": {"f": [], "unused": []}, "root": "f"}, {"f": 1}),
            (
                {"definitions": {"f": ["g", "h"], "g": ["i"], "h": ["i"], "i": []}, "root": "f"},
                {"f": 1, "g": 1, "h": 1, "i": 2},
            ),
            ({"definitions": {"f": ["g", "g", "g"], "g": ["h", "h"], "h": []}, "root": "f"}, {"f": 1, "g": 3, "h": 6}),
        ],
        [
            "Find the reachable definition subgraph first.",
            "Process a parent before its reachable children, retaining duplicate edges in both indegrees and propagation.",
            "Each listed edge contributes the parent invocation count to that child; accumulate all incoming contributions before propagating the child.",
        ],
        "O(V+E) graph operations plus exact-count addition costs",
        "O(V+E) graph state plus count bits",
        [
            "Reachability and topological propagation inspect each reachable definition and listed edge a bounded number of times.",
            "Duplicate child entries are distinct call occurrences, so they must not be deduplicated.",
            "An expanded call tree may be exponential even though graph processing is linear; large multiplicities require more than a fixed machine-word count.",
        ],
        topics=("recursion",),
    ),
    make(
        "functions-overloads",
        "Resolve a declared conversion-cost overload model",
        "Medium",
        f.overload_choice,
        "Choose a candidate function under an explicit conversion-cost table. Exact type matches cost zero, int-to-real costs one, and conversion from any concrete type to parameter any costs two. No other conversions exist. Sum costs across parameters and report ambiguity when several candidates have the same minimum. This is a teaching model, not the overload rule of any particular language.",
        "Fields arguments: at most 20 types from int,real,text,bool; candidates: at most 200 objects {id,parameters}, unique IDs<=20 characters and parameter lists of at most 20 entries from those types or any. Ignore arity mismatches and unsupported conversions. Return {status:'ok',candidate,cost}, {status:'ambiguous',candidates:[sorted IDs],cost} or {status:'no-match'}.",
        [
            (
                {
                    "arguments": ["int"],
                    "candidates": [{"id": "generic", "parameters": ["any"]}, {"id": "wide", "parameters": ["real"]}],
                },
                {"status": "ok", "candidate": "wide", "cost": 1},
            ),
            ({"arguments": ["text"], "candidates": [{"id": "number", "parameters": ["int"]}]}, {"status": "no-match"}),
            (
                {
                    "arguments": ["int"],
                    "candidates": [{"id": "b", "parameters": ["any"]}, {"id": "a", "parameters": ["any"]}],
                },
                {"status": "ambiguous", "candidates": ["a", "b"], "cost": 2},
            ),
            (
                {"arguments": [], "candidates": [{"id": "empty", "parameters": []}]},
                {"status": "ok", "candidate": "empty", "cost": 0},
            ),
            (
                {
                    "arguments": ["int", "int"],
                    "candidates": [
                        {"id": "p", "parameters": ["real", "int"]},
                        {"id": "q", "parameters": ["int", "real"]},
                    ],
                },
                {"status": "ambiguous", "candidates": ["p", "q"], "cost": 1},
            ),
        ],
        [
            "Reject a candidate immediately on arity mismatch.",
            "Reject unsupported type pairs rather than assigning them an arbitrary large valid cost.",
            "Track every minimum-cost candidate, then sort only tied IDs for the specified output.",
        ],
        "O(cp+t log t) for c candidates, p arguments and t tied minima",
        "O(t) tied candidate output",
        [
            "At most p type pairs are checked per candidate.",
            "The tie list can contain c candidates and needs sorting when ambiguous.",
            "Only the current minimum cost and tied IDs need be retained beyond the input.",
        ],
    ),
    make(
        "functions-memo-cache",
        "Trace bounded memoization with eviction",
        "Medium",
        f.bounded_memo,
        "A pure helper computes square(x). Memoize results with a bounded least-recently-used cache and report hits, misses and final key order. A cached zero is a valid hit, not a falsey indication of absence. Capacity zero disables storage while preserving computation. Different arguments can have equal results and must still remain different cache keys.",
        "Fields capacity: integer 0..1000; requests: at most 10000 integers with absolute value<=1000000. Return {values:[squares],hits,misses,cache:[keys least to most recently used]}. Each hit refreshes recency; a miss inserts when capacity>0 and evicts the least recent key when necessary.",
        [
            (
                {"capacity": 2, "requests": [0, 1, 0, 2, 1]},
                {"values": [0, 1, 0, 4, 1], "hits": 1, "misses": 4, "cache": [2, 1]},
            ),
            ({"capacity": 0, "requests": [2, 2]}, {"values": [4, 4], "hits": 0, "misses": 2, "cache": []}),
            ({"capacity": 1, "requests": [-1, 1, -1]}, {"values": [1, 1, 1], "hits": 0, "misses": 3, "cache": [-1]}),
            ({"capacity": 3, "requests": [2, 2]}, {"values": [4, 4], "hits": 1, "misses": 1, "cache": [2]}),
            ({"capacity": 2, "requests": []}, {"values": [], "hits": 0, "misses": 0, "cache": []}),
        ],
        [
            "Membership and stored result truthiness answer different questions.",
            "Use an ordered map or a map plus linked recency list for efficient refresh/eviction.",
            "On every request append its result, and update exactly one of hits or misses.",
        ],
        "O(n) expected ordered-hash operations",
        "O(n+c) result output and capacity-c cache",
        [
            "Each request does a bounded number of expected constant-time cache operations.",
            "The helper’s scalar square is bounded-word work under the numeric limits.",
            "The returned n values are separate from the at-most-c retained memo entries.",
        ],
    ),
    make(
        "functions-short-circuit",
        "Observe short-circuit callback evaluation",
        "Medium",
        f.short_circuit,
        "Evaluate a Boolean expression while recording exactly which probe callbacks run. and evaluates its right operand only if the left is true; or evaluates the right only if the left is false. not evaluates its one child. Return the result and probe labels in actual evaluation order. Equal labels at different visited leaves still represent separate calls.",
        "Field expression is a valid one-key AST: {probe:[label,Boolean]}, {not:child}, {and:[left,right]} or {or:[left,right]}. At most 300 nodes, depth<=100, labels<=20 characters. Return {value:Boolean,probes:[labels]}; evaluate left before any needed right operand.",
        [
            (
                {"expression": {"and": [{"probe": ["a", False]}, {"probe": ["b", True]}]}},
                {"value": False, "probes": ["a"]},
            ),
            (
                {"expression": {"or": [{"probe": ["a", True]}, {"probe": ["b", False]}]}},
                {"value": True, "probes": ["a"]},
            ),
            ({"expression": {"not": {"probe": ["a", False]}}}, {"value": True, "probes": ["a"]}),
            (
                {
                    "expression": {
                        "and": [{"probe": ["a", True]}, {"or": [{"probe": ["b", False]}, {"probe": ["c", True]}]}]
                    }
                },
                {"value": True, "probes": ["a", "b", "c"]},
            ),
            (
                {"expression": {"and": [{"probe": ["z", True]}, {"probe": ["z", False]}]}},
                {"value": False, "probes": ["z", "z"]},
            ),
        ],
        [
            "Return a left operand’s decisive value without visiting the skipped subtree.",
            "Append a label only when its probe node is actually evaluated.",
            "A recursive evaluator mirrors the AST; do not eagerly evaluate both child values before selecting a Boolean operator.",
        ],
        "O(v) for v visited nodes, O(n) worst case",
        "O(d+p) recursion depth and p recorded probes",
        [
            "Each visited node performs constant work and no node is evaluated twice.",
            "Short-circuiting can skip entire subtrees; worst case visits all n nodes.",
            "The maximum live call chain contributes depth d, while probe logs contribute their own output storage.",
        ],
        topics=("recursion", "roadmap-loops-and-conditions"),
    ),
]

PROBLEMS.extend(
    [
        make(
            "functions-affine-iteration",
            "Fast-forward mutually dependent update functions",
            "Hard",
            f.affine_advance,
            "A vector of mutually dependent state functions updates simultaneously by next=matrix*state+offset modulo m. Compute the state after an enormous number of updates. Every coordinate must use the OLD vector, not partially updated coordinates. Compose the affine transformation by exponentiation rather than simulating every step or dividing by matrix-I, which may be singular.",
            "Fields matrix: k-by-k integer matrix, offset and state: length-k vectors, 1<=k<=8; steps: integer 0..1000000000000000000; modulus: integer 2..1000000000. Matrix/vector entries are in 0..modulus-1. Return the length-k state after exactly steps simultaneous updates, applying modulus to each coordinate. Zero steps returns the original state.",
            [
                ({"matrix": [[1, 1], [1, 0]], "offset": [0, 0], "state": [1, 0], "steps": 5, "modulus": 1000}, [8, 5]),
                ({"matrix": [[2]], "offset": [1], "state": [0], "steps": 3, "modulus": 100}, [7]),
                ({"matrix": [[3]], "offset": [4], "state": [5], "steps": 0, "modulus": 11}, [5]),
                ({"matrix": [[1]], "offset": [1], "state": [0], "steps": 1000000000000000000, "modulus": 7}, [1]),
                ({"matrix": [[0]], "offset": [3], "state": [9], "steps": 10, "modulus": 13}, [3]),
                ({"matrix": [[1, 0], [0, 1]], "offset": [2, 3], "state": [1, 4], "steps": 2, "modulus": 100}, [5, 10]),
            ],
            [
                "Add a constant-one coordinate so that an affine update becomes one augmented matrix multiplication.",
                "The augmented last row keeps that coordinate equal to one.",
                "Square the transformation for each exponent bit and apply it to the state vector only when that bit is set.",
            ],
            "O(k^2+k^3 log(steps+1)) modular arithmetic",
            "O(k^2) augmented matrices and vectors",
            [
                "Augmenting the transformation materializes a (k+1)-square matrix.",
                "Each exponent bit needs at most one cubic matrix product and one quadratic matrix-vector application.",
                "Binary reduction uses O(log(steps+1)) levels; zero steps still needs input/augmentation work, and simultaneously computed vectors avoid in-place dependency corruption.",
            ],
            topics=("recursion", "roadmap-loops-and-conditions"),
        ),
        make(
            "functions-capture-substitution",
            "Substitute without capturing free variables",
            "Hard",
            f.capture_avoiding,
            "Replace free occurrences of a target variable in a lambda-calculus AST. A replacement’s free variables must remain free: substituting y for x under lambda y requires renaming that binder first. Bound occurrences belong to their nearest matching lambda. This is structural substitution, not runtime evaluation, and demonstrates why textual replacement cannot safely implement lexical binding.",
            "Fields expression and replacement use one-key nodes {var:name}, {lambda:[name,body]}, {call:[function,argument]}; target is a name. Expression has at most 60 nodes, replacement at most 20, depth<=30, names match [a-z][a-z0-9]* and are at most 10 characters. Return the substituted AST. Do not rename a binder equal to target or a body with no free target. When capture would occur, choose the first unused name v0,v1,... considering ALL names in both original ASTs plus target and all names already generated. Allocate names in preorder, traverse calls left before right, and rename only occurrences bound by that binder, stopping at inner binders of the same old name. Inputs guarantee serialized output<=30000 characters.",
            [
                (
                    {
                        "expression": {"lambda": ["y", {"call": [{"var": "x"}, {"var": "y"}]}]},
                        "target": "x",
                        "replacement": {"var": "y"},
                    },
                    {"lambda": ["v0", {"call": [{"var": "y"}, {"var": "v0"}]}]},
                ),
                (
                    {"expression": {"lambda": ["x", {"var": "x"}]}, "target": "x", "replacement": {"var": "z"}},
                    {"lambda": ["x", {"var": "x"}]},
                ),
                (
                    {
                        "expression": {"call": [{"var": "x"}, {"var": "z"}]},
                        "target": "x",
                        "replacement": {"lambda": ["y", {"var": "y"}]},
                    },
                    {"call": [{"lambda": ["y", {"var": "y"}]}, {"var": "z"}]},
                ),
                (
                    {"expression": {"lambda": ["y", {"var": "z"}]}, "target": "x", "replacement": {"var": "y"}},
                    {"lambda": ["y", {"var": "z"}]},
                ),
                (
                    {
                        "expression": {"lambda": ["y", {"call": [{"var": "x"}, {"var": "y"}]}]},
                        "target": "x",
                        "replacement": {"call": [{"var": "y"}, {"var": "v0"}]},
                    },
                    {"lambda": ["v1", {"call": [{"call": [{"var": "y"}, {"var": "v0"}]}, {"var": "v1"}]}]},
                ),
                (
                    {
                        "expression": {"lambda": ["y", {"lambda": ["y", {"call": [{"var": "x"}, {"var": "y"}]}]}]},
                        "target": "x",
                        "replacement": {"var": "y"},
                    },
                    {"lambda": ["v0", {"lambda": ["v1", {"call": [{"var": "y"}, {"var": "v1"}]}]}]},
                ),
            ],
            [
                "Compute the replacement’s free-variable set and all reserved names first.",
                "A lambda binding the target blocks substitution in that subtree.",
                "If its binder could capture a replacement free variable, rename that binder’s own occurrences to a globally fresh name before continuing substitution.",
            ],
            "O(n^2+r+S) conservative work for expression size n, replacement size r and serialized output S",
            "O(n+r+S) including the emitted result",
            [
                "The reference recomputes free-variable sets of selected subtrees, giving a conservative quadratic source-tree bound.",
                "Bound-variable renaming follows lexical shadowing boundaries rather than changing every matching text token.",
                "Substitution may duplicate a replacement in the serialized tree, so output size S must be included even when internal immutable subtrees are shared.",
            ],
            topics=("recursion",),
        ),
    ]
)
