import selection, shortcuts, overlay
from theme import TITLE,NAME,VERSION,BLUE,ORANGE,NAVY,WHITE,INK,MUTED,mark
import ctypes as ct
from ctypes import wintypes as w
import time, threading, subprocess, queue, os
import tkinter as tk
import mss
import numpy as np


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
    try:
        with subprocess.Popen(['powershell.exe','-NoProfile','-NonInteractive','-Command',ps],stdin=subprocess.PIPE,text=True,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
            while True:
                line=speech.get()
                if line is None:break
                gen,line=line
                if gen!=request[0]:continue
                if proc.poll() is not None:raise RuntimeError('Voice unavailable')
                proc.stdin.write(announcement(line)+'\n');proc.stdin.flush()
            proc.stdin.close()
    except Exception:events.put(('audio','Voice unavailable 请查看屏幕，语音不可用'))
from rewardmap import draw_map
from live import live_data,paint_live
from tkinter import filedialog, messagebox
from pathlib import Path

from engine import Session, crop, trim_bars

from PIL import ImageTk,Image
request=(0,'Stopped',None,False)

def run_round(grab,job,cancel):
    gen,src,area,red=job
    sess=Session(red)
    lastshow=lastmap=-1
    phase=None
    held=False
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
            cancel.wait(.035)
            continue
        if held:
            held=False
            lastshow=lastmap=-1
            if not sess.stage():events.put(('clear',(gen,None)))
        stage=sess.stage()
        if stage and not sess.finished and (stage!=phase or now-lastmap>=.065):
            w=sess.watch
            if stage!=phase and w.state=='Locked':
                initial=draw_map(w,'START 初始布局')
            if stage!=phase and w.state=='Tracking':
                initial=draw_map(w,'START 初始布局')
            events.put(('live',(gen,(w.state,live_data(w),(w.moved or bool(w.burst)) if w.state=='Tracking' else False))))
            lastmap=now
        if stage and sess.finished:
            current=draw_map(sess.watch,stage)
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
        cancel.wait(max(.001,(.085 if sess.watch.state=='Scanning' else .020)-(time.monotonic()-now)))
    if sess.watch.state=='Tracking' and sess.watch.moved and sess.watch.recent:
        w=sess.watch
        w.pos,w.miss,w.broken,w.doubt,_=w.recent[-1]
        label='MANUAL STOP 手动停止时的位置'
        return draw_map(w,label),initial,label,'Stopped before BEGIN 提前停止，显示最后位置'
    if initial is not None:
        return None,None,'No motion tracked 未检测到移动','Only the reveal was detected. No final positions were confirmed.\n仅识别到初始奖励，无法确认最终位置。'
    return None,None,'Stopped 已停止','No reward board detected 未发现奖励区'

def monitor():
    while not quit_now.is_set():
        try:job,cancel=jobs.get(timeout=.15)
        except queue.Empty:continue
        gen=job[0]
        try:
            with mss.mss() as grab:
                cancel.wait(.25)
                report=run_round(grab,job,cancel)
            events.put(('end',(gen,report)))
        except Exception as exc:
            events.put(('error',(gen,type(exc).__name__+' '+str(exc)[:100])))

jobs=queue.Queue()
try:
    ct.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Midway.Assistant.Desktop")
except (AttributeError, OSError):
    pass
root=tk.Tk()
root.title(TITLE)
root.geometry('+12+45')
root.attributes('-topmost',True)
bg=BLUE
app_icons=[ImageTk.PhotoImage(mark(n)) for n in (64,48,32,24,16,128,256)]
root.iconphoto(True,*app_icons)
tk.Frame(root,height=4,bg=ORANGE).pack(fill='x')
root.configure(bg=bg)
root.resizable(False,False)
saved=original=None
stage_name=''
active=False
cancel=None
def line(parent,text,size,color):
    a=tk.Label(parent,text=text,font=('Segoe UI',-round(size*1.3),'bold'),bg=bg,fg=color,wraplength=398,justify='center')
    a.pack(pady=4)
    return a
store_opacity=overlay.slider(root)
guide_btn=tk.Frame(root,bg=BLUE)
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
heading=line(body,'Ready 就绪 • Full screen 全屏',13,WHITE)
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
    heading.config(text='Stopped 已停止 • Start 初始布局' if showing_start else 'Stopped 已停止 • Result 最后结果')
    note.config(text='Starting rewards 洗牌前的奖励' if showing_start else last_note)
    panel.config(cursor='hand2' if original is not None else '')
    if original is not None:
        audio.config(text=('Click for result 点击地图查看结果' if showing_start else 'Click for start 点击地图查看初始布局')+'')
    size=(270,175) if mode else (396,257)
    panel.config(width=size[0],height=size[1])
    panel.image=ImageTk.PhotoImage(image.resize(size))
    panel.delete('all')
    panel.create_image(0,0,anchor='nw',image=panel.image)
brand=ImageTk.PhotoImage(mark(56))
def welcome():
    panel.delete('all')
    panel.create_image(198,52,image=brand)
    panel.create_text(198,111,text=NAME,fill=WHITE,font=('Segoe UI',-32,'bold'))
    panel.create_text(198,144,text='迷乱奇境助手  ·  '+VERSION,fill=MUTED,font=('Segoe UI',-15,'bold'))
    panel.create_rectangle(171,165,225,168,fill=ORANGE,outline='')
    panel.create_text(198,208,text='Items • Live builds  背包与实时合成\nStart Shuffle • Track boxes  开始追踪箱子',justify='center',fill=WHITE,font=('Segoe UI',-16))
welcome()
note=line(body,'GB 500 大袋   GS 150 小袋   BO Book 书   HA Life 生命',10,WHITE)
mode=''
inventory_window=None
guide_view=None
def layout():
    body.pack_forget()
    mini.pack_forget()
    dock.pack_forget()
    shuffle_host.pack_forget()
    if active or saved is not None or not mode:
        shuffle_host.pack(before=bar,fill='x')
    if active:
        mini.pack(padx=4)
    elif saved is not None or not mode:
        body.pack(padx=9,pady=4)
        if saved is not None:showmap()
        else:panel.config(width=396,height=257)
    if mode:
        limit=min(535,root.winfo_screenheight()-255) if not (active or saved is not None) else min(820,root.winfo_screenheight()-300)
        if active:limit-=field.winfo_reqheight()+57
        elif saved is not None:limit-=252
        viewport.config(height=max(156,limit))
        dock.pack(before=bar,padx=4,fill='x')
    for button,key in ((items_button,'items'),(guide_button,'guide'),(souvenir_button,'souvenirs')):
        button.config(bg=ORANGE if mode==key or (not mode and key=='items') else NAVY,
                      fg=INK if mode==key or (not mode and key=='items') else WHITE)
    items_button.config(text='Items\n背包 ×' if mode=='items' else 'Items\n背包')
    souvenir_button.config(text='Souvenir win rates\n纪念品胜率 ×' if mode=='souvenirs' else 'Souvenir win rates\n纪念品胜率')
    guide_button.config(text='Antiques\n古董图鉴 ×' if mode=='guide' else 'Antiques\n古董图鉴')

def change_view(target):
    global mode,inventory_window,guide_view
    previous=mode
    old_view=guide_view
    if mode==target:
        target='items' if mode in ('guide','souvenirs','test','events') and inventory_window is not None else ''
    if target=='items' and inventory_window is None:
        import inventory
        inventory_window=inventory.panel(inside,inventory_area)
    if target=='events':
        import event_tools
        guide_view=event_tools.panel(inside,lambda:change_view('events'))
    if target=='test':
        import sideshow
        guide_view=sideshow.panel(inside,inventory_area,lambda:change_view('test'))
    if target=='guide':
        import catalog
        guide_view=catalog.panel(inside,getattr(inventory_window,'selected_hero',0),inventory_window is None)
    if target=='souvenirs':
        import souvenirs
        guide_view=souvenirs.panel(inside,lambda:getattr(inventory_window,'selected_hero',0))
    if previous in ('guide','souvenirs','test','events'):
        old_view.destroy()
        if target not in ('guide','souvenirs','test','events'):guide_view=None
    if inventory_window is not None:
        inventory_window.pack_forget()
        if not target:
            inventory_window.destroy()
            inventory_window=None
        elif target=='items':inventory_window.pack(fill='x')
    if target in ('guide','souvenirs','test','events'):guide_view.pack(fill='x')
    mode=target
    layout()
    viewport.yview_moveto(0)
    if saved is None:audio.config(text=('Items active • 背包监测中' if inventory_window is not None else selection.label(selected)))
def open_guide(event=None):
    change_view('guide')
def inventory_area():
    # Follow a visible foreground Dota window, including a window on another monitor.
    global game_hwnd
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
    if selected:return selected.copy()
    with mss.mss() as grab:return display_here(grab.monitors[1:])
game_hwnd=None
user.GetForegroundWindow.restype=w.HWND
def show_items(event=None):
    change_view('items')
items_button=tk.Button(guide_btn,text='Items\n背包',command=show_items,relief='flat',
          font=('Segoe UI',-14,'bold'),bg=ORANGE,fg=INK,pady=6,cursor='hand2')
items_button.pack(side='left',expand=True,fill='x')
guide_button=tk.Button(guide_btn,text='Antiques\n古董图鉴',command=open_guide,
          font=('Segoe UI',-14,'bold'),bg=NAVY,fg=WHITE,relief='flat',cursor='hand2',pady=6)
guide_button.pack(side='left',expand=True,fill='x',padx=(3,0))
souvenir_button=tk.Button(guide_btn,text='Souvenir win rates\n纪念品胜率',command=lambda:change_view('souvenirs'),
          font=('Segoe UI',-14,'bold'),bg=NAVY,fg=WHITE,relief='flat',cursor='hand2',pady=6)
souvenir_button.pack(side='left',expand=True,fill='x',padx=(3,0))
bar=tk.Frame(root,bg=bg)
bar.pack(fill='x',padx=6,pady=5)
mini=tk.Frame(shuffle_host,bg=bg)
step=tk.Label(mini,bg=bg,fg=WHITE,font=('Segoe UI',-13,'bold'))
step.pack(pady=2)
field=tk.Canvas(mini,width=224,height=124,bg=NAVY,highlightthickness=0)
field.pack()
live=tk.Label(mini,bg=bg,fg=WHITE,font=('Segoe UI',-12),wraplength=340)
live.pack(pady=2)
def waiting():
    step.config(text='SCANNING 扫描中')
    field.delete('all')
    field.create_text(field.winfo_reqwidth()/2,field.winfo_reqheight()/2,text='Waiting for reveal\n等待展示奖励',justify='center',width=170,font=('Segoe UI',-13),fill=MUTED)
audio=line(root,'Full screen 全屏',9,MUTED)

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
    audio.config(text=selection.label(area))
    if saved is None:
        heading.config(text='Ready 就绪 • '+selection.label(area))
        note.config(text='GB 500 大袋   GS 150 小袋   BO Book 书   HA Life 生命')
        welcome()

def settings():
    if active:return
    try:
        with mss.mss() as grab:
            display=display_here(grab.monitors[1:])
        selection.choose(root,display,selected,set_area,keys.edit,lambda:change_view('test'),mode=='test',lambda:change_view('events'),mode=='events')
    except Exception as exc:
        note.config(text='Settings unavailable 无法打开设置 • '+str(exc)[:80])

def reset():
    global cancel,request,saved,original,stage_name
    if cancel is not None:cancel.set()
    # Invalidate all in-flight map, status and end events before returning to Ready.
    request=(request[0]+1,'Stopped',None,False)
    saved=original=cancel=None
    stage_name=''
    finish('Ready 就绪 • '+selection.label(selected),'GB 500 大袋   GS 150 小袋   BO Book 书   HA Life 生命')
    welcome()

def toggle():
    global monitor_area
    global active,cancel,request,saved,original,stage_name
    if active:
        cancel.set()
        action.config(state='disabled',text='Stopping 正在停止…')
        return
    try:
        with mss.mss() as grab:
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
    field.config(width=max(174,min(274,int(area['width']*.186))),height=max(104,min(158,int(area['height']*.145))))
    layout()
    waiting()
    action.config(text='Stop 停止',width=0,bg=ORANGE,fg=INK)
    root.title(TITLE+' • Running 运行中')
    root.update_idletasks()
    jobs.put((request,cancel))

action=tk.Button(bar,text='Start Shuffle\n开始洗牌',command=toggle,relief='flat',font=('Segoe UI',-14,'bold'),bg=NAVY,fg=WHITE,activebackground='#FF815C',activeforeground=INK,cursor='hand2',pady=5)
action.pack(side='left',fill='x',expand=True)
def secondary(text,fn):
    return tk.Button(bar,text=text,command=fn,relief='flat',font=('Segoe UI',-14,'bold'),
                     bg=NAVY,fg=WHITE,activebackground=WHITE,activeforeground=BLUE,
                     padx=9,cursor='hand2')
reset_btn=secondary('Reset\n重置',reset)
reset_btn.pack(side='left',fill='both',padx=(5,0))
save_btn=secondary('Save\n保存',lambda:save())
settings_btn=secondary('Settings\n设置',settings)
settings_btn.pack(side='left',fill='both',padx=(5,0))

def finish(label,message):
    global active,showing_start,last_note
    active=False
    showing_start=False
    last_note=message
    audio.config(text=selection.label(selected))
    settings_btn.pack(side='left',fill='both',padx=(5,0))
    if saved is not None:save_btn.pack(side='left',fill='both',padx=(5,0))
    else:save_btn.pack_forget()
    panel.config(cursor='')
    root.title(TITLE)
    mini.pack_forget()
    layout()
    audio.pack(pady=4)
    action.config(state='normal',text='Start Shuffle\n开始洗牌',bg=NAVY,fg=WHITE,width=0)
    heading.config(text=label)
    note.config(text=message)
    if saved is not None:showmap()
    else:clear(message)

def refresh():
    global saved,original,stage_name
    try:
        while not events.empty():
            k,v=events.get()
            if k=='audio':
                audio.config(text=v)
                continue
            if v[0]!=request[0]:continue
            if k=='status':live.config(text=v[1])
            elif k=='paused':
                step.config(text='PAUSED • map frozen 已暂停，地图冻结')
                live.config(text='Resume to continue 恢复播放后继续')
            elif k=='live':
                state,cells,moved=v[1]
                step.config(text='REWARDS • waiting for lids 奖励已记录，等待盖箱' if state=='Locked' else ('TRACKING 实时跟踪' if moved else 'LIDS • waiting for motion 已盖箱，等待移动'))
                paint_live(field,cells,field.winfo_reqwidth(),field.winfo_reqheight())
            elif k=='clear':waiting()
            elif k=='end':
                saved,original,stage_name,msg=v[1]
                finish(stage_name,msg)
            elif k=='error':finish('Capture stopped 截屏停止 • '+stage_name,v[1])
    except Exception as e:
        if active:cancel.set()
        live.config(text='Display error 显示错误')
        note.config(text='Check monitor / 请检查显示器 • '+str(e)[:90])
    finally:root.after(55,refresh)

def save(event=None):
    if active or saved is None:return
    path=filedialog.asksaveasfilename(parent=root,title='Save map 保存地图',defaultextension='.png',initialfile=NAME+'-map.png',filetypes=[('PNG','*.png')])
    if path:
        if original is None or stage_name.startswith('START'):saved.save(path)
        else:
            out=Image.new('RGB',(1080,1400))
            out.paste(original,(0,0));out.paste(saved,(0,700))
            out.save(path)
def quit_app():
    store_opacity()
    quit_now.set()
    if cancel:cancel.set()
    speech.put(None)
    root.destroy()
keys=shortcuts.Keys(root,dict(items=show_items,guide=open_guide,shuffle=toggle,reset=reset,save=save))
overlay.watch(root,keys)
root.protocol('WM_DELETE_WINDOW',quit_app)
for task in (monitor,speaker):threading.Thread(target=task,daemon=True).start()
refresh()
root.mainloop()
