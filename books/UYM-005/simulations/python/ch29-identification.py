"""Integral regression of a synthetic DC motor; independent trajectory validation.
Standard library only. Not a physical measurement or HIL execution.
"""
import math,random,csv
from pathlib import Path
R,L,K,J,B=.8,.004,.12,.015,.003
H=.0005

def rhs(x,u,load,p):
    r,l,k,j,b=p;i,w=x
    return ((u-r*i-k*w)/l,(k*i-b*w-load)/j)

def sim(p,seconds,variant,h=H):
    x=(0.,0.);rows=[]
    for n in range(round(seconds/h)+1):
        t=n*h
        def inputs(t):
            if variant==0:return 5+3*math.sin(2*math.pi*1.7*t)+2*math.sin(2*math.pi*11*t),.2+.1*math.sin(2*math.pi*.8*t)
            return 4+2*math.sin(2*math.pi*2.3*t)+1.5*math.cos(2*math.pi*17*t),.15+.12*math.cos(2*math.pi*1.2*t)
        u,z=inputs(t);rows.append((t,*x,u,z))
        if n==round(seconds/h):break
        def add(x,a,s):return tuple(v+s*d for v,d in zip(x,a))
        a=rhs(x,u,z,p);um,zm=inputs(t+h/2);b=rhs(add(x,a,h/2),um,zm,p);c=rhs(add(x,b,h/2),um,zm,p);ue,ze=inputs(t+h);d=rhs(add(x,c,h),ue,ze,p)
        x=tuple(v+h*(aa+2*bb+2*cc+dd)/6 for v,aa,bb,cc,dd in zip(x,a,b,c,d))
    return rows

def fit(A,y):
    # Column scaling and modified Gram-Schmidt QR; avoid normal equations.
    cols=list(zip(*A));sc=[math.sqrt(sum(x*x for x in c)) for c in cols]
    if min(sc)<1e-14:raise ValueError('zero regressor')
    Q=[];m=len(cols);T=[[0.]*m for _ in range(m)]
    for j,col in enumerate(cols):
        v=[x/sc[j] for x in col]
        for k,q in enumerate(Q):
            T[k][j]=sum(a*b for a,b in zip(q,v));v=[a-T[k][j]*b for a,b in zip(v,q)]
        T[j][j]=math.sqrt(sum(x*x for x in v))
        if T[j][j]<1e-9:raise ValueError('rank deficient')
        Q.append([x/T[j][j] for x in v])
    z=[sum(a*b for a,b in zip(q,y)) for q in Q];x=[0.]*m
    for j in reversed(range(m)):x[j]=(z[j]-sum(T[j][k]*x[k] for k in range(j+1,m)))/T[j][j]
    return [a/b for a,b in zip(x,sc)]

def identify(rows,noise,seed):
    rng=random.Random(seed)
    obs=[(t,i+rng.gauss(0,noise),w+rng.gauss(0,10*noise),u,z) for t,i,w,u,z in rows]
    A=[];y=[];M=[];f=[];width=100
    for k in range(0,len(obs)-width,width):
        block=obs[k:k+width+1];dt=block[1][0]-block[0][0]
        integ=lambda col:dt*(.5*block[0][col]+sum(row[col] for row in block[1:-1])+.5*block[-1][col])
        ii,ww,uu,zz=[integ(c) for c in (1,2,3,4)];di=block[-1][1]-block[0][1];dw=block[-1][2]-block[0][2]
        A.append([ii,di,ww]);y.append(uu);M.append([dw,ww]);f.append((ii,zz))
    r,l,k=fit(A,y);j,b=fit(M,[k*ii-zz for ii,zz in f]);return (r,l,k,j,b)

def main():
    true=(R,L,K,J,B);train=sim(true,8,0);test=sim(true,4,1);fine=sim(true,4,1,H/2)
    p=identify(train,.001,29);clean=identify(train,0,29);pred=sim(p,4,1)
    errors=[abs(a/b-1) for a,b in zip(p,true)]
    rms=[math.sqrt(sum((a[k]-b[k])**2 for a,b in zip(test,pred))/len(test)) for k in (1,2)]
    refine=max(abs(a[k]-b[k]) for a,b in zip(test,fine[::2]) for k in (1,2))
    assert max(errors)<.05 and rms[0]<.05 and rms[1]<.1 and refine<1e-4
    assert max(abs(a/b-1) for a,b in zip(clean,true))<.002
    try:fit([[1.,2.],[2.,4.],[3.,6.]],[1.,2.,3.])
    except ValueError:pass
    else:raise AssertionError('rank deficient regression accepted')
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    with (root/'ch29-holdout.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(('t_s','i_true_A','w_true_rad_s','i_pred_A','w_pred_rad_s','voltage_V','load_Nm'));wr.writerows((a[0],a[1],a[2],b[1],b[2],a[3],a[4]) for a,b in zip(test,pred))
    with (root/'ch29-parameters.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(('parameter','truth','clean','noisy','relative_error'));wr.writerows(zip(('R','L','K','J','B'),true,clean,p,errors))
    print('true',true,'clean',clean,'noisy',p,'errors',errors,'holdout RMS',rms,'refinement',refine)
    print('PASS: rank rejection, parameter recovery, independent holdout and step refinement')
if __name__=='__main__':main()
