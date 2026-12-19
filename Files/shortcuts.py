"""Only visibility has a default. Other shortcuts stay local."""
from pathlib import Path
import os,json,string
import tkinter as tk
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
    if os.name=='nt':key={219:'[',221:']',45:'Insert',46:'Delete',19:'Pause'}.get(event.keycode,key)
    if len(key)==1:key=key.upper()
    if key not in KEYS:return ''
    return '+'.join([m for m,flag in zip(MODS,(4,0x20008,1)) if event.state&flag]+[key])

def button_caption(recording):
    return 'Done' if recording else 'Record'

class Recorder:
    """Preview a chord. Done or a second physical press confirms it."""
    def __init__(self):
        self.pending=''
        self.down=set()

    def press(self,event):
        if event.keycode in self.down:return 'held'
        self.down.add(event.keycode)
        if event.keysym.startswith(('Control_', 'Alt_', 'Shift_')):return 'modifier'
        value=chord(event)
        if not value:
            self.pending=''
            return 'unsupported'
        if self.pending==value:return 'confirmed'
        self.pending=value
        return 'preview'

    def release(self,event):
        self.down.discard(event.keycode)

def rebind(mapping,action,value,write=persist):
    proposed=mapping.copy()
    if value:
        for other,existing in mapping.items():
            if other!=action and existing==value:
                raise ValueError('Already used / 快捷键已被占用 · '+ACTIONS[other])
        proposed[action]=value
    else:proposed.pop(action,None)
    write(proposed)
    return proposed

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
        if getattr(self.root,'in_settings',False) or not self.mapping or event.keycode in self.held:return
        top=event.widget.winfo_toplevel()
        if top!=self.root and not getattr(top,'inventory_panel',False):return
        if event.widget.winfo_class() in ('Entry','TEntry','TCombobox','Text','Listbox'):return
        key=chord(event)
        for action,value in self.mapping.items():
            if action!='visibility' and key==value:
                self.held.add(event.keycode)
                self.callbacks[action]()
                return 'break'
    def edit(self,parent,back):
        d=tk.Frame(parent,bg=NAVY,padx=12,pady=12)
        d.pack(fill='both',expand=True)
        self.root.record_page=True
        d.bind('<Destroy>',lambda e:setattr(self.root,'record_page',False) if e.widget==d else None)
        font=('Segoe UI',-14,'bold')
        fields={}
        buttons={}
        active=None
        recorder=Recorder()
        hint='Click Record, press your shortcut, then click Done.\n点击 Record，按下快捷键，再点 Done 保存。'
        tk.Label(d,text=hint,bg=NAVY,fg=WHITE,font=font).grid(row=0,columnspan=4,pady=(0,10))
        status=tk.Label(d,bg=NAVY,fg=MUTED,font=('Segoe UI',-13),height=2,wraplength=460)
        status.grid(row=len(ACTIONS)+1,column=0,columnspan=4,sticky='ew',pady=8)
        default='Show / Hide is global. Other shortcuts work here only.\n显示或隐藏全局生效，其余快捷键仅在本程序内生效。'
        def show(message=default,color=MUTED):
            for action,field in fields.items():
                selected=active==action
                value=self.mapping.get(action,'—')
                if selected:value=recorder.pending or 'Press keys 请按键'
                field.config(text=value,fg=ORANGE if selected else WHITE)
                buttons[action].config(text=button_caption(selected),bg=ORANGE if selected else BLUE,
                                       fg=INK if selected else WHITE)
            status.config(text=message,fg=color)
        def stop(message=default):
            nonlocal active
            active=None
            d.focus_set()
            show(message)
        def begin(action):
            nonlocal active,recorder
            if action==active:
                if recorder.pending:commit(action,recorder.pending)
                else:stop('Unchanged / 未更改')
                return
            if active:
                show('Finish the current recording first / 请先点击当前行的 Done',ORANGE)
                return
            active=action
            recorder=Recorder()
            d.focus_set()
            show('Press a shortcut. Done without a key keeps the old setting.\n请按下快捷键。未录入时点击 Done 可保留原设置。')
        def commit(action,value):
            if active and active!=action:
                show('Finish recording first / 请先完成录入',ORANGE)
                return
            try:self.mapping=rebind(self.mapping,action,value)
            except (ValueError,OSError) as exc:
                recorder.pending=''
                show(str(exc) if isinstance(exc,ValueError) else 'Save failed / 保存失败',ORANGE)
                return
            stop(('Saved / 已保存 · '+value) if value else 'Cleared / 已清除')
        def press(event):
            if not active:return
            result=recorder.press(event)
            if result=='confirmed':commit(active,recorder.pending)
            elif result=='preview':
                show('Click Done or repeat the same shortcut to save.\n点击 Done 或再次按下相同的快捷键即可保存。')
            elif result=='unsupported':
                show('Try Insert, F1–F24, letters, numbers or brackets with Ctrl, Alt or Shift.\n可用 Insert、功能键、字母、数字或方括号，可搭配 Ctrl、Alt 或 Shift。',ORANGE)
            return 'break'
        for i,(action,label) in enumerate(ACTIONS.items(),1):
            tk.Label(d,text=label,bg=NAVY,fg=WHITE,font=('Segoe UI',-13)).grid(row=i,column=0,sticky='w',padx=(0,12))
            field=tk.Label(d,width=20,font=font,bg=INK,fg=WHITE,pady=5)
            field.grid(row=i,column=1,pady=3,sticky='ew')
            fields[action]=field
            button=tk.Button(d,text='Record',command=lambda a=action:begin(a),width=8,
                             font=font,relief='flat',cursor='hand2',pady=5,activebackground=ORANGE)
            button.grid(row=i,column=2,padx=(6,0),pady=3,sticky='ew')
            buttons[action]=button
            tk.Button(d,text='Clear 清除',command=lambda a=action:commit(a,''),relief='flat',
                      font=('Segoe UI',-13),cursor='hand2',bg=NAVY,fg=MUTED).grid(row=i,column=3,padx=(6,0))
        tk.Button(d,text='‹  Back 返回',command=back,font=font,relief='flat',bg=ORANGE,
                  fg=INK,pady=5).grid(row=len(ACTIONS)+2,columnspan=4,sticky='ew')
        show()
        d.bind('<KeyPress>',press)
        d.bind('<KeyRelease>',lambda e:recorder.release(e))
        d.bind('<FocusOut>',lambda e:recorder.down.clear() if e.widget==d else None)
        d.focus_set()
