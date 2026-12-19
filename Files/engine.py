import numpy as np
from tracker import Watch
from vision import begin,pause_score
import cv2
from functools import lru_cache
@lru_cache(2)
def coordinates(h,w):
    x=np.linspace(0,w-1,900).astype(np.int16)
    y=np.linspace(0,h-1,506).astype(np.int16)
    return np.stack(np.meshgrid(x,y),axis=-1)

def crop(frame):
    size=frame.shape[:2]
    pixels=cv2.remap(frame,coordinates(*size),None,cv2.INTER_NEAREST)
    return cv2.cvtColor(pixels,cv2.COLOR_BGR2RGB)

def preview(img):
    return b'P6\n360 202\n255\n'+img[np.arange(202)[:,None]*5//2,np.arange(360)*5//2].tobytes()
class Session:
    def __init__(self,red=False):
        self.watch=Watch(red)
        self.status='Waiting'
        self.last=None
        self.paused=False
        self.resume_count=0
        self.pause_time=0.
        self.pause_start=None
        self.still=False
        self.n=0
        self.finished=False
    def stage(self):
        w=self.watch
        if w.state=='Locked':return 'START • BEFORE SHUFFLE'
        if w.state=='Tracking':return 'IN MOTION • NOT FINAL'
        if w.state=='Result':
            if w.result is None:return 'LAST SEEN • TRACK LOST'
            return 'PARTIAL MAP • AMBER = UNCERTAIN' if w.result<0 or w.doubt.any() or any(v[2] for v in w.rewards) else 'PREDICTED MAP'
        return None
    def process(self,img,t):
        if self.finished:return
        # BEGIN is terminal, even for a replay paused on the result.
        if begin(img):
            self.finished=True
            msg=self.watch.freeze(t-self.pause_time)
            self.status='BEGIN • capture stopped'
            return msg
        if img[::6,::6].max()<16:
            self.status='Black image • check video or display mode'
            if not self.paused and self.watch.state=="Tracking":self.watch.doubt[:]=True
            return
        score=pause_score(img)
        if score>=(.34 if self.paused else .52):
            if not self.paused:self.pause_start=t
            self.paused=True
            self.resume_count=0
            self.status='Playback paused • map frozen'
            return
        if self.paused:
            self.resume_count+=1
            if self.resume_count<2:return
            self.pause_time+=t-self.pause_start
            self.paused=False
            self.pause_start=None
        t-=self.pause_time
        # An unchanged board must not advance a pending swap. Ignore
        # single-tile changes like a cursor, the app panel and replay HUD.
        if self.watch.state=='Tracking':
            w=self.watch
            if self.last is not None:
                x,y=self.reference.T
                x=(x[:,None,None]+np.arange(-16,17,3)).clip(0,899)
                y=(y[:,None,None]+np.arange(-12,13,3)[:,None]).clip(0,505)
                diff=np.abs(img[y,x,1].astype('i')-self.last[y,x])
                if ((diff>10).sum((1,2))>=7).sum()<2:
                    self.still=True
                    self.status='Still board • holding map'
                    w.last=t
                    return
            self.last=img[:,:,1].copy()
            self.reference=w.slots.round().astype(int)
        else:self.last=None
        self.still=False
        self.n+=1
        msg=self.watch.update(img,t)
        w=self.watch
        state=w.detail if w.state=='Scanning' else w.message
        if w.state=='Locked' and (w.hits or not w.direct):state+=f' • {w.hits}/24 lids'
        self.status=state+' • Frame '+str(self.n)
        return msg
    def point(self):
        w=self.watch
        if w.state in ('Tracking','Result') and w.message!='Lost track':
            return tuple(w.pos[w.target]*.4)
        return None

def trim_bars(img):
    # Trim symmetric near-black margins only if they bring the image closer to 16:9.
    h,w=img.shape[:2]
    if abs(w/h-16/9)<.035:return img
    if w/h>16/9:
        n=round((w-h*16/9)/2)
        if n>4 and max(img[::6,:n-3,:3].mean(),img[::6,-n+3:,:3].mean())<10:
            return img[:,n:w-n]
    else:
        n=round((h-w*9/16)/2)
        if n>4 and max(img[:n-3,::6,:3].mean(),img[-n+3:,::6,:3].mean())<10:
            return img[n:h-n]
    return img
