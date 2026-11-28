from ..code_execution.runtimes import LANGUAGES
from .authoring import PYTHON, complexity, example, implementation, task, unit
from .authoring import question as q

LANGUAGES_CONTENT = {
    "c": {
        "title": "C: parsing, loops and integer contracts",
        "reference": {
            "title": "GNU C language manual",
            "url": "https://www.gnu.org/software/c-intro-and-ref/manual/html_node/",
        },
        "code": '#include <stdio.h>\nint main(void) {\n    int n;\n    if (scanf("%d", &n) != 1 || n < 0 || n > 10000) return 1;\n    long long total = 0;\n    for (int i = 0; i < n; ++i) {\n        long long value;\n        if (scanf("%lld", &value) != 1) return 1;\n        total += value;\n    }\n    printf("%lld\\n", total);\n    return 0;\n}\n',
        "sections": [
            "A C program is compiled from source into machine code for a target environment. Declarations give variables types; expressions manipulate values; statements control execution. The hosted entry point main returns an integer status to the environment. Header declarations such as stdio.h describe standard-library interfaces used by the program.",
            "Explicit types, storage and control make C suitable for low-level components, but also make contracts essential. This lesson solves a complete input-to-output problem: read a declared count, validate each conversion, accumulate a result and print it with a matching format. The program has no hidden framework or uploaded project requirement.",
            "The address operator & passes scanf a pointer to the destination object, so the library can write the parsed value there. scanf reports successful conversions; checking the return value distinguishes a valid number from end-of-input or malformed text. The for loop initialises i once, checks i<n before each iteration and increments i after the body.",
            "Use this style for bounded numerical console programs and as a foundation for parser and systems work. Validate n before looping and constrain values so their sum fits long long. Do not use unchecked conversions for hostile or ambiguous text, and do not treat a teaching scanf example as a complete production parser.",
            "The scan accumulates without storing the array, keeping auxiliary state constant under the fixed-width model. C does not automatically prevent signed overflow or out-of-bounds access. The sample bounds and conversion checks protect some contracts, while large numeric tokens still require stronger conversion-range handling in production.",
            "fgets followed by strtoll gives more control over malformed tokens, range errors and trailing characters. Storing an array is useful when later passes need the values, but unnecessary for a single sum. A larger integer representation can widen the valid contract at additional implementation cost.",
            "Match %lld with long long and pass addresses only when a function expects writable destinations. An uninitialised variable must not be used after a failed conversion. Signed integer overflow is undefined behavior in C; choosing a larger type does not remove the need to prove that the declared input range fits.",
            "A sensor aggregator can sum bounded readings while streaming them from a device or file. Similar parsing-and-validation loops appear in command-line utilities and embedded firmware. In real deployments, error messages and recovery behavior belong in the input contract rather than relying on a silent wrong result.",
            "Explain why scanf needs an address, what each loop clause does and why the accumulator type differs from the count type. State the range assumptions and distinguish undefined signed overflow from a handled parse failure. Then show that every successful iteration consumes one input value.",
        ],
        "quiz": [
            q(
                "mcq",
                'Why does scanf("%lld", &value) use the address operator?',
                ["The function writes into the caller’s object", "It sorts the input", "It allocates a vector"],
                0,
                "scanf receives a pointer to the storage where it must place a successfully converted value.",
            ),
            q(
                "debug",
                "Why must the scanf return value be checked?",
                [
                    "A failed conversion leaves no valid new value to use",
                    "It counts all loop iterations",
                    "It prevents every overflow",
                ],
                0,
                "The return value reports successful conversions; using an uninitialised destination after failure is invalid.",
            ),
            q(
                "assessment",
                "Which statement describes signed overflow in C?",
                ["It is undefined behavior", "It always wraps by language guarantee", "It always throws an exception"],
                0,
                "C does not define signed integer overflow. The implementation must choose types and validate bounds that keep arithmetic representable.",
            ),
            q(
                "predict",
                "With n=3 and values 4,-2,9, what does this C program print?",
                ["11", "3", "49"],
                0,
                "The accumulator receives 4, then -2, then 9, yielding 11 after the three successful conversions.",
            ),
            q(
                "complexity",
                "Why does the C scan use constant auxiliary storage?",
                [
                    "It retains only counters, the current value and total",
                    "Every C program uses no memory",
                    "scanf stores no input ever",
                ],
                0,
                "The algorithm does not retain all n values; its fixed collection of scalar objects does not grow with n.",
            ),
        ],
    },
    "cpp": {
        "title": "C++: stream state, value types and a complete program",
        "reference": {"title": "ISO C++ FAQ: learning and language design", "url": "https://isocpp.org/faq"},
        "code": '#include <iostream>\nint main() {\n    int n;\n    if (!(std::cin >> n) || n < 0 || n > 10000) return 1;\n    long long total = 0;\n    for (int i = 0; i < n; ++i) {\n        long long value;\n        if (!(std::cin >> value)) return 1;\n        total += value;\n    }\n    std::cout << total << "\\n";\n}\n',
        "sections": [
            "C++ combines compiled value-oriented programming with classes, templates and a standard library. A declaration selects a type and lifetime; a statement controls work. main is the executable entry point, and names such as std::cin identify facilities within the standard namespace rather than global language keywords.",
            "A complete console program connects types, input state, control flow and output formatting. This matters before using advanced containers: a correct algorithm still fails when input assumptions or arithmetic ranges are wrong. The lesson uses the same bounded sum contract as other language paths so syntax and failure behavior can be compared.",
            "operator>> attempts to extract a typed value and returns the stream. Its contextual boolean conversion checks whether extraction succeeded. The loop consumes exactly n values, retaining a long long total. The expression std::cout << total appends a formatted representation to the output stream; a newline is emitted explicitly.",
            "Use standard streams for clear typed console I/O in learning and moderate workloads. Check stream state when input can be invalid. For performance-sensitive large input, measure parsing costs and consider buffering choices. Do not change stream synchronisation settings without understanding interactions with C I/O.",
            "The simple loop avoids allocating a collection when only a sum is needed. Fixed-width arithmetic keeps costs predictable but does not make arbitrary values safe: signed overflow is undefined behavior in C++. Stream error states also persist, so continuing after failed input requires an explicit recovery policy.",
            "A vector can store input for subsequent analysis, and algorithms such as accumulate can express summation over stored values. from_chars supports locale-independent numeric parsing with explicit error results. These alternatives change parsing, ownership or storage details while leaving the mathematical sum contract the same.",
            "Do not read an unchecked value or assume integer overflow throws. Avoid confusing extraction operators with bit shifts in other contexts; overload resolution selects the stream operation. Be clear about unsigned container sizes when comparing them with signed indices, especially near an empty collection.",
            "A batch-processing utility can stream metrics into a fixed accumulator, while a later optimisation may switch to buffered parsing without changing outputs. In systems code, explicit ownership and standard-library abstractions reduce manual cleanup burden when the program grows beyond scalar values.",
            "Describe the boolean stream check, the numeric range proof and the reason no vector is allocated here. If asked to optimise, separate I/O overhead from asymptotic algorithmic work. Explain when a const reference avoids a copy and when retaining a value is the safer ownership choice.",
        ],
        "quiz": [
            q(
                "mcq",
                "What does if (!(std::cin >> value)) detect?",
                ["Input extraction failure", "A negative number automatically", "An empty vector"],
                0,
                "Typed extraction sets stream state, and the stream’s boolean conversion reports whether extraction succeeded.",
            ),
            q(
                "debug",
                "Why can changing long long total to int be incorrect?",
                [
                    "The valid sum may exceed the range of int",
                    "int always uses floating point",
                    "The loop stops compiling",
                ],
                0,
                "The accumulator must represent the entire possible total, not only each individual element or the input count.",
            ),
            q(
                "predict",
                "For input 0 with no data values, what is printed?",
                ["0", "Nothing by design", "An uninitialised value"],
                0,
                "The accumulator is initialised to zero and the loop body executes zero times, so zero is the defined result.",
            ),
            q(
                "assessment",
                "Which operation is unnecessary for a one-pass sum?",
                ["Storing every value in a vector", "Validating the count", "Initialising the total"],
                0,
                "The sum can be computed as input arrives; retaining the full array would add storage without helping this particular task.",
            ),
            q(
                "complexity",
                "What bound describes n successful iterations with fixed-width values?",
                ["Theta(n) time and Theta(1) algorithm auxiliary space", "Theta(n²) time", "Theta(log n) total time"],
                0,
                "Each value is consumed once, and only a fixed number of scalar variables is retained by the accumulation algorithm.",
            ),
        ],
    },
    "csharp": {
        "title": "C#: types, checked arithmetic and console parsing",
        "reference": {
            "title": "Microsoft C# language documentation",
            "url": "https://learn.microsoft.com/en-us/dotnet/csharp/tour-of-csharp/overview",
        },
        "code": 'using System;\nclass Program {\n    static void Main() {\n        string[] tokens = Console.In.ReadToEnd().Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries);\n        int n = int.Parse(tokens[0]);\n        if (n < 0 || n > 10000 || tokens.Length != n + 1) throw new ArgumentException("invalid count");\n        long total = 0;\n        for (int i = 0; i < n; i++) total = checked(total + long.Parse(tokens[i + 1]));\n        Console.WriteLine(total);\n    }\n}\n',
        "sections": [
            "C# is a statically typed language running on the .NET runtime. A class groups declarations, and a static Main method can serve as an entry point. Value types such as int and long represent fixed-width integers here; references identify objects such as strings and arrays managed by the runtime.",
            "Input parsing converts text into typed values, and arithmetic must respect those types’ ranges. This complete program demonstrates a concrete contract rather than isolated syntax fragments: count n values, reject mismatched counts, add them with checked arithmetic and print one total.",
            "ReadToEnd returns input text; Split creates nonempty whitespace-separated tokens. int.Parse and long.Parse validate numeric syntax and range by throwing on invalid text. The for loop indexes the n value tokens after the count. checked makes overflowing integer addition fail explicitly instead of silently wrapping in an unchecked context.",
            "Use checked arithmetic when overflow should be a reported error rather than wrapped arithmetic. Use TryParse for expected user-entry failures that should not rely on exceptions as normal control flow. Reading the whole input is convenient for small exercises but not a suitable choice for an unbounded stream.",
            "Managed arrays and strings simplify lifetime management, while whole-input tokenisation allocates memory proportional to input size. Garbage collection reclaims unreachable managed storage at an unspecified time. It does not remove the obligation to bound input, manage external resources or distinguish arithmetic overflow policies.",
            "A streaming TextReader parser can reduce retained input, and Span-based parsing can reduce allocations when measurements justify the complexity. BigInteger supports values beyond long at bit-length-dependent cost. A collection pipeline can express transformations clearly but may allocate or defer work in ways that should be understood.",
            "Do not assume all integer additions throw on overflow; the context matters. The null-forgiving operator suppresses a nullable warning rather than validating input at runtime. Avoid treating ReadToEnd as constant-space simply because it is one call, and validate both token count and numeric conversion.",
            "A service that aggregates bounded measurements needs explicit rules for malformed payloads, missing values and overflow. The same principles apply to importing CSV records or parsing command-line data. Production error reporting should preserve useful context without exposing secrets from the original input.",
            "Explain value versus reference types, what checked changes and why tokenisation uses linear memory. Discuss Parse versus TryParse in terms of error policy. If proposing a faster parser, describe the measurement and correctness tests needed before claiming an improvement.",
        ],
        "quiz": [
            q(
                "mcq",
                "What does checked change in the addition expression?",
                [
                    "Overflow becomes a reported exception",
                    "All input becomes valid",
                    "The result becomes arbitrary precision",
                ],
                0,
                "The checked context changes overflow behavior for the covered fixed-width arithmetic; it does not increase the numeric range.",
            ),
            q(
                "debug",
                "Why is the token parser not constant-space overall?",
                [
                    "ReadToEnd and Split retain input-sized objects",
                    "The for loop has no index",
                    "long always allocates an array",
                ],
                0,
                "The parser allocates the full input string and token storage, which grow with the amount of input.",
            ),
            q(
                "assessment",
                "When is TryParse often preferable to Parse?",
                [
                    "Invalid user input is expected and should be handled as a normal result",
                    "The input is always valid by proof",
                    "You need a larger integer type automatically",
                ],
                0,
                "TryParse communicates conversion success without using exceptions for ordinary anticipated invalid input.",
            ),
            q(
                "predict",
                "With values -3,4,5, what total is printed?",
                ["6", "12", "3"],
                0,
                "The running total follows -3+4+5=6. Negative values remain valid within the stated signed-integer range.",
            ),
            q(
                "complexity",
                "Which storage statement is accurate for this C# example?",
                [
                    "The accumulator is constant-sized, but input parsing uses linear storage",
                    "Garbage collection makes all storage constant",
                    "The loop stack grows with every iteration",
                ],
                0,
                "Algorithm state and parser storage must be separated; garbage collection does not change their asymptotic allocation requirements.",
            ),
        ],
    },
    "python": {
        "title": "Python: text parsing, names, loops and integers",
        "reference": PYTHON,
        "code": 'import sys\ntokens = sys.stdin.read().split()\nn = int(tokens[0])\nif n < 0 or n > 10000 or len(tokens) != n + 1:\n    raise ValueError("invalid count")\ntotal = 0\nfor token in tokens[1:]:\n    total += int(token)\nprint(total)\n',
        "sections": [
            "Python names refer to objects; assigning a value binds a name rather than declaring a fixed-width storage slot. Indentation defines statement blocks. Input arrives as text, int converts a suitable string into an integer object, and for iterates over values from an iterable.",
            "A short script can hide important behavior in library calls. This lesson follows a full data path so that convenient syntax does not obscure validation, allocation or work. The program reads a declared count, checks token count, converts each value, accumulates a total and prints a defined result.",
            "sys.stdin.read consumes the entire input, split produces whitespace-separated strings, and int parses each value. The for statement binds token to successive strings; total += int(token) computes an integer sum and rebinds total. Python integers are immutable and can grow beyond a machine word.",
            "Use this concise parser for bounded practice input and small command-line workloads. For large files or continuous input, iterate through lines or use a dedicated parser with size limits. Exceptions such as ValueError should produce an intentional error path when malformed input is possible.",
            "Arbitrary-size integers avoid fixed-width overflow, but arithmetic and decimal conversion cost depend on bit length. The input string, token list and the tokens[1:] slice add storage. The accumulator is only a constant number of objects, not a guarantee of constant bytes for unbounded integer magnitudes.",
            "A generator can convert values lazily, and line-by-line parsing can reduce how much input is retained. sum expresses accumulation clearly when manual instrumentation is not required. Static type annotations help tooling and communication but do not automatically enforce argument types at runtime.",
            "Do not use eval to parse numeric input. input and stdin return strings, so adding unconverted text concatenates rather than performs arithmetic. Rebinding a parameter does not rebind the caller’s name; mutating a shared object is a different operation. Avoid claiming a type annotation validates input.",
            "Data-cleaning scripts and small automation tools often use the same validation and conversion pattern. A production import should record malformed rows, preserve provenance and enforce resource limits. Python’s concise syntax is useful when it leaves the data contract clear and testable.",
            "Explain the difference between a name, an object and mutation, then trace the actual token conversions. Separate parser storage from the accumulation state. If comparing Python to C or Java, mention integer semantics and runtime overhead without inventing measured performance differences.",
        ],
        "quiz": [
            q(
                "mcq",
                "What does assigning total = 0 do in Python?",
                [
                    "Bind a name to an integer object",
                    "Declare a mandatory 32-bit integer slot",
                    "Create a mutable list",
                ],
                0,
                "Python assignment binds the name to an object. Later integer arithmetic computes another integer and can rebind the name.",
            ),
            q(
                "debug",
                "Why should eval not be used to parse an integer token?",
                [
                    "It can execute source code rather than only parse a number",
                    "It guarantees smaller memory use",
                    "It validates all numbers more strictly",
                ],
                0,
                "int is a specialised numeric conversion. eval interprets code and creates an unnecessary code-execution trust boundary.",
            ),
            q(
                "assessment",
                "Which statement about Python integers is correct?",
                [
                    "Their arithmetic cost can grow with bit length",
                    "Every integer operation is always one CPU instruction",
                    "They always wrap at 32 bits",
                ],
                0,
                "Python integers support arbitrary magnitude within available resources; larger representations require more arithmetic and conversion work.",
            ),
            q(
                "predict",
                'Why does adding the strings "2" and "3" produce "23"?',
                [
                    "String addition concatenates text",
                    "Python converts them to numbers automatically",
                    "The for loop reverses digits",
                ],
                0,
                "The operands are strings, so + combines their text. Explicit numeric conversion is needed for arithmetic addition.",
            ),
            q(
                "complexity",
                "Which operation creates an additional list slice in the example?",
                ["tokens[1:]", "Assigning total = 0", "Calling print on one integer"],
                0,
                "List slicing builds another list of references proportional to slice length, adding storage beyond the original token list.",
            ),
        ],
    },
    "java": {
        "title": "Java: typed input, entry points and numeric ranges",
        "reference": {"title": "Java language and JVM learning resources", "url": "https://dev.java/learn/"},
        "code": 'import java.util.Scanner;\npublic class Main {\n    public static void main(String[] args) {\n        Scanner input = new Scanner(System.in);\n        int n = input.nextInt();\n        if (n < 0 || n > 10000) throw new IllegalArgumentException("invalid count");\n        long total = 0;\n        for (int i = 0; i < n; i++) total = Math.addExact(total, input.nextLong());\n        System.out.println(total);\n    }\n}\n',
        "sections": [
            "Java source is compiled into class files whose bytecode runs on a JVM. This workspace uses a public Main class and static main entry method. Primitive types such as int and long have specified fixed-width ranges, while references identify objects such as Scanner and arrays.",
            "Types and a managed runtime do not remove the need for an input contract. A program must decide what happens when tokens are missing, have the wrong shape or produce an unrepresentable result. The bounded sum example connects parsing, validation, looping and output in one executable file.",
            "Scanner reads typed tokens from System.in. nextInt and nextLong convert text and can fail for malformed or missing tokens. Math.addExact computes a long sum and throws on overflow. The loop executes n times with an int index, while the running total has the wider long range.",
            "Scanner is convenient for learning and modest input sizes. Use buffered parsing when profiling shows that scanning dominates large workloads. Choose addExact when overflow should be rejected. Ordinary Java integer arithmetic has defined wraparound behavior, so a deliberate contract must choose the intended policy.",
            "Java provides specified primitive ranges and managed memory, making many representation details portable. Scanner is an allocated object and can have substantial parsing overhead. Garbage collection handles unreachable managed objects, but external resources and bounded input still need explicit policies.",
            "BufferedReader with tokenisation offers more control over I/O costs. BigInteger represents larger values at bit-length-dependent cost. Arrays store data for later passes, while a streaming sum avoids retaining all values. These changes affect representation and performance rather than the mathematical operation itself.",
            "Do not assume ordinary + throws on overflow just because addExact does. Avoid confusing a primitive value with a reference to an object. A Scanner conversion failure is not a valid zero. Ensure public class and source-file names match the execution contract used by this workspace.",
            "Java services and command-line tools parse structured records, enforce range constraints and aggregate metrics using the same pattern. Production interfaces should distinguish invalid data from internal failures, and should use resource limits and structured logging rather than expose raw sensitive input.",
            "Explain the source-to-bytecode-to-JVM path without promising that a JIT guarantees a particular speed. State why long is used for the sum and what addExact changes. Discuss Scanner versus buffered parsing using measured workload needs and preserve the same validation behavior in any optimisation.",
        ],
        "quiz": [
            q(
                "mcq",
                "What artifact does javac produce for the JVM?",
                ["Class files containing bytecode", "A Python module", "Only a browser page"],
                0,
                "javac compiles Java source into class files; the JVM loads and executes the bytecode using its runtime implementation.",
            ),
            q(
                "debug",
                "What does Math.addExact add to the sum contract?",
                [
                    "An overflow exception rather than silent wraparound",
                    "Arbitrary-size integer storage",
                    "Automatic input correction",
                ],
                0,
                "addExact checks the fixed-width arithmetic result and throws when it cannot be represented in the target integer type.",
            ),
            q(
                "assessment",
                "Which choice is sensible when Scanner dominates a large-input benchmark?",
                [
                    "Evaluate buffered parsing while preserving validation",
                    "Declare the algorithm constant time",
                    "Remove all range checks without review",
                ],
                0,
                "Parser changes should address measured overhead while retaining the original input and error-handling contract.",
            ),
            q(
                "predict",
                "What total follows n=3 and values 4,-2,9?",
                ["11", "3", "-11"],
                0,
                "The three values sum to 11; the loop count and sum value are distinct quantities.",
            ),
            q(
                "complexity",
                "Why is each addition treated as constant cost in this model?",
                [
                    "The values use a fixed-width primitive type",
                    "The JVM eliminates all arithmetic",
                    "The input has no length",
                ],
                0,
                "A fixed-width arithmetic model charges bounded work per primitive operation; BigInteger would require bit-length-sensitive analysis.",
            ),
        ],
    },
}


def language_lessons():
    result = []
    cases = [("3\n4 -2 9\n", "11"), ("0\n", "0"), ("1\n-7\n", "-7"), ("5\n0 1 2 3 4\n", "10")]
    for language, data in LANGUAGES_CONTENT.items():
        name = LANGUAGES[language]["label"]
        result.append(
            unit(
                "language-" + language + "-console",
                "language-" + language + "-input-and-control-flow",
                data["title"],
                "beginner",
                data["sections"][1],
                data["sections"],
                [
                    example(
                        "Sum a signed input",
                        "3\n4 -2 9",
                        [
                            "Parse the count 3 and establish a zero accumulator.",
                            "Consume 4, then -2, then 9 while applying the language’s numeric conversion.",
                            "Print 11 after exactly three successful iterations.",
                        ],
                        "11",
                        data["sections"][2],
                    ),
                    example(
                        "Use the empty-input identity",
                        "0",
                        [
                            "Accept a declared sequence length of zero as a valid instance.",
                            "Keep the initial accumulator because no data iteration occurs.",
                            "Print zero without requiring a nonexistent first element.",
                        ],
                        "0",
                        data["sections"][6],
                    ),
                ],
                [implementation(language, data["code"], cases[0][0], cases[0][1], data["sections"][2])],
                complexity(
                    "n is the number of input values, with n≤10000 and individual values bounded so the chosen numeric contract is valid.",
                    "Theta(n) conversions and additions",
                    "Theta(1) accumulation state; parser storage depends on the shown implementation",
                    "Includes the full token buffer for Python/C#; streaming input is used by the C/C++/Java examples.",
                    [
                        "The successful program consumes exactly n numeric value tokens after the count.",
                        "Every value contributes one conversion and one addition; in a fixed-width model these have bounded cost.",
                        "The scan has linear work; retaining the entire input string or token array adds linear storage.",
                    ],
                    data["sections"][4],
                    data["sections"][3],
                ),
                data["quiz"],
                [
                    task(
                        "console-sum",
                        "Write a complete " + name + " console program",
                        "Read n followed by n integers, with 0≤n≤10000 and |value|≤1000000. Print the integer sum followed by a newline. Use the declared entry file and handle an empty sequence. This shared contract supports comparing language syntax; it is not counted as a distinct new DSA question for each language.",
                        cases,
                        data["sections"][6],
                        starter={language: LANGUAGES[language]["template"]},
                    )
                ],
                simulation={
                    "kind": "trace",
                    "cells": ["count", "parse", "loop", "sum", "print"],
                    "steps": [
                        "Validate the count before consuming value tokens.",
                        "Convert text with the language-specific typed parser.",
                        "Execute exactly one iteration per supplied value.",
                        "Maintain the running sum and its numeric-range invariant.",
                        "Print one final result and preserve the declared output contract.",
                    ],
                },
                references=[data["reference"]],
            )
        )
    return result
