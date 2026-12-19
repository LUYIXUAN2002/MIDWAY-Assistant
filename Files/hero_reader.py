"""Local bilingual HUD name reader. No game process or network access."""
from pathlib import Path
from functools import lru_cache
from PIL import Image
import numpy as np

def hud_box(game):
    s=game['height']/1152
    return dict(left=round(game['left']+game['width']/2-411*s),
                top=round(game['top']+977*s),width=round(210*s),height=round(20*s))

def features(gray):
    mask=gray>max(25,gray.max()*.35)
    y,x=np.where(mask)
    if not len(x):return None
    cut=gray[y.min():y.max()+1,x.min():x.max()+1]
    h,w=cut.shape
    if w<5 or h<4:return None
    v=np.asarray(Image.fromarray(cut.astype('uint8')).resize((60,10),Image.Resampling.BILINEAR),dtype=np.float32)
    v-=v.mean()
    return w/h,v.ravel()/max(1,np.linalg.norm(v))

@lru_cache(maxsize=1)
def bank():
    with np.load(Path(__file__).with_name('hero_names.npz'),allow_pickle=False) as f:
        return f['ids'],f['aspect'],f['vectors'].astype(np.float32)/420

def scores(im):
    rgb=np.asarray(im.convert('RGB').resize((210,20),Image.Resampling.BILINEAR),dtype=float)
    r,g,b=rgb.transpose(2,0,1)
    value=np.where((r>=g*.91)&(g>=b*.86)&(g>=r*.58),np.clip((g-55)*1.5,0,255),0)
    good=value>90
    # Cut away unrelated bright HUD fragments separated by a wide gap.
    xs=np.where(good.any(0))[0]
    if len(xs)<6:return []
    blocks=np.split(xs,np.where(np.diff(xs)>11)[0]+1)
    block=max(blocks,key=len)
    value[:,:block[0]]=0
    value[:,block[-1]+1:]=0
    ys,xs=np.where(value>90)
    if not 5<=np.ptp(ys)+1<=19 or len(xs)<20 or block[0]>110:return []
    fv=features(value)
    if fv is None:return []
    aspect,vec=fv
    ids,ratios,templates=bank()
    sc=np.einsum('ij,j->i',templates,vec)-.54*np.abs(np.log(ratios/aspect))
    best=np.full(41,-5.)
    np.maximum.at(best,ids,sc)
    return [(int(i),float(best[i])) for i in best.argsort()[-1:-3:-1]]

def identify(im):
    result=scores(im)
    if not result:return 0
    (hero,score),(_,second)=result
    return hero if score>=.45 and score-second>=.085 else 0

class HeroLock:
    def __init__(self):
        self.current=self.pending=self.count=0
    def feed(self,value):
        self.count=self.count+1 if value==self.pending else 1
        self.pending=value
        if self.count >= (3 if self.current else 2) and value:self.current=value
        if not value and self.count>=16:self.current=0
        return self.current
