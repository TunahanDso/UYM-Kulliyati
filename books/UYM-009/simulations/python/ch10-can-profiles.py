"""UYM-009 ch10: CAN FD budgets and CANopen/J1939 field models."""
from itertools import product
from math import ceil, isclose

DLC = (0,1,2,3,4,5,6,7,8,12,16,20,24,32,48,64)
STATES = ((0x004f,0x0000,'not_ready'),(0x004f,0x0040,'disabled'),
          (0x006f,0x0021,'ready'),(0x006f,0x0023,'switched_on'),
          (0x006f,0x0027,'enabled'),(0x006f,0x0007,'quick_stop'),
          (0x004f,0x000f,'fault_reaction'),(0x004f,0x0008,'fault'))

def fd_length(n):
    if not 0 <= n <= 64: raise ValueError('payload')
    return next((i,v) for i,v in enumerate(DLC) if v>=n)

def fd_budget(n, nominal, data):
    if not 0 < nominal <= data: raise ValueError('rates')
    _,n=fd_length(n)
    crc, fixed=(17,6) if n<=16 else (21,7)
    slow=34
    fast=5+8*n+ceil((5+8*n)/4)+4+crc+fixed
    return slow,fast,slow/nominal+fast/data

def decode_state(status):
    return next((name for mask,val,name in STATES if status&mask==val),'unknown')

def pdo_mapping(index,sub,width):
    if not (0<=index<=65535 and 0<=sub<=255 and 1<=width<=64):
        raise ValueError('mapping')
    return index<<16 | sub<<8 | width

def j1939_decode(identifier):
    if not 0<=identifier<1<<29: raise ValueError('29-bit identifier')
    priority=(identifier>>26)&7
    page=(identifier>>24)&3
    pf=(identifier>>16)&255
    ps=(identifier>>8)&255
    sa=identifier&255
    return priority,(page<<16)|(pf<<8)|(ps if pf>=240 else 0),sa,(ps if pf<240 else None)

def j1939_encode(priority,pgn,sa,dest=None):
    if not (0<=priority<=7 and 0<=pgn<1<<18 and 0<=sa<=255):
        raise ValueError('field range')
    pf=(pgn>>8)&255
    if pf<240:
        if pgn&255 or dest is None or not 0<=dest<=255: raise ValueError('PDU1')
        pgn |= dest
    elif dest is not None: raise ValueError('PDU2 has no DA')
    return priority<<26 | pgn<<8 | sa

def main():
    for n in range(65):
        d,v=fd_length(n)
        assert v>=n and DLC[d]==v and (d==0 or DLC[d-1]<n)
    for d,n in enumerate(DLC): assert fd_length(n)==(d,n)
    assert fd_budget(64,500000,2000000)[:2]==(34,679)
    assert isclose(fd_budget(64,500000,2000000)[2],407.5e-6)
    assert isclose(fd_budget(32,500000,2000000)[2],247.5e-6)
    assert isclose(fd_budget(8,500000,2000000)[2],125e-6)
    assert pdo_mapping(0x6040,0,16)==0x60400010
    assert pdo_mapping(0x607a,0,32)==0x607a0020
    status_cases=0
    for mask,val,name in STATES:
        for sw in range(65536):
            if sw&mask==val:
                assert decode_state(sw)==name
                status_cases+=1
    assert decode_state(0x0237)=='enabled'
    assert j1939_decode(0x18f0042a)==(6,0xf004,0x2a,None)
    assert j1939_decode(0x18ea802a)==(6,0xea00,0x2a,0x80)
    count=0
    for priority,page,pf,ps,sa in product(range(8),range(4),range(256),(0,128,255),(0,42,253)):
        ident=priority<<26|page<<24|pf<<16|ps<<8|sa
        assert j1939_encode(*j1939_decode(ident))==ident
        count+=1
    for args in [(6,0xea01,42,128),(6,0xf004,42,128),(6,0xea00,42,None)]:
        try: j1939_encode(*args)
        except ValueError: pass
        else: raise AssertionError('invalid PGN contract accepted')
    assert ceil(100/7)==15 and ceil(1785/7)==255
    print(f'DLC requests=65; DLC exact=16; statusword cases={status_cases}; J1939 round trips={count}')
    print('FD 8/32/64 byte budget (us):',*[round(fd_budget(n,500000,2000000)[2]*1e6,3) for n in (8,32,64)])

if __name__=='__main__':
    main()
