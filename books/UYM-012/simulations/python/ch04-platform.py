"""UYM-012 chapter 4: illustrative platform, not product qualification."""
import itertools
import math
import csv
import sys

def valid(length, motor, orientation, brake, bus):
    return (length in (150,300,450) and motor in ("S","H")
            and orientation in ("H","V") and brake in ("B","N")
            and bus in ("CAN","EtherCAT")
            and (length != 450 or motor == "H")
            and (orientation != "V" or brake == "B"))

def variants():
    return [x for x in itertools.product((150,300,450),("S","H"),
            ("H","V"),("B","N"),("CAN","EtherCAT")) if valid(*x)]

def euler(length, diameter=.012, E=210e9, K=1):
    if min(length,diameter,E,K)<=0:
        raise ValueError("positive dimensions required")
    return math.pi**2*E*(math.pi*diameter**4/64)/(K*length)**2

def torque(vertical=False):
    force=8*(1+(9.81 if vertical else 0))+40
    load=force*.005/(2*math.pi*.85)
    return force,load,load+2e-5*2*math.pi/.005+.01

def advantage(q, premiums, fixed_saving=105000):
    if len(q)!=len(premiums) or any(x<0 for x in q):
        raise ValueError("invalid demand")
    return fixed_saving-sum(a*b for a,b in zip(q,premiums))

def impact(graph, start):
    visited=set()
    pending=[start]
    while pending:
        node=pending.pop()
        if node not in visited:
            visited.add(node)
            pending.extend(graph.get(node,()))
    return visited

if __name__=="__main__":
    rows=variants()
    assert len(rows)==len(set(rows))==30
    assert not valid(450,"S","H","B","CAN")
    assert not valid(300,"H","V","N","CAN")
    assert not valid(300,"H","H","B","INVALID")
    assert math.isclose(euler(.6)/euler(.4),4/9)
    assert math.isclose(euler(.4),13185.419158297495)
    assert math.isclose(torque(True)[0],126.48)
    assert math.isclose(torque(True)[2],.1535440188890885)
    assert advantage([500,1000,500],[25,40,10])==47500
    assert advantage([3000],[35])==0
    assert advantage([4000],[35])==-35000
    graph={"motor":["drive"],"drive":["power","software"],
           "software":["EOL","service"]}
    assert impact(graph,"motor")=={"motor","drive","power","software","EOL","service"}
    assert impact({"a":["b"],"b":["a"]},"a")=={"a","b"}
    if "--csv" in sys.argv:
        w=csv.writer(sys.stdout,lineterminator="\n")
        w.writerow(["length_mm","motor","orientation","brake","bus"])
        w.writerows(rows)
    else:
        print("valid variants",len(rows))
        print("Euler loads",euler(.4),euler(.6))
        print("torque",torque(),torque(True))
        print("cost advantage",advantage([500,1000,500],[25,40,10]))
        print("affected modules",sorted(impact(graph,"motor")))
        print("All numerical assertions passed.")
