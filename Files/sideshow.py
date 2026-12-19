"""Experimental, screen-only sideshow aids. Imported only on explicit opt-in."""
from functools import lru_cache
import numpy as np
from PIL import Image,ImageFont,ImageDraw

SHOWS=[
 ('Hero Cannonball','英雄大炮','Aim for targets. Avoid red ones. / 击中目标，避开红靶。'),
 ('Balance Act','走钢丝','Stay on the rope and watch for daggers. / 保持平衡，留意飞刀。'),
 ('Mystery Shuffle','猜箱子','Start Shuffle before the reveal. / 展示奖励前点击开始洗牌。'),
 ('Unicycle Derby','独轮车','Collect coins and avoid bananas. / 收集金币，避开香蕉。'),
 ('Globetrotting','接金币','Check wind and avoid bombs. / 留意风向，避开炸弹。'),
 ('Big Top Brawl','大乱斗','Fight until the timer ends. / 战斗至倒计时结束。')]
def title(i):
    return ' / '.join(SHOWS[i][:2])

def descriptor(mask):
    y,x=np.where(mask)
    if x.size<20:return None
    a=mask[y.min():y.max()+1,x.min():x.max()+1]
    h,w=a.shape
    if h<4 or w<12:return None
    v=np.asarray(Image.fromarray(a.astype('uint8')*255).resize((100,12),Image.Resampling.BILINEAR),dtype='f')
    v-=v.mean()
    return w/h,v.ravel()/max(1,np.linalg.norm(v))

@lru_cache(1)
def templates():
    bank=[]
    for lang,faces in enumerate([('timesbd.ttf','georgiab.ttf','DejaVuSerif-Bold.ttf','LiberationSerif-Bold.ttf'),
                                 ('msyhbd.ttc','simsun.ttc','NotoSansCJK-Bold.ttc')]):
        for face in faces:
            try:f=ImageFont.truetype(face,26)
            except OSError:continue
            # Include whole strings with native kerning at the HUD size.
            normal=ImageFont.truetype(face,18)
            for i,row in enumerate(SHOWS):
                text=row[lang].upper()
                sample=Image.new('L',(500,50))
                ImageDraw.Draw(sample).text((250,25),text,font=normal,fill=255,anchor='mm')
                desc=descriptor(np.asarray(sample)>136)
                if desc is not None:bank.append((i,*desc))
                for gap in [0,2,4]:
                    im=Image.new('L',(500,50))
                    d=ImageDraw.Draw(im)
                    x=1
                    for ch in row[lang].upper():
                        d.text((x,0),ch,fill=255,font=f)
                        x+=f.getlength(ch)+gap
                    if not im.getbbox():continue
                    for height in [8,14]:
                        part=im.crop(im.getbbox())
                        sample=part.resize((round(part.width*height/part.height),height))
                        desc=descriptor(np.asarray(sample)>110)
                        if desc is not None:bank.append((i,*desc))
    return bank

def identify(frame):
    # Fixed upper-left activity ribbon in the standard 16:9 HUD.
    crop=frame.resize((2048,1152),Image.Resampling.BILINEAR) if frame.size!=(2048,1152) else frame
    a=np.asarray(crop.crop((24,136,303,177)),dtype='f')
    r,g,b=a.transpose(2,0,1)
    mask=(r>145)&(g>125)&(b>82)&(r>=g*.90)&(g>b*.84)
    rows=np.flatnonzero(mask.sum(axis=1)>4)
    if not len(rows):return None
    blocks=np.split(rows,np.where(np.diff(rows)>2)[0]+1)
    block=max(blocks,key=len)
    if not 7<=len(block)<=26:return None
    cut=mask[block[0]:block[-1]+1]
    xs=np.where(cut)[1]
    if abs((xs.min()+xs.max())/2-138)>28:return None
    desc=descriptor(cut)
    if desc is None:return None
    aspect,vec=desc
    scores=np.full(len(SHOWS),-2.)
    for i,ratio,ref in templates():
        scores[i]=max(scores[i],np.dot(ref,vec)-.4*abs(np.log(aspect/ratio)))
    two,best=scores.argsort()[-2:]
    if scores[best]>.39 and scores[best]-scores[two]>.07:return int(best)

class Lock:
    def __init__(self):
        self.current=self.last=None
        self.count=0
    def feed(self,i):
        self.count=self.count+1 if i==self.last else 1
        self.last=i
        if self.count>=(5 if i is None else 2):self.current=i
        return self.current

def path(points):
    start,end=np.asarray(points[:2],dtype=float)
    t=np.linspace(0,1,81)[:,None]
    line=start+(end-start)*t
    if len(points)==3:line+=4*t*(1-t)*(np.asarray(points[2])-(start+end)/2)
    return line

def red_on_path(frame,curve):
    a=np.asarray(frame.convert('RGB'),dtype='f')
    for x,y in np.rint(curve[4:-4]).astype(int):
        if not (3<=x<frame.width-3 and 3<=y<frame.height-3):continue
        r,g,b=a[y-3:y+4,x-3:x+4].transpose(2,0,1)
        if ((r>145)&(r>1.65*g)&(r>1.55*b)).sum()>14:return True
    return False

def correction(ends,point):
    a,b=np.asarray(ends,dtype=float)
    d=b-a
    if d@d<100:return None
    return a+d*np.clip((point-a)@d/(d@d),0,1)-point

def patch(frame,p):
    x,y=map(int,p)
    if not 8<=x<frame.width-8 or not 8<=y<frame.height-8:return None
    ref=np.asarray(frame.convert('L').crop((x-8,y-8,x+9,y+9)),dtype='f')
    return ref if ref.std()>10 else None

def follow(frame,p,ref):
    x,y=map(int,p)
    left,top=max(0,x-26),max(0,y-26)
    area=np.asarray(frame.convert('L').crop((left,top,min(x+27,frame.width),min(y+27,frame.height))),dtype='f')
    if min(area.shape)<17:return None
    win=np.lib.stride_tricks.sliding_window_view(area,(17,17))
    err=np.abs(win-ref).mean(axis=(2,3))
    j,i=np.unravel_index(err.argmin(),err.shape)
    if err[j,i]>min(34,ref.std()*.72):return None
    return (left+i+8,top+j+8)

def panel(parent,game,close):
    import tkinter as tk
    from tkinter import ttk
    import mss
    from PIL import ImageTk
    from theme import WHITE,ORANGE,AMBER,NAVY,INK,MUTED,BLUE
    w=tk.Frame(parent,bg=NAVY,padx=4,pady=4)
    def label(text,color=MUTED):
        widget=tk.Label(w,text=text,fg=color,bg=NAVY,font=('Segoe UI',-13,'bold'),wraplength=406)
        widget.pack(fill='x',pady=2)
        return widget
    label('TEST MODE   /   测试模式    •    Experimental / 未验证',AMBER)
    pick=ttk.Combobox(w,state='readonly',values=['Auto • Read title / 自动识别标题']+[title(i) for i in range(len(SHOWS))])
    pick.current(0)
    pick.pack(fill='x',pady=4)
    name=label('',WHITE)
    tip=label('')
    view=tk.Canvas(w,width=400,height=225,bg=INK,highlightthickness=0)
    view.pack()
    cue=label('',AMBER)
    controls=tk.Frame(w,bg=NAVY)
    controls.pack(fill='x',pady=4)
    points=[]
    lock=Lock()
    current=frame=ref=last_area=None
    ticks=0
    job=None
    def clear():
        nonlocal ref
        points.clear()
        ref=None
        view.delete('mark')
        cue.config(text='')
    def change(i):
        nonlocal current
        clear()
        current=i
        name.config(text=title(i) if i is not None else 'Waiting for title / 等待标题')
        tip.config(text=SHOWS[i][2] if i is not None else 'Keep the upper-left title visible or select above.\n请勿遮挡左上角标题，也可手动选择。')
    def choose(event):
        nonlocal lock
        lock=Lock()
        change(pick.current()-1 if pick.current() else None)
    pick.bind('<<ComboboxSelected>>',choose)
    def add(event):
        nonlocal ref
        if current not in (0,1) or frame is None:return
        if len(points)==3:clear()
        p=(event.x,event.y)
        if len(points)==1 and np.linalg.norm(np.subtract(p,points[0]))<10:
            cue.config(text='Choose a farther point / 请选更远的点')
            return
        if current==1 and len(points)==2:
            ref=patch(frame,p)
            if ref is None:
                cue.config(text='Pick a distinct hero detail / 请点击英雄清晰特征')
                return
        points.append(p)
    view.bind('<Button-1>',add)
    def draw():
        view.delete('mark')
        if current not in (0,1):return
        green='#60FFCA'
        if current==0:
            if len(points)<2:
                msg=['Click cannon in preview / 点击预览中的炮口','Click target / 点击目标'][len(points)]
            else:
                curve=path(points)
                red=red_on_path(frame,curve)
                view.create_line(*curve.ravel(),fill=ORANGE if red else green,width=2,dash=(5,3),tags='mark')
                msg=('Red near line / 线上有红色' if red else 'Sketch only / 仅示意')+(' • Click arc midpoint / 点弧线中点' if len(points)==2 else '')
        else:
            msg='Click rope ends, then hero / 依次点击绳子两端和英雄'
            if len(points)>=2:
                view.create_line(*points[0],*points[1],fill=green,width=2,tags='mark')
            if len(points)==3:
                p=follow(frame,points[2],ref)
                if p is None:
                    points.pop()
                    msg='Lost • click hero again / 已丢失，请重新点击英雄'
                else:
                    points[2]=p
                    delta=correction(points[:2],p)
                    if np.linalg.norm(delta)<4:msg='Near line / 靠近参考线'
                    else:
                        view.create_line(*p,*(p+delta),arrow='last',width=3,fill=ORANGE,tags='mark')
                        msg='Toward reference / 回到参考线  '+('→' if delta[0]>0 else '←') if abs(delta[0])>=abs(delta[1]) else 'Toward reference / 回到参考线  '+('↓' if delta[1]>0 else '↑')
        for x,y in points:view.create_oval(x-4,y-4,x+4,y+4,outline=WHITE,width=2,tags='mark')
        cue.config(text=msg)
    def tick():
        nonlocal frame,ticks,last_area,job
        try:
            area=game()
            if not area:raise ValueError()
            if area!=last_area:
                clear()
                last_area=area.copy()
                if not pick.current():choose(None)
            with getattr(mss,'MSS',mss.mss)() as cap:
                shot=cap.grab(area)
                full=Image.frombytes('RGB',shot.size,shot.bgra,'raw','BGRX')
            root=w.winfo_toplevel()
            if root.state()=='normal':
                x=root.winfo_rootx()-area['left']
                y=root.winfo_rooty()-area['top']
                ImageDraw.Draw(full).rectangle((x-4,y-32,x+root.winfo_width()+4,y+root.winfo_height()+4),fill='#06143A')
            if not pick.current() and ticks%3==0:
                found=lock.feed(identify(full))
                if current is not None and found is None:
                    job=None
                    close()
                    return
                if found!=current:change(found)
            ticks+=1
            frame=full.resize((400,225),Image.Resampling.BILINEAR)
            view.image=ImageTk.PhotoImage(frame)
            view.delete('frame')
            view.create_image(0,0,anchor='nw',image=view.image,tags='frame')
            cue.config(text='')
            draw()
        except Exception:
            frame=last_area=None
            view.delete('all')
            choose(None)
            cue.config(text='Preview unavailable • retrying / 无法预览，正在重试')
        job=w.after(110 if current in (0,1) else 220,tick)
    for caption,fn in [('Reset marks 重置标记',clear),('Exit test 退出测试',close)]:
        tk.Button(controls,text=caption,command=fn,bg=BLUE,fg=WHITE,relief='flat',pady=5).pack(side='left',expand=True,fill='x',padx=2)
    change(None)
    def cleanup(e):
        if e.widget==w and job is not None:w.after_cancel(job)
    w.bind('<Destroy>',cleanup,add='+')
    job=w.after(120,tick)
    return w
