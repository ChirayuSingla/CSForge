"""Independent numerical oracles run inside the restricted Python container."""

import inspect

import pytest

from backend.app.modules.code_execution.runner import execute
from backend.app.modules.code_execution.runtimes import runtime_status
from backend.app.modules.leetcode import function_programs as functions
from backend.app.modules.leetcode import loop_programs as loops
from backend.app.modules.leetcode import type_programs as f


def isolated_check(functions, oracle):
    if not next(r for r in runtime_status()["languages"] if r["id"] == "python")["available"]:
        pytest.skip("Python Docker runtime unavailable for independent representation oracles")
    source = "\n\n".join(inspect.getsource(fn) for fn in functions) + "\n" + oracle
    result = execute("python", [{"path": "main.py", "content": source}], [{"stdin": "", "expected": "verified"}])
    assert result["passed"], result


def test_bit_state_algorithms_match_independent_exhaustive_enumeration():
    isolated_check(
        [f.constrained_rank, f.constrained_additions],
        """
import random
rng=random.Random(51005)
for width in range(1,7):
    top=(1<<width)-1
    for trial in range(15):
        low=rng.randrange(top+1);high=rng.randrange(low,top+1)
        one=rng.randrange(top+1) if trial%3 else 0
        zero=rng.randrange(top+1) if trial%3 else 0
        valid=[x for x in range(low,high+1) if x&one==one and x&zero==0 and x&(x>>1)==0]
        for k in range(1,len(valid)+2):
            assert constrained_rank(width,low,high,one,zero,k)==(valid[k-1] if k<=len(valid) else None)
        xm,ym=rng.randrange(top+1),rng.randrange(top+1)
        target=rng.randrange(2*top+1)
        masks=[rng.randrange(top+1) if trial%3 else 0 for _ in range(4)]
        xo,xz,yo,yz=masks
        count=sum(x+y==target and x&xo==xo and x&xz==0 and y&yo==yo and y&yz==0
                  for x in range(xm+1) for y in range(ym+1))
        assert constrained_additions(width,xm,ym,target,*masks)==count
print('verified')
""",
    )


def test_binary32_converter_matches_exact_roundtrips_and_bounded_struct_oracle():
    isolated_check(
        [f.binary32_ratio],
        """
import random,struct
rng=random.Random(51006)
for _ in range(1000):
    bits=rng.getrandbits(32)
    if (bits>>23)&255==255:continue
    value=struct.unpack('!f',bits.to_bytes(4,'big'))[0]
    numerator,denominator=value.as_integer_ratio()
    text='-0' if bits==0x80000000 else str(numerator)
    assert binary32_ratio(text,str(denominator))==f'{bits:08x}'
for _ in range(1000):
    n=rng.randint(-1000000,1000000);d=rng.randint(1,1000)
    expected=struct.pack('!f',n/d).hex()
    assert binary32_ratio(str(n),str(d))==expected
print('verified')
""",
    )


def test_fast_loop_counts_match_direct_small_loops():
    isolated_check(
        [loops.floor_iterations, loops.disjoint_bit_pairs],
        """
for n in range(16):
    for m in range(1,11):
        for a in range(m+1):
            for b in range(13):
                assert floor_iterations(n,a,b,m)==sum((a*i+b)//m for i in range(n))
for n in range(16):
    for m in range(16):
        assert disjoint_bit_pairs(n,m)==sum(i&j==0 for i in range(n) for j in range(m))
print('verified')
""",
    )


def test_arrow_repairs_match_all_static_two_by_two_programs():
    isolated_check(
        [loops.minimum_arrow_repairs],
        """
from itertools import product
boards=list(product('RDLU',repeat=4))
def succeeds(board):
    position=0;seen=set()
    while position!=3:
        if position in seen:return False
        seen.add(position)
        row,column=divmod(position,2)
        dr,dc={'R':(0,1),'D':(1,0),'L':(0,-1),'U':(-1,0)}[board[position]]
        row+=dr;column+=dc
        if not 0<=row<2 or not 0<=column<2:return False
        position=2*row+column
    return True
successful=[board for board in boards if succeeds(board)]
for original in boards:
    expected=min(sum(a!=b for a,b in zip(original,candidate)) for candidate in successful)
    assert minimum_arrow_repairs([''.join(original[:2]),''.join(original[2:])])==expected
print('verified')
""",
    )


def test_function_power_and_substitution_match_independent_models():
    isolated_check(
        [functions.affine_advance, functions.capture_avoiding],
        """
import random
rng=random.Random(51007)
for _ in range(100):
    k=rng.randint(1,3);mod=rng.randint(2,50);steps=rng.randint(0,8)
    matrix=[[rng.randrange(mod) for j in range(k)] for i in range(k)]
    offset=[rng.randrange(mod) for i in range(k)];initial=[rng.randrange(mod) for i in range(k)]
    expected=list(initial)
    for t in range(steps):expected=[(sum(matrix[i][j]*expected[j] for j in range(k))+offset[i])%mod for i in range(k)]
    assert affine_advance(matrix,offset,initial,steps,mod)==expected
names=['x','y','z','v0']
def tree(depth):
    if depth==0 or rng.randrange(3)==0:return {'var':rng.choice(names)}
    if rng.randrange(2):return {'lambda':[rng.choice(names),tree(depth-1)]}
    return {'call':[tree(depth-1),tree(depth-1)]}
def normalized(node,binders=()):
    if 'var' in node:
        name=node['var']
        return ['bound',binders[::-1].index(name)] if name in binders else ['free',name]
    if 'lambda' in node:
        name,body=node['lambda'];return ['lambda',normalized(body,binders+(name,))]
    return ['call',*[normalized(child,binders) for child in node['call']]]
def replace_free(node,target,replacement):
    if node[0]=='free':return replacement if node[1]==target else node
    if node[0]=='bound':return node
    return [node[0],*[replace_free(child,target,replacement) for child in node[1:]]]
for _ in range(300):
    expression=tree(4);replacement=tree(2);target=rng.choice(names)
    expected=replace_free(normalized(expression),target,normalized(replacement))
    assert normalized(capture_avoiding(expression,target,replacement))==expected
print('verified')
""",
    )
