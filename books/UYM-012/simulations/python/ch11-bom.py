"""Synthetic UYM-012 BOM/MRP teaching model, not an ERP."""
import csv
import math
from collections import defaultdict, deque
from pathlib import Path

UNITS = dict.fromkeys(['AX300','M','C','H','RAIL','SCREW','MOTOR','F','PCBA','CASE','CONN'],'ea')
UNITS['CABLE'] = 'm'
PRICES = {'RAIL':180,'SCREW':420,'MOTOR':650,'F':3,'PCBA':500,'CASE':160,'CONN':35,'CABLE':12}


def read_bom(path):
    with open(path, newline='', encoding='utf-8') as f:
        return [(r['parent'],r['child'],float(r['quantity']),r['unit']) for r in csv.DictReader(f)]


def explode(edges, demand, units=UNITS):
    graph = defaultdict(list)
    indegree = dict.fromkeys(units,0)
    total = dict.fromkeys(units,0.0)
    for p,c,q,u in edges:
        if p not in units or c not in units or u != units[c] or not math.isfinite(q) or q<=0:
            raise ValueError('invalid BOM usage')
        graph[p].append((c,q))
        indegree[c] += 1
    for i,q in demand.items():
        if i not in units or not math.isfinite(q) or q<0:
            raise ValueError('invalid demand')
        total[i] += q
    ready = deque(i for i in units if indegree[i]==0)
    count = 0
    while ready:
        p = ready.popleft()
        count += 1
        for c,q in graph[p]:
            total[c] += total[p]*q
            indegree[c] -= 1
            if indegree[c]==0:
                ready.append(c)
    if count != len(units):
        raise ValueError('cycle in BOM')
    return total


def mrp(gross,scheduled,initial,safety,lot,lead):
    if len(gross)!=len(scheduled) or min([initial,safety,lead,*gross,*scheduled])<0 or lot<=0:
        raise ValueError('invalid MRP inputs')
    stock=initial
    rows=[]
    for t,(g,s) in enumerate(zip(gross,scheduled),1):
        net=max(0,g+safety-stock-s)
        receipt=lot*math.ceil(net/lot)
        stock+=s+receipt-g
        rows.append((t,g,s,net,receipt,stock,t-lead if receipt else None))
    return rows


def service(n,g,y):
    if n<g or g<0 or not 0<=y<=1:
        raise ValueError('invalid service inputs')
    return sum(math.comb(n,k)*y**k*(1-y)**(n-k) for k in range(g,n+1))


def revision(serial):
    if serial<1:
        raise ValueError('invalid serial')
    return 'A' if serial<500 else 'B'


def main():
    edges=read_bom(Path(__file__).resolve().parents[2]/'validation/ch11-bom.csv')
    one=explode(edges,{'AX300':1})
    assert one['F']==11 and one['CABLE']==3 and one['RAIL']==2
    assert explode(edges,{'AX300':100,'F':20})['F']==1120
    for extra in [('M','AX300',1,'ea'),('M','BAD',1,'ea'),('M','F',0,'ea'),('M','F',1,'m')]:
        try:
            explode(edges+[extra],{'AX300':1})
        except ValueError:
            pass
        else:
            raise AssertionError('bad BOM accepted')
    starts=math.ceil(100/.96)
    n=100
    while service(n,100,.96)<.95:
        n+=1
    assert starts==105 and n==108
    assert math.ceil(3*starts/.95/50)*50==350
    rows=mrp([220,330,440,220],[0,200,0,0],250,50,100,1)
    assert [r[3] for r in rows]==[20,50,390,210]
    assert [r[4] for r in rows]==[100,100,400,300]
    assert [r[5] for r in rows]==[130,100,60,140]
    assert [r[6] for r in rows]==[0,1,2,3]
    assert mrp([220,330,440,220],[0,100,0,0],250,50,100,1)[1][3:6]==(150,200,100)
    cost=sum(one[i]*p for i,p in PRICES.items())
    assert cost==2229 and cost+310==2539
    assert revision(499)=='A' and revision(500)=='B'
    with open(Path(__file__).resolve().parents[2]/'validation/ch11-as-built.csv',newline='',encoding='utf-8') as f:
        affected=sorted({r['serial'] for r in csv.DictReader(f) if r['lot']=='L-17' and r['item']=='CONN'})
    assert affected==['SN001','SN003']
    print('one',one,'starts',starts,'service',service(starts,100,.96),'95% starts',n,service(n,100,.96))
    print('MRP',rows,'cost',cost,cost+310,'affected',affected)
    print('All assertions passed.')


if __name__=='__main__':
    main()
