"""Synthetic UYM-007 tracking and smoothing regression. NumPy/SciPy required."""
import itertools
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.stats import chi2


def main():
    # Gated assignment with private dummy columns for missed detections.
    C=np.array([[1.,2.],[1.1,100.]])
    gate=9.21
    A=np.full((2,4),np.inf)
    A[:,:2]=np.where(C<=gate,C,np.inf)
    A[0,2]=A[1,3]=5.
    rows,cols=linear_sum_assignment(A)
    assert tuple(cols)==(1,0)
    assert np.isclose(A[rows,cols].sum(),3.1)
    print('assignment',cols.tolist(),'cost',A[rows,cols].sum())
    # Exact small JPDA event enumeration, with unmatched measurements as clutter.
    # Weights are illustrative dimensionless likelihood ratios to clutter.
    L=np.array([[4.,1.],[2.,3.]])
    miss=.2
    events=[]
    for e in itertools.product((-1,0,1),repeat=2):
        used=[j for j in e if j>=0]
        if len(used)!=len(set(used)):continue
        w=np.prod([miss if j<0 else L[i,j] for i,j in enumerate(e)])
        events.append((e,w))
    norm=sum(w for _,w in events)
    beta=np.zeros((2,3))
    for e,w in events:
        for i,j in enumerate(e):beta[i,j+1]+=w/norm
    assert np.allclose(beta.sum(axis=1),1) and np.all(beta[:,1:].sum(axis=0)<=1+1e-12)
    print('JPDA events',len(events),'beta',beta.tolist())
    rng=np.random.default_rng(7019)
    innovations=rng.multivariate_normal([0,0],[[2,.6],[.6,1]],100000)
    S=np.array([[2,.6],[.6,1]])
    d2=np.einsum('ni,ij,nj->n',innovations,np.linalg.inv(S),innovations)
    inside=np.mean(d2<=chi2.ppf(.99,2))
    assert abs(inside-.99)<.002
    print('gate 99% empirical',inside)
    # Scalar random walk: batch Gaussian MAP vs RTS smoother, independent runs.
    N=40; runs=2000; Q=.2; R=.7; P0=1.5
    truth=np.empty((runs,N));truth[:,0]=rng.normal(0,np.sqrt(P0),runs)
    for k in range(1,N):truth[:,k]=truth[:,k-1]+rng.normal(0,np.sqrt(Q),runs)
    z=truth+rng.normal(0,np.sqrt(R),truth.shape)
    mf=np.zeros_like(truth); mp=np.zeros_like(truth); pf=np.zeros(N);pp=np.zeros(N)
    for k in range(N):
        if k==0: pp[k]=P0
        else: mp[:,k]=mf[:,k-1]; pp[k]=pf[k-1]+Q
        K=pp[k]/(pp[k]+R);mf[:,k]=mp[:,k]+K*(z[:,k]-mp[:,k]);pf[k]=(1-K)*pp[k]
    ms=mf.copy();ps=pf.copy()
    for k in range(N-2,-1,-1):
        G=pf[k]/pp[k+1];ms[:,k]=mf[:,k]+G*(ms[:,k+1]-mp[:,k+1]);ps[k]=pf[k]+G*G*(ps[k+1]-pp[k+1])
    D=np.diff(np.eye(N),axis=0)
    J=np.eye(N)/R+D.T@D/Q;J[0,0]+=1/P0
    batch=np.linalg.solve(J,z.T/R).T
    cov=np.linalg.inv(J)
    delta=np.max(abs(batch-ms));cv=np.max(abs(np.diag(cov)-ps))
    assert delta<1e-10 and cv<1e-10
    rmsef=np.sqrt(np.mean((mf-truth)**2));rmses=np.sqrt(np.mean((ms-truth)**2))
    assert rmses<rmsef
    print('RTS/batch mean max difference',delta,'covariance max difference',cv,'filter RMSE',rmsef,'smoother RMSE',rmses)
    # Schur marginalization preserves retained Gaussian marginal.
    k=12;Jaa=J[:k,:k];Jab=J[:k,k:];Jbb=J[k:,k:];eta=z[0]/R
    Js=Jbb-Jab.T@np.linalg.solve(Jaa,Jab)
    es=eta[k:]-Jab.T@np.linalg.solve(Jaa,eta[:k])
    assert np.allclose(np.linalg.solve(Js,es),batch[0,k:])
    assert np.allclose(np.linalg.inv(Js),cov[k:,k:])
    assert np.linalg.matrix_rank(D.T@D)==N-1
    print('Schur retained dimensions',N-k,'unanchored rank',np.linalg.matrix_rank(D.T@D))
    print('PASS: all tracking and smoothing assertions')

if __name__=='__main__':main()
