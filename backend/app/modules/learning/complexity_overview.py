"""A missing entry chapter connecting real instrumentation to the masterclass."""

from ..code_execution.runtimes import LANGUAGES
from .authoring import ALGORITHMS, complexity, example, implementation, question, task, unit
from .dsa_foundations_content import programs


def lesson():
    sections = [
        "Time complexity describes how a defined work function grows with input size; space complexity describes simultaneous live storage. Neither is an exact millisecond or RAM measurement. Choose n, the primitive operation, the input case and the cost model before stating a bound. This entry chapter assumes variables, indexed arrays, conditions and loops. It instruments insertion sort to show how equal-length inputs can take different paths; the linked Big-O masterclass supplies the full notation, recurrence and amortized proofs.",
        "A fixed example can hide a scaling problem. Sorting five values looks cheap whether the method repeatedly shifts earlier elements or uses a divide-and-conquer approach. Counting precisely defined operations exposes which changes with n. Here a key comparison means comparing an earlier array VALUE with the current key. Testing whether an index is nonnegative is separate control work. A shift means moving one earlier value one slot right, not placing the key into its final slot.",
        "Insertion sort maintains a sorted prefix. At index i, save key=a[i], inspect earlier entries from right to left, shift every entry greater than key, then place key in the gap. Increment comparisons whenever a[j] is actually compared with key, including the final unsuccessful greater-than comparison when it occurs. Do not count a comparison after j becomes negative. Equal values stop the loop, preserving their relative order. For [3,1,2], inserting 1 makes one comparison/shift; inserting 2 compares 3 then 1 and shifts only 3: totals three comparisons and two shifts.",
        "Use exact instrumentation when a resource can be connected to events in the program: comparisons, copies, visited edges or allocated payload blocks. It is especially useful for early exits and input-dependent branches. Every counted event must retain its original stopping rule; counting all n positions after a search has already succeeded answers a different question. Instrumentation itself adds execution overhead, and compilers may optimize synthetic counters, so source-level counts should not be presented as measured CPU instruction counts.",
        "Exact counts explain finite cases, while asymptotic bounds communicate growth over a family of inputs. For sorted input, each of n-1 keys stops at the first comparison, so C_best=n-1. For strictly descending input, key i shifts i values and C_worst=sum(i,i=1..n-1)=n(n-1)/2. For n>=2 this lies between n^2/4 and n^2/2, proving a tight quadratic worst-case comparison bound. Removing lower-order terms means replacing an exact function by a justified bound, not changing the exact answer.",
        "Separate sequential phases from nesting. Code `for i in range(n): step()` followed by a second equal scan performs 2n steps, giving Theta(n). Code `for i in range(n):\n    for j in range(i): step()` performs sum(i)=n(n-1)/2, giving Theta(n^2). For `p=1; while p<n: p*=2`, after k updates p=2^k; the first k with 2^k>=n is ceil(log2(n)) for n>=1. This differs from floor(log2(n)) updates in repeated floor-halving until n<=1. The masterclass's interactive loops let you compare these exact boundary conventions.",
        "Do not infer a quadratic bound merely from two loops: dependent bounds, mutually exclusive branches and amortized pushes/pops need an actual sum. Do not call Big O synonymous with worst case; it can bound a best, worst or expected cost after that function is defined. An expected insertion-sort analysis requires a distribution over input order, which this chapter does not assume. Also distinguish input VALUE n from its representation length b: doing n steps can be exponential in b=Theta(log(n+1)). Bounded-word arithmetic is the declared abstraction here, not a claim that arbitrary-precision multiplication is constant.",
        "When choosing a sort for a small nearly sorted buffer, insertion sort's few shifts may be useful; a reverse-ordered large buffer exposes its quadratic work. A service designer must also consider preprocessing, allocations, output size and real measurements. The shown implementations retain the input array, so their total storage is Theta(n+1) words while the in-place sorting pass adds only Theta(1) scalar state. If callers require the original preserved, copying it adds another n words. Maximum simultaneously live memory differs from the total bytes allocated over an entire run.",
        "Read integer n followed by exactly n integers, with 0<=n<=2000 and values in [-1000000,1000000]. Run the specified stable insertion process and print two integers: key-comparison count and earlier-element-shift count. Do not print the sorted array. Explain the prefix invariant and which failed comparison is counted. Test empty, singleton, sorted, reversed and duplicate-heavy arrays; derive best/worst work and auxiliary versus total space. Then use the linked masterclass for O/Omega/Theta, strict little-o/omega, recursion trees, Master theorem conditions, substitution, combinatorial growth and amortized storage.",
    ]
    code = programs(
        "import sys\nv=list(map(int,sys.stdin.buffer.read().split())); n=v[0]; a=v[1:1+n]\ncomparisons=shifts=0\nfor i in range(1,n):\n    key=a[i]; j=i-1\n    while j>=0:\n        comparisons+=1\n        if a[j]<=key: break\n        a[j+1]=a[j]; shifts+=1; j-=1\n    a[j+1]=key\nprint(comparisons,shifts)",
        'int n;scanf("%d",&n);long long a[2000],key,c=0,s=0;for(int i=0;i<n;i++)scanf("%lld",&a[i]);for(int i=1;i<n;i++){key=a[i];int j=i-1;while(j>=0){c++;if(a[j]<=key)break;a[j+1]=a[j];s++;j--;}a[j+1]=key;}printf("%lld %lld\\n",c,s);',
        "int n;cin>>n;vector<long long>a(n);for(auto &x:a)cin>>x;long long c=0,s=0;for(int i=1;i<n;i++){long long key=a[i];int j=i-1;while(j>=0){c++;if(a[j]<=key)break;a[j+1]=a[j];s++;j--;}a[j+1]=key;}cout<<c<<' '<<s<<'\\n';",
        'long[]v=Console.In.ReadToEnd().Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries).Select(long.Parse).ToArray();int n=(int)v[0];long[]a=v.Skip(1).ToArray();long c=0,s=0;for(int i=1;i<n;i++){long key=a[i];int j=i-1;while(j>=0){c++;if(a[j]<=key)break;a[j+1]=a[j];s++;j--;}a[j+1]=key;}Console.WriteLine($"{c} {s}");',
        'int n=in.nextInt();long[]a=new long[n];for(int i=0;i<n;i++)a[i]=in.nextLong();long c=0,s=0;for(int i=1;i<n;i++){long key=a[i];int j=i-1;while(j>=0){c++;if(a[j]<=key)break;a[j+1]=a[j];s++;j--;}a[j+1]=key;}System.out.println(c+" "+s);',
    )
    code["cpp"] = code["cpp"].replace("#include <iostream>", "#include <iostream>\n#include <vector>")
    # Use n-dependent storage in C as in the other examples, including n=0.
    code["c"] = code["c"].replace("#include <stdio.h>", "#include <stdio.h>\n#include <stdlib.h>")
    code["c"] = code["c"].replace(
        "long long a[2000],key,c=0,s=0;",
        "long long *a=n?malloc((size_t)n*sizeof(long long)):NULL,key,c=0,s=0;if(n&&!a)return 1;",
    )
    code["c"] = code["c"].replace("return 0;", "free(a);return 0;")
    cases = [
        ("3\n3 1 2\n", "3 2"),
        ("3\n1 2 3\n", "2 0"),
        ("0\n", "0 0"),
        ("1\n7\n", "0 0"),
        ("3\n3 2 1\n", "3 3"),
        ("4\n2 2 1 2\n", "4 2"),
        ("5\n5 1 4 2 3\n", "9 6"),
    ]
    exercise = task(
        "insertion-count",
        "Instrument insertion comparisons and shifts",
        sections[-1],
        cases,
        sections[2],
        concepts=["Define counted events", "Keep the sorted-prefix invariant"],
        starter={lang: LANGUAGES[lang]["template"] for lang in code},
    )
    exercise["reference"] = code
    result = unit(
        "chapter-roadmap-time-and-space-complexity",
        "roadmap-time-and-space-complexity",
        "From code to exact work and peak space",
        "beginner",
        sections[0],
        sections,
        [
            example(
                "One failed comparison still counts",
                cases[0][0],
                [
                    "Insert 1: compare 3>1, shift 3, then stop at the negative index.",
                    "Insert 2: compare 3>2, shift 3, then compare 1>2 and stop.",
                    "There are three value comparisons and two earlier-element shifts; key placement is excluded.",
                ],
                cases[0][1],
                sections[2],
            ),
            example(
                "A sorted input of the same length",
                cases[1][0],
                [
                    "The prefix is already ordered before inserting 2.",
                    "Both keys stop on their first comparison against the preceding value.",
                    "Two comparisons and zero shifts contrast with the same-size unsorted worked case.",
                ],
                cases[1][1],
                sections[4],
            ),
        ],
        [implementation(lang, text, cases[0][0], cases[0][1], sections[2]) for lang, text in code.items()],
        complexity(
            "n is the number of bounded-width values retained in the input array; counted value comparisons exclude parsing and index guards.",
            "Best Theta(n+1), worst Theta(n^2+1) for the complete sorting program",
            "Theta(1) scalar sorting state beyond the retained array",
            "Theta(n+1) input/token/array storage and bounded scalar output in these implementations.",
            [
                "There are n-1 insertion phases. Each compares at most i earlier values, so summing i=1..n-1 gives n(n-1)/2 worst-case comparisons and shifts.",
                "For a sorted input every phase makes one failed greater-than comparison and no shifts, giving n-1 comparisons; reading n inputs still takes linear work.",
                "For n>=2, n^2/4 <= n(n-1)/2 <= n^2/2, establishing tight quadratic worst growth. Fixed setup explains the +1 boundary convention for empty input.",
                "Only key, j, i and two counters remain live outside the input array. The array/token buffers store O(n) values, so auxiliary sorting state is constant and total retained space is linear.",
            ],
            "Sorted and reversed inputs of the same size give different comparison counts. No average-case claim is made without an explicit distribution. Empty and singleton inputs perform setup/parsing without any key comparisons.",
            "Array indexing and bounded-width arithmetic count as constant operations; values and counters fit signed 64 bits. Parser/runtime object overhead changes constants, not these word-count bounds.",
        ),
        [
            question(
                "predict",
                "For the instrumented insertion program, what is printed for [3,1,2]?",
                ["3 2", "2 2", "3 3"],
                0,
                "There is one comparison for inserting 1, then two for inserting 2; exactly two earlier values are shifted.",
            ),
            question(
                "debug",
                "Why must the comparison counter increase before checking a[j]<=key?",
                [
                    "The final failed greater-than comparison is still a value comparison.",
                    "Only successful shifts are value comparisons.",
                ],
                0,
                "A comparison that stops the loop was still performed. A negative-index guard, by contrast, does not compare a value with key.",
            ),
            question(
                "complexity",
                "Which sum gives the reverse-order insertion comparison count?",
                ["1+2+...+(n-1)=n(n-1)/2", "n-1 comparisons for every input"],
                0,
                "Insertion phase i can compare and shift all i earlier values when the current key is smaller than the prefix.",
            ),
            question(
                "explain",
                "Does constant auxiliary sorting state mean the complete displayed program stores constant data?",
                [
                    "No; its retained input array and token buffers require linear storage.",
                    "Yes; input and token buffers never occupy memory.",
                ],
                0,
                "Auxiliary storage must name its boundary. The in-place pass adds scalar state, while the complete program retains the length-n input.",
            ),
            question(
                "assessment",
                "For p=1 and while p<n: p*=2, how many updates occur when n=9?",
                ["4", "3", "9"],
                0,
                "The scale sequence is 1,2,4,8,16; four updates first satisfy 2^k>=9. Floor-halving until n<=1 instead makes three updates.",
            ),
        ],
        [exercise],
        simulation={"kind": "growth"},
        references=[ALGORITHMS],
    )
    result["content"]["practice"] = [
        "exercise-complexity-cost-model-sum-and-count",
        "exercise-complexity-amortized-complexity-amortized-code",
        "foundation-complexity-harmonic-work",
        "foundation-complexity-expression-peak",
        "foundation-complexity-stable-quick-work",
    ]
    return result
