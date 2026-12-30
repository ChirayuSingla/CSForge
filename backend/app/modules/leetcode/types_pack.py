"""Representation practice: each task has its own contract and counterexamples."""

from . import type_programs as f
from .foundation_pack import make as base_make

TOPIC = "roadmap-variables-and-data-types"


def make(*args, **kwargs):
    return base_make(*args, primary=TOPIC, **kwargs)


PROBLEMS = [
    make(
        "types-signed-pattern",
        "Decode a signed bit pattern",
        "Easy",
        f.signed_decode,
        "Interpret an unsigned bit pattern as a two’s-complement signed integer of the specified width. The input pattern already fits that width. Do not confuse decoding a representation with checking whether the original positive integer fits a signed type: a set sign bit changes the interpretation.",
        "Fields width: 1..63; bits: integer 0..2^width-1. Return the signed integer represented by those exact width bits.",
        [
            ({"width": 8, "bits": 255}, -1),
            ({"width": 8, "bits": 127}, 127),
            ({"width": 8, "bits": 128}, -128),
            ({"width": 1, "bits": 1}, -1),
            ({"width": 63, "bits": 0}, 0),
        ],
        [
            "Inspect bit width-1, the sign position.",
            "Unsigned and signed interpretations agree when that bit is zero.",
            "When it is one, subtract 2^width from the unsigned pattern.",
        ],
        "Theta(1) bounded-width operations",
        "Theta(1)",
        [
            "One mask test selects the representation case.",
            "At most one bounded integer subtraction changes the interpretation.",
            "No string of width binary characters or lookup table is needed.",
        ],
    ),
    make(
        "types-little-endian",
        "Assemble little-endian bytes",
        "Easy",
        f.little_endian,
        "Assemble an unsigned integer from bytes whose first entry is least significant. Each byte contributes its value times a distinct power of 256. Return the exact integer, including values above the signed 64-bit maximum. A decimal approximation or a signed reinterpretation would change the contract.",
        "Field bytes: zero to eight integer values in 0..255, least significant first. Return an exact nonnegative integer; an empty byte array represents zero.",
        [
            ({"bytes": [1, 2]}, 513),
            ({"bytes": []}, 0),
            ({"bytes": [255]}, 255),
            ({"bytes": [0, 1]}, 256),
            ({"bytes": [255] * 8}, 18446744073709551615),
        ],
        [
            "Byte i contributes byte[i]*256^i.",
            "Use an unsigned or arbitrary-precision representation capable of the full result.",
            "Shift byte i left by 8*i bits and combine the nonoverlapping contributions.",
        ],
        "Theta(b) for b<=8 bytes",
        "Theta(1) bounded result state",
        [
            "Every byte is read once and assigned to its own eight-bit region.",
            "The output is at most 64 bits even when it exceeds signed-long range.",
            "The accumulator uses a fixed bounded representation under this contract.",
        ],
    ),
    make(
        "types-fixed-money",
        "Parse exact decimal cents",
        "Easy",
        f.decimal_cents,
        "Convert a signed decimal amount with exactly two fractional digits into integer cents without a floating-point conversion. Preserve sign and leading-zero meaning; negative zero becomes integer zero. This is a parsing contract for exact fixed-point input, not a request to round arbitrary decimal values.",
        r"Field text matches [+-]?[0-9]+\.[0-9]{2}, with one to twelve whole-part digits. Return signed integer cents. Inputs contain no spaces or exponent notation.",
        [
            ({"text": "12.34"}, 1234),
            ({"text": "-0.05"}, -5),
            ({"text": "+0002.00"}, 200),
            ({"text": "-0.00"}, 0),
            ({"text": "999999999999.99"}, 99999999999999),
        ],
        [
            "Separate the optional sign before splitting on the decimal point.",
            "The two fractional digits already name whole cents.",
            "Compute 100*whole+fraction using integers and apply the sign once.",
        ],
        "Theta(d) for d decimal characters",
        "O(d) parsed substrings; bounded integer arithmetic",
        [
            "Parsing inspects the digit string and its two fractional positions.",
            "The fixed two-place scale avoids binary floating-point rounding.",
            "The reference stores split substrings; all resulting integer magnitudes remain within the explicit decimal bound.",
        ],
    ),
    make(
        "types-min-width",
        "Choose an unsigned storage width",
        "Easy",
        f.minimum_width,
        "Find the smallest positive number of bits that can represent a nonnegative integer in ordinary unsigned binary. Zero still receives one bit. This is a representation-width question, so using decimal digit count or adding a sign bit gives the wrong answer.",
        "Field value: integer 0..1000000000000000000. Return minimum positive width w such that value<2^w.",
        [({"value": 8}, 4), ({"value": 0}, 1), ({"value": 7}, 3), ({"value": 1}, 1), ({"value": 1024}, 11)],
        [
            "Locate the highest set bit.",
            "Exact powers of two need one more bit than their exponent.",
            "Return max(1,bit_length(value)); a repeated-shift implementation derives the same result.",
        ],
        "O(log(value+1)) for a repeated-shift implementation; built-in bit length is representation-dependent",
        "Theta(1) bounded working state",
        [
            "A shift loop removes one bit on each iteration.",
            "The number of such reductions equals the bit length for positive values.",
            "A built-in bit-length operation can exploit stored representation metadata; do not infer its internal cost from the function name alone.",
        ],
    ),
    make(
        "types-checked-add",
        "Check signed addition before it overflows",
        "Medium",
        f.checked_add,
        "Add two values in a hypothetical signed fixed-width type. If the mathematical sum is out of range, report overflow with no result. The method must make the decision before performing an overflowing signed addition in a fixed-width language. Wrapping first and then inspecting the wrapped answer does not preserve the intended mathematical value.",
        "Fields width: 1..64; left,right each in [-2^(width-1),2^(width-1)-1]. Return {overflow:boolean,result:integer_or_null}. A successful sum stays in that signed interval.",
        [
            ({"width": 8, "left": 120, "right": 10}, {"overflow": True, "result": None}),
            ({"width": 8, "left": -128, "right": 127}, {"overflow": False, "result": -1}),
            ({"width": 8, "left": -128, "right": -1}, {"overflow": True, "result": None}),
            ({"width": 64, "left": 9223372036854775807, "right": 1}, {"overflow": True, "result": None}),
            ({"width": 1, "left": -1, "right": 0}, {"overflow": False, "result": -1}),
        ],
        [
            "For a positive right operand, compare left against high-right.",
            "For a negative right operand, compare left against low-right.",
            "Only perform the sum once those comparisons prove it representable.",
        ],
        "Theta(1) bounded-width checks",
        "Theta(1)",
        [
            "At most two sign/range branches and bounded subtractions decide overflow.",
            "The subtractions use same-sign limits arranged to stay representable.",
            "Only a fixed number of scalar values and a small result object are needed.",
        ],
    ),
    make(
        "types-tagged-values",
        "Count distinct values without implicit type equality",
        "Medium",
        f.typed_distinct,
        "Count distinct values within each JSON type. Boolean true and integer one are different values even in languages where true==1, and the string one differs from both. Null is its own category. Return all four category counts, including categories absent from input, and their sum.",
        "Field values: at most 10000 JSON primitives, each null, Boolean, integer with absolute value<=1000000, or string of at most 40 characters. Floating-point numbers and containers are excluded. Return {distinct,kinds:{boolean,integer,string,null}}; keys contain counts.",
        [
            (
                {"values": [True, 1, "1", False, 0, None, None]},
                {"distinct": 6, "kinds": {"boolean": 2, "integer": 2, "string": 1, "null": 1}},
            ),
            ({"values": []}, {"distinct": 0, "kinds": {"boolean": 0, "integer": 0, "string": 0, "null": 0}}),
            (
                {"values": [1, 1, True, True]},
                {"distinct": 2, "kinds": {"boolean": 1, "integer": 1, "string": 0, "null": 0}},
            ),
            (
                {"values": ["", None, False]},
                {"distinct": 3, "kinds": {"boolean": 1, "integer": 0, "string": 1, "null": 1}},
            ),
        ],
        [
            "Classify each primitive before placing it in a set.",
            "In Python, test type(value) is bool before the integer case.",
            "Use separate typed sets or a tagged key; ordinary equality alone can merge distinct categories.",
        ],
        "O(n) expected hash-table work for bounded strings",
        "O(u) for u distinct typed values",
        [
            "Each input contributes one type check and expected constant-time insertion.",
            "String lengths are bounded by 40, keeping per-key hashing bounded here.",
            "Retained set entries scale with distinct typed values rather than only the four category names.",
        ],
    ),
    make(
        "types-negative-base",
        "Encode a number in a negative radix",
        "Medium",
        f.negative_radix,
        "Represent a signed integer in a negative base using only nonnegative digits and no sign character. Place values alternate sign because the base is negative. Normalize division remainders into the legal digit range instead of copying a language’s negative-divisor remainder convention. Output has no leading zero unless the represented number is zero.",
        "Fields value: integer with absolute value<=1000000000000000000; base: integer -10..-2. Return a digit string using 0..abs(base)-1 and satisfying the exact positional sum.",
        [
            ({"value": 2, "base": -2}, "110"),
            ({"value": -3, "base": -2}, "1101"),
            ({"value": 4, "base": -3}, "121"),
            ({"value": 0, "base": -2}, "0"),
            ({"value": -1, "base": -10}, "19"),
        ],
        [
            "Maintain value=quotient*base+remainder.",
            "If a remainder is negative, increase the quotient by one and subtract base from the remainder.",
            "Collect normalized digits from least significant to most significant, then reverse them.",
        ],
        "O(log(|value|+1)) bounded-word divisions",
        "O(log(|value|+1)) digit output",
        [
            "Repeated normalized division reduces magnitude geometrically apart from a bounded final adjustment.",
            "Each iteration produces one positional digit.",
            "The digit list and final string scale with representation length, not numeric magnitude.",
        ],
    ),
    make(
        "types-layout",
        "Compute an aligned record layout",
        "Medium",
        f.aligned_layout,
        "Lay out fields in declaration order under explicitly supplied size and alignment rules. Each field starts at the next offset divisible by its alignment. Add final padding so that the record size is divisible by the maximum field alignment. These are hypothetical schema rules, not a claim that every compiler ABI uses the same layout.",
        "Field fields: at most 1000 [size,alignment] pairs, size integer 1..64, alignment one of 1,2,4,8. Return {offsets,size,alignment}; an empty record has offsets [], size 0 and alignment 1. Do not reorder fields.",
        [
            ({"fields": [[1, 1], [4, 4], [2, 2]]}, {"offsets": [0, 4, 8], "size": 12, "alignment": 4}),
            ({"fields": []}, {"offsets": [], "size": 0, "alignment": 1}),
            ({"fields": [[1, 8], [1, 1]]}, {"offsets": [0, 1], "size": 8, "alignment": 8}),
            ({"fields": [[3, 2], [1, 4]]}, {"offsets": [0, 4], "size": 8, "alignment": 4}),
        ],
        [
            "Round each current offset upward to the next multiple of the field’s alignment.",
            "Track maximum alignment separately from the next free byte.",
            "Apply round_up(cursor,max_alignment) once more for the final size.",
        ],
        "Theta(n) for n fields",
        "Theta(n) returned offsets; constant cursor state",
        [
            "One pass performs a bounded number of arithmetic operations per field.",
            "Final record padding is one more rounding operation.",
            "The offsets list is linear output storage; the running cursor and maximum alignment are scalar.",
        ],
    ),
]

PROBLEMS.extend(
    [
        make(
            "types-binary32-round",
            "Round an exact rational to binary32",
            "Hard",
            f.binary32_ratio,
            "Implement software conversion of an exact rational number to IEEE 754 binary32 bits using round-to-nearest, ties-to-even. Handle normal numbers, subnormals, signed zero, carry into the next exponent and overflow to signed infinity. Do not convert through a host float because an intermediate rounding can change a boundary result. Format reference: [Java Float specification](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Float.html).",
            "Fields numerator: optional minus followed by 1..300 decimal digits, including -0; denominator: 1..300 decimal digits representing a positive integer. Return exactly eight lowercase hexadecimal digits encoding sign bit, eight exponent bits and 23 fraction bits. Binary32 normal bias is 127; subnormals use units 2^-149. Exact halfway results choose the even significand. Overflow uses exponent 255 and zero fraction; no NaN input exists.",
            [
                ({"numerator": "1", "denominator": "10"}, "3dcccccd"),
                ({"numerator": "-0", "denominator": "1"}, "80000000"),
                ({"numerator": "1", "denominator": str(1 << 149)}, "00000001"),
                ({"numerator": "1", "denominator": str(1 << 150)}, "00000000"),
                ({"numerator": "3", "denominator": str(1 << 150)}, "00000002"),
                ({"numerator": str(1 << 128), "denominator": "1"}, "7f800000"),
                ({"numerator": "-2", "denominator": "1"}, "c0000000"),
                ({"numerator": "16777217", "denominator": "16777216"}, "3f800000"),
            ],
            [
                "Find floor(log2(abs(numerator)/denominator)) using integer bit lengths and an exact comparison.",
                "Scale the exact rational to a 24-bit normal significand or to subnormal units, then inspect quotient and remainder.",
                "Round up when twice the remainder exceeds the divisor, or equals it with an odd quotient; propagate a significand carry and pack fields.",
            ],
            "O(B^2) conservative integer-arithmetic bound for B-bit operands",
            "O(B) intermediate integer storage",
            [
                "Bit-length comparison selects normal versus subnormal scaling without logarithmic floating error.",
                "A bounded number of exact shifts/divisions produces the rounded significand; schoolbook division gives a conservative quadratic bit bound.",
                "The format fixes the final 32-bit output, while exact input and scaled intermediate operands need O(B) bits.",
            ],
        ),
        make(
            "types-constrained-rank",
            "Select a constrained unsigned representation",
            "Hard",
            f.constrained_rank,
            "Find the kth smallest width-bit unsigned value in an inclusive interval, subject to required-one bits, required-zero bits and no adjacent ones. Leading zeros belong to the fixed-width representation. Enumerating the interval is infeasible at width 63, so count valid completions of bit prefixes and use those counts to choose the requested rank. Conflicting masks yield no valid representation.",
            "Fields width: 1..63; 0<=low<=high<2^width; one,zero are nonnegative masks below 2^width; k is 1-based in 1..1000000000000000000. Return the kth smallest valid integer or null if too few exist. A valid x satisfies (x&one)==one, (x&zero)==0 and (x&(x>>1))==0.",
            [
                ({"width": 4, "low": 0, "high": 15, "one": 0, "zero": 0, "k": 6}, 8),
                ({"width": 4, "low": 0, "high": 15, "one": 1, "zero": 0, "k": 2}, 5),
                ({"width": 4, "low": 0, "high": 15, "one": 3, "zero": 0, "k": 1}, None),
                ({"width": 4, "low": 4, "high": 10, "one": 0, "zero": 0, "k": 5}, 10),
                ({"width": 63, "low": 0, "high": 0, "one": 0, "zero": 0, "k": 1}, 0),
                ({"width": 1, "low": 0, "high": 1, "one": 1, "zero": 1, "k": 1}, None),
            ],
            [
                "A digit-DP state needs position, tightness to each interval bound and the previous bit.",
                "Reject a candidate bit that conflicts with a mask or follows another one.",
                "Count completions under the zero branch first; subtract that count only when k lies in the one branch.",
            ],
            "O(w) memoized states and rank-selection steps for width w under bounded count arithmetic",
            "O(w) memo table and recursion depth",
            [
                "Each position has at most 2*2*2 bound/previous-bit states and two candidate transitions.",
                "Memoization counts each state once rather than expanding every width-bit value.",
                "Rank construction follows one w-position path and reuses those counts; the live recursion and memo scale linearly with width.",
            ],
        ),
        make(
            "types-carry-count",
            "Count bounded additions with bit constraints",
            "Hard",
            f.constrained_additions,
            "Count ordered pairs of fixed-width unsigned operands whose exact sum equals a target, with independent upper bounds and forced bits. Distinguish carry propagation from operand-range comparison. The number of pairs may exceed the signed 64-bit maximum even when each operand fits. Use a bit-state dynamic program rather than trying every pair.",
            "Fields width: 1..63; x_max,y_max in 0..2^width-1; target in 0..2^(width+1)-2. Optional x_one,x_zero,y_one,y_zero default to zero and are masks below 2^width. Count (x,y) with 0<=x<=x_max,0<=y<=y_max,x+y=target and each required/forbidden bit satisfied. Conflicting masks yield zero. Return the exact nonnegative count.",
            [
                ({"width": 2, "x_max": 3, "y_max": 3, "target": 3}, 4),
                ({"width": 2, "x_max": 1, "y_max": 3, "target": 3}, 2),
                ({"width": 2, "x_max": 3, "y_max": 3, "target": 3, "x_one": 1}, 2),
                ({"width": 1, "x_max": 1, "y_max": 1, "target": 2}, 1),
                ({"width": 3, "x_max": 7, "y_max": 7, "target": 0, "x_one": 1}, 0),
                ({"width": 63, "x_max": (1 << 63) - 1, "y_max": (1 << 63) - 1, "target": (1 << 63) - 1}, 1 << 63),
            ],
            [
                "Process low bits first so the incoming carry is known.",
                "Retain a less/equal/greater comparison for each operand against its upper bound; a newly processed higher differing bit overrides lower-bit comparison.",
                "For each carry/comparison state try four bit pairs, require the target bit and propagate the new carry; accept final carry and non-greater comparisons.",
            ],
            "O(w) DP transitions with a constant-size state space",
            "O(1) state count with O(w)-bit exact counters",
            [
                "At each bit there are at most 2 carry values and 3*3 comparison states.",
                "Four operand-bit pairs update that constant state set, so transition count is linear in width.",
                "The count’s bit length grows with width; treating arbitrary-size count additions as unit cost must be stated separately from the transition bound.",
            ],
        ),
        make(
            "types-lexical-runtime",
            "Evaluate typed lexical closures",
            "Hard",
            f.typed_closures,
            "Implement a small typed expression runtime with lexical closures. A lambda captures the bindings visible when it is created; later shadowing at a call site does not change those captured bindings. Boolean and integer values are distinct even when the host language compares them as equal. This advanced extension requires environments, function application, conditional evaluation and an explicit evaluation budget.",
            "Field expression is an AST with exactly one key per node: int(integer), bool(Boolean), var(name), add([a,b]), less([a,b]), if([condition,then,else]), let([name,value,body]), lambda([name,body]) or call([function,argument]). At most 200 AST nodes, syntactic depth<=40; integer intermediates have magnitude<=1000000. Evaluate left to right. add/less require exact integers, if requires Boolean and evaluates only the selected branch. call evaluates its function, rejects non-callable values, then evaluates the argument and body in a captured environment extended by the parameter. let evaluates its value in the old environment. Count one step per visited node and reject step 501. Return {value:integer_or_boolean}; errors are {error:'unbound name'|'expected integer'|'expected boolean'|'not callable'|'non-scalar result'|'step budget'}. Final closures are non-scalar results.",
            [
                (
                    {
                        "expression": {
                            "let": [
                                "x",
                                {"int": 2},
                                {
                                    "let": [
                                        "f",
                                        {"lambda": ["y", {"add": [{"var": "x"}, {"var": "y"}]}]},
                                        {"let": ["x", {"int": 100}, {"call": [{"var": "f"}, {"int": 3}]}]},
                                    ]
                                },
                            ]
                        }
                    },
                    {"value": 5},
                ),
                ({"expression": {"add": [{"bool": True}, {"int": 1}]}}, {"error": "expected integer"}),
                ({"expression": {"if": [{"bool": True}, {"int": 7}, {"var": "missing"}]}}, {"value": 7}),
                ({"expression": {"var": "missing"}}, {"error": "unbound name"}),
                ({"expression": {"call": [{"int": 5}, {"int": 2}]}}, {"error": "not callable"}),
                ({"expression": {"lambda": ["x", {"var": "x"}]}}, {"error": "non-scalar result"}),
                ({"expression": {"if": [{"int": 1}, {"int": 2}, {"int": 3}]}}, {"error": "expected boolean"}),
            ],
            [
                "Represent a closure by parameter, body and a snapshot of lexical bindings.",
                "Use exact runtime type checks so Boolean is not silently accepted as integer.",
                "Evaluate only the chosen if branch and add the argument binding to the captured environment, not to the caller’s current environment.",
            ],
            "O(SB) for S visited nodes and at most B bindings copied per environment",
            "O(SB) conservative live-environment bound within the 500-step budget",
            [
                "Every visited AST node consumes one of 500 explicit steps.",
                "Arithmetic nodes do bounded work; let, lambda and call copy an environment of up to B bindings.",
                "Closures can retain environments beyond a local call, so counting only the active call stack misses retained binding storage.",
            ],
            topics=("roadmap-functions",),
        ),
        make(
            "types-exact-float-sum",
            "Accumulate binary32 values before rounding",
            "Hard",
            f.binary32_exact_sum,
            "Sum finite binary32 inputs exactly and round only once to binary32 using nearest-even. Ordinary sequential floating addition can lose a small value before a later cancellation. Decode each finite input into integer units of the smallest subnormal, accumulate those exact signed units, then use a correct software rounding stage. This is an exact-sum specification rather than the behavior of a particular hardware reduction order.",
            "Field values: at most 1000 strings, each exactly eight lowercase hex digits encoding a finite binary32 value (exponent field 0..254). Return eight lowercase hex digits for the correctly rounded exact sum, allowing infinity on overflow. Every exact-zero total returns positive zero, even for all-negative-zero input. Subnormal quantum is 2^-149. No NaNs or input infinities occur.",
            [
                ({"values": ["3f800000", "4b800000", "cb800000"]}, "3f800000"),
                ({"values": ["00000001", "00000001"]}, "00000002"),
                ({"values": ["3f800000", "bf800000"]}, "00000000"),
                ({"values": []}, "00000000"),
                ({"values": ["80000000"]}, "00000000"),
                ({"values": ["7f7fffff", "7f7fffff"]}, "7f800000"),
            ],
            [
                "Normal significands have an implicit leading one; subnormal significands do not.",
                "In units 2^-149, a normal raw exponent e shifts its 24-bit significand left by e-1.",
                "Accumulate signed integers and convert the final exact rational once; do not round after each addition.",
            ],
            "O(nB+B^2) conservative bit-arithmetic bound for n values and a B-bit accumulator",
            "O(B) accumulator and rounding intermediates beyond stored input",
            [
                "Binary32 fixes each decoded term to at most 277 integer-unit bits; summing n terms adds only O(log(n+1)) accumulator bits.",
                "Each exact addition touches at most B bits, followed by one bounded-stage rational conversion.",
                "No list of decoded rational values or intermediate rounded floats is required.",
            ],
            helpers=(f.binary32_ratio,),
        ),
    ]
)
