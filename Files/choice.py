"""Local recognition of hero names and owned souvenirs on the bottom HUD."""
from collections import defaultdict
from functools import lru_cache
from statistics import median
from PIL import Image
import numpy as np
import cv2
import hero_reader

def vector(pic):
    v=cv2.resize(pic,(16,16),interpolation=cv2.INTER_AREA)[2:-2,2:-2].astype(np.float32)
    v-=v.mean()
    return v.reshape(-1)/max(1.,np.linalg.norm(v))

@lru_cache(2)
def templates(hero):
    from souvenirs import POOLS,picture
    groups=defaultdict(list)
    for r in POOLS.get(hero,[]):
        im=picture(r[0])
        groups[im.tobytes()].append(r[0])
    return list(groups.values()),np.array([vector(np.asarray(picture(ids[0]))) for ids in groups.values()])

def strip(game):
    h=game['height']
    w=min(game['width'],round(h*1.53))
    return dict(left=game['left']+(game['width']+w)//2-round(.4*h),
                top=game['top']+round(h*.925),width=round(.4*h),height=round(.07*h))

def owned(image,hero):
    groups,bank=templates(hero)
    if len(groups)<2:return ()
    rgb=cv2.resize(np.asarray(image.convert('RGB')),(460,80))
    candidates=[]
    # Only the small round medallions below the SOUVENIRS caption.
    for y in (34,38,42):
        for x in range(40,422,3):
            for r in (20,23):
                v=vector(rgb[y-r:y+r,x-r:x+r])
                scores=np.einsum('ij,j->i',bank,v)
                k,j=scores.argsort()[-2:]
                if len(groups[j])==1 and scores[j]>.82 and scores[j]-scores[k]>.10:
                    candidates.append((scores[j],x,groups[j][0]))
    hits=[]
    for _,x,i in sorted(candidates,reverse=True):
        if not any(abs(x-a)<36 or i==b for a,b in hits):hits.append((x,i))
    return tuple(i for x,i in sorted(hits))

@lru_cache(32)
def report(hero,ids,found=()):
    from offers import describe
    suggestion=describe(hero,found,ids)
    if not ids:return suggestion
    from souvenirs import title,rank
    def pct(v):return '—' if v is None else f'{v:.1f}%'
    return (suggestion+'\n' if suggestion else '')+'Owned 已持有 · Held 持有 / Picked 选取\n'+'\n'.join(
        f'{title(r[0])}  {pct(r[1])} / {pct(r[5])}' for r in rank(hero,1,ids=ids))

def advice(hero,ids):
    from souvenirs import rank,title
    rows=rank(hero,1,ids=set(ids))
    if not rows:return ''
    rated=[r for r in rows if r[5] is not None]
    if not rated:return 'No pick data / 暂无选取数据'
    best=rated[0]
    rates=[r[5] for r in rank(hero,1) if r[5] is not None]
    if len(rated)<len(rows):label='Partial data 数据不全'
    elif len(rated)>1 and best[5]==rated[1][5]:label='Tie 并列'
    elif best[5]<median(rates):label='Below median 低于中位数'
    else:label='Consider 可考虑'
    return f'{label} · {title(best[0])}  {best[5]:.1f}%'

class Scan:
    def __init__(self):
        self.lock=hero_reader.HeroLock()
        self.previous=None
        self.confirmed=()
        self.hero=0
        self.cache=None
    def confirm(self,hero,ids):
        if hero!=self.hero:
            self.hero=hero
            self.confirmed=()
            self.previous=None
        if ids==self.previous:self.confirmed=ids
        self.previous=ids
        return self.confirmed
    def read(self,game,fixed=0,scan_bag=True):
        import mss
        from offers import region,detect
        if not game:
            self.confirm(0,())
            return 0,(),()
        with getattr(mss,'MSS',mss.mss)() as grab:
            def capture(area):
                shot=grab.grab(area)
                return Image.frombytes('RGB',shot.size,shot.rgb)
            hero=fixed or self.lock.feed(hero_reader.identify(capture(hero_reader.hud_box(game))))
            if not hero or not scan_bag:
                self.confirm(0,())
                return hero,(),()
            im=capture(strip(game))
            area=region(game)
            found=detect(capture(area),hero) if area else ()
        key=(hero,im.size,im.tobytes())
        if self.cache!=key:
            self.result=owned(im,hero)
            self.cache=key
        confirmed=self.confirm(hero,(self.result,found))
        if not confirmed:return hero,(),()
        return hero,confirmed[0],confirmed[1] if confirmed[1]==found else ()

def monitor(root,game,context,publish):
    """One capture at a time. All interaction with Tk stays in the UI thread."""
    from concurrent.futures import ThreadPoolExecutor
    pool=ThreadPoolExecutor(max_workers=1)
    reader=Scan()
    task=None
    source=None
    def poll():
        nonlocal task,source
        delay=480
        try:
            active=context()
            if task is not None and not task.done():
                delay=60
                return
            if task is not None:
                result=task
                task=None
                if source==active and active:
                    publish(*result.result())
                return
            if active:
                fixed,scan_bag=active
                if active!=source:
                    reader.previous=None
                    reader.confirmed=()
                    if not source:reader.lock=hero_reader.HeroLock()
                source=active
                task=pool.submit(reader.read,game(),fixed,scan_bag)
                delay=75
            else:source=None
        except Exception:
            publish(0,())
        finally:root.after(delay,poll)
    root.bind('<Destroy>',lambda e:pool.shutdown(wait=False,cancel_futures=True) if e.widget==root else None,add='+')
    root.after(350,poll)
