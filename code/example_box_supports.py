from fractions import Fraction as F
from itertools import product
import json

def interval(lo,hi=None): return (F(lo),F(lo if hi is None else hi))
def add(x,y): return (x[0]+y[0], x[1]+y[1])
def sub(x,y): return (x[0]-y[1], x[1]-y[0])
def neg(x): return (-x[1],-x[0])
def mul_nonnegative(q,x):
    assert q>=0
    return (q*x[0],q*x[1])
zero=interval(0)
n=3; ids=tuple(range(n)); size=1<<n; full=size-1
families={k:interval(l,h) for k,l,h in [
    ('L','19/10','21/10'),('m','9/10','11/10'),
    ('u','1/5','3/10'),('v','9/10','11/10'),
    ('w','-1/10','1/10'),('T','-11/10','-9/10')]}
R=[[zero]*n for _ in range(size)]
# R[0] is an unused placeholder. Actual own never rewards must be strictly negative.
for i in ids:
    nxt=(i+1)%n; prv=(i-1)%n
    solo=1<<i; pair=solo|1<<nxt
    R[solo][nxt]=families['L']; R[solo][prv]=neg(families['m'])
    R[pair][i]=families['u']; R[pair][nxt]=neg(families['v'])
    R[pair][prv]=families['w']
    R[full][i]=families['T']

def coalitions(S,omit):
    return [m for m in range(size) if not m & (~S | (1<<omit))]
def active(S,i): return bool((S>>i)&1)
def odds_stage(S,i):
    co=coalitions(S,i)
    A={m:R[m|1<<i][i] for m in co}
    H={m:sub(A[m],R[m][i] if m else zero) for m in co}
    return A,H
def sign_of(poly,dir):
    lower={m:(x if dir==1 else neg(x))[0] for m,x in poly.items()}
    return (min(lower.values())>=0, max(lower.values())>0)
def edge_conflict(S,T):
    for i in ids:
        _,H=odds_stage(S,i)
        A,_=odds_stage(T,i)
        for d in (1,-1):
            if d==1 and not active(T,i): continue
            if d==-1 and not active(S,i): continue
            x,s=sign_of(H,d);y,t=sign_of(A,-d)
            if x and y and (s or t): return [i,d]
    return None
pairs=[S for S in range(1,size) if S.bit_count()==2]
solos=[S for S in range(1,size) if S.bit_count()==1]
pair_surv={S:[T for T in range(1,size) if edge_conflict(S,T) is None] for S in pairs}
solo_surv={S:[T for T in solos if edge_conflict(S,T) is None] for S in solos}
assert pair_surv=={S:[S,full] for S in pairs}
assert solo_surv=={S:[S] for S in solos}

# Endpoint gate: if a certain opponent exists, no continuation assumptions
# enter the checked i row. Enumerate binary vertices of other mixed actions.
certainty=0
for s in product(range(3),repeat=n): # 0 inactive, 1 mixed, 2 certain
    if 2 not in s: continue
    certainty+=1
    rejects=False
    for i in ids:
        fixed=sum(1<<j for j in ids if j!=i and s[j]==2)
        mixed=sum(1<<j for j in ids if j!=i and s[j]==1)
        if not fixed: continue
        gains=[sub(R[fixed|m|1<<i][i],R[fixed|m][i])
               for m in range(size) if not m&~mixed]
        if min(g[0] for g in gains)>0 and s[i]!=2: rejects=True
        if max(g[1] for g in gains)<0 and s[i]!=0: rejects=True
    assert rejects, s
assert certainty==19

# Same defensive action: each player quits independently with probability .5
# at each date. Worst conditional mixture over fixed nonempty opponent sets.
floors=[]
for i in ids:
    values=[(R[m][i][0]+R[m|1<<i][i][0])/2 for m in coalitions(full,i) if m]
    floors.append(min([F(0)]+values))
assert floors==[F(-3,5)]*n
Vmin=floors[0]

pair_cap={}
for S in pairs:
    i=next(i for i in ids if (1<<i)|(1<<((i+1)%n))==S)
    follower=(i+1)%n
    _,H=odds_stage(S,follower)
    z=-Vmin/(-H[1<<i][1])
    pair_cap[S]=(i,z/(1+z))
assert all(x==F(3,17) for _,x in pair_cap.values())

full_cap=F(0)
for i in ids:
    nxt=(i+1)%n; prev=(i-1)%n
    _,H=odds_stage(full,i)
    C=H[1<<nxt][1]; E=H[1<<prev][1]; J=H[(1<<nxt)|(1<<prev)][1]
    assert C>=0 and C+E<0 and J<=0
    z=-Vmin/(-C-E)
    full_cap=max(full_cap,z/(1+z))
assert full_cap==F(3,10)

def probability(p, m, actors=ids):
    v=F(1)
    for i in actors: v*=p[i] if (m>>i)&1 else 1-p[i]
    return v
# Full support Q_i <= .3 p_succ - .9 p_prev by multi-affine upper-margin
# vertex check on opponent probabilities. No marginal monotonicity is assumed.
Q_check=[]
for i in ids:
    nxt=(i+1)%n; prev=(i-1)%n
    for r,s in product((F(0),F(1)),repeat=2):
        p=[F(0)]*n; p[nxt]=r; p[prev]=s
        vals=[probability(p,m,(nxt,prev))*R[m|1<<i][i][1]
              for m in coalitions(full,i)]
        margin=F(3,10)*r-F(9,10)*s-sum(vals)
        assert margin>=0
        Q_check.append(margin)

# Generic terminal score margin is multi-affine in p and preserves all
# coalitions possible as strict subsets of active supports. Check each
# capped probability-box vertex exactly, including the zero vertex p=0.
mu=F(1,10); lower_sum=[None]+[sum(v[0] for v in R[m]) for m in range(1,size)]
mass=[]
for S in range(1,size):
    caps=[F(int(active(S,j))) for j in ids]
    if S in pairs:
        i,c=pair_cap[S]; caps[i]=c
    if S==full: caps=[full_cap]*n
    margins=[]
    for p in product(*[(F(0),c) if c else (F(0),) for c in caps]):
        v=sum(probability(p,m)*(lower_sum[m]-mu) for m in range(1,size))
        if any(p): assert v>0, (S,p,v); margins.append(v)
        else: assert v==0
    mass.append([S,len(margins),str(min(margins))])
assert mass[-1]==[7,7,'9/1000']
print(json.dumps({'certainty_statuses_rejected':certainty,'pair_survivors':pair_surv,
    'solo_survivors_among_solos':solo_surv,'security_floor':str(Vmin),
    'pair_leader_p':str(F(3,17)),'full_p':str(full_cap),
    'full_current_Q_vertex_count':len(Q_check),'terminal_score_floor':str(mu),
    'positive_vertex_counts_and_minima':mass},sort_keys=True))
# The boundary game Gamma0 (pair-leader bonus 0; its rotation equilibrium is
# checked in rotation_equilibrium.py) is not inside the box: list its
# entries that fall outside the intervals.
G0=[[-1,-1,-1],[0,2,-1],[-1,0,2],[0,-1,0],[2,-1,0],[-1,0,0],[0,0,-1],[-1,-1,-1]]
outside=[(m,i) for m in range(1,size) for i in ids
         if not R[m][i][0]<=G0[m][i]<=R[m][i][1]]
assert outside==[(3,0),(5,2),(6,1)]
print('Gamma0 rejected as box input exactly at',outside)