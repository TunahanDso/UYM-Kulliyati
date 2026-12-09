"""Teaching models: PROFIBUS/AS-i budgets; not a protocol stack."""
from math import isclose
from itertools import product

def dp_cycle(rate, stations, overhead=11, gap_bits=40, reserve=0):
    # Two abstract telegrams per station; overhead bytes per telegram.
    if rate <= 0 or overhead < 0 or gap_bits < 0 or reserve < 0:
        raise ValueError('budget')
    if any(not (0 <= o <= 244 and 0 <= i <= 244) for o,i in stations):
        raise ValueError('payload')
    return sum((11*(2*overhead+o+i)+gap_bits)/rate for o,i in stations)+reserve

def radial_voltage(source, segments, loads):
    # Each segment is loop resistance (ohms); each load is amperes at its endpoint.
    if len(segments)!=len(loads) or source<=0 or any(x<0 for x in segments+loads):
        raise ValueError('radial model')
    v=source
    out=[]
    for k,r in enumerate(segments):
        v-=r*sum(loads[k:])
        out.append(v)
    return out

def asi_slots(single, a, b):
    # Abstract full address slots, alternating A/B halves.
    if any(not 1<=n<=31 for n in single|a|b) or single&(a|b):
        raise ValueError('address conflict')
    return (sorted(single|a), sorted(single|b))

def age_bound(periods, transport=0, clock_error=0):
    if any(x<0 for x in [*periods,transport,clock_error]):
        raise ValueError('time')
    return sum(periods)+transport+clock_error

def main():
    count=0
    for rate,n,o,i in product((187500,500000,1500000,12000000),range(1,33),(0,4,8,32),(0,4,8,32)):
        t=dp_cycle(rate,[(o,i)]*n)
        assert isclose(t,n*(11*(22+o+i)+40)/rate)
        assert dp_cycle(rate,[(o,i)]*(n+1))>t
        count+=1
    assert isclose(dp_cycle(12000000,[(8,8)]*4,reserve=150e-6),302.66666666666665e-6)
    assert isclose(dp_cycle(1500000,[(8,8)]*4,reserve=150e-6),1371.3333333333333e-6)
    voltage=radial_voltage(24,[8.8,8.8,8.8],[.04,.04,.04])
    assert all(isclose(a,b) for a,b in zip(voltage,[22.944,22.24,21.888]))
    assert radial_voltage(24,[10],[0])==[24]
    assert asi_slots({1},{2,3},{2,4})==([1,2,3],[1,2,4])
    for i in range(1,32):
        assert asi_slots(set(),{i},{i})==([i],[i])
        try: asi_slots({i},{i},set())
        except ValueError: pass
        else: raise AssertionError('duplicate slot accepted')
    assert isclose(age_bound([.005,.004,.010],.002,.0002),.0212)
    print(f'DP cases={count}; PA voltages={voltage}; AS-i address pairs=31; conflicts rejected=31')
    print('DP cycle us:',*[round(dp_cycle(r,[(8,8)]*4,reserve=150e-6)*1e6,6) for r in (12000000,1500000)])
    print('Age acceptance upper estimate ms:',age_bound([.005,.004,.010],.002,.0002)*1000)
if __name__=='__main__':
    main()
