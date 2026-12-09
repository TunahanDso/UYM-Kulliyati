"""UYM-007 active wave sensor lab; synthetic tests, NumPy required."""
import math
import numpy as np

def point(z):
    r,a,b=z
    return r*np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)])

def main():
    c=299792458.
    assert np.isclose(c*1e-9/2,.149896229)
    assert np.isclose(c/(2*20e6),7.49481145)
    z=np.array([20.,np.pi/6,.2])
    r,a,b=z
    J=np.array([[np.cos(b)*np.cos(a),-r*np.cos(b)*np.sin(a),-r*np.sin(b)*np.cos(a)],
                [np.cos(b)*np.sin(a),r*np.cos(b)*np.cos(a),-r*np.sin(b)*np.sin(a)],
                [np.sin(b),0,r*np.cos(b)]])
    eps=1e-6
    Jnum=np.column_stack([(point(z+eps*e)-point(z-eps*e))/(2*eps) for e in np.eye(3)])
    assert np.allclose(J,Jnum,atol=1e-8)
    print("LiDAR Jacobian max error",np.max(abs(J-Jnum)))
    # Static world plane, moving scanner, translation-only deskew.
    t=np.linspace(0,.1,101); world=np.c_[np.full(len(t),10.),np.linspace(-2,2,len(t)),np.zeros(len(t))]
    shift=np.c_[2*t,np.zeros(len(t)),np.zeros(len(t))]
    raw=world-shift; corrected=raw+shift
    assert np.allclose(corrected,world)
    print("Deskew raw/corrected max plane error",np.max(abs(raw[:,0]-10)),np.max(abs(corrected[:,0]-10)))
    B=1e9; fc=77e9; lam=c/fc; Tr=50e-6; M=128; N=256; fs=5.12e6; S=B/(N/fs)
    kr,kd=40,20
    x=np.exp(2j*np.pi*(kr*np.arange(N)[None,:]/N+kd*np.arange(M)[:,None]/M))
    peak=np.unravel_index(np.argmax(abs(np.fft.fftshift(np.fft.fft2(x),axes=0))),x.shape)
    assert peak==(M//2+kd,kr)
    R=kr*fs/N*c/(2*S); v=kd*lam/(2*M*Tr)
    print("Radar peak, range, velocity",peak,R,v)
    # Independent exponential power cells: ideal CA-CFAR.
    rng=np.random.default_rng(7011); K=32; pfa=1e-3; alpha=K*(pfa**(-1/K)-1)
    total=0; trials=200000
    for _ in range(20):
        training=rng.exponential(size=(10000,K)).mean(axis=1)
        test=rng.exponential(size=10000)
        total+=int(np.count_nonzero(test>alpha*training))
    observed=total/trials
    assert abs(observed-pfa)<5*math.sqrt(pfa*(1-pfa)/trials)
    print("CFAR alpha, false alarms, observed",alpha,total,observed)
    assert np.isclose(1500*.08/2,60) and np.isclose(10*.08/2,.4)
    assert np.isclose(1500/(2*20000),.0375)
    gamma=math.asin(1520/1480*.5)
    print("Sonar refraction degrees",math.degrees(gamma))
    # Four symmetric downward beams, 30 degrees from vertical.
    s=.5; zc=math.sqrt(1-s*s)
    U=np.array([[s,0,zc],[-s,0,zc],[0,s,zc],[0,-s,zc]])
    truth=np.array([.8,-.3,.1]); measurements=U@truth
    estimate=np.linalg.lstsq(U,measurements,rcond=None)[0]
    assert np.allclose(estimate,truth) and np.linalg.matrix_rank(U)==3
    assert all(np.linalg.matrix_rank(np.delete(U,i,axis=0))==3 for i in range(4))
    print("DVL estimate",estimate,"geometry diagonal",np.diag(np.linalg.inv(U.T@U)))
    print("PASS: all active wave sensor assertions")

if __name__=="__main__": main()
