"""Representation, exact matching and collision-aware string algorithms."""

from ..code_execution.runtimes import LANGUAGES
from .authoring import ALGORITHMS, complexity, example, implementation, question, task, unit
from .string_languages import implementations

REFERENCES = [
    ALGORITHMS,
    {
        "title": "Java String: UTF-16 and immutable values",
        "url": "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html",
    },
    {"title": "Unicode normalization forms", "url": "https://www.unicode.org/reports/tr15/"},
    {
        "title": "Python text sequence operations",
        "url": "https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str",
    },
]


def lessons():
    first = [
        "A string is an ordered sequence with an explicit character representation. A substring uses consecutive positions; a subsequence may skip positions. Exact substring search reports starts whose entire length-m window equals a pattern, including overlaps. This chapter assumes array indexing, loops, functions and elementary complexity. It starts with representation and copying, then derives Knuth–Morris–Pratt (KMP) search so repeated prefixes are reused instead of compared from scratch.",
        "Text is not automatically a one-byte alphabet. C byte strings end at a null terminator, C++ string has an explicit length, and Java/C# string indexing uses UTF-16 code units. Python str indexing represents Unicode code points; a user-perceived symbol may still span multiple code points. Equivalent text may need a declared normalization policy before comparison. The executable contract deliberately uses lowercase ASCII letters so positions agree across all five languages. It performs no normalization or case folding and never silently changes its input.",
        "Let pi[i] be the length of the longest PROPER prefix of pattern[0..i] that is also its suffix. To build pi, start j=pi[i-1]; on mismatch replace j by pi[j-1] until a border can extend or j becomes zero. Increase j on an equal character and store it. Search uses the same fallback chain: j is the length of the pattern prefix matching the text suffix processed so far. On j=m, report i-m+1 and continue with j=pi[m-1], preserving overlaps. For aba, pi=[0,0,1]; after the match ending at text index two, keep the final a as the next prefix.",
        "Naive search restarts at every possible text position and compares until mismatch, giving a transparent small-instance oracle but quadratic worst-case work when long prefixes repeat. KMP is useful for a fixed pattern and a sequential text stream because fallback never rewinds the text cursor. The empty pattern has a separately chosen convention: match at every boundary 0..n. When m>n, no complete nonempty match exists. These interface choices must be tested rather than inferred from a library's behavior.",
        "String operations have resource costs as well as syntax. Reading s[i] inspects one element in this contract; taking a substring or building s+piece can copy an amount of text. Repeatedly creating a new growing immutable string can sum 1+2+...+n copied characters. Use Python join, Java/C# StringBuilder or an appropriately grown C/C++ buffer when assembling many pieces. A fixed alphabet supports a dense frequency array; a broad sparse symbol set suggests a map. Neither frequency counts nor sorted characters preserve the original positional order needed for matching.",
        "KMP, the Z algorithm and verified Rabin–Karp solve the same exact-search problem through different reusable information. KMP retains border lengths in O(m) state. Z search computes prefix matches on pattern+# +text in O(n+m) storage; # must lie outside the input alphabet. Rolling hashes update a window fingerprint cheaply, but equality of fingerprints does not prove equality of text. The [companion chapter](/learn/chapter-strings-z-and-rolling-hash) implements Z and exact character verification after hash hits, including a concrete collision.",
        "Common defects include using pi[j] instead of pi[j-1] during fallback, resetting j to zero after every full match and losing overlaps, reading pattern[j] when an empty pattern has not been handled, or treating a UTF-16 position as a Unicode-code-point offset. Reverse-by-byte is not a general text reversal policy. The programs preserve line boundaries and restrict the alphabet explicitly. A sequence containing spaces, supplementary characters or embedded null bytes requires a revised parser/representation contract, not an untested claim that these examples cover arbitrary human language.",
        "Log scanning, token discovery and stream filtering need exact occurrences with defined boundary semantics. Matching a spelling is only one component: word boundaries, locale-sensitive case rules and grapheme-aware cursor movement need their own rules. Advanced practice extends beyond matching to suffix-automaton substring counting, earliest minimum cyclic rotation and palindrome interval coverage. Parsing and compressed-string rank tasks are shared from the existing bank because their actual grammar/sequence work belongs here; they are not duplicated to inflate counts.",
        "Read pattern on the first line and text on the second. Each contains 0..10000 lowercase ASCII letters. Print every zero-based matching start in increasing order separated by spaces; print -1 if there are none. An empty pattern matches all n+1 text boundaries, including the one after the final character. Include overlapping matches. Implement the prefix table and single-pass KMP search, justify its border invariant and linear aggregate fallback count, and contrast temporary working state with retained input and output. Do not use a hash as proof of equality.",
    ]
    second = [
        "The Z algorithm records how much of a sequence's prefix reappears at every position. A rolling hash records a compact arithmetic fingerprint of a fixed-length window. Both can accelerate pattern search, but only the Z comparisons are intrinsically exact. This chapter assumes the string representation and border reasoning from the KMP companion chapter, plus modular arithmetic on small nonnegative integers. It implements both methods and makes collision handling observable.",
        "Repeated text prefixes can cause a naive matcher to revisit the same character pairs. The Z-box stores a previously verified interval so later positions can reuse comparisons inside it. A rolling window avoids recomputing a full polynomial fingerprint after each one-character shift. These methods solve different reusable-information problems: an exact equality interval versus an arithmetic filter. A filter must either verify possible hits or accept a declared probability of error; this exercise verifies them and makes no probabilistic correctness claim.",
        "For sequence s, z[i] is the longest prefix equal to the suffix starting at i, with z[0]=0 by convention here. Maintain a rightmost verified half-open box [l,r). At i<r, initialize z[i]=min(r-i,z[i-l]); this copies only the part already justified inside the box. Compare further characters to extend z[i]. When i+z[i]>r, set l=i and r=i+z[i]. On pattern+# +text, a text position is a full match when its z value reaches m. The delimiter cannot occur in the lowercase alphabet, preventing accidental crossing between pattern and text.",
        "Encode a..z as 1..26 and use base B=31 and modulus P=101 for a visible teaching hash. For a window c0..c(m-1), H=(sum(code(cj)*B^(m-1-j))) mod P. Precompute power=B^(m-1) mod P, remove outgoing*power, normalize the remainder, multiply by B and add the incoming code. Build the initial window and pattern hashes in O(m) work. C/C++/C#/Java can produce negative remainders after subtraction, so add P after a negative remainder; Python's positive-modulus remainder is already normalized.",
        "A small modulus makes a collision easy to inspect: hash(aa)=(1*31+1) mod 101=32 and hash(di)=(4*31+9) mod 101=32. In text diaa, the first window passes the hash filter but fails its first character comparison. Only the final aa at index two is a real match. A larger or double hash lowers collisions under suitable assumptions, but does not create a deterministic equality proof. This exercise always checks every character of a candidate window and therefore cannot report the di collision as an occurrence.",
        "Use Z when prefix matches at many positions are useful, including border/period reasoning and exact offline search. KMP has a smaller pattern-sized working table and can naturally consume a stream. Verified Rabin–Karp can reuse fingerprints for many windows, but its worst-case candidate verification may be expensive. For multiple patterns, a trie-based automaton can share work; a suffix structure supports richer substring queries after preprocessing. Choose according to query pattern, storage and correctness assumptions rather than treating hashing as universally constant-time matching.",
        "Do not copy a full mirrored Z value past r; only r-i positions are already proved equal. Do not move r backwards. Do not report a hash hit without comparing the characters, omit the final legal window, or compute B^m when removing the highest-power character from a length-m window. The Z table retains partial matches as well as full ones. For an empty pattern the table on #+text is all zeros, while the rolling search reports every boundary. For a too-long pattern the table still exists but no occurrence can match.",
        "Exact search may be used to filter log records or compare sequence fragments. Fingerprints are also useful for candidate grouping and cached comparison, with deterministic verification when equality matters. These arithmetic hashes are not cryptographic authentication and do not certify file integrity. The programs use the same ASCII contract across C/C++/C#/Python/Java, keeping language representation separate from the algorithm. The collision example and the overlapping-match example show why correctness and resource analysis require explicit edge conditions.",
        "Read pattern then text on two lines, each containing 0..4000 lowercase ASCII letters. On line one print every Z value of pattern+# +text, starting with z[0]=0, as space-separated integers in sequence order. This table includes partial matches in both the pattern and the text. On line two print verified base-31/mod-101 rolling-hash match starts as increasing space-separated indices, or -1 for none. An empty pattern matches all n+1 boundaries; its Z table has n+1 zero entries. Implement both procedures and reject false fingerprint hits by exact comparison.",
    ]
    output = []
    for compare, sections, identity, title, cases, traces in [
        (
            False,
            first,
            "chapter-roadmap-strings",
            "String representation, borders and KMP search",
            [
                ("aba\nababa\n", "0 2"),
                ("aa\naaaa\n", "0 1 2"),
                ("\nabc\n", "0 1 2 3"),
                ("abc\n\n", "-1"),
                ("abcd\nab\n", "-1"),
                ("ababac\nababababac\n", "4"),
                ("x\naaaa\n", "-1"),
            ],
            [
                [
                    "Build pi=[0,0,1] for aba.",
                    "The first full match ends at index two; report zero and retain j=1.",
                    "Continue to index four; the overlapping match begins at two.",
                ],
                [
                    "Build pi=[0,1] for aa.",
                    "After each match keep one a through the border fallback.",
                    "The four-character text has three length-two windows, starting 0,1,2.",
                ],
            ],
        ),
        (
            True,
            second,
            "chapter-strings-z-and-rolling-hash",
            "Z boxes, rolling hashes and verified collisions",
            [
                ("aa\ndiaa\n", "0 1 0 0 0 2 1\n2"),
                ("aba\nababa\n", "0 0 1 0 3 0 3 0 1\n0 2"),
                ("\n\n", "0\n0"),
                ("aa\ndi\n", "0 1 0 0 0\n-1"),
                ("aaa\naaaa\n", "0 2 1 0 3 3 2 1\n0 1"),
                ("abc\n\n", "0 0 0 0\n-1"),
                ("longer\nno\n", "0 0 0 0 0 0 0 0 0\n-1"),
            ],
            [
                [
                    "Z on aa#diaa gives z[5]=2, corresponding to text start two.",
                    "The di window and aa pattern both hash to 32, but exact comparison rejects di.",
                    "The first output line retains all seven Z values; the rolling matcher reports only index two on the second line.",
                ],
                [
                    "Z values at sequence positions four and six reach pattern length three.",
                    "The rolling verifier checks both genuine length-three matches.",
                    "The table also shows partial one-character prefixes at positions two and eight; the rolling matcher prints starts zero and two.",
                ],
            ],
        ),
    ]:
        code = implementations(compare)
        exercise = task(
            "model",
            "Build the Z table and verify rolling-hash matches" if compare else "Implement the exact matching contract",
            sections[-1],
            cases,
            sections[6],
            kind="write",
            starter={lang: LANGUAGES[lang]["template"] for lang in code},
            concepts=[title, "Preserve exact equality and overlap boundaries"],
        )
        exercise["reference"] = code
        cost = complexity(
            "n is the text length, m the pattern length and k the number of emitted occurrences, under the explicitly fixed lowercase ASCII alphabet.",
            "O(n+m+c*m) for the combined Z/verified-hash program, with c candidate hash hits; O(n*m+n+m) worst case"
            if compare
            else "Theta(n+m+k+1) aggregate work, including reading input and writing matches",
            "O(n+m+k+1) Z sequence/table and occurrence lists; rolling arithmetic alone uses constant scalar state"
            if compare
            else "O(m+k+1) prefix table and retained match list beyond input",
            "O(n+m+k+1) including input buffers, tables and output; C's bounded allocator capacity changes constants.",
            (
                [
                    "The Z loop advances i once per sequence position. Any new successful comparison outside the current box advances r; copied interior values avoid rechecking the known prefix. Total Z work is O(n+m).",
                    "Rolling setup computes m hash digits and m-1 powers. Every shift performs constant modular arithmetic, giving O(n+m) filter work.",
                    "Each of c hash-equal windows compares up to m characters, adding O(c*m); c<=max(0,n-m+1). Even genuine repeated matches can attain the worst-case verification cost.",
                    "The complete Z table contributes n+m+1 output cells, including partial matches. Its concatenated sequence, table and saved matches occupy linear storage; a hash counter does not replace those buffers.",
                ]
                if compare
                else [
                    "Prefix construction increases j at most m times; each fallback strictly lowers j, so aggregate fallback work is O(m).",
                    "During text search the cursor advances n times, and j can increase at most once per consumed character. Charge each fallback to an earlier increase for O(n) total work.",
                    "Each full match is emitted once, adding O(k) work; an empty pattern produces k=n+1 boundaries. Reading n+m characters establishes the linear input term.",
                    "The prefix table has m entries and the match list k. Input buffers store n+m characters; fixed scalar cursors add constant state, yielding the stated auxiliary and total bounds.",
                ]
            ),
            "Both procedures report exact results on all valid inputs. The verified hash uses a deliberately fixed small modulus; no random-input or random-hash expectation is assumed. Empty and too-long patterns are explicit boundary branches."
            if compare
            else "KMP retains linear aggregate matching work even for repeated prefixes. A no-match input may still read every text character. Empty-pattern output is linear in n because every boundary must be emitted.",
            "Character access and small modular arithmetic are constant work under the bounded ASCII contract. Output bytes and input parsing are included separately from comparisons; Unicode normalization is outside this executable specification.",
        )
        quiz = (
            [
                question(
                    "predict",
                    "For aa in diaa, which start survives exact hash verification?",
                    ["2", "0 and 2", "0"],
                    0,
                    "Both di and aa hash to 32, but di differs from aa. Only the final window is an exact match.",
                ),
                question(
                    "debug",
                    "When i lies inside a Z-box [l,r), how much of z[i-l] may be copied without new comparisons?",
                    ["At most min(r-i,z[i-l])", "Always all of z[i-l]"],
                    0,
                    "Only the interval ending before r was previously verified. Any prefix extension past that boundary needs character comparisons.",
                ),
                question(
                    "complexity",
                    "Why can this verified Rabin-Karp program take quadratic work?",
                    [
                        "Many matching fingerprints can each trigger up to m character comparisons.",
                        "Computing a remainder always loops over every text position.",
                    ],
                    0,
                    "Filtering is linear but c candidate windows may each require m checks, giving O(n+m+c*m) and quadratic worst-case growth.",
                ),
                question(
                    "explain",
                    "Does replacing modulus 101 with a larger prime make hash equality a deterministic proof of equal text?",
                    [
                        "No; distinct strings can still share the same finite fingerprint.",
                        "Yes; every prime creates an injective map over all strings.",
                    ],
                    0,
                    "A finite fingerprint range cannot represent every possible string uniquely. Exact verification retains correctness after candidate filtering.",
                ),
                question(
                    "assessment",
                    "Why is # a valid delimiter in the demonstrated Z search?",
                    [
                        "The input alphabet contains only lowercase ASCII letters.",
                        "A delimiter may occur freely in either input without affecting any proof.",
                    ],
                    0,
                    "The declared alphabet excludes #, preventing a prefix match from crossing the pattern/text separator as if it were input text.",
                ),
            ]
            if compare
            else [
                question(
                    "predict",
                    "Which occurrences of pattern aa are reported in text aaaa?",
                    ["0 1 2", "0 2", "0"],
                    0,
                    "Every length-two window matches; retaining the length-one border after each match includes both overlapping occurrences.",
                ),
                question(
                    "debug",
                    "What breaks when KMP sets j=0 unconditionally after a full match?",
                    ["Overlapping matches can be missed.", "The prefix table becomes longer than the text."],
                    0,
                    "The completed pattern may have a nonempty border that is already a valid start for the next overlapping occurrence.",
                ),
                question(
                    "complexity",
                    "Why do KMP's fallback while-loops still have linear aggregate work?",
                    [
                        "Each decrease can be charged to an earlier bounded prefix-length increase.",
                        "Every nested loop automatically performs a constant number of steps.",
                    ],
                    0,
                    "The matched prefix length cannot fall more times than it rose, and it rises at most once per newly consumed character.",
                ),
                question(
                    "explain",
                    "Is a Java UTF-16 code-unit offset always the same as a Python Unicode-code-point offset?",
                    [
                        "No; supplementary code points occupy two Java char positions.",
                        "Yes; every Unicode code point occupies one UTF-16 char.",
                    ],
                    0,
                    "The lowercase ASCII contract makes offsets agree here. General text needs an explicit encoding and indexing convention.",
                ),
                question(
                    "assessment",
                    "What does an empty pattern match in a text of length three under this contract?",
                    ["Four boundaries: 0,1,2,3", "No positions", "Only position zero"],
                    0,
                    "The explicitly chosen empty-pattern rule includes every boundary before, between and after text characters.",
                ),
            ]
        )
        row = unit(
            identity,
            "roadmap-strings",
            title,
            "intermediate",
            sections[0],
            sections,
            [
                example(
                    title + ": case " + str(i + 1), cases[i][0], traces[i], cases[i][1], sections[2 if i == 0 else 6]
                )
                for i in range(2)
            ],
            [implementation(lang, text, cases[0][0], cases[0][1], sections[2]) for lang, text in code.items()],
            cost,
            quiz,
            [exercise],
            simulation={"kind": "trace", "cells": traces[0], "steps": traces[0]},
            references=REFERENCES,
            practice=[
                "foundation-strings-distinct-substrings",
                "foundation-strings-minimum-rotation",
                "foundation-strings-palindrome-coverage",
                "foundation-integer-interpreter",
                "foundation-compressed-character",
            ],
        )
        output.append(row)
    return output
