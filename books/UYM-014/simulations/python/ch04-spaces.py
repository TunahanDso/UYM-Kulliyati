"""UYM-014 ch04: norm, orthogonal projections and harmonic extraction."""
from math import sqrt, cos, sin, pi

def dot(x,y):
    return sum(a*b.conjugate() for a,b in zip(x,y,strict=True))

def norm(x):
    return sqrt(dot(x,x).real)

def sub(x,y):
    return [a-b for a,b in zip(x,y,strict=True)]

def scale(c,x):
    return [c*a for a in x]

def gram_schmidt(vectors):
    qs=[]
    for v in vectors:
        w=list(v)
        for q in qs:
            w=sub(w,scale(dot(w,q),q))
        size=norm(w)
        if size<1e-12*max(1,norm(v)):
            raise ValueError("dependent or near-dependent columns")
        qs.append(scale(1/size,w))
    return qs

def close(a,b,tol=1e-10):
    assert abs(a-b)<=tol,(a,b)

def main():
    close(norm([1,1j]),sqrt(2))
    a,b=[0,0,0,4],[1.5]*4
    assert sum(map(abs,a))<sum(map(abs,b)) and norm(a)>norm(b)
    qs=gram_schmidt([[1,1,1],[0,1,2]])
    close(dot(qs[0],qs[1]),0)
    for q in qs: close(norm(q),1)
    x=[2,4,9]
    pred=[sum(dot(x,q)*q[i] for q in qs) for i in range(3)]
    for a,b in zip(pred,[1.5,5,8.5]): close(a,b)
    r=sub(x,pred)
    close(norm(r)**2,1.5)
    for q in qs: close(dot(r,q),0)
    close(norm(x)**2,norm(pred)**2+norm(r)**2)
    n=200
    phi=[[1.0]*n,[cos(4*pi*i/n) for i in range(n)],[sin(4*pi*i/n) for i in range(n)]]
    x=[1+2*phi[1][i]-.75*phi[2][i]+.4*cos(10*pi*i/n) for i in range(n)]
    c=[dot(x,p)/dot(p,p) for p in phi]
    for a,b in zip(c,[1,2,-.75]): close(a,b)
    r=[x[i]-sum(a*p[i] for a,p in zip(c,phi)) for i in range(n)]
    close(norm(r)/sqrt(n),.4/sqrt(2))
    for p in phi: close(dot(r,p),0)
    print("trend projection: [1.5, 5, 8.5]; squared error: 1.5")
    print("harmonic coefficients:",c,"residual RMS:",norm(r)/sqrt(n))
    print("All model assertions passed.")

if __name__=="__main__":
    main()
