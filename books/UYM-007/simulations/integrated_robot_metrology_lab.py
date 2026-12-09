import numpy as np

def robot():
    rng=np.random.default_rng(7036)
    n,steps,dt=500,600,.1
    F=np.array([[1,0,dt,0],[0,1,0,dt],[0,0,1,0],[0,0,0,1.]])
    G=np.array([[dt**2/2,0],[0,dt**2/2],[dt,0],[0,dt]])
    Q=.3**2*G@G.T; P0=np.diag([.25,.25,.04,.04])
    truth=rng.normal(size=(n,4))*np.sqrt(np.diag(P0));truth[:,2]+=1
    estimates=[np.tile([0.,0.,1.,0.],(n,1)) for _ in range(3)]; covs=[P0.copy() for _ in range(3)]
    Hp=np.eye(4)[:2]; Hv=np.eye(4)[2:]; I=np.eye(4)
    sums=np.zeros((3,3)); counts=np.zeros(3); coverage=np.zeros(3); nees=np.zeros(3); last_sigma=[]
    def update(x,P,z,H,R):
        K=np.linalg.solve(H@P@H.T+R,H@P).T; A=I-K@H
        return x+(z-x@H.T)@K.T,A@P@A.T+K@R@K.T
    for k in range(steps):
        truth=truth@F.T+rng.normal(0,.3,(n,2))@G.T
        velocity=truth[:,2:]+rng.normal(0,.12,(n,2)); position=truth[:,:2]+rng.normal(0,.5,(n,2))
        blackout=200<=k<400
        phase=1 if blackout else (0 if k<200 else 2);counts[phase]+=n
        for j in range(3):
            x=estimates[j]@F.T; P=F@covs[j]@F.T+Q
            if j!=0: x,P=update(x,P,velocity,Hv,np.eye(2)*.12**2)
            if k%10==0 and not blackout and j!=2: x,P=update(x,P,position,Hp,np.eye(2)*.5**2)
            estimates[j]=x;covs[j]=P
            e=x-truth;sums[j,phase]+=np.sum(e[:,:2]**2)
            if k==399:
                coverage[j]=np.mean(np.sum(e[:,:2]*np.linalg.solve(P[:2,:2],e[:,:2].T).T,axis=1)<=5.991464547)
                nees[j]=np.mean(np.sum(e*np.linalg.solve(P,e.T).T,axis=1))
                last_sigma.append(np.sqrt(P[0,0]))
    rms=np.sqrt(sums/counts)
    assert rms[1,1]<rms[0,1] and rms[1,2]<rms[2,2]
    assert np.all((coverage>.91)&(coverage<.98)) and np.all(abs(nees-4)<.5)
    print('position RMSE rows GNSS-only/fused/velocity-only, cols before/outage/after',rms)
    print('end-outage sigma',last_sigma,'coverage',coverage,'NEES',nees)

def metrology():
    rng=np.random.default_rng(7037); n=200000
    d=20.; s=.04; us=.00002; uedge=.15; rho=.4; ub=.008
    cov=np.array([[uedge**2,rho*uedge**2],[rho*uedge**2,uedge**2]])
    u=np.sqrt((d/s*us)**2+s*s*(cov[0,0]+cov[1,1]-2*cov[0,1])+ub**2)
    edge=rng.multivariate_normal([0,0],cov,n); scale=rng.normal(s,us,n); residual=rng.normal(0,ub,n)
    err=scale*(d/s+edge[:,1]-edge[:,0])+residual-d
    assert abs(err.std()/u-1)<.015
    actual=20.105; y=actual+err; L,H=19.9,20.1; U=2*u
    naive=(y>=L)&(y<=H); accepted=(y-U>=L)&(y+U<=H); rejected=(y+U<L)|(y-U>H)
    undecided=~(accepted|rejected)
    assert accepted.sum()<naive.sum() and np.all(~(accepted&rejected))
    print('u analytic/empirical',u,err.std(),'U',U,'coverage',np.mean(abs(err)<=U))
    print('out-of-spec naive accept/guard accept/reject/undecided',naive.mean(),accepted.mean(),rejected.mean(),undecided.mean())
    print('mean of 25 independent edge/residual with shared scale u',np.sqrt((d/s*us)**2+(s*s*(cov[0,0]+cov[1,1]-2*cov[0,1])+ub**2)/25))
if __name__=='__main__':
    robot();metrology();print('PASS')
