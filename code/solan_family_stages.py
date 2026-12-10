from fractions import Fraction as F
from itertools import product
import json

def V(*x): return tuple(map(F,x))
def const(x): return V(x,0,0,0,0)
def eta(i,b=0,k=1): return V(b,*(k if j==i else 0 for j in range(3)),0)
def theta(): return V(0,0,0,0,1)
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def scale(k,a): return tuple(k*x for x in a)
def eval_at(a,p): return a[0]+sum(c*x for c,x in zip(a[1:],p))
def plus(a,b):
    return {m:add(a.get(m,const(0)),b.get(m,const(0))) for m in a.keys()|b.keys()}
def times(k,a): return {m:scale(k,c) for m,c in a.items()}

# Mask order: none, {0}, {1}, {0,1}, {2}, {0,2}, {1,2}, {0,1,2}.
raw = [
    [const(0)]*3, [const(1),const(3),const(0)],
    [const(0),const(1),const(3)], [eta(0,1),const(0),const(1)],
    [const(3),const(0),const(1)], [const(0),const(1),eta(2,1)],
    [const(1),eta(1,1),const(0)], [const(0)]*3]
R=[[add(a,const(-1)) for a in row] for row in raw]
players=tuple(range(len(R[0])))
n=len(players)
assert len(R)==1<<n

def stage_polynomials(table, S, i):
    legal=[m for m in range(len(table)) if not (m & (~S|(1<<i)))]
    A={m:table[m|1<<i][i] for m in legal}
    B={m:(table[m][i] if m else const(0)) for m in legal}
    D={m:const(1) for m in legal}
    return D,A,plus(A,times(-1,B))

# Sign proof for a polynomial in live positive odds with affine coefficients.
# Each monomial -> one square-free subset mask. Affine coefficient extrema are
# exact at supplied parameter vertices. Every kept odds monomial is positive.
# strict_vertices is for the special cone theta>0: positivity at the upper
# cone vertices and nonnegativity at the origin yield strictness at theta>0.
def nonnegative(poly, vertices, strict_vertices=None):
    if strict_vertices is None: strict_vertices=vertices
    weak={m:min(eval_at(c,p) for p in vertices) for m,c in poly.items()}
    if not all(x>=0 for x in weak.values()): return None
    strict=[m for m,c in poly.items()
            if min(eval_at(c,p) for p in strict_vertices)>0]
    return {'weak':True, 'strict':bool(strict),
            'witness_monomials':sorted(strict),
            'minima':{m:str(x) for m,x in sorted(weak.items())}}

cube=[tuple(bits)+(0,) for bits in product((0,1),repeat=3)]
top=[tuple(bits)+(1,) for bits in product((0,1),repeat=3)]
cone=[(0,0,0,0)]+top
charts={(S,i):stage_polynomials(R,S,i)
        for S in range(1,1<<n) for i in players}
def active(S,i): return bool((S>>i)&1)
def edge_conflict(S,T):
    for i in players:
        _,_,H = charts[S,i]
        _,A,_ = charts[T,i]
        # Every local X >= H, and equality if source active.
        # At target every Y >= A/D, and equality if target active.
        # Test X>=0 against Y<=0, then X<=0 against Y>=0; one strict
        # witness is necessary. Both share the same physical matched value.
        for sgn in (1,-1):
            if sgn==1 and not active(T,i): continue
            if sgn==-1 and not active(S,i): continue
            x=nonnegative(times(sgn,H),cube)
            y=nonnegative(times(-sgn,A),cube)
            if x and y and (x['strict'] or y['strict']):
                return {'coord':i, 'source_sign':sgn, 'X':x, 'Y':y}
    return None

cuts=[(S,T,edge_conflict(S,T)) for S in (3,5,6) for T in range(1,1<<n)]
survivors={S:[T for X,T,why in cuts if X==S and why is None] for S in (3,5,6)}
assert survivors=={3:[3,7],5:[5,7],6:[6,7]}
assert sum(why is not None for _,_,why in cuts)==15
print(json.dumps({'pair_survivors':survivors,'cuts':
        [(S,T,w['coord'],w['source_sign'],w['X']['strict'],w['Y']['strict'])
         for S,T,w in cuts if w]},sort_keys=True))

for S,i in charts:
    if not active(S,i): continue
    D,A,_ = charts[S,i]
    # D is a unit-coefficient odds product from the compiler.
    assert all(c==const(1) for c in D.values())
    proof=nonnegative(plus({m:theta() for m in D},times(-1,A)),cone,top)
    assert proof and proof['strict']
print('all 12 active branches: A_i / D_i <= theta, strictly if theta>0')
assert sum(active(S,i) for S,i in charts)==12

neg_sum_A={}
for i in players: neg_sum_A=plus(neg_sum_A,times(-1,charts[(7,i)][1]))
proof=nonnegative(neg_sum_A,cube)
assert proof and proof['strict']
print('full branch: some active current value is strictly negative',proof)

# Second check by direct computation: raw probabilities, not the odds charts.
def probs(p, ids, m):
    v=F(1)
    for i in ids: v*=p[i] if (m>>i)&1 else 1-p[i]
    return v
def phase_data(p, table):
    s=probs(p,players,0)
    absorb=tuple(sum(probs(p,players,m)*table[m][i]
                 for m in range(1,len(table))) for i in players)
    return s,absorb
def action_values(p,table,X,i):
    ids=tuple(j for j in players if j!=i)
    valid=[m for m in range(len(table)) if not ((m>>i)&1)]
    Q=sum(probs(p,ids,m)*table[m|1<<i][i] for m in valid)
    C=probs(p,ids,0)*X[i]+sum(probs(p,ids,m)*table[m][i] for m in valid if m)
    return Q,C
def periodic_check(hazards, params):
    table=[[eval_at(a,params) for a in row] for row in R]
    data=[phase_data(p,table) for p in hazards]
    L=len(hazards)
    values=[]
    for t in range(L):
        s=F(1); numer=[F(0)]*n
        for j in range(L):
            q,A=data[(t+j)%L]
            for i in players: numer[i]+=s*A[i]
            s*=q
        assert s<1
        values.append(tuple(v/(1-s) for v in numer))
    violations=[]
    for t,p in enumerate(hazards):
        X=values[(t+1)%L]
        for i in players:
            Q,C=action_values(p,table,X,i)
            assert values[t][i]==p[i]*Q+(1-p[i])*C
            if p[i]*(Q-C)<0 or (1-p[i])*(Q-C)>0:
                violations.append((t,i,Q-C))
    # Every deviator faces an opponent with positive hazard per cycle:
    # bounded-horizon Bellman iteration has zero residual in the limit,
    # even for deviating to Never.
    for i in players:
        assert any(any(p[j]>0 for j in players if j!=i) for p in hazards)
    return values,violations
hazards=[tuple(F(int(i==j),2) for i in players) for j in players]
values,violations=periodic_check(hazards,(0,0,0,0))
assert values==[(0,1,0),(0,0,1),(1,0,0)] and not violations
print('Gamma0: exact period three accepted')
_,violations=periodic_check(hazards,(0,0,F(1,5),0))
assert violations==[(0,2,F(1,10))]
print('eta2=1/5 check: same profile rejected at exact gain 1/10')