"""Educational context and motion-permission model, not production safety logic."""
from itertools import product
from math import sqrt, isclose

def speed_limit(s, margin=.1, a=2., tau=.08):
    if a <= 0 or tau < 0 or margin < 0 or s < 0:
        raise ValueError("invalid parameter")
    if s < margin:
        return None
    return -a*tau + sqrt((a*tau)**2 + 2*a*(s-margin))

def barrier(s,v,margin=.1,a=2.,tau=.08):
    return s-margin-v*tau-v*v/(2*a)

def permit(mode, guard, valid, estop, access):
    return mode == "RUN" and guard and valid and not estop and not access

def transition(mode,event,conditions):
    if event in ("power_restore","violation"):
        return "STOP"
    if mode=="STOP" and event=="reset" and conditions:
        return "READY"
    if mode=="READY" and event=="start" and conditions:
        return "RUN"
    if mode=="READY" and event=="maintenance":
        return "MAINT"
    if mode=="MAINT" and event=="exit":
        return "STOP"
    return mode

def main():
    assert speed_limit(.09) is None
    assert isclose(speed_limit(.1),0.,abs_tol=1e-12)
    for s in [.1,.2,.4,.7,.8]:
        v=speed_limit(s)
        assert abs(barrier(s,v))<1e-12
        assert barrier(s,v+.01)<0
        print(f"s={s:.2f},v_limit={v:.6f}")
    count=0
    for mode,guard,valid,estop,access in product(["READY","RUN","STOP","MAINT"],*[ (False,True) for _ in range(4)]):
        p=permit(mode,guard,valid,estop,access)
        if p:
            assert (mode,guard,valid,estop,access)==("RUN",True,True,False,False)
            count+=1
    assert count==1
    assert transition("RUN","power_restore",True)=="STOP"
    assert transition("STOP","start",True)=="STOP"
    assert transition("STOP","reset",False)=="STOP"
    assert transition("STOP","reset",True)=="READY"
    assert transition("READY","start",False)=="READY"
    assert transition("READY","start",True)=="RUN"
    print("64 combinations checked; exactly one permits motion")
    print("6 restart/transition assertions checked")

if __name__=="__main__":
    main()
