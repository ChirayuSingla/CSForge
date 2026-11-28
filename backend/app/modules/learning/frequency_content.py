"""Hash-table mechanics and dense/sparse frequency invariants."""

from ..code_execution.runtimes import LANGUAGES
from .authoring import ALGORITHMS, complexity, example, implementation, question, task, unit
from .frequency_languages import probing_programs, window_programs


def build(topic, title, sections, code, cases, traces, cost, quiz, exercise_title, faulty=None):
    from ..leetcode.frequency_pack import PROBLEMS

    coding = task(
        "model",
        exercise_title,
        sections[-1],
        cases,
        sections[6],
        kind="debug" if faulty else "write",
        starter=faulty or {lang: LANGUAGES[lang]["template"] for lang in code},
        concepts=[title, "Maintain the state invariant before interpreting output"],
    )
    coding["reference"] = code
    row = unit(
        "chapter-" + topic,
        topic,
        title,
        "beginner",
        sections[0],
        sections,
        [
            example(title + ": case " + str(i + 1), cases[i][0], traces[i], cases[i][1], sections[2 if i == 0 else 6])
            for i in range(2)
        ],
        [implementation(lang, source, cases[0][0], cases[0][1], sections[2]) for lang, source in code.items()],
        cost,
        quiz,
        [coding],
        simulation={"kind": "trace", "cells": traces[0], "steps": traces[0]},
        practice=[p["id"] for p in PROBLEMS],
        references=[ALGORITHMS],
    )
    row["content"]["revision"] = [
        quiz[0]["explanation"],
        "Reconstruct the state after each command or window move before reading the output.",
        "Explain the cost for the chosen representation, then contrast it with the alternative described in theory.",
    ]
    return row


def hashing():
    sections = [
        "A hash table stores keys in slots or buckets selected by a reproducible function. A map associates keys with values; a set keeps membership only. The key's equality relation determines identity. A hash helps locate possible matches; different keys may hash to the same position. This chapter assumes arrays, loops, modular arithmetic and worst-case reasoning. It implements a fixed-capacity map so collisions, unsuccessful lookups and deletion behavior are visible rather than hidden inside a library.",
        "Direct addressing needs one slot per possible key, which is wasteful when only a few of a large integer range occur. Hashing maps those possible keys into a smaller range, accepting collisions and resolving them with exact equality. With capacity five, keys 1, 6 and 11 all start at slot one under mathematical modulo. Their collision is expected for that function and does not mean they are the same key. A table must preserve the difference between placement and identity.",
        "In linear probing, inspect home, home+1, and so on with wraparound, stopping after at most one full cycle. Each slot is never used, occupied, or a tombstone left by deletion. A never-used slot ends an unsuccessful search; a tombstone does not. For insertion remember the first tombstone, but keep searching to find an existing copy of the key. Update the existing slot if found; otherwise use the remembered tombstone or the first never-used slot. When neither is available the insertion fails without changing state.",
        "Separate chaining instead keeps a collection of keys in each bucket. With an appropriate uniform collision model, each other key shares a given bucket with probability 1/m; linearity of expectation gives expected bucket size proportional to load n/m. A bounded load then supports expected constant map operations for bounded keys. Linear probing has good locality but creates runs of occupied cells. Its cost depends on the probe distribution and on occupied plus tombstone load, so low live load alone does not prove fast searches.",
        "A table that grows geometrically can rehash after a load threshold, restoring free slots at occasional linear cost. If each resize rebuilds m slots and capacities double, the sequence of rebuild sizes is geometric; total rebuilding work through the largest table is linear in that capacity. This supports an amortized bound for resizing, separately from any expected hashing assumptions. The exercise deliberately fixes capacity so a full-table probe is observable and needs no unmentioned rehash policy.",
        "Use direct addressing for a small dense key universe, a hash map for sparse equality queries, or an ordered tree when sorted traversal and predecessor searches matter. C++ unordered_map, Java HashMap, .NET Dictionary and Python dict provide library abstractions; their internal collision strategies need not match this teaching simulator. A custom key must keep equality and hash consistent while it lives in a table. Choosing a randomized family can reduce crafted collisions under its assumptions; a simple modulo table and a cryptographic digest solve different problems.",
        "Turning a deleted slot into never-used can hide a key later in its probe chain. Inserting immediately into a tombstone can duplicate a key that already exists farther along. Forgetting a full-cycle bound can loop forever on a full table. Also normalize negative keys: C/C++/C#/Java remainder can be negative, whereas Python's positive-modulus result is nonnegative. The implementations use normalized modulo or floorMod. A numeric stored value of -1 is valid and differs from the literal missing response.",
        "Hash tables serve symbol tables, caches, inventory counts and join/grouping work. Equality checks remain essential when correctness depends on exact keys, as in canonical multiset version interning. Load and allocation matter in practice: frequent deletions can leave tombstones that increase search work until a rebuild, while chaining trades pointers and allocations for simpler deletion. The practice pack moves from direct count maps to reversible range counts, ordered count buckets and exact persistent identity.",
        "Read capacity m (1..97) and command count q (0..100) on one line. Then read q lines: S key value, D key, or G key; all keys and values lie in [-1000000,1000000]. Probe from normalized key modulo m in linear order, visiting at most m slots. Count every examined slot, including the one that ends a search; a subsequent write adds no probe. Print one line per command: S prints set P or full P; D prints deleted P or missing P; G prints value P or missing P. P is the probe count. Start with all slots never used. The starter fails after deleting a colliding key; trace its slot-state transition and repair it.",
    ]
    cases = [
        (
            "5 8\nS 1 10\nS 6 60\nD 1\nG 6\nS 11 110\nG 11\nG 16\nG -4\n",
            "set 1\nset 2\ndeleted 1\n60 2\nset 3\n110 1\nmissing 3\nmissing 3",
        ),
        ("2 6\nS 0 4\nS 2 9\nS 4 1\nS 2 -1\nG 2\nD 4\n", "set 1\nset 2\nfull 2\nset 2\n-1 2\nmissing 2"),
        ("1 6\nS 0 9\nD 0\nS 1 7\nG 1\nG 0\nD 0\n", "set 1\ndeleted 1\nset 1\n7 1\nmissing 1\nmissing 1"),
        ("5 5\nS -1 10\nS 4 20\nG 4\nD -1\nG 4\n", "set 1\nset 2\n20 2\ndeleted 1\n20 2"),
        (
            "3 8\nS 0 1\nS 3 2\nD 0\nS 3 9\nD 3\nG 3\nS 6 4\nG 6\n",
            "set 1\nset 2\ndeleted 1\nset 2\ndeleted 2\nmissing 3\nset 3\n4 1",
        ),
        ("3 0\n", ""),
    ]
    traces = [
        [
            "S 1 10 occupies slot one. S 6 60 collides there and occupies slot two.",
            "D 1 leaves a tombstone. G 6 crosses it and finds value 60 after two probes.",
            "S 11 110 remembers slot one, then examines slots two and three before reusing the tombstone.",
            "G 11 finds the new key in one probe; G 16 and G -4 each reach the never-used slot three.",
        ],
        [
            "Both slots become occupied by keys zero and two.",
            "S 4 examines two slots and reports full without changing either entry.",
            "S 2 still updates its existing slot. G 2 returns the valid value -1, not missing.",
        ],
    ]
    cost = complexity(
        "m is the allocated slot count, q the number of commands and P the total number of examined slots across those commands.",
        "Theta(m+q+P); from empty, worst Theta(m+q*min(q,m)), best Theta(m+q)",
        "Theta(m) table storage; Theta(1) incremental probing state",
        "Theta(m+1) live program words with streamed commands/output; retaining all output externally adds Theta(q) words.",
        [
            "Initialize m slot states. Each command performs fixed parsing/output work plus one bounded check per probe.",
            "A home hit or never-used home costs one probe; a full unsuccessful search or a long collision chain can cost m.",
            "Starting empty, command t can visit at most min(t,m) slots: at most t-1 slots have ever been used. Inserting colliding keys realizes the triangular sum until full; remaining absent queries then cost m each. Thus worst P is Theta(q*min(q,m)) for q>0.",
            "The three slot arrays occupy 3m words; probe counters and a remembered tombstone are constant-sized.",
        ],
        "Best and worst depend on the active table state and actual key distribution. This deterministic modulo example makes no uniform-hash expectation claim; tombstones preserve reachability but can extend misses.",
        "Integer arithmetic, bounded tokens and key equality count as constant work. Runtime I/O buffers are separate from the slot model; no hidden resize occurs in the fixed-capacity exercise.",
    )
    quiz = [
        question(
            "explain",
            "Do keys 1 and 6 represent one map entry because both start at slot one for m=5?",
            ["No; the table still compares the full keys.", "Yes; equal home positions define equality."],
            0,
            "A home collision selects a shared starting point, not a shared identity. Probe until exact key equality or a valid stopping condition.",
        ),
        question(
            "predict",
            "How many probes does G 6 use after deleting key 1 in the first trace?",
            ["2", "1", "5"],
            0,
            "It visits the tombstone at slot one and the matching occupied slot two, counting both.",
        ),
        question(
            "debug",
            "Why must S 3 continue past a tombstone when key 3 might already exist?",
            [
                "To update the existing key without creating a duplicate.",
                "To turn the tombstone into a never-used slot.",
            ],
            0,
            "A tombstone can be reused only after the probe establishes absence; the same key may remain farther along the chain.",
        ),
        question(
            "complexity",
            "What is the worst probe count for q absent queries in a full m-slot table?",
            ["q*m", "q", "m+q"],
            0,
            "Each query may visit every slot before failing; summing m probes over q misses gives the product.",
        ),
        question(
            "assessment",
            "Can the table insert a new key after a full cycle if it remembered a tombstone?",
            [
                "Yes; the full cycle proved no existing key, so reuse the tombstone.",
                "No; a never-used slot is the only possible destination.",
            ],
            0,
            "A tombstone is available storage. Completing the cycle proves the key was absent even when no never-used slot remains.",
        ),
    ]
    code = probing_programs()
    faulty = {}
    for lang, source in code.items():
        deletion = "state[found] = 2" if lang == "python" else "state[found]=2"
        assert source.count(deletion) == 1
        faulty[lang] = source.replace(deletion, deletion[:-1] + "0")
    return build(
        "hashing",
        "Hash maps, collisions and tombstone probing",
        sections,
        code,
        cases,
        traces,
        cost,
        quiz,
        "Repair a probing map and preserve exact probe counts",
        faulty,
    )


def frequency():
    sections = [
        "Frequency counting represents a sequence as a multiset: each label maps to its number of occurrences. Unlike a set, a multiset remembers duplicates; unlike the original sequence, it loses their order. This chapter assumes arrays, loops, and basic hash-map operations. It maintains a letter-frequency table for fixed-width windows and reports two different statistics: the largest multiplicity and the number of labels whose count is positive.",
        "Recounting each window repeats work for all shared positions. When a window moves one place, exactly one new character enters and one old character leaves. Updating two counters preserves the same multiset as a full recount, which lets us handle long texts efficiently. A window of aba has two distinct labels but largest multiplicity two; bac has three distinct labels but largest multiplicity one. Neither statistic determines the other in general.",
        "Map a..z to indices zero through twenty-five. Increment the incoming character; if its count moves from zero to one, increment distinct. Once the prefix contains more than width characters, decrement the outgoing character; if its count reaches zero, decrement distinct. After both updates the table describes exactly the last width positions. For a full window, scan 26 counters for the maximum, then report maximum:distinct. The transient state between insertion and removal is not a complete window and is never reported.",
        "Dense arrays suit a known compact alphabet, offering deterministic index access and predictable memory. A sparse map suits large integer or string labels when few are present, but its expected time relies on the hashing assumptions taught in the preceding chapter. Delete a sparse entry when it reaches zero if map size represents distinct count. A dense vector intentionally keeps zero cells. This exercise uses lowercase ASCII so Java/C# code-unit indexing and C/Python/C++ character access agree.",
        "A maintained histogram provides fast updates and summary queries but cannot reconstruct original order. For the shown fixed alphabet, rescanning 26 counters per emitted window is bounded work. For a growing universe of size sigma, that becomes O(sigma) per window. A secondary histogram of occupied counts or a balanced structure can support maxima over a large sparse domain, with its own update and storage costs. Do not silently treat sigma as constant when it is an input dimension.",
        "For an entire static sequence, a single counting pass suffices. Sorting then grouping equal runs gives a deterministic O(n log n) alternative for comparable labels. A moving window needs reversible increments and decrements; offline queries can sometimes reorder ranges to reuse the same table. An anagram key is a complete immutable count vector, so the dictionary still resolves collisions using equality. Parity masks keep only odd/even information and cannot replace exact multiplicities when full counts are required.",
        "Do not update distinct on every addition or removal. Change it only at the zero boundary. Do not subtract text[right-width] before right reaches width; that index belongs outside the processed prefix. Emit the first window when right+1 equals width, and include the final window. In a map, forgetting to delete a zero count overstates distinct; in an array, scanning a fixed alphabet must include all letters. An empty text has no windows under the explicitly defined zero-width convention.",
        "Frequency tables support inventory reconciliation, event summaries, duplicate detection and feature histograms. Real streams may need a queue for departing keys if earlier input cannot be indexed; such a queue uses O(width) retained values. Here the complete text is kept, so outgoing positions can be read directly. Advanced practice separates pair packing from counting possible pairs, maintains extrema under changes and aggregates subtree frequencies without copying every child's table.",
        "Read window width w on the first line and a lowercase ASCII text of length n (0..10000) on the second line. If n=0, w=0 and print -1. Otherwise 1<=w<=n. For each consecutive length-w window, in increasing start order, print highest_multiplicity:distinct_count. Separate the tokens by one space. Do not emit partial windows. Maintain one frequency table, update incoming/outgoing counts and justify the distinct invariant and resource bounds.",
    ]
    cases = [
        ("3\nabaca\n", "2:2 1:3 2:2"),
        ("2\naaba\n", "2:1 1:2 1:2"),
        ("0\n\n", "-1"),
        ("1\nxyz\n", "1:1 1:1 1:1"),
        ("4\naaaa\n", "4:1"),
        ("5\nabcde\n", "1:5"),
        ("3\naaaaab\n", "3:1 3:1 3:1 2:2"),
        ("2\r\nbaba\r\n", "1:2 1:2 1:2"),
    ]
    traces = [
        [
            "The initial aba contains a twice and b once; report 2:2.",
            "Add c and remove the first a. The window bac has three positive counters and maximum one.",
            "Add a and remove b. Window aca has two distinct letters and maximum two.",
        ],
        [
            "The first aa has one positive counter of value two.",
            "Adding b crosses zero upward, while removing an a leaves its count positive: ab gives 1:2.",
            "The final ba has the same multiset as ab, even though its sequence order differs.",
        ],
    ]
    cost = complexity(
        "n is text length, w is the window width, sigma is alphabet size, and k=n-w+1 is the number of windows for nonempty text.",
        "Theta(n+sigma*k+1), hence Theta(n+1) for fixed sigma=26",
        "Theta(sigma) working counters beyond input and output",
        "Theta(n+sigma+k+1) including retained text and output; C/C++ stream results, while the other versions build output buffers.",
        [
            "Every character enters once, and every character except the last w eventually leaves once.",
            "Only a full window triggers a scan of sigma counters. There are exactly n-w+1 such scans for 1<=w<=n.",
            "Under sigma=26, scanning all cells is fixed work per window and k<=n; reading n characters supplies the linear lower bound.",
            "A dense table stores sigma counters plus scalar distinct/index state. The text and any accumulated result buffer contribute separately to total space.",
        ],
        "All valid nonempty texts of the same length and window width perform the same number of table scans, whether they contain one repeated letter or many. Empty input follows a fixed boundary path.",
        "Indices and counters use bounded words. This is a lowercase ASCII contract with fixed alphabet, not a claim that arbitrary text normalization or scanning a growing symbol universe is constant work.",
    )
    quiz = [
        question(
            "explain",
            "What does a frequency table preserve that an ordinary set loses?",
            ["How many occurrences each label has.", "The original order of all occurrences."],
            0,
            "A frequency map preserves multiplicities and discards order; an ordinary set preserves only membership.",
        ),
        question(
            "predict",
            "Which result describes the window bac in the first example?",
            ["1:3", "3:1", "2:2"],
            0,
            "All three letters occur once, so the maximum multiplicity is one and three counters are positive.",
        ),
        question(
            "debug",
            "Should distinct decrease when a departing letter's count goes from two to one?",
            ["No; it still has a positive count.", "Yes; every departure removes a distinct label."],
            0,
            "Distinct counts positive entries. It decreases only on the transition from one to zero.",
        ),
        question(
            "complexity",
            "If alphabet size sigma grows, what is the cost of scanning all bins for each of k windows?",
            ["Theta(sigma*k) for the scans", "Theta(k) regardless of sigma"],
            0,
            "Each scan visits sigma counters. The linear-in-text conclusion depends on the stated fixed alphabet.",
        ),
        question(
            "assessment",
            "Why do the adjacent windows ab and ba yield the same frequency summary?",
            [
                "They have the same multiplicities despite their order.",
                "Frequency counting sorts the original input in place.",
            ],
            0,
            "Each contains one a and one b. The table records counts and does not modify or preserve position order.",
        ),
    ]
    return build(
        "roadmap-frequency-counting",
        "Multisets and moving frequency windows",
        sections,
        window_programs(),
        cases,
        traces,
        cost,
        quiz,
        "Maintain exact window frequencies",
    )


def lessons():
    return [hashing(), frequency()]
