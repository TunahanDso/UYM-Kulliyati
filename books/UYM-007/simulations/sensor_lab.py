"""UYM-007 synthetic encoder and IMU checks; Python standard library."""
import math
import random
import statistics

def close(a,b,tol=1e-9):
    assert abs(a-b)<=tol,(a,b,tol)

def quadrature(states):
    ring=(0,2,3,1)
    count=invalid=0
    for a,b in zip(states,states[1:]):
        step=(ring.index(b)-ring.index(a))%4
        if step==1: count+=1
        elif step==3: count-=1
        elif step==2: invalid+=1
    return count,invalid

def signed_delta(a,b,bits):
    m=1<<bits
    return (b-a+m//2)%m-m//2

def odometry(l,r,L,psi=0):
    d=(r+l)/2; w=(r-l)/L
    sinc=math.sin(w/2)/(w/2) if w else 1.
    return d*sinc*math.cos(psi+w/2),d*sinc*math.sin(psi+w/2),w

def allan(values,m):
    means=[statistics.mean(values[i:i+m]) for i in range(0,len(values)-m+1,m)]
    if len(means)<2: raise ValueError('need two blocks')
    return math.sqrt(sum((b-a)**2 for a,b in zip(means,means[1:]))/(2*(len(means)-1)))

def main():
    assert quadrature([0,2,3,1,0])==(4,0)
    assert quadrature([0,1,3,2,0])==(-4,0)
    assert quadrature([0,3])==(0,1)
    assert signed_delta(65530,7,16)==13 and signed_delta(7,65530,16)==-13
    q=2*math.pi/4096; close(q*180/math.pi,.087890625)
    close(4096*6000/60,409600)
    x,y,w=odometry(.08*q*800,.08*q*1000,.4)
    close(x,.11038,1e-5); close(y,.00339,1e-5); close(w,.06136,1e-5)
    assert odometry(1,1,.4)==(1,0,0)
    x0,y0,w0=odometry(-.2,.2,.4);close(x0,0);close(y0,0);close(w0,1)
    g=9.80665
    close(g/(2*math.pi*2000)**2*1e9,62.1,.1)
    close(100e-6*g*math.sqrt(math.pi*20/2),.00550,1e-5)
    close(.01*10**2/2,.5)
    bias=math.radians(.1); theory=g*bias*10**3/6
    # Integrate exact gravity leakage at midpoint times; compare small-angle model.
    dt=.001; p=v=0.
    for k in range(10000):
        a=g*math.sin(bias*(k+.5)*dt)
        p+=v*dt+.5*a*dt*dt;v+=a*dt
    close(p,theory,0.0001)
    rng=random.Random(7007); values=[rng.gauss(0,1) for _ in range(65536)]
    results=[(m,allan(values,m)) for m in (1,4,16,64)]
    for m,s in results: close(s,1/math.sqrt(m),.10/math.sqrt(m))
    close(allan([v+5 for v in values],16),allan(values,16),1e-12)
    print('PASS: quadrature, overflow, resolution, edge rate, odometry, MEMS, ENBW, bias drift, Allan deviation')
    print('IMU exact drift',p,'linearized',theory,'Allan',results)

if __name__=='__main__': main()
