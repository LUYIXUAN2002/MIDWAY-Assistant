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

def locate(pic):
    a=np.asarray(pic.convert('RGB').resize((768,432),Image.Resampling.BILINEAR))
    return detect(a[48:350,125:650])

def detect(field):
    r,g,b=field.astype(np.int16).transpose(2,0,1)
    m=np.clip((g-b)*2,0,200).astype('uint8')
    for ref in pads():
        _,v,_,(x,y)=cv2.minMaxLoc(cv2.matchTemplate(m,ref,cv2.TM_CCOEFF_NORMED))
        if v>.865:return 'Star button 星形按钮',x+141,y+58
    pt=lettering(field)
    if pt:return 'Possible exit 疑似出口',pt[0]+125,pt[1]+48

def hint(mark):
    label,x,y=mark
    dx=0 if abs(x-384)<67 else 1 if x>384 else -1
    dy=0 if abs(y-216)<23 else 1 if y>216 else -1
    arrow=('↖','↑','↗','←','◎','→','↙','↓','↘')[(dy+1)*3+dx+1]
    if label.startswith(('Gate closed','Entrance only')):return label
    if 'Exit on minimap' in label:return label.replace('Exit on minimap',arrow+' Exit on minimap')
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
        scale=h/1152
        mini=dict(left=game['left']+round(scale*18),top=game['top']+round(scale*934),
                  width=round(200*scale),height=round(200*scale))
        mark=guidance(np.asarray(capture(rect).resize((525,302),Image.Resampling.BILINEAR)),minimap(capture(mini)))
        self.message=''
        if mark and self.last and mark[0]==self.last[0] and abs(mark[1]-self.last[1])+abs(mark[2]-self.last[2])<35:
            self.message=hint(mark)
        self.last=mark
        return self.message
@lru_cache(1)
def doors():
    with np.load(Path(__file__).with_name('doors.npz'),allow_pickle=False) as data:
        return tuple(data[str(i)] for i in range(3))

def doorway(field):
    gray=cv2.cvtColor(field,cv2.COLOR_RGB2GRAY)
    edges=cv2.GaussianBlur(cv2.convertScaleAbs(cv2.Laplacian(gray,cv2.CV_16S,ksize=3)),(3,3),0)
    hits=[]
    for i,t in enumerate(doors()):
        _,v,_,(x,y)=cv2.minMaxLoc(cv2.matchTemplate(edges,t,cv2.TM_CCOEFF_NORMED))
        hits.append((v,i,x+125+t.shape[1]//2,y+48+t.shape[0]//2))
    return max(hits)

def minimap(pic):
    r,g,b=np.asarray(pic.convert('RGB').resize((200,200)),dtype=np.int16).transpose(2,0,1)
    green=((g>150)&(g>r+90)&(g>b+90)).astype(np.uint8)
    marks=[]
    for x,y,w,h,n in cv2.connectedComponentsWithStats(green)[2][1:]:
        if not (5<=w<=22 and 5<=h<=22 and 43<=n<=295 and n>.42*w*h):continue
        if min(x,y,200-x-w,200-y-h)>13:continue
        marks.append((int(x+w/2),int(y+h/2)))
    return marks[0] if len(marks)==1 else None

def guidance(field,marker):
    v,kind,x,y=doorway(field)
    if v>.57 and kind==2:
        return 'Gate closed · Stand on a star / 门未开，站上星形按钮',384,216
    if marker:
        mx,my=marker
        direction=('upper ' if my<65 else 'lower ' if my>135 else '')+('left' if mx<65 else 'right' if mx>135 else 'center')
        zh=('左' if mx<65 else '右' if mx>135 else '')+('上' if my<65 else '下' if my>135 else '侧')
        prefix='Entrance here · 这里是入口\n' if v>.57 and kind==0 else ''
        if v>.57 and kind==1:
            return 'Exit gate 出口 · See minimap 小地图 '+direction+' '+zh,x,y
        return prefix+'Exit on minimap 小地图出口 · '+direction+' '+zh,round(mx*3.84),round(my*2.16)
    if v>.57 and kind==0:return 'Entrance only 入口 · Find exit 找出口',384,216
    return detect(field)

