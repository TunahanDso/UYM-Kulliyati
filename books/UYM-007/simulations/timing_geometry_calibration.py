"""Deterministic synthetic checks, Python standard library only."""
import math

def near(a, b, atol=1e-10):
    assert abs(a-b) <= atol, (a,b,atol)

def fit(x,y):
    mx,my=sum(x)/len(x),sum(y)/len(y)
    den=sum((v-mx)**2 for v in x)
    if den == 0:
        raise ValueError("Unidentifiable slope")
    a=sum((v-mx)*(w-my) for v,w in zip(x,y))/den
    return a,my-a*mx

def rz(theta,p):
    c,s=math.cos(theta),math.sin(theta)
    x,y,z=p
    return c*x-s*y,s*x+c*y,z

def add(a,b):
    return tuple(x+y for x,y in zip(a,b))

def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))

def main():
    for n in range(101):
        near(math.cos(2*math.pi*80*n/100),math.cos(2*math.pi*20*n/100))
    order=math.ceil(math.log10((10**4-1)/(10**.1-1))/(2*math.log10(50/20)))
    assert order == 6
    near(200/4096/math.sqrt(12),.01409546555638735)
    a,b=fit([0,200,400,600],[.03,200.038,400.046,600.054])
    near(a,1.00004); near(b,.03)
    p=(2.,1.,0.)
    body=add(p,(.5,0.,0.))
    world=add(rz(math.pi/2,body),(4.,2.,0.))
    for u,v in zip(world,(3.,4.5,0.)): near(u,v)
    back=sub(rz(-math.pi/2,sub(world,(4.,2.,0.))),(.5,0.,0.))
    for u,v in zip(back,p): near(u,v)
    eps=1e-6
    deriv=tuple((u-v)/(2*eps) for u,v in zip(rz(eps,p),rz(-eps,p)))
    for u,v in zip(deriv,(-1.,2.,0.)): near(u,v,1e-8)
    x=[0,1,2,3,4]; y=[.10,1.12,2.13,3.17,4.18]
    a,b=fit(x,y)
    near(a,1.021); near(b,.098)
    near(sum((v-a*u-b)**2 for u,v in zip(x,y)),.00019)
    try: fit([1,1],[2,3])
    except ValueError: pass
    else: raise AssertionError("Rank-deficient experiment accepted")
    dt,offset=fit([1,3],[.06,.10])
    near(dt,.02); near(offset,.04)
    print("PASS: aliasing, filter order, ADC, clock fit, frame roundtrip, Jacobian, calibration, degeneracy, time offset")

if __name__=="__main__":
    main()
