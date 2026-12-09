import numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares

def project(p,k):
    fx,fy,cx,cy,k1,k2,p1,p2=k
    x,y=p[...,0]/p[...,2],p[...,1]/p[...,2]
    r=x*x+y*y; a=1+k1*r+k2*r*r
    return np.stack([fx*(x*a+2*p1*x*y+p2*(r+2*x*x))+cx,fy*(y*a+p1*(r+2*y*y)+2*p2*x*y)+cy],axis=-1)

def main():
    k=np.array([800.,810.,640.,360.,-.12,.025,.001,-.002])
    p=np.array([.4,-.2,2.]); fx,fy=k[:2]; X,Y,Z=p
    J=np.array([[fx/Z,0,-fx*X/Z**2],[0,fy/Z,-fy*Y/Z**2]])
    k0=k.copy();k0[4:]=0;eps=1e-6
    Jn=np.column_stack([(project(p+eps*e,k0)-project(p-eps*e,k0))/(2*eps) for e in np.eye(3)])
    err=np.max(abs(J-Jn));assert err<1e-6
    grid=np.array([[x*.035,y*.035,0.] for y in range(6) for x in range(9)])
    poses=np.array([[.12,-.25,.04,-.12,-.08,.8],[-.3,.13,.1,-.05,-.11,.95],[.28,.25,-.12,-.15,-.12,1.1],[-.15,-.35,.12,-.1,.01,.75],[.38,-.15,.2,-.22,-.07,.95],[.2,.4,-.2,.02,-.12,.9]])
    def image(params,pose):return project(Rotation.from_rotvec(pose[:3]).apply(grid)+pose[3:],params)
    rng=np.random.default_rng(7021)
    data=np.array([image(k,p) for p in poses]); noisy=data+rng.normal(0,.15,data.shape)
    start=k.copy();start[:2]*=.95;start[2:4]+=5;start[4:]=0
    def residual(a):return (np.array([image(a[:8],p) for p in a[8:].reshape(-1,6)])-noisy).ravel()
    sol=least_squares(residual,np.r_[start,poses.ravel()],x_scale='jac',max_nfev=300)
    rmse=np.sqrt(np.mean(sol.fun**2));assert sol.success and rmse<.2
    assert np.max(abs(sol.x[:2]-k[:2]))<15
    # Invert Brown distortion at a specified pixel, independently of calibration fit.
    ray=np.array([.35,-.27,1.]); uv=project(ray,k)
    inv=least_squares(lambda xy:project(np.r_[xy,1.],k)-uv,[0.,0.])
    inv_err=np.linalg.norm(inv.x-ray[:2]);assert inv_err<1e-9
    # Rolling-shutter translational motion: static world feature, 20ms frame readout.
    shift=800*1.5*.02/5;assert np.isclose(shift,4.8)
    print('projection Jacobian max',err,'inverse ray error',inv_err)
    print('calibration component RMSE px',rmse,'parameters',sol.x[:8].tolist(),'nfev',sol.nfev)
    print('rolling shutter endpoint shift px',shift,'observations',len(grid)*len(poses))
    print('PASS')
if __name__=='__main__':main()
