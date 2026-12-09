import numpy as np
import cv2 as cv
from scipy.spatial import cKDTree

def main():
    rng=np.random.default_rng(7027); cv.setNumThreads(1);cv.setRNGSeed(7027)
    img=np.zeros((480,640),np.uint8)
    for _ in range(350):
        x,y=rng.integers([30,30],[610,450]); cv.circle(img,(int(x),int(y)),int(rng.integers(3,9)),int(rng.integers(80,255)),-1)
    img=cv.GaussianBlur(img,(5,5),.8)
    shift=np.array([7.3,-4.6]); A=np.c_[np.eye(2),shift]
    nxt=cv.warpAffine(img,A,(640,480))
    p=cv.goodFeaturesToTrack(img,400,.01,8)
    q,s,_=cv.calcOpticalFlowPyrLK(img,nxt,p,None,winSize=(21,21),maxLevel=3)
    back,sb,_=cv.calcOpticalFlowPyrLK(nxt,img,q,None,winSize=(21,21),maxLevel=3)
    valid=(s.ravel()>0)&(sb.ravel()>0)&(np.linalg.norm((back-p).reshape(-1,2),axis=1)<.5)
    err=np.linalg.norm((q-p).reshape(-1,2)[valid]-shift,axis=1)
    assert valid.sum()>200 and np.median(err)<.15 and np.quantile(err,.95)<.5
    print('flow',len(p),int(valid.sum()),np.median(err),np.quantile(err,.95))
    # Planar PCA, truth z=0.2x-0.3y+1, additive vertical noise.
    xy=rng.uniform(-1,1,(10000,2)); z=.2*xy[:,0]-.3*xy[:,1]+1+rng.normal(0,.005,len(xy)); pts=np.c_[xy,z]
    truth=np.array([-.2,.3,1.]);truth/=np.linalg.norm(truth)
    C=np.cov(pts,rowvar=False,bias=True);vals,vecs=np.linalg.eigh(C);normal=vecs[:,0];angle=np.degrees(np.arccos(np.clip(abs(normal@truth),0,1)))
    assert angle<.1
    tree=cKDTree(pts); _,ids=tree.query(pts[::100],k=50)
    local=[]
    for idx in ids:
        _,V=np.linalg.eigh(np.cov(pts[idx],rowvar=False,bias=True));local.append(np.degrees(np.arccos(np.clip(abs(V[:,0]@truth),0,1))))
    print('plane',angle,'eigenvalues',vals,'local median/p95',np.median(local),np.quantile(local,.95))
    h=.1; key=np.floor(pts/h).astype(np.int64); keys,inv=np.unique(key,axis=0,return_inverse=True); count=np.bincount(inv)
    centers=np.stack([np.bincount(inv,weights=pts[:,i])/count for i in range(3)],axis=1)
    assert count.sum()==len(pts) and np.all(np.floor(centers/h)==keys)
    maxerr=np.max(np.linalg.norm(pts-centers[inv],axis=1));assert maxerr<=np.sqrt(3)*h
    print('voxel',len(pts),len(keys),'max displacement',maxerr)
    # Projection velocity for a static point in a moving camera: pure translation.
    X=np.array([.4,-.2,4.]);v=np.array([.3,.1,.2]);dt=1e-6
    project=lambda x:800*x[:2]/x[2]
    u=X[:2]/X[2]; pred=800*(-v[:2]+u*v[2])/X[2]
    actual=(project(X-v*dt)-project(X))/dt
    assert np.max(abs(pred-actual))<1e-5
    print('motion field',pred,actual)
    print('OpenCV',cv.__version__,'PASS')
if __name__=='__main__':main()
