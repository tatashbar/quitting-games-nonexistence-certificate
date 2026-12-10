#!/usr/bin/env python3
"""Boundary game of Solan's family (pair-leader bonus 0): the rotation equilibrium.

No external libraries. Each payoff coefficient is affine in the three bonus
parameters, one per player. This script checks the one-stage coefficient formulas
and the period-three rotation directly from the coalition table.
"""
from fractions import Fraction as F
from math import prod
from itertools import product
n=3
base=[[0,0,0],[1,3,0],[0,1,3],[1,0,1],[3,0,1],[0,1,1],[1,1,0],[0,0,0]]
delta_masks={3:0,6:1,5:2}
zero=(0,0,0,0)
def aff(c,j=None):
    return (c,)+tuple(int(i==j) for i in range(n))
def coeff(mask,i):
    return aff(base[mask][i]-1, i if delta_masks.get(mask)==i else None)
def get_coeff(p,mask):
    return p.get(mask,zero)
def sub(a,b):
    return tuple(u-v for u,v in zip(a,b))
for i in range(n):
    nxt=(i+1)%n;prev=(i-1)%n
    b,c=1<<nxt,1<<prev
    # A is own Quit numerator; B includes only Continue and someone else quits.
    A={m:coeff(m|1<<i,i) for m in [0,b,c,b|c]}
    B={m:coeff(m,i) for m in [b,c,b|c]}
    H={m:sub(A[m],get_coeff(B,m)) for m in A}
    assert A=={0:zero,b:aff(0,i),c:aff(-1),b|c:aff(-1)}
    assert B=={b:aff(-1),c:aff(2),b|c:zero}
    assert H=={0:zero,b:aff(1,i),c:aff(-3),b|c:aff(-1)}
    # Both active players certainly quitting: follower prefers continuing for
    # either decision of the third player. With follower continuing and i
    # certainly quitting, the predecessor strictly prefers joining.
    for third in [0,1]:
        opp=(1<<i)|(third<<prev)
        assert sub(coeff(opp|1<<nxt,nxt),coeff(opp,nxt))[0]<0
    assert sub(coeff((1<<i)|(1<<prev),prev),coeff(1<<i,prev))==aff(1,prev)
# Each entry is recomputed from the raw coalition list.
for m,row in enumerate(base):
    for i,x in enumerate(row):
        expected=1 if delta_masks.get(m)==i else 0
        assert sum(coeff(m,i)[1:])==expected
P=[[F(int(i==t),2) for i in range(n)] for t in range(n)]
def exit_mass(p):
    return [prod(p[i] if (m>>i)&1 else 1-p[i] for i in range(n)) for m in range(8)]
masses=[exit_mass(p) for p in P]
period_survival=prod(m[0] for m in masses)
assert period_survival==F(1,8)
V=[]
for t in range(n):
    out=[F(0)]*n;live=F(1)
    for j in range(n):
        m=masses[(t+j)%n]
        for i in range(n):
            out[i]+=live*sum(m[k]*base[k][i] for k in range(1,8))
        live*=m[0]
    V.append([v/(1-live) for v in out])
assert V==[[1,2,1],[1,1,2],[2,1,1]]
for t,p in enumerate(P):
    expected_next=V[(t+1)%n]
    for i in range(n):
        Q=C=F(0)
        for m in range(8):
            if (m>>i)&1:
                continue
            weight=prod(p[j] if (m>>j)&1 else 1-p[j] for j in range(n) if i!=j)
            Q+=weight*base[m|(1<<i)][i]
            C+=weight*(base[m][i] if m else expected_next[i])
        assert max(Q,C)==V[t][i]
        assert p[i]*Q+(1-p[i])*C==V[t][i]
for i in range(n):
    assert prod(1-P[t][j] for t in range(n) for j in range(n) if j!=i)==F(1,4)
print("PASS exact literal atom coefficients; no-certain sign inputs; Gamma0 phase values",V)
print("Opponent survival per period is 1/4 under every unilateral deviation.")
