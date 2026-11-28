import inspect
from collections import Counter

import pytest

from backend.app.modules.code_execution.runner import execute
from backend.app.modules.code_execution.runtimes import runtime_status
from backend.app.modules.learning.string_languages import comparison_helpers
from backend.app.modules.leetcode import string_programs as f


def check(source):
    if not next(r for r in runtime_status()["languages"] if r["id"] == "python")["available"]:
        pytest.skip("String oracles require the Python Docker image")
    result = execute("python", [{"path": "main.py", "content": source}], [{"stdin": "", "expected": "verified"}])
    assert result["passed"], result


def test_advanced_string_algorithms_match_exhaustive_substrings_and_rotations():
    check(
        "import itertools\n"
        + "\n\n".join(
            inspect.getsource(fn) for fn in [f.distinct_substrings, f.minimum_rotation, f.palindrome_coverage]
        )
        + """
for n in range(10):
    for letters in itertools.product('ab',repeat=n):
        s=''.join(letters)
        distinct={s[a:b] for a in range(n) for b in range(a+1,n+1)}
        assert distinct_substrings(s)==len(distinct),s
        rotation,index=min(((s[i:]+s[:i],i) for i in range(n)),default=('',0))
        assert minimum_rotation(s)=={'index':index,'rotation':rotation},s
        counts=[0]*n
        for a in range(n):
            for b in range(a+1,n+1):
                sub=s[a:b]
                if sub==sub[::-1]:
                    for i in range(a,b):counts[i]+=1
        assert palindrome_coverage(s)==counts,s
print('verified')
"""
    )


def test_kmp_z_and_verified_hash_match_independent_window_enumeration():
    check(
        "import itertools,random\n"
        + comparison_helpers()["python"]
        + """
words=[''.join(p) for n in range(6) for p in itertools.product('ab',repeat=n)]
for p in words:
    for t in words:
        expected=[i for i in range(len(t)+1) if t[i:i+len(p)]==p]
        assert kmp(p,t)==zsearch(p,t)==rabin(p,t)==expected,(p,t)
        s=p+'#'+t
        want=[0]
        for i in range(1,len(s)):
            length=0
            while i+length<len(s) and s[length]==s[i+length]:length+=1
            want.append(length)
        assert zsearch(p,t,True)==want,(p,t)
assert rabin('aa','diaa')==[2]
rng=random.Random(51107)
for _ in range(200):
    p=''.join(rng.choices('abdi',k=rng.randrange(12)))
    t=''.join(rng.choices('abdi',k=rng.randrange(80)))
    expected=[i for i in range(len(t)+1) if t[i:i+len(p)]==p]
    assert kmp(p,t)==zsearch(p,t)==rabin(p,t)==expected
print('verified')
"""
    )


def test_string_topic_has_exact_multilanguage_algorithms_and_distinct_practice(client):
    detail = client.get("/api/learning/topics/roadmap-strings").json()
    assert detail["publication"]["content_ready"]
    counts = Counter(p["difficulty"] for p in detail["practice"])
    assert all(counts[level] >= 5 for level in ["Easy", "Medium", "Hard"])
    for identity in ["chapter-roadmap-strings", "chapter-strings-z-and-rolling-hash"]:
        lesson = client.get("/api/learning/units/" + identity).json()
        assert {v["language"] for v in lesson["content"]["implementations"]} == {"c", "cpp", "csharp", "python", "java"}
        task = lesson["content"]["code_tasks"][0]
        assert "reference" not in task
        p = client.get("/api/problems/" + task["problem_id"]).json()
        assert p["difficulty"] == "Medium" and "solution" not in p["data"]
    assert any("Rabin-Karp" in s for s in detail["placement"]["subtopics"])
