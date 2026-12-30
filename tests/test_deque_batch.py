"""Independent deque oracles and canonical reuse across related topics."""

import random
from collections import Counter

import pytest

from backend.app.modules.code_execution.runtimes import LANGUAGES
from backend.app.modules.learning.deque_content import CASES, SHARED
from backend.app.modules.learning.deque_languages import deque_programs, faulty_deques
from backend.app.modules.leetcode import deque_programs as f
from tests.test_linear_batch import oracle, run


def test_balanced_middle_and_reverse_deck_against_literal_lists():
    oracle(
        [f.middle_queue, f.reveal_deck, f.end_score],
        """
rng=random.Random(61217)
for _ in range(170):
    current=[];removed=[];ops=[]
    for i in range(60):
        kind=rng.choice(['front','back','middle','pop-front','pop-back','pop-middle'])
        if kind in ['front','back','middle']:
            value=rng.randrange(-10,11);ops.append([kind,value])
            pos=0 if kind=='front' else len(current) if kind=='back' else len(current)//2
            current.insert(pos,value)
        else:
            ops.append([kind])
            pos=0 if kind=='pop-front' else len(current)-1 if kind=='pop-back' else (len(current)-1)//2
            removed.append(current.pop(pos) if current else None)
    assert middle_queue(ops)=={'removed':removed,'remaining':current},ops
    cards=rng.sample(range(-100,101),rng.randrange(30));deck=reveal_deck(cards);seen=[]
    while deck:
        seen.append(deck.pop(0))
        if deck:deck.append(deck.pop(0))
    assert seen==sorted(cards),cards
    values=[rng.randrange(-8,9) for i in range(rng.randrange(9))];k=rng.randrange(len(values)+1)
    def choices(left,right,count):
        if count==0:return [0]
        return [values[left]+x for x in choices(left+1,right,count-1)]+[values[right]+x for x in choices(left,right-1,count-1)]
    assert end_score(values,k)==max(choices(0,len(values)-1,k)),(values,k)
print('verified')
""",
    )


def test_nonlinear_budget_against_all_intervals():
    oracle(
        [f.robot_budget],
        """
rng=random.Random(61218)
for _ in range(420):
    n=rng.randrange(18);charge=[rng.randrange(12) for i in range(n)];running=[rng.randrange(6) for i in range(n)];budget=rng.randrange(200)
    want=max([0]+[b-a for a in range(n) for b in range(a+1,n+1) if max(charge[a:b])+(b-a)*sum(running[a:b])<=budget])
    assert robot_budget(charge,running,budget)==want,(charge,running,budget)
print('verified')
""",
    )


def test_equal_score_counts_against_every_small_index_subset():
    oracle(
        [f.constrained_best],
        """
for n in range(1,7):
    for values in itertools.product([-1,0,1],repeat=n):
        for gap in range(1,min(3,n)+1):
            best=None;ways=0
            for mask in range(1,1<<n):
                indices=[i for i in range(n) if mask>>i&1]
                if any(b-a>gap for a,b in zip(indices,indices[1:])):continue
                score=sum(values[i] for i in indices)
                if best is None or score>best:best,ways=score,1
                elif score==best:ways+=1
            assert constrained_best(values,gap)=={'sum':best,'count':ways},(values,gap,best,ways)
# All-zero full-gap inputs count every nonempty subset, including modular wrap.
assert constrained_best([0]*100,100)=={'sum':0,'count':(2**100-1)%1000000007}
print('verified')
""",
    )


def test_ring_endpoint_transitions_against_a_reference_deque():
    rng = random.Random(61219)
    cases = [{"stdin": i, "expected": o} for i, o in CASES]
    for _ in range(12):
        capacity = rng.randrange(1, 8)
        queue = []
        ops = []
        out = []
        for i in range(70):
            kind = rng.choice("LRFB")
            if kind in "LR":
                value = rng.randrange(-9, 10)
                ops.append(kind + " " + str(value))
                if len(queue) == capacity:
                    out.append("FULL")
                else:
                    queue.insert(0 if kind == "L" else len(queue), value)
                    out.append("OK")
            else:
                ops.append(kind)
                out.append(str(queue.pop(0 if kind == "F" else -1)) if queue else "EMPTY")
        cases.append({"stdin": f"{capacity} {len(ops)}\n" + "\n".join(ops) + "\n", "expected": "\n".join(out)})
    result = run("python", deque_programs()["python"], cases)
    assert result["passed"], result


@pytest.mark.parametrize("language", list(LANGUAGES))
def test_direction_bug_is_observable_at_odd_capacity(language):
    result = run(language, faulty_deques()[language], [{"stdin": CASES[0][0], "expected": CASES[0][1]}])
    assert not result["passed"], result


def test_deque_topic_reuses_canonical_questions_without_clones(client):
    topic = client.get("/api/learning/topics/roadmap-deques").json()
    assert topic["publication"]["content_ready"]
    assert Counter(p["difficulty"] for p in topic["practice"]) == {"Easy": 5, "Medium": 5, "Hard": 5}
    questions = {p["id"] for p in topic["practice"]}
    assert set(SHARED) <= questions and len(questions) == 15
    lesson = client.get("/api/learning/units/chapter-roadmap-deques").json()
    assert {i["language"] for i in lesson["content"]["implementations"]} == set(LANGUAGES)
    assert lesson["content"]["code_tasks"][0]["problem_id"] == "exercise-roadmap-deques-model"
    other = client.get("/api/learning/topics/queues").json()
    assert set(SHARED) - {"foundation-prefix-shortest-threshold"} <= {p["id"] for p in other["practice"]}
