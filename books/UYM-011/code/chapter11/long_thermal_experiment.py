"""120 s extension of the Chapter 11 reference experiment."""
import csv
import math
from pathlib import Path
from reference import run, R0, K, B, RTH, V

def steady_rise(alpha):
    D=R0+K*K/B
    a=R0*alpha
    return 2*RTH*V*V/(D+math.sqrt(D*D+4*a*RTH*V*V))

def main():
    fixed,ef=run(.001,0.,120.)
    coupled,ec=run(.001,.0039,120.)
    coarse,ecoarse=run(.002,.0039,120.)
    assert ef<1e-6 and ec<1e-6
    assert abs(coupled[-1][4]-coarse[-1][4])<1e-5
    assert coupled[-1][2]<fixed[-1][2]
    assert steady_rise(.0039)<steady_rise(0.)
    output=Path(__file__).with_name("thermal_120s.csv")
    with output.open("w",newline="",encoding="utf8") as f:
        w=csv.writer(f)
        w.writerow(("time_s","constant_T_K","coupled_T_K","constant_omega_rad_s","coupled_omega_rad_s"))
        for a,b in zip(fixed[::100],coupled[::100]):
            w.writerow((a[0],a[4],b[4],a[2],b[2]))
    print("Final constant",fixed[-1])
    print("Final coupled",coupled[-1])
    print("Max residual",ef,ec,ecoarse)
    print("Steady temperature rise",steady_rise(0.),steady_rise(.0039))
if __name__=="__main__":
    main()
