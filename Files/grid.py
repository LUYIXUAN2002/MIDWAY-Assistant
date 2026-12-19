import numpy as np, cv2
cv2.setNumThreads(2)
r,c=np.divmod(np.arange(24),6)
def layout(lid):
    x,y,p,s=np.mgrid[385:581:7,135:340:8,77:128:3,.88:1.10:.10].reshape(4,-1,1)
    dx=(c-2.5)*np.array([.79,.88,1,1.16] if lid else [.80,.89,1,1.13])[r]
    dy=np.array([-1.27,-.71,0,.94] if lid else [-1.33,-.74,0,.92])[r]
    # Build in bounded chunks. The normalized view fits signed 16-bit pixels.
    n=len(x)
    out=np.empty((2*n,24,2),dtype=np.int16)
    ux=.085*(r-2)+(.024+.003*r)*(c-2.5)**2
    uy=(r-2)*.023*(c-2.5)-.01*(c-2.5)
    for start in range(0,n,1024):
        ix=slice(start,min(n,start+1024))
        a=x[ix]+p[ix]*dx
        b=y[ix]+p[ix]*s[ix]*dy
        out[:n][ix,:,0]=a.round()
        out[:n][ix,:,1]=b.round()
        out[n:][ix,:,0]=(a+p[ix]*ux).round()
        out[n:][ix,:,1]=(b+p[ix]*uy).round()
    return out

from functools import lru_cache
@lru_cache(2)
def tables(lid):
    model=layout(lid)
    x,y=model.transpose(2,0,1)
    idx=y.clip(0,505).astype(np.int32)*900+x
    idx[(x<191)|(x>876)]=0
    return model,idx,np.maximum(0,195-x[:,18])*1.1

def maps(im,green=None):
    g=im[:,:,1].astype('f') if green is None else green
    a=cv2.blur(g,(21,15))
    contrast=a-cv2.blur(g,(47,38))
    knob=a-cv2.blur(g,(7,6))
    if green is not None:return contrast,knob,None
    gold=cv2.blur(cv2.subtract(im[:,:,1],im[:,:,2]),(18,14))
    return contrast,knob,gold
def sample(f,pts):
    x,y=pts.round().astype('i').T
    return f[y.clip(0,505),x.clip(0,899)]
def fit(m,lid):
    d,k,g=m
    f=d+(.39*k if lid else .37*g-.15*k)
    models0,ix,penalty=tables(lid)
    flat=cv2.dilate(f,np.ones((13,15),'B'))
    flat[0,0]=0
    v=np.clip(flat-19,0,48).ravel()
    short=(v[ix[:,::2]].sum(1)-penalty*.5)
    ids=np.argpartition(short,-1200)[-1200:]
    score=v[ix[ids]].sum(1)-penalty[ids]
    base=models0[ids[score.argmax()]].astype(float)
    return refine(f,base,18)
P=np.stack([np.ones(24),r,c,r*r,c*c,r*c,r*r*c,r*c*c],1)
def refine(f,base,n):
    offsets=np.mgrid[-n:n+1:2,-n:n+1:2].reshape(2,-1).T
    pts=base[:,None]+offsets
    x,y=pts.round().astype('i').transpose(2,0,1)
    q=f[y.clip(0,505),x.clip(0,899)]
    j=(q-(offsets**2).sum(1)*.072).argmax(1)
    val=q[np.arange(24),j]
    off=offsets[j]
    wt=np.clip((val-18)/32,.01,1)
    for _ in range(3):
        u=wt[:,None]
        diff=P@np.linalg.lstsq(P*u,off*u,rcond=None)[0]
        wt=wt/np.maximum(1,np.linalg.norm(diff-off,axis=1)/6)
    return base+np.clip(diff,-n,n)
def local(f,p,n=12):
    offsets=np.mgrid[-n:n+1:2,-n:n+1:2].reshape(2,-1).T
    pts=p[:,None]+offsets
    x,y=pts.round().astype('i').transpose(2,0,1)
    q=f[y.clip(0,505),x.clip(0,899)]
    j=(q-(offsets**2).sum(1)*.095).argmax(1)
    return offsets[j],q[np.arange(len(p)),j]
edges=np.array([(i,j) for i in range(24) for j in range(i+1,24) if max(abs(r[i]-r[j]),abs(c[i]-c[j]))==1])
def observe(m,p,green):
    d,k,g=m
    f=d+.23*k
    off,q=local(f,p)
    shift=np.median(off[q>34],0) if (q>34).sum()>4 else np.zeros(2)
    if (q>34).sum()>12:p=p+.6*shift
    xy=p[edges]
    pts=xy[:,0,None]+(xy[:,1,None]-xy[:,0,None])*np.array([.22,.5,.78])[:,None]
    mid=local(f,pts.reshape(-1,2),8)[1].reshape(-1,3)
    light=cv2.blur(green,(17,13))
    return p,np.stack([q,sample(light,p)],1),np.column_stack([mid,sample(light,pts.reshape(-1,2)).reshape(-1,3)])
def solve(score):
    from functools import lru_cache
    adj=[[] for _ in range(24)]
    for k,(i,j) in enumerate(edges):
        if score[k]>0:adj[i].append((int(j),k))
    @lru_cache(None)
    def go(i,b):
        if i==24:return 0,()
        best=go(i+1,b>>1)
        if not b&1:
            for j,k in adj[i]:
                if (b>>(j-i))&1:continue
                s,a=go(i+1,(b|(1<<(j-i)))>>1)
                if s+score[k]>best[0]:best=s+score[k],(k,)+a
        return best
    return list(go(0,0)[1])
def pair(L,M,q,m,sparse=False):
    shade=np.clip((L[:,1]-q[:,:,1])/105,-.2,1.3)
    q=q[:,:,0];L=L[:,0]
    loss=np.clip((L-q)/np.maximum(L,30),0,1.2)
    active=loss.sum(1)
    ids=active>=max(0.42 if sparse else 4,active.max()*.7)
    if not ids.any():return [],np.zeros(len(edges))
    drop=loss[ids].mean(0)
    delta=(m-M)
    center=delta[ids,:,1].mean(0)
    sides=delta[:,:,[0,2]].mean(2).max(0)
    lift=delta[ids,:,4].mean(0)
    darkness=shade[ids].mean(0)
    score=.48*center+.18*sides+.55*lift+25*drop[edges].sum(1)+24*darkness[edges].sum(1)-69
    still=(shade.max(0)<.21)
    score+=21-58*still[edges].sum(1)
    return solve(score),score

def close_calls(scores, chosen, margin=10.):
    """Challenge the winning assignment with a small penalty per chosen edge."""
    uncertain=np.zeros(24,bool)
    if chosen:
        challenge=np.asarray(scores,float).copy()
        challenge[chosen]-=margin
        alternative=solve(challenge)
        for k in set(chosen).symmetric_difference(alternative):
            uncertain[edges[k]]=True
    return uncertain

def small_motion(L,q):
    # Only open a small wave if two adjoining lids disappear together
    # and verify their trajectories before committing. Ignore a lone moving hero.
    dim=(L[:,1]-q[:,1]>38)&(L[:,0]-q[:,0]>16)
    return bool(np.any(dim[edges].all(1)))

def cross_check(scores, chosen, hidden, moved, direction, corridor):
    """Resolve forced partners after removing occupied and stationary slots.

    Never infer a match from the number of empty slots alone. The visible
    endpoint needs travel evidence and no competing unclaimed partner.
    """
    claimed=np.zeros(24,bool)
    claimed[edges[chosen].ravel()]=True
    free=~claimed & (moved|hidden)
    visible=free & moved & ~hidden
    possible=free[edges].all(1)&visible[edges].any(1)
    # Be more permissive for competing paths than for accepting a recovery.
    possible &= (direction>.30)|(corridor>15)
    recovered=[]
    while possible.any():
        degree=np.bincount(edges[possible].ravel(),minlength=24)
        single=(degree==1)&visible
        candidates=possible & single[edges].any(1)
        obscured=hidden[edges].any(1)
        candidates &= (direction>np.where(obscured,.76,1.23)) & (corridor>6)
        candidates &= scores>np.where(obscured,-35,-18)
        # Two lone movers can claim the same hidden neighbor. Do not guess.
        counts=np.bincount(edges[candidates].ravel(),minlength=24)
        candidates &= (counts[edges]==1).all(1)
        if not candidates.any():break
        recovered.extend(np.flatnonzero(candidates).tolist())
        free[edges[candidates].ravel()]=False
        possible &= free[edges].all(1)
    return recovered
