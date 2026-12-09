"""UYM-012 synthetic material selection example; standard library."""
import math

MATERIALS = [
    ("S",210e9,7850,350e6),
    ("A",69e9,2700,240e6),
    ("T",114e9,4430,800e6),
]

def beam(E,rho,sy,F=300,L=.12,dmax=.0001,n=2,bmax=.03):
    if min(E,rho,sy,F,L,dmax,n,bmax)<=0:
        raise ValueError("positive inputs required")
    bd=(4*F*L**3/(E*dmax))**.25
    bs=(6*F*L*n/sy)**(1/3)
    b=max(bd,bs)
    return bd,bs,b,rho*L*b*b,b<=bmax

def goodman(sa,sm,se,su):
    return 1/(sa/se+sm/su)

def miner(cycles,lives):
    if len(cycles)!=len(lives) or any(n<0 for n in cycles) or any(n<=0 for n in lives):
        raise ValueError("invalid cycles")
    return sum(n/N for n,N in zip(cycles,lives))

def good_cost(m,cm,cp,cs,cq,credit,y):
    if not 0<y<=1:
        raise ValueError("invalid yield")
    return (m*cm+cp+cs+cq-credit)/y

def lcc(initial,annual,r,years):
    return initial+sum(annual/(1+r)**t for t in range(1,years+1))

if __name__=="__main__":
    rows=[(name,beam(E,rho,sy)) for name,E,rho,sy in MATERIALS]
    for name,(bd,bs,b,m,ok) in rows:
        print(name, "b_mm",b*1000,"mass_kg",m,"feasible",ok)
        assert bd>bs and ok
    assert min(rows,key=lambda row:row[1][3])[0]=="A"
    assert not beam(*MATERIALS[1][1:],bmax=.020)[4]
    assert math.isclose(goodman(80,50,160,500),1/.6)
    assert math.isclose(miner([200000,40000,10000],[2000000,400000,50000]),.4)
    KI=1.12*150*math.sqrt(math.pi*.001)
    assert 9.4<KI<9.5
    thermal=(23e-6-12e-6)*300*30
    assert math.isclose(thermal,.099)
    clearance=(7-32,41-32)
    assert clearance==(-25,9)
    wear=1e-6*50*10000/2e9*1e9
    assert math.isclose(wear,.25)
    a=good_cost(.6,160,90,35,12,8,.95)
    b=good_cost(1.2,70,80,25,12,5,.98)
    assert math.isclose(a,225/.95) and math.isclose(b,200)
    assert lcc(a,12,.1,3)<lcc(b,30,.1,3)
    print("Goodman",goodman(80,50,160,500),"KI",KI,"thermal_mm",thermal)
    print("clearance_um",clearance,"wear_mm3",wear)
    print("unit costs",a,b,"lcc",lcc(a,12,.1,3),lcc(b,30,.1,3))
    print("All assertions passed.")
