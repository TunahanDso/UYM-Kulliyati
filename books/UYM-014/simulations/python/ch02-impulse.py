"""UYM-014 ch02: elementary signals and area-preserving impulse models."""
from math import exp, isclose, cos, sin, pi

def step(t):
    return int(t >= 0)

def ramp(t):
    return max(0.0, t)

def close(a, b, tol=1e-12):
    assert isclose(a, b, rel_tol=0, abs_tol=tol), (a, b)

def impulse_models(J, a, width, dt, cells):
    assert width > 0 and dt > 0 and a >= 0 and a + width <= cells*dt
    points = sum(J/width if a <= n*dt < a+width else 0 for n in range(cells))*dt
    overlaps = [max(0.0, min((n+1)*dt, a+width)-max(n*dt, a)) for n in range(cells)]
    area = sum(J*l/width for l in overlaps)
    return points, area

def main():
    assert [step(t) for t in (-1,0,1)] == [0,1,1]
    speed = lambda t: 120*step(t-1)-60*step(t-3)-60*step(t-5)
    assert [speed(t) for t in (0,1,2,3,4,5)] == [0,120,120,60,60,0]
    tri = lambda t: 2*(ramp(t)-2*ramp(t-1)+ramp(t-2))
    assert [tri(t) for t in (-1,0,.5,1,1.5,2,3)] == [0,0,1,2,1,0,0]
    for eps in (1.,.5,.25,.125):
        N=10000
        observed=sum(1+(-eps/2+(i+.5)*eps/N)**2 for i in range(N))/N
        expected=1+eps**2/12
        close(observed,expected,1e-9)
        print(f"eps={eps:.3f} test error={observed-1:.9f}")
    p,a=impulse_models(.8,.003,.002,.01,5)
    close(p,0)
    close(a,.8)
    for i in range(100):
        _, area=impulse_models(.8,i*.0001,.002,.01,5)
        close(area,.8)
    v0,m,J=1.2,2.,.8
    v=v0+J/m
    close(v,1.6)
    close(.5*m*(v*v-v0*v0),1.12)
    close(200e-6/100e-6,2)
    print(f"point impulse={p:.6f} N s; cell impulse={a:.6f} N s; v={v:.6f} m/s")
    print("All model assertions passed.")

if __name__ == "__main__":
    main()
