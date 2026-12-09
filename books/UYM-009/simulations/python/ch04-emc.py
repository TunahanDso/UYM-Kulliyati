"""UYM-009 ch04: illustrative lumped EMC calculations, no hardware claims."""
import math
import csv
import sys

def close(a,b):
    assert math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12),(a,b)

def modes(va,vb,ia,ib):
    return va-vb,(va+vb)/2,(ia-ib)/2,ia+ib

def cmrr_error(vc,db):
    return abs(vc)*10**(-db/20)

def capacitive_step(v,cm,cv,r,t):
    return v*cm/(cm+cv)*math.exp(-t/(r*(cm+cv)))

def main():
    vd,vc,id_,ic=modes(7,3,.020,-.018)
    close(vd,4)
    close(vc,5)
    close(id_,.019)
    close(ic,.002)
    close(7*.020+3*(-.018),vd*id_+vc*ic)
    close(cmrr_error(5,80),.0005)
    close(cmrr_error(5,40),.05)
    close(abs(2.2e-12-2e-12)*48/20e-9*50,.024)
    close(capacitive_step(10,3e-12,27e-12,1000,0),1)
    close(capacitive_step(10,3e-12,27e-12,1000,30e-9),math.exp(-1))
    close(5e-9*100e6,.5)
    close(.02*5+10e-9*50e6,.6)
    close(2e-12*25e9,.05)
    close(100e-6+99e-6,199e-6)
    close(100e-6-99e-6,1e-6)
    close(12+.5*10+5e-9*1e9,22)
    close(20*10*10e-6,.002)
    close(1.2-.2-.30,.70)
    writer=csv.writer(sys.stdout)
    writer.writerow(["metric","value","unit"])
    writer.writerows([("cmrr_80dB",cmrr_error(5,80),"V"),("cmrr_40dB",cmrr_error(5,40),"V"),("coupling_mismatch",.024,"V"),("shared_ground",.6,"V"),("barrier_current",.05,"A"),("clamp_estimate",22,"V"),("pulse_energy",.002,"J"),("amplitude_margin",.7,"V")])
if __name__=="__main__":
    main()
