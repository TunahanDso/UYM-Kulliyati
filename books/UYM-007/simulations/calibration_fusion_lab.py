import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import expit


def metrics(logits, y, T=1.):
    z=logits/T; p=expit(z)
    nll=np.mean(np.logaddexp(0,z)-y*z)
    brier=np.mean((p-y)**2)
    conf=np.maximum(p,1-p); correct=(p>=.5)==y
    ids=np.minimum((conf*10).astype(int),9)
    ece=sum(np.mean(ids==i)*abs(conf[ids==i].mean()-correct[ids==i].mean()) for i in range(10) if np.any(ids==i))
    return nll,brier,ece,correct.mean()


def main():
    rng=np.random.default_rng(7031)
    def sample(n):
        latent=rng.normal(0,1.5,n); y=rng.binomial(1,expit(latent));return 3*latent,y
    lc,yc=sample(20000); lt,yt=sample(50000)
    T=minimize_scalar(lambda logT:metrics(lc,yc,np.exp(logT))[0],bounds=(-2,3),method='bounded')
    assert T.success
    T=np.exp(T.x); before=metrics(lt,yt); after=metrics(lt,yt,T)
    assert after[0]<before[0] and after[1]<before[1] and after[2]<before[2] and after[3]==before[3]
    print('temperature',T,'before',before,'after',after)
    # Confident systematic shift: labels flipped relative to training model.
    shifted=metrics(lt,1-yt,T);print('shifted',shifted)
    assert shifted[0]>after[0]
    # Correlated scalar observations: common bias variance .8, independent variance .2.
    N=200000; common=rng.normal(0,np.sqrt(.8),N); independent=rng.normal(0,np.sqrt(.2),(N,2)); z=common[:,None]+independent
    R=np.array([[1.,.8],[.8,1.]])
    a=np.linalg.solve(R,np.ones(2));a/=a.sum(); estimate=z@a
    true_var=1/(np.ones(2)@np.linalg.solve(R,np.ones(2)))
    naive_var=.5
    # Equal marginal covariance CI; any weight gives variance one.
    ci_var=1.; empirical=np.var(estimate)
    coverage=lambda v:np.mean(abs(estimate)<=1.95996398454*np.sqrt(v))
    assert np.isclose(true_var,.9) and abs(empirical-true_var)<.015
    assert abs(coverage(true_var)-.95)<.003 and coverage(naive_var)<.89
    print('fusion weights',a,'variance true/empirical/naive/CI',true_var,empirical,naive_var,ci_var)
    print('coverage naive/correct/CI',coverage(naive_var),coverage(true_var),coverage(ci_var))
    # Shared prior counted twice vs correct information subtraction.
    P0=4.; r1=1.;r2=2.;mu0=0.;z1=2.;z2=3.
    L0=1/P0;L1=L0+1/r1;L2=L0+1/r2;e1=mu0/P0+z1/r1;e2=mu0/P0+z2/r2
    L=L1+L2-L0;e=e1+e2-mu0/P0
    assert np.isclose(L,1.75) and np.isclose(e/L,2.)
    print('shared prior correct mean/var',e/L,1/L,'double counted', (e1+e2)/(L1+L2),1/(L1+L2))
    print('PASS')
if __name__=='__main__':main()
