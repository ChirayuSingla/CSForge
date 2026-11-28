"""Three distinct advanced extensions of the string-search chapters."""

from . import string_programs as f
from .foundation_pack import make as base_make


def make(*args, **kwargs):
    return base_make(*args, primary="roadmap-strings", **kwargs)


PROBLEMS = [
    make(
        "strings-distinct-substrings",
        "Count distinct substrings without materializing them",
        "Hard",
        f.distinct_substrings,
        "Return the number of different nonempty contiguous substrings. Equal spellings count once even when they occur at multiple positions. Do not construct the quadratic set of all substring copies. This extension requires suffix-automaton end-position classes or an equivalently efficient exact suffix structure; hash-only equality is insufficient.",
        "Field text: 0..20000 lowercase ASCII letters. Return one exact integer, excluding the empty substring. Required bound: O(n) expected dictionary work for a fixed alphabet, or O(n log n) exact suffix-array construction; O(n^2) enumeration is outside the intended resource budget.",
        [
            ({"text": "ababa"}, 9),
            ({"text": ""}, 0),
            ({"text": "aaaa"}, 4),
            ({"text": "abc"}, 6),
            ({"text": "banana"}, 15),
            ({"text": "a" * 20000}, 20000),
        ],
        [
            "Group substrings with the same possible ending positions instead of storing each spelling.",
            "A suffix-automaton state represents every length from len(link(state))+1 through len(state). Cloning splits a state when the shortest required length changes.",
            "Build the automaton online, copying transitions for clone states and redirecting the affected suffix chain. Sum len(state)-len(link(state)) over noninitial states; each distinct nonempty substring belongs to exactly one represented length interval.",
        ],
        "O(n) expected map work for the fixed 26-character alphabet",
        "O(n) states/transitions and retained input",
        [
            "The automaton has O(n) states, including clones; its transition updates have linear aggregate work for a fixed alphabet.",
            "Each clone copies at most 26 outgoing entries. Dictionary operations use the stated expected model, not a collision-free worst-case claim.",
            "The count is a sum over state length intervals; no substring text is materialized and output occupies one bounded counter.",
        ],
        kind="optimize",
    ),
    make(
        "strings-minimum-rotation",
        "Find the earliest lexicographically minimum cyclic rotation",
        "Hard",
        f.minimum_rotation,
        "A cyclic rotation moves a prefix to the end without changing the cyclic order. Return the lexicographically smallest rotation and, when periodicity produces the same best spelling at several positions, its smallest original starting index. Do not sort or construct all n rotations. Prerequisites: candidate elimination, lexicographic comparison and periodic strings.",
        "Field text: 0..20000 lowercase ASCII letters. Return {index,rotation}. For empty input use index zero and the empty string. For nonempty input rotation starts at 0<=index<n. Require O(n) work and O(n) storage including the returned string.",
        [
            ({"text": "baca"}, {"index": 3, "rotation": "abac"}),
            ({"text": ""}, {"index": 0, "rotation": ""}),
            ({"text": "abab"}, {"index": 0, "rotation": "abab"}),
            ({"text": "aaaa"}, {"index": 0, "rotation": "aaaa"}),
            ({"text": "cba"}, {"index": 2, "rotation": "acb"}),
            ({"text": "b" * 19999 + "a"}, {"index": 19999, "rotation": "a" + "b" * 19999}),
        ],
        [
            "Compare two candidate starts in the doubled string, retaining their common-prefix length.",
            "When a mismatch follows k equal symbols, discard k+1 starts from the losing side; each has a corresponding strictly better shifted candidate.",
            "Advance only the losing start, avoid equal candidate indices and reset the compared prefix. Stop when a start leaves the original range or a full length matches; the smaller surviving index resolves periodic ties.",
        ],
        "Theta(n+1) character work including output",
        "Theta(n+1) doubled text and output; constant scalar comparison state",
        [
            "A mismatch advances a candidate by the matched-prefix length plus one, so repeated comparisons can be charged to forward candidate movement.",
            "The two starts only advance through the original n positions; a final all-equal comparison inspects at most n characters.",
            "Constructing the doubled buffer and the chosen length-n output takes linear time/storage; no n-by-n rotation table is retained.",
        ],
        kind="optimize",
    ),
    make(
        "strings-palindrome-coverage",
        "Count palindrome intervals covering every position",
        "Hard",
        f.palindrome_coverage,
        "For each character position, count nonempty palindromic substring OCCURRENCES whose interval contains it. Identical spellings at different intervals are different occurrences. Returning only the longest palindrome, center radii, or the total palindrome count does not answer the per-position coverage question. Avoid expanding every palindrome and updating all of its positions. Prerequisites: odd/even Manacher radii, affine range additions and prefix reconstruction.",
        "Field text: 0..5000 lowercase ASCII letters. Return an n-element integer list; empty input returns []. Require O(n) time and O(n) space. Every single-character interval is a palindrome. The result for an all-equal text is coverage[i]=(i+1)*(n-i).",
        [
            ({"text": "aba"}, [2, 2, 2]),
            ({"text": ""}, []),
            ({"text": "aaa"}, [3, 4, 3]),
            ({"text": "abba"}, [2, 3, 3, 2]),
            ({"text": "abc"}, [1, 1, 1]),
            ({"text": "a" * 5000}, [(i + 1) * (5000 - i) for i in range(5000)]),
        ],
        [
            "Compute maximal odd/even palindrome radii with a mirrored rightmost interval, so repeated equal runs do not force quadratic expansion.",
            "An odd center c of radius r contributes r-|i-c| to position i inside its maximal interval. The contribution is one increasing affine segment and one decreasing segment. Derive the analogous two segments around an even gap.",
            "Range-add slope and constant to two difference arrays: odd left uses i+(r-c), odd right -i+(r+c); even left uses i+(r-c+1), even right -i+(r+c). Prefix the two arrays and evaluate slope*i+constant at each position.",
        ],
        "Theta(n+1) character/range work",
        "Theta(n+1) radii, difference arrays, result and retained text",
        [
            "In each Manacher pass the rightmost covered boundary advances only n times; mirrored radii avoid redoing known interior comparisons.",
            "Each of n centers contributes at most four affine range updates, independently of how many palindromes it represents.",
            "Two prefix accumulators reconstruct all n coverage values in one pass. Counts fit signed 64 bits; an output cell stores one interval count rather than an interval list.",
        ],
        kind="optimize",
    ),
]
