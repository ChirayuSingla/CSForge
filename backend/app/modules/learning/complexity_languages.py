"""Fill the four missing language implementations of the retained masterclass."""

from ..code_execution.runtimes import LANGUAGES
from .authoring import implementation
from .dsa_foundations_content import programs


def enhance(units):
    specs = {
        "complexity-cost-model": (
            'int n; scanf("%d",&n); long long s=0,x; for(int i=0;i<n;i++){scanf("%lld",&x);s+=x;} printf("%lld %d\\n",s,n);',
            "int n; cin>>n; long long s=0,x; for(int i=0;i<n;i++){cin>>x;s+=x;} cout<<s<<' '<<n<<'\\n';",
            'long[] v=Console.In.ReadToEnd().Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries).Select(long.Parse).ToArray();int n=(int)v[0];long s=0;for(int i=0;i<n;i++)s+=v[i+1];Console.WriteLine($"{s} {n}");',
            'int n=in.nextInt(); long s=0; for(int i=0;i<n;i++)s+=in.nextLong(); System.out.println(s+" "+n);',
        ),
        "complexity-notations": (
            'long long n;scanf("%lld",&n);printf("%lld %lld %lld\\n",3*n+7,n,n*n);',
            "long long n;cin>>n;cout<<3*n+7<<' '<<n<<' '<<n*n<<'\\n';",
            'long n=long.Parse(Console.ReadLine()!); Console.WriteLine($"{3*n+7} {n} {n*n}");',
            'long n=in.nextLong();System.out.println((3*n+7)+" "+n+" "+(n*n));',
        ),
        "complexity-logarithms": (
            'long long n;scanf("%lld",&n);int k=0;while(n>1){n/=2;k++;}printf("%d\\n",k);',
            "long long n;cin>>n;int k=0;while(n>1){n/=2;k++;}cout<<k<<'\\n';",
            "long n=long.Parse(Console.ReadLine()!);int k=0;while(n>1){n/=2;k++;}Console.WriteLine(k);",
            "long n=in.nextLong();int k=0;while(n>1){n/=2;k++;}System.out.println(k);",
        ),
        "complexity-recursive-space": (
            'int n;scanf("%d",&n);int *stack=n?malloc((size_t)n*sizeof(int)):NULL;if(n&&!stack)return 1;for(int i=0;i<n;i++)stack[i]=n-i;printf("%d\\n",n);free(stack);',
            "int n;cin>>n;vector<int> stack;for(int i=n;i>0;i--)stack.push_back(i);cout<<stack.size()<<'\\n';",
            "int n=int.Parse(Console.ReadLine()!);var stack=new System.Collections.Generic.Stack<int>();for(int i=n;i>0;i--)stack.Push(i);Console.WriteLine(stack.Count);",
            "int n=in.nextInt();var stack=new ArrayDeque<Integer>();for(int i=n;i>0;i--)stack.push(i);System.out.println(stack.size());",
        ),
        "complexity-recursion-trees": (
            'int n;scanf("%d",&n);long long work=1;for(int size=2;size<=n;size*=2)work=2*work+size;printf("%lld\\n",work);',
            "int n;cin>>n;long long work=1;for(int size=2;size<=n;size*=2)work=2*work+size;cout<<work<<'\\n';",
            "int n=int.Parse(Console.ReadLine()!);long work=1;for(int size=2;size<=n;size*=2)work=2*work+size;Console.WriteLine(work);",
            "int n=in.nextInt();long work=1;for(int size=2;size<=n;size*=2)work=2*work+size;System.out.println(work);",
        ),
        "complexity-master-theorem": (
            'int n;scanf("%d",&n);long long work=1;for(int size=2;size<=n;size*=2)work=3*work+size;printf("%lld\\n",work);',
            "int n;cin>>n;long long work=1;for(int size=2;size<=n;size*=2)work=3*work+size;cout<<work<<'\\n';",
            "int n=int.Parse(Console.ReadLine()!);long work=1;for(int size=2;size<=n;size*=2)work=3*work+size;Console.WriteLine(work);",
            "int n=in.nextInt();long work=1;for(int size=2;size<=n;size*=2)work=3*work+size;System.out.println(work);",
        ),
        "complexity-substitution": (
            'int n;scanf("%d",&n);long long count=0;for(int i=1;i<=n;i++)for(int j=0;j<i;j++)count++;printf("%lld\\n",count);',
            "int n;cin>>n;long long count=0;for(int i=1;i<=n;i++)for(int j=0;j<i;j++)count++;cout<<count<<'\\n';",
            "int n=int.Parse(Console.ReadLine()!);long count=0;for(int i=1;i<=n;i++)for(int j=0;j<i;j++)count++;Console.WriteLine(count);",
            "int n=in.nextInt();long count=0;for(int i=1;i<=n;i++)for(int j=0;j<i;j++)count++;System.out.println(count);",
        ),
        "complexity-amortized": (
            'int n;scanf("%d",&n);long long cap=1,copies=0;for(int size=0;size<n;size++){if(size==cap){copies+=size;cap*=2;}}printf("%lld %lld\\n",copies,cap);',
            "int n;cin>>n;long long cap=1,copies=0;for(int size=0;size<n;size++){if(size==cap){copies+=size;cap*=2;}}cout<<copies<<' '<<cap<<'\\n';",
            'int n=int.Parse(Console.ReadLine()!);long cap=1,copies=0;for(int size=0;size<n;size++){if(size==cap){copies+=size;cap*=2;}}Console.WriteLine($"{copies} {cap}");',
            'int n=in.nextInt();long cap=1,copies=0;for(int size=0;size<n;size++){if(size==cap){copies+=size;cap*=2;}}System.out.println(copies+" "+cap);',
        ),
        "complexity-cases": (
            'int n;long long target,x;scanf("%d%lld",&n,&target);int answer=-1,k=0;for(int i=0;i<n;i++){scanf("%lld",&x);if(answer<0){k++;if(x==target)answer=i;}}printf("%d %d\\n",answer,k);',
            "int n;long long target,x;cin>>n>>target;int answer=-1,k=0;for(int i=0;i<n;i++){cin>>x;if(answer<0){k++;if(x==target)answer=i;}}cout<<answer<<' '<<k<<'\\n';",
            'long[] v=Console.In.ReadToEnd().Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries).Select(long.Parse).ToArray();int n=(int)v[0],answer=-1,k=0;long target=v[1];for(int i=0;i<n;i++){k++;if(v[i+2]==target){answer=i;break;}}Console.WriteLine($"{answer} {k}");',
            'int n=in.nextInt();long target=in.nextLong();int answer=-1,k=0;for(int i=0;i<n;i++){long x=in.nextLong();if(answer<0){k++;if(x==target)answer=i;}}System.out.println(answer+" "+k);',
        ),
        "complexity-combinatorial-growth": (
            'int n;scanf("%d",&n);long long candidates=0,tests=0;for(int mask=0;mask<(1<<n);mask++){candidates++;for(int bit=0;bit<n;bit++){int selected=(mask&(1<<bit))!=0;(void)selected;tests++;}}printf("%lld %lld\\n",candidates,tests);',
            "int n;cin>>n;long long candidates=0,tests=0;for(int mask=0;mask<(1<<n);mask++){candidates++;for(int bit=0;bit<n;bit++){bool selected=(mask&(1<<bit))!=0;(void)selected;tests++;}}cout<<candidates<<' '<<tests<<'\\n';",
            'int n=int.Parse(Console.ReadLine()!);long candidates=0,tests=0;for(int mask=0;mask<(1<<n);mask++){candidates++;for(int bit=0;bit<n;bit++){bool selected=(mask&(1<<bit))!=0;_ = selected;tests++;}}Console.WriteLine($"{candidates} {tests}");',
            'int n=in.nextInt();long candidates=0,tests=0;for(int mask=0;mask<(1<<n);mask++){candidates++;for(int bit=0;bit<n;bit++){boolean selected=(mask&(1<<bit))!=0;tests++;}}System.out.println(candidates+" "+tests);',
        ),
    }
    for item in units:
        if item["id"] not in specs:
            continue
        content = item["content"]
        original = content["implementations"][0]
        code = programs(original["code"], *specs[item["id"]])
        code["python"] = original["code"]
        code["c"] = code["c"].replace("#include <stdio.h>", "#include <stdio.h>\n#include <stdlib.h>")
        code["cpp"] = code["cpp"].replace("#include <iostream>", "#include <iostream>\n#include <vector>")
        explanation = (
            original["explanation"]
            + " C/C++/C#/Java use 64-bit counters for these bounded fixtures. Parsing costs and retained buffers are separate from counted comparisons/copies. Compiler optimization may remove instrumentation-only work: counts describe the source-level model, not measured CPU instructions."
        )
        content["implementations"].extend(
            implementation(lang, text, original["stdin"], original["expected"], explanation)
            for lang, text in code.items()
            if lang != "python"
        )
        for exercise in content["code_tasks"]:
            references = dict(code)
            if item["id"] == "complexity-notations":
                references = programs(
                    "n=int(input())\nprint(n*n+3*n+7)\n",
                    'long long n;scanf("%lld",&n);printf("%lld\\n",n*n+3*n+7);',
                    "long long n;cin>>n;cout<<n*n+3*n+7<<'\\n';",
                    "long n=long.Parse(Console.ReadLine()!);Console.WriteLine(n*n+3*n+7);",
                    "long n=in.nextLong();System.out.println(n*n+3*n+7);",
                )
            exercise["reference"] = references
            exercise["starter"].update({lang: LANGUAGES[lang]["template"] for lang in code if lang != "python"})
        fix_cost_model(item)


def fix_cost_model(item):
    """Correct identified calculator/model conflation, retaining the original proof."""
    content = item["content"]
    cost = content["complexity"]
    identity = item["id"]
    total = {
        "complexity-logarithms": "Theta(1) bounded words: one scalar input, loop counter and scalar output.",
        "complexity-recursive-space": "Theta(n+1) total including the explicitly materialized n-entry stack and scalar input/output.",
        "complexity-substitution": "Theta(1) bounded words including scalar input, two loop indices and the counter.",
        "complexity-combinatorial-growth": "Theta(1) bounded words including input, mask, bit and two counters; no assignments are retained.",
    }
    if identity in total:
        cost["total_space"] = total[identity]
    if identity == "complexity-logarithms":
        content["code_tasks"][0]["instructions"] += " Numeric bound: 1<=n<=1000000000000000000."
    if identity == "complexity-cost-model":
        cost["total_space"] += (
            "; C/C++/Java stream values and use Theta(1) incremental words beyond their bounded I/O buffers."
        )
        content["code_tasks"][0]["instructions"] += " Bounds: 0<=n<=10000, values in [-1000000,1000000]."
    if identity == "complexity-notations":
        cost["derivation"].append(
            "The related task computes n^2+3n+7 with fixed arithmetic work; the modeled polynomial is Theta(n^2): for n>=1, n^2 <= n^2+3n+7 <= 11n^2. Lower-order terms are absorbed by a constant bound, not deleted from the exact count."
        )
    if identity in {"complexity-recursion-trees", "complexity-master-theorem"}:
        modeled = cost["time"]
        cost["time"] = "Theta(log(n)+1) bounded-word work in this bottom-up recurrence calculator"
        cost["auxiliary_space"] = (
            "Theta(log(n)+1) stored Python dictionary entries; Theta(1) working words in the other four scalar calculators"
            if identity.endswith("recursion-trees")
            else "Theta(1) bounded scalar words in this calculator"
        )
        cost["total_space"] = cost["auxiliary_space"] + "; input and output add only bounded scalar values."
        cost["derivation"].insert(
            0, "The recurrence models " + modeled + ". Evaluating its number is a separate computation."
        )
        cost["derivation"].extend(
            [
                "The calculator advances size=1,2,4,...,n and performs one recurrence update per level, exactly log2(n) updates. Constant setup gives Theta(log(n)+1) calculator work; it never expands the full recursion tree.",
                "A depth-first implementation of the MODELED recursive algorithm can retain Theta(log(n)+1) live frames when children run sequentially; temporary buffers would add their own storage. The displayed calculator has the distinct storage bound stated above.",
            ]
        )
    if identity == "complexity-amortized":
        cost["time"] = "Theta(n+1) for this counter-only simulation; modeled append amortized Theta(1)"
        cost["auxiliary_space"] = "Theta(1) scalar state in this counter-only simulator"
        cost["total_space"] = "Theta(1) bounded words for scalar input, size, capacity, copies and output."
        cost["derivation"].extend(
            [
                "The displayed simulator increments a counter by size at a resize; it does not allocate or copy a backing array. Its n iterations use constant live scalar state.",
                "A real copying array has final capacity Theta(n+1). During growth from c to 2c, both arrays can coexist, needing 3c slots at that instant. Peak live storage is Theta(n+1), even though total copies are amortized across appends.",
            ]
        )
