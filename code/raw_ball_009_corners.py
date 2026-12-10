#!/usr/bin/env python3
"""Corollary on the raw ball of radius 9/100: brute-force enumeration of the
   raw corners of one player's eight entries, then the vertex test.
   Self-contained; all arithmetic uses fractions.
"""
from fractions import Fraction as F
from itertools import product
from math import prod

rho, alpha, z, xi = F(9,100), F(4,9), F(7379,20000), F(1,500)
t = 2*rho
center = tuple(map(F, (1,0,3,F(5,4),0,1,0,0)))
# coordinates: own solo, next solo, prev solo, pair with next,
# pair with prev, pair of others, triple, never.
struct = {name:None for name in ('L','m','u','v','C','A','D','D_minus_A','never_gap')}
worst = [[None]*4 for _ in range(2)]
overall_B = None
n = 0
for signs in product((-1,1), repeat=len(center)):
    s,nxt,prev,pair_next,pair_prev,others,triple,never = [x+d*rho for x,d in zip(center,signs)]
    A,D,C = pair_next-nxt,prev-pair_prev,others-triple
    sample = (prev-s,s-nxt,pair_next-s,s-pair_prev,C,A,D,D-A,s-never)
    for k,v in zip(struct,sample):
        struct[k] = v if struct[k] is None else min(v,struct[k])
    security = (F(0),s-((1-alpha)*nxt+alpha*pair_next),
        s-((1-alpha)*prev+alpha*pair_prev),
        s-((1-alpha)*others+alpha*triple))
    this_B=max(security)
    overall_B=this_B if overall_B is None else max(overall_B,this_B)
    endpoints = (D*z, (D-A)*z+C*z*z)
    for j,e in enumerate(endpoints):
        for j2,v in enumerate(security):
            d=e-v
            worst[j][j2]=d if worst[j][j2] is None else min(d,worst[j][j2])
    n+=1

assert n==256
assert struct == dict(L=F(91,50),m=F(41,50),u=F(7,100),v=F(41,50),
    C=F(41,50),A=F(107,100),D=F(141,50),D_minus_A=F(139,100),never_gap=F(41,50))
assert F(1)-2*t>0    # structural box margin w_-−T_+
assert F(3,4)-2*t>0  # strict u_+<min(v_-,-T_+)
assert all(m>0 for row in worst for m in row)
assert worst[0][3]==F(3743951,9000000)
assert worst[1][1]==F(11957187529,180000000000)
assert worst[1][3]==F(88272569,3600000000)
B,G=overall_B,struct['D']
assert B==F(281,450)
x,y=z/(1+z),B/(B+G)
assert (x,y)==(F(7379,27379),F(281,1550))
K,P,R=1-2*t,-F(3,4)-3*t,-3-3*t
assert (K,P,R)==(F(16,25),F(-129,100),F(-177,50))
scores=(F(0),K,P,R)

def vertex(p):
    a=h=F(0)
    for J in range(1,8):
        weight=prod(pi if J>>i&1 else 1-pi for i,pi in enumerate(p))
        a+=weight*scores[J.bit_count()]
        h+=weight
    assert (not h and a==0) or a-xi*h>0
    return a/h if h else None

full=[vertex(p) for p in product((F(0),x),repeat=3)]
pair=[vertex(p) for p in product((F(0),y),(F(0),F(1)),(F(0),))]
m1,m2=(min(v for v in row if v is not None) for row in (full,pair))
assert m1==F(205683543,84859482050) and m2==F(44967,155000)
print("PASS", {"raw_corners":n,"vertex_counts":(len(full),len(pair)),
    "caps":(str(x),str(y)),"full_min":str(m1),"pair_min":str(m2),"xi":str(xi),
    "margin_all_endpoint_security_branches":[list(map(str, row)) for row in worst]})
