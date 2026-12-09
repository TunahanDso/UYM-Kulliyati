"""Synthetic steady mission budgets and twin-thruster allocation. No hardware data."""
import csv,math
from pathlib import Path
VOC,RB,AH,RES,IMAX=48.,.12,20.,.2,6.
AUX,DIST,ETA=25.,1000.,.8
DRAG,KT,KQ=12.,.02,.0004
A=4*math.pi*KQ*(DRAG/(2*KT))**1.5/ETA

def battery(p):
    disc=VOC*VOC-4*RB*p
    if disc<0:return None
    i=2*p/(VOC+math.sqrt(disc));v=VOC-RB*i
    assert abs(v*i-p)<1e-10
    return i,v

def budget(legs):
    duration=terminal=chemical=heat=brake=peak=0.
    for t,p,pbr in legs:
        b=battery(p)
        if b is None:return None
        i,v=b;duration+=t;terminal+=p*t;chemical+=VOC*i*t;heat+=RB*i*i*t;peak=max(peak,i);brake+=pbr*t
    assert abs(chemical-terminal-heat)<1e-7
    return duration,terminal/3600,chemical/3600,heat/3600,peak,brake/3600,peak<=IMAX and chemical/3600<=VOC*AH*(1-RES)

def sea(u,c):
    if u<=abs(c):return None
    n=math.sqrt(DRAG/(2*KT))*u
    thrust=2*KT*n*n;shaft=4*math.pi*KQ*n**3
    assert abs(thrust-DRAG*u*u)<1e-10 and shaft>=thrust*u
    p=AUX+shaft/ETA
    return budget([(DIST/(u+c),p,0.),(DIST/(u-c),p,0.)])

def land(v,grade):
    legs=[]
    for g in (grade,-grade):
        # grade is angle in radians, constant signed slope per leg
        f=40*9.81*(.025*math.cos(g)+math.sin(g))+.6*v*v
        legs.append((DIST/v,AUX+max(0.,f*v)/ETA,max(0.,-f*v)))
    return budget(legs)

def allocate(f,m,d=.6,limit=30.):
    left=f/2+m/d;right=f/2-m/d
    scale=min(1.,limit/max(abs(left),abs(right),1e-15))
    l,r=left*scale,right*scale
    assert max(abs(l),abs(r))<=limit+1e-10
    assert abs(l+r-scale*f)<1e-10 and abs(d*(l-r)/2-scale*m)<1e-10
    return l,r,scale

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    rows=[]
    for kind,envs,fn in [('sea',(0.,.4,.8),sea),('land',(0.,.04),land)]:
        for env in envs:
            best=[]
            for k in range(30,201):
                u=k/100;b=fn(u,env)
                if b is None:continue
                rows.append((kind,env,u,*b))
                if b[-1]:best.append((u,b))
            u,b=min(best,key=lambda x:x[1][2]);print(kind,env,'best',u,b,'feasible',len(best),'at1.5',fn(1.5,env))
            assert b[-1]
            if kind=='sea' and env==0:
                ideal=(AUX/(2*A))**(1/3);print('ideal optimum',ideal,'A',A);assert abs(u-ideal)<.04
    with (root/'ch31-mission.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('kind','current_m_s_or_slope_rad','speed_m_s','duration_s','terminal_Wh','chemical_Wh','battery_heat_Wh','peak_current_A','mechanical_brake_Wh','feasible'));w.writerows(rows)
    n=0
    for f in range(-80,81,4):
        for m in range(-30,31,2):allocate(f,m);n+=1
    print('allocation',n,allocate(50,12),'mission rows',len(rows),'PASS')
if __name__=='__main__':main()
