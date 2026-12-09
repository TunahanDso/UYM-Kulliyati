import numpy as np
import cv2 as cv
from scipy.ndimage import gaussian_filter, binary_opening, binary_closing

def main():
    rng=np.random.default_rng(7023)
    cv.setNumThreads(1)
    cv.setRNGSeed(7023)
    clean=np.zeros((256,256));clean[:,128:]=1
    noisy=clean+rng.normal(0,.12,clean.shape)
    smooth=gaussian_filter(noisy,1.2)
    roi=np.s_[:,10:110]
    raw_std=noisy[roi].std();smooth_std=smooth[roi].std()
    assert smooth_std<raw_std*.4
    edge=np.argmax(np.abs(np.diff(smooth.mean(axis=0))))+1
    assert abs(edge-128)<=1
    mask=np.zeros((64,64),bool);mask[16:48,16:48]=1;mask[4,4]=1;mask[30,30]=0
    opened=binary_opening(mask,structure=np.ones((3,3),bool))
    closed=binary_closing(opened,structure=np.ones((3,3),bool))
    assert not closed[4,4] and closed[30,30] and closed.sum()==1024
    img=np.full((480,640),35,np.uint8)
    for _ in range(240):
        x,y=rng.integers([25,25],[615,455]);r=int(rng.integers(3,11));v=int(rng.integers(80,255))
        cv.circle(img,(int(x),int(y)),r,v,int(rng.choice([-1,1,2])))
    for i in range(12):
        cv.putText(img,str(i),(35+47*i,220+80*(i%2)),cv.FONT_HERSHEY_SIMPLEX,.65,220,2)
    M=cv.getRotationMatrix2D((320,240),12,.95);M[:,2]+=[13,-8]
    warped=cv.warpAffine(img,M,(640,480))
    for name,det,norm in [('SIFT',cv.SIFT_create(nfeatures=1200),cv.NORM_L2),('ORB',cv.ORB_create(nfeatures=1200),cv.NORM_HAMMING)]:
        a,da=det.detectAndCompute(img,None);b,db=det.detectAndCompute(warped,None)
        pairs=cv.BFMatcher(norm).knnMatch(da,db,k=2)
        matches=[p[0] for p in pairs if len(p)==2 and p[0].distance<.75*p[1].distance]
        src=np.array([a[m.queryIdx].pt for m in matches]);dst=np.array([b[m.trainIdx].pt for m in matches])
        pred=src@M[:,:2].T+M[:,2];err=np.linalg.norm(pred-dst,axis=1)
        correct=err<=3
        assert len(matches)>30 and np.isfinite(err).all()
        print(name,'keypoints',len(a),len(b),'matches',len(matches),'correct',int(correct.sum()),'median px',np.median(err),'80% quality target',bool(correct.mean()>.8))
    print('OpenCV',cv.__version__,'flat noise',raw_std,smooth_std,'edge',edge,'mask area',closed.sum())
    print('PASS')
if __name__=='__main__':main()
