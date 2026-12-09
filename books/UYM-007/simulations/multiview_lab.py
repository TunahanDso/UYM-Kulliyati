import numpy as np
import cv2 as cv

def main():
    rng=np.random.default_rng(7025);cv.setRNGSeed(7025);cv.setNumThreads(1)
    f=800.;B=.2;sd=.25;n=100000
    for Z in [2.,5.,10.,20.]:
        d=f*B/Z;dn=d+rng.normal(0,sd,n); zh=f*B/dn
        pred=Z*Z/(f*B)*sd; actual=np.std(zh-Z)
        assert abs(actual/pred-1)<.03
        print('stereo',Z,'pred',pred,'observed',actual)
    K=np.array([[800.,0,640],[0,800,360],[0,0,1.]])
    X=rng.uniform([-1,-.7,3],[1,.7,8],(200,3))
    rv=np.array([.07,-.12,.04]);t=np.array([-.3,.02,.05]);R=cv.Rodrigues(rv)[0]
    def proj(X):
        p=X@K.T;return p[:,:2]/p[:,2:]
    a=proj(X);b=proj(X@R.T+t)
    P1=K@np.c_[np.eye(3),np.zeros(3)];P2=K@np.c_[R,t]
    q=cv.triangulatePoints(P1,P2,a.T,b.T);Y=(q[:3]/q[3]).T
    err=np.max(np.linalg.norm(Y-X,axis=1));assert err<1e-10
    tx=np.array([[0,-t[2],t[1]],[t[2],0,-t[0]],[-t[1],t[0],0]])
    F=np.linalg.inv(K).T@tx@R@np.linalg.inv(K)
    ah=np.c_[a,np.ones(len(a))];bh=np.c_[b,np.ones(len(b))]
    ep=np.max(abs(np.einsum('ni,ij,nj->n',bh,F,ah)));assert ep<1e-12
    print('triangulation max m',err,'epipolar max',ep)
    noisy=b+rng.normal(0,.5,b.shape);bad=rng.choice(len(X),40,replace=False);noisy[bad]=rng.uniform([0,0],[1280,720],(40,2))
    ok,rhat,that,inliers=cv.solvePnPRansac(X,noisy,K,None,iterationsCount=300,reprojectionError=2.,confidence=.999,flags=cv.SOLVEPNP_EPNP)
    assert ok and len(inliers)>145
    rhat,that=cv.solvePnPRefineLM(X[inliers.ravel()],noisy[inliers.ravel()],K,None,rhat,that)
    dr=cv.Rodrigues(cv.Rodrigues(rhat)[0]@R.T)[0];rot=np.linalg.norm(dr)*180/np.pi;trans=np.linalg.norm(that.ravel()-t)
    assert rot<.2 and trans<.02
    print('PnP inliers',len(inliers),'rotation deg',rot,'translation m',trans,'false inliers',len(set(inliers.ravel())&set(bad)))
    print('OpenCV',cv.__version__,'PASS')
if __name__=='__main__':main()
