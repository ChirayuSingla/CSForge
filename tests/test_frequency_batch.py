"""Independent checks for dynamic counts, exact version IDs and probing starters."""

import inspect
from collections import Counter

import pytest

from backend.app.modules.code_execution.runner import execute
from backend.app.modules.code_execution.runtimes import LANGUAGES, runtime_status
from backend.app.modules.learning.frequency_content import hashing
from backend.app.modules.leetcode import frequency_programs as f


def require_runtime(language):
    if not next(r for r in runtime_status()["languages"] if r["id"] == language)["available"]:
        pytest.skip(language + " isolated runtime unavailable")


def oracle(functions, assertions):
    require_runtime("python")
    code = "import math,random,itertools\nfrom collections import Counter\n"
    code += "\n\n".join(inspect.getsource(fn) for fn in functions) + "\n" + assertions
    result = execute("python", [{"path": "main.py", "content": code}], [{"stdin": "", "expected": "verified"}])
    assert result["passed"], result


def test_dynamic_extrema_and_canonical_versions_match_full_state_oracles():
    oracle(
        [f.frequency_extrema, f.versioned_bags],
        """
rng=random.Random(61106)
for trial in range(100):
    ops=[]; bag={}; expect=[]
    for i in range(70):
        key=rng.choice('abcdef'); action=rng.randrange(3)
        if action==0:
            ops.append(['inc',key]);bag[key]=bag.get(key,0)+1
        elif action==1:
            ops.append(['dec',key])
            if bag.get(key,0)>1:bag[key]-=1
            else:bag.pop(key,None)
        else:
            ops.append(['?']);expect.append([min(bag.values(),default=0),max(bag.values(),default=0)])
    assert frequency_extrema(ops)==expect,ops
    ops=[]; histories=[{}]; expect=[]
    for i in range(70):
        base=rng.randrange(len(histories))
        if rng.randrange(3):
            key=rng.randrange(-5,6);count=rng.randrange(5)
            ops.append(['set',base,key,count])
            copy=dict(histories[base])
            if count:copy[key]=count
            else:copy.pop(key,None)
            histories.append(copy)
        else:
            other=rng.randrange(len(histories));ops.append(['equal',base,other])
            expect.append(histories[base]==histories[other])
    assert versioned_bags(ops)==expect,ops
print('verified')
""",
    )


def test_range_windows_and_subtree_aggregates_match_enumeration():
    oracle(
        [f.range_equal_pairs, f.bounded_distinct, f.subtree_modes],
        """
rng=random.Random(61107)
for trial in range(150):
    n=rng.randrange(25); a=[rng.randrange(-3,4) for _ in range(n)]
    queries=[sorted([rng.randrange(n+1),rng.randrange(n+1)]) for _ in range(rng.randrange(20))]
    expected=[sum(a[i]==a[j] for i in range(l,r) for j in range(i+1,r)) for l,r in queries]
    assert range_equal_pairs(a,queries)==expected,(a,queries)
    k=rng.randrange(8);lo=rng.randrange(1,12);hi=rng.randrange(lo,26)
    expected=sum(lo<=j-i<=hi and len(set(a[i:j]))==k for i in range(n) for j in range(i+1,n+1))
    assert bounded_distinct(a,k,lo,hi)==expected,(a,k,lo,hi)
    n=max(1,n);parents=[rng.randrange(i) for i in range(1,n)]
    labels=[rng.randrange(-5,6) for _ in range(n)]
    descendants=[[] for _ in range(n)]
    for i,label in enumerate(labels):
        while True:
            descendants[i].append(label)
            if i==0:break
            i=parents[i-1]
    expected=[]
    for group in descendants:
        counts=Counter(group);peak=max(counts.values())
        expected.append([peak,sum(key for key,v in counts.items() if v==peak)])
    assert subtree_modes(parents,labels)==expected,(parents,labels)
print('verified')
""",
    )


def test_prefix_deletions_and_odd_multiplicity_counts_match_exhaustive_cases():
    oracle(
        [f.equal_after_delete, f.exactly_one_odd],
        """
for size in range(8):
    for values in itertools.product(range(3),repeat=size):
        length=deletions=0
        for n in range(size,0,-1):
            p=values[:n]
            valid=sum(len(set(Counter(p[:i]+p[i+1:]).values()))<=1 for i in range(n))
            if valid:
                length,deletions=n,valid
                break
        assert equal_after_delete(values)=={'length':length,'deletions':deletions},values
        want=sum(sum(freq%2 for freq in Counter(values[a:b]).values())==1
                 for a in range(size) for b in range(a+1,size+1))
        assert exactly_one_odd(values)==want,values
print('verified')
""",
    )


@pytest.mark.parametrize("language", list(LANGUAGES))
def test_probing_debug_starters_reproduce_the_real_tombstone_failure(language):
    require_runtime(language)
    task = hashing()["content"]["code_tasks"][0]
    fixture = task["tests"][0]
    result = execute(
        language,
        [{"path": LANGUAGES[language]["file"], "content": task["starter"][language]}],
        [{"stdin": fixture["stdin"], "expected": fixture["expected"]}],
    )
    assert not result["passed"], result
    case = result["tests"][0]
    assert case["exit_code"] == 0 and case["stdout"].splitlines()[3] == "missing 1", case


def test_hashing_and_frequency_content_and_canonical_practice_are_published(client):
    for topic, counts in [
        ("hashing", {"Easy": 8, "Medium": 6, "Hard": 5}),
        ("roadmap-frequency-counting", {"Easy": 5, "Medium": 6, "Hard": 5}),
    ]:
        detail = client.get("/api/learning/topics/" + topic).json()
        assert detail["publication"]["content_ready"]
        assert Counter(p["difficulty"] for p in detail["practice"]) == counts
        lesson = client.get("/api/learning/units/chapter-" + topic).json()
        assert {x["language"] for x in lesson["content"]["implementations"]} == set(LANGUAGES)
        task = lesson["content"]["code_tasks"][0]
        assert task["kind"] == ("debug" if topic == "hashing" else "write")
        assert "reference" not in task
        problem = client.get("/api/problems/" + task["problem_id"]).json()
        assert problem["difficulty"] == "Medium" and "solution" not in problem["data"]
