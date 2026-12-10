"""Exact interval and mass-budget check for the cyclic certificate."""
from fractions import Fraction as F
from itertools import product
from math import prod
import json,sys
DEFAULT={"L":["19/10","21/10"],"m":["9/10","11/10"],"u":["1/5","3/10"],"v":["9/10","11/10"],"w":["-1/10","1/10"],"T":["-11/10","-9/10"],"B":"3/5","xi":"1/10"}
def verify(spec):
    L,m,u,v,w,t=(tuple(map(F,spec[k])) for k in ("L","m","u","v","w","T"))
    if not all(lo<=hi for lo,hi in (L,m,u,v,w,t)): return {"accepted":False,"error":"reversed interval"}
    B,xi=F(spec["B"]),F(spec["xi"]); G=L[0]+v[0]; sigma=G-u[1]-m[1]
    needed=max(F(0),(m[1]-u[0])/2,(v[1]-L[0])/2,-(t[0]+w[0])/2)
    if not (min(L[0],m[0],u[0],v[0],B,xi,sigma)>0 and B>=needed and t[1]<w[0] and u[1]<min(v[0],-t[1])):
        return {"accepted":False,"error":"structural or security inequalities","needed":str(needed)}
    x,y=B/(B+sigma),B/(B+G)
    lower=(F(0),L[0]-m[1],u[0]-v[1]+w[0],3*t[0]); scores={}
    for name,caps in (("full",(x,x,x)),("pair",(y,F(1),F(0)))):
        vals=[]; margins=[]
        for p in sorted(set(product(*((F(0),c) for c in caps)))):
            h=1-prod(1-v for v in p)
            q=sum(prod(p[i] if s&(1<<i) else 1-p[i] for i in range(3))*lower[s.bit_count()] for s in range(1,8))
            if q<xi*h: return {"accepted":False,"error":"mass corner","chart":name,"p":list(map(str,p)),"score":str(q-xi*h)}
            if h: vals.append(q/h); margins.append(q-xi*h)
        scores[name]={"corner_count":2**sum(c>0 for c in caps),"conditional_total_min":str(min(vals)),"nonzero_corner_margin_min":str(min(margins))}
    return {"accepted":True,"security_floor":str(-B),"full_hazard_cap":str(x),"pair_leader_cap":str(y),"sum_certificate":str(xi),"scores":scores}
if __name__=="__main__":
    if len(sys.argv)>1:
        with open(sys.argv[1]) as f: spec=json.load(f)
    else: spec=DEFAULT
    result=verify(spec)
    print(json.dumps(result, indent=2))
    if not result["accepted"]: raise SystemExit(1)
    if len(sys.argv)==1:
        assert result["scores"]["full"]["conditional_total_min"]=="83/730"
        assert not verify({**DEFAULT,"u":["0","0"]})["accepted"]
