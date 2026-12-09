"""Fixed-path speed envelope and continuous piecewise acceleration profile."""
from math import sqrt, isclose, isfinite
from itertools import product

def envelope(lengths,caps,A,B,start=0.,end=0.):
    if len(lengths)!=len(caps) or not lengths or min(lengths)<=0 or min(caps)<=0 or min(A,B)<=0:
        raise ValueError("positive lengths, caps, accelerations required")
    if min(start,end)<0 or not all(isfinite(x) for x in (*lengths,*caps,A,B,start,end)):
        raise ValueError("invalid values")
    w=[min(start,caps[0])**2]+[min(x,y)**2 for x,y in zip(caps,caps[1:])]+[min(end,caps[-1])**2]
    for i,d in enumerate(lengths): w[i+1]=min(w[i+1],w[i]+2*A*d)
    for i in reversed(range(len(lengths))): w[i]=min(w[i],w[i+1]+2*B*lengths[i])
    if not isclose(w[0],start**2,rel_tol=0,abs_tol=1e-10) or not isclose(w[-1],end**2,rel_tol=0,abs_tol=1e-10):
        raise ValueError("infeasible boundary speed")
    return w

def reference(lengths,caps,A,B):
    s=[0.]
    for d in lengths: s.append(s[-1]+d)
    bounds=[0.]+[min(x,y)**2 for x,y in zip(caps,caps[1:])]+[0.]
    return [min(b+(2*A*(x-y) if x>=y else 2*B*(y-x)) for y,b in zip(s,bounds)) for x in s]

def segment(D,U,A,B,v0,v1):
    if not all(isfinite(x) for x in (D,U,A,B,v0,v1)) or min(D,U,A,B)<=0 or min(v0,v1)<0 or max(v0,v1)>U+1e-10:
        raise ValueError("invalid segment")
    peak=min(U,sqrt((2*A*B*D+B*v0*v0+A*v1*v1)/(A+B)))
    if peak<max(v0,v1)-1e-10: raise ValueError("infeasible segment")
    da=max(0.,(peak*peak-v0*v0)/(2*A))
    db=max(0.,(peak*peak-v1*v1)/(2*B))
    dc=D-da-db
    if dc< -1e-10: raise ValueError("negative cruise distance")
    dc=max(0.,dc)
    ta=max(0.,(peak-v0)/A);tb=max(0.,(peak-v1)/B);tc=dc/peak
    return peak,da,dc,db,ta,tc,tb

def check_segment(D,U,A,B,v0,v1,p):
    peak,da,dc,db,ta,tc,tb=p
    assert 0<peak<=U+1e-10 and min(da,dc,db,ta,tc,tb)>=0
    assert isclose(da+dc+db,D,abs_tol=1e-10)
    assert isclose(v0+A*ta,peak,abs_tol=1e-10)
    assert isclose(peak-B*tb,v1,abs_tol=1e-10)
    assert isclose((v0+peak)*ta/2+peak*tc+(peak+v1)*tb/2,D,abs_tol=1e-10)

def main():
    checked=0
    for lengths in product((1.,2.,4.),repeat=3):
        for caps in product((.5,1.,2.),repeat=3):
            for A,B in product((.5,1.5),repeat=2):
                w=envelope(lengths,caps,A,B)
                assert all(isclose(x,y,abs_tol=1e-10) for x,y in zip(w,reference(lengths,caps,A,B)))
                for i,(D,U) in enumerate(zip(lengths,caps)):
                    v0,v1=sqrt(w[i]),sqrt(w[i+1])
                    check_segment(D,U,A,B,v0,v1,segment(D,U,A,B,v0,v1))
                checked+=1
    assert checked==2916
    lengths=(4.,3.,5.);caps=(2.,1.,2.5);A=1.;B=1.5
    w=envelope(lengths,caps,A,B)
    assert w==[0.,1.,1.,0.]
    profiles=[segment(D,U,A,B,sqrt(w[i]),sqrt(w[i+1])) for i,(D,U) in enumerate(zip(lengths,caps))]
    assert isclose(sum(sum(p[4:]) for p in profiles),9.45,abs_tol=1e-10)
    try: envelope((.1,),(2.,),1.,1.,start=2.,end=0.)
    except ValueError: pass
    else: raise AssertionError("infeasible start accepted")
    for i in range(10001):
        t=i/10000
        v=30*t*t-60*t**3+30*t**4
        a=60*t-180*t*t+120*t**3
        j=60-360*t+360*t*t
        assert -1e-10<=v<=15/8+1e-10
        assert abs(a)<=10/sqrt(3)+1e-10 and abs(j)<=60+1e-10
    print("PASS:",checked,"envelopes;",checked*3,"continuous segments; 10001 derivative samples")
    print("Example total seconds:",sum(sum(p[4:]) for p in profiles))
if __name__=="__main__": main()
