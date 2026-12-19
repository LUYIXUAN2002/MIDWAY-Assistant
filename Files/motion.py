"""Check a candidate swap against the direction of travel at both endpoints."""
import numpy as np
import cv2
from grid import edges
offsets=np.mgrid[-9:10:6,-9:10:6].reshape(2,-1).T.astype('f')
def alignment(v,p):
    a,b=edges.T
    delta=p[b]-p[a]
    d=delta/np.linalg.norm(delta,axis=1,keepdims=True)
    strength=np.linalg.norm(v,axis=1)
    vel=v/np.maximum(8,strength[:,None])
    cos1=(vel[a]*d).sum(1)
    cos2=-(vel[b]*d).sum(1)
    return cos1+cos2
def directions(before,burst,after,slots,verify=False):
    # Track from both settled ends toward the crossing. This avoids trying
    # to preserve point identities while two lids share the same pixels.
    n=len(burst)
    pts=(slots[:,None]+offsets).reshape(-1,2).astype('f')
    estimates=[]
    for ref,seq in ((before,burst),(after,burst[::-1])):
        for i in sorted(set([0,n//4,min(n-1,n//2)])):
            end,status,error=cv2.calcOpticalFlowPyrLK(ref,seq[i],pts,None,winSize=(23,23),maxLevel=2,criteria=(3,13,.025))
            diff=(end-pts).reshape(24,-1,2)
            diff[(status.ravel()==0).reshape(24,-1)]=0
            if verify:
                # Reject a point when following it back misses its origin.
                back,ok,_=cv2.calcOpticalFlowPyrLK(seq[i],ref,end,None,winSize=(23,23),maxLevel=2,criteria=(3,13,.025))
                valid=((status.ravel()>0)&(ok.ravel()>0)&(np.linalg.norm(back-pts,axis=1)<4)).reshape(24,-1)
                for j in range(24):
                    if valid[j].sum()>=5:
                        diff[j,~valid[j]]=np.median(diff[j,valid[j]],0)
            estimates.append(np.median(diff,1))
    return np.array(estimates)

def obscured_scores(scores, vectors, hidden, slots):
    # When only one endpoint is visible, check where its lid is heading.
    a,b=edges.T
    single=hidden[a]^hidden[b]
    i=np.where(hidden[a],b,a)
    j=np.where(hidden[a],a,b)
    move=np.median(vectors,axis=0)[i]
    distance=np.linalg.norm(move,axis=1)
    delta=slots[j]-slots[i]
    cosine=(move*delta).sum(1)/np.maximum(1,distance*np.linalg.norm(delta,axis=1))
    evidence=np.clip(distance/12,0,1)*(cosine-.60)
    adjusted=scores.copy()
    adjusted[single]=.48*scores[single]+145*evidence[single]
    adjusted[hidden[a]&hidden[b]]=-1
    return adjusted
