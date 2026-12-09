"""Finite recovery budget and fencing model; not a physical safety controller."""
from itertools import product

MAX_CYCLES=4

def costs(n):
    if not 1<=n<=MAX_CYCLES: raise ValueError("cycle count")
    wait=2**n-2
    return 15+9*n+wait,300+200*n+5*wait

def budget(time,energy):
    """Integer seconds and hundredths of Wh."""
    if min(time,energy)<0: raise ValueError("negative budget")
    t,e,best=15,300,0
    for i in range(MAX_CYCLES):
        wait=0 if i==0 else 2**i
        t+=9+wait
        e+=200+5*wait
        if t>time or e>energy: break
        best=i+1
    return best

def activate(current,returned,valid,healthy,cleared,mutant=False):
    if len(current)!=4 or len(returned)!=4: raise ValueError("identity shape")
    indices=(0,1,3) if mutant else range(4)
    return all(current[i]==returned[i] for i in indices) and valid and healthy and cleared

def main():
    assert [costs(n) for n in range(1,5)]==[(24,500),(35,710),(48,930),(65,1170)]
    assert budget(46,900)==2
    assert budget(50,950)==3
    assert budget(23,1500)==0
    assert budget(100,499)==0
    count=0
    for t in range(101):
        for e in range(0,1501,10):
            expected=max((n for n in range(1,5) if costs(n)[0]<=t and costs(n)[1]<=e),default=0)
            assert budget(t,e)==expected
            count+=1
    current=(1,3,13,5)
    cases=accepted=mutant_accept=0
    for bits in product((False,True),repeat=7):
        returned=tuple(x if match else x-1 for x,match in zip(current,bits[:4]))
        result=activate(current,returned,*bits[4:])
        assert result==all(bits)
        accepted+=result
        mutant_accept+=activate(current,returned,*bits[4:],mutant=True)
        cases+=1
    assert (count,cases,accepted,mutant_accept)==(15251,128,1,2)
    print("PASS:",count,"budget pairs;",cases,"fencing cases")
    print("Reference accepted:",accepted,"mutant accepted:",mutant_accept)
if __name__=="__main__": main()
