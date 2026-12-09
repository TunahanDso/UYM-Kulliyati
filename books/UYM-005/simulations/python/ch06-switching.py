"""Synthetic half-bridge switching budget; not a hardware qualification."""
import csv
import math
from pathlib import Path

V, I, FS = 48., 15., 40000.
QGD, VG, VPL, RINT = 12e-9, 10., 4., 2.
VF, LS, CP = .9, 12e-9, 600e-12

def point(rg, dead_ns):
    r = RINT + rg
    ton = QGD*r/(VG-VPL)
    toff = QGD*r/VPL
    # Sequential hard-switch overlap model: fixed I during voltage ramps.
    e = .5*V*I*(ton+toff)
    dt = dead_ns*1e-9
    p_dead = 2*VF*I*dt*FS
    # Worst-case timing margins in this synthetic model, not actual hardware.
    margin = dt - (35e-9 + toff - 10e-9 + 15e-9)
    return rg,dead_ns,ton,toff,e,e*FS,p_dead,(e*FS+p_dead),margin

def main():
    rows=[point(rg,dt) for rg in range(1,21) for dt in range(20,301,10)]
    assert len(rows)==580
    for row in rows:
        rg,dt,ton,toff,e,ps,pd,pt,m=row
        assert math.isclose(e,.5*V*I*(ton+toff),rel_tol=1e-12)
        assert math.isclose(pt,ps+pd,rel_tol=1e-12)
    assert point(20,100)[5]>point(1,100)[5]
    assert point(5,300)[6]>point(5,20)[6]
    assert point(5,20)[-1]<0<point(5,100)[-1]
    # Ideal bootstrap charge budget; effective capacitance, no recharge within interval.
    q=45e-9+120e-6*20e-6+2e-9
    dv=q/220e-9
    assert math.isclose(dv*220e-9,q,rel_tol=1e-12)
    # LC resonance and single-event inductor energy, separate from switch losses.
    fr=1/(2*math.pi*math.sqrt(LS*CP)); el=LS*I*I/2
    assert math.isclose((2*math.pi*fr)**2*LS*CP,1,rel_tol=1e-12)
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    with (root/'ch06-switching-sweep.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('Rg_ext_ohm','dead_ns','ton_s','toff_s','Eoverlap_J','Poverlap_W','Pdead_W','Ppartial_W','timing_margin_s'));w.writerows(rows)
    for rg in (1,5,10,20): print(point(rg,100))
    print('bootstrap_droop_V',dv,'resonance_Hz',fr,'inductor_energy_J',el,'rows',len(rows))
    print('PASS: overlap, dead time, timing margin, charge and LC identities')
if __name__=='__main__': main()
