"""Exclusive prefixes, inclusion-exclusion and offline difference ledgers."""

from ..code_execution.runtimes import LANGUAGES
from .authoring import ALGORITHMS, complexity, example, implementation, question, task, unit
from .prefix_languages import rectangle_programs


def lesson():
    from ..leetcode.prefix_pack import PROBLEMS

    sections = [
        "An exclusive prefix stores the sum before a boundary. For n values, allocate n+1 boundaries and set P[0]=0. P[i+1]=P[i]+a[i]. The sum of [l,r) is P[r]-P[l], because the earlier prefix cancels exactly the entries before l. This chapter assumes array indexing, signed arithmetic and nested loops. It extends the same idea to rectangles, then uses a difference table to apply many updates before answering queries.",
        "Scanning every interval repeats work when ranges overlap. For n static values and q queries, building one table costs Theta(n), then each query takes one subtraction, giving Theta(n+q) instead of O(nq). The table is an additional representation of the same data. If a single original value changes, every later cumulative total may change; static prefixes trade fast reads for expensive immediate updates. A batch of updates can use differences and rebuild once instead.",
        "Let S[r][c] sum rows before r and columns before c, with a zero row and column at the border. Query [a,c) rows and [b,e) columns by S[c][e]-S[a][e]-S[c][b]+S[a][b]. Subtracting the top and left regions removes their shared corner twice, so add that overlap back once. To add x on the same rectangle, record +x at (a,b), -x at (c,b), -x at (a,e), and +x at (c,e) in a difference grid. Cumulative sums over both axes turn these four corner impulses into x inside the rectangle and zero outside.",
        "Use half-open boundaries consistently: the right/bottom endpoints are excluded, and an equal pair of endpoints describes an empty span. Empty updates cancel at identical difference coordinates; empty queries subtract identical prefixes and yield zero. Sentinel positions at row R and column C are valid difference coordinates even though they are outside the real cells. The programs reconstruct only the R by C actual grid, then answer every query after all updates. They do not claim an online interleaving guarantee.",
        "A difference table is the inverse of accumulation: for one dimension D[i]=A[i]-A[i-1], taking A[-1]=0, and adding to [l,r) changes only D[l] and D[r]. In two dimensions the signs are the product of row and column starts/stops. Each update therefore changes four counters, regardless of area. Rebuilding costs one pass over all cells; a dense table still needs space proportional to its dimensions even if most updates touch only a few coordinates.",
        "For dynamic 1D point updates and prefix queries, a Fenwick tree retains partial sums in intervals and updates them logarithmically. Sparse offline rectangle coverage can instead sweep one axis and compress relevant coordinates on the other. Signed prefixes are not sorted in general; use equality counts, an ordered rank structure, or a monotone deque justified by dominance. Prefix XOR also supports cancellation because XOR is its own inverse. Prefix minima alone cannot remove an earlier minimum from a later prefix.",
        "Common defects include mixing inclusive and exclusive endpoints, forgetting the add-back overlap, using an unpadded array for an update ending at the border, and aliasing all Python rows to one list. Each cell can reach absolute value U times 1000000; summing up to 1600 cells can exceed 32 bits. C/C++ use long long and Java/C# use long. Python integers represent these exact results too. Empty and negative cases are deliberate tests rather than assumptions that all values increase.",
        "A summed-area table supports repeated image-window measurements, spatial totals and ledger reports. In a rotated grid, Manhattan neighborhoods can become square prefix queries if unmapped cells contribute zero. Frequency parity and signed subarray counts use prefix differences as keys, retaining multiplicity of repeated boundaries. For versioned range additions, a sparse tree can retain both differences and index-weighted differences, deriving a prefix total without copying a billion-element array.",
        "Read R C U Q on the first line: 1<=R,C<=40 and 0<=U,Q<=100. The grid starts at zero. Read U lines a b c e delta, adding the signed delta to [a,c) by [b,e), with 0<=a<=c<=R, 0<=b<=e<=C and abs(delta)<=1000000. Read Q lines a b c e with the same boundary rules. Print the exact rectangle sum after all updates, one per line. Empty rectangles are legal. Use four difference corners per update, reconstruct values, then answer using a padded 2D prefix table.",
    ]
    cases = [
        ("2 3 2 5\n0 0 2 2 2\n1 1 2 3 -1\n0 0 2 3\n1 1 2 3\n0 1 2 2\n0 0 1 1\n1 2 1 3\n", "6\n0\n3\n2\n0"),
        ("1 1 2 3\n0 0 1 1 9\n0 0 0 1 -7\n0 0 1 1\n0 0 1 0\n0 0 0 0\n", "9\n0\n0"),
        ("3 2 0 2\n0 0 3 2\n1 1 2 2\n", "0\n0"),
        ("2 2 2 1\n0 0 2 2 5\n0 0 2 2 -5\n0 0 2 2\n", "0"),
        ("1 3 2 3\n0 0 1 3 -7\n0 2 1 3 5\n0 1 1 3\n0 0 1 3\n0 2 1 3\n", "-9\n-16\n-2"),
        ("2 2 1 0\n0 0 2 2 7\n", ""),
        (
            "40 40 3 2\n0 0 40 40 1000000\n0 0 40 40 1000000\n0 0 40 40 1000000\n0 0 40 40\n39 39 40 40\n",
            "4800000000\n3000000",
        ),
    ]
    traces = [
        [
            "The first update adds two to both rows and the first two columns.",
            "The second update subtracts one in row one, columns one and two.",
            "The reconstructed grid is [2,2,0] and [2,1,-1]. Its whole total is six.",
            "The middle-column query retains 2+1=3. An empty row interval contributes zero.",
        ],
        [
            "Add nine at the only real cell.",
            "The second update has equal row endpoints, so its start/stop corner changes cancel.",
            "The whole query returns nine, and both empty queries return zero.",
        ],
    ]
    code = rectangle_programs()
    exercise = task(
        "model",
        "Implement an offline rectangle-update ledger",
        sections[-1],
        cases,
        sections[6],
        starter={lang: LANGUAGES[lang]["template"] for lang in code},
        concepts=["Exclusive boundaries", "Use two-axis differences and add back the shared prefix corner"],
    )
    exercise["reference"] = code
    result = unit(
        "chapter-prefix-sums",
        "prefix-sums",
        "Exclusive prefix sums and rectangle difference arrays",
        "beginner",
        sections[0],
        sections,
        [
            example(
                "A signed overlap" if i == 0 else "Empty ranges at the boundary",
                cases[i][0],
                traces[i],
                cases[i][1],
                sections[2 if i == 0 else 6],
            )
            for i in range(2)
        ],
        [implementation(lang, source, cases[0][0], cases[0][1], sections[2]) for lang, source in code.items()],
        complexity(
            "R and C are grid dimensions, U is the number of offline updates, and Q is the number of rectangle queries.",
            "Theta(R*C+U+Q) bounded-word work",
            "Theta((R+1)(C+1)) words for two padded tables and constant command state",
            "Theta((R+1)(C+1)) live program words with streamed input/output; storing the emitted results adds Theta(Q).",
            [
                "Each update touches four boundary coordinates, giving Theta(U) work independent of its area.",
                "Each real cell uses a constant number of reads/writes for the 2D difference reconstruction and prefix build, giving Theta(R*C).",
                "Four prefix values and three arithmetic operations give each query, so the entire query phase is Theta(Q).",
                "The padded tables each store (R+1)(C+1) fixed-width entries; the programs process one update/query line at a time.",
            ],
            "With fixed dimensions and command counts, the loops do the same work for negative, zero and positive values. Empty ranges cancel algebraically. This is an offline bound; interleaved updates would need a different data structure.",
            "Arithmetic and index access are unit-cost bounded-word operations. A 64-bit signed integer accommodates each cell, prefix, intermediate and query under the declared bounds.",
        ),
        [
            question(
                "explain",
                "Which exclusive prefix expression gives the sum of array positions l through r-1?",
                ["P[r]-P[l]", "P[r]-P[l+1]", "P[l]+P[r]"],
                0,
                "P[l] includes exactly the positions before l. Subtracting it from P[r] leaves the requested half-open interval.",
            ),
            question(
                "predict",
                "What is the middle-column total in the rectangle ledger's first worked case?",
                ["3", "2", "6"],
                0,
                "The reconstructed middle column contains two in row zero and one in row one, so its total is three.",
            ),
            question(
                "debug",
                "Why is the common top-left prefix added back in a rectangle query?",
                ["It was subtracted in both excluded strips.", "Every query needs to add the whole input twice."],
                0,
                "The two excluded strips overlap. Adding the shared prefix once corrects its double subtraction.",
            ),
            question(
                "complexity",
                "After the padded table is built, how much work do Q rectangle queries require?",
                ["Theta(Q) bounded-word work", "Theta(R*C*Q) even with the table"],
                0,
                "Each query reads the same four corners and performs a fixed number of arithmetic operations regardless of its area.",
            ),
            question(
                "assessment",
                "Why does an update with equal top and bottom boundaries leave the grid unchanged?",
                [
                    "Its start and stop difference changes cancel at the same coordinates.",
                    "A zero-height update still changes one row.",
                ],
                0,
                "Each positive row-start corner is paired with a negative row-stop corner at the same row; the cumulative change is zero.",
            ),
        ],
        [exercise],
        simulation={"kind": "trace", "cells": traces[0], "steps": traces[0]},
        practice=[p["id"] for p in PROBLEMS] + ["range-total"],
        references=[ALGORITHMS],
    )
    return result
