"""Compare the item under the pointer with every recipe, including alternate routes."""
from collections import Counter
from inventory import MASK,ITEMS,options,descriptor,name
import numpy as np
from PIL import Image

def advice(item,slots,hero):
    if not item:return None
    have=Counter(x for x in slots if x)
    best=None
    restricted=False
    for target,data in ITEMS.items():
        allowed=not hero or not data['heroes'] or hero in data['heroes']
        for parts,fee in options(target)[1:]:
            if item not in parts:continue
            if not allowed:
                restricted=True
                continue
            missing=Counter(parts)-have
            if missing[item]==0:continue
            owned=len(parts)-sum(missing.values())
            left=sum(missing.values())-1
            kind='ready' if left==0 else 'linked' if owned else 'part'
            rank=(0 if not left else 1 if owned else 2,left,fee,target)
            if best is None or rank<best[0]:best=rank,kind,target,fee
    if best:return best[1:]
    if restricted and not any((not x['heroes'] or hero in x['heroes']) and
            any(item in parts for parts,_ in options(t)[1:]) for t,x in ITEMS.items()):
        return 'blocked',None,0
    return None

def message(item,slots,hero):
    hint=advice(item,slots,hero)
    if not hint:return None
    kind,target,fee=hint
    if kind=='blocked':return '#FF8177','STOP  英雄受限 · '+name(item)+'\nNo eligible Antique / 当前英雄无适用古董配方'
    color,title={'ready':('#78F1AE','● Last part / 最后配件'),'linked':('#FFD064','● Matches bag / 可搭配背包'),'part':('#91C6FF','● Recipe part / 古董配件')}[kind]
    if not hero:color='#91C6FF';title='○ Check hero / 请确认英雄'
    note=f' · Scroll 卷轴 {fee:,} G' if fee and kind=='ready' else ''
    return color,title+note+'\n'+name(item)+' → '+name(target)

class Hover:
    def __init__(self):
        self.previous=0
        self.ids=()
    def identify(self,pic,bank,height):
        import cv2
        if not bank.ids:return 0
        if self.ids!=tuple(bank.ids):
            self.ids=tuple(bank.ids)
            self.templates=np.array([descriptor(bank.images[i]) for i in self.ids])
        raw=np.asarray(pic.convert('RGB'))
        h,w=raw.shape[:2]
        probes=[]
        for size in (36,44,52,60,70,80,92):
            width=round(size*height/1152)
            high=round(width*.73)
            if width<12 or width>w or high>h:continue
            for dx in (-.25,0,.25):
                for dy in (-.25,0,.25):
                    x=round((w-width)/2+dx*width)
                    y=round((h-high)/2+dy*high)
                    if x<0 or y<0 or x+width>w or y+high>h:continue
                    probes.append(cv2.resize(raw[y:y+high,x:x+width],(16,12),interpolation=cv2.INTER_AREA)[1:-1,1:-1])
        if not probes:return 0
        a=np.asarray(probes,dtype=np.float32)[:,MASK].reshape(len(probes),-1)
        a-=a.mean(axis=1,keepdims=True)
        a/=np.maximum(1,np.linalg.norm(a,axis=1,keepdims=True))
        scores=np.einsum('ik,jk->ij',a,self.templates).max(axis=0)
        order=scores.argsort()
        if scores[order[-1]]<.83 or (len(order)>1 and scores[order[-1]]-scores[order[-2]]<.09):return 0
        return self.ids[order[-1]]

    def read(self,grab,view,pointer,bank):
        x,y=pointer
        r=round(view['height']*72/1152)
        if r<10 or x-r<view['left'] or x+r>view['left']+view['width'] or y-r<view['top'] or y+r>view['top']+.86*view['height']:
            self.previous=0
            return 0
        raw=grab.grab(dict(left=x-r,top=y-r,width=2*r,height=2*r))
        item=self.identify(Image.frombytes('RGB',raw.size,raw.rgb),bank,view['height'])
        old,self.previous=self.previous,item
        return item if old==item else 0
