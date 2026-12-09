"""UYM-012 chapter 3: synthetic decision calculations, not product qualification."""
import math

def mitigation(cost, p0, p1, loss):
    if not 0 <= p1 <= p0 <= 1 or min(cost, loss) < 0:
        raise ValueError("invalid risk inputs")
    return p0*loss, cost+p1*loss, (p0-p1)*loss-cost

def information(prior, gain, loss, sensitivity, specificity, test_cost):
    if any(not 0 <= p <= 1 for p in (prior,sensitivity,specificity)):
        raise ValueError("invalid probability")
    if min(gain,loss,test_cost)<0:
        raise ValueError("negative cost")
    u_pos=prior*sensitivity
    n_pos=(1-prior)*(1-specificity)
    u_neg=prior*(1-sensitivity)
    n_neg=(1-prior)*specificity
    base=max(0,prior*gain-(1-prior)*loss)
    perfect=prior*gain
    sample=max(0,u_pos*gain-n_pos*loss)+max(0,u_neg*gain-n_neg*loss)
    return dict(base=base,evpi=perfect-base,evsi=sample-base,
                net_evsi=sample-base-test_cost,
                posterior_positive=u_pos/(u_pos+n_pos) if u_pos+n_pos else None,
                posterior_negative=u_neg/(u_neg+n_neg) if u_neg+n_neg else None)

def zero_failure_sample(target, alpha=.05):
    if not 0<target<1 or not 0<alpha<1:
        raise ValueError("invalid probability")
    return math.ceil(math.log(alpha)/math.log1p(-target))

def capacity(times, hours=8, availability=.85, yield_=.94):
    if not times or min(times)<=0 or hours<=0 or not 0<=availability<=1 or not 0<=yield_<=1:
        raise ValueError("invalid capacity inputs")
    return hours*3600*availability*yield_/max(times)

if __name__=="__main__":
    before,after,net=mitigation(60000,.35,.08,300000)
    assert math.isclose(before,105000) and math.isclose(after,84000)
    assert math.isclose(net,21000)
    i=information(.7,180000,260000,.9,.8,20000)
    for key,value in {"base":48000,"evpi":78000,"evsi":49800,"net_evsi":29800}.items():
        assert math.isclose(i[key],value)
    assert math.isclose(i["posterior_positive"],.63/.69)
    assert math.isclose(i["posterior_negative"],.07/.31)
    assert zero_failure_sample(.01)==299
    assert zero_failure_sample(.02)==149
    assert math.isclose(capacity([55,72,65]),319.6)
    assert math.isclose(capacity([55,60,65]),354.01846153846154)
    assert math.isclose(information(.5,180000,260000,.9,.8,20000)["evpi"],90000)
    print("risk",before,after,net)
    print("information",i)
    print("sample sizes",zero_failure_sample(.01),zero_failure_sample(.02))
    print("capacity",capacity([55,72,65]),capacity([55,60,65]))
    print("max bottleneck for 350",28800*.85*.94/350)
    print("All numerical assertions passed.")
