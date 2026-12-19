"""Embedded, searchable Antique recipes."""
import tkinter as tk
import json,threading,queue,urllib.request,io
from inventory import GUIDE
HEROES=dict(enumerate("arc_warden axe bex crystal_maiden dark_seer dawnbreaker dazzle gyrocopter hoodwink invoker keeper_of_the_light kez kunkka largo legion_commander lina marci mars mirana muerta oracle snapfire sniper spirit_breaker techies shredder troll_warlord ursa venomancer void_spirit windrunner".split(),10))
EFFECTS={int(k):v for k,v in json.JSONDecoder().raw_decode(GUIDE.read_text(encoding="utf8").split("const effects=",1)[1])[0].items()}
from PIL import Image,ImageTk
from inventory import ITEMS,ART,name
from theme import NAVY,WHITE,MUTED,BLUE,INK,ORANGE
import os
from pathlib import Path

def asset(i):
    return 'hero_'+HEROES[i] if i in HEROES else ART[i]

def load_icons(cache,stop,loaded):
    from concurrent.futures import ThreadPoolExecutor
    import tempfile
    def fetch_one(i):
        path=cache/(asset(i)+'.png')
        if stop.is_set() or path.exists():return
        leaf=('heroes/'+HEROES[i] if i in HEROES else 'items/'+ART[i])+'.png'
        urls=['https://'+host+'/apps/dota2/images/dota_react/'+leaf for host in ('cdn.cloudflare.steamstatic.com','cdn.steamstatic.com')]
        if i==111:urls.insert(0,'https://dotacounterpick.com/midway/'+leaf)
        for url in urls:
            if stop.is_set():return
            try:
                with urllib.request.urlopen(url,timeout=6) as f:data=f.read(512000)
                with Image.open(io.BytesIO(data)) as pic:
                    if pic.format!='PNG' or max(pic.size)>512:continue
                    pic.load()
                cache.mkdir(parents=True,exist_ok=True)
                with tempfile.NamedTemporaryFile(dir=cache,delete=False) as tmp:tmp.write(data)
                try:os.replace(tmp.name,path)
                finally:Path(tmp.name).unlink(missing_ok=True)
                loaded.put(i)
                return
            except Exception:continue
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(fetch_one,dict.fromkeys([*list(ITEMS)[:9],*list(HEROES)[:9],*ITEMS,*HEROES,*ART])))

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
    cache=Path(os.getenv('LOCALAPPDATA',str(Path.home())))/'SHUFFLE-Traker'/'icons'
    photos={}
    search=tk.StringVar(master=w)
    form=tk.Frame(w,bg=NAVY)
    form.pack(fill='x')
    def button(parent,title,command):
        return tk.Button(parent,text=title,command=command,bg='#172F56',fg=WHITE,activebackground=BLUE,
                         activeforeground=WHITE,font=('Segoe UI',-14,'bold'),relief='flat',cursor='hand2',pady=6)
    def icon(widget,i,large=False):
        if not i:return
        key=(i,large)
        if key not in photos:
            try:
                with Image.open(cache/(asset(i)+'.png')) as pic:
                    size=((80,45) if i in HEROES else (62,45)) if large else ((50,28) if i in HEROES else (39,28))
                    photos[key]=ImageTk.PhotoImage(pic.resize(size,Image.Resampling.LANCZOS),master=w)
            except OSError:return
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
    def back():
        visible.clear()
        for child in chooser.winfo_children():child.destroy()
        chooser.pack_forget()
        form.pack(fill='x')
    def grid(is_hero,page=None):
        nonlocal hero,target
        form.pack_forget()
        visible.clear()
        for child in chooser.winfo_children():child.destroy()
        chooser.pack(fill='x')
        values=[0,*HEROES] if is_hero else options
        selected=hero if is_hero else target
        if page is None:page=values.index(selected)//9 if selected in values else 0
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
        last=(len(values)-1)//9
        nxt=button(nav,'Next 下页',lambda:grid(is_hero,page+1))
        prev=button(nav,'Prev 上页',lambda:grid(is_hero,page-1))
        if page>=last:nxt.config(state='disabled')
        if not page:prev.config(state='disabled')
        nxt.pack(side='right')
        prev.pack(side='right',padx=4)
        label(nav,f'{page+1} / {last+1}',WHITE)
        cards=tk.Frame(chooser,bg=NAVY)
        cards.pack(fill='x',pady=5)
        for col in range(3):cards.columnconfigure(col,weight=1,uniform='tiles')
        for pos,i in enumerate(values[page*9:page*9+9]):
            b=button(cards,name(i).replace(' / ','\n') if i else 'All heroes\n全部英雄',lambda n=i:select(n))
            b.config(wraplength=119,font=('Segoe UI',-12,'bold'),padx=1,pady=3,
                     bg=ORANGE if i==selected else '#172F56',fg=INK if i==selected else WHITE)
            b.grid(row=pos//3,column=pos%3,padx=2,pady=2,sticky='nsew')
            visible[i]=b
            icon(b,i,True)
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
    stop=threading.Event()
    w.bind('<Destroy>',lambda e:stop.set() if e.widget==w else None,add='+')
    if fetch:
        loaded=queue.Queue()
        worker=threading.Thread(target=load_icons,args=(cache,stop,loaded),daemon=True)
        worker.start()
        def check():
            if stop.is_set():return
            if not loaded.empty():
                while not loaded.empty():loaded.get_nowait()
                refresh_icons()
                if not worker.is_alive():draw()
            if worker.is_alive() or not loaded.empty():w.after(400,check)
        w.after(400,check)
    return w
