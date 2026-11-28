"""Original, individually specified foundation challenges; no difficulty variants."""

import json

from ..learning.chapter import program
from . import foundation_programs as f
from .problems import problem

TOPIC = "roadmap-programming-fundamentals"


def make(
    identity,
    title,
    difficulty,
    fn,
    description,
    rules,
    cases,
    hints,
    time,
    space,
    derivation,
    topics=(),
    kind="write",
    primary=TOPIC,
    helpers=(),
):
    def encode(value):
        return json.dumps(value, sort_keys=True, separators=(",", ":"))

    row = problem(
        "foundation-" + identity,
        title,
        difficulty,
        primary,
        title,
        description,
        "Read one JSON object from stdin using the named fields below; print one JSON result. Whitespace/key order do not affect comparison. "
        + rules,
        rules,
        [(encode(values) + "\n", encode(expected)) for values, expected in cases],
        hints,
        program(fn, helpers),
        time,
        space,
    )
    row["data"].update(
        checker="json",
        derivation=derivation,
        additional_topics=list(topics),
        exercise_type=kind,
        difficulty_basis="Local expected reasoning and implementation complexity; advanced interpreter/representation challenges require the explicitly stated prerequisites, not an official platform rating.",
    )
    return row


PROBLEMS = [
    make(
        "duration",
        "Decompose a duration",
        "Easy",
        f.split_duration,
        "Convert a nonnegative duration into complete days, hours, minutes and remaining seconds. A day is exactly 86400 seconds in this exercise; calendar dates, time zones and leap seconds are outside the contract. Each remainder must stay within the next unit’s range.",
        "Field seconds: integer 0..1000000000000. Return [days,hours,minutes,seconds], with hours<24 and minutes,seconds<60.",
        [
            ({"seconds": 90061}, [1, 1, 1, 1]),
            ({"seconds": 0}, [0, 0, 0, 0]),
            ({"seconds": 86400}, [1, 0, 0, 0]),
            ({"seconds": 59}, [0, 0, 0, 59]),
            ({"seconds": 3600}, [0, 1, 0, 0]),
        ],
        [
            "Divide by the largest unit first.",
            "Carry only the remainder to the next unit.",
            "Use successive divmod operations by 86400,3600 and 60.",
        ],
        "Theta(1) bounded-word arithmetic",
        "Theta(1) result and scalar state",
        [
            "Three quotient/remainder operations process a fixed number of units.",
            "Their count is independent of how many seconds are represented.",
            "Four output coordinates and a fixed number of intermediate words give constant space.",
        ],
    ),
    make(
        "interval-contract",
        "Overlap under a half-open contract",
        "Easy",
        f.overlap_length,
        "Two intervals include their left endpoints and exclude their right endpoints. Return the length of their intersection. Touching endpoints do not produce positive overlap, and an interval with equal endpoints is empty. The result is a length, not a count of all encoded endpoints.",
        "Fields left and right: [start,end] integer pairs with -1000000<=start<=end<=1000000. Return the nonnegative intersection length.",
        [
            ({"left": [1, 5], "right": [3, 8]}, 2),
            ({"left": [1, 3], "right": [3, 6]}, 0),
            ({"left": [2, 2], "right": [0, 9]}, 0),
            ({"left": [-4, 1], "right": [-2, 0]}, 2),
            ({"left": [0, 10], "right": [0, 10]}, 10),
        ],
        [
            "The intersection starts at the later start.",
            "It ends at the earlier end, if that end lies after the start.",
            "Clamp min(ends)-max(starts) to zero.",
        ],
        "Theta(1)",
        "Theta(1)",
        [
            "A fixed number of min/max comparisons finds both boundaries.",
            "One subtraction and clamp compute the length.",
            "No points or coordinate-sized arrays are enumerated.",
        ],
    ),
    make(
        "range-classifier",
        "Classify an inclusive range",
        "Easy",
        f.classify_value,
        "A validation rule classifies one integer as below, inside or above an inclusive permitted range. Both endpoints belong inside. Implement the mutually exclusive branches, preserving the distinction between a validation result and changing the candidate to fit the range.",
        "Fields value,low,high are integers in [-1000000000,1000000000], low<=high. Return exactly below, inside or above as a JSON string.",
        [
            ({"value": 5, "low": 5, "high": 9}, "inside"),
            ({"value": 10, "low": 5, "high": 9}, "above"),
            ({"value": -1, "low": 0, "high": 0}, "below"),
            ({"value": 0, "low": 0, "high": 0}, "inside"),
            ({"value": 9, "low": 5, "high": 9}, "inside"),
        ],
        [
            "Check values strictly below the lower endpoint.",
            "Then check values strictly above the upper endpoint.",
            "Every remaining value satisfies both inclusive bounds.",
        ],
        "Theta(1)",
        "Theta(1)",
        [
            "At most two comparisons are required.",
            "The candidate’s magnitude does not create more iterations.",
            "A fixed classification string is returned without allocating a range.",
        ],
    ),
    make(
        "check-digit",
        "Append a decimal check digit",
        "Easy",
        f.check_digit,
        "Append one decimal digit so that the sum of the original digits and the appended digit is divisible by ten. Leading zeros are significant input characters but contribute zero. Return the smallest valid digit from zero through nine; this is a checksum exercise, not a cryptographic integrity guarantee.",
        "Field digits: 0..10000 ASCII decimal digit characters, possibly empty. Return one integer digit 0..9.",
        [
            ({"digits": "123"}, 4),
            ({"digits": ""}, 0),
            ({"digits": "000"}, 0),
            ({"digits": "99"}, 2),
            ({"digits": "55"}, 0),
        ],
        [
            "Only the digit sum modulo ten matters.",
            "A sum already divisible by ten needs appended digit zero.",
            "Return (-sum_of_digits) modulo ten, normalized into 0..9.",
        ],
        "Theta(n) for n digit characters",
        "Theta(1) accumulator besides input",
        [
            "Each of n characters contributes one bounded digit.",
            "A running sum or remainder uses constant scan state.",
            "One final modulo selects a digit; it does not require searching ten-digit combinations.",
        ],
    ),
]

PROBLEMS.extend(
    [
        make(
            "rational-rounding",
            "Round a rational value without floats",
            "Medium",
            f.round_ratio,
            "Round an exact rational number to the nearest integer, with halfway values rounded away from zero. The algorithm must preserve large integer inputs and must not route through binary floating point. Negative input and a remainder exactly half the denominator are separate boundary cases; Python’s built-in round uses a different halfway convention.",
            "Fields numerator: integer with absolute value<=1000000000000000000; denominator: integer 1..1000000000. Return the nearest integer with ties away from zero.",
            [
                ({"numerator": 5, "denominator": 2}, 3),
                ({"numerator": -5, "denominator": 2}, -3),
                ({"numerator": 4, "denominator": 3}, 1),
                ({"numerator": -4, "denominator": 3}, -1),
                ({"numerator": 0, "denominator": 7}, 0),
                ({"numerator": 999999999999999999, "denominator": 1}, 999999999999999999),
            ],
            [
                "Separate the sign from the nonnegative magnitude.",
                "Compare twice the remainder with the positive denominator.",
                "Divide the absolute numerator, increment its quotient exactly when 2*remainder>=denominator, then restore the sign.",
            ],
            "Theta(1) under the bounded integer-word model",
            "Theta(1)",
            [
                "One integer quotient/remainder computation replaces a floating conversion.",
                "One comparison decides whether the magnitude increases.",
                "Only a fixed number of bounded integers are retained; arbitrary-precision division would need a bit-cost analysis.",
            ],
            topics=("roadmap-variables-and-data-types",),
        ),
        make(
            "quoted-fields",
            "Parse quoted fields with an explicit grammar",
            "Medium",
            f.quoted_fields,
            "Parse one record into fields separated by commas. A field is either unquoted text containing neither comma nor quote, or a quoted field whose internal quote is doubled. Commas inside quoted fields are data. A closing quote must be followed by a comma or the end. Spaces are preserved, never trimmed. This deliberately restricted grammar is not a claim to implement every CSV dialect.",
            "Field text: 0..10000 ASCII printable characters, no newline. Return an array of decoded fields. Empty text is one empty field. An unclosed quote, quote in plain text, or character after a closing quote returns {error:'invalid fields'}.",
            [
                ({"text": 'a,"b,c",d'}, ["a", "b,c", "d"]),
                ({"text": '"a""b",'}, ['a"b', ""]),
                ({"text": ""}, [""]),
                ({"text": '"a"x'}, {"error": "invalid fields"}),
                ({"text": 'a"b'}, {"error": "invalid fields"}),
                ({"text": '"unclosed'}, {"error": "invalid fields"}),
                ({"text": " , "}, [" ", " "]),
            ],
            [
                "Track whether you are at a field start, inside plain text, inside quotes, or just after a closing quote.",
                "A doubled quote inside quoted mode appends one quote and advances past both characters.",
                "Only an unquoted comma ends a field; reject any non-comma character after a quoted field closes.",
            ],
            "Theta(n) character processing",
            "O(n) decoded output and field buffer",
            [
                "The cursor advances monotonically and consumes each input character at most once.",
                "Each character contributes to at most one output field; joining all field buffers copies O(n) characters in total.",
                "State is constant, while decoded strings and their field list require O(n) storage.",
            ],
        ),
        make(
            "bounded-decoding",
            "Decode runs under a resource contract",
            "Medium",
            f.bounded_decode,
            "Decode a sequence of positive decimal counts followed by a colon and one lowercase letter, such as 3:a2:b. Concatenate repeated letters in order. Detect malformed syntax and check the output limit before allocating each run. A tiny encoded request can otherwise demand an excessive output, so the resource bound is part of correctness rather than a formatting detail.",
            "Fields encoded: 0..10000 characters; each count has at most nine digits, no leading zero and is positive; limit: 0..100000. Return the decoded string. Invalid grammar returns {error:'invalid encoding'}; a syntactically valid run exceeding remaining output capacity returns {error:'output limit'}. Validation proceeds left to right, so the first detected error wins.",
            [
                ({"encoded": "3:a2:b", "limit": 5}, "aaabb"),
                ({"encoded": "", "limit": 0}, ""),
                ({"encoded": "2:a", "limit": 1}, {"error": "output limit"}),
                ({"encoded": "0:a", "limit": 9}, {"error": "invalid encoding"}),
                ({"encoded": "01:b", "limit": 9}, {"error": "invalid encoding"}),
                ({"encoded": "2:a1:", "limit": 5}, {"error": "invalid encoding"}),
            ],
            [
                "Read all count digits before requiring a colon and one lowercase symbol.",
                "Compare current_length+count against limit before creating a repeated string.",
                "Store decoded chunks and join once rather than repeatedly copying a growing prefix.",
            ],
            "O(n+L) for n encoded characters and L produced characters",
            "O(L+n) chunks and decoded output",
            [
                "Parsing visits each encoded character a bounded number of times.",
                "Producing accepted chunks and the final join copies O(L) output characters.",
                "Count arithmetic is bounded to nine digits, and over-limit runs are rejected before allocation.",
            ],
        ),
        make(
            "ordered-ledger",
            "Apply ordered balance changes atomically",
            "Medium",
            f.apply_ledger,
            "Process credits and debit requests in the given order. Credits always succeed. A debit succeeds only if the current balance covers its amount; a rejected debit changes nothing. Return the final balance and one acceptance Boolean per event. Summing all deltas first is wrong because an earlier debit cannot use a later credit.",
            "Fields opening: integer 0..1000000; events: at most 1000 [operation,amount] pairs, operation credit or debit, amount integer 0..1000000. Return {balance,accepted}, preserving event order.",
            [
                (
                    {"opening": 5, "events": [["debit", 7], ["credit", 4], ["debit", 7]]},
                    {"balance": 2, "accepted": [False, True, True]},
                ),
                ({"opening": 0, "events": []}, {"balance": 0, "accepted": []}),
                ({"opening": 5, "events": [["debit", 5], ["debit", 1]]}, {"balance": 0, "accepted": [True, False]}),
                ({"opening": 0, "events": [["debit", 0], ["credit", 0]]}, {"balance": 0, "accepted": [True, True]}),
                (
                    {"opening": 1, "events": [["credit", 2], ["credit", 3], ["debit", 4]]},
                    {"balance": 2, "accepted": [True, True, True]},
                ),
            ],
            [
                "Maintain the invariant that balance reflects exactly the accepted processed prefix.",
                "Check a debit before mutating balance.",
                "Append a Boolean for every event, including rejected and zero-amount operations.",
            ],
            "Theta(n) for n events",
            "Theta(n) acceptance output; Theta(1) balance state",
            [
                "Each event is inspected and processed once.",
                "A fixed number of comparisons/updates implements either operation.",
                "The balance is scalar but retaining one acceptance result per request costs linear output storage.",
            ],
        ),
        make(
            "reshape-contract",
            "Reshape without losing order",
            "Medium",
            f.reshape,
            "Interpret a flat sequence as a row-major matrix of the requested shape. Every value must appear exactly once in the same row-major order. Reject a shape whose required element count differs from the input. Zero dimensions are allowed and have observable structure: three rows and zero columns produces three empty rows, while zero rows produces an empty outer array.",
            "Fields rows,columns: integers 0..100; values: at most 10000 integers with absolute value<=1000000. Return the nested matrix, or {error:'shape mismatch'} when rows*columns differs from len(values).",
            [
                ({"rows": 2, "columns": 3, "values": [1, 2, 3, 4, 5, 6]}, [[1, 2, 3], [4, 5, 6]]),
                ({"rows": 3, "columns": 0, "values": []}, [[], [], []]),
                ({"rows": 0, "columns": 5, "values": []}, []),
                ({"rows": 2, "columns": 2, "values": [1, 2, 3]}, {"error": "shape mismatch"}),
                ({"rows": 1, "columns": 2, "values": [-1, 7]}, [[-1, 7]]),
            ],
            [
                "Check the required product before copying values.",
                "Row i occupies the half-open flat interval [i*columns,(i+1)*columns).",
                "Preserve the requested outer row count even when every row is empty.",
            ],
            "Theta(rows+rows*columns) when shape is valid",
            "Theta(rows+rows*columns) returned structure",
            [
                "Valid output materializes one list per row and copies each value once.",
                "The row-list overhead remains when columns is zero, so O(rows*columns) alone misses that boundary.",
                "An invalid shape is rejected after a constant-time length/product check on the already parsed input.",
            ],
        ),
    ]
)

PROBLEMS.extend(
    [
        make(
            "integer-interpreter",
            "Evaluate an integer expression language",
            "Hard",
            f.expression_value,
            "Build an evaluator for integer literals, unary plus/minus, parentheses, multiplication, truncating integer division and addition/subtraction. Multiplication and // bind more tightly than binary +/-. Operators at the same binary precedence associate left to right; unary signs bind to the following atom. Reject malformed expressions without using eval. This advanced extension requires recursive-descent parsing and exact signed quotient reasoning.",
            "Field expression: 1..2000 ASCII characters, with spaces allowed between tokens. Literals contain ASCII digits and are at most 1000000000; unary/parenthesis nesting<=100. Every intermediate valid result has absolute value<=1000000000000000000. Return {value:integer}; malformed grammar returns {error:'invalid expression'}, division by zero returns {error:'division by zero'}. Division truncates toward zero. Inputs never combine a syntax error with a division-by-zero subexpression, so error precedence is unambiguous.",
            [
                ({"expression": "(2+3)*4-7//2"}, {"value": 17}),
                ({"expression": "-7//2"}, {"value": -3}),
                ({"expression": "1--2*3"}, {"value": 7}),
                ({"expression": "2(3)"}, {"error": "invalid expression"}),
                ({"expression": "1//0"}, {"error": "division by zero"}),
                ({"expression": "(1+2"}, {"error": "invalid expression"}),
                ({"expression": "12 34"}, {"error": "invalid expression"}),
                ({"expression": "---2"}, {"value": -2}),
            ],
            [
                "Separate tokenization from the grammar; never concatenate whitespace-separated numbers.",
                "Use an atom parser, then a multiply/divide parser, then an add/subtract parser.",
                "Compute abs(left)//abs(right) and restore the quotient sign; after parsing require every token to be consumed.",
            ],
            "O(n) tokenization and parsing under bounded integer arithmetic",
            "O(n+d) tokens and recursion frames, d<=100",
            [
                "Token matching starts at the current position without copying the remaining suffix.",
                "Every token is consumed by one grammar production and constant-precedence control work.",
                "Retained tokens are linear in source length; nested parentheses/unary calls add depth-dependent stack storage.",
            ],
            topics=("roadmap-functions", "recursion"),
        ),
        make(
            "bounded-machine",
            "Run a machine with an exact step budget",
            "Hard",
            f.assembly_run,
            "Implement a deterministic two-register machine with a program counter. Instructions are set, add, jnz and print. A jump changes the program counter relative to its CURRENT position when the named register is nonzero. Stop when the counter leaves the program or when the budget is exhausted. A machine halting exactly on its last allowed step is halted, not exhausted. This requires an explicit interpreter state and careful termination ordering.",
            "Fields program: at most 200 instructions; budget: integer 0..10000. Registers a,b initially zero. Instructions are [set,r,v],[add,r,v],[jnz,r,offset] or [print,r], r in {a,b}, |v|<=1000000, |offset|<=200. Print appends a register value; every executed instruction costs one step. Return {registers:{a,b},output:[...],steps,status}, status halted or budget-exhausted. A counter outside [0,len(program)) halts. Nonjump instructions advance by one.",
            [
                (
                    {"program": [["set", "a", 2], ["print", "a"], ["add", "a", -1], ["jnz", "a", -2]], "budget": 20},
                    {"registers": {"a": 0, "b": 0}, "output": [2, 1], "steps": 7, "status": "halted"},
                ),
                (
                    {"program": [], "budget": 0},
                    {"registers": {"a": 0, "b": 0}, "output": [], "steps": 0, "status": "halted"},
                ),
                (
                    {"program": [["set", "a", 1], ["jnz", "a", 0]], "budget": 4},
                    {"registers": {"a": 1, "b": 0}, "output": [], "steps": 4, "status": "budget-exhausted"},
                ),
                (
                    {"program": [["print", "b"]], "budget": 1},
                    {"registers": {"a": 0, "b": 0}, "output": [0], "steps": 1, "status": "halted"},
                ),
                (
                    {"program": [["set", "a", -1], ["jnz", "a", -10]], "budget": 2},
                    {"registers": {"a": -1, "b": 0}, "output": [], "steps": 2, "status": "halted"},
                ),
                (
                    {"program": [["print", "a"]], "budget": 0},
                    {"registers": {"a": 0, "b": 0}, "output": [], "steps": 0, "status": "budget-exhausted"},
                ),
            ],
            [
                "Store pc, two registers, output and executed-step count explicitly.",
                "Choose next_pc=pc+1 first, then replace it only for a taken jump.",
                "After the loop inspect whether pc is outside the program before labeling a run budget-exhausted.",
            ],
            "O(s) execution for s<=budget executed instructions",
            "O(p) printed output; O(1) interpreter state beyond stored program",
            [
                "Each instruction performs a bounded amount of register/control work.",
                "The step budget bounds even a nonterminating source program.",
                "At most one value is appended per instruction, so output storage is bounded by executed prints.",
            ],
            topics=("roadmap-loops-and-conditions",),
        ),
        make(
            "compressed-character",
            "Index a nested repeated sequence",
            "Hard",
            f.repeated_character,
            "Find one character in a nested repetition encoding without expanding its potentially enormous result. A sequence contains lowercase letters and positive-count bracketed sequences. For example, 2[ab3[c]]x expands to abcccabcccx. The requested index refers to the expanded sequence. This advanced extension requires recursive structure, capped length arithmetic and rank selection rather than output-sized allocation.",
            "Fields encoded: valid grammar with at most 1000 ASCII characters, nesting<=100, repetition counts 1..1000000000; an empty sequence or empty bracket body is allowed. index: integer 0..1000000000000000000, zero based. Return the character as a JSON string, or null when index is outside the expansion. Do not materialize the expansion.",
            [
                ({"encoded": "2[ab3[c]]x", "index": 5}, "a"),
                ({"encoded": "1000000000[a]", "index": 999999999}, "a"),
                ({"encoded": "1000000000[a]", "index": 1000000000}, None),
                ({"encoded": "3[]b", "index": 0}, "b"),
                ({"encoded": "", "index": 0}, None),
                ({"encoded": "2[a2[b]]", "index": 4}, "b"),
                ({"encoded": "2[1000000000[a]b]", "index": 1000000000}, "b"),
            ],
            [
                "Store a structural representation and expanded lengths capped at index+1.",
                "Skip whole sequence parts by subtracting their lengths.",
                "Inside a repeated part, reduce the rank modulo the child length and descend; a capped length greater than the rank is already sufficient.",
            ],
            "O(n) parsing and selected-path navigation with bounded rank arithmetic",
            "O(n+d) structure and parsing stack",
            [
                "The parser visits each encoded character and creates O(n) structural nodes.",
                "Length saturation at index+1 prevents unbounded expanded-length arithmetic while preserving all comparisons needed for this rank.",
                "Navigation scans sibling lists on one descending path; their nodes are disjoint, and no expanded output is allocated.",
            ],
            topics=("recursion",),
        ),
        make(
            "nested-state",
            "Commit and roll back nested state",
            "Hard",
            f.transaction_log,
            "Implement a named integer store with nested undo scopes. begin opens a scope; rollback restores its entry state; commit keeps changes but must preserve enough history for an outer rollback. Reads observe the current visible state. An inner commit does not make its writes immune to a later outer rollback. Use per-scope first-write journals rather than copying the whole store for every begin.",
            "Field events: at most 2000 operations, nesting<=50. Operations: [begin],[commit],[rollback],[set,name,value],[unset,name],[get,name]. Names are nonempty lowercase strings<=20 characters; values are integers with absolute value<=1000000. Missing get returns null. Commit/rollback without a scope records the operation’s zero-based index in errors and does nothing. Return {state,reads,errors,depth}; unclosed scopes remain visible and are not auto-committed.",
            [
                (
                    {
                        "events": [
                            ["set", "x", 1],
                            ["begin"],
                            ["set", "x", 2],
                            ["begin"],
                            ["set", "x", 3],
                            ["commit"],
                            ["get", "x"],
                            ["rollback"],
                            ["get", "x"],
                        ]
                    },
                    {"state": {"x": 1}, "reads": [3, 1], "errors": [], "depth": 0},
                ),
                ({"events": []}, {"state": {}, "reads": [], "errors": [], "depth": 0}),
                (
                    {"events": [["begin"], ["set", "x", 1], ["unset", "x"], ["rollback"], ["get", "x"]]},
                    {"state": {}, "reads": [None], "errors": [], "depth": 0},
                ),
                (
                    {"events": [["commit"], ["rollback"], ["get", "z"]]},
                    {"state": {}, "reads": [None], "errors": [0, 1], "depth": 0},
                ),
                (
                    {
                        "events": [
                            ["set", "x", 7],
                            ["begin"],
                            ["unset", "x"],
                            ["begin"],
                            ["set", "x", 9],
                            ["rollback"],
                            ["get", "x"],
                            ["commit"],
                            ["get", "x"],
                        ]
                    },
                    {"state": {}, "reads": [None, None], "errors": [], "depth": 0},
                ),
                ({"events": [["begin"], ["set", "x", 4]]}, {"state": {"x": 4}, "reads": [], "errors": [], "depth": 1}),
            ],
            [
                "Record a key’s previous value only on its first write in the current scope.",
                "A rollback replays that scope’s journal; absence needs a marker distinct from every integer value.",
                "When committing a child journal into a parent, retain an existing parent entry instead of overwriting the older undo value.",
            ],
            "O(nD) worst-case journal propagation for n operations and nesting D",
            "O(n) live store, journals and collected results",
            [
                "Ordinary updates/read checks are expected O(1) dictionary work.",
                "A key’s undo record can propagate across up to D enclosing commits, giving O(nD) worst work rather than claiming every commit is constant.",
                "First-write records retained across active scopes originate from writes; committing releases the child journal, keeping live journal entries linear in operations.",
            ],
        ),
        make(
            "dataflow",
            "Evaluate a shared dependency computation",
            "Hard",
            f.dataflow_value,
            "Evaluate a named computation whose nodes can share dependencies. Constants supply values; add, sub and mul nodes refer to two other node IDs. Evaluate only ancestors of the requested output, cache each completed result and distinguish a dependency cycle from ordinary sharing. An invalid unreachable component must not invalidate an independent requested output. This advanced extension requires graph traversal, function contracts and memoization.",
            "Fields nodes: at most 200 uniquely named nodes; output: requested node ID. A const node is {id,op:'const',value}; an arithmetic node is {id,op:'add'|'sub'|'mul',args:[left_id,right_id]}. Names are lowercase strings<=20 characters. Constants have absolute value<=1000000 and valid intermediate results<=1000000000000000000 in magnitude. Return {value:integer}, {error:'cycle'} or {error:'missing input'}. Tests never contain both a reachable cycle and a reachable missing input.",
            [
                (
                    {
                        "nodes": [
                            {"id": "a", "op": "const", "value": 2},
                            {"id": "b", "op": "const", "value": 3},
                            {"id": "c", "op": "add", "args": ["a", "b"]},
                        ],
                        "output": "c",
                    },
                    {"value": 5},
                ),
                (
                    {
                        "nodes": [
                            {"id": "a", "op": "const", "value": 2},
                            {"id": "b", "op": "add", "args": ["a", "a"]},
                            {"id": "c", "op": "mul", "args": ["b", "b"]},
                            {"id": "d", "op": "sub", "args": ["c", "a"]},
                        ],
                        "output": "d",
                    },
                    {"value": 14},
                ),
                (
                    {
                        "nodes": [
                            {"id": "a", "op": "add", "args": ["b", "b"]},
                            {"id": "b", "op": "add", "args": ["a", "a"]},
                        ],
                        "output": "a",
                    },
                    {"error": "cycle"},
                ),
                (
                    {"nodes": [{"id": "a", "op": "add", "args": ["lost", "lost"]}], "output": "a"},
                    {"error": "missing input"},
                ),
                (
                    {
                        "nodes": [{"id": "x", "op": "const", "value": 7}, {"id": "y", "op": "add", "args": ["y", "y"]}],
                        "output": "x",
                    },
                    {"value": 7},
                ),
                ({"nodes": [], "output": "none"}, {"error": "missing input"}),
            ],
            [
                "Track unvisited, currently evaluating and completed nodes separately.",
                "Encountering a currently evaluating node is a cycle; encountering a completed node is safe reuse.",
                "Index definitions once, recursively evaluate only the target ancestors and memoize each successfully completed arithmetic result.",
            ],
            "O(V+E_r) expected dictionary/traversal work",
            "O(V+d) definitions, memo and recursion frames",
            [
                "Indexing all V supplied definitions costs O(V).",
                "Each reachable node is completed once and each reachable dependency edge E_r is followed a bounded number of times.",
                "The index/memo occupy O(V); the maximum active dependency path contributes d<=V call frames.",
            ],
            topics=("roadmap-functions", "recursion"),
        ),
    ]
)
