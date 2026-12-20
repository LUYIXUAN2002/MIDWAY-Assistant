"""Embedded, searchable Antique recipes."""
import tkinter as tk
import json
from inventory import GUIDE,thumbnail
HEROES=dict(enumerate("arc_warden axe bex crystal_maiden dark_seer dawnbreaker dazzle gyrocopter hoodwink invoker keeper_of_the_light kez kunkka largo legion_commander lina marci mars mirana muerta oracle snapfire sniper spirit_breaker techies shredder troll_warlord ursa venomancer void_spirit windrunner".split(),10))
EFFECTS={int(k):v for k,v in json.JSONDecoder().raw_decode(GUIDE.read_text(encoding="utf8").split("const effects=",1)[1])[0].items()}
from PIL import Image,ImageTk
from inventory import ITEMS,ART,name
from theme import NAVY,WHITE,MUTED,BLUE,INK,ORANGE
from pathlib import Path

def asset(i):
    return 'hero_'+HEROES[i] if i in HEROES else ART[i]

def includes(i,query):
    return query in name(i).casefold() or (i in ITEMS and any(
        includes(j,query) for route in ITEMS[i]['routes'] for j in route))

def results(hero,query):
    return [i for i,x in ITEMS.items() if
            (not hero or not x['heroes'] or hero in x['heroes']) and includes(i,query.strip().casefold())]

def panel(parent,chosen=0,inv=None):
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
            if path.is_file() and webbrowser.open(path.as_uri()+(f'#hero={hero}' if hero else '')):return
        except (OSError,webbrowser.Error):pass
        link.config(text='Open Antiques.html / 手动打开网页')
    link=tk.Button(header,text='Open in browser 在浏览器中打开',command=browse,relief='flat',
                   font=('Segoe UI',-13,'bold'),bg=BLUE,fg=WHITE,cursor='hand2',pady=5)
    link.pack(side='right')
    label(header,'古董图鉴 / Antiques',WHITE)
    hero=chosen if chosen in HEROES else 0
    target=None
    expanded=set()
    checks={}
    routes={}
    photos={}
    search=tk.StringVar(master=w)
    form=tk.Frame(w,bg=NAVY)
    form.pack(fill='x')
    def button(parent,title,command):
        return tk.Button(parent,text=title,command=command,bg='#172F56',fg=WHITE,activebackground=BLUE,
                         activeforeground=WHITE,font=('Segoe UI',-14,'bold'),relief='flat',cursor='hand2',pady=6)
    def open_tree():
        import item_tree
        form.pack_forget()
        header.pack_forget()
        def close_tree():
            view.destroy()
            header.pack(fill='x',pady=(0,6))
            form.pack(fill='x')
            reveal()
        view=item_tree.panel(w,target,close_tree,inv)
        view.pack(fill='x')
        reveal()
    button(form,'Item tree  物品图鉴   ›',open_tree).pack(fill='x',pady=(0,5))
    def icon(widget,i,large=False):
        if i is None:return
        key=(i,large)
        if key not in photos:
            portrait=i in HEROES or i==0
            size=((80,45) if portrait else (62,45)) if large else ((50,28) if portrait else (39,28))
            photos[key]=ImageTk.PhotoImage(thumbnail(i).resize(size,Image.Resampling.LANCZOS),master=w)
        widget.config(image=photos[key],compound='top' if large else 'left')
    heroes=button(form,'',lambda:grid(True))
    heroes.pack(fill='x',pady=3)
    label(form,'Search item or part   /   搜索古董或配件')
    tk.Entry(form,textvariable=search,font=('Segoe UI',-15),bg=INK,fg=WHITE,insertbackground=WHITE).pack(fill='x',ipady=4)
    picker=button(form,'',lambda:grid(False))
    picker.pack(fill='x',pady=6)
    tree=tk.Frame(form,bg=NAVY)
    tree.pack(fill='x')
    options=[]
    chooser=tk.Frame(w,bg=NAVY)
    visible={}
    # The dock owns the only scrollbar. Reuse it for both grids and the recipe.
    viewport=parent.master if isinstance(parent.master,tk.Canvas) else None
    def reveal(widget=None):
        if viewport is None:return
        def position():
            if not w.winfo_ismapped() or (widget and not widget.winfo_exists()):return
            viewport.configure(scrollregion=viewport.bbox('all'))
            offset=widget.winfo_y() if widget else 0
            viewport.yview_moveto(offset/max(1,parent.winfo_height()))
        w.after_idle(position)
    def back():
        visible.clear()
        for child in chooser.winfo_children():child.destroy()
        chooser.pack_forget()
        form.pack(fill='x')
        reveal()
    def grid(is_hero):
        nonlocal hero,target
        form.pack_forget()
        visible.clear()
        for child in chooser.winfo_children():child.destroy()
        chooser.pack(fill='x')
        values=[0,*HEROES] if is_hero else options
        selected=hero if is_hero else target
        def select(i):
            nonlocal hero,target
            back()
            if is_hero:
                hero=i
                filter_list()
            else:
                target=i
                draw()
        nav=tk.Frame(chooser,bg=NAVY)
        nav.pack(fill='x')
        button(nav,'‹ Back 返回',back).pack(side='left')
        label(nav,('Heroes 英雄' if is_hero else 'Antiques 古董')+f'   ·   {len(values)-int(is_hero)}   ↕',WHITE)
        cards=tk.Frame(chooser,bg=NAVY)
        cards.pack(fill='x',pady=5)
        for col in range(3):cards.columnconfigure(col,weight=1,uniform='tiles')
        for pos,i in enumerate(values):
            b=button(cards,name(i).replace(' / ','\n') if i else 'All heroes\n全部英雄',lambda n=i:select(n))
            b.config(wraplength=119,font=('Segoe UI',-12,'bold'),padx=1,pady=3,
                     bg=ORANGE if i==selected else '#172F56',fg=INK if i==selected else WHITE)
            b.grid(row=pos//3,column=pos%3,padx=2,pady=2,sticky='nsew')
            visible[i]=b
            icon(b,i,True)
        button(chooser,'‹ Back 返回',back).pack(fill='x')
        reveal(visible.get(selected))
    def refresh_icons():
        for i,widget in visible.items():icon(widget,i,True)
        icon(heroes,hero)
        icon(picker,target)
    def draw(*args):
        for child in tree.winfo_children():child.destroy()
        heroes.config(text='  '+(name(hero) if hero else 'All heroes / 全部英雄')+'   ›',image='')
        picker.config(text='  '+(name(target)+'   ›' if target else 'No matches / 暂无匹配'),image='',state='normal' if target else 'disabled')
        refresh_icons()
        if not target:return
        def toggle():
            expanded.symmetric_difference_update([target])
            draw()
        text=('▾  Details 详情' if target in expanded else '▸  Details 详情')+f"      {ITEMS[target]['cost']:,} G"
        button(tree,text,toggle).pack(fill='x',pady=(0,4))
        if target in expanded:label(tree,'\n'.join(EFFECTS[target]),WHITE)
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
                icon(b,j)
                b.pack(fill='x',padx=(depth*16,0))
                if j in ITEMS:part(j,key,depth+1)
        part(target,(target,),0)
        label(tree,'Eligible / 适用英雄')
        label(tree,'  •  '.join(name(i) for i in ITEMS[target]['heroes']) or 'All heroes / 全部英雄',WHITE)
    def filter_list(*args):
        query=search.get().strip().casefold()
        nonlocal target
        options[:]=results(hero,query)
        if target not in options:target=options[0] if options else None
        if query:
            for i,x in ITEMS.items():
                for n,r in enumerate(x['routes']):
                    if any(includes(j,query) for j in r):
                        routes[i]=n
                        break
        draw()
    search.trace_add('write',filter_list)
    filter_list()
    return w
