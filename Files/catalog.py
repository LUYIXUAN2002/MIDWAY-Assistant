"""Embedded, searchable Antique recipes."""
import tkinter as tk
from tkinter import ttk
from PIL import Image,ImageTk
from inventory import ITEMS,ART,name
from theme import NAVY,WHITE,MUTED,BLUE,INK,ORANGE
import os
from pathlib import Path

def includes(i,query):
    return query in name(i).casefold() or (i in ITEMS and any(
        includes(j,query) for route in ITEMS[i]['routes'] for j in route))

def results(hero,query):
    return [i for i,x in ITEMS.items() if
            (not hero or not x['heroes'] or hero in x['heroes']) and includes(i,query.strip().casefold())]

def panel(parent,chosen=0,fetch=True):
    w=tk.Frame(parent,bg=NAVY,padx=10,pady=6)
    colors=dict(bg=NAVY,fg=WHITE)
    def label(parent,text,color=MUTED):
        tk.Label(parent,text=text,bg=NAVY,fg=color,anchor='w',font=('Segoe UI',-13,'bold'),
                 wraplength=392,justify='left').pack(fill='x',pady=3)
    header=tk.Frame(w,bg=NAVY)
    header.pack(fill='x',pady=(0,6))
    def browse():
        import webbrowser
        path=Path(__file__).resolve().parent.parent/'Antiques.html'
        try:
            if path.is_file() and webbrowser.open(path.as_uri()):return
        except (OSError,webbrowser.Error):pass
        link.config(text='Open Antiques.html / 手动打开网页')
    link=tk.Button(header,text='Open in browser 在浏览器中打开',command=browse,relief='flat',
                   font=('Segoe UI',-13,'bold'),bg=BLUE,fg=WHITE,cursor='hand2',pady=5)
    link.pack(side='right')
    label(header,'古董图鉴 / Antiques',WHITE)
    heroes=ttk.Combobox(w,state='readonly',values=['All heroes / 全部英雄']+[name(i) for i in range(10,41)])
    heroes.pack(fill='x')
    heroes.current(chosen-9 if chosen in range(10,41) else 0)
    label(w,'Search item or part   /   搜索古董或配件')
    search=tk.StringVar(master=w)
    tk.Entry(w,textvariable=search,font=('Segoe UI',-15),bg=INK,fg=WHITE,insertbackground=WHITE).pack(fill='x')
    picker=ttk.Combobox(w,state='readonly',font=('Segoe UI',-14))
    picker.pack(fill='x',pady=6)
    tree=tk.Frame(w,bg=NAVY)
    tree.pack(fill='x')
    options=[]
    routes={}
    checks={}
    cache=Path(os.getenv('LOCALAPPDATA',str(Path.home())))/'SHUFFLE-Traker'/'icons'
    def draw(*args):
        for child in tree.winfo_children():child.destroy()
        if not options:
            label(tree,'No matches / 暂无匹配')
            return
        target=options[max(0,picker.current())]
        label(tree,name(target)+'   •   '+format(ITEMS[target]['cost'],',')+' G',WHITE)
        def part(i,path,depth):
            x=ITEMS[i]
            idx=routes.get(i,0)
            if len(x['routes'])>1:
                row=tk.Frame(tree,bg=NAVY)
                row.pack(anchor='w',padx=depth*14,pady=3)
                def change(k):
                    routes[i]=k
                    draw()
                for n in range(len(x['routes'])):
                    tk.Button(row,text=f'Route 路线 {n+1}',command=lambda k=n:change(k),
                              bg=ORANGE if n==idx else BLUE,fg=WHITE,relief='flat').pack(side='left',padx=2)
            ids=x['routes'][idx]+([44] if x['fee'] else [])
            for pos,j in enumerate(ids):
                key=path+(idx,pos)
                if key not in checks:checks[key]=tk.BooleanVar(master=w)
                title=name(j) if j!=44 else f"Scroll / 卷轴   {x['fee']:,} G"
                b=tk.Checkbutton(tree,text=title,variable=checks[key],anchor='w',justify='left',
                                 wraplength=300,selectcolor=BLUE,activebackground=BLUE,activeforeground=WHITE,
                                 font=('Segoe UI',-13),**colors)
                try:
                    with Image.open(cache/(ART[j]+'.png')) as pic:
                        b.icon=ImageTk.PhotoImage(pic.resize((33,24)),master=w)
                    b.config(image=b.icon,compound='left')
                except OSError:pass
                b.pack(fill='x',padx=(depth*16,0))
                if j in ITEMS:part(j,key,depth+1)
        part(target,(target,),0)
        label(tree,'Eligible / 适用英雄')
        label(tree,'  •  '.join(name(i) for i in ITEMS[target]['heroes']) or 'All heroes / 全部英雄',WHITE)
    def filter_list(*args):
        query=search.get().strip().casefold()
        hero=heroes.current()+9 if heroes.current()>0 else 0
        options[:]=results(hero,query)
        picker.config(values=[name(i) for i in options])
        if options:picker.current(0)
        else:picker.set('')
        if query:
            for i,x in ITEMS.items():
                for n,r in enumerate(x['routes']):
                    if any(includes(j,query) for j in r):
                        routes[i]=n
                        break
        draw()
    heroes.bind('<<ComboboxSelected>>',filter_list)
    picker.bind('<<ComboboxSelected>>',draw)
    search.trace_add('write',filter_list)
    filter_list()
    # A standalone catalog can warm the icon cache without starting screen capture.
    import queue,threading
    from inventory import load_bank
    stop=threading.Event()
    w.bind('<Destroy>',lambda e:stop.set() if e.widget==w else None,add='+')
    if fetch:
        loaded=queue.Queue()
        threading.Thread(target=load_bank,args=(loaded,stop),daemon=True).start()
        def check():
            if stop.is_set():return
            if not loaded.empty():
                done=isinstance(loaded.get(),dict)
                draw()
                if done:return
            w.after(500,check)
        w.after(500,check)
    else:
        w.after(2000,draw)
    return w
