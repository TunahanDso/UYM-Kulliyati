"""UYM-009 ch08: ideal edge events and lumped I2C electrical budget."""
import math
from itertools import product

def spi_exchange(mode, tx, rx, width=8):
    """Ideal two-shift-register model; returns sampled words and edge trace."""
    if mode not in range(4) or not all(0<=x<1<<width for x in (tx,rx)):
        raise ValueError("mode or word")
    cpol,cpha=divmod(mode,2)
    txbits=[(tx>>i)&1 for i in reversed(range(width))]
    rxbits=[(rx>>i)&1 for i in reversed(range(width))]
    mosi,miso=(txbits[0],rxbits[0]) if cpha==0 else (0,0)
    received_master=received_target=0
    events=[]
    for i in range(width):
        for leading in (True,False):
            level=1-cpol if leading else cpol
            capture=leading==(cpha==0)
            if not capture:
                j=i if cpha else i+1
                if j<width: mosi,miso=txbits[j],rxbits[j]
            if capture:
                received_master=(received_master<<1)|miso
                received_target=(received_target<<1)|mosi
            events.append((level,capture,mosi,miso))
    return received_master,received_target,events

def pullup(vdd,vol,iol,cap,tr):
    if not (vdd>vol>=0 and iol>0 and cap>0 and tr>0):
        raise ValueError("physical parameters")
    return (vdd-vol)/iol,tr/(math.log(7/3)*cap)

def rise(r,c):
    return math.log(7/3)*r*c

def arb(a,b,width=8):
    for i in reversed(range(width)):
        x,y=(a>>i)&1,(b>>i)&1
        if x!=y:
            return ("A" if x==0 else "B",width-1-i)
    return ("tie",None)

def main():
    count=0
    for mode,tx,rx in product(range(4),range(256),(0,0x55,0xaa,0xff)):
        master,target,events=spi_exchange(mode,tx,rx)
        assert (master,target)==(rx,tx)
        assert len(events)==16 and sum(e[1] for e in events)==8
        cpol,cpha=divmod(mode,2)
        assert all(e[0]==(cpol if cpha else 1-cpol) for e in events if e[1])
        count+=1
    lo,hi=pullup(3.3,.4,.003,200e-12,300e-9)
    assert math.isclose(lo,966.6666666666666)
    assert 1770<hi<1771
    assert rise(1500,200e-12)<300e-9
    assert rise(1575,220e-12)<300e-9
    assert (3.465-.4)/1425<.003
    assert pullup(3.3,.4,.003,400e-12,300e-9)[0]>pullup(3.3,.4,.003,400e-12,300e-9)[1]
    assert ((0x68<<1)|0,(0x68<<1)|1)==(0xd0,0xd1)
    assert math.isclose(9*(14+3)/400000,382.5e-6)
    assert math.isclose(15*8/8e6,15e-6)
    assert arb(0xa4,0xa0)==("B",5)
    assert arb(0x55,0x55)==("tie",None)
    assert math.isclose(1/(2*58e-9),8620689.655172413)
    print(f"SPI cases={count}; edge checks={count*3}")
    print(f"Pull-up range={lo:.6f}..{hi:.6f} ohm; nominal rise={rise(1500,200e-12)*1e9:.6f} ns")
    print(f"Worst rise={rise(1575,220e-12)*1e9:.6f} ns; worst sink={(3.465-.4)/1425*1000:.6f} mA")
if __name__=="__main__":
    main()
