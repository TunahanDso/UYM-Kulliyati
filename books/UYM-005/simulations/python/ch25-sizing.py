"""Synthetic geared servo sizing; periodic thermal fixed point and energy audit."""
import math,csv
from pathlib import Path
JL,JM,BL,BM,LOAD=.08,.001,.02,.0005,.8
KT,R0,ALPHA,TA,CT,RT=.27,.3,.00393,25.,100.,2.
LD,LQ,PSI,P=.0012,.002,.045,4
IMAX,VMAX,WMAX=8.,48/math.sqrt(3),150.
ETA_F,ETA_R=.9,.85
PERIOD=2.4

def trajectory(t):
    if .8<=t<1.2:return 2.,0.,0.
    if t>=2.:return 0.,0.,0.
    sign=1 if t<.8 else -1
    u=(t if sign==1 else t-1.2)/.8
    s=10*u**3-15*u**4+6*u**5
    return (2*s if sign==1 else 2-2*s),sign*2/.8*(30*u*u-60*u**3+30*u**4),sign*2/.8**2*(60*u-180*u*u+120*u**3)

def samples(n,h):
    for k in range(round(PERIOD/h)):
        t=(k+.5)*h;pos,w,a=trajectory(t)
        tl=JL*a+BL*w+LOAD;pl=tl*w
        # Motoring or backdriven gearbox, selected by OUTPUT power.
        tg=tl/(n*ETA_F) if pl>=0 else ETA_R*tl/n
        wm=n*w;tm=JM*n*a+BM*wm+tg;i=tm/KT
        gear=tg*wm-pl
        assert gear>=-1e-12
        yield t,pos,w,a,tl,wm,tm,i,gear

def thermal_step(x,p0,other,h):
    a=(ALPHA*p0-1/RT)/CT;b=(p0+other)/CT
    m=math.exp(a*h);c=b*h if a==0 else b*math.expm1(a*h)/a
    return m*x+c,m,c

def evaluate(n,h):
    data=list(samples(n,h));m,c=1.,0.
    for _,_,_,_,_,wm,_,i,_ in data:
        _,a,b=thermal_step(0,1.5*R0*i*i,BM*wm*wm,h);m,c=a*m,a*c+b
    if m>=1:return None
    x=c/(1-m);start=x;peak=x;mi=mv=mw=mt=0.;s2=ec=eg=eb=el=0.;rows=[]
    for t,pos,w,a,tl,wm,tm,i,gear in data:
        p0=1.5*R0*i*i;other=BM*wm*wm
        mid,_,_=thermal_step(x,p0,other,h/2);end,_,_=thermal_step(x,p0,other,h)
        r=R0*(1+ALPHA*mid);cu=1.5*r*i*i
        # Quasi-steady voltage only; no Lq diq/dt or transient margin.
        u=math.hypot(-P*wm*LQ*i,r*i+P*wm*PSI)
        pe=tm*wm+cu;mi=max(mi,abs(i));mv=max(mv,u);mw=max(mw,abs(wm));mt=max(mt,abs(tl))
        s2+=tm*tm*h;ec+=cu*h;eg+=gear*h;eb+=pe*h;el+=tl*w*h+other*h
        peak=max(peak,x,end);x=end
        rows.append((t,pos,w,wm,tl,tm,i,u,TA+mid,gear,pe))
    residual=eb-ec-eg-el
    assert abs(residual)<1e-8 and abs(x-start)<1e-8
    feasible=mi<=IMAX and mv<=VMAX and mw<=WMAX and TA+peak<=80 and mt<=5
    return dict(n=n,irms=math.sqrt(s2/PERIOD)/KT,peak_i=mi,peak_v=mv,peak_w=mw,peak_t=mt,peak_temp=TA+peak,copper=ec,gear=eg,net=eb,residual=residual,feasible=feasible,rows=rows)

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    results=[];diff=0.
    for k in range(10,201):
        n=k/10;a=evaluate(n,.004);b=evaluate(n,.002)
        assert a and b
        diff=max(diff,abs(a['net']-b['net']))
        results.append(b)
    assert diff<.02
    valid=[r for r in results if r['feasible']];assert valid
    best=min(valid,key=lambda r:r['net']);fields=[k for k in best if k!='rows']
    with (root/'ch25-ratios.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(fields);w.writerows([[r[k] for k in fields] for r in results])
    with (root/'ch25-cycle.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('t_s','load_pos_rad','load_speed_rad_s','motor_speed_rad_s','load_torque_Nm','motor_torque_Nm','iq_A','voltage_V','temperature_C','gear_loss_W','terminal_power_W'));w.writerows(best['rows'])
    for r in [results[0],results[40],best,results[90],results[-1]]:print({k:v for k,v in r.items() if k!='rows'})
    print('feasible count',len(valid),'range',valid[0]['n'],valid[-1]['n'],'energy refinement',diff,'max residual',max(abs(r['residual']) for r in results))
    print('PASS: gearbox passivity, periodic thermal closure, mechanical/electrical energy balance and refinement')
if __name__=='__main__':main()
