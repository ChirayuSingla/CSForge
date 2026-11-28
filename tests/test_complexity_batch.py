"""Independent tiny-instance oracles and canonical complexity API checks."""

import inspect

import pytest

from backend.app.modules.code_execution.runner import execute
from backend.app.modules.code_execution.runtimes import runtime_status
from backend.app.modules.learning.engine import authored_units
from backend.app.modules.leetcode import complexity_programs as f


def isolated(functions, oracle):
    if not next(r for r in runtime_status()["languages"] if r["id"] == "python")["available"]:
        pytest.skip("Independent complexity oracles require the Python Docker image")
    code = (
        "import math, itertools, random\nfrom collections import Counter\n"
        + "\n\n".join(inspect.getsource(fn) for fn in functions)
        + "\n"
        + oracle
    )
    result = execute("python", [{"path": "main.py", "content": code}], [{"stdin": "", "expected": "verified"}])
    assert result["passed"], result


def test_exact_work_distributions_match_all_small_actual_sorts():
    isolated(
        [f.merge_comparison_distribution, f.stable_quick_work],
        """
def actual_merge(values):
    if len(values)<2:return list(values),0
    l,a=actual_merge(values[:len(values)//2]);r,b=actual_merge(values[len(values)//2:])
    i=j=0;out=[];comparisons=0
    while i<len(l) and j<len(r):
        comparisons+=1
        if l[i]<r[j]:out.append(l[i]);i+=1
        else:out.append(r[j]);j+=1
    return out+l[i:]+r[j:],a+b+comparisons
def actual_quick(values):
    if not values:return 0,0
    pivot=values[0]
    a,h=actual_quick([v for v in values[1:] if v<pivot])
    b,k=actual_quick([v for v in values[1:] if v>pivot])
    return a+b+len(values)-1,1+max(h,k)
for n in range(8):
    observed=Counter()
    for p in itertools.permutations(range(1,n+1)):
        observed[actual_merge(p)[1]]+=1
        count,height=actual_quick(p)
        assert stable_quick_work(p)=={'comparisons':count,'height':height},p
    assert merge_comparison_distribution(n)==[[k,v] for k,v in sorted(observed.items())],n
for n in (8,12,16,25,35):
    distribution=merge_comparison_distribution(n)
    assert sum(v for k,v in distribution)==math.factorial(n)
    assert all(k<=n*math.ceil(math.log2(n))-(1<<math.ceil(math.log2(n)))+1 for k,v in distribution)
print('verified')
""",
    )


def test_peak_memory_dp_matches_exhaustive_executable_orders():
    isolated(
        [f.evaluation_peak],
        """
rng=random.Random(51105)
def all_orders(nodes,index):
    a,b=nodes[index]['left'],nodes[index]['right']
    if a is None:return [[index]]
    answer=[]
    for l in all_orders(nodes,a):
        for r in all_orders(nodes,b):answer.extend([l+r+[index],r+l+[index]])
    return answer
def simulate(nodes,order):
    live=peak=0
    for index in order:
        node=nodes[index]
        live+=node['size']+node['scratch'];peak=max(peak,live)
        live-=node['scratch']
        if node['left'] is not None:live-=nodes[node['left']]['size']+nodes[node['right']]['size']
    assert live==nodes[-1]['size']
    return peak
for trial in range(150):
    nodes=[]; roots=[]
    for leaf in range(rng.randrange(1,7)):
        roots.append(len(nodes));nodes.append({'left':None,'right':None,'size':rng.randrange(11),'scratch':rng.randrange(11)})
    while len(roots)>1:
        left=roots.pop(rng.randrange(len(roots)));right=roots.pop(rng.randrange(len(roots)))
        roots.append(len(nodes));nodes.append({'left':left,'right':right,'size':rng.randrange(11),'scratch':rng.randrange(11)})
    actual=evaluation_peak(nodes)
    assert sorted(actual['order'])==list(range(len(nodes)))
    assert simulate(nodes,actual['order'])==actual['peak']
    assert min(simulate(nodes,o) for o in all_orders(nodes,len(nodes)-1))==actual['peak'],nodes
print('verified')
""",
    )


def test_harmonic_counts_and_alias_payload_have_independent_accounting():
    isolated(
        [f.harmonic_work, f.alias_memory],
        """
for n in range(501):assert harmonic_work(n)==sum(1 for i in range(1,n+1) for j in range(i,n+1,i))
for n in (10**6,10**8,10**10):
    r=math.isqrt(n)
    assert harmonic_work(n)==2*sum(n//i for i in range(1,r+1))-r*r
rng=random.Random(51106)
for trial in range(100):
    bindings={};sizes={};events=[];peak=serial=0
    for i in range(100):
        name='n'+str(i)
        if not bindings or rng.randrange(3)==0:
            size=rng.randrange(20);events.append(['alloc',name,size]);bindings[name]=serial;sizes[serial]=size;serial+=1
        elif rng.randrange(2):
            old=rng.choice(list(bindings));events.append(['alias',name,old]);bindings[name]=bindings[old]
        else:
            old=rng.choice(list(bindings));events.append(['drop',old]);bindings.pop(old)
        live=sum(sizes[k] for k in set(bindings.values()));peak=max(peak,live)
    assert alias_memory(events)=={'peak':peak,'live':live,'bindings':len(bindings)}
print('verified')
""",
    )


def test_complexity_curriculum_uses_reviewed_five_language_shared_assignments(client):
    languages = {"c", "cpp", "csharp", "python", "java"}
    units = [u for u in authored_units() if u["topic_id"] in {"big-o", "roadmap-time-and-space-complexity"}]
    assert len(units) == 11
    for source in units:
        response = client.get("/api/learning/units/" + source["id"])
        assert response.status_code == 200, response.text
        lesson = response.json()
        assert {e["language"] for e in lesson["content"]["implementations"]} == languages
        task = lesson["content"]["code_tasks"][0]
        assert set(task["starter"]) == languages
        assert "reference" not in task and not any(t["hidden"] for t in task["tests"])
        problem = client.get("/api/problems/" + task["problem_id"]).json()
        assert problem["data"]["lesson_unit_id"] == source["id"]
        assert "solution" not in problem["data"]
    unit, task_id = "complexity-amortized", "complexity-amortized-code"
    inline = client.post(f"/api/learning/units/{unit}/tasks/{task_id}/workspace", json={"language": "cpp"})
    canonical = client.post(f"/api/problems/exercise-{unit}-{task_id}/workspace", json={"language": "cpp"})
    assert inline.status_code == canonical.status_code == 200
    assert inline.json()["id"] == canonical.json()["id"]
    for topic in ("big-o", "roadmap-time-and-space-complexity"):
        detail = client.get("/api/learning/topics/" + topic).json()
        assert detail["publication"]["content_ready"]
