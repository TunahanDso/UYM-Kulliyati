"""UYM-012 ch08: synthetic electronic manufacturing calculations."""
import math

def copper(l,w,t,I,rho=1.72e-8):
    if min(l,w,t,rho)<=0:
        raise ValueError("positive geometry and resistivity required")
    r=rho*l/(w*t)
    return r,I*r,I*I*r

def via(d,t,l,n=1,rho=1.72e-8):
    if min(d,t,l,n,rho)<=0:
        raise ValueError("positive geometry required")
    return rho*l/(math.pi*d*t*n)

def pdn(di,dt,C,esr,L,tr):
    if min(C,tr)<=0:
        raise ValueError("positive capacitance and rise time required")
    return di*dt/C,di*esr,L*di/tr

def thermal(P,R,C,t,ambient):
    if min(R,C)<=0 or t<0:
        raise ValueError("invalid thermal model")
    return ambient+P*R*(-math.expm1(-t/(R*C)))

def defect_yield(N,q):
    if N<0 or not 0<=q<=1:
        raise ValueError("invalid defect inputs")
    return (1-q)**N

def escape(p,s,c):
    if any(not 0<=v<=1 for v in (p,s,c)):
        raise ValueError("invalid probabilities")
    accept=p*(1-s)+(1-p)*c
    return p*(1-s)/accept if accept else None

def clearance(H,s,b,h,tol):
    nominal=H-s-b-h
    half=sum(tol)
    return nominal,nominal-half,nominal+half

if __name__=="__main__":
    r,v,p=copper(.05,.001,35e-6,2)
    assert math.isclose(r,.02457142857142857)
    assert math.isclose(v,.04914285714285714)
    assert math.isclose(p,.09828571428571428)
    assert math.isclose(via(.0003,25e-6,.0016,4),via(.0003,25e-6,.0016)/4)
    terms=pdn(.4,2e-6,22e-6,.015,1e-9,20e-9)
    assert sum(terms)>.05
    assert math.isclose(sum(pdn(.4,2e-6,47e-6,.015,1e-9,20e-9)),.04302127659574468)
    assert math.isclose((100-50)/(100+50),1/3)
    assert math.isclose(10*(1/.9-1),1.1111111111111116)
    assert 78.7<thermal(.65,45,.8,60,55)<78.8
    assert math.isclose(.3*.6/(2*.12*(.3+.6)),5/6)
    assert math.isclose(escape(.02,.95,.99),.001/.9712)
    assert math.isclose(defect_yield(800,50e-6),.960788478336)
    assert math.isclose((940+45)/1000,.985)
    assert math.isclose((420000+3000+20000)/985,443000/985)
    assert all(math.isclose(a,b) for a,b in zip(clearance(24,6,1.6,15,[.3,.15,.1,.4]),(1.4,.45,2.35)))
    print("copper",r,v,p,"via",via(.0003,25e-6,.0016))
    print("pdn",terms,"total",sum(terms))
    print("thermal_60s",thermal(.65,45,.8,60,55))
    print("yield",defect_yield(800,50e-6),defect_yield(800,10e-6))
    print("escape",escape(.02,.95,.99),"good cost",443000/985)
    print("target ppm",1e6*(1-.995**(1/800)))
    print("clearance",clearance(24,6,1.6,15,[.3,.15,.1,.4]))
    print("All assertions passed.")
