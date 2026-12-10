"""Generic exact CLI for the theorem's rational interval data."""
from fractions import Fraction as F
from itertools import combinations
import json,sys

def certify(d):
    n=int(d["n"]); actual=d["edges"]
    if n<3 or len(d["never"])!=n or any(len(e)!=2 for e in actual):
        return {"status":"NOT_APPLICABLE","reason":"dimensions"}
    never=tuple(map(F,d["never"]))
    if min(never)>=0:
        return {"status":"ALL_NEVER_IS_EXACT"}
    edges={tuple(map(int,e)) for e in actual}
    if len(actual)!=len(edges) or any(min(i,j)<0 or max(i,j)>=n or i==j for i,j in edges):
        return {"status":"NOT_APPLICABLE","reason":"invalid edge"}
    if any(((i,j) in edges)==((j,i) in edges) for i,j in combinations(range(n),2)):
        return {"status":"NOT_APPLICABLE","reason":"not a tournament"}
    if any(not any((i,j) in edges for j in range(n)) or not any((j,i) in edges for j in range(n)) for i in range(n)):
        return {"status":"NOT_APPLICABLE","reason":"some vertex lacks an attacker or victim"}
    L,m,u,v,w,t=[tuple(map(F,d[key])) for key in ("L","m","u","v","w","t")]
    if any(lo>hi for lo,hi in (L,m,u,v,w,t)) or min(m[0],u[0],v[0],t[0])<=0 or w[0]<0:
        return {"status":"NOT_APPLICABLE","reason":"invalid signs or intervals"}
    C=max(v[1],t[1]); chi=(u[0]+m[0])/(u[0]+m[0]+t[1]+w[1])
    K=L[0]+v[0]-(n-2)*(u[1]+m[1])
    margins={"certainty":L[0]*chi/(n-2)-C,"growth":K-(n-1)*C,"inactive_sink":L[0]-(n-2)*m[1]}
    result={k:str(v) for k,v in margins.items()}
    if min(margins.values())<=0:
        return {"status":"NOT_APPLICABLE","margins":result}
    rho=min(F(1),K/((n-1)*C)-1)
    return {"status":"FINITE_CONDITIONS_PASS","margins":result,"growth_rate":str(rho)}

def fixture(n):
    edges={(i,(i+1)%n) for i in range(n)}
    for i,j in combinations(range(n),2):
        if (i,j) not in edges and (j,i) not in edges: edges.add((i,j))
    return dict(n=n,edges=sorted(edges),never=[-1]+[0]*(n-1),L=[3*(n-2),str(F(3*(n-2))+F(1,5))],
                m=["9/10","11/10"],u=["1/5","3/10"],v=["9/10","11/10"],w=["1/50","1/10"],t=["9/10","11/10"])

if __name__=="__main__":
    if len(sys.argv)>1:
        with open(sys.argv[1]) as f: print(json.dumps(certify(json.load(f)),indent=2))
    else:
        for n in (3,4,8,50):
            result=certify(fixture(n)); assert result["status"]=="FINITE_CONDITIONS_PASS"
            print(n,json.dumps(result))
        test=fixture(4); test["L"]=["26/5","27/5"]
        assert certify(test)["margins"]["growth"]=="0" and certify(test)["status"]=="NOT_APPLICABLE"
        test=fixture(4); test["edges"]=[(0,1),(1,2),(2,3),(3,0)]
        assert certify(test)["reason"]=="not a tournament"
        test=fixture(3); test["never"]=[0,4,8]
        assert certify(test)["status"]=="ALL_NEVER_IS_EXACT"
