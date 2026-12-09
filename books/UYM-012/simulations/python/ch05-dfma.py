"""UYM-012 chapter 5: synthetic DFMA calculations."""
import math

def milling(vc,d,z,fz,ap,ae,length,kc):
    if min(vc,d,z,fz,ap,ae,length,kc)<=0:
        raise ValueError('positive inputs required')
    n=1000*vc/(math.pi*d)
    vf=n*z*fz
    return n,vf,60*length/vf,ap*ae*vf/1000,ap*ae*vf*kc/60e6

def deflection(force,length,diameter,E):
    if min(length,diameter,E)<=0 or force<0:
        raise ValueError('invalid beam inputs')
    return force*length**3/(3*E*math.pi*diameter**4/64)

def dfa(nmin,time):
    if nmin<0 or time<=0:
        raise ValueError('invalid assembly inputs')
    return 3*nmin/time

def process_cost(f,c,y,g):
    if min(f,c,g)<0 or not 0<y<=1:
        raise ValueError('invalid process inputs')
    return f+c*g/y

def crossover(a,b):
    fa,ca,ya=a; fb,cb,yb=b
    slope=ca/ya-cb/yb
    return None if slope==0 else (fb-fa)/slope

def critical_path(tasks):
    done={}; remaining=dict(tasks)
    if any(duration<0 for duration,_ in tasks.values()):
        raise ValueError('negative duration')
    while remaining:
        ready=[k for k,(_,pred) in remaining.items() if all(p in done for p in pred)]
        if not ready:
            raise ValueError('cycle or missing predecessor')
        for k in ready:
            duration,pred=remaining.pop(k)
            done[k]=duration+max((done[p] for p in pred),default=0)
    return max(done.values(),default=0)

if __name__=='__main__':
    n,vf,t,q,p=milling(150,10,4,.04,2,5,360,800)
    assert math.isclose(n,15000/math.pi)
    assert math.isclose(vf,n*.16)
    assert math.isclose(t,360*60/vf)
    assert math.isclose(q,vf*.01)
    assert math.isclose(p, q*800/60000)
    delta=deflection(50,.03,.01,600e9)
    assert math.isclose(deflection(50,.06,.01,600e9)/delta,8)
    assert math.isclose(dfa(2,112),6/112)
    assert math.isclose(dfa(2,48),.125)
    tasks={'A':(10,()),'B':(18,()),'C':(20,('A','B')),'D':(15,()),'E':(12,('C','D')),'F':(14,('E',))}
    assert sum(d for d,_ in tasks.values())==89
    assert critical_path(tasks)==64
    tasks['D']=(60,())
    assert critical_path(tasks)==86
    a=(40000,180,.98); b=(280000,75,.92)
    g=crossover(a,b)
    assert math.isclose(process_cost(*a,g),process_cost(*b,g))
    assert process_cost(*a,1000)<process_cost(*b,1000)
    assert process_cost(*a,5000)>process_cost(*b,5000)
    print('milling',n,vf,t,q,p)
    print('deflection um',delta*1e6,deflection(50,.06,.01,600e9)*1e6)
    print('DFA',dfa(2,112),dfa(2,48))
    print('crossover',g,'exercise',crossover(a,(280000,75,.80)))
    print('costs',[(x,process_cost(*a,x),process_cost(*b,x)) for x in (1000,5000)])
    print('exercise milling',milling(150,10,4,.05,2,5,360,800))
    print('All assertions passed.')
