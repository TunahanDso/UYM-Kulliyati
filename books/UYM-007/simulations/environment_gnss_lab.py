import math
import numpy as np

def main():
    D,I=map(math.radians,[6,60]); B=50
    field=B*np.array([math.cos(I)*math.cos(D),math.cos(I)*math.sin(D),math.sin(I)])
    assert np.isclose(np.linalg.norm(field),50)
    assert np.isclose(math.atan2(field[1],field[0]),D)
    A=np.array([[1.2,.1,0],[0,.8,.05],[0,0,1.1]]); b=np.array([12,-8,5])
    raw=A@field+b; corrected=np.linalg.solve(A,raw-b)
    assert np.allclose(corrected,field)
    R=287.05; g=9.80665; T=288.15; p0=101325; p=100000
    h=R*T/g*math.log(p0/p)
    assert np.isclose(p0*math.exp(-g*h/(R*T)),p)
    dp=100; dh=R*T/g*math.log(p0/(p0-dp))
    print('magnetic field uT',field,'height m',h,'100 Pa height m',dh)
    # Synthetic Earth-centred positions, all line-of-sight satellites above local horizon.
    u=np.array([[1,0,0],[.45,.893,0],[.45,-.893,0],[.55,0,.835],[.55,0,-.835],[.8,.424,.424]])
    u/=np.linalg.norm(u,axis=1)[:,None]
    truth=np.array([6378137.,100.,-50.]); clock=75.
    sat=truth+22e6*u; z=np.linalg.norm(sat-truth,axis=1)+clock
    state=np.r_[truth+[500.,-400.,300.],0.]
    for k in range(10):
        d=state[:3]-sat; r=np.linalg.norm(d,axis=1); H=np.c_[d/r[:,None],np.ones(len(r))]
        dx=np.linalg.lstsq(H,z-r-state[3],rcond=None)[0];state+=dx
        if np.linalg.norm(dx)<1e-6: break
    assert np.linalg.norm(state[:3]-truth)<1e-6 and abs(state[3]-clock)<1e-6
    Q=np.linalg.inv(H.T@H); pdop=np.sqrt(np.trace(Q[:3,:3])); gdop=np.sqrt(np.trace(Q))
    assert np.isclose(gdop**2,pdop**2+Q[3,3]); print('GNSS iterations',k+1,'position error',np.linalg.norm(state[:3]-truth),'clock m',state[3],'PDOP',pdop,'GDOP',gdop)
    assert np.linalg.matrix_rank(np.tile(H[0],(6,1)))==1
    lam=299792458/1575.42e6; print('L1 wavelength m',lam,'100 ns range m',299792458*1e-7)
    assert abs(lam-.1902936728)<1e-9
    print('PASS: magnetic calibration, barometric inverse, GNSS least squares, DOP, degeneracy, wavelength')
if __name__=='__main__': main()
