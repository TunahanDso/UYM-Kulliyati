"""UYM-014 ch03: time mapping and symmetry, standard Python only."""
from math import isclose, pi, cos
import cmath

def x(t):
    return 2*t if 0 <= t <= 1 else 3-t if 1 < t <= 3 else 0.0

def y(t):
    return x(-2*t+4)

def even(t):
    return (x(t)+x(-t))/2

def odd(t):
    return (x(t)-x(-t))/2

def integral(f, lo, hi, count=12000):
    dt=(hi-lo)/count
    return dt*sum(f(lo+(i+0.5)*dt) for i in range(count))

def close(a,b,tol=1e-6):
    assert abs(a-b)<=tol, (a,b)

def main():
    for tau,t in [(0,2),(1,1.5),(3,.5)]:
        close(x(tau),y(t),1e-12)
    close(integral(x,0,3),3)
    close(integral(lambda t:x(t)**2,0,3),4)
    close(integral(y,.5,2),1.5)
    close(integral(lambda t:y(t)**2,.5,2),2)
    u=lambda t:int(t>=0)
    assert u(2*(.75-1)) == 0 and u(2*.75-1) == 1
    for i in range(-300,301):
        t=i/100
        close(even(t)+odd(t),x(t),1e-12)
        close(even(t),even(-t),1e-12)
        close(odd(t),-odd(-t),1e-12)
    ee=integral(lambda t:even(t)**2,-3,3)
    eo=integral(lambda t:odd(t)**2,-3,3)
    cross=integral(lambda t:even(t)*odd(t),-3,3)
    close(ee+eo,4)
    close(cross,0,1e-12)
    for omega in (0,pi/3,pi/2,pi):
        close(abs((1+cmath.exp(-1j*omega))/2),abs(cos(omega/2)),1e-12)
    print(f"area x={integral(x,0,3):.9f}, y={integral(y,.5,2):.9f}")
    print(f"even energy={ee:.9f}, odd energy={eo:.9f}, cross={cross:.3e}")
    print("All model assertions passed.")

if __name__=="__main__":
    main()
