"""Bounded-error three-sensor FDI, CUSUM and two-thruster capability."""
from itertools import product

def interval(y,excluded=None):
    z=[a for i,a in enumerate(y) if i!=excluded]
    lo=max(z)-1;hi=min(z)+1
    return (lo,hi) if lo<=hi else None

def diagnose(y):
    if interval(y) is not None: return "NO_ALARM",()
    h=tuple(i for i in range(3) if interval(y,i) is not None)
    return ("ISOLATED" if len(h)==1 else "AMBIGUOUS" if h else "UNKNOWN"),h

def reference(y):
    def possible(excluded):
        return any(all(i==excluded or abs(a-x)<=1 for i,a in enumerate(y))
                   for x in range(min(y)-1,max(y)+2))
    if possible(None): return "NO_ALARM",()
    h=tuple(i for i in range(3) if possible(i))
    return ("ISOLATED" if len(h)==1 else "AMBIGUOUS" if h else "UNKNOWN"),h

def cusum(z):
    p=m=0.;out=[]
    for a in z:
        p=max(0.,p+a-.5);m=max(0.,m-a-.5)
        out.append((p,m))
    return out

def cusum_ref(z):
    return [(max([0.]+[sum(a-.5 for a in z[j:k]) for j in range(k)]),
             max([0.]+[sum(-a-.5 for a in z[j:k]) for j in range(k)]))
            for k in range(1,len(z)+1)]

def reachable(F,D,L,R):
    return 0<=(F-D)/2<=L and 0<=(F+D)/2<=R

def main():
    counts=dict.fromkeys(("NO_ALARM","ISOLATED","AMBIGUOUS","UNKNOWN"),0)
    total=0
    for x,noise,i,bias in product(range(-2,3),product((-1,0,1),repeat=3),range(3),(-6,-3,0,3,6)):
        y=tuple(x+n+(bias if j==i else 0) for j,n in enumerate(noise))
        status,h=diagnose(y)
        assert (status,h)==reference(y)
        if status=="ISOLATED": assert h==(i,)
        if status=="AMBIGUOUS": assert i in h
        assert status!="UNKNOWN"
        if bias==0: assert status=="NO_ALARM"
        counts[status]+=1;total+=1
    assert total==2025
    assert diagnose((6,6,6))[0]=="NO_ALARM"  # common bias invisible
    assert diagnose((0,3,6))[0]=="UNKNOWN"
    assert diagnose((3,3,0))==("ISOLATED",(2,))  # two faults can mimic one
    assert diagnose((0,2,4))[0]=="AMBIGUOUS"
    n=alarms=0
    for z in product((-1.5,0.,1.5),repeat=6):
        c=cusum(z)
        assert c==cusum_ref(z)
        alarms+=any(max(a)>=5 for a in c);n+=1
    assert n==729 and cusum([1.5]*5)[-1]==(5.,0.)
    cases=exact=0
    for L,R,F,D in product((0,3,6),(0,3,6),range(0,13,2),(-6,-3,0,3,6)):
        a=reachable(F,D,L,R)
        b=any(l+r==2*F and r-l==2*D for l in range(2*L+1) for r in range(2*R+1))
        assert a==b
        cases+=1;exact+=a
    assert cases==315
    assert reachable(4,0,3,6) and not reachable(4,0,0,6)
    print("PASS FDI",total,counts,"CUSUM",n,alarms,"capacity",cases,exact)
if __name__=="__main__": main()
