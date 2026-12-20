"""Browse immediate item relationships in both directions, within the guide."""
from collections import Counter,defaultdict
from functools import lru_cache
import tkinter as tk
from PIL import Image,ImageTk
from inventory import ITEMS,UPGRADES,ART,EXTRA,NAMES,thumbnail,name
from theme import NAVY,WHITE,MUTED,BLUE,INK,ORANGE

import json,base64,io
from pathlib import Path
from inventory import thumbnail as basic_icon
LINKS=json.loads(Path(__file__).with_name('tree_links.json').read_text(encoding='utf8'))
MORE={int(k):v for k,v in LINKS['art'].items()}
NAMES={**NAMES,**{i:x[:2] for i,x in MORE.items()}}
def name(i):
    return ' / '.join(NAMES[i])
def thumbnail(i):
    if i not in MORE:return basic_icon(i)
    with Image.open(io.BytesIO(base64.b64decode(MORE[i][2]))) as im:return im.convert('RGB')
INDEX=sorted((set(ART)|set(EXTRA)|set(MORE))&NAMES.keys(),key=name)
ROUTES={i:[parts] for i,parts in UPGRADES.items()}
ROUTES.update({i:x['routes'] for i,x in ITEMS.items()})
# Event shop recipe seen in the Techies screenshot
ROUTES[252]=[[255,243,121]]
ROUTES.update({int(i):[parts] for i,parts in LINKS['routes'].items()})
SHOP={252:350,300:1750}
PARENTS=defaultdict(set)
for result,paths in ROUTES.items():
    for path in paths:
        for ingredient in path:PARENTS[ingredient].add(result)

def find(query):
    return [i for i in INDEX if query.strip().casefold() in name(i).casefold()]

def panel(parent,initial,close):
    host=tk.Frame(parent,bg=NAVY)
    history=[]
    focus=initial or 102
    route=0
    def clear():
        for child in host.winfo_children():child.destroy()
        canvas=parent.master.master
        if isinstance(canvas,tk.Canvas):canvas.yview_moveto(0)
    @lru_cache(160)
    def photo(i,big=False):
        return ImageTk.PhotoImage(thumbnail(i).resize((64,46) if big else (43,31),Image.Resampling.LANCZOS),master=host)
    host.bind('<Destroy>',lambda e:photo.cache_clear() if e.widget==host else None,add='+')
    def button(p,text,fn,i=None,big=False):
        return tk.Button(p,text=text,command=fn,relief='flat',cursor='hand2',
            bg=ORANGE if big else '#193360',fg=INK if big else WHITE,
            activebackground=BLUE,activeforeground=WHITE,bd=0,pady=4,padx=1,
            image=photo(i,big) if i else '',compound='left' if big else 'top',
            wraplength=255 if big else 124,font=('Segoe UI',-15 if big else -12,'bold'))
    def label(p,s):
        tk.Label(p,text=s,bg=NAVY,fg=MUTED,font=('Segoe UI',-13,'bold'),wraplength=398).pack(fill='x',pady=3)
    def bar():
        row=tk.Frame(host,bg=NAVY)
        row.pack(fill='x',pady=3)
        return row
    def visit(i):
        nonlocal focus,route
        if focus!=i:history.append((focus,route))
        route=next((n for n,parts in enumerate(ROUTES.get(i,[])) if focus in parts),0)
        focus=i
        draw()
    def back():
        nonlocal focus,route
        if not history:return close()
        focus,route=history.pop()
        draw()
    def grid(p,ids,columns=3):
        for j in range(columns):p.columnconfigure(j,weight=1,uniform='item')
        for pos,(i,n) in enumerate(Counter(ids).items()):
            text='\n'.join(NAMES[i])+(f' ×{n}' if n>1 else '')
            button(p,text,lambda k=i:visit(k),i).grid(row=pos//columns,column=pos%columns,padx=2,pady=2,sticky='nsew')
    def browse():
        clear()
        row=bar()
        button(row,'‹ Back 返回',draw).pack(side='left')
        q=tk.StringVar(master=host)
        e=tk.Entry(row,textvariable=q,font=('Segoe UI',-15))
        e.pack(side='left',fill='x',expand=True,padx=6)
        e.focus_set()
        label(host,'Search by name / 输入中英文名称搜索')
        tiles=bar()
        def refresh(*args):
            for b in tiles.winfo_children():b.destroy()
            matches=find(q.get())
            if matches:grid(tiles,matches)
            else:label(tiles,'No matches / 暂无匹配')
        q.trace_add('write',refresh)
        refresh()
    def branch(ids,above):
        if not ids:return label(host,'None listed / 暂无记录')
        ids=Counter(ids)
        cols=min(3,len(ids))
        p=bar()
        def lines():
            c=tk.Canvas(p,height=17,width=1,bg=NAVY,highlightthickness=0)
            c.pack(fill='x')
            def resize(e):
                c.delete('all')
                ends=[(2*j+1)*e.width/(2*cols) for j in range(cols)]
                mid=e.width/2
                for x in ends:
                    c.create_line(x,0 if above else 17,x,8,mid,8,mid,17 if above else 0,fill='#7296CD',width=2)
            c.bind('<Configure>',resize)
        if not above:lines()
        tiles=tk.Frame(p,bg=NAVY)
        tiles.pack(fill='x')
        grid(tiles,ids,cols)
        if above:lines()
    def cycle():
        nonlocal route
        route=(route+1)%len(ROUTES[focus])
        draw()
    def draw():
        clear()
        row=bar()
        button(row,'‹ Back 返回',back).pack(side='left')
        button(row,'All items 全部物品  ›',browse).pack(side='left',expand=True,fill='x',padx=4)
        button(row,'Antiques 古董',close).pack(side='right')
        paths=ROUTES.get(focus,[])
        if len(paths)>1:
            button(host,f'Components 配件  ·  Route 路线 {route+1}/{len(paths)}   ›',cycle).pack(fill='x')
        else:label(host,'Components / 合成配件')
        branch(paths[route] if paths else [],True)
        fee=ITEMS[focus]['fee'] if focus in ITEMS else SHOP.get(focus)
        note=f'\nScroll 卷轴 {fee:,} G' if fee else ''
        button(host,'  '+'\n'.join(NAMES[focus])+note,browse,focus,True).pack(fill='x',padx=26)
        branch(sorted(PARENTS[focus],key=name),False)
        label(host,'Upgrades / 可升级为')
        if focus in ITEMS:label(host,'Antique recipe / 古董配方')
        elif focus in SHOP:label(host,'Shop example · verify price / 商店示例，请核对价格')
        elif paths:label(host,'Standard recipe · check shop / 常规配方，以商店为准')
        else:label(host,'Only recorded links shown / 仅显示已收录的关系')
    draw()
    return host
