"""First five DSA chapters: explicit contracts and real five-language programs."""

from ..code_execution.runtimes import LANGUAGES
from .authoring import complexity, example, implementation, question, task, unit

REFERENCES = [
    {"title": "GNU C introductory manual", "url": "https://www.gnu.org/software/c-intro-and-ref/manual/html_node/"},
    {"title": "Python language tutorial", "url": "https://docs.python.org/3/tutorial/"},
    {
        "title": "Microsoft C# language reference",
        "url": "https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/",
    },
    {"title": "Oracle Java language basics", "url": "https://docs.oracle.com/javase/tutorial/java/nutsandbolts/"},
    {"title": "ISO C++ Core Guidelines", "url": "https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines"},
]


def programs(py, c, cpp, cs, java, helpers=None):
    helpers = helpers or {}
    return {
        "python": helpers.get("python", "") + "\n" + py + "\n",
        "c": "#include <stdio.h>\n" + helpers.get("c", "") + "\nint main(void){\n" + c + "\nreturn 0;\n}\n",
        "cpp": "#include <iostream>\n#include <algorithm>\nusing namespace std;\n"
        + helpers.get("cpp", "")
        + "\nint main(){\n"
        + cpp
        + "\n}\n",
        "csharp": "using System;\nusing System.Linq;\nclass Program{\n"
        + helpers.get("csharp", "")
        + "\nstatic void Main(){\n"
        + cs
        + "\n}\n}\n",
        "java": "import java.util.*;\npublic class Main{\n"
        + helpers.get("java", "")
        + "\npublic static void main(String[] args){\nScanner in=new Scanner(System.in);\n"
        + java
        + "\n}\n}\n",
    }


def build(
    topic,
    title,
    sections,
    code,
    cases,
    traces,
    time,
    space,
    size,
    derivation,
    case_analysis,
    quiz,
    kind="write",
    starters=None,
):
    identity = "chapter-" + topic
    result = unit(
        identity,
        topic,
        title,
        "beginner",
        sections[0],
        sections,
        [
            example(title + ": worked case " + str(i + 1), cases[i][0], traces[i], cases[i][1], sections[2])
            for i in range(2)
        ],
        [implementation(lang, value, cases[0][0], cases[0][1], sections[2]) for lang, value in code.items()],
        complexity(
            size,
            time,
            space,
            {
                "roadmap-programming-fundamentals": "Theta(1) total bounded numeric state and output; parsing separately visits B textual input bytes.",
                "roadmap-variables-and-data-types": "Theta(1) total for two bounded numeric fields, computed bounds and the fixed result label.",
                "roadmap-loops-and-conditions": "Theta(n) when the input sequence/token buffer is retained. Streaming C/C++/Java versions instead need Theta(1) incremental state beyond bounded I/O buffers.",
                "roadmap-functions": "Theta(1) total bounded scalar input, iterative helper state and two-number output; no call history is retained.",
                "recursion": "Theta(log(n+1)) total including live recursive frames, two bounded input scalars and the bounded-width result.",
            }[topic],
            derivation,
            case_analysis,
            "The numeric contract bounds every intermediate within signed 64-bit range unless stated otherwise. C/C++ use long long, C#/Java use long, and Python uses int. Bounds refer to this program and its stated machine-word model.",
        ),
        quiz,
        [
            task(
                "model",
                title + ": implement the contract",
                sections[-1],
                cases,
                sections[6],
                kind=kind,
                starter=starters
                or {
                    lang: "// Implement the stated input/output contract.\n" + LANGUAGES[lang]["template"]
                    if lang != "python"
                    else "# Implement the stated input/output contract.\n"
                    for lang in code
                },
                concepts=[title, sections[0]],
            )
        ],
        simulation={"kind": "trace", "cells": ["Read and validate the input contract", *traces[0]], "steps": traces[0]},
        references=REFERENCES,
    )
    result["content"]["code_tasks"][0]["reference"] = code
    result["content"]["revision"] = [
        quiz[0]["explanation"],
        "Reproduce both worked traces and explain each intermediate value.",
        "Re-derive the work and storage bounds, then solve the linked Easy, Medium and Hard assignments without revealing a reference solution.",
    ]
    return result


def lessons():
    out = []
    code = programs(
        "q,price,fee=map(int,input().split())\nprint(q*price+fee)",
        'long long q,price,fee; if(scanf("%lld%lld%lld",&q,&price,&fee)!=3)return 1; printf("%lld\\n",q*price+fee);',
        "long long q,price,fee; if(!(cin>>q>>price>>fee))return 1; cout<<q*price+fee<<'\\n';",
        "long[] v=Console.ReadLine()!.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries).Select(long.Parse).ToArray(); Console.WriteLine(v[0]*v[1]+v[2]);",
        "long q=in.nextLong(),price=in.nextLong(),fee=in.nextLong(); System.out.println(q*price+fee);",
    )
    out.append(
        build(
            "roadmap-programming-fundamentals",
            "From a problem contract to a complete program",
            [
                "A program represents a computation as precise operations on data. Its observable behavior connects an input representation to an output representation. An algorithm describes the method; a concrete implementation also chooses types, syntax, libraries and an execution environment. Begin by stating which inputs are valid and what result each valid input requires. No programming prerequisite is assumed here beyond whole-number arithmetic and reading a short sequence of instructions.",
                "A contract removes ambiguity before code is written. An invoice might charge a fee per order or per item, use integer cents or decimal currency, and allow or reject an empty order. Those choices produce different answers. This chapter’s quote is quantity times unit_price_cents plus one order_fee_cents. Keeping the contract visible makes examples, tests and implementations agree about what is being computed.",
                "Execute the program in three phases: parse three input integers, evaluate the expression, and format one output integer. With quantity three, price 125 cents and fee 20 cents, multiplication produces 375 and addition produces 395. Multiplication binds more tightly than addition in all five examples. Parentheses can still document the intended grouping; replacing `q*price+fee` with `q*(price+fee)` changes the specified computation.",
                "Use a small complete program to establish a baseline before introducing abstractions. Save Python as main.py, C as main.c, C++ as main.cpp, C# as Program.cs and Java as Main.java in Code Lab. The application executes each in its detected isolated runtime; missing runtimes require building the existing images. A successful compilation checks syntax and selected types, while a passing example checks only that finite input, not every contractual case.",
                "Integer cents avoid binary floating-point rounding for this calculation, and a wide integer makes the range proof simple. The largest result is 1000000*1000000+1000000=1000001000000, which fits a signed 64-bit value. This representation cannot express fractional cents or an unstated percentage rule. Choosing a convenient representation always creates a domain boundary that should be documented.",
                "A spreadsheet formula, pure function or batch API could implement the same arithmetic, but would expose different input and output interfaces. An interactive prompt is useful for a person; a judge needs only the specified output, with no extra labels. Separate presentation from calculation so a future UI can reuse the rule without changing the numerical contract or duplicating its assumptions.",
                "Common errors include charging the fee once per item, treating cents as whole currency units, printing explanatory prompts into judged output, or reading the tokens in the wrong order. In C, scanf needs addresses and the correct %lld conversion for long long. Java and C# long are 64-bit signed values; Python int grows as needed, but that does not remove the contract’s explicit bounds.",
                "Billing pipelines, unit conversion and sensor processing all start with this input-transform-output structure. In a real billing system, taxes, refunds, authorization, decimal rounding and audit records require additional explicit rules. The small quote is a deterministic arithmetic exercise, not a production payment system. A correct isolated calculation is one component whose contract allows it to be tested independently.",
                "Read three whitespace-separated integers q, price and fee on one line. Bounds: 0<=q,price,fee<=1000000. Print exactly q*price+fee as integer cents followed by a newline; the fee is charged once even when q is zero. Implement the same contract in any of the five languages, state the intermediate range proof, and test zero quantity, zero price and the maximum values. Derive the constant arithmetic work without confusing it with reading an unbounded text stream.",
            ],
            code,
            [
                ("3 125 20\n", "395"),
                ("0 999 7\n", "7"),
                ("1000000 1000000 1000000\n", "1000001000000"),
                ("4 0 0\n", "0"),
                ("1 7 3\n", "10"),
            ],
            [
                [
                    "Read q=3, price=125 and fee=20 as integer cents.",
                    "Calculate q*price=375; the fee is not inside this multiplication.",
                    "Add the one-time fee and print 395.",
                ],
                [
                    "Read an order quantity of zero.",
                    "The product is zero, independent of the unit price.",
                    "The contract still charges the one-time fee, so print 7.",
                ],
            ],
            "Theta(1) bounded-word arithmetic",
            "Theta(1) scalar working state",
            "The computation has exactly three bounded integer input fields; B denotes their textual byte count if parsing is analyzed separately.",
            [
                "After parsing, one multiplication and one addition determine the result: T=2 arithmetic operations plus constant assignment/output work.",
                "The number of arithmetic steps does not depend on the numeric quantity q; no item-by-item loop is performed.",
                "With bounded-width integers the dominant term is constant. An unbounded-token parser would separately inspect Theta(B) text bytes.",
                "Three inputs, a product and a total need a constant number of word-sized slots; no quantity-sized array is allocated.",
            ],
            "Zero and maximum inputs follow the same arithmetic path, so best and worst bounded-word computation are constant. No input distribution is needed for that conclusion; arbitrary-precision arithmetic would need a bit-cost analysis if the numeric bounds were removed.",
            [
                question(
                    "explain",
                    "What distinguishes this invoice algorithm from its console interface?",
                    [
                        "The algorithm defines q*price+fee; the interface defines how tokens and output represent it.",
                        "Changing the input token order never changes the meaning of a program.",
                    ],
                    0,
                    "The arithmetic rule and its representation are separate obligations; both must match the problem contract.",
                ),
                question(
                    "predict",
                    "What does the quote program print for 2 100 5?",
                    ["205", "210"],
                    0,
                    "Multiply two items by 100 cents and add the order fee once: 200+5=205.",
                ),
                question(
                    "debug",
                    "Why does q*(price+fee) fail this contract?",
                    [
                        "It charges the order fee q times instead of once.",
                        "Its multiplication always executes more slowly than addition.",
                    ],
                    0,
                    "For q=2 and fee=5 it adds ten fee cents rather than five, changing the required answer.",
                ),
                question(
                    "complexity",
                    "Does a quantity of one million require one million multiplication steps here?",
                    [
                        "No; one bounded-word multiplication handles the quantity.",
                        "Yes; every multiplication is implemented by the source as a quantity-sized loop.",
                    ],
                    0,
                    "The source contains one multiplication expression and no per-item loop; the stated machine-word model bounds its arithmetic cost.",
                ),
                question(
                    "explain",
                    "Why are integer cents and a range proof used?",
                    [
                        "They fix the unit and show that every allowed result fits the chosen wide integer.",
                        "Integer types guarantee that every possible billing policy is correctly implemented.",
                    ],
                    0,
                    "Units and numeric bounds must be explicit; selecting an integer does not decide taxes, rounding or other unstated rules.",
                ),
            ],
        )
    )
    code = programs(
        "width,value=map(int,input().split())\nlow=-(1<<(width-1)); high=(1<<(width-1))-1\nprint('fits' if low<=value<=high else 'overflow')",
        'int width; long long value; if(scanf("%d%lld",&width,&value)!=2)return 1; long long bound=1LL<<(width-1); puts(value>=-bound && value<=bound-1 ? "fits" : "overflow");',
        'int width; long long value; cin>>width>>value; long long bound=1LL<<(width-1); cout<<(value>=-bound && value<=bound-1 ? "fits" : "overflow")<<"\\n";',
        'long[] v=Console.ReadLine()!.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries).Select(long.Parse).ToArray(); long bound=1L<<((int)v[0]-1); Console.WriteLine(v[1]>=-bound && v[1]<=bound-1 ? "fits" : "overflow");',
        'int width=in.nextInt(); long value=in.nextLong(); long bound=1L<<(width-1); System.out.println(value>=-bound && value<=bound-1 ? "fits" : "overflow");',
    )
    out.append(
        build(
            "roadmap-variables-and-data-types",
            "Values, variables and fixed-width representation",
            [
                "A value is a piece of data; a variable provides a name through which a program accesses a value or storage location. A type defines permitted representations and operations. An integer count, Boolean condition, text string and reference are different kinds of data even when a language can convert between some of them. Prerequisites are the input-transform-output contract and whole-number arithmetic from programming fundamentals.",
                "Types make assumptions explicit. A byte-sized field saves space but has fewer representable values than a wide integer. A floating value can represent fractions over a large range with limited precision. Choosing the wrong type can turn a mathematically correct formula into an invalid computation. Before coding, identify units, minimum and maximum values, needed operations, and whether equality must be exact.",
                "An unsigned w-bit integer has 2^w patterns representing 0 through 2^w-1. Two’s-complement signed representation uses the same number of patterns for -2^(w-1) through 2^(w-1)-1. For eight bits these bounds are -128 and 127; there is one more negative magnitude than positive magnitude. This exercise computes the bounds in a wider type and compares without first narrowing the candidate value.",
                "C/C++ long long provides at least 64 bits, and Java/C# long is a signed 64-bit type. Python int has arbitrary precision subject to resources. These examples use wide intermediates to test a smaller hypothetical signed representation. They do not demonstrate the same overflow behavior in every language: C/C++ signed overflow is undefined, Java integer arithmetic wraps, and C# behavior depends on checked context and operation.",
                "A fixed-width representation has predictable storage and efficient machine operations, but its range is finite. Floating-point values trade exactness for fractional representation and range; decimal currency values may not be exactly representable in binary floating point. Python’s growing integers avoid a fixed overflow boundary but arithmetic and storage then depend on bit length. The arithmetic model is part of a complexity argument.",
                "A checked wider type, arbitrary-precision library, fixed-point integer scale or decimal type can each address a different requirement. Explicit conversion states intent but does not establish that a value fits or that no fractional information is lost. Textual digits are characters until parsed. A reference can refer to a mutable object while the variable name itself is rebound independently; aliasing and copying are separate operations.",
                "Check before narrowing, not after: storing 128 in an eight-bit signed slot has already lost the intended original representation. Use a wide literal for shifts, such as 1LL or 1L, and keep shift counts within the declared range. Distinguish assignment from comparison. Integer division and remainder rules differ for negative inputs across languages, so state the quotient convention before translating a formula.",
                "Binary file formats, network fields, counters and database identifiers all depend on exact representation contracts. Bounds validation should happen at the boundary before a value is written into a smaller field. A field’s width is not its meaning: a 16-bit pattern could encode an unsigned count, signed displacement or packed flags. Retain units and interpretation alongside the raw bits.",
                "Read width and value on one line. Bounds: 1<=width<=31 and -1000000000000<=value<=1000000000000. Print fits when -2^(width-1)<=value<=2^(width-1)-1, otherwise overflow. Do not cast value to the proposed width before checking. Explain the asymmetric endpoints, trace boundary examples, and compare the five languages’ actual numeric types without assuming their overflow semantics are identical.",
            ],
            code,
            [
                ("8 127\n", "fits"),
                ("8 128\n", "overflow"),
                ("8 -128\n", "fits"),
                ("8 -129\n", "overflow"),
                ("1 -1\n", "fits"),
                ("1 1\n", "overflow"),
                ("31 1073741823\n", "fits"),
            ],
            [
                [
                    "Eight bits provide 256 patterns and signed bounds -128 through 127.",
                    "The candidate 127 equals the inclusive upper endpoint.",
                    "Return fits without narrowing or modifying the value.",
                ],
                [
                    "Compute the same upper endpoint, 127, in a wide integer.",
                    "Compare the original candidate 128, which is greater than 127.",
                    "Return overflow; casting first would destroy the evidence needed for this check.",
                ],
            ],
            "Theta(1) bounded-width shifts and comparisons",
            "Theta(1) scalar state",
            "width is at most 31 and the candidate is represented in a signed 64-bit-capable type; B denotes textual input size.",
            [
                "Compute width-1 once, shift a wide one once and subtract one for the upper endpoint.",
                "Two boundary comparisons and a Boolean conjunction decide the result; there is no loop over the numeric value.",
                "These are a constant number of bounded machine-word operations, so the dominant term is constant.",
                "Bounds and candidate occupy a fixed number of wide scalar slots. Arbitrarily large w would instead require bit-size arithmetic and storage.",
            ],
            "Both accepted and rejected candidates use constant bounded-word work, with possible short-circuit savings of one comparison. No average distribution is assumed. Input parsing is separately bounded by the number of text characters.",
            [
                question(
                    "explain",
                    "Why does an eight-bit signed two’s-complement value stop at positive 127?",
                    [
                        "There are 256 total patterns shared between -128 and 127.",
                        "Signed representation has only 127 total patterns.",
                    ],
                    0,
                    "The interval has 128 negative values and 128 nonnegative values, accounting for all 256 bit patterns.",
                ),
                question(
                    "predict",
                    "Does the one-bit signed range include both -1 and 1?",
                    ["No; its values are -1 and 0.", "Yes; its values are -1 and 1, with no zero."],
                    0,
                    "Substitute w=1: the lower bound is -1 and upper bound is zero; zero still needs a representation.",
                ),
                question(
                    "debug",
                    "Why must a range checker retain the original wide candidate?",
                    [
                        "Narrowing can change its representation before the bounds comparison.",
                        "Reading a wide integer automatically proves it fits every smaller type.",
                    ],
                    0,
                    "A conversion can discard information; compare the original value against the target type’s limits first.",
                ),
                question(
                    "complexity",
                    "What changes if integers are no longer bounded to machine-word size?",
                    [
                        "Arithmetic and storage must be analyzed using operand bit lengths.",
                        "Every arbitrarily large multiplication remains exactly one constant-time machine operation.",
                    ],
                    0,
                    "Arbitrary-precision implementations represent multiple digits or words, so numeric size affects their work and storage.",
                ),
                question(
                    "explain",
                    "Does explicitly casting a floating value to an integer prove the conversion preserves all information?",
                    [
                        "No; fractions or out-of-range magnitude may be lost or rejected according to language rules.",
                        "Yes; an explicit cast is a mathematical proof of exactness.",
                    ],
                    0,
                    "Syntax expresses an operation, while the value range, rounding rule and representation determine whether it is exact.",
                ),
            ],
        )
    )
    code = programs(
        "import sys\nv=list(map(int,sys.stdin.read().split())); n=v[0]\nrun=best=0\nfor x in v[1:n+1]:\n    if x==1:\n        run+=1\n        if run>best: best=run\n    else: run=0\nprint(best)",
        'int n,x,run=0,best=0; if(scanf("%d",&n)!=1)return 1; for(int i=0;i<n;i++){if(scanf("%d",&x)!=1)return 1;if(x==1){run++;if(run>best)best=run;}else run=0;}printf("%d\\n",best);',
        "int n,x,run=0,best=0; cin>>n; for(int i=0;i<n;i++){cin>>x;if(x==1){run++;if(run>best)best=run;}else run=0;}cout<<best<<'\\n';",
        "int[] v=Console.In.ReadToEnd().Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries).Select(int.Parse).ToArray(); int n=v[0],run=0,best=0; for(int i=1;i<=n;i++){if(v[i]==1){run++;if(run>best)best=run;}else run=0;}Console.WriteLine(best);",
        "int n=in.nextInt(),run=0,best=0; for(int i=0;i<n;i++){int x=in.nextInt();if(x==1){run++;if(run>best)best=run;}else run=0;}System.out.println(best);",
    )
    broken = {
        lang: value.replace("run++;if(run>best)best=run;", "if(run>best)best=run;run++;")
        for lang, value in code.items()
    }
    broken["python"] = code["python"].replace(
        "        run+=1\n        if run>best: best=run", "        if run>best: best=run\n        run+=1"
    )
    out.append(
        build(
            "roadmap-loops-and-conditions",
            "Loop invariants, branches and consecutive runs",
            [
                "A condition selects which operation executes; a loop repeats operations while its guard permits. A loop’s initialization, guard, body and update jointly define its behavior. To reason beyond a few examples, state an invariant that is true at a chosen boundary of every iteration. This chapter assumes variables, Boolean comparisons and the input/output contract from the preceding foundations.",
                "Repeated measurements often need a summary of order rather than a total. The longest consecutive success streak depends on where failures occur, not just how many successes exist. A loop can maintain precisely the information needed so that it never rescans the earlier input. The invariant explains why those few variables are sufficient.",
                "Before processing each next bit, run equals the number of trailing ones in the already processed prefix, and best equals the longest all-one run anywhere in that prefix. On a one, increment run and then compare it with best. On a zero, reset run without reducing best. After the update these claims hold for the extended prefix, proving the transition preserves the invariant.",
                "Initialization gives run=best=0 for the empty prefix. A for loop processes exactly n bits with a half-open index interval [0,n); Python’s slice and the C# token buffer use equivalent positions after the count token. Termination means every input bit belongs to the processed prefix, so best is the required final maximum. For n=0 the loop does no work and returns zero correctly.",
                "The single pass has predictable linear work and constant scan state. It can operate as a stream, although the displayed Python and C# parsers materialize token buffers. Early termination after a zero would be incorrect because a longer streak could occur later. Retaining only the total count of ones loses information about adjacency and cannot answer the question.",
                "Nested loops can enumerate every candidate start/end pair, but they repeat work already summarized by run. A run-length encoded input can be processed by run lengths rather than individual bits if its contract supplies them. A while loop is equally valid when its index update is explicit; choosing for versus while does not by itself change the algorithm’s asymptotic complexity.",
                "The debugging starter updates best before incrementing run, so it forgets the newest success at each comparison. A one-element input [1] exposes the defect immediately. Other mistakes reset best on a failure, use i<=n for a length-n zero-based array, or forget to advance a while-loop index. Repair the invariant, then check the smallest counterexample before testing a large random stream.",
                "Availability streaks, manufacturing checks and event monitoring can use this scan with a carefully defined success predicate. Real event streams also need ordering and missing-event rules: a missing sample is not automatically a failure or success. Parallel summaries can be combined only if each block also records its boundary streaks and whether the entire block succeeds.",
                "Debug the supplied complete program. Read n followed by exactly n binary integers; 0<=n<=10000. Print the longest contiguous run of ones, with zero for empty input. The starter compares best before extending the current run. Correct the order without adding an unnecessary nested scan; preserve the prior maximum when a zero arrives. Explain the invariant and distinguish constant scan state from any parser’s buffered tokens.",
            ],
            code,
            [
                ("7\n1 1 0 1 1 1 0\n", "3"),
                ("1\n1\n", "1"),
                ("0\n", "0"),
                ("4\n0 0 0 0\n", "0"),
                ("5\n1 1 1 1 1\n", "5"),
                ("4\n1 0 1 0\n", "1"),
            ],
            [
                [
                    "The first two ones increase run and best to two; zero resets only run.",
                    "The next three ones increase run to three, so best becomes three.",
                    "The final zero resets run, while best remains three.",
                ],
                [
                    "Initially run and best are zero.",
                    "Process the one: increment run to one before comparing.",
                    "Update best to one, terminate, and print one; the buggy comparison order would print zero.",
                ],
            ],
            "Theta(n) scan time",
            "Theta(1) scan state; Python/C# displayed token buffers use Theta(n)",
            "n is the number of binary measurements; the count token is not itself a measurement.",
            [
                "There are n iterations, each with one bit test and a constant number of updates or comparisons.",
                "A bound T(n)<=c*n+d and the need to inspect every bit for this scan give Theta(n). No input-value-dependent nested loop appears.",
                "All-one and all-zero inputs change branch counts but still process n records, so lower-order constant work does not change the linear dominant term.",
                "Only run, best, index and current bit are needed by a streaming scan; whole-input tokenization in two displayed versions adds linear storage.",
            ],
            "The supplied scan processes all n bits for every valid input, so best, average and worst scan time are Theta(n) for n>0. Empty input takes constant work. Different parsers can change buffering and constants without changing the scan invariant.",
            [
                question(
                    "explain",
                    "What does run mean just before the next bit is processed?",
                    [
                        "The trailing success count of the processed prefix.",
                        "The total number of successes anywhere in the entire input.",
                    ],
                    0,
                    "A zero resets run, so it describes the current suffix; best separately preserves the longest earlier streak.",
                ),
                question(
                    "predict",
                    "What is the longest streak in 1 1 0 1 1 1 0?",
                    ["3", "5"],
                    0,
                    "The two all-one runs have lengths two and three. Five is the total number of ones, which ignores contiguity.",
                ),
                question(
                    "debug",
                    "Which order repairs the starter’s one-element counterexample?",
                    ["Increment run, then update best.", "Update best, then increment run."],
                    0,
                    "The current success must be included before comparing; otherwise the latest prefix is never represented in best.",
                ),
                question(
                    "complexity",
                    "Does placing an if statement inside one n-iteration loop make it quadratic?",
                    [
                        "No; a constant-work branch still contributes O(1) per iteration.",
                        "Yes; every branch creates another implicit n-iteration loop.",
                    ],
                    0,
                    "Count actual operations. A fixed number of comparisons and updates repeated n times gives linear work.",
                ),
                question(
                    "explain",
                    "Why must a zero preserve best?",
                    [
                        "An earlier maximum remains a valid streak even after the current suffix ends.",
                        "best must always equal run, so both must reset together.",
                    ],
                    0,
                    "The invariant separates a local suffix length from the maximum over the processed prefix.",
                ),
            ],
            kind="debug",
            starters=broken,
        )
    )
    code = programs(
        "a,b=map(int,input().split())\ng=gcd(a,b)\nprint(g,0 if g==0 else (a//g)*b)",
        'long long a,b; if(scanf("%lld%lld",&a,&b)!=2)return 1; long long g=gcd(a,b); printf("%lld %lld\\n",g,g==0?0:(a/g)*b);',
        "long long a,b;cin>>a>>b;long long g=gcd(a,b);cout<<g<<' '<<(g==0?0:(a/g)*b)<<'\\n';",
        'long[] v=Console.ReadLine()!.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries).Select(long.Parse).ToArray();long g=Gcd(v[0],v[1]);Console.WriteLine(g+" "+(g==0?0:(v[0]/g)*v[1]));',
        'long a=in.nextLong(),b=in.nextLong(),g=gcd(a,b);System.out.println(g+" "+(g==0?0:(a/g)*b));',
        {
            "python": "def gcd(a,b):\n    while b:\n        a,b=b,a%b\n    return a\n",
            "c": "long long gcd(long long a,long long b){while(b!=0){long long r=a%b;a=b;b=r;}return a;}\n",
            "cpp": "long long gcd(long long a,long long b){while(b!=0){long long r=a%b;a=b;b=r;}return a;}\n",
            "csharp": "static long Gcd(long a,long b){while(b!=0){long r=a%b;a=b;b=r;}return a;}\n",
            "java": "static long gcd(long a,long b){while(b!=0){long r=a%b;a=b;b=r;}return a;}\n",
        },
    )
    out.append(
        build(
            "roadmap-functions",
            "Function contracts, parameters and reusable computation",
            [
                "A function names a computation with parameters, a body and a result or observable effect. A caller supplies arguments; the function operates under its contract and returns control to the caller. A useful signature describes data flowing across that boundary. This chapter assumes variables, conditions and loops, and uses nonnegative integer arithmetic to isolate calling and return behavior.",
                "A named function lets several callers reuse one rule without copying its implementation. The caller can reason from preconditions and postconditions instead of retracing every statement. That abstraction is only reliable when the contract describes side effects as well as return values. A helper that silently reads global input or modifies shared state is harder to reuse and test than one with explicit arguments.",
                "The example helper gcd(a,b) returns the greatest common divisor and does not read input or print. Euclid’s transition replaces (a,b) with (b,a mod b); common divisors are preserved. When b becomes zero, a is the result. Main retains the original input values, calls the helper, then uses g to compute the least common multiple as (a/g)*b, with a declared zero convention.",
                "C/C++ examples declare typed parameters and return long long; C# and Java use static methods returning long; Python binds parameter names to supplied objects and returns an int. Parameter names are local. Updating the helper’s scalar a and b does not reassign the caller’s scalar variables in these examples. Passing a mutable collection would require separate reasoning about aliasing and mutation.",
                "Small pure helpers make tests and refactoring easier, and a contract reduces the caller’s reasoning burden. Calls can add overhead and do not automatically make an expensive algorithm cheap. A correct helper can still be used incorrectly by a caller that violates its preconditions. Choosing an abstraction boundary should preserve a coherent operation rather than merely placing every line in a separate function.",
                "Returning a value, updating a supplied mutable object and writing output are different interfaces. A result record can return several related outputs; a callback can parameterize behavior; a method can combine behavior with object state. Overloading and default arguments are language-specific conveniences rather than a replacement for an unambiguous contract. C does not provide Java-style method overloading by function signature.",
                "Do not confuse printing a value with returning it. Keep the original inputs if a later formula needs them rather than using the helper’s final local state. Check a zero divisor before calculating a/g. Computing a*b before dividing can overflow at wider bounds even when the final result would fit; dividing first is safer but still needs a final range proof.",
                "Parsing, validation, geometry and data processing benefit from independently testable functions. A library routine should explain its valid inputs, output, mutation, error behavior and cost. Testing gcd on zero arguments, equal arguments and coprime arguments checks different contractual edges. The exercise defines gcd(0,0)=0 and lcm=0 when either input is zero, rather than pretending every mathematical convention is universal.",
                "Read two nonnegative integers a and b on one line, each at most 1000000. Implement a separate gcd helper, then print gcd(a,b) and lcm(a,b) separated by one space. Use zero for the lcm when either input is zero and define gcd(0,0)=0. Preserve caller inputs, keep I/O outside the helper, derive why the remainder transition is valid, and justify both the logarithmic iteration count and the 64-bit intermediate bound.",
            ],
            code,
            [
                ("18 24\n", "6 72"),
                ("0 7\n", "7 0"),
                ("0 0\n", "0 0"),
                ("13 17\n", "1 221"),
                ("1000000 999999\n", "1 999999000000"),
                ("6 6\n", "6 6"),
            ],
            [
                [
                    "Call gcd(18,24): successive pairs are (24,18),(18,6),(6,0).",
                    "Return six; the caller still retains 18 and 24.",
                    "Compute (18/6)*24=72 and print 6 72.",
                ],
                [
                    "Call gcd(0,7); its first transition gives (7,0).",
                    "Return seven without changing the caller’s zero argument.",
                    "The lcm zero convention applies, so print 7 0.",
                ],
            ],
            "O(log(max(a,b)+1)) bounded-word remainder iterations",
            "Theta(1) iterative helper state",
            "a and b are nonnegative inputs bounded by one million; the iteration analysis considers their magnitudes under word arithmetic.",
            [
                "Each Euclidean iteration performs one remainder and a constant number of assignments.",
                "Within two nonterminal iterations the smaller positive operand decreases by at least a factor of two, bounding the iteration count logarithmically.",
                "Therefore T<=c*log(max(a,b)+1)+d; fixed call and output work is lower order for growing magnitudes.",
                "The iterative helper retains only a,b and remainder. It does not allocate a recursion stack or a list of all prior pairs.",
            ],
            "A zero second argument returns immediately in constant work. Consecutive Fibonacci-like inputs produce the logarithmic worst iteration count. No average distribution is assumed; the +1 keeps the expression defined at both-zero input.",
            [
                question(
                    "explain",
                    "Which interface makes the gcd helper independently testable?",
                    [
                        "Accept its numbers as arguments and return the gcd without console I/O.",
                        "Read whichever global input happens to exist and print from inside every loop.",
                    ],
                    0,
                    "Explicit parameters and a result separate the numerical rule from console representation and make tests reproducible.",
                ),
                question(
                    "predict",
                    "After gcd(a,b) returns in these programs, has main’s original a been replaced by the gcd?",
                    [
                        "No; the helper updates local scalar parameters.",
                        "Yes; a local parameter always reassigns every caller variable with the same name.",
                    ],
                    0,
                    "The shown scalar parameter bindings are local; a mutable referenced object would require separate mutation analysis.",
                ),
                question(
                    "debug",
                    "Why is printing inside a helper different from returning its value?",
                    [
                        "Printing creates an output effect; a return supplies a value for the caller’s next expression.",
                        "The caller automatically parses every printed value as a return value.",
                    ],
                    0,
                    "Only the defined return channel supplies the function result; console text is not implicitly converted into a caller variable.",
                ),
                question(
                    "complexity",
                    "Does calling a helper make all of its internal work constant?",
                    [
                        "No; a caller’s cost includes the helper’s actual operations.",
                        "Yes; every function name represents exactly one machine instruction.",
                    ],
                    0,
                    "Abstraction changes how source is organized, not the number of loop iterations or recursive calls performed.",
                ),
                question(
                    "explain",
                    "Why compute (a/g)*b after checking g rather than a*b/g?",
                    [
                        "It reduces an intermediate magnitude, though the final result still needs a bounds proof.",
                        "Division first makes every possible integer multiplication safe regardless of magnitude.",
                    ],
                    0,
                    "A smaller intermediate helps avoid overflow, but no algebraic rearrangement removes the obligation to bound all computed values.",
                ),
            ],
        )
    )
    helpers = {
        "python": "def power(base,n):\n    if n==0: return 1\n    half=power(base,n//2)\n    square=half*half\n    return square*base if n%2 else square\n",
        "c": "long long power(long long base,int n){if(n==0)return 1;long long half=power(base,n/2),square=half*half;return n%2?square*base:square;}\n",
        "cpp": "long long power(long long base,int n){if(n==0)return 1;long long half=power(base,n/2),square=half*half;return n%2?square*base:square;}\n",
        "csharp": "static long Power(long b,int n){if(n==0)return 1;long half=Power(b,n/2),square=half*half;return n%2!=0?square*b:square;}\n",
        "java": "static long power(long b,int n){if(n==0)return 1;long half=power(b,n/2),square=half*half;return n%2!=0?square*b:square;}\n",
    }
    code = programs(
        "base,n=map(int,input().split())\nprint(power(base,n))",
        'long long base;int n;if(scanf("%lld%d",&base,&n)!=2)return 1;printf("%lld\\n",power(base,n));',
        "long long base;int n;cin>>base>>n;cout<<power(base,n)<<'\\n';",
        "long[] v=Console.ReadLine()!.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries).Select(long.Parse).ToArray();Console.WriteLine(Power(v[0],(int)v[1]));",
        "long base=in.nextLong();int n=in.nextInt();System.out.println(power(base,n));",
        helpers,
    )
    out.append(
        build(
            "recursion",
            "Recursive contracts and exponentiation by squaring",
            [
                "A recursive function solves an instance by calling itself on smaller instances. Its correctness needs a base case, a progress measure that reaches that case, and a valid rule combining returned results. Each call has its own local variables and returns to its caller. Prerequisites are function contracts, integer parity, division and the meaning of a nonnegative exponent.",
                "Recursive structure matches many problems naturally: nested syntax, trees, divide-and-conquer and a computation defined by smaller subproblems. It can replace a complicated control-flow state machine with a direct contract. The benefit is explanatory structure, not automatic speed. Repeatedly solving the same subproblem can make a short recursive program much slower than a longer iterative one.",
                "For n=0 return the empty product one. For n>0 call `power(base,floor(n/2))` ONCE and retain its result h. If n=2k return `h*h`; if n=2k+1 return `h*h*base`. Induction proves the rule: assuming the smaller result is base^k, the combination yields base^(2k) or base^(2k+1). The nonnegative exponent strictly decreases until zero, establishing termination.",
                "For 3^5 the calls descend through exponents 5,2,1,0. Returns then produce 1,3,9,243 as stack frames resume. The two occurrences of h in h*h read one saved result; they are not two recursive calls. The zero-exponent contract returns one even for base zero, an explicitly chosen programming convention for this exercise rather than a universal claim about every use of 0^0.",
                "Squaring reduces the number of multiplications from linear to logarithmic in the exponent under bounded-word arithmetic. Recursive calls retain frames, so logarithmic time does not imply constant stack space. Large recursion depth can exceed a runtime’s stack limit. This example’s exponent bound is tiny, but the method illustrates how to derive the depth instead of ignoring it.",
                "An iterative binary-exponentiation loop stores an accumulator and current power, avoiding call frames. A linear multiplication loop is simpler but performs n products. Memoization helps when subproblems overlap, while this single-branch squaring recurrence already avoids repeated work. Tail-call optimization is not guaranteed across these five runtimes and this function is not tail recursive because it multiplies after the child returns.",
                "Calling power(base,n/2) twice creates T(n)=2T(n/2)+O(1), losing the logarithmic-work advantage. Forgetting the odd factor makes 3^5 look like 3^4. Failing to decrease n causes nontermination; allowing negative n without a separate contract can do the same in some translations. Check range and signed overflow before multiplying, and count the live call chain as auxiliary space.",
                "Modular exponentiation uses the same decomposition while reducing each product modulo an explicit modulus. Tree algorithms recursively combine child results, and parsers recurse over grammatical structure. Their recurrences differ: count the actual calls and subproblem sizes rather than copying the logarithmic label from this lesson. A recursion tree represents work, whereas the deepest live call chain determines stack depth.",
                "Read base and n on one line with -10<=base<=10 and 0<=n<=18. Print base^n as one integer; define every zero exponent to return one. Implement a recursive squaring helper with exactly one recursive call per nonbase invocation. All intermediates fit signed 64-bit range because their magnitudes are at most 10^18. Explain the base case, progress measure, induction step, recurrence and stack depth; finite output tests alone cannot prove the required call count.",
            ],
            code,
            [
                ("3 5\n", "243"),
                ("-2 6\n", "64"),
                ("0 0\n", "1"),
                ("-2 5\n", "-32"),
                ("10 18\n", "1000000000000000000"),
                ("0 7\n", "0"),
            ],
            [
                [
                    "Descend through exponents 5,2,1,0; the base case returns one.",
                    "Exponent one returns 1*1*3=3; exponent two returns 3*3=9.",
                    "Exponent five is odd, so return 9*9*3=243.",
                ],
                [
                    "For base -2 descend through 6,3,1,0.",
                    "Returns for exponents one and three are -2 and (-2)^2*(-2)=-8.",
                    "The even exponent six squares -8 and prints 64.",
                ],
            ],
            "Theta(log(n+1)) bounded-word recursive work",
            "Theta(log(n+1)) live stack frames; constant local state per frame",
            "n is the nonnegative exponent, bounded by 18 for safe signed 64-bit results; base is an integer from -10 to 10.",
            [
                "For n>0, T(n)=T(floor(n/2))+c because the smaller result is computed once, then squared and possibly multiplied by base.",
                "After k reductions the exponent is floor(n/2^k); it reaches zero after floor(log2(n))+1 reductions for positive n.",
                "Summing constant work over those levels gives Theta(log(n+1)); for n=0 the single base call takes constant work.",
                "Each nonbase frame retains its exponent and partial result while the child executes, so maximum live auxiliary storage follows the same logarithmic depth.",
            ],
            "Every positive exponent follows one halving chain; parity changes the exact multiplication count but not its logarithmic bound. Zero exponent is constant time. An average requires a distribution over exponents; no average-case improvement is assumed. If numeric bounds were removed, product bit costs would need separate analysis.",
            [
                question(
                    "explain",
                    "What three obligations establish this recursive computation?",
                    [
                        "A correct base case, a decreasing nonnegative exponent and a valid combination of the smaller result.",
                        "A function calling itself is automatically correct and terminates.",
                    ],
                    0,
                    "Recursion needs both a termination argument and a correctness argument; a self-call alone supplies neither.",
                ),
                question(
                    "predict",
                    "Which exponent sequence occurs while computing power(3,5)?",
                    ["5,2,1,0", "5,4,3,2,1,0"],
                    0,
                    "Each nonbase call halves the exponent using integer division, rather than subtracting one.",
                ),
                question(
                    "debug",
                    "Why store the half-power before multiplying it by itself?",
                    [
                        "It avoids evaluating the same recursive subproblem twice.",
                        "Reading a local variable always starts a new recursive call.",
                    ],
                    0,
                    "One stored result gives T(n)=T(n/2)+O(1); two self-calls instead produce a branching work recurrence.",
                ),
                question(
                    "complexity",
                    "Which storage belongs in the auxiliary-space analysis?",
                    [
                        "The maximum simultaneously live recursive frames.",
                        "Only the one final returned integer, because calls have no local state.",
                    ],
                    0,
                    "Suspended callers retain parameters and return positions until their children finish; the call chain contributes logarithmic stack storage.",
                ),
                question(
                    "explain",
                    "Can the logarithmic label be copied directly to every recursive algorithm?",
                    [
                        "No; derive a recurrence from its actual calls and subproblem sizes.",
                        "Yes; all recursive functions halve their input once.",
                    ],
                    0,
                    "A recursion can branch, decrease by one or repeat overlapping work. Its structure determines time and stack bounds.",
                ),
            ],
        )
    )
    from ..leetcode.foundation_pack import PROBLEMS
    from ..leetcode.functions_pack import PROBLEMS as FUNCTION_PROBLEMS
    from ..leetcode.loops_pack import PROBLEMS as LOOP_PROBLEMS
    from ..leetcode.recursion_pack import PROBLEMS as RECURSION_PROBLEMS
    from ..leetcode.types_pack import PROBLEMS as TYPE_PROBLEMS

    for item in out:
        item["content"]["practice"] = [
            problem["id"]
            for problem in [*PROBLEMS, *TYPE_PROBLEMS, *FUNCTION_PROBLEMS, *LOOP_PROBLEMS, *RECURSION_PROBLEMS]
            if item["topic_id"] in [problem["topic"], *problem["data"].get("additional_topics", [])]
        ]
    return out
