import selection, shortcuts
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
    ps="""Add-Type -AssemblyName System.Speech
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.Rate=2
while ($null -ne ($line=[Console]::ReadLine())) { $s.Speak($line) }"""
    try:
        with subprocess.Popen(['powershell.exe','-NoProfile','-NonInteractive','-Command',ps],stdin=subprocess.PIPE,text=True,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
            while True:
                line=speech.get()
                if line is None:break
                gen,line=line
                if gen!=request[0]:continue
                if proc.poll() is not None:raise RuntimeError('Voice unavailable')
                proc.stdin.write(line+'\n');proc.stdin.flush()
            proc.stdin.close()
    except Exception:events.put(('audio','Voice unavailable • use display'))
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
            events.put(('status',(gen,'Retrying capture '+str(retries)+'/4')))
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
                initial=draw_map(w,'START • BEFORE SHUFFLE')
            if stage!=phase and w.state=='Tracking':
                initial=draw_map(w,'START • BEFORE SHUFFLE')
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
                return None,None,'No map','BEGIN appeared before a shuffle was tracked. Start before the rewards are covered.'
            return current,initial,stage,sess.watch.message
        if now-lastshow>.15:
            label=sess.status.split(' • Frame ')[0]
            if sess.watch.state=='Scanning' and label=='Board not detected':label='Scanning for rewards'
            events.put(('status',(gen,f'{label}  ·  Frame {sess.n}')))
            lastshow=now
        cancel.wait(max(.001,(.085 if sess.watch.state=='Scanning' else .020)-(time.monotonic()-now)))
    if sess.watch.state=='Tracking' and sess.watch.moved and sess.watch.recent:
        w=sess.watch
        w.pos,w.miss,w.broken,w.doubt,_=w.recent[-1]
        label='LAST SEEN • MANUAL STOP'
        return draw_map(w,label),initial,label,'Stopped before BEGIN • last tracked positions'
    if initial is not None:
        return None,None,'No motion tracked','Only the reveal was detected. No final positions were confirmed.'
    return None,None,'Stopped','No reward board was detected.'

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
    ct.windll.shell32.SetCurrentProcessExplicitAppUserModelID("SHUFFLE.Traker.Desktop")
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
    a=tk.Label(parent,text=text,font=('Segoe UI',size,'bold'),bg=bg,fg=color,wraplength=398,justify='center')
    a.pack(pady=4)
    return a
body=tk.Frame(root,bg=bg)
body.pack(padx=9,pady=6)
heading=line(body,'Ready • Full screen',13,WHITE)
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
    heading.config(text='Stopped • Starting board' if showing_start else 'Stopped • Last result')
    note.config(text='Starting rewards before any moves' if showing_start else last_note)
    panel.config(cursor='hand2' if original is not None else '')
    if original is not None:
        audio.config(text=('Click map for result' if showing_start else 'Click map for starting board')+'')
    panel.image=ImageTk.PhotoImage(image.resize((396,257)))
    panel.delete('all')
    panel.create_image(0,0,anchor='nw',image=panel.image)
brand=ImageTk.PhotoImage(mark(56))
def welcome():
    panel.delete('all')
    panel.create_image(198,52,image=brand)
    panel.create_text(198,111,text=NAME,fill=WHITE,font=('Segoe UI',-32,'bold'))
    panel.create_text(198,144,text=VERSION,fill=MUTED,font=('Segoe UI',-15,'bold'))
    panel.create_rectangle(171,165,225,168,fill=ORANGE,outline='')
    panel.create_text(198,208,text='Items  /  背包   •   Live builds\nStart Shuffle   •   Mystery boxes',justify='center',fill=WHITE,font=('Segoe UI',-16))
welcome()
note=line(body,'GB  500     GS  150     BO  Book     HA  Life',10,WHITE)
def open_guide(event=None):
    guide=Path(__file__).resolve().parent.parent/'Antiques.html'
    try:
        chosen=getattr(inventory_window,'selected_hero',0) if inventory_window and inventory_window.winfo_exists() else 0
        if chosen:
            import webbrowser
            if webbrowser.open(guide.as_uri()+'#hero='+str(chosen)):return
        os.startfile(str(guide))
    except OSError as exc:
        messagebox.showerror(TITLE, 'Open Antiques.html from the extracted folder.\n请打开解压目录中的 Antiques.html。\n'+str(exc))
inventory_window=None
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
    global inventory_window
    if inventory_window is not None and inventory_window.winfo_exists():
        inventory_window.lift()
        return
    try:
        import inventory
        with mss.mss() as grab:
            d=display_here(grab.monitors[1:])
        inventory_window=inventory.panel(root,inventory_area,d)
    except Exception as exc:
        messagebox.showerror(TITLE,str(exc))
guide_btn=tk.Frame(root,bg=BLUE)
tk.Button(guide_btn,text='Items 背包',command=show_items,relief='flat',
          font=('Segoe UI',-14,'bold'),bg=ORANGE,fg=INK,pady=6,cursor='hand2').pack(side='left',expand=True,fill='x')
tk.Button(guide_btn,text='Antiques 古董',command=open_guide,
          font=('Segoe UI',-14,'bold'),bg=NAVY,fg=WHITE,relief='flat',
          cursor='hand2',pady=6).pack(side='left',expand=True,fill='x',padx=(3,0))
guide_btn.pack(fill='x',padx=6)
bar=tk.Frame(root,bg=bg)
bar.pack(fill='x',padx=6,pady=5)
mini=tk.Frame(root,bg=bg)
step=tk.Label(mini,bg=bg,fg=WHITE,font=('Segoe UI',-13,'bold'))
step.pack(pady=2)
field=tk.Canvas(mini,width=224,height=124,bg=NAVY,highlightthickness=0)
field.pack()
live=tk.Label(mini,bg=bg,fg=WHITE,font=('Segoe UI',-12),wraplength=216)
live.pack(pady=2)
def waiting():
    step.config(text='SCANNING')
    field.delete('all')
    field.create_text(field.winfo_reqwidth()/2,field.winfo_reqheight()/2,text='Waiting for the reveal',width=170,font=('Segoe UI',-13),fill=MUTED)
audio=line(root,'Full screen',9,MUTED)

def screen_at(displays,x,y):
    return next((d for d in displays if d['left']<=x<d['left']+d['width'] and d['top']<=y<d['top']+d['height']),displays[0]).copy()

def display_here(displays):
    return screen_at(displays,root.winfo_rootx()+root.winfo_width()//2,root.winfo_rooty()+root.winfo_height()//2)

def set_area(area):
    global selected
    selected=area
    audio.config(text=selection.label(area))
    if saved is None:
        heading.config(text='Ready • '+selection.label(area))
        note.config(text='GB  500     GS  150     BO  Book     HA  Life')
        welcome()

def settings():
    if active:return
    try:
        with mss.mss() as grab:
            display=display_here(grab.monitors[1:])
        selection.choose(root,display,selected,set_area,keys.edit)
    except Exception as exc:
        note.config(text='Settings unavailable • '+str(exc)[:80])

def reset():
    global cancel,request,saved,original,stage_name
    if cancel is not None:cancel.set()
    # Invalidate all in-flight map, status and end events before returning to Ready.
    request=(request[0]+1,'Stopped',None,False)
    saved=original=cancel=None
    stage_name=''
    finish('Ready • '+selection.label(selected),'GB  500     GS  150     BO  Book     HA  Life')
    welcome()

def toggle():
    global monitor_area
    global active,cancel,request,saved,original,stage_name
    if active:
        cancel.set()
        action.config(state='disabled',text='Stopping…')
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
                    heading.config(text='Selected area is unavailable')
                    note.config(text='Open Settings to select a new area.')
                    return
                area=selected.copy()
    except Exception as e:
        heading.config(text='Cannot capture display')
        note.config(text=str(e)[:90])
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
    live.config(text='Starting • '+selection.label(selected))
    field.config(width=max(174,min(274,int(area['width']*.186))),height=max(104,min(158,int(area['height']*.145))))
    mini.pack(before=guide_btn,padx=4)
    waiting()
    action.config(text='Stop',width=9,bg=ORANGE,fg=INK)
    root.title(TITLE+' • Running')
    root.update_idletasks()
    # Keep the moving map below the reward grid.
    d=monitor_area
    x=d['left']+6
    y=d['top']+max(0,d['height']-root.winfo_reqheight()-108)
    if selected is not None:
        # Prefer space outside the selected rectangle.
        width=root.winfo_reqwidth()+24
        height=root.winfo_reqheight()+54
        right=area['left']+area['width']+6
        below=area['top']+area['height']+6
        if x+width<=area['left']:pass
        elif right+width<=d['left']+d['width']:x=right
        elif below+height<=d['top']+d['height']:y=below
        elif area['top']-height>=d['top']:y=area['top']-height
    user.SetWindowPos(w.HWND(user.GetParent(root.winfo_id()) or root.winfo_id()),w.HWND(-1),x,y,0,0,0x0011)
    jobs.put((request,cancel))

action=tk.Button(bar,text='Start Shuffle',command=toggle,relief='flat',font=('Segoe UI',11,'bold'),bg=NAVY,fg=WHITE,activebackground='#FF815C',activeforeground=INK,cursor='hand2',pady=5)
action.pack(side='left',fill='x',expand=True)
def secondary(text,fn):
    return tk.Button(bar,text=text,command=fn,relief='flat',font=('Segoe UI',-14,'bold'),
                     bg=NAVY,fg=WHITE,activebackground=WHITE,activeforeground=BLUE,
                     padx=9,cursor='hand2')
reset_btn=secondary('Reset',reset)
reset_btn.pack(side='left',fill='both',padx=(5,0))
save_btn=secondary('Save',lambda:save())
settings_btn=secondary('Settings',settings)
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
    body.pack(before=guide_btn,padx=9,pady=6)
    audio.pack(pady=4)
    action.config(state='normal',text='Start Shuffle',bg=NAVY,fg=WHITE,width=0)
    heading.config(text=label)
    note.config(text=message)
    if saved is not None:showmap()
    else:clear(message)
    root.deiconify()
    root.update_idletasks()
    area=monitor_area
    if area:
        x=area['left']+8
        y=area['top']+max(8,(area['height']-root.winfo_reqheight()-56)//2)
        user.SetWindowPos(w.HWND(user.GetParent(root.winfo_id()) or root.winfo_id()),w.HWND(-1),x,y,0,0,0x0011)
    root.lift()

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
                step.config(text='PAUSED • map frozen')
                live.config(text='Resume playback to continue')
            elif k=='live':
                state,cells,moved=v[1]
                step.config(text='REWARDS • waiting for lids' if state=='Locked' else ('TRACKING • live' if moved else 'LIDS • waiting for motion'))
                paint_live(field,cells,field.winfo_reqwidth(),field.winfo_reqheight())
            elif k=='clear':waiting()
            elif k=='end':
                saved,original,stage_name,msg=v[1]
                finish(stage_name,msg)
            elif k=='error':finish('Capture stopped • '+stage_name,v[1])
    except Exception as e:
        if active:cancel.set()
        live.config(text='Display error')
        note.config(text=str(e)[:90])
    finally:root.after(55,refresh)

def save(event=None):
    if active or saved is None:return
    path=filedialog.asksaveasfilename(parent=root,defaultextension='.png',initialfile=NAME+'-map.png',filetypes=[('PNG','*.png')])
    if path:
        if original is None or stage_name.startswith('START'):saved.save(path)
        else:
            out=Image.new('RGB',(1080,1400))
            out.paste(original,(0,0));out.paste(saved,(0,700))
            out.save(path)
def quit_app():
    quit_now.set()
    if cancel:cancel.set()
    speech.put(None)
    root.destroy()
keys=shortcuts.Keys(root,dict(items=show_items,guide=open_guide,shuffle=toggle,reset=reset,save=save))
root.protocol('WM_DELETE_WINDOW',quit_app)
for task in (monitor,speaker):threading.Thread(target=task,daemon=True).start()
refresh()
root.mainloop()
