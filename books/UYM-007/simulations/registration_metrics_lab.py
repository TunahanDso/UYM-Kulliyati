import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation


def rigid(a,b):
    ca=a.mean(0); cb=b.mean(0)
    U,_,Vt=np.linalg.svd((a-ca).T@(b-cb))
    D=np.diag([1.,1.,np.linalg.det(Vt.T@U.T)])
    R=Vt.T@D@U.T
    return R,cb-R@ca


def icp(source,target):
    tree=cKDTree(target); R=np.eye(3);t=np.zeros(3)
    for k in range(100):
        p=source@R.T+t;d,j=tree.query(p)
        good=d<.2
        assert good.sum()>=6
        A,b=rigid(p[good],target[j[good]])
        R=A@R;t=A@t+b
        if np.linalg.norm(b)+Rotation.from_matrix(A).magnitude()<1e-10:break
    return R,t,k+1


def iou(a,b):
    a=np.asarray(a);b=np.asarray(b)
    inter=np.prod(np.maximum(0,np.minimum(a[2:],b[2:])-np.maximum(a[:2],b[:2])))
    return inter/(np.prod(a[2:]-a[:2])+np.prod(b[2:]-b[:2])-inter)


def main():
    rng=np.random.default_rng(7029)
    X=rng.uniform(-1,1,(1500,3))*[1,.6,.4]
    R=Rotation.from_rotvec([.025,-.035,.04]).as_matrix();t=np.array([.045,-.03,.02])
    Y=X@R.T+t+rng.normal(0,.001,X.shape)
    Rh,th,n=icp(X,Y)
    er=np.degrees(Rotation.from_matrix(Rh@R.T).magnitude());et=np.linalg.norm(th-t)
    assert er<.02 and et<.001
    print('ICP iterations, rotation deg, translation m',n,er,et)
    xy=rng.uniform(-1,1,(500,2));p=np.c_[xy,np.zeros(len(xy))];normals=np.tile([0.,0.,1.],(len(p),1))
    J=np.c_[normals,np.cross(p,normals)]
    s=np.linalg.svd(J,compute_uv=False);assert np.linalg.matrix_rank(J)==3
    assert np.allclose(J[:,[0,1,5]],0)
    print('plane singular values',s,'rank',np.linalg.matrix_rank(J))
    # One image, two ground-truth objects; predictions ordered by score.
    gt=[(0,0,10,10),(20,0,30,10)]
    boxes=[(0,0,10,10),(1,1,10,10),(20,0,30,10),(40,0,50,10)]
    used=set();tp=[]
    for box in boxes:
        pairs=[(iou(box,g),i) for i,g in enumerate(gt) if i not in used]
        best=max(pairs,default=(0,-1));hit=best[0]>=.5
        if hit:used.add(best[1])
        tp.append(int(hit))
    tp=np.array(tp);precision=np.cumsum(tp)/np.arange(1,5);recall=np.cumsum(tp)/len(gt)
    ap=np.mean([max(precision[recall>=q],default=0.) for q in np.linspace(0,1,101)])
    assert tp.tolist()==[1,0,1,0] and np.isclose(ap,(51+50*2/3)/101)
    print('toy AP50, TP sequence',ap,tp.tolist())
    # Semantic confusion rows true, columns predicted.
    cm=np.array([[900,10,0],[20,50,10],[0,8,2]])
    diag=np.diag(cm);miou=diag/(cm.sum(0)+cm.sum(1)-diag)
    print('semantic accuracy, class IoU, mIoU',diag.sum()/cm.sum(),miou,miou.mean())
    # Depth scale ambiguity; median scaling is evaluation-only.
    depth=np.array([1.,2.,4.,8.,16.]);pred=1.5*depth
    absrel=np.mean(abs(pred-depth)/depth);aligned=pred*np.median(depth/pred)
    assert np.isclose(absrel,.5) and np.allclose(aligned,depth)
    print('depth raw AbsRel',absrel,'aligned AbsRel',np.mean(abs(aligned-depth)/depth))
    print('PASS')


if __name__=='__main__':main()
