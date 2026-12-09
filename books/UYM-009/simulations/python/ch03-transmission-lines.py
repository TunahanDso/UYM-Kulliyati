"""UYM-009 ch03: ideal transmission line and first-order loss calculations."""
import math
import cmath
import csv
import sys

def line(L,C):
    return math.sqrt(L/C),1/math.sqrt(L*C)

def reflection(load,z0):
    return 1.0 if load is None else (load-z0)/(load+z0)

def load_steps(vs,rs,z0,load,td,n):
    gl,gs=reflection(load,z0),reflection(rs,z0)
    a=vs*z0/(rs+z0)
    level=0.0
    for k in range(n):
        level+=(1+gl)*a*(gs*gl)**k
        yield (2*k+1)*td,level

def z_in(z0,zl,beta_length):
    c,s=math.cos(beta_length),math.sin(beta_length)
    return z0*(zl*c+1j*z0*s)/(z0*c+1j*zl*s)

def main():
    z0,v=line(600e-9,1/(120**2)*600e-9)
    assert math.isclose(z0,120)
    assert math.isclose(v,2e8)
    assert reflection(None,z0)==1 and reflection(0,z0)==-1
    assert abs(reflection(120,z0))<1e-14
    assert math.isclose(reflection(60,120),-1/3)
    steps=list(load_steps(3,30,120,None,200e-9,60))
    assert all(math.isclose(a[1],b) for a,b in zip(steps[:3],[4.8,1.92,3.648]))
    assert math.isclose(steps[-1][1],3,abs_tol=1e-12)
    assert math.isclose(list(load_steps(3,30,120,240,200e-9,60))[-1][1],3*240/270)
    assert abs(z_in(120,120,0.77)-120)<1e-12
    assert abs(z_in(120,60,math.pi/2)-240)<1e-12
    g=reflection(120+120j,120)
    assert abs(g-(.2+.4j))<1e-12
    assert abs(120*(1+g)/(1-g)-(120+120j))<1e-12
    assert math.isclose(v*250e-9/2,25)
    assert math.isclose(120*(1+.2)/(1-.2),180)
    alpha=.08/(2*100)+1e-6*100/2
    assert math.isclose(alpha,.00045)
    w=csv.writer(sys.stdout)
    w.writerow(["time_s","open_load_V","matched_load_V"])
    for a,b in zip(steps,list(load_steps(3,30,120,120,200e-9,60))):
        w.writerow([a[0],a[1],b[1]])
if __name__=="__main__":
    main()
