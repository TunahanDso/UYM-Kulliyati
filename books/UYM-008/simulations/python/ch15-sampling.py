"""Geometric RRT with deterministic seeds; educational model, not physical safety."""
from math import hypot, sqrt
from itertools import product

DISKS=((4.,2.,1.4),(6.,4.,1.4))
S,T=(1.,1.),(9.,5.)
TOL=1e-10

def dist(a,b): return hypot(a[0]-b[0],a[1]-b[1])
def disk_hit(a,b,o):
    x,y,r=o;dx=b[0]-a[0];dy=b[1]-a[1]
    aa=dx*dx+dy*dy
    t=max(0.,min(1.,((x-a[0])*dx+(y-a[1])*dy)/aa)) if aa else 0.
    return (a[0]+t*dx-x)**2+(a[1]+t*dy-y)**2<=r*r+TOL

def disk_hit_reference(a,b,o):
    x,y,r=o;ux=a[0]-x;uy=a[1]-y;dx=b[0]-a[0];dy=b[1]-a[1]
    A=dx*dx+dy*dy;B=2*(ux*dx+uy*dy);C=ux*ux+uy*uy-r*r-TOL
    if C<=0 or A+B+C<=0: return True
    if A==0: return False
    D=B*B-4*A*C
    if D<0: return False
    return (-B-sqrt(D))/(2*A)<=1 and (-B+sqrt(D))/(2*A)>=0

def inside(p): return .3<=p[0]<=9.7 and .3<=p[1]<=5.7
def clear(a,b,checker=disk_hit):
    return inside(a) and inside(b) and not any(checker(a,b,o) for o in DISKS)

class RNG:
    def __init__(self,seed): self.s=seed
    def next(self):
        self.s=(1664525*self.s+1013904223)&0xffffffff
        return self.s/2**32

def rrt(seed,budget=300):
    if not clear(S,S) or not clear(T,T): return "INVALID",[],0
    rng=RNG(seed);nodes=[S];parents=[-1]
    for k in range(1,budget+1):
        p=T if rng.next()<.1 else (.3+9.4*rng.next(),.3+5.4*rng.next())
        i=min(range(len(nodes)),key=lambda i:dist(nodes[i],p))
        a=nodes[i];d=dist(a,p)
        if d<=1e-12: continue
        f=min(1.,.6/d);b=tuple(x+f*(y-x) for x,y in zip(a,p))
        if not clear(a,b): continue
        nodes.append(b);parents.append(i);j=len(nodes)-1
        if dist(b,T)<=.6 and clear(b,T):
            path=[T]
            while j>=0: path.append(nodes[j]);j=parents[j]
            path.reverse()
            return "SUCCESS",path,k
    return "BUDGET_EXHAUSTED",[],budget

def validate(path):
    return bool(path) and path[0]==S and path[-1]==T and all(
        clear(a,b,disk_hit_reference) and dist(a,b)<=.600000001 for a,b in zip(path,path[1:]))

def main():
    points=list(product(range(-3,4),repeat=2));checks=0
    for a,b,o in product(points,points,((0.,0.,1.),(.5,.5,.2),(-1.,1.,1.4))):
        assert disk_hit(a,b,o)==disk_hit_reference(a,b,o)
        checks+=1
    assert checks==7203
    assert disk_hit((0.,0.),(4.,0.),(2.,.3,.4))
    assert disk_hit((-2.,1.),(2.,1.),(0.,0.,1.))
    assert not disk_hit((-2.,1.01),(2.,1.01),(0.,0.,1.))
    lengths=[];attempts=[]
    for seed in range(1,41):
        status,path,n=rrt(seed)
        if status=="SUCCESS":
            assert validate(path)
            lengths.append(sum(dist(a,b) for a,b in zip(path,path[1:])))
            attempts.append(n)
        else: assert status=="BUDGET_EXHAUSTED" and not path
    assert lengths
    print("PASS:",checks,"geometry cases; successes",len(lengths),"/40")
    print("Mean length",sum(lengths)/len(lengths),"mean iterations",sum(attempts)/len(attempts))
if __name__=="__main__": main()
