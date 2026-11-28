"""Build selected MIT-licensed exercises with explicit console contracts.

This reads text/AST only. Run review-content.py to execute references in Docker;
only reviewed hashes are eligible for seeding. No company association is inferred.
"""

import ast
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.app.modules.leetcode.bank import validate_problem  # noqa: E402

# Each entry: local difficulty, semantic topic IDs, bounds, approach, cost,
# live/output storage, failure mode. Difficulty is CSForge's expected reasoning
# level and is independent of the upstream numeric exercise progression.
CURATION = {
    "grains": (
        "Easy",
        ["dsa-mathematical-foundations", "roadmap-bit-manipulation"],
        "square(number): integer 1..64. total(): no arguments. Results are exact integers, including values beyond signed 64-bit range.",
        "Square s holds 2^(s−1) grains; summing the geometric series through square 64 gives 2^64−1. Use an exact integer representation rather than floating-point exponentiation.",
        "O(1) bounded integer operations for the fixed 64-square board",
        "O(1) bounded state and output",
        "The first square has exponent zero. Do not shift by s or overflow a narrow signed integer.",
    ),
    "collatz-conjecture": (
        "Easy",
        ["roadmap-loops-and-conditions", "dsa-mathematical-foundations"],
        "steps(number): positive integer 1..1000000. Count transitions until 1; no claim about termination for all positive integers is needed outside this bounded exercise.",
        "Maintain the current integer and transition count. Divide even values by two; replace odd values by 3n+1. Stop before applying another transition when the current value is one.",
        "O(k) arithmetic steps for the k transitions actually performed; integer bit costs depend on intermediate values",
        "O(1) integer variables, whose bit widths can grow",
        "Count transitions rather than visited numbers: input one needs zero steps. Use integer division.",
    ),
    "raindrops": (
        "Easy",
        ["roadmap-loops-and-conditions", "roadmap-strings"],
        "convert(number): integer 1..1000000. Apply divisibility by 3, 5 and 7 in that order; return the decimal input string only when none applies.",
        "Test each of the three divisors independently and append its specified syllable. Independent tests allow a number divisible by several divisors to contribute several syllables.",
        "O(1) bounded tests; O(log n) characters when decimal conversion is required",
        "O(log n) output characters in the decimal fallback",
        "An if/elif chain would suppress valid later syllables. Divisibility concerns remainder, not whether the decimal digits contain 3, 5 or 7.",
    ),
    "darts": (
        "Easy",
        ["dsa-mathematical-foundations", "roadmap-loops-and-conditions"],
        "score(x,y): finite coordinates with absolute value at most 1000. Radii 1, 5 and 10 include their boundaries; scores are 10, 5, 1, then 0 outside.",
        "Compute distance from the origin and compare concentric radius thresholds, checking the smallest first. The reference uses a square root; comparing squared distances is an equivalent constant-work alternative for nonnegative radii.",
        "O(1) arithmetic and comparisons",
        "O(1) auxiliary and output space",
        "Checking the outer circle first without preserving inner scores loses the highest-scoring cases. Boundary points belong to the circle.",
    ),
    "perfect-numbers": (
        "Easy",
        ["dsa-number-theory", "dsa-mathematical-foundations"],
        "classify(number): positive integer at most 100000000. Return deficient, perfect or abundant according to the sum of positive proper divisors.",
        "Enumerate divisors up to the integer square root and add each complementary divisor. Count the square-root divisor once for a perfect square, and include one only when n exceeds one.",
        "O(sqrt n) trial divisions under a bounded-integer cost model",
        "O(1) auxiliary accumulator; generator produces divisor pairs lazily",
        "The number itself is not a proper divisor. One has aliquot sum zero; a repeated square-root divisor must not be added twice.",
    ),
    "reverse-string": (
        "Easy",
        ["roadmap-strings", "arrays"],
        "reverse(text): at most 1000 Unicode code points. Reverse Python-style code-point order, preserving spaces and punctuation; this is not grapheme-cluster reversal.",
        "Read characters from the final index down to zero and build the result. The Python slice uses that same index order and allocates a new string.",
        "O(n) character copying for n code points",
        "O(n) returned string",
        "A code point is not always a complete displayed character. An empty string remains empty, and whitespace is part of the input.",
    ),
    "rotational-cipher": (
        "Easy",
        ["roadmap-strings", "dsa-modular-arithmetic"],
        "rotate(message,key): ASCII text at most 1000 characters; key is 0..26. Rotate alphabetic characters with case retained; leave digits, punctuation and spaces unchanged.",
        "Map a letter to its alphabet index, add the rotation and reduce modulo 26. Choose uppercase or lowercase origin according to the input letter and copy nonletters unchanged.",
        "O(n) character visits",
        "O(n) result characters",
        "Wrap around the alphabet independently for each case. Applying character-code arithmetic to spaces or punctuation corrupts the unchanged part of the text.",
    ),
    "rna-transcription": (
        "Easy",
        ["roadmap-strings", "hashing"],
        "to_rna(dna_strand): string of at most 1000 characters from A,C,G,T. Replace each symbol with its complementary RNA nucleotide; the empty sequence is valid.",
        "Use the fixed mapping G→C, C→G, T→A and A→U. Translate each nucleotide once and preserve its position in the sequence.",
        "O(n) symbol translations",
        "O(n) returned RNA string; O(1) fixed alphabet mapping",
        "Transcription substitutes symbols in place; it does not reverse the sequence. RNA uses U rather than T.",
    ),
    "hamming": (
        "Easy",
        ["roadmap-strings", "roadmap-loops-and-conditions"],
        "distance(strand_a,strand_b): equal-length DNA strings, each at most 1000 characters. Return the number of positions with unequal symbols.",
        "Pair corresponding positions and count unequal symbols. The invariant after i comparisons is the mismatch count in exactly the first i positions.",
        "O(n) comparisons for equal-length inputs",
        "O(1) auxiliary count beyond stored input",
        "Hamming distance compares aligned positions, not insertion/deletion edits. Do not silently truncate unequal lengths with zip.",
    ),
    "list-ops": (
        "Easy",
        ["arrays", "roadmap-loops-and-conditions"],
        "append(list1,list2), concat(lists), length(list), reverse(list) are supported. Lists contain JSON values with total encoded input at most 6000 characters. concat removes exactly one nesting level; preserve element order and duplicates.",
        "Append copies the first sequence followed by the second; concat nests an outer and inner traversal. Length counts visits, while reverse reads positions backward. Elements can themselves be nested JSON values and must not be flattened recursively.",
        "O(N+L) upper bound for N visited elements and L outer lists; scalar element-reference operations are assumed",
        "O(N) returned sequence for append, concat and reverse; O(1) auxiliary for length",
        "A one-level concat is not a recursive flatten. Reversing element order does not recursively reverse nested lists.",
    ),
    "sum-of-multiples": (
        "Easy",
        ["dsa-number-theory", "roadmap-loops-and-conditions"],
        "sum_of_multiples(limit,multiples): 0..10000 exclusive limit; at most 20 nonnegative factors, each at most 10000. Ignore zero factors. Sum each qualifying nonnegative integer below limit once.",
        "Scan candidate values below the limit and use an any-divisor test to decide membership. Add a qualifying value once even when several factors divide it; ignoring zero avoids division by zero.",
        "O(L*m) worst-case divisibility tests for limit L and m factors",
        "O(1) auxiliary accumulator beyond the input list",
        "The limit is exclusive and shared multiples must not be added repeatedly. A zero factor contributes no positive multiples.",
    ),
    "square-root": (
        "Easy",
        ["dsa-mathematical-foundations", "roadmap-loops-and-conditions"],
        "square_root(number): a nonnegative perfect square at most 1000000000. Return its nonnegative integer root; nonsquares are outside this exercise contract.",
        "The displayed reference increments a candidate until its square equals the input. This illustrates a correct simple search on promised perfect squares; a binary search over candidates would reduce the number of comparisons.",
        "O(sqrt n) candidate tests in the supplied reference",
        "O(1) bounded integer variables",
        "The perfect-square precondition is essential to this equality-only loop. Do not claim the reference is binary search or logarithmic time.",
    ),
    "matching-brackets": (
        "Easy",
        ["stacks", "roadmap-strings"],
        "is_paired(input_string): at most 1000 characters. Validate (), [], {} nesting and ignore other characters. An empty text is balanced.",
        "Push opening brackets. For a closing bracket require a nonempty stack and a matching top; pop that opener. The stack stores exactly the unmatched opening prefix, and must be empty at the end.",
        "O(n) character visits",
        "O(n) worst-case unmatched opener stack",
        "Equal counts do not imply correct nesting. A closing bracket cannot consume an opener of another type or one that appears later.",
    ),
    "prime-factors": (
        "Medium",
        ["dsa-number-theory", "roadmap-loops-and-conditions"],
        "factors(value): integer 1..100000000000. Return prime factors in nondecreasing order, including multiplicities; one returns an empty array.",
        "Try divisors starting at two. Repeatedly divide out each successful divisor using integer division. Stop trial division when divisor squared exceeds the remaining value, then append a remaining factor above one.",
        "O(sqrt n) trial divisions as an upper bound, plus O(log n) emitted factors; bounded integer arithmetic assumed",
        "O(log n) factor output and O(1) auxiliary variables",
        "Use integer division and retain repeated factors. Testing every divisor up to the original value is unnecessary once the remaining value has no possible smaller factor.",
    ),
    "acronym": (
        "Easy",
        ["roadmap-strings"],
        "abbreviate(words): at most 1000 English-text characters. Follow the statement’s word, hyphen, underscore and apostrophe rules and return uppercase initials.",
        "Identify word boundaries according to the stated punctuation rules, select the first letter of each word, and uppercase the selected letters. Treat apostrophes within a word differently from separators.",
        "O(n) text scanning under the bounded simple-token rules",
        "O(n) tokens and returned initials in the supplied reference",
        "Splitting only on a single space misses hyphenated words and repeated whitespace. Apostrophes inside a word should not invent another initial.",
    ),
    "series": (
        "Easy",
        ["roadmap-strings", "sliding-window"],
        "slices(series,length): nonempty digit string at most 1000 characters; 1<=length<=len(series). Return every contiguous substring of that length in starting-index order.",
        "Valid starts range from zero through n−k inclusive. At each start copy the k-character slice; overlapping slices are intentionally retained.",
        "O((n−k+1)*k) character copying, with k the requested length",
        "O((n−k+1)*k) returned characters",
        "The final valid start is included. A substring preserves original order and contiguity; it is not an arbitrary subsequence.",
    ),
    "nth-prime": (
        "Medium",
        ["dsa-number-theory"],
        "prime(number): ordinal 1..10001. Return that ordinal prime, counting two as the first prime.",
        "Keep previously discovered primes and test candidates using primes no larger than their square root. Candidates after two and three are generated in the forms 6k−1 and 6k+1, which removes some composites but still requires divisibility tests.",
        "O(P*sqrt(P)) safe upper bound on bounded divisions up to returned prime P; candidate filtering reduces actual work",
        "O(k) stored primes for requested ordinal k",
        "Numbers of form 6k±1 are not necessarily prime. A first-prime request returns two, and the square-root stopping rule must include possible exact divisors.",
    ),
    "word-count": (
        "Medium",
        ["hashing", "roadmap-frequency-counting", "roadmap-strings"],
        "count_words(text): at most 1000 English-text characters. Count case-insensitive word occurrences using the statement’s punctuation and internal-apostrophe rules; return a JSON object of integer counts.",
        "Normalize case, tokenize according to the documented word grammar, and increment one hash-map count for each token. Strip quotation punctuation while preserving apostrophes that belong within a word.",
        "O(n) expected scanning and hash counting under bounded token operations; JSON output key sorting adds O(u log u) comparisons",
        "O(n+u) token storage and u distinct-word counts",
        "Case variants should share a counter. Splitting on spaces alone leaves punctuation attached and mishandles tabs or repeated whitespace.",
    ),
    "scrabble-score": (
        "Easy",
        ["hashing", "roadmap-strings"],
        "score(word): at most 1000 ASCII alphabetic characters, or empty. Apply the statement’s letter-value table case-insensitively and return the sum.",
        "Normalize each letter’s case, look up its fixed score and add it to a running total. Repeated letters contribute each time they occur; no board multipliers are modeled.",
        "O(n) fixed-table lookups",
        "O(n) lowercase input copy in the displayed reference, plus O(1) fixed alphabet table and scoring state",
        "Uppercase and lowercase forms have the same value. Empty input scores zero; repeated letters cannot be deduplicated.",
    ),
    "sieve": (
        "Medium",
        ["dsa-number-theory", "arrays"],
        "primes(limit): integer 1..100000. Return every prime at or below the inclusive limit in ascending order.",
        "Create a primality flag for each integer, clear zero and one, then mark multiples of each still-prime candidate starting at its square. Smaller multiples were already handled by smaller prime factors.",
        "O(L log log L) marking work for limit L, plus an O(L) output scan",
        "O(L) flags and at most O(L) output entries",
        "One is not prime. Starting at p² avoids repeated work, but the inclusive limit still needs a flag and final check.",
    ),
    "spiral-matrix": (
        "Medium",
        ["arrays", "roadmap-loops-and-conditions"],
        "spiral_matrix(size): integer 0..50. Return a size×size matrix filled with 1..size² clockwise from the top-left, initially moving right. Zero returns an empty matrix.",
        "Track direction and shrink the travel length as completed edges consume the current outer boundary. Each cell is assigned once; preserve the right, down, left, up direction cycle.",
        "O(n²) cell assignments for side length n",
        "O(n²) returned matrix and O(1) directional state",
        "Changing direction too late overwrites a filled boundary. Odd sizes end at one central cell, while zero needs no traversal.",
    ),
    "change": (
        "Medium",
        ["dynamic-programming", "roadmap-dp-patterns"],
        'find_fewest_coins(coins,target): 1..20 positive distinct coin values up to 1000; target 0..10000. Unlimited copies are allowed. Return any minimum-length coin array summing to target; order does not matter. If impossible return {"error_type":"ValueError"}.',
        "Let dp[a] be the fewest coins forming amount a, with dp[0]=0 and other amounts initially unreachable. For each amount try every usable coin, relax dp[a] from dp[a−coin]+1, and record a predecessor to reconstruct one optimal choice.",
        "O(T*c) relaxations and O(T) reconstruction upper bound for target T and c coins",
        "O(T) DP and predecessor tables plus reconstructed output",
        "Greedy largest-coin selection fails for noncanonical coin systems. An unreachable predecessor must not be followed; target zero has the empty optimal result.",
    ),
    "flower-field": (
        "Medium",
        ["arrays", "roadmap-loops-and-conditions"],
        "annotate(garden): rectangular array of at most 50 strings, each at most 50 characters, containing spaces and *. Preserve mines and replace empty cells with the count of adjacent mines, leaving zero-count cells as spaces. Empty fields and zero-width rows are valid.",
        "For each empty cell inspect up to eight neighboring coordinates, skipping the center and any coordinate outside the rectangular board. Count mines from the original board rather than from an already annotated row.",
        "O(R*C) cell work with at most eight neighbor checks per cell",
        "O(R*C) returned board and O(1) local counting state",
        "Diagonal neighbors count. A mine stays a mine, edge coordinates require bounds checks, and annotations must not become input mines for later cells.",
    ),
    "largest-series-product": (
        "Medium",
        ["sliding-window", "roadmap-strings"],
        "largest_product(series,size): at most 1000 decimal digits; 0<=size<=len(series). Return the maximum product over contiguous spans of size digits; size zero returns the empty product one.",
        "The reference enumerates every fixed-length digit slice, multiplies the digits in that slice and takes the maximum. This is a simple O(nk) baseline, useful before designing a rolling product that explicitly handles zero digits.",
        "O((n−k+1)*k) arithmetic work for positive span k; O(1) when k=0, excluding integer bit costs",
        "O((n−k+1)*k) copied slice entries in this reference",
        "A zero digit invalidates naive divide-out updates. Leading zeroes remain digits in the sequence, and a span of zero has product one.",
    ),
    "knapsack": (
        "Medium",
        ["dynamic-programming", "roadmap-dp-patterns"],
        "maximum_value(maximum_weight,items): capacity 0..1000; at most 100 items with positive integer weight and nonnegative integer value up to 10000. Each item can be selected at most once. Return the maximum total value within capacity.",
        "For each capacity and item prefix, choose between skipping the newest item and taking it with the best value from the smaller capacity using only earlier items. The previous-item column enforces zero-or-one use.",
        "O((W+1)*(n+1)) initialization and DP work, including zero capacity or an empty item list",
        "O((W+1)*(n+1)) table cells in the displayed reference",
        "Using the current-item column for the take transition changes the problem to unbounded knapsack. Greedy value or value-per-weight order does not solve general 0/1 knapsack.",
    ),
    "roman-numerals": (
        "Easy",
        ["roadmap-strings", "roadmap-greedy-algorithms"],
        "roman(number): integer 1..3999. Use standard subtractive forms IV, IX, XL, XC, CD and CM, and return uppercase Roman numerals.",
        "Process the fixed denomination table from largest to smallest, including subtractive pairs as denominations. Emit a symbol while its value fits and subtract that value from the remainder.",
        "O(output length) symbol emissions with a fixed denomination table and bounded input",
        "O(output length) returned string; O(1) fixed table",
        "The denomination order must include subtractive forms before their smaller components. Greedy correctness here depends on this prescribed numeral system, not arbitrary coin systems.",
    ),
    "all-your-base": (
        "Medium",
        ["dsa-mathematical-foundations", "dsa-modular-arithmetic"],
        "rebase(from_base,digits,to_base): bases 2..36; at most 20 input digits, each 0<=d<from_base. Digits are most significant first; [] and all-zero input both represent zero and return [0]. Return most-significant-first digits without leading zeroes.",
        "Evaluate positional digits as an exact integer, then repeatedly divide by the output base and collect remainders. Remainders arrive least significant first and must be reversed. Python exact integers preserve values beyond machine word size.",
        "O(d+e) positional terms and output divisions as a high-level arithmetic count; the shown power-based reference has extra big-integer exponentiation cost",
        "O(d+e) output/temporary arithmetic storage plus the represented integer bit width",
        "Validate the base and each digit before conversion. Decimal string formatting is not a general base converter, and the zero result must contain one zero digit.",
    ),
    "variable-length-quantity": (
        "Medium",
        ["roadmap-bit-manipulation", "roadmap-strings"],
        "encode(numbers): at most 100 nonnegative integers <=2^32−1; return bytes 0..255. decode(byte_string): at most 500 bytes forming complete 7-bit groups; return integers. The high bit continues a value; payload groups are most significant first.",
        "Encoding splits an integer into seven-bit payload groups and sets continuation bits on all but the final group. Decoding shifts the accumulator seven bits, adds each payload, and emits/reset it when continuation is clear.",
        "Decode O(B) byte visits. The supplied encode concatenates Python lists with sum, giving O(B²) copying as a safe bound for B encoded bytes",
        "O(B) retained encoded or decoded output",
        "The high bit is a continuation flag, not part of the payload. Preserve a zero integer as one zero byte and reject an incomplete final continuation sequence.",
    ),
}


def main():
    candidates = json.loads((ROOT / "data/import-cache/exercism-candidates.json").read_text(encoding="utf-8"))
    output = []
    for row in candidates:
        if row["slug"] not in CURATION:
            continue
        difficulty, topics, bounds, approach, time, space, mistake = CURATION[row["slug"]]
        source = row["solution"]
        adaptation = row["adaptation"]
        if row["slug"] == "collatz-conjecture":
            source = source.replace("number = number / 2", "number = number // 2")
            adaptation = "CSForge added the JSON console adapter, selected upstream tests, and changed Collatz division from / to // so the sequence retains exact integers."
        if row["slug"] == "rotational-cipher":
            source = (
                source.replace("coded_message = ''", "coded_message = []")
                .replace("coded_message += char", "coded_message.append(char)")
                .replace("return coded_message", "return ''.join(coded_message)")
            )
            adaptation = "CSForge added the JSON console adapter and selected upstream tests. The rotation function now collects characters in a list and joins once, so output assembly has an explicit linear-copy bound."
        if row["slug"] == "prime-factors":
            tree = ast.parse(source)
            function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "factors")
            lines = source.splitlines(keepends=True)
            lines[function.lineno - 1 : function.end_lineno] = [
                "def factors(value):\n    result=[]\n    divisor=2\n    while divisor*divisor<=value:\n        while value%divisor==0:\n            result.append(divisor)\n            value//=divisor\n        divisor+=1\n    if value>1:result.append(value)\n    return result\n"
            ]
            source = "".join(lines)
            adaptation = "CSForge added the JSON adapter and selected upstream tests. The factors function was changed to use exact integer division and stop trial division at the remaining square root; other retained source text is unchanged."
        signatures = []
        tree = ast.parse(source)
        for function in tree.body:
            if isinstance(function, ast.FunctionDef) and function.name in row["operations"]:
                signatures.append(function.name + "(" + ast.unparse(function.args) + ")")
        contract = (
            "Read one JSON object from stdin with operation (one of "
            + ", ".join(row["operations"])
            + "), args (positional JSON array), and optional kwargs (object, default {}). Supported signatures: "
            + "; ".join(signatures)
            + ". Print one JSON value: the function result; tuples become arrays and dictionary keys become strings. JSON whitespace and object-key order do not affect judging. Exercise rules: "
            + bounds
        )
        data = {
            k: row[k]
            for k in ("source", "source_url", "specification_url", "license", "attribution", "description", "tests")
        }
        if row["slug"] == "list-ops":
            data["description"] = (
                "**CSForge exercise scope:** implement append, concat, length and reverse with the JSON signatures below. Upstream instructions also describe callable-based operations that are not part of this console adaptation.\n\n"
                + data["description"]
            )
            adaptation += " This adaptation judges only append, concat, length and reverse; callable-based operations are outside its JSON contract."
        if row["slug"] == "darts":
            data["description"] = (
                data["description"]
                .replace(
                    "https://assets.exercism.org/images/exercises/darts/darts-scoreboard.svg", "/assets/darts-board.svg"
                )
                .replace(
                    "The scoreboard image was created by [habere-et-dispertire][habere-et-dispertire] using [Inkscape][inkscape].",
                    "The upstream specification credits its illustration to [habere-et-dispertire][habere-et-dispertire]. CSForge displays a new original local diagram so this exercise works offline.",
                )
            )
            adaptation += " The original linked illustration was replaced with a new local CSForge SVG; the upstream illustration credit is retained as provenance."
        data.update(
            {
                "contract": contract,
                "constraints": bounds
                + " Each input line is at most 6000 characters; integer and string types follow the signatures.",
                "examples": [{"stdin": t["stdin"], "expected": t["expected"]} for t in row["tests"] if not t["hidden"]],
                "official_leetcode": False,
                "adaptation": adaptation,
                "solution": source,
                "solution_language": "python",
                "checker": "minimum-coins" if row["slug"] == "change" else "json",
                "hints": ["First identify the exact input/output rule: " + bounds, mistake, approach],
                "time_complexity": time,
                "space_complexity": space,
                "derivation": [approach, time, space],
                "additional_topics": topics[1:],
                "companies": [],
                "related": [],
                "exercise_type": "write",
                "source_difficulty": row["source_difficulty"],
                "difficulty_basis": "CSForge local expected algorithm; not an official platform rating.",
            }
        )
        problem = {
            "id": row["id"],
            "title": row["title"],
            "difficulty": difficulty,
            "topic": topics[0],
            "pattern": topics[-1].replace("roadmap-", "").replace("dsa-", "").replace("-", " ").title(),
            "data": data,
        }
        validate_problem(problem)
        output.append(problem)
    assert len(output) == len(CURATION), "Missing curated source exercise"
    target = ROOT / "backend/app/modules/leetcode/exercism_pack.json"
    target.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    licenses = ROOT / "licenses"
    licenses.mkdir(exist_ok=True)
    for directory, name in [
        ("exercism--python", "EXERCISM_PYTHON_MIT.txt"),
        ("exercism--problem-specifications", "EXERCISM_SPECIFICATIONS_MIT.txt"),
    ]:
        shutil.copyfile(ROOT / "data/import-cache" / directory / "LICENSE", licenses / name)
    print(json.dumps({"curated": len(output), "target": str(target)}, indent=2))


if __name__ == "__main__":
    main()
