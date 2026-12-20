if __name__=='__main__':
    from boot import legacy_handoff
    legacy_handoff()
import selection, shortcuts, overlay
from theme import TITLE,NAME,VERSION,BLUE,ORANGE,NAVY,WHITE,INK,MUTED,mark,TILE,AMBER
import ctypes as ct
from ctypes import wintypes as w
import time, threading, subprocess, queue, os
import tkinter as tk
import mss


user=ct.WinDLL('user32')
try:user.SetProcessDpiAwarenessContext(ct.c_void_p(-4))
except AttributeError:user.SetProcessDPIAware()
user.GetParent.argtypes=[w.HWND]
user.GetParent.restype=w.HWND
events=queue.Queue()
speech=queue.Queue()
quit_now=threading.Event()
selected=None
monitor_area=None
def speaker():
    from announcement import SCRIPT as ps,announcement
    while True:
        item=speech.get()
        if item is None:return
        gen,line=item
        if gen!=request[0]:continue
        try:
            subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',ps],
                           input=announcement(line)+'\n',text=True,check=True,timeout=40,
                           creationflags=subprocess.CREATE_NO_WINDOW)
        except Exception:events.put(('audio','Voice unavailable 请查看屏幕，语音不可用'))
from tkinter import filedialog, messagebox
from pathlib import Path



from PIL import ImageTk,Image
request=(0,'Stopped',None,False)

def run_round(grab,job,cancel):
    import numpy as np
    from engine import Session,crop,trim_bars
    from rewardmap import snapshot
    from live import live_data
    gen,src,area,red=job
    sess=Session(red)
    lastshow=lastmap=-1
    phase=None
    held=False
    last_cells=None
    initial=None
    current=None
    retries=0
    while not (cancel.is_set() or quit_now.is_set()):
        now=time.monotonic()
        try:
            img=crop(trim_bars(np.asarray(grab.grab(area))))
        except Exception as exc:
            retries+=1
            if retries>4:raise
            events.put(('status',(gen,'Retrying capture 重试截屏 '+str(retries)+'/4')))
            cancel.wait(.2)
            continue
        retries=0
        if cancel.is_set() or quit_now.is_set():break
        # Ignore the lower-left control panel in capture comparisons.
        img[347:, :186]=0
        msg=sess.process(img,now)
        if sess.paused and not sess.finished:
            if not held:events.put(('paused',(gen,None)))
            held=True
            cancel.wait(.065)
            continue
        if held:
            held=False
            last_cells=None
            lastshow=lastmap=-1
            if not sess.stage():events.put(('clear',(gen,None)))
        stage=sess.stage()
        if stage and not sess.finished and (stage!=phase or now-lastmap>=.065):
            w=sess.watch
            if stage!=phase and w.state=='Locked':
                initial=snapshot(w,'START 初始布局')
            if stage!=phase and w.state=='Tracking':
                initial=snapshot(w,'START 初始布局')
            cells=(w.state,live_data(w),(w.moved or bool(w.burst)) if w.state=='Tracking' else False)
            if cells!=last_cells:
                events.put(('live',(gen,cells)))
                last_cells=cells
            lastmap=now
        if stage and sess.finished:
            current=snapshot(sess.watch,stage)
        if not stage and phase and not sess.finished:
            current=initial=None
            events.put(('clear',(gen,None)))
        phase=stage
        if sess.finished:
            if msg and not cancel.is_set():speech.put((gen,msg))
            if stage is None:
                return None,None,'No map 无地图','BEGIN appeared before a shuffle was tracked. Start before the rewards are covered.\n未跟踪到洗牌就已出现 BEGIN，请在奖励被盖住前启动。'
            return current,initial,stage,sess.watch.message
        if now-lastshow>.15:
            label=sess.status.split(' • Frame ')[0]
            if sess.watch.state=='Scanning' and label=='Board not detected':label='Scanning for rewards 扫描奖励'
            events.put(('status',(gen,f'{label}  ·  Frame 帧 {sess.n}')))
            lastshow=now
        cancel.wait(max(.001,(.085 if sess.watch.state=='Scanning' else .042 if sess.watch.state=='Locked' else .020)-(time.monotonic()-now)))
    if sess.watch.state=='Tracking' and sess.watch.moved and sess.watch.recent:
        w=sess.watch
        w.pos,w.miss,w.broken,w.doubt,_=w.recent[-1]
        label='MANUAL STOP 手动停止时的位置'
        return snapshot(w,label),initial,label,'Stopped before BEGIN 提前停止，显示最后位置'
    if initial is not None:
        return None,None,'No motion tracked 未检测到移动','Only the reveal was detected. No final positions were confirmed.\n仅识别到初始奖励，无法确认最终位置。'
    return None,None,'Stopped 已停止','No reward board detected 未发现奖励区'

def monitor():
    while not quit_now.is_set():
        job,cancel=jobs.get()
        if cancel.is_set():continue
        gen=job[0]
        try:
            with getattr(mss,'MSS',mss.mss)() as grab:
                report=run_round(grab,job,cancel)
            events.put(('end',(gen,report)))
        except Exception as exc:
            events.put(('error',(gen,type(exc).__name__+' '+str(exc)[:100])))
        finally:
            import sys
            for module,attr in (('grid','tables'),('engine','coordinates')):
                cache=getattr(sys.modules.get(module),attr,None)
                if cache is not None:cache.cache_clear()

jobs=queue.Queue()
try:
    ct.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Midway.Assistant.Desktop")
except (AttributeError, OSError):
    pass
root=tk.Tk()
root.title(TITLE)
root.geometry('+12+45')
root.attributes('-topmost',True)
bg=INK
app_icons=[ImageTk.PhotoImage(mark(n)) for n in (64,48,32,24,16,128,256)]
root.iconphoto(True,*app_icons)
tk.Frame(root,height=3,bg=BLUE).pack(fill='x')
root.configure(bg=bg)
root.resizable(False,False)
saved=original=None
stage_name=''
active=False
cancel=None
def line(parent,text,size,color):
    a=tk.Label(parent,text=text,font=('Segoe UI',-round(size*1.45),'bold'),bg=bg,fg=color,wraplength=398,justify='center')
    a.pack(pady=4)
    return a
opacity_control=overlay.Opacity(root)
store_opacity=opacity_control.save
guide_btn=tk.Frame(root,bg=INK)
guide_btn.pack(fill='x',padx=6,pady=4)
shuffle_host=tk.Frame(root,bg=bg)
shuffle_host.pack(fill='x')
dock=tk.Frame(root,bg=NAVY)
viewport=tk.Canvas(dock,bg=NAVY,width=437,height=380,highlightthickness=0)
scroll=tk.Scrollbar(dock,command=viewport.yview)
scroll.pack(side='right',fill='y')
viewport.configure(yscrollcommand=scroll.set)
viewport.pack(side='left',fill='both',expand=True)
inside=tk.Frame(viewport,bg=NAVY)
anchor=viewport.create_window(0,0,window=inside,anchor='nw')
inside.bind('<Configure>',lambda e:viewport.configure(scrollregion=viewport.bbox('all')))
viewport.bind('<Configure>',lambda e:viewport.itemconfigure(anchor,width=e.width))
def wheel(e):
    if str(e.widget).startswith(str(inside)) and e.widget.winfo_class()!='TCombobox':
        viewport.yview_scroll(-1 if e.delta>0 else 1,'units')
root.bind('<MouseWheel>',wheel,add='+')
body=tk.Frame(shuffle_host,bg=bg)
body.pack(padx=9,pady=6)
map_dismissed=False
map_header=tk.Frame(body,bg=bg)
map_header.pack(fill='x')
heading=line(map_header,'Ready 就绪',13,WHITE)
heading.pack_configure(side='left',expand=True)
def dismiss_map():
    global map_dismissed
    if active or saved is None:return
    map_dismissed=True
    if mode=='shuffle':
        change_view('items' if inventory_window is not None else '')
    else:
        layout()
    status('Items active • 背包监测中' if inventory_window is not None else '')

close_map=tk.Button(map_header,text='× Close map 关闭地图',command=dismiss_map,
                    bg=ORANGE,fg=INK,activebackground='#FF815C',activeforeground=INK,
                    font=('Segoe UI',-13,'bold'),relief='flat',cursor='hand2',padx=7,pady=5)
panel=tk.Canvas(body,width=396,height=257,highlightthickness=0,bg=NAVY)
panel.pack()
def clear(text):
    panel.delete('all')
    panel.create_text(198,128,text=text,fill=WHITE,width=330,font=('Segoe UI',12),justify='center')
showing_start=False
last_note=''
def switch_map(event=None):
    global showing_start
    if active or original is None or saved is None:return
    showing_start=not showing_start
    showmap()
panel.bind('<Button-1>',switch_map)
def showmap():
    if saved is None:return
    image=original if showing_start else saved
    heading.config(text='Starting map 初始布局' if showing_start else stage_name)
    note.config(text='Starting rewards 洗牌前的奖励' if showing_start else last_note)
    panel.config(cursor='hand2' if original is not None else '')
    if original is not None:
        status(('Click for result 点击地图查看结果' if showing_start else 'Click for start 点击地图查看初始布局')+'')
    size=(324,194) if mode not in ("","shuffle") else (396,250)
    panel.config(width=size[0],height=size[1])
    from rewardmap import CODES,COLORS
    panel.delete('all')
    w,h=size
    dx,dy=(w-26)/6,(h-50)/4
    def text(x,y,t,px,color=MUTED):
        panel.create_text(x,y,text=t,font=('Segoe UI',-px,'bold'),fill=color)
    for j in range(6):text(23+dx*(j+.5),12,str(j+1),14)
    for j in range(4):text(11,23+dy*(j+.5),'ABCD'[j],14)
    for j,(label,weak) in enumerate(image[1]):
        x=23+dx*(j%6);y=23+dy*(j//6)
        panel.create_rectangle(x+2,y+2,x+dx-2,y+dy-2,fill=TILE,
                               outline=AMBER if weak else '#345487',width=2 if weak else 1)
        text(x+dx/2,y+dy/2,CODES[label],20 if mode not in ("","shuffle") else 25,COLORS[label])
    text(w/2,h-13,'GB 500     GS 150     BO 书     HA 红心',14)

brand=ImageTk.PhotoImage(mark(66))
def welcome():
    panel.delete('all')
    panel.create_rectangle(0,0,396,104,fill=TILE,outline='')
    panel.create_image(53,51,image=brand)
    def title(x,y,t,size,color):
        panel.create_text(x,y,anchor='w',text=t,fill=color,font=('Segoe UI',-size,'bold'))
    title(100,36,NAME,27,WHITE)
    title(101,71,'迷乱奇境助手     /     '+VERSION,16,MUTED)
    for j,(code,t,subtitle) in enumerate((('01','Start before the reveal','奖励出现前点击「开始洗牌」'),
                                         ('02','Keep the camera still until BEGIN','保持镜头稳定，等到 BEGIN 查看结果'))):
        y=139+71*j
        title(17,y,code,19,'#FF946C')
        title(57,y-10,t,17,WHITE)
        title(57,y+15,subtitle,15,MUTED)
        if not j:panel.create_line(18,176,378,176,fill='#294673')
welcome()
note=line(body,'GB 500 大袋   GS 150 小袋   BO Book 书   HA Life 生命',10,WHITE)
home=tk.Frame(root,bg=NAVY,padx=14,pady=12)
tk.Label(home,image=brand,bg=NAVY).grid(row=0,column=0,rowspan=2,padx=(0,12))
tk.Label(home,text='Check Items  背包识别',bg=NAVY,fg=WHITE,
         font=('Segoe UI',-23,'bold')).grid(row=0,column=1,sticky='sw')
tk.Label(home,text='Live builds  /  实时合成推荐',bg=NAVY,fg=MUTED,
         font=('Segoe UI',-15)).grid(row=1,column=1,sticky='nw')
slots=tk.Frame(home,bg=NAVY)
slots.grid(row=2,column=0,columnspan=2,sticky='ew',pady=(12,8))
for i in range(6):
    slots.columnconfigure(i%3,weight=1)
    tk.Button(slots,text='＋',command=lambda:change_view('items'),bg=TILE,fg=MUTED,
              activebackground=BLUE,activeforeground=WHITE,relief='flat',cursor='hand2',
              font=('Segoe UI',-18,'bold'),pady=6).grid(row=i//3,column=i%3,sticky='ew',padx=3,pady=3)
tk.Label(home,text='Start to read the six bottom slots.\n开启后自动识别底部六格背包，物品变化时更新。',
         font=('Segoe UI',-15),bg=NAVY,fg=WHITE,justify='center').grid(row=3,column=0,columnspan=2,pady=4)
home.columnconfigure(1,weight=1)
mode=''
inventory_window=None
guide_view=None
def layout():
    home.pack_forget()
    item_action.pack_forget()
    action.pack_forget()
    reset_btn.pack_forget()
    save_btn.pack_forget()
    settings_btn.pack_forget()
    if active or mode=='shuffle':
        action.pack(side='left',fill='x',expand=True)
        reset_btn.pack(side='left',fill='both',padx=(5,0))
        if not active and saved is not None:save_btn.pack(side='left',fill='both',padx=(5,0))
    elif mode in ('','items'):
        item_action.config(text='Stop Items  停止识别' if mode=='items' else 'Check Items  开始识别')
        item_action.pack(side='left',fill='both',expand=True)
    if not active:settings_btn.pack(side='right',fill='both',padx=(5,0))
    if not mode and not active:home.pack(before=bar,fill='x',padx=8,pady=4)
    body.pack_forget()
    mini.pack_forget()
    dock.pack_forget()
    shuffle_host.pack_forget()
    display_map=saved is not None and bool(mode) and (mode=='shuffle' or not map_dismissed)
    close_map.pack_forget()
    heading.config(wraplength=255 if display_map else 398)
    if display_map and not active:close_map.pack(side='right',padx=2,pady=2)
    if active or display_map or mode=='shuffle':
        shuffle_host.pack(before=bar,fill='x')
    if active:
        mini.pack(padx=4)
    elif display_map or mode=='shuffle':
        body.pack(padx=9,pady=4)
        if saved is not None:showmap()
        else:panel.config(width=396,height=257)
    if mode and mode!='shuffle':
        limit=min(535,root.winfo_screenheight()-255) if not (active or display_map) else min(820,root.winfo_screenheight()-300)
        if active:limit-=field.winfo_reqheight()+57
        elif display_map:limit-=314
        viewport.config(height=max(100,limit))
        dock.pack(before=bar,padx=4,fill='x')
    for button,key in ((items_button,'items'),(shuffle_button,'shuffle'),(guide_button,'guide'),(souvenir_button,'souvenirs')):
        button.config(bg=ORANGE if ("items" if mode=="bag_tree" else mode or "items")==key else '#152B52',
                      fg=INK if ("items" if mode=="bag_tree" else mode or "items")==key else WHITE)
    items_button.config(text='Items\n背包 ●' if inventory_window is not None else 'Items\n背包')
    souvenir_button.config(text='Win rates\n纪念品胜率 ×' if mode=='souvenirs' else 'Win rates\n纪念品胜率')
    guide_button.config(text='Antiques\n古董图鉴 ×' if mode=='guide' else 'Antiques\n古董图鉴')

def change_view(target,focus=None):
    global mode,inventory_window,guide_view
    previous=mode
    old_view=guide_view
    if mode==target:
        target='items' if mode in ('shuffle','guide','souvenirs','test','events') and inventory_window is not None else ''
    if target=='items' and inventory_window is None:
        import inventory
        inventory_window=inventory.panel(inside,inventory_area,lambda i:change_view('bag_tree',i))
    if target=='events':
        import event_tools
        guide_view=event_tools.panel(inside,lambda:change_view('events'))
    if target=='test':
        import sideshow
        guide_view=sideshow.panel(inside,inventory_area,lambda:change_view('test'))
    if target=='bag_tree':
        import item_tree
        guide_view=item_tree.panel(inside,focus,lambda:change_view('items'),inventory_window,True)
    if target=='guide':
        import catalog
        guide_view=catalog.panel(inside,getattr(inventory_window,'selected_hero',0),inventory_window)
    if target=='souvenirs':
        import souvenirs
        guide_view=souvenirs.panel(inside,lambda:getattr(inventory_window,'selected_hero',0))
    if previous in ('guide','souvenirs','test','events','bag_tree'):
        old_view.destroy()
        if target not in ('guide','souvenirs','test','events','bag_tree'):guide_view=None
    if inventory_window is not None:
        inventory_window.pack_forget()
        if not target:
            inventory_window.destroy()
            inventory_window=None
        elif target=='items':inventory_window.pack(fill='x')
    if target in ('guide','souvenirs','test','events','bag_tree'):guide_view.pack(fill='x')
    mode=target
    layout()
    viewport.yview_moveto(0)
    if saved is None or not mode or (map_dismissed and mode!='shuffle'):
        status('Items active • 背包监测中' if inventory_window is not None else '')
def open_guide(event=None):
    change_view('guide')
def inventory_area():
    # Follow a visible foreground Dota window, including a window on another monitor.
    global game_hwnd
    if selected:return selected.copy()
    fg=user.GetForegroundWindow()
    title=ct.create_unicode_buffer(256)
    user.GetWindowTextW(w.HWND(fg),title,len(title))
    if title.value.strip().lower()=='dota 2':
        game_hwnd=fg
    if game_hwnd:
        hwnd=w.HWND(game_hwnd)
        rect=w.RECT()
        pt=w.POINT()
        user.GetWindowTextW(hwnd,title,len(title))
        if title.value.strip().lower()!='dota 2' or not user.IsWindowVisible(hwnd):
            game_hwnd=None
        elif user.IsIconic(hwnd):
            return None
        elif user.GetClientRect(hwnd,ct.byref(rect)) and user.ClientToScreen(hwnd,ct.byref(pt)) and rect.right>=640 and rect.bottom>=360:
            return dict(left=pt.x,top=pt.y,width=rect.right,height=rect.bottom)
    with getattr(mss,'MSS',mss.mss)() as grab:return display_here(grab.monitors[1:])
game_hwnd=None
user.GetForegroundWindow.restype=w.HWND
def show_items(event=None):
    if mode not in ('','items'):
        change_view('items' if active or inventory_window is not None else '')
    elif not mode or event is not None:
        change_view('items')
items_button=tk.Button(guide_btn,text='Items\n背包',command=show_items,relief='flat',
          font=('Segoe UI',-15,'bold'),bg=TILE,fg=WHITE,pady=6,cursor='hand2')
items_button.pack(side='left',expand=True,fill='x')
shuffle_button=tk.Button(guide_btn,text='Shuffle\n洗牌',command=lambda:change_view('shuffle'),
          font=('Segoe UI',-15,'bold'),bg=TILE,fg=WHITE,relief='flat',cursor='hand2',pady=6)
shuffle_button.pack(side='left',expand=True,fill='x',padx=(3,0))
guide_button=tk.Button(guide_btn,text='Antiques\n古董图鉴',command=open_guide,
          font=('Segoe UI',-15,'bold'),bg=TILE,fg=WHITE,relief='flat',cursor='hand2',pady=6)
guide_button.pack(side='left',expand=True,fill='x',padx=(3,0))
souvenir_button=tk.Button(guide_btn,text='Win rates\n纪念品胜率',command=lambda:change_view('souvenirs'),
          font=('Segoe UI',-15,'bold'),bg=TILE,fg=WHITE,relief='flat',cursor='hand2',pady=6)
souvenir_button.pack(side='left',expand=True,fill='x',padx=(3,0))
bar=tk.Frame(root,bg=bg)
bar.pack(fill='x',padx=6,pady=5)
mini=tk.Frame(shuffle_host,bg=bg)
step=tk.Label(mini,bg=bg,fg=WHITE,font=('Segoe UI',-15,'bold'))
step.pack(pady=2)
field=tk.Canvas(mini,width=224,height=124,bg=NAVY,highlightthickness=0)
field.pack()
live=tk.Label(mini,bg=bg,fg=WHITE,font=('Segoe UI',-14),wraplength=340)
live.pack(pady=2)
def waiting():
    step.config(text='SCANNING 扫描中')
    field.delete('all')
    field.tiles=None
    field.create_text(field.winfo_reqwidth()/2,field.winfo_reqheight()/2,text='Waiting for reveal\n等待展示奖励',justify='center',width=170,font=('Segoe UI',-15),fill=MUTED)
audio=tk.Label(root,bg=bg,fg=MUTED,font=('Segoe UI',-13,'bold'),wraplength=380)
def status(text):
    audio.config(text=text)
    if not text:audio.pack_forget()
    elif not getattr(root,'in_settings',False):audio.pack(pady=4)

def screen_at(displays,x,y):
    return next((d for d in displays if d['left']<=x<d['left']+d['width'] and d['top']<=y<d['top']+d['height']),displays[0]).copy()

def display_here(displays):
    global monitor_area
    if root.state()=='iconic' and monitor_area in displays:return monitor_area.copy()
    monitor_area=screen_at(displays,root.winfo_rootx()+root.winfo_width()//2,root.winfo_rooty()+root.winfo_height()//2)
    return monitor_area.copy()

def set_area(area):
    global selected
    selected=area
    status("")
    if saved is None:
        heading.config(text='Ready 就绪')
        note.config(text='GB 500 大袋   GS 150 小袋   BO Book 书   HA Life 生命')
        welcome()

def settings():
    if active:return
    try:
        with getattr(mss,'MSS',mss.mss)() as grab:
            display=display_here(grab.monitors[1:])
        selection.choose(root,display,selected,set_area,keys.edit,lambda:change_view('test'),mode=='test',lambda:change_view('events'),mode=='events',updater,opacity_control)
    except Exception as exc:
        status('Settings unavailable 无法打开设置 • '+str(exc)[:80])

def reset():
    global cancel,request,saved,original,stage_name
    if cancel is not None:cancel.set()
    # Invalidate all in-flight map, status and end events before returning to Ready.
    request=(request[0]+1,'Stopped',None,False)
    saved=original=cancel=None
    stage_name=''
    finish('Ready 就绪','GB 500 大袋   GS 150 小袋   BO Book 书   HA Life 生命')
    welcome()

def toggle():
    global monitor_area
    global active,cancel,request,saved,original,stage_name
    if active:
        cancel.set()
        action.config(state='disabled',text='Stopping 正在停止…')
        return
    if mode!='shuffle':change_view('shuffle')
    try:
        with getattr(mss,'MSS',mss.mss)() as grab:
            displays=grab.monitors[1:]
            if selected is None:
                monitor_area=display_here(displays)
                area=monitor_area.copy()
            else:
                monitor_area=next((d for d in displays if selection.contains(d,selected)),None)
                if monitor_area is None:
                    heading.config(text='Area unavailable 选区不可用')
                    note.config(text='Reselect in Settings 请在设置中重新框选')
                    return
                area=selected.copy()
    except Exception as e:
        heading.config(text='Cannot capture display 无法截屏')
        note.config(text='Check monitor / 请检查显示器 • '+str(e)[:90])
        return
    active=True
    cancel=threading.Event()
    request=(request[0]+1,selection.label(selected),area,False)
    saved=original=None
    stage_name=''
    body.pack_forget()
    audio.pack_forget()
    settings_btn.pack_forget()
    save_btn.pack_forget()
    live.config(text='Starting 启动中 • '+selection.label(selected))
    field.config(width=max(276,min(344,int(area['width']*.205))),height=max(156,min(196,int(area['height']*.185))))
    layout()
    waiting()
    action.config(text='Stop 停止',width=0,bg=ORANGE,fg=INK)
    root.title(TITLE+' • Running 运行中')
    root.update_idletasks()
    jobs.put((request,cancel))
    root.after_cancel(refresh_timer)
    refresh()

item_action=tk.Button(bar,command=lambda:change_view('items'),relief='flat',font=('Segoe UI',-17,'bold'),
                      bg=ORANGE,fg=INK,activebackground='#FF815C',activeforeground=INK,cursor='hand2',pady=7)
action=tk.Button(bar,text='Start Shuffle\n开始洗牌',command=toggle,relief='flat',font=('Segoe UI',-17,'bold'),bg=ORANGE,fg=INK,activebackground='#FF815C',activeforeground=INK,cursor='hand2',pady=5)
action.pack(side='left',fill='x',expand=True)
def secondary(text,fn):
    return tk.Button(bar,text=text,command=fn,relief='flat',font=('Segoe UI',-15,'bold'),
                     bg=TILE,fg=WHITE,activebackground=WHITE,activeforeground=BLUE,
                     padx=9,cursor='hand2')
reset_btn=secondary('Reset\n重置',reset)
reset_btn.pack(side='left',fill='both',padx=(5,0))
save_btn=secondary('Save\n保存',lambda:save())
settings_btn=secondary('Settings\n设置',settings)
settings_btn.pack(side='left',fill='both',padx=(5,0))

def finish(label,message):
    global active,showing_start,last_note,map_dismissed
    map_dismissed=False
    active=False
    showing_start=False
    last_note=message
    if not mode and stage_name:change_view('shuffle')
    status("")
    settings_btn.pack(side='left',fill='both',padx=(5,0))
    if saved is not None:save_btn.pack(side='left',fill='both',padx=(5,0))
    else:save_btn.pack_forget()
    panel.config(cursor='')
    root.title(TITLE)
    mini.pack_forget()
    layout()
    action.config(state='normal',text='Start Shuffle\n开始洗牌',bg=ORANGE,fg=INK,width=0)
    heading.config(text=label)
    note.config(text=message)
    if saved is None:clear(message)

def refresh():
    global saved,original,stage_name,refresh_timer
    try:
        while not events.empty():
            k,v=events.get()
            if k=='audio':
                status(v)
                continue
            if v[0]!=request[0]:continue
            if k=='status':live.config(text=v[1])
            elif k=='paused':
                step.config(text='PAUSED • map frozen 已暂停，地图冻结')
                live.config(text='Resume to continue 恢复播放后继续')
            elif k=='live':
                state,cells,moved=v[1]
                step.config(text='REWARDS • waiting for lids 奖励已记录，等待盖箱' if state=='Locked' else ('TRACKING 实时跟踪' if moved else 'LIDS • waiting for motion 已盖箱，等待移动'))
                from live import paint_live
                paint_live(field,cells,field.winfo_reqwidth(),field.winfo_reqheight())
            elif k=='clear':waiting()
            elif k=='end':
                saved,original,stage_name,msg=v[1]
                finish(stage_name,msg)
            elif k=='error':
                if not mode:change_view('shuffle')
                finish('Capture stopped 截屏停止 • '+stage_name,v[1])
    except Exception as e:
        if active:cancel.set()
        live.config(text='Display error 显示错误')
        note.config(text='Check monitor / 请检查显示器 • '+str(e)[:90])
    finally:refresh_timer=root.after(25 if active else 220,refresh)

def save(event=None):
    if active or saved is None:return
    path=filedialog.asksaveasfilename(parent=root,title='Save map 保存地图',defaultextension='.png',initialfile=NAME+'-map.png',filetypes=[('PNG','*.png')])
    if path:
        from rewardmap import render
        if original is None or stage_name.startswith('START'):render(saved).save(path)
        else:
            out=Image.new('RGB',(1080,1400))
            out.paste(render(original),(0,0));out.paste(render(saved),(0,700))
            out.save(path)
def restart_app():
    if saved is not None and not messagebox.askokcancel(
            'Restart now / 立即重启',
            'The current map will close. Save it first if needed.\n当前地图将关闭。如需保留，请先保存。',parent=root):
        return False
    store_opacity()
    from boot import BASE
    subprocess.Popen([str(BASE/'MIDWAY Assistant.exe')],cwd=BASE)
    updater.on_exit=False
    quit_app()
    return True

def quit_app():
    updater.closing()
    store_opacity()
    quit_now.set()
    if cancel:cancel.set()
    speech.put(None)
    root.destroy()
from boot import ready,hide_legacy_console
from updates import Updater
def update_notice(text):
    settings_btn.config(text='Settings •\n设置 •',fg='#FFBA8B')
    if not active:status(text)
updater=Updater(root,lambda:active or inventory_window is not None or mode=='test',update_notice,restart_app)
layout()
keys=shortcuts.Keys(root,dict(items=lambda *args:change_view("items"),guide=open_guide,shuffle=toggle,reset=reset,save=save))
overlay.watch(root,keys)
import choice
def choice_context():
    if getattr(root,'in_settings',False) or active or root.state()!='normal':return None
    inv=inventory_window
    if mode=='souvenirs' and guide_view is not None:
        fixed=guide_view.manual or getattr(inv,'selected_hero',0)
        return (fixed,True)
    if mode=='items' and inv is not None and not inv.monitor_paused:
        return (inv.selected_hero,True)
    if inv is not None:inv.offer.pack_forget()
    return None

def publish_choice(h,ids,found=()):
    if mode=='souvenirs' and guide_view is not None:guide_view.detect(h,ids,found)
    elif mode=='items' and inventory_window is not None:
        label=inventory_window.offer
        if not ids and not found:label.pack_forget()
        else:
            msg=choice.report(h,ids,found)
            if found and label.cget('text')!=msg:viewport.yview_moveto(0)
            label.config(text=msg)
            if not label.winfo_manager():
                label.pack(fill='x',before=inventory_window.pack_slaves()[0])
                viewport.yview_moveto(0)

choice.monitor(root,inventory_area,choice_context,publish_choice)
notice=tk.Label(dock,bg='#12475E',fg='#FFDE90',font=('Segoe UI',-13,'bold'),wraplength=404,pady=3)
def relay():
    inv=inventory_window
    msg=inv.notice if inv is not None and mode not in ('items','shuffle') and not active else ''
    if msg:
        notice.config(text=msg)
        if not notice.winfo_manager():notice.pack(before=scroll,fill='x')
    else:notice.pack_forget()
    root.after(400,relay)
root.after(400,relay)
root.protocol('WM_DELETE_WINDOW',quit_app)
for task in (monitor,speaker):threading.Thread(target=task,daemon=True).start()
refresh()
def initialized():
    ready()
    root.after(200,hide_legacy_console)
    from boot import UPDATES
    if UPDATES.is_dir():
        from maintenance import prune
        threading.Thread(target=prune,args=(UPDATES,VERSION),daemon=True).start()
root.after_idle(initialized)
root.mainloop()
