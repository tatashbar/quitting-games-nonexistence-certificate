#!/usr/bin/env python3
"""Exact checks of the constants and vertex minima for the two corollaries on raw sup-norm balls
(radius 139/2000 and radius 9/100)."""
from fractions import Fraction as F
from itertools import product
from math import prod


def certify(rho, alpha, z, xi, expected):
    t = 2 * rho
    l, m, u, v, w, worst = F(2)-t, F(1)-t, F(1,4)-t, F(1)-t, -t, -1-t
    assert min(l,m,u,v) > 0
    assert w > -1+t
    assert F(1,4)+t < 1-t
    assert -1+t < 0
    security = (alpha/4-(1-alpha), 2*(1-alpha)-alpha, -alpha)
    B = max(F(0), *(t-benchmark for benchmark in security))
    G, sigma, C = 3-t, F(7,4)-2*t, 1-t
    assert min(G,sigma,C) > 0
    if z is None:
        z = B/sigma
        assert alpha == F(1,2) and sigma*z == B
    else:
        assert alpha == F(4,9)
        assert G*z > B and sigma*z+C*z*z > B
    x, y = z/(1+z), B/(B+G)
    rewards = (0, 1-2*t, -F(3,4)-3*t, -3-3*t)
    def vertices(caps):
        result = []
        for p in set(product(*[(0, a) for a in caps])):
            nonzero = [tuple(mask) for mask in product((0,1), repeat=3) if any(mask)]
            safe = reward = F(0)
            for mask in nonzero:
                prob = prod(q if used else 1-q for q,used in zip(p,mask))
                safe += prob
                reward += prob*rewards[sum(mask)]
            assert safe == 1-prod(1-q for q in p)
            assert reward-xi*safe >= 0
            if safe:
                result.append(reward/safe)
        return min(result)
    full = vertices((x,x,x))
    pair = vertices((y,F(1),0))
    assert (full,pair) == expected and min(full,pair) > xi
    print(f"PASS rho={rho}; B={B}, x={x}, y={y}, full={full}, pair={pair}, xi={xi}", flush=True)


if __name__ == '__main__':
    certify(F(139,2000),F(1,2),None,F(1,2000),(F(1650893,3243499000),F(1319929,3500000)))
    certify(F(9,100),F(4,9),F(7379,20000),F(1,500),(F(205683543,84859482050),F(44967,155000)))
