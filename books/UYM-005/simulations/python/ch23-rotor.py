"""Synthetic voltage/current observer, PLL and saliency identification; not hardware."""
import math,csv,random
from pathlib import Path
R,L,PSI=.3,.0015,.045
TS=50e-6; WO=2500.; WP=100.; ZETA=.9

def wrap(x):return (x+math.pi)%(2*math.pi)-math.pi

def run(w,noise,seed):
    rng=random.Random(seed); ih=[0.,0.]; eh=[0.,0.]; theta=0.; integ=0.; rows=[]; errors=[]; valid=0
    n=round(.8/TS)
    for k in range(n):
        t=k*TS; a=.4+w*t; c,s=math.cos(a),math.sin(a)
        i=[-3*s,3*c]; di=[-3*w*c,-3*w*s]; e=[-PSI*w*s,PSI*w*c]
        v=[R*i[j]+L*di[j]+e[j]+rng.gauss(0,noise) for j in range(2)]
        im=[x+rng.gauss(0,.005) for x in i]
        residual=[im[j]-ih[j] for j in range(2)]
        # Euler update from old states; extended EMF model assumes locally constant e.
        ih=[ih[j]+TS*((v[j]-R*ih[j]-eh[j])/L+(2*WO-R/L)*residual[j]) for j in range(2)]
        eh=[eh[j]-TS*L*WO**2*residual[j] for j in range(2)]
        mag=math.hypot(*eh); good=mag>.5
        # Forward direction only; confidence gate is deliberately simple.
        if good:
            phase=math.atan2(-eh[0],eh[1]); err=wrap(phase-theta)
            integ+=TS*WP**2*err
            theta=wrap(theta+TS*(integ+2*ZETA*WP*err))
        delta=wrap(theta-(a+w*TS))
        if k>=n//2:
            valid+=good
            if good:errors.append(delta)
        if k%100==0:rows.append((t,w,a,theta,mag,int(good),delta))
    rms=math.sqrt(sum(x*x for x in errors)/len(errors)) if errors else None
    return rows,rms,valid/(n//2)

def saliency():
    ld,lq=.0012,.002; gd,gq=1/ld,1/lq; rows=[]; worst=0.
    for k in range(361):
        t=math.radians(k); c,s=math.cos(t),math.sin(t)
        gaa=gd*c*c+gq*s*s; gbb=gd*s*s+gq*c*c; gab=(gd-gq)*c*s
        est=.5*math.atan2(2*gab,gaa-gbb)
        err=.5*wrap(2*(est-t));worst=max(worst,abs(err))
        rows.append((k,gaa,gbb,gab,est,err))
    assert worst<1e-12
    return rows,worst

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    def save(name,header,rows):
        with (root/name).open('w',newline='') as f:
            wr=csv.writer(f);wr.writerow(header);wr.writerows(rows)
    results={}
    for w in (0.,5.,50.,200.):
        rows,rms,valid=run(w,.08,23);results[w]=(rms,valid)
        save(f'ch23-observer-{int(w)}.csv',('t_s','omega_e_rad_s','theta_true_start_rad','theta_est_end_rad','emf_norm_V','valid','angle_error_rad'),rows)
        print(w,'RMS deg',None if rms is None else math.degrees(rms),'valid fraction',valid)
    assert results[0.][1]==0 and results[5.][1]==0
    assert results[50.][1]>.99 and results[200.][1]>.99
    assert results[50.][0]<.1 and results[200.][0]<.25
    rows,err=saliency();save('ch23-saliency.csv',('angle_deg','Gaa_Hinv','Gbb_Hinv','Gab_Hinv','estimate_rad','error_mod_pi_rad'),rows)
    print('saliency max modulo pi error',err,'CSV rows',4*160+len(rows))
    print('PASS: observer confidence gate, moving-angle tracking and modulo-pi saliency')
if __name__=='__main__':main()
