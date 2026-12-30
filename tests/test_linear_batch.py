"""Independent small-state oracles, negative starters and publication boundaries."""

import inspect
import random
from collections import Counter

import pytest

from backend.app.modules.code_execution.runner import execute
from backend.app.modules.code_execution.runtimes import LANGUAGES, runtime_status
from backend.app.modules.learning.linear_content import LINKED_CASES, QUEUE_CASES, STACK_CASES
from backend.app.modules.learning.linear_languages import faulty_queues, faulty_stacks, linked_programs
from backend.app.modules.leetcode import linear_programs as f


def run(language, code, cases):
    if not next(row for row in runtime_status()["languages"] if row["id"] == language)["available"]:
        pytest.skip("Linear-structure verification requires the installed " + language + " image")
    return execute(language, [{"path": LANGUAGES[language]["file"], "content": code}], cases)


def oracle(functions, checks):
    code = "import random,itertools,heapq,hashlib\nfrom collections import Counter,deque,OrderedDict\n"
    code += "\n\n".join(inspect.getsource(fn) for fn in functions) + "\n" + checks
    result = run("python", code, [{"stdin": "", "expected": "verified"}])
    assert result["passed"], result


def test_cyclic_identity_intersection_exhaustively():
    oracle(
        [f.cycle_info, f.cyclic_intersection],
        """
def walk(links,head):
    seen=[]
    while head!=-1 and head not in seen:
        seen.append(head);head=links[head]
    return seen
for n in range(5):
    for links in itertools.product(range(-1,n),repeat=n):
        for a in range(-1,n):
            first=walk(links,a)
            for b in range(-1,n):
                second=set(walk(links,b))
                expected=next((x for x in first if x in second),-1)
                assert cyclic_intersection(links,a,b)==expected,(links,a,b,expected)
print('verified')
""",
    )


def test_mutable_and_persistent_links_against_copied_sequences():
    oracle(
        [f.splice_order, f.persistent_rope, f.alias_merge],
        """
rng=random.Random(61211)
for _ in range(130):
    size=rng.randrange(25);expected=list(range(size));ops=[]
    for j in range(40):
        a,b=sorted([rng.randrange(size+1),rng.randrange(size+1)])
        pos=rng.randrange(size-(b-a)+1);ops.append([a,b,pos])
        block=expected[a:b];del expected[a:b];expected[pos:pos]=block
    assert splice_order(size,ops)==expected,ops
    initial=[rng.randrange(-5,6) for i in range(rng.randrange(12))]
    versions=[initial];ops=[];answers=[]
    for j in range(60):
        v=rng.randrange(len(versions));old=versions[v];kind=rng.randrange(3)
        if kind==0 and old:
            rank=rng.randrange(len(old));ops.append(['at',v,rank]);answers.append(old[rank])
        elif kind==1:
            pos=rng.randrange(len(old)+1);value=rng.randrange(-9,10)
            ops.append(['insert',v,pos,value]);versions.append(old[:pos]+[value]+old[pos:])
        else:
            a,b=sorted([rng.randrange(len(old)+1),rng.randrange(len(old)+1)])
            ops.append(['erase',v,a,b]);versions.append(old[:a]+old[b:])
    assert persistent_rope(initial,ops)==answers,ops
    n=rng.randrange(20);values=sorted(rng.randrange(8) for i in range(n))
    links=[rng.choice([-1,*range(i+1,n)]) for i in range(n)]
    heads=[rng.randrange(-1,n) for i in range(10)] if n else [-1]
    seen=set()
    for node in heads:
        while node!=-1:
            seen.add(node);node=links[node]
    assert alias_merge(values,links,heads)==sorted(seen,key=lambda i:(values[i],i))
print('verified')
""",
    )


def test_weighted_expiring_cache_against_literal_recency_list():
    oracle(
        [f.expiring_lru],
        """
rng=random.Random(61212)
for _ in range(150):
    initial=rng.randrange(7);cap=initial;order=[];events=[];reads=[];time=0
    for j in range(60):
        time+=rng.randrange(3);op=rng.choice(['put','put','get','resize'])
        order=[row for row in order if row[4]>time]
        key=rng.choice('abcd')
        if op=='get':
            events.append([time,op,key]);found=next((row for row in order if row[0]==key),None)
            reads.append(found[1] if found else None)
            if found:order.remove(found);order.append(found)
        elif op=='resize':
            cap=rng.randrange(7);events.append([time,op,cap])
        else:
            value=rng.randrange(-10,11);weight=rng.randrange(1,6);ttl=rng.randrange(7)
            events.append([time,op,key,value,weight,ttl]);order=[row for row in order if row[0]!=key]
            if weight<=cap and ttl:order.append([key,value,weight,time,time+ttl])
        while sum(row[2] for row in order)>cap:order.pop(0)
    want={'reads':reads,'lru':[row[0] for row in order]}
    assert expiring_lru(initial,events)==want,events
print('verified')
""",
    )


def test_monotonic_stack_results_against_interval_and_subset_enumeration():
    oracle(
        [f.weighted_ranges, f.wide_rain, f.quota_subsequence, f.matrix_rectangle],
        """
for n in range(7):
    for values in itertools.product([-1,0,1],repeat=n):
        want=sum((max(values[a:b])-min(values[a:b]))*(b-a) for a in range(n) for b in range(a+1,n+1))
        assert weighted_ranges(values)==want,values
rng=random.Random(61213)
for _ in range(150):
    n=rng.randrange(10);heights=[rng.randrange(6) for i in range(n)];widths=[rng.randrange(1,5) for i in range(n)]
    want=sum(max(0,min(max(heights[:i+1]),max(heights[i:]))-heights[i])*widths[i] for i in range(n))
    assert wide_rain(heights,widths)==want,(heights,widths)
    text=''.join(rng.choice('abc') for i in range(n));counts=Counter(text)
    quota={c:rng.randrange(counts[c]+1) for c in 'abc'}
    candidates=[''.join(text[i] for i in range(n) if mask>>i&1) for mask in range(1<<n)]
    want=min(s for s in candidates if Counter(s)==Counter({c:v for c,v in quota.items() if v}))
    assert quota_subsequence(text,quota)==want,(text,quota,want)
    rows,cols=rng.randrange(1,6),rng.randrange(1,6)
    grid=[[rng.randrange(2) for c in range(cols)] for r in range(rows)]
    want=max([0]+[(b-a)*(d-c) for a in range(rows) for b in range(a+1,rows+1)
                  for c in range(cols) for d in range(c+1,cols+1)
                  if all(grid[i][j] for i in range(a,b) for j in range(c,d))])
    assert matrix_rectangle(grid)==want,grid
print('verified')
""",
    )


def test_boolean_frame_cost_against_exhaustive_token_edits():
    oracle(
        [f.boolean_flip],
        """
def evaluate(s):
    def parse(i):
        if s[i] in '01':return int(s[i]),i+1
        a,i=parse(i+1);op=s[i];b,i=parse(i+1)
        return (a&b if op=='&' else a|b),i+1
    return parse(0)[0]
rng=random.Random(61214)
def expression(depth):
    if not depth or rng.randrange(3)==0:return rng.choice('01')
    return '('+expression(depth-1)+rng.choice('&|')+expression(depth-1)+')'
for _ in range(110):
    source=expression(3);positions=[i for i,c in enumerate(source) if c in '01&|'];original=evaluate(source)
    want=len(positions)
    for mask in range(1<<len(positions)):
        cost=mask.bit_count()
        if cost>=want:continue
        text=list(source)
        for bit,i in enumerate(positions):
            if mask>>bit&1:text[i]={'0':'1','1':'0','&':'|','|':'&'}[text[i]]
        if evaluate(text)!=original:want=cost
    assert boolean_flip(source)==want,(source,want)
print('verified')
""",
    )


def test_versioned_queue_and_spatial_windows_against_simple_models():
    oracle(
        [f.persistent_queue, f.rectangle_maxima, f.window_medians, f.minimum_turns, f.window_extrema],
        """
rng=random.Random(61215)
for _ in range(120):
    versions=[[]];ops=[];want=[]
    for j in range(80):
        v=rng.randrange(len(versions));old=versions[v]
        if rng.randrange(2):
            value=rng.randrange(-9,10);ops.append(['add',v,value]);versions.append(old+[value])
        else:
            ops.append(['serve',v]);want.append(old[0] if old else None);versions.append(old[1:])
    assert persistent_queue(ops)==want,ops
    values=[rng.randrange(-9,10) for i in range(rng.randrange(1,30))];width=rng.randrange(1,len(values)+1)
    assert window_medians(values,width)==[sorted(values[i:i+width])[(width-1)//2] for i in range(len(values)-width+1)]
    assert window_extrema(values,width)==[[min(values[i:i+width]),max(values[i:i+width])] for i in range(len(values)-width+1)]
    rows,cols=rng.randrange(1,6),rng.randrange(1,6)
    grid=[[rng.randrange(-9,10) for c in range(cols)] for r in range(rows)]
    height,width=rng.randrange(1,rows+1),rng.randrange(1,cols+1)
    want=[[max(grid[i][j] for i in range(a,a+height) for j in range(b,b+width))
           for b in range(cols-width+1)] for a in range(rows-height+1)]
    assert rectangle_maxima(grid,height,width)==want
    grid=[[int(rng.randrange(4)==0) for c in range(cols)] for r in range(rows)]
    # Independent Dijkstra heap, including direction in the state.
    best={};heap=[]
    if not grid[0][0]:
        for d in range(4):best[0,0,d]=0;heapq.heappush(heap,(0,0,0,d))
    while heap:
        cost,r,c,d=heapq.heappop(heap)
        if best[r,c,d]!=cost:continue
        for e,(dr,dc) in enumerate([(-1,0),(0,1),(1,0),(0,-1)]):
            a,b=r+dr,c+dc
            if 0<=a<rows and 0<=b<cols and not grid[a][b]:
                new=cost+int(d!=e)
                if new<best.get((a,b,e),10**9):best[a,b,e]=new;heapq.heappush(heap,(new,a,b,e))
    want=min((v for (r,c,d),v in best.items() if (r,c)==(rows-1,cols-1)),default=-1)
    assert minimum_turns(grid)==want,grid
print('verified')
""",
    )


def test_node_group_program_against_chunk_reversal():
    rng = random.Random(61216)
    cases = [{"stdin": i, "expected": o} for i, o in LINKED_CASES]
    for _ in range(12):
        values = [rng.randrange(-20, 21) for i in range(rng.randrange(30))]
        k = rng.randrange(1, 12)
        want = []
        for i in range(0, len(values), k):
            part = values[i : i + k]
            want.extend(part[::-1] if len(part) == k else part)
        cases.append(
            {
                "stdin": f"{len(values)} {k}\n" + " ".join(map(str, values)) + "\n",
                "expected": " ".join(map(str, want)) or "EMPTY",
            }
        )
    result = run("python", linked_programs()["python"], cases)
    assert result["passed"], result


@pytest.mark.parametrize("language", list(LANGUAGES))
@pytest.mark.parametrize("factory,cases", [(faulty_stacks, STACK_CASES), (faulty_queues, QUEUE_CASES)])
def test_faulty_starters_reproduce_the_declared_bug(language, factory, cases):
    result = run(language, factory()[language], [{"stdin": i, "expected": o} for i, o in cases[:2]])
    assert not result["passed"], result


def test_linear_topics_publish_private_safe_shared_questions(client):
    for topic, easy in [("roadmap-linked-lists", 5), ("stacks", 6), ("queues", 5)]:
        detail = client.get("/api/learning/topics/" + topic).json()
        assert detail["publication"]["content_ready"]
        assert Counter(p["difficulty"] for p in detail["practice"]) == {"Easy": easy, "Medium": 5, "Hard": 5}
        lesson = client.get("/api/learning/units/chapter-" + topic).json()
        assert {e["language"] for e in lesson["content"]["implementations"]} == set(LANGUAGES)
        task = lesson["content"]["code_tasks"][0]
        assert "reference" not in task and task["problem_id"] == "exercise-" + topic + "-model"
        assert all(not t.get("hidden") for t in task["tests"])


def test_local_app_is_usable_without_login_or_api_key(client):
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 200 and response.headers.get("location") is None
    schema = client.get("/openapi.json").json()
    assert not schema.get("components", {}).get("securitySchemes")
    assert client.get("/api/learning/catalog").status_code == 200
    project = client.post("/api/projects", json={"name": "Local without login", "language": "python"})
    assert project.status_code == 201
