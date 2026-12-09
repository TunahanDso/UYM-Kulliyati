"""Synthetic Bayesian/robust/Kalman regression checks. Requires NumPy."""
import numpy as np

def update(x,P,z,H,R):
    nu=z-H@x; S=H@P@H.T+R
    K=np.linalg.solve(S,H@P).T
    A=np.eye(len(x))-K@H
    return x+K@nu,A@P@A.T+K@R@K.T,nu,S

def main():
    p=.02
    for _ in range(2):
        p=.95*p/(.95*p+.05*(1-p))
    assert np.isclose(p,.8804878048780488)
    assert np.allclose([1/(1+4),4/(1+4)*2],[.2,1.6])
    z=np.array([1.9,2.,2.1,2.,8.]); x=z.mean()
    for k in range(100):
        w=np.minimum(1.,.15/np.maximum(abs(z-x),1e-15)); new=w@z/w.sum()
        if abs(new-x)<1e-12: x=new;break
        x=new
    assert np.isclose(x,2.0375)
    print('Bayes two positives',p,'OLS',z.mean(),'Huber',x)
    x0=np.array([10.,2.]);P0=np.array([[4.,1.],[1.,1.]])
    H=np.array([[1.,0.],[0.,1.]]);R=np.diag([1.,.25]);z=np.array([12.,2.5])
    x1,P1,_,_=update(x0,P0,z[:1],H[:1],R[:1,:1])
    assert np.allclose(x1,[11.6,2.4]) and np.allclose(P1,[[.8,.2],[.2,.8]])
    xb,Pb,_,_=update(x0,P0,z,H,R)
    xs,Ps,_,_=update(x1,P1,z[1:],H[1:],R[1:,1:])
    info=np.linalg.inv(P0)+H.T@np.linalg.solve(R,H)
    eta=np.linalg.solve(P0,x0)+H.T@np.linalg.solve(R,z)
    assert np.allclose(xs,xb) and np.allclose(Ps,Pb)
    assert np.allclose(np.linalg.solve(info,eta),xb) and np.allclose(np.linalg.inv(info),Pb)
    print('batch-sequential difference',np.max(abs(xs-xb)),'information difference',np.max(abs(np.linalg.solve(info,eta)-xb)))
    # Independent replicate trajectories; final NIS/NEES only.
    rng=np.random.default_rng(7015); N=5000; T=.1; q=.2
    F=np.array([[1.,T],[0.,1.]]);Q=q*np.array([[T**3/3,T*T/2],[T*T/2,T]])
    H=np.array([[1.,0.]]);R=np.array([[.25]]);P0=np.diag([1.,.5])
    truth=rng.multivariate_normal([0,0],P0,N); est=np.zeros_like(truth);P=P0.copy()
    for k in range(100):
        truth=truth@F.T+rng.multivariate_normal([0,0],Q,N)
        est=est@F.T;P=F@P@F.T+Q
        z=truth@H.T+rng.normal(0,.5,(N,1));nu=z-est@H.T;S=H@P@H.T+R
        K=np.linalg.solve(S,H@P).T;est+=nu@K.T
        A=np.eye(2)-K@H;P=A@P@A.T+K@R@K.T
        assert np.min(np.linalg.eigvalsh(P))>0
    e=truth-est
    nis=np.mean(nu[:,0]**2/S[0,0]);nees=np.mean(np.einsum('ni,ij,nj->n',e,np.linalg.inv(P),e))
    assert abs(nis-1)<5*np.sqrt(2/N) and abs(nees-2)<5*np.sqrt(4/N)
    print('N',N,'steps',100,'NIS',nis,'NEES',nees,'min eigenvalue',np.min(np.linalg.eigvalsh(P)))
    print('PASS all assertions')
if __name__=='__main__':main()
