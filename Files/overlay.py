"""Local opacity and a non-consuming Windows visibility shortcut."""
import ctypes as ct
from ctypes import wintypes as wt
import tkinter as tk
from shortcuts import PATH
from theme import NAVY, WHITE, ORANGE, BLUE

PREF=PATH.with_name('opacity.txt')
def opacity(value):
    try:return min(100,max(20,int(float(value))))
    except (ValueError,TypeError,OverflowError):return 100

def load_opacity():
    try:return opacity(int(PREF.read_text().strip()))
    except (OSError,ValueError):return 85

class Opacity:
    def __init__(self,root):
        self.root=root
        self.value=load_opacity()
        self.root.attributes('-alpha',self.value/100)
        self.commit=None

    def save(self):
        if self.commit:self.commit()

    def slider(self,parent):
        bar=tk.Frame(parent,bg=NAVY)
        bar.pack(fill='x',pady=(0,10))
        canvas=tk.Canvas(bar,width=264,height=36,bg=NAVY,highlightthickness=0,cursor='hand2')
        canvas.pack(side='left',expand=True,fill='x')
        number=tk.StringVar(value=str(self.value))
        entry=tk.Entry(bar,textvariable=number,width=4,justify='center',font=('Segoe UI',-17,'bold'),
                       relief='flat',bg='#19365E',fg=WHITE,insertbackground=WHITE)
        entry.pack(side='left',ipady=4,padx=(10,4))
        tk.Label(bar,text='%',fg=WHITE,bg=NAVY,font=('Segoe UI',-15)).pack(side='left')
        def draw(event=None):
            w=max(30,canvas.winfo_width())
            x=13+(self.value-20)*(w-26)/80
            canvas.delete('all')
            canvas.create_line(13,18,w-13,18,fill='#345487',width=6,capstyle='round')
            canvas.create_line(13,18,x,18,fill=ORANGE,width=6,capstyle='round')
            canvas.create_oval(x-10,8,x+10,28,fill=ORANGE,outline=WHITE,width=2)
        def apply(n):
            self.value=opacity(n)
            number.set(str(self.value))
            self.root.attributes('-alpha',self.value/100)
            draw()
        def commit(event=None):
            try:apply(int(number.get().strip().rstrip('%％')))
            except ValueError:apply(self.value)
            try:
                PREF.parent.mkdir(parents=True,exist_ok=True)
                PREF.write_text(str(self.value),encoding='ascii')
            except OSError:entry.config(fg=ORANGE)
        def drag(event):
            apply(round(20+80*(event.x-13)/max(1,canvas.winfo_width()-26)))
        self.commit=commit
        bar.bind('<Destroy>',lambda e:setattr(self,'commit',None) if e.widget==bar else None)
        entry.bind('<Return>',commit)
        entry.bind('<FocusOut>',commit)
        entry.bind('<FocusIn>',lambda e:entry.select_range(0,'end'))
        canvas.bind('<Configure>',draw)
        canvas.bind('<Button-1>',drag)
        canvas.bind('<B1-Motion>',drag)
        canvas.bind('<ButtonRelease-1>',commit)

MOD={'Ctrl':17,'Alt':18,'Shift':16}
SPECIAL={'[':0xDB,']':0xDD,'Escape':27,'Home':36,'End':35,'Insert':45,'Delete':46,'Pause':19}
def vk(key):
    if key in SPECIAL:return SPECIAL[key]
    if len(key)==1:return ord(key)
    return 111+int(key[1:])

class Edge:
    held=False
    def poll(self,binding,down):
        if not binding:
            self.held=False
            return False
        *mods,key=binding.split('+')
        before=self.held
        self.held=down(vk(key))
        return self.held and not before and all(down(v)==(m in mods) for m,v in MOD.items()) and not (down(91) or down(92))

def watch(root,keys):
    user=ct.windll.user32
    edge=Edge()
    def down(code):return bool(user.GetAsyncKeyState(code)&0x8000)
    def poll():
        root.after(30,poll)
        if not edge.poll(keys.mapping.get('visibility'),down):return
        if root.grab_current() is not None or getattr(root,'record_page',False):return
        if root.state()=='iconic':
            # Restore without activating the tracker over the game.
            ancestor=user.GetAncestor
            ancestor.restype=wt.HWND
            hwnd=ancestor(wt.HWND(root.winfo_id()),2)
            user.ShowWindow(wt.HWND(hwnd),4)
            root.after(150,lambda:root.deiconify() if root.state()=='iconic' else None)
        elif root.state()=='normal':
            focus=root.focus_displayof()
            if focus and focus.winfo_class() in ('Entry','TEntry','TCombobox','Text','Listbox'):return
            root.iconify()
    root.after(30,poll)
