import numpy as np
from scipy.spatial.transform import Rotation

# Sensor lever arm, constant angular rate, finite difference.
def lever_arm():
    r=np.array([.8,-.2,.1]); w=np.array([.1,-.2,.5]); R=Rotation.from_rotvec([.2,.1,-.3]); v=np.array([1.,.4,-.2]); dt=1e-6
    predicted=v+R.apply(np.cross(w,r))
    numerical=(v*dt+(R*Rotation.from_rotvec(w*dt)).apply(r)-R.apply(r))/dt
    err=np.max(abs(predicted-numerical)); assert err<1e-6
    print('lever velocity',predicted,'max finite difference',err)
    # Rotation-only deskew; static landmark expressed in moving sensor frame.
    t=np.linspace(0,.1,201); p=np.array([10.,2.,1.]); w=np.array([0.,0.,1.2]); rots=Rotation.from_rotvec(t[:,None]*w)
    raw=rots.inv().apply(np.broadcast_to(p,(len(t),3)).copy()); corrected=rots.apply(raw)
    a=np.max(np.linalg.norm(raw-p,axis=1)); b=np.max(np.linalg.norm(corrected-p,axis=1)); assert b<1e-12
    print('deskew max raw/corrected m',a,b)

# Scalar position, known constant velocity; measurements arrive with random integer delay.
def replay():
    rng=np.random.default_rng(7033); N=150; runs=400; dt=.1; velocity=2.; Q=.0025; R=.04; P0=.5
    truth=np.cumsum(np.c_[rng.normal(0,np.sqrt(P0),runs),velocity*dt+rng.normal(0,np.sqrt(Q),(runs,N-1))],axis=1)
    z=truth+rng.normal(0,np.sqrt(R),truth.shape)
    delays=rng.integers(0,8,N); arrival=np.arange(N)+delays
    def chronological(available, stop):
        x=np.zeros(runs); P=P0
        for k in range(stop+1):
            if k: x=x+velocity*dt; P+=Q
            if k in available:
                K=P/(P+R); x=x+K*(z[:,k]-x); P=(1-K)*P
        return x,P
    # Naive arrival-time update; replay uses physical timestamps and all available data.
    x=np.zeros(runs); P=P0; errors_naive=[]; errors_replay=[]; known=set()
    for k in range(N+int(delays.max())):
        arrived=np.flatnonzero(arrival==k)
        if k<N:
            if k: x+=velocity*dt; P+=Q
            for j in arrived:
                K=P/(P+R); x+=K*(z[:,j]-x); P=(1-K)*P
            known.update(map(int,arrived))
            xr,Pr=chronological(known,k)
            errors_naive.append(x-truth[:,k]); errors_replay.append(xr-truth[:,k])
        else: known.update(map(int,arrived))
    ref,Pref=chronological(set(range(N)),N-1); final,Pfinal=chronological(known,N-1)
    assert np.array_equal(ref,final) and Pref==Pfinal
    # Input order/duplicates do not change the canonical unique set.
    shuffled=rng.permutation(np.r_[np.arange(N),np.arange(20)])
    again,Pa=chronological(set(map(int,shuffled)),N-1)
    assert np.array_equal(again,final) and Pa==Pfinal
    rmse=lambda x: np.sqrt(np.mean(np.asarray(x)**2))
    a,b=rmse(errors_naive),rmse(errors_replay); assert b<a
    print('replay runs/steps',runs,N,'mean delay s',delays.mean()*dt,'naive/replay RMSE m',a,b,'final covariance',Pfinal,'final max difference',np.max(abs(ref-final)))

if __name__=='__main__':
    lever_arm(); replay(); print('PASS')
