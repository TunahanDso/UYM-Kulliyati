"""Finite delayed runtime assurance game; discrete educational dynamics."""
from itertools import product
from math import sqrt,isclose

U=(-2,-1,0,1)
W=(0,1)

def step(x,u,w):
    d,v=x
    vn=max(0,min(4,v+u+w))
    return d-vn,vn

def reserve(v,j):
    speeds=[min(4,v+2*i) for i in range(1,j+1)]
    z=speeds[-1] if speeds else v
    return sum(speeds)+z*(z-1)//2

def backup_safe(x):
    d,v=x
    return d>=v*(v-1)//2

def reference(x,j):
    if x[0]<0: return False
    if j==0:
        # explicitly execute worst and best disturbances through backup
        states={x}
        for _ in range(4):
            states={step(y,-2,w) for y in states for w in W}
            if any(y[0]<0 for y in states): return False
        return all(y[1]==0 for y in states)
    return all(reference(step(x,u,w),j-1) for u in U for w in W)

def admissible(x,u,j):
    return x[0]>=reserve(x[1],j) and all(
        y[0]>=reserve(y[1],j) for y in (step(x,u,w) for w in W))

def gate(source,epoch,seq,now,expires,healthy,owner,current,last):
    return (healthy and source==owner and epoch==current and
            seq>last and now<expires)

def delay_distance(v,a,b,L):
    return v*L+.5*a*L*L+(v+a*L)**2/(2*b)

def delay_limit(d,v,a,b):
    M=d-v*v/(2*b)
    if M<0: return None
    c=v*(1+a/b);q=.5*a*(1+a/b)
    if q==0: return M/c if c else float("inf")
    if M==0: return 0.
    return 2*M/(c+sqrt(c*c+4*q*M))

def main():
    states=admitted=rejected=outside=0
    for d,v,j in product(range(31),range(5),range(4)):
        x=d,v;safe=d>=reserve(v,j)
        assert safe==reference(x,j)
        states+=1
        for u in U:
            actual=admissible(x,u,j)
            expected=safe and all(reference(step(x,u,w),j) for w in W)
            assert actual==expected
            if not safe: outside+=1
            elif actual: admitted+=1
            else:
                rejected+=1
                assert reference(x,j)
    assert states==620
    count=0
    for owner,epoch,sequence,fresh,healthy in product((False,True),repeat=5):
        result=gate("AC" if owner else "BC",7 if epoch else 6,
                    11 if sequence else 10,100,101 if fresh else 100,
                    healthy,"AC",7,10)
        assert result==all((owner,epoch,sequence,fresh,healthy))
        count+=1
    assert count==32
    assert not gate("AC",7,999,0,5,True,"BC",8,-1)
    assert gate("BC",8,0,0,5,True,"BC",8,-1)
    assert isclose(delay_distance(2,.5,1,.2),2.615)
    L=delay_limit(2.5,2,.5,1)
    assert isclose(delay_distance(2,.5,1,L),2.5)
    print("PASS",states,"state-delay cases",admitted,rejected,outside,"command outcomes")
    print("Gate cases",count,"delay limit",L)
if __name__=="__main__": main()
