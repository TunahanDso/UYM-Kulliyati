"""UYM-012 ch09: illustrative harness, sealing and thermal screening."""
import math


def cable(length, area, current, temp, contact=0):
    if min(length, area)<=0 or contact<0 or current<0:
        raise ValueError('invalid cable inputs')
    rho=.01724*(1+.00393*(temp-20))
    if rho<=0:
        raise ValueError('invalid resistivity')
    r=2*length*rho/area+contact
    return r,current*r,current**2*r


def minimum_area(length,current,temp,budget,contact):
    available=budget-current*contact
    if available<=0:
        raise ValueError('no voltage budget remains')
    return cable(length,1,current,temp)[1]/available


def seal(d,h,w):
    if min(d,h,w)<=0:
        raise ValueError('positive dimensions required')
    return 1-h/d,math.pi*d*d/(4*w*h)


def dewpoint(temp,rh):
    if not 0<rh<=100:
        raise ValueError('invalid relative humidity')
    g=math.log(rh/100)+17.62*temp/(243.12+temp)
    return 243.12*g/(17.62-g)


def thermal(ambient,total,local,h,area,r_local):
    if min(h,area)<=0 or not 0<=local<=total or r_local<0:
        raise ValueError('invalid thermal inputs')
    case=ambient+total/(h*area)
    return case,case+local*r_local


def main():
    for a in (.75,1,1.5):
        print('cable',a,cable(3,a,4,70))
    a=minimum_area(3,4,70,.6,.02)
    assert cable(3,1,4,70,.02)[1]<.6<cable(3,.75,4,70,.02)[1]
    assert math.isclose(cable(3,a,4,70,.02)[1],.6)
    assert math.isclose(minimum_area(6,4,70,.6,.02),2*a)
    print('min area',a)
    nominal=seal(3,2.35,3.8)
    low=seal(2.92,2.45,3.9)
    high=seal(3.08,2.25,3.7)
    new=seal(3.08,2.25,4.0)
    wmin=math.pi*3.08**2/(4*2.25*.85)
    assert nominal[1]<.85<high[1] and new[1]<.85
    assert low[0]<nominal[0]<high[0]
    print('seal nominal/min/max/new',nominal,low,high,new,'width min',wmin)
    dp=101325*(333.15/293.15-1)
    assert 13800<dp<13900
    print('pressure Pa',dp,'force N',dp*.03)
    td=dewpoint(30,70)
    assert 23.9<td<24
    print('dewpoint',td)
    case,junction=thermal(40,12,3,7,.12,6)
    assert math.isclose(junction,72.28571428571429)
    print('case/junction',case,junction,'18 W',thermal(40,18,3,7,.12,6))
    flow=12/(1.2*1005*10)*3600
    print('flow m3/h',flow,'TIM K/W',.0005/(3*.0004))
    print('All assertions passed.')


if __name__=='__main__':
    main()
