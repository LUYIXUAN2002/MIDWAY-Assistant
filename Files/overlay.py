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

def slider(root):
    try:initial=opacity(PREF.read_text())
    except (OSError,UnicodeError):initial=100
    bar=tk.Frame(root,bg=NAVY,padx=10,pady=6)
    bar.pack(side='bottom',fill='x')
    tk.Label(bar,text='Opacity 不透明度',bg=NAVY,fg=WHITE,font=('Segoe UI',-14)).pack(side='left')
    percent=tk.Label(bar,bg=NAVY,fg=WHITE,width=5,font=('Segoe UI',-14,'bold'))
    percent.pack(side='right')
    def write():
        try:
            PREF.parent.mkdir(parents=True,exist_ok=True)
            PREF.write_text(str(scale.get()),encoding='ascii')
        except OSError:percent.config(text='Save? 存?',width=10)
    def change(value):
        n=opacity(value)
        root.attributes('-alpha',n/100)
        percent.config(text=f'{n}%')
    scale=tk.Scale(bar,from_=20,to=100,orient='horizontal',showvalue=False,command=change,
                   bg=ORANGE,fg=WHITE,troughcolor=BLUE,activebackground=ORANGE,sliderlength=20,
                   highlightthickness=0,width=13,bd=1)
    scale.pack(side='left',fill='x',expand=True,padx=6)
    scale.set(initial)
    scale.bind('<ButtonRelease-1>',lambda e:root.after_idle(write))
    scale.bind('<KeyRelease>',lambda e:write())
    change(initial)
    return write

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
        if root.grab_current() is not None:return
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
