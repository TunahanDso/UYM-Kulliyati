"""UYM-009: ideal UART timing and RS-485 budget; no hardware certification."""
import math
from itertools import product

def frame(value, n=8, parity=None, stops=1):
    if not 0 <= value < (1 << n):
        raise ValueError('value')
    bits=[0]+[(value>>k)&1 for k in range(n)]
    if parity is not None:
        bits.append((sum(bits)&1) ^ int(parity=='odd'))
    return bits+[1]*stops

def sample(bits, ratio, phase=0):
    # ratio = TX baud / RX baud; phase in TX bit periods
    return [bits[i] if 0<=i<len(bits) else 1
            for i in (math.floor(phase+(k+.5)*ratio) for k in range(len(bits)))]

def pic_brg(fosc, target, divisor, width):
    ideal=fosc/(divisor*target)-1
    candidates={max(0,min((1<<width)-1,n)) for n in (math.floor(ideal),math.ceil(ideal))}
    n=min(candidates,key=lambda n:abs(fosc/(divisor*(n+1))-target))
    actual=fosc/(divisor*(n+1))
    return n,actual,actual/target-1

def bias(vcc,r,rt):
    return vcc*rt/(2*r+rt),vcc/(2*r+rt)

def transaction(req,res,baud,turn_us,prop_us=0):
    return (req+res)*10/baud+1e-6*(turn_us+2*prop_us)

def main():
    assert frame(0x53)==[0,1,1,0,0,1,0,1,0,1]
    assert frame(0x53,parity='even')[-2]==0
    assert frame(0x53,parity='odd')[-2]==1
    n,actual,err=pic_brg(8e6,9600,4,16)
    assert n==207 and math.isclose(actual,9615.384615384615)
    n2,a2,e2=pic_brg(8e6,115200,4,16)
    assert n2==16 and math.isclose(a2,117647.05882352941)
    checked=0
    for v,ratio,phase in product(range(256),(.98,1,1.02),(0,.0625)):
        bits=frame(v)
        assert sample(bits,ratio,phase)==bits
        checked+=1
    # Back-to-back next start exposes a late stop sample.
    assert math.floor(.0625+9.5*1.06)>=10
    vb,ib=bias(5,680,60)
    assert math.isclose(vb,0.2112676056338028)
    assert math.isclose(ib,0.00352112676056338)
    t=transaction(16,16,115200,100,0.2)
    assert math.isclose(t,0.002878177777777778)
    assert math.ceil(115200/10*.002)==24
    print(f'UART exhaustive cases: {checked}; PIC 9600: N={n}, actual={actual:.6f}, error={err*100:.6f}%')
    print(f'PIC 115200: N={n2}, actual={a2:.6f}, error={e2*100:.6f}%')
    print(f'Bias={vb:.9f} V; current={ib*1000:.6f} mA; transaction={t*1000:.6f} ms')
if __name__=='__main__':
    main()
