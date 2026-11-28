"""Independent direct-enumeration checks for signed and spatial prefixes."""

import inspect
import random
from collections import Counter

import pytest

from backend.app.modules.code_execution.runner import execute
from backend.app.modules.code_execution.runtimes import LANGUAGES, runtime_status
from backend.app.modules.learning.prefix_languages import rectangle_programs
from backend.app.modules.leetcode import prefix_programs as f


def run(code, cases):
    if not next(row for row in runtime_status()["languages"] if row["id"] == "python")["available"]:
        pytest.skip("Prefix oracles require the isolated Python image")
    answer = execute("python", [{"path": "main.py", "content": code}], cases)
    assert answer["passed"], answer


def oracle(functions, checks):
    code = "import random,itertools\nfrom collections import Counter,deque\n"
    code += "\n\n".join(inspect.getsource(fn) for fn in functions) + "\n" + checks
    run(code, [{"stdin": "", "expected": "verified"}])


def test_signed_interval_algorithms_match_direct_enumeration():
    oracle(
        [f.bit_add, f.bit_prefix, f.bounded_sum_count, f.shortest_threshold, f.signed_target_count],
        """
rng=random.Random(61108)
for _ in range(260):
    values=[rng.randrange(-4,5) for _ in range(rng.randrange(22))]
    length=rng.randrange(1,10); width=rng.randrange(length,24)
    low=rng.randrange(-15,5); high=rng.randrange(low,16); target=rng.randrange(-12,13)
    candidates=[(j-i,i,j,sum(values[i:j])) for i in range(len(values)) for j in range(i+1,len(values)+1)]
    want=sum(length<=d<=width and low<=s<=high for d,i,j,s in candidates)
    assert bounded_sum_count(values,length,width,low,high)==want,values
    best=min(((d,i,j) for d,i,j,s in candidates if d>=length and s>=target),default=None)
    assert shortest_threshold(values,length,target)==(list(best[1:]) if best else None),values
    assert signed_target_count(values,target)==sum(s==target for d,i,j,s in candidates),values
print('verified')
""",
    )


def test_grid_and_sparse_queries_match_direct_cell_membership():
    oracle(
        [
            f.bit_add,
            f.bit_prefix,
            f.bit_select,
            f.summed_area,
            f.rectangle_sum,
            f.best_rectangle_below,
            f.diamond_totals,
            f.largest_budget_square,
            f.sparse_cover,
        ],
        """
rng=random.Random(61109)
for _ in range(90):
    rows=rng.randrange(1,6);cols=rng.randrange(1,6)
    grid=[[rng.randrange(-4,5) for c in range(cols)] for r in range(rows)]
    limit=rng.randrange(-8,9)
    all_sums=[sum(grid[r][c] for r in range(a,b) for c in range(u,v))
              for a in range(rows) for b in range(a+1,rows+1)
              for u in range(cols) for v in range(u+1,cols+1)]
    assert best_rectangle_below(grid,limit)==max((s for s in all_sums if s<=limit),default=None),(grid,limit)
    queries=[[rng.randrange(rows),rng.randrange(cols),rng.randrange(8)] for _ in range(10)]
    want=[sum(grid[i][j] for i in range(rows) for j in range(cols) if abs(i-r)+abs(j-c)<=d)
          for r,c,d in queries]
    assert diamond_totals(grid,queries)==want
    binary=[[int(x>0) for x in row] for row in grid];budget=rng.randrange(5)
    feasible=[(-s,r,c) for s in range(1,min(rows,cols)+1)
              for r in range(rows-s+1) for c in range(cols-s+1)
              if sum(binary[i][j] for i in range(r,r+s) for j in range(c,c+s))<=budget]
    s,r,c=min(feasible) if feasible else (0,None,None)
    assert largest_budget_square(binary,budget)=={'side':-s,'row':r,'col':c}
    rectangles=[]
    for i in range(15):
        a,b=sorted([rng.randrange(-4,5),rng.randrange(-4,5)])
        c,d=sorted([rng.randrange(-4,5),rng.randrange(-4,5)])
        rectangles.append([a,c,b,d,rng.randrange(-8,9)])
    points=[[rng.randrange(-5,6),rng.randrange(-5,6)] for _ in range(15)]
    want=[sum(w for x0,y0,x1,y1,w in rectangles if x0<=x<x1 and y0<=y<y1) for x,y in points]
    assert sparse_cover(rectangles,points)==want
print('verified')
""",
    )


def test_persistent_differences_match_independently_copied_versions():
    oracle(
        [f.persistent_difference],
        """
rng=random.Random(61110)
for _ in range(130):
    size=rng.randrange(1,18);versions=[[0]*size];ops=[];answers=[]
    for i in range(65):
        ver=rng.randrange(len(versions));a,b=sorted([rng.randrange(size+1),rng.randrange(size+1)])
        if rng.randrange(3):
            delta=rng.randrange(-10,11);ops.append(['add',ver,a,b,delta])
            update=versions[ver][:]
            for j in range(a,b):update[j]+=delta
            versions.append(update)
        else:
            ops.append(['sum',ver,a,b]);answers.append(sum(versions[ver][a:b]))
    assert persistent_difference(size,ops)==answers,ops
print('verified')
""",
    )


def test_runnable_rectangle_ledger_matches_literal_grid_updates():
    rng = random.Random(61111)
    cases = []
    for _ in range(8):
        rows, cols = rng.randrange(1, 7), rng.randrange(1, 7)
        grid = [[0] * cols for _ in range(rows)]
        updates, queries, answers = [], [], []

        def bounds():
            a, c = sorted([rng.randrange(rows + 1), rng.randrange(rows + 1)])
            b, e = sorted([rng.randrange(cols + 1), rng.randrange(cols + 1)])
            return a, b, c, e

        for _ in range(rng.randrange(1, 10)):
            a, b, c, e = bounds()
            delta = rng.randrange(-12, 13)
            updates.append((a, b, c, e, delta))
            for row in range(a, c):
                for col in range(b, e):
                    grid[row][col] += delta
        for _ in range(8):
            a, b, c, e = bounds()
            queries.append((a, b, c, e))
            answers.append(sum(grid[row][col] for row in range(a, c) for col in range(b, e)))
        lines = [(rows, cols, len(updates), len(queries)), *updates, *queries]
        cases.append(
            {
                "stdin": "\n".join(" ".join(map(str, line)) for line in lines) + "\n",
                "expected": "\n".join(map(str, answers)),
            }
        )
    run(rectangle_programs()["python"], cases)


def test_prefix_topic_publishes_distinct_practice_and_five_languages(client):
    detail = client.get("/api/learning/topics/prefix-sums").json()
    assert detail["publication"]["content_ready"]
    assert Counter(p["difficulty"] for p in detail["practice"]) == {"Easy": 5, "Medium": 5, "Hard": 5}
    assert any(p["id"] == "range-total" for p in detail["practice"])
    lesson = client.get("/api/learning/units/chapter-prefix-sums").json()
    assert {e["language"] for e in lesson["content"]["implementations"]} == set(LANGUAGES)
    task = lesson["content"]["code_tasks"][0]
    assert "reference" not in task and task["problem_id"] == "exercise-prefix-sums-model"
