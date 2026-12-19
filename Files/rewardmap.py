from theme import BLUE,ORANGE,NAVY,WHITE,MUTED,AMBER,TITLE,mark,INK
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import numpy as np
COLORS={'goldB':'#FFDA57','goldS':'#ffeac0','Heart':'#FF9FAA','book':'#99E8FF','?':'#bacbde'}
def features(tile):
    # Limit scoring to the reward, excluding the tan base and most of the HUD.
    r,g,b=tile[:31,3:41].astype(float).transpose(2,0,1)
    red=(r>105)&(r>g*1.65)&(r>b*1.35)
    gold=(r>182)&(g>123)&(g>b*1.39)&(r>=g*.96)&(r-b>73)
    blue=(b>80)&(b>r*1.22)&(b>g*1.09)
    def component(mask,anchor=None):
        seen=mask.copy()
        best=(0,0,0)
        seeds=mask if anchor is None else anchor
        for y,x in zip(*seeds.nonzero()):
            if not seen[y,x]:continue
            seen[y,x]=False
            stack=[(int(y),int(x))]
            left=right=int(x)
            top=bottom=int(y)
            n=0
            while stack:
                yy,xx=stack.pop()
                n+=1
                left=min(left,xx);right=max(right,xx)
                top=min(top,yy);bottom=max(bottom,yy)
                for v,u in ((yy,xx+1),(yy,xx-1),(yy+1,xx),(yy-1,xx)):
                    if 0<=v<31 and 0<=u<38 and seen[v,u]:
                        seen[v,u]=False
                        stack.append((v,u))
            if n>best[0]:best=(n,right-left+1,bottom-top+1)
        return best
    heart=component(red)[0]
    coin,cw,ch=component(gold)
    pages=component(blue)[0]
    # A bag can have a small gold opening above a much larger purple body.
    cloth=(b>=47)&(b>r+14)&(b>g+14)&(b<195)&(r>21)&(g>19)
    connected=gold|cloth
    # Allow a one-pixel seam between the opening and the fabric.
    connected[1:-1]|=(gold[:-2]&cloth[2:])|(cloth[:-2]&gold[2:])
    n,width,height=component(connected,gold)
    if width>35 or height>30 or n<.32*width*height:
        width,height,n=cw,ch,coin
    return heart,coin,pages,width,height,n,((b>g*1.4)&(b>r*2)&(b>105)).sum()

def classify_board(tiles,spacing=None):
    feats=np.array([features(t) for t in tiles],float)
    heart,coin,pages,width,height,pixels,bookblue=feats.T
    rows=np.arange(24)//6
    scale=np.array([.80,.94,1.09,1.28])[rows]
    if spacing is not None:
        scale=scale*np.clip(np.asarray(spacing)/np.array([70,79,88,99])[rows],.75,1.4)**2
    area=coin/scale
    hearts=(heart>36*scale)&(heart>coin)
    books=(pages>40*scale)&((area<12)|((area<40)&(bookblue>55)))&~hearts
    usable=~(books|hearts)&(area>=6)&(area<540)
    ids=np.where(usable)[0]
    # Estimate footprint from two dimensions. Cap the influence of thin streaks.
    footprint=width*height
    sizes=(.72*footprint+.2*pixels+.08*coin)/scale
    threshold=110.
    separated=False
    if len(ids)>=3:
        v=np.sort(sizes[ids])
        lo,hi=v[0],v[-1]
        for _ in range(6):
            split=np.sqrt(lo*hi)
            small=v[v<=split];big=v[v>split]
            if not len(small) or not len(big):break
            lo,hi=np.median(small),np.median(big)
        if hi>lo*1.70 and hi>=45 and lo<=180:
            threshold=float(np.clip(np.sqrt(lo*hi),30,235))
            separated=True
    out=[]
    for i,t in enumerate(tiles):
        if hearts[i]:label,weak='Heart',heart[i]<77*scale[i]
        elif books[i]:label,weak='book',pages[i]<70*scale[i]
        elif usable[i]:
            label='goldB' if sizes[i]>=threshold else 'goldS'
            weak=abs(np.log(sizes[i]/threshold))<.19 or area[i]<10 or not separated or max(width[i],height[i])>2.8*min(width[i],height[i])
        else:label,weak='?',True
        out.append((t,label,bool(weak)))
    return out

def remember(img,points):
    dx=np.diff(points[:,0].reshape(4,6),axis=1)
    pitch=np.repeat(np.median(dx,axis=1),6)
    padded=np.pad(img,((34,10),(22,22),(0,0)))
    return classify_board([padded[y:y+44,x:x+44].copy() for x,y in points],pitch)

def consensus(samples):
    from collections import Counter
    out=[]
    for group in zip(*samples):
        votes=Counter(l for _,l,_ in group)
        label,n=votes.most_common(1)[0]
        choices=[e for e in group if e[1]==label]
        tile,_,_=choices[len(choices)//2]
        if n*2<=len(group) and n<2:label='?'
        weak=n*3<2*len(group) or sum(not e[2] for e in choices)*2<=n or len(group)<2
        out.append((tile,label,weak))
    return out

def mapping(w):
    # Only accept a mutually nearest pair inside the slot. Never fill holes
    # by moving unmatched rewards to unrelated slots.
    d=np.linalg.norm(w.pos[:,None]-w.slots[None,:],axis=2)
    closest=d.argmin(1)
    order=[]
    for j in range(24):
        candidates=np.where((closest==j)&(d[:,j]<26))[0]
        if len(candidates)!=1:
            order.append((None,True))
            continue
        i=int(candidates[0])
        if w.miss[i]>=3 or w.broken[i]:
            order.append((None,True))
        else:
            order.append((i,bool(w.doubt[i] or d[i,j]>17 or w.miss[i])))
    return order

@lru_cache(None)
def font(size):
    for face in ('msyhbd.ttc','msyh.ttc','simhei.ttf','simsun.ttc','NotoSansCJK-Bold.ttc','segoeuib.ttf','DejaVuSans-Bold.ttf'):
        try:return ImageFont.truetype(face,size)
        except OSError:pass
    return ImageFont.load_default()
CODES={'goldB':'GB','goldS':'GS','book':'BO','Heart':'HA','?':'?'}
def snapshot(w,stage):
    initial=stage.startswith('START')
    order=[(j,False) for j in range(24)] if initial else mapping(w)
    cells=tuple((w.rewards[i][1],bool(weak or w.rewards[i][2]))
                if i is not None else ('?',True) for i,weak in order)
    return stage,cells

def render(board):
    stage,cells=board
    im=Image.new('RGB',(1080,700),NAVY)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,1079,62),fill=BLUE)
    d.rectangle((0,61,1079,66),fill=ORANGE)
    d.polygon([(0,0),(448,0),(416,62),(0,62)],fill=ORANGE)
    icon=mark(51)
    im.paste(icon,(12,5),icon)
    d.text((70,31),TITLE,font=font(18),fill=INK,anchor='lm')
    d.text((1052,31),stage,font=font(24),fill=WHITE,anchor='rm')
    for c in range(6):
        d.text((157+165*c,94),str(c+1),font=font(33),fill=MUTED,anchor='mm')
    for r in range(4):
        d.text((39,180+124*r),'ABCD'[r],font=font(33),fill=MUTED,anchor='mm')
    for j,(label,weak) in enumerate(cells):
        x=80+j%6*165;y=122+j//6*124
        d.rounded_rectangle((x,y,x+154,y+114),12,fill=BLUE,outline=AMBER if weak else '#2446C8',width=4)
        d.text((x+77,y+55),CODES[label],anchor='mm',font=font(65),fill=COLORS[label])
    for i,(item,key) in enumerate([('goldB','GB 500 Big 大袋'),('goldS','GS 150 Small 小袋'),('book','BO Book 书'),('Heart','HA Life 生命')]):
        d.text((145+263*i,652),key,font=font(25),fill=COLORS[item],anchor='mm')
    return im

def draw_map(w,stage='PREDICTED MAP 预测地图'):
    return render(snapshot(w,stage))
