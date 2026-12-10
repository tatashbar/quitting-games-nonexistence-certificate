from fractions import Fraction as F

def finite_conditions(n, edges, L, m, u, v, w, negative_quitter, never):
    """Amounts m,v,negative_quitter are positive magnitudes of negative entries.
    Every slot varies freely in its respective interval. 'never' is the actual
    normalized vector. A failed check is NOT_APPLICABLE, not an equilibrium."""
    edges=set(edges)
    V=tuple(range(n))
    assert n>=3 and len(never)==n
    assert all(0<=i<n and 0<=j<n and i!=j for i,j in edges)
    assert all(((i,j) in edges)^((j,i) in edges) for i in V for j in V if i!=j)
    assert all(any((i,j) in edges for j in V) and any((j,i) in edges for j in V) for i in V)
    L,m,u,v,w,negative_quitter=[tuple(map(F,x))
        for x in (L,m,u,v,w,negative_quitter)]
    assert all(0<a<=b for a,b in (L,m,u,v,w,negative_quitter))
    assert any(F(x)<0 for x in never)
    C=max(v[1],negative_quitter[1])
    A=m[0]+u[0]
    B=negative_quitter[1]+w[1]
    certainty_margin=L[0]*A/((n-2)*(A+B))-C
    inactive_sink_margin=L[0]-(n-2)*m[1]
    K=L[0]+v[0]-(n-2)*(u[1]+m[1])
    current_bound=(n-1)*C
    growth_gap=K-current_bound
    if min(certainty_margin,inactive_sink_margin,growth_gap)<=0:
        return {'status':'NOT_APPLICABLE','certainty_margin':certainty_margin,
                'sink_margin':inactive_sink_margin,'growth_gap':growth_gap}
    gamma=min(F(1),(K/current_bound)-1)
    return {'status':'ALL_FINITE_CONDITIONS_PASS','certainty_margin':certainty_margin,
            'sink_margin':inactive_sink_margin,'growth_gap':growth_gap,
            'core_ratio':K/current_bound,'hazard_increment':gamma,
            'log_clock':gamma/(1+gamma)}

def cycle_tournament(n):
    e={(j,(j+1)%n) for j in range(n)}
    e.update((i,j) for i in range(n) for j in range(i+1,n)
             if (i,j) not in e and (j,i) not in e)
    return e
m=v=t=('9/10','11/10');u=('1/5','3/10');w=('1/50','1/10')
for n in range(3,10):
    L=(3*(n-2),3*(n-2)+1)
    result=finite_conditions(n,cycle_tournament(n),L,m,u,v,w,t,[-1]+[0]*(n-1))
    assert result['status']=='ALL_FINITE_CONDITIONS_PASS'
    assert result['core_ratio']>=F(25,22)
    print(n,result)
better=finite_conditions(4,cycle_tournament(4),('59/10','61/10'),m,u,v,w,t,[-1,0,0,0])
assert better['status']=='ALL_FINITE_CONDITIONS_PASS'
assert better['core_ratio']==F(40,33)
# At L=5.2 the growth test is exact equality and the theorem refuses to claim.
critical=finite_conditions(4,cycle_tournament(4),('26/5','27/5'),m,u,v,w,t,[-1,0,0,0])
assert critical['status']=='NOT_APPLICABLE' and critical['growth_gap']==0
print('tighter four-player box',better)
print('strict boundary case',critical)