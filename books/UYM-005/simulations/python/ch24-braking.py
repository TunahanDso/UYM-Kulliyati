"""Synthetic braking energy allocation; averaged DC link, not hardware."""
import csv,math
from pathlib import Path
J,W0,DEC,C,V0,ETA=0.1,100.,50.,.02,48.,.9
E0=.5*C*V0**2; EON=.5*C*52**2; RBR=4.; G=100.; T=W0/DEC

def run(mode,h):
    accept={'battery':300.,'chopper':0.,'blend':150.,'friction':0.,'unsunk':0.}[mode]
    chopper=mode in ('battery','chopper'); blend=mode in ('blend','friction')
    x=[E0,0.,0.]; em=el=0.; peak=V0; res=0.; rows=[]
    def rhs(z,p):
        e=z[0]; pb=min(accept,max(0.,p+G*(e-E0)))
        pr=min(2*max(e,0.)/(C*RBR),G*max(e-EON,0.)) if chopper else 0.
        return [p-pb-pr,pb,pr]
    def add(a,b,s):return [u+s*v for u,v in zip(a,b)]
    for k in range(round(T/h)+1):
        t=k*h; w=max(0.,W0-DEC*t); e,eb,er=x; v=math.sqrt(2*e/C)
        residual=.5*J*(W0**2-w*w)-em-el-eb-er-(e-E0)
        res=max(res,abs(residual));peak=max(peak,v)
        if k%round(.01/h)==0:rows.append((t,w,v,eb,er,em,el,residual))
        if k==round(T/h):break
        wm=w-DEC*h/2; pm=J*DEC*wm
        p=min(ETA*pm,accept) if blend else ETA*pm
        em+=h*(pm-p/ETA);el+=h*(p/ETA-p)
        a=rhs(x,p);b=rhs(add(x,a,h/2),p);c=rhs(add(x,b,h/2),p);d=rhs(add(x,c,h),p)
        x=[u+h*(aa+2*bb+2*cc+dd)/6 for u,aa,bb,cc,dd in zip(x,a,b,c,d)]
    assert res<1e-8
    return rows,(peak,x[1],x[2],em,el,x[0]-E0,res)

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    stats={}
    for mode in ('battery','chopper','blend','friction','unsunk'):
        a,sa=run(mode,.0002);b,s=run(mode,.0001);stats[mode]=s
        diff=max(abs(u[2]-v[2]) for u,v in zip(a,b));assert diff<.005
        assert abs(s[6])<1e-8
        with (root/f'ch24-{mode}.csv').open('w',newline='') as f:
            wr=csv.writer(f);wr.writerow(('time_s','speed_rad_s','bus_V','battery_terminal_J','resistor_J','mechanical_brake_J','conversion_loss_J','energy_residual_J'));wr.writerows(b)
        print(mode,tuple(round(v,10) for v in s),'refinement V',diff)
    assert abs(stats['unsunk'][0]-math.sqrt(V0**2+2*ETA*.5*J*W0**2/C))<1e-8
    assert stats['chopper'][0]<60 and stats['battery'][0]<60
    assert abs(stats['blend'][0]-V0)<1e-8 and abs(stats['friction'][3]-500)<1e-8
    print('PASS: energy closure, analytic unsunk peak, allocation, voltage refinement')
if __name__=='__main__':main()
