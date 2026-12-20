"""Automatic screen-relative hints. Never issue game movement."""
from pathlib import Path
from functools import lru_cache
import time,cv2,numpy as np
from PIL import Image,ImageFont,ImageDraw

@lru_cache(1)
def pads():
    return np.load(Path(__file__).with_name('star_mark.npy'),allow_pickle=False)

@lru_cache(1)
def signs():
    result=[]
    for font in ('arialbd.ttf','timesbd.ttf','DejaVuSans-Bold.ttf','msyhbd.ttc'):
        try:f=ImageFont.truetype(font,26)
        except OSError:continue
        for text in (('EXIT','出口') if font=='msyhbd.ttc' else ('EXIT',)):
            a=Image.new('L',(160,40))
            ImageDraw.Draw(a).text((1,1),text,font=f,fill=255)
            b=a.crop(a.getbbox())
            result.append(np.asarray(b.resize((64,20))))
    return result

def lettering(rgb):
    if not signs():return None
    gray=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
    mask=(gray>175).astype(np.uint8)*255
    lines=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((1,7),np.uint8))
    for x,y,w,h,n in cv2.connectedComponentsWithStats(lines)[2][1:]:
        if not (8<=h<=38 and 1.7<w/h<4.4 and n>.4*w*h):continue
        crop=cv2.resize(mask[y:y+h,x:x+w],(64,20))
        if any(cv2.matchTemplate(crop,t,cv2.TM_CCOEFF_NORMED)[0,0]>.75 for t in signs()):
            return int(x+w/2),int(y+h/2)

def passage(rgb):
    # A central gap between two tall red curtain panels. Require a clear opening.
    r,g,b=rgb.astype(np.int16).transpose(2,0,1)
    red=((r>75)&(r>g*1.75)&(r>b*1.42)).astype(np.uint8)
    curtain=cv2.morphologyEx(red,cv2.MORPH_CLOSE,np.ones((9,5),np.uint8))
    bars=[(int(x),int(y),int(w),int(h)) for x,y,w,h,n in cv2.connectedComponentsWithStats(curtain)[2][1:]
          if h>=45 and 8<=w<=85 and h>1.25*w and n>w*h*.45]
    for x,y,w,h in sorted(bars):
        for X,Y,W,H in bars:
            span=X-x-w
            if not (38<span<180 and abs(y-Y)<15 and .68<h/H<1.5):continue
            top=max(y,Y)
            bottom=min(y+h,Y+H)
            gap=rgb[top:bottom,x+w:X]
            if gap.mean()<56 and red[top:bottom,x+w:X].mean()<.045 and gap.std()>6:
                return (x+w+X)//2,(top+bottom)//2

def locate(pic):
    a=np.asarray(pic.convert('RGB').resize((768,432),Image.Resampling.BILINEAR))
    return detect(a[48:350,125:650])

def detect(field):
    r,g,b=field.astype(np.int16).transpose(2,0,1)
    m=np.clip((g-b)*2,0,200).astype('uint8')
    for ref in pads():
        _,v,_,(x,y)=cv2.minMaxLoc(cv2.matchTemplate(m,ref,cv2.TM_CCOEFF_NORMED))
        if v>.865:return 'Star button 星形按钮',x+141,y+58
    pt=lettering(field) or passage(field)
    if pt:return 'Possible exit 疑似出口',pt[0]+125,pt[1]+48

def hint(mark):
    label,x,y=mark
    dx=0 if abs(x-384)<67 else 1 if x>384 else -1
    dy=0 if abs(y-216)<23 else 1 if y>216 else -1
    arrow=('↖','↑','↗','←','◎','→','↙','↓','↘')[(dy+1)*3+dx+1]
    return f'{arrow} {label} · Screen 屏幕 {round(x/7.68)}% → {round(y/4.32)}% ↓'

class Watch:
    def __init__(self):
        self.last=None
        self.message=''
        self.next=0
    def check(self,capture,game):
        now=time.monotonic()
        if now<self.next:return self.message
        if now-self.next>1:self.last=None
        self.next=now+.75
        w,h=game['width'],game['height']
        rect=dict(left=game['left']+round(w*125/768),top=game['top']+round(h*48/432),
                  width=round(w*525/768),height=round(h*302/432))
        mark=detect(np.asarray(capture(rect).resize((525,302),Image.Resampling.BILINEAR)))
        self.message=''
        if mark and self.last and mark[0]==self.last[0] and abs(mark[1]-self.last[1])+abs(mark[2]-self.last[2])<35:
            self.message=hint(mark)
        self.last=mark
        return self.message
