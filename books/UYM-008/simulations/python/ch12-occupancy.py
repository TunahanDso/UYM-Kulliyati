"""Educational occupancy grid: static binary model and finite rays."""
from itertools import product
from math import exp, log, isclose, isfinite

def logit(p):
    if not 0<p<1: raise ValueError("interior probability required")
    return log(p/(1-p))

def logistic(L):
    if L>=0: return 1/(1+exp(-L))
    x=exp(L); return x/(1+x)

def bayes(p,hit):
    a,b=(.8,.2) if hit else (.2,.8)
    return a*p/(a*p+b*(1-p))

def log_update(L,hit,cap=None):
    z=L+(1 if hit else -1)*log(4)
    if cap is None: return z
    if not isfinite(cap) or cap<=0: raise ValueError("invalid cap")
    return max(-cap,min(cap,z))

def line(a,b):
    x,y=a; X,Y=b
    dx,dy=abs(X-x),-abs(Y-y)
    sx,sy=(1 if x<X else -1),(1 if y<Y else -1)
    err=dx+dy
    cells=[]
    while True:
        cells.append((x,y))
        if (x,y)==(X,Y): return cells
        e2=2*err
        if e2>=dy: err+=dy; x+=sx
        if e2<=dx: err+=dx; y+=sy

class Grid:
    def __init__(self,w,h):
        self.w,self.h=w,h
        self.L={};self.count={};self.last={}
    def inside(self,p):
        return 0<=p[0]<self.w and 0<=p[1]<self.h
    def probability(self,p):
        if not self.inside(p): raise ValueError("outside")
        return logistic(self.L.get(p,0.))
    def update(self,a,b,kind,t):
        if kind not in {"hit","no_return","invalid"}: raise ValueError("kind")
        if not self.inside(a) or not self.inside(b): raise ValueError("outside")
        if not isfinite(t): raise ValueError("time")
        if kind=="invalid": return
        cells=line(a,b)[1:]
        if not cells: return
        if any(t<self.last.get(p,t) for p in cells): raise ValueError("old observation")
        for i,p in enumerate(cells):
            hit=kind=="hit" and i==len(cells)-1
            self.L[p]=log_update(self.L.get(p,0.),hit)
            self.count[p]=self.count.get(p,0)+1
            self.last[p]=t
    def label(self,p,now,max_age):
        if not self.inside(p): raise ValueError("outside")
        if not isfinite(now) or not isfinite(max_age) or max_age<0: raise ValueError("age")
        if not self.count.get(p): return "UNKNOWN"
        if now<self.last[p] or now-self.last[p]>max_age: return "STALE"
        v=self.probability(p)
        return "FREE" if v<=.3 else "OCCUPIED" if v>=.7 else "UNCERTAIN"

def predict(p,a,b):
    if not all(isfinite(x) and 0<=x<=1 for x in (p,a,b)): raise ValueError("probability")
    return a*(1-p)+(1-b)*p

def main():
    checked=0
    for p0 in (.1,.25,.5,.75,.9):
        for n in range(11):
            for seq in product((False,True),repeat=n):
                p,L=p0,logit(p0)
                for hit in seq:
                    p=bayes(p,hit);L=log_update(L,hit)
                assert isclose(p,logistic(L),abs_tol=1e-12)
                checked+=1
    assert checked==10235
    L=0.
    for hit in (True,)*4+(False,)*2: L=log_update(L,hit,2*log(4))
    assert isclose(logistic(L),.5)
    g=Grid(8,6);g.update((1,2),(5,2),"hit",1)
    assert all(isclose(g.probability((x,2)),.2) for x in (2,3,4))
    assert isclose(g.probability((5,2)),.8)
    assert g.label((6,2),1,1)=="UNKNOWN"
    assert g.label((5,2),1,1)=="OCCUPIED"
    assert g.label((5,2),3,1)=="STALE"
    snapshot=dict(g.L);g.update((1,2),(7,2),"invalid",2)
    assert g.L==snapshot
    h=Grid(8,6);h.update((1,2),(7,2),"no_return",1)
    assert h.label((7,2),1,1)=="FREE"
    assert h.label((1,2),1,1)=="UNKNOWN"
    try: g.update((1,2),(5,2),"hit",0)
    except ValueError: pass
    else: raise AssertionError("stale write accepted")
    assert g.L==snapshot
    rays=0
    for a in product(range(8),range(6)):
        for b in product(range(8),range(6)):
            path=line(a,b)
            assert path[0]==a and path[-1]==b
            assert len(path)==max(abs(a[0]-b[0]),abs(a[1]-b[1]))+1
            assert len(path)==len(set(path))
            assert all(max(abs(x-u),abs(y-v))==1 for (x,y),(u,v) in zip(path,path[1:]))
            rays+=1
    p=.9
    for _ in range(10): p=predict(p,.05,.05)
    assert isclose(p,.5+.4*.9**10)
    print("PASS:",checked,"Bayes comparisons;",rays,"ray geometry checks")
if __name__=="__main__": main()
