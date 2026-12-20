"""Local Midway shop reader. No input synthesis or purchases."""
from collections import Counter
from pathlib import Path
from functools import lru_cache
from PIL import Image
import numpy as np, cv2,json
from item_tree import INDEX,thumbnail,ITEMS,ROUTES,name,breakdown

def region(game,x,y,w,h):
    s=game['height']/1152
    return dict(left=game['left']+game['width']//2+round((x-1024)*s),top=game['top']+round(y*s),
                width=round(s*w),height=round(s*h))

def visible(probe):
    a=np.asarray(probe.resize((240,12)),float)
    bars=a.mean(axis=1)
    k=bars.mean(axis=1).argmax()
    return bars[k,0]>105 and bars[k,0]>bars[k,2]+12 and np.std(a[k,:,0])<38 and bars[k].mean()-bars[-1].mean()>40

def feature(pic):
    v=cv2.resize(pic,(16,12),interpolation=cv2.INTER_AREA)[1:-1,1:-1].astype(np.float32).ravel()
    v-=v.mean()
    return v/max(1,np.linalg.norm(v))

OTHER={401:'Black King Bar / 黑皇杖',402:'Mekansm / 梅肯斯姆',403:'Headdress / 回复头巾'}
def title(i):return OTHER.get(i) or name(i)
@lru_cache(1)
def icons():
    bank={i:feature(np.asarray(thumbnail(i))) for i in INDEX}
    for k,v in json.loads(Path(__file__).with_name('shop_icons.json').read_text()).items():
        bank[int(k)]=np.frombuffer(bytes.fromhex(v),dtype=np.int8).astype(np.float32)/850
    return list(bank),np.array(list(bank.values()))

def identify(a,x,y,w,h):
    keys,bank=icons()
    v=feature(a[y-h//2:y+h//2,x-w//2:x+w//2])
    scores=np.einsum('ij,j->i',bank,v)
    j,k=scores.argsort()[-2:]
    if scores[k]>.81 and scores[k]-scores[j]>.075:return keys[k]

def mask(im):
    r,g,b=im.astype(np.int16).transpose(2,0,1)
    return ((r>140)&(r-b>60)&(r-g>3)&((g>115)|(r-g>75))).astype('uint8')

def glyph(m):
    h,w=m.shape
    return np.r_[cv2.resize(m.astype(np.float32),(9,13),interpolation=cv2.INTER_AREA).ravel(),np.full(10,w/h,dtype=np.float32)]

@lru_cache(1)
def digits():
    bank=[]
    keys=[]
    for k,w,h,v in json.loads(Path(__file__).with_name('shop_digits.json').read_text()):
        m=np.unpackbits(np.frombuffer(bytes.fromhex(v),dtype=np.uint8))[:w*h].reshape(h,w)
        bank.append(glyph(m))
        keys.append(int(k))
    return np.array(keys),np.array(bank)

def price(pic):
    m=mask(pic)
    boxes=sorted((int(x),int(y),int(w),int(h)) for x,y,w,h,n in cv2.connectedComponentsWithStats(m)[2][1:] if 9<=h<=18 and 2<=w<=13 and n>=15)
    if not 3<=len(boxes)<=5:return None
    if m.shape[1]==62 and len(boxes)==3 and boxes[0][0]<12:return None
    # A separated thousands digit must not vanish and turn 1,600 into 600.
    if len(boxes)==3 and boxes[0][0]>55 and m[:,max(0,boxes[0][0]-18):boxes[0][0]-6].sum()>12:return None
    if any(not 6<=b[0]+b[2]/2-a[0]-a[2]/2<=20 or abs(b[1]-a[1])>3 for a,b in zip(boxes,boxes[1:])):return None
    if len(boxes)==3 and boxes[1][0]-boxes[0][0]>13:return None
    keys,bank=digits()
    result=0
    for x,y,w,h in boxes:
        err=np.square(bank-glyph(m[y:y+h,x:x+w])).mean(axis=1)
        scores=np.ones(10)
        np.minimum.at(scores,keys,err)
        i,j=scores.argsort()[:2]
        if scores[i]>.082 or scores[j]-scores[i]<.009:return None
        if not result and not i:return None
        result=result*10+int(i)
    return result if result>=100 else None

def scan(pic,hero=0):
    a=np.asarray(pic.resize((1250,610)))
    offers=[]
    for j,x in enumerate([160,481,803]):
        item=identify(a,x,56,84,60)
        if item:offers.append((j,item,price(a[95:120,x-15:x+47]),True))
    if len(offers)<2:return ()
    for j,x in enumerate([59,382,705]):
        last=-100
        for y in range(168,578,2):
            if y-last<58:continue
            item=identify(a,x,y,66,48)
            if not item:continue
            p=price(a[y-2:y+20,x+40:x+146])
            if p is not None:
                offers.append((j,item,p,False))
                last=y
    for y in (208,310,325):
        item=identify(a,1030,y,52,38)
        if not item:continue
        p=price(a[y+31:y+58,1114:1172])
        if p:offers.append((3,item,p,False))
    if hero:
        from choice import templates
        from souvenirs import title as souvenir_name
        from choice import vector
        groups,bank=templates(hero)
        if len(groups)>1:
            for y in (208,310,325):
                v=vector(a[y-19:y+19,1011:1049])
                scores=np.einsum('ij,j->i',bank,v)
                j,k=scores.argsort()[-2:]
                if scores[k]>.86 and scores[k]-scores[j]>.09 and len(groups[k])==1:
                    p=price(a[y+31:y+58,1114:1172])
                    if p:offers.append((3,souvenir_name(groups[k][0]),p,False))
    return tuple(dict.fromkeys(offers))

def read(capture,game):
    if game['width']<1.22*game['height']:return ()
    if not visible(capture(region(game,600,92,850,12))):return ()
    return scan(capture(region(game,380,170,1250,610)))

def link(item,bag,hero=0):
    """Only credit a path if it actually consumes something in this inventory."""
    def allowed(i):
        pool=ITEMS.get(i,{}).get('heroes',[])
        return not hero or not pool or hero in pool
    if item in ROUTES and allowed(item) and not bag[item]:
        uses=False
        for n,path in enumerate(ROUTES[item]):
            missing,_,_=breakdown(item,n,bag)
            if not missing:return 'Ready 可合成'
            if bag.keys()&set(path):uses=True
        if uses:return 'Upgrade 可升级'
    from shop import advice
    hint=advice(item,list(bag.elements()),hero)
    if hint and hint[0] in ('ready','linked') and not bag[hint[1]] and any(len(path)>1 and item in path and (Counter(path)&bag) for path in ROUTES[hint[1]]):
        return '→ '+title(hint[1])
    for goal,paths in ROUTES.items():
        if not allowed(goal) or bag[goal]:continue
        for path in paths:
            left=Counter(path)-bag
            if left[item] and sum(left.values())<len(path):
                return '→ '+title(goal)
    return ''

def payment(p,gold):
    if p is None:return 'Check price 核对价格'
    if gold is None:return f'{p:,} G · Check gold 核对金币'
    return f'{p:,} G  '+(f'✓ Left 剩 {gold-p:,}' if gold>=p else f'Short 缺 {p-gold:,}')

def lines(offers,slots,hero,gold):
    bag=Counter(i for i in slots if i)
    rows=[]
    for j,i,p,whole in offers:
        reason=link(i,bag,hero) if isinstance(i,int) else ''
        color='#FFD17C' if p is None or gold is None else '#FF9080' if p>gold else '#7FFCC1'
        pos=['L 左','M 中','R 右','Sale 限时'][j]
        text=f'{pos}  {title(i) if isinstance(i,int) else i}  ·  {payment(p,gold)}'
        if reason:text+='\n◆ '+reason
        rows.append((not reason,not whole,j,text,color,i))
    return sorted(rows,key=lambda row:row[:3])

def quote(offers,target):
    matches={p for j,i,p,whole in offers if i==target and p is not None}
    return next(iter(matches)) if len(matches)==1 else None

class Watch:
    def __init__(self):
        self.previous=()
        self.last=None
    def feed(self,rows):
        result=rows if rows==self.previous else ()
        self.previous=rows
        return result
    def check(self,capture,game,hero=0):
        if game['width']<1.22*game['height'] or not visible(capture(region(game,600,92,850,12))):
            self.last=None
            return self.feed(())
        pic=capture(region(game,380,170,1250,610))
        stamp=(hero,pic.resize((260,122)).tobytes())
        if self.last==stamp:return self.feed(self.previous)
        result=scan(pic,hero)
        self.last=stamp
        return self.feed(result)
