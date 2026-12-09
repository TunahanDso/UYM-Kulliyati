"""UYM-013 ch01: synthetic rotary-axis RK4 verification; standard library only."""
import math

J, b, k, tau = 0.02, 0.08, 2.0, 0.4
wn = math.sqrt(k/J)
z = b/(2*math.sqrt(J*k))
beta = math.sqrt(1-z*z)
eq = tau/k

def exact(t):
    s = wn*t
    return eq*(1-math.exp(-z*s)*(math.cos(beta*s)+z/beta*math.sin(beta*s)))

def rhs(x):
    a, v = x
    return v, (tau-b*v-k*a)/J

def add(x, d, h):
    return tuple(a+h*c for a,c in zip(x,d))

def step(x, h):
    a=rhs(x)
    c=rhs(add(x,a,h/2))
    d=rhs(add(x,c,h/2))
    e=rhs(add(x,d,h))
    return tuple(v+h*(p+2*q+2*r+s)/6 for v,p,q,r,s in zip(x,a,c,d,e))

def energy(x):
    a,v=x
    return (J*v*v+k*(a-eq)**2)/2

def experiment(h, duration=2.0):
    n=round(duration/h)
    h=duration/n
    x=(0.0,0.0)
    E0=energy(x)
    integral=0.0
    error=residual=0.0
    for i in range(1,n+1):
        nxt=step(x,h)
        integral+=h*b*(x[1]**2+nxt[1]**2)/2
        x=nxt
        error=max(error,abs(x[0]-exact(i*h)))
        residual=max(residual,abs(energy(x)-E0+integral))
    return error,residual

if __name__ == "__main__":
    results=[]
    for h in (0.02,0.01,0.005,0.0025):
        error, residual=experiment(h)
        results.append((error,residual))
        print(f"h={h:.4f} max angle error={error:.8e} rad; max energy residual={residual:.8e} J")
    for (a,_),(c,_) in zip(results,results[1:]):
        print(f"observed RK4 order: {math.log2(a/c):.3f}")
    assert all(a[0]>c[0] for a,c in zip(results,results[1:]))
    assert 3.5 < math.log2(results[-2][0]/results[-1][0]) < 4.5
