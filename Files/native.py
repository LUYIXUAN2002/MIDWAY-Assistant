"""Item recognition for direct game captures. No slot indices in the model."""
from pathlib import Path
import cv2
import numpy as np
LABELS=('goldB','goldS','book','Heart','?')
def extract(tile,pitch):
    # Scale component measurements by the local lane spacing.
    r,g,b=tile.astype('f').transpose(2,0,1)
    gold=(r>154)&(g>114)&(b<.88*g)&(r>g*.9)
    red=(r>130)&(g<r*.56)&(b<r*.69)
    blue=(b>51)&(b>r*1.32)&(b>g*1.11)
    cloth=(b>35)&(b>r*1.12)&(b>g*1.3)
    k=95./pitch
    def comp(mask):
        _,_,stats,centers=cv2.connectedComponentsWithStats(mask.astype('B'))
        if len(stats)<2:return [0.]*4
        dist=np.linalg.norm(centers[1:]-np.array(tile.shape[1::-1])*.5,axis=1)
        j=1+np.argmax(stats[1:,4]/(1+(dist*k/19)**2))
        w,h,n=stats[j,2:]
        return [w*k,h*k,n*k*k,n/(w*h)]
    body=cv2.morphologyEx((gold|cloth).astype('B'),cv2.MORPH_CLOSE,np.ones((3,3),'B'))
    # Relative color and texture, including the silhouette of the bright
    # opening and the white stripes on an edge-on book.
    white=(r>211)&(g>205)&(b>162)
    yellow=(r>118)&(g>89)&(r>b+53)&(g>b+32)
    cool=(b>g+12)&(b>r+19)&(b>95)
    hot=(r>146)&(g<r*.81)&(b<r*.55)
    central=cv2.resize(tile,(40,40),interpolation=cv2.INTER_AREA)[6:34,6:34].astype('f')
    R,G,B=central.transpose(2,0,1)
    texture=[]
    for f in (G,B,R-B,B-G,cv2.Sobel(G,cv2.CV_32F,1,0),cv2.Sobel(G,cv2.CV_32F,0,1)):
        texture.extend((f.mean(),f.std(),f.max(),f.min()))
    for mask in (white,yellow,cool,hot,(r>190)&(g>163)&(b>128)):
        texture.extend(comp(mask))
        texture.append(mask.sum()*k*k)
    return comp(gold)+comp(red)+comp(blue)+comp(body)+[float(blue.sum()*k*k),float(cloth.sum()*k*k)]+texture
def patches(im,p,film=False):
    pitches=np.repeat(np.median(np.diff(p[:,0].reshape(4,6)),axis=1),6)
    for (x,y),d in zip(p,pitches):
        if film:
            x+=(x-450)*.049+max(x-640,0)*.07
            y+=3-.16*d
        n=int(round(.285*d))
        yield cv2.getRectSubPix(im,(2*n+1,2*n+1),(float(x),float(y-3))),d
_models={}
def predict(im,p,film=False):
    if film not in _models:
        with np.load(Path(__file__).with_name('rewards.npz'),allow_pickle=False) as model:
            _models[film]=model['film' if film else 'direct']
    _model=_models[film]
    x=np.array([extract(t,d) for t,d in patches(im,p,film)],'f')
    row=np.arange(len(x))[:,None]
    tree=np.arange(len(_model))
    node=np.zeros((len(x),len(tree)),int)
    for _ in range(14):
        v=_model[tree,node]
        left=x[row,v[:,:,0].astype(int)]<=v[:,:,1]
        node=np.where(left,v[:,:,2],v[:,:,3]).astype(int)
    votes=_model[tree,node,4:].mean(1)
    if film:return votes,x
    # A thin blue edge can be fabric or a nearby effect. A compact gold
    # highlight needs stronger page evidence to be called a book.
    compact=(x[:,2]>=19)&(x[:,2]<92)&(x[:,3]>.5)&(x[:,0]<11)&(x[:,8]<4)&(x[:,10]<17)&(x[:,6]<20)
    votes[compact]=.32*votes[compact]+.68*np.array([0,1,0,0,0])
    # Do not turn an empty platform into a reward.
    empty=(x[:,2]<2)&(x[:,6]<18)&(x[:,10]<2)
    votes[empty]=[0,0,0,0,1]
    return votes,x
def combine(history):
    a=np.stack(history)
    support=a[:,:,:4].sum(0)
    best=support.argmax(1)
    out=[]
    for i,j in enumerate(best):
        n=support[i,j]
        ratio=n/max(1e-6,support[i].sum())
        if n<.26*len(a) or ratio<.47:out.append((None,'?',True))
        else:out.append((None,LABELS[j],bool(n<.65*len(a) or ratio<.72)))
    return out

def filmed(history,measurements):
    """Cross-check forest predictions against independent color/size evidence."""
    from reveal import identify
    fallback=identify(measurements)
    scores=np.mean(history,axis=0)
    peak=np.max(history,axis=0)
    items=[]
    for i,(_,other,weak) in enumerate(fallback):
        evidence=scores[i,:4].copy()
        if other!='?':
            evidence[LABELS.index(other)]+=.16 if weak else .35
        # A book can disappear edge-on. Retain well-defined views of its pages.
        if scores[i,2]>.24 and peak[i,2]>.55:
            evidence[2]+=.25
        j=int(evidence.argmax())
        label=LABELS[j]
        if evidence[j]<.29:label='?'
        items.append((None,label,label!=other or scores[i,j]<.51 or weak))
    return items
