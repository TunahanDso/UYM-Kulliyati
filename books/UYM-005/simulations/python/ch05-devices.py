"""Synthetic two-switch comparison, not device qualification. Python 3 standard library."""
import csv
import math
from pathlib import Path

TA, RTH, DUTY, I = 40., 12., .5, 15.
# label, R25 (ohm), alpha (1/K), switching energy per cycle (J)
DEVICES = [('A', .008, .004, 40e-6), ('B', .014, .003, 12e-6)]

def point(device, fs, current=I, ambient=TA, rth=RTH):
    name, r25, alpha, esw = device
    p25 = DUTY*current**2*r25
    gain = rth*p25*alpha
    if gain >= 1:
        raise ValueError('no stable fixed point in this linear thermal model')
    tj = (ambient+rth*(p25*(1-25*alpha)+fs*esw))/(1-gain)
    pc = p25*(1+alpha*(tj-25))
    ps = fs*esw
    assert math.isclose(tj,ambient+rth*(pc+ps),rel_tol=1e-12)
    return name,fs,current,ambient,rth,tj,pc,ps,pc+ps,gain

def main():
    rows=[point(d,f) for d in DEVICES for f in range(5000,100001,1000)]
    a,b=DEVICES
    assert point(a,5000)[8]<point(b,5000)[8]
    assert point(a,100000)[8]>point(b,100000)[8]
    for d in DEVICES:
        assert point(d,100000)[5]>point(d,5000)[5]
        assert point(d,20000,ambient=50)[5]>point(d,20000)[5]
        assert point(d,20000,rth=6)[5]<point(d,20000)[5]
    lo,hi=5000.,100000.
    for _ in range(60):
        mid=(lo+hi)/2
        if point(a,mid)[8]<point(b,mid)[8]: lo=mid
        else: hi=mid
    fc=(lo+hi)/2
    assert math.isclose(point(a,fc)[8],point(b,fc)[8],rel_tol=1e-12)
    try: point(a,20000,current=100)
    except ValueError: pass
    else: raise AssertionError('unstable thermal model not rejected')
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    with (root/'ch05-loss-sweep.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('candidate','fs_Hz','current_A','ambient_C','Rth_K_W','Tj_C','Pcond_W','Psw_W','Ptotal_W','thermal_gain'));w.writerows(rows)
    for f in (5000,20000,50000,100000):
        for d in DEVICES: print(point(d,f))
    print('crossover_Hz',fc,'rows',len(rows));print('PASS: balance, frequency, cooling, ambient, crossover, invalid gain')
if __name__=='__main__':main()
