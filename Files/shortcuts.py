"""Only visibility has a default. Other shortcuts stay local."""
from pathlib import Path
import os,json,string
import tkinter as tk
from tkinter import ttk
from theme import NAVY,BLUE,WHITE,ORANGE,INK,MUTED

PATH=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'SHUFFLE-Traker'/'keys.json'
ACTIONS={'items':'Items 背包','guide':'Antiques 古董图鉴','shuffle':'Start/Stop Shuffle 开始或停止洗牌','reset':'Reset 重置','save':'Save map 保存地图','visibility':'Show / Hide 显示或隐藏'}
MODS=('Ctrl','Alt','Shift')
KEYS=tuple(string.ascii_uppercase+string.digits)+tuple('F'+str(i) for i in range(1,25))+('[',']','Escape','Home','End','Insert','Delete','Pause')
def valid(mapping):
    if not isinstance(mapping,dict):return False
    used=set()
    for action,val in mapping.items():
        if action not in ACTIONS or not isinstance(val,str) or val in used:return False
        parts=val.split('+')
        if parts[-1] not in KEYS or parts[:-1]!=[m for m in MODS if m in parts]:return False
        used.add(val)
    return True

def load(path=PATH):
    if not path.exists():return {'visibility':'['}

    try:
        mapping=json.loads(path.read_text(encoding='utf8'))
        return mapping if valid(mapping) else {}
    except (OSError,ValueError):return {}

def persist(mapping,path=PATH):
    if not valid(mapping):raise ValueError('Duplicate or invalid key / 快捷键重复或无效')
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(mapping),encoding='utf8')
    tmp.replace(path)

def chord(event):
    key=chr(event.keycode) if os.name=="nt" and 48<=event.keycode<=57 else event.keysym
    key={'bracketleft':'[','bracketright':']'}.get(key,key)
    if len(key)==1:key=key.upper()
    if key not in KEYS:return ''
    return '+'.join([m for m,flag in zip(MODS,(4,0x20008,1)) if event.state&flag]+[key])

class Keys:
    def __init__(self,root,callbacks):
        self.mapping=load()
        # Migrate old settings once, preserving deliberately cleared bindings later.
        flag=PATH.with_name('visibility-v1')
        if not flag.exists():
            if 'visibility' not in self.mapping and '[' not in self.mapping.values():
                self.mapping['visibility']='['
            try:
                persist(self.mapping)
                flag.touch()
            except OSError:pass
        self.callbacks=callbacks
        self.root=root
        self.held=set()
        root.bind_all('<KeyPress>',self.press,add='+')
        root.bind_all('<KeyRelease>',lambda e:self.held.discard(e.keycode),add='+')
        root.bind_all('<FocusOut>',lambda e:self.held.clear(),add='+')
    def press(self,event):
        if not self.mapping or event.keycode in self.held:return
        top=event.widget.winfo_toplevel()
        if top!=self.root and not getattr(top,'inventory_panel',False):return
        if event.widget.winfo_class() in ('Entry','TEntry','TCombobox','Text','Listbox'):return
        key=chord(event)
        for action,value in self.mapping.items():
            if action!='visibility' and key==value:
                self.held.add(event.keycode)
                self.callbacks[action]()
                return 'break'
    def edit(self,parent):
        d=tk.Toplevel(parent,bg=NAVY,padx=16,pady=12)
        d.title('Shortcuts / 快捷键')
        d.transient(parent)
        d.attributes('-topmost',True)
        tk.Label(d,text='Show / Hide works globally. Other keys are local.\n显示或隐藏为全局快捷键，其余仅在本窗口生效。',bg=NAVY,fg=MUTED).grid(row=0,columnspan=5,pady=8)
        rows={}
        for i,(action,label) in enumerate(ACTIONS.items(),1):
            parts=self.mapping.get(action,'').split('+')
            tk.Label(d,text=label,bg=NAVY,fg=WHITE).grid(row=i,column=0,sticky='w',padx=4,pady=5)
            switches=[]
            for j,m in enumerate(MODS,1):
                var=tk.BooleanVar(d,value=m in parts)
                tk.Checkbutton(d,text=m,variable=var,bg=NAVY,fg=WHITE,selectcolor=BLUE,activebackground=NAVY,activeforeground=WHITE).grid(row=i,column=j)
                switches.append(var)
            pick=ttk.Combobox(d,values=('—',)+KEYS,width=9,state='readonly')
            pick.set(parts[-1] or '—')
            pick.grid(row=i,column=4)
            rows[action]=(switches,pick)
        status=tk.Label(d,text='—  Unassigned / 未设置',bg=NAVY,fg=MUTED)
        status.grid(row=7,columnspan=5,pady=8)
        def clear():
            for switches,pick in rows.values():
                for v in switches:v.set(False)
                pick.set('—')
        def save():
            mapping={}
            for action,(switches,pick) in rows.items():
                if pick.get()!='—':
                    mapping[action]='+'.join([m for m,v in zip(MODS,switches) if v.get()]+[pick.get()])
            try:persist(mapping)
            except (ValueError,OSError) as e:
                status.config(text=str(e) if isinstance(e,ValueError) else 'Save failed / 保存失败',fg=ORANGE)
                return
            self.mapping=mapping
            d.destroy()
        tk.Button(d,text='Clear all 清空',command=clear,bg=BLUE,fg=WHITE).grid(row=8,column=0,sticky='ew')
        tk.Button(d,text='Save 保存',command=save,bg=ORANGE,fg=INK).grid(row=8,column=3,columnspan=2,sticky='ew')
        d.grab_set()
        d.wait_window()
        if parent.winfo_exists():parent.grab_set()
