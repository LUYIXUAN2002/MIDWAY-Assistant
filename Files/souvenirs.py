"""Per-hero DotaTrack snapshot. Each row stores the identifier, held win %,
games held, flex flag, no-door flag, win % when picked, offers, take %.
Offer counts are not sample sizes for the picked win rate.
"""
from collections import Counter
import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk
from inventory import name,thumbnail
from functools import lru_cache
from PIL import Image,ImageTk
import base64,io

@lru_cache(1)
def artwork():
    return json.loads(Path(__file__).with_name('souvenir_icons.json').read_text(encoding='ascii'))

def picture(i):
    with Image.open(io.BytesIO(base64.b64decode(artwork()[str(i)]))) as im:
        return im.convert('RGB')

from theme import BLUE,WHITE,NAVY,INK,MUTED,ORANGE

DATA=json.loads(Path(__file__).with_name('souvenirs.json').read_text(encoding='utf8'))
POOLS={int(k):v['rows'] for k,v in DATA['heroes'].items()}
FREQ=Counter(r[0] for rows in POOLS.values() for r in rows)
def title(i):
    return ' / '.join(DATA['names'][str(i)])
def rank(hero,metric=0,scope=0,ids=None,query=''):
    rows=[]
    for r in POOLS.get(hero,[]):
        i,rate,n,flex,no_door,pick,offers,take=r
        if ids is not None and i not in ids:continue
        if not (True,not flex,flex,FREQ[i]==1,not no_door)[scope]:continue
        if query.strip().casefold() not in title(i).casefold():continue
        rows.append(r)
    def key(r):
        rate=r[5] if metric else r[1]
        return (rate is None,-(rate or 0),-r[2],title(r[0]))
    return sorted(rows,key=key)

def panel(parent,get_hero):
    host=tk.Frame(parent,bg=NAVY)
    w=tk.Frame(host,bg=NAVY,padx=9,pady=6)
    w.pack(fill='x')
    viewport=parent.master if isinstance(parent.master,tk.Canvas) else None
    def scroll_top():
        if viewport is not None:viewport.yview_moveto(0)
    @lru_cache(80)
    def photo(i,portrait=False):
        im=thumbnail(i) if portrait else picture(i)
        size=(80,45) if portrait else (38,38)
        return ImageTk.PhotoImage(im.resize(size,Image.Resampling.LANCZOS),master=host)
    host.bind('<Destroy>',lambda e:photo.cache_clear() if e.widget==host else None,add='+')
    def text(parent,s,color=MUTED,bold=False):
        label=tk.Label(parent,text=s,fg=color,bg=parent.cget('bg'),anchor='w',justify='left',
                       font=('Segoe UI',-13,'bold' if bold else 'normal'),wraplength=405)
        label.pack(fill='x',pady=2)
        return label
    def row():
        f=tk.Frame(w,bg=NAVY)
        f.pack(fill='x',pady=3)
        return f
    def button(parent,s,cb):
        b=tk.Button(parent,text=s,command=cb,relief='flat',bg=BLUE,fg=WHITE,
                    cursor='hand2',font=('Segoe UI',-13,'bold'))
        b.pack(side='left',expand=True,fill='x',padx=2)
        return b
    def combo(parent,values,width):
        cb=ttk.Combobox(parent,values=values,width=width,state='readonly',font=('Segoe UI',-13))
        cb.current(0)
        cb.pack(side='left',fill='x',expand=True,padx=1)
        return cb
    text(w,'Souvenir win rates  /  纪念品胜率',WHITE,True)
    manual=0
    host.manual=0
    host.owned=()
    host.detected=0
    hint=tk.Label(w,bg=INK,fg='#80F1BB',wraplength=396,justify='left',font=('Segoe UI',-14,'bold'),pady=6)
    def show_offer(h,ids,found=()):
        import choice
        if (ids or found) and h==current:
            msg=choice.report(h,ids,found)
            if found and hint.cget('text')!=msg and w.winfo_ismapped():scroll_top()
            hint.config(text=msg)
            if not hint.winfo_manager():
                hint.pack(fill='x',before=filters)
                scroll_top()
        else:hint.pack_forget()
    host.show_offer=show_offer
    def detected(h,ids,found=()):
        host.detected=h
        changed=host.owned!=ids
        host.owned=ids
        if not manual and (get_hero() or h)!=current:draw()
        elif changed and comparing:draw()
        show_offer(h,ids,found)
    host.detect=detected
    def choose():
        w.pack_forget()
        grid=tk.Frame(host,bg=NAVY,padx=9,pady=6)
        grid.pack(fill='x')
        def select(i):
            nonlocal manual
            grid.destroy()
            w.pack(fill='x')
            manual=host.manual=i
            host.owned=()
            hint.pack_forget()
            draw()
            scroll_top()
        def back():select(manual)
        nav=tk.Frame(grid,bg=NAVY)
        nav.pack(fill='x')
        button(nav,'‹ Back 返回',back)
        text(nav,'  Heroes 英雄   ·   31    ↕',WHITE,True)
        tiles=tk.Frame(grid,bg=NAVY)
        tiles.pack(fill='x',pady=5)
        for col in range(3):tiles.columnconfigure(col,weight=1,uniform='heroes')
        for pos,i in enumerate([0,*POOLS]):
            active=manual==i
            b=tk.Button(tiles,text=name(i).replace(' / ','\n') if i else 'Auto\n自动识别',
                        image=photo(i,True),compound='top',wraplength=119,padx=1,pady=3,
                        font=('Segoe UI',-12,'bold'),bg=ORANGE if active else '#172F56',
                        fg=INK if active else WHITE,relief='flat',cursor='hand2',command=lambda n=i:select(n))
            b.grid(row=pos//3,column=pos%3,sticky='nsew',padx=2,pady=2)
        tk.Button(grid,text='‹ Back 返回',command=back,bg=BLUE,fg=WHITE,relief='flat').pack(fill='x')
        scroll_top()
    hero=button(row(),'',choose)
    hero.config(compound='left',anchor='w',padx=6,wraplength=300)
    filters=row()
    metric=combo(filters,['Held win % / 持有胜率','Picked win % / 选取胜率'],21)
    metric.current(1)
    scope=combo(filters,['Full pool / 全部','Core / 常规','Flex / 弹性','Exclusive / 专属','Door only / 仅门奖'],19)
    info=text(w,'')
    search=row()
    tk.Label(search,text='Search 搜索',bg=NAVY,fg=MUTED).pack(side='left')
    query=tk.StringVar(master=w)
    search_box=tk.Entry(search,textvariable=query,width=17,bg=INK,fg=WHITE,insertbackground=WHITE)
    search_box.pack(side='left',expand=True,fill='x',padx=4)
    selected=set()
    comparing=False
    current=0
    def reset():
        nonlocal comparing
        comparing=False
        scroll_top()
        selected.clear()
        scope.current(0)
        query.set('')
        draw()
    def compare():
        nonlocal comparing
        comparing=not comparing
        scroll_top()
        query.set('')
        draw()
    compare_btn=button(search,'Compare 对比',compare)
    button(search,'Clear 清空',reset)
    top=text(w,'', '#8FEFC9',True)
    rows=tk.Frame(w,bg=NAVY)
    rows.pack(fill='x')
    bottom=row()
    lower=button(bottom,'Compare 对比',compare)
    button(bottom,'↑ Top 顶部',scroll_top)
    detail=text(w,'')
    text(w,'DotaTrack  •  2026-12-19  •  Historical / 历史数据')
    def mark(i):
        if i in selected:selected.remove(i)
        else:selected.add(i)
        draw()
    def draw(*args):
        nonlocal current
        h=manual or get_hero() or host.detected
        hero.config(image=photo(h or 0,True),text='   '+(name(h) if manual else
                    ('Auto 自动 · '+name(h) if h else 'Auto 自动识别'))+'   ›')
        if h!=current:
            current=h
            reset()
            return
        m=metric.current()
        if args:scroll_top()
        allrows=rank(h,m,0 if comparing else scope.current(),selected if comparing else None)
        filtered=[r for r in allrows if query.get().strip().casefold() in title(r[0]).casefold()]
        info.config(text=(name(h)+'   •   '+str(len(POOLS[h]))+' in pool / 池内') if h else 'Reading hero name · click portrait to choose / 识别英雄中，可点击头像选择')
        compare_btn.config(text='Back 返回' if comparing else f'Compare 对比 ({len(selected)})',
                           state='normal' if comparing or selected else 'disabled')
        scope.config(state='disabled' if comparing else 'readonly')
        search_box.config(state='disabled' if comparing else 'normal')
        lower.config(text=compare_btn.cget('text'),state=compare_btn.cget('state'))
        key=5 if m else 1
        if not h:headline='Choose a hero / 请选择英雄'
        elif not filtered:headline='No matches / 无匹配'
        elif filtered[0][key] is None:headline='No recorded rate / 暂无胜率'
        else:
            best=filtered[0][key]
            tied=sum(r[key]==best for r in filtered)
            headline=('Tied / 并列' if tied>1 else 'Highest / 最高')+f'  {best:.1f}%  '+title(filtered[0][0])
            if comparing and any(r[key] is None for r in filtered):headline+=' *'
        if comparing and m and filtered:
            import choice
            candidates=selected.difference(host.owned)
            headline=choice.advice(h,candidates) if candidates else 'Already owned / 已持有'
        top.config(text=headline)
        for child in rows.winfo_children():child.destroy()
        for r in filtered:
            i,rate,n,flex,no_door,pick,offers,take=r
            card=tk.Frame(rows,bg=BLUE if i in selected else INK)
            card.pack(fill='x',pady=2)
            val='—' if r[key] is None else f'{r[key]:.1f}%'
            label=('✓ ' if i in selected else '+ ')+title(i)+'   '+val
            tk.Button(card,text=label,image=photo(i),compound='left',anchor='w',wraplength=341,justify='left',bg=card.cget('bg'),
                      fg=WHITE,font=('Segoe UI',-13,'bold'),relief='flat',cursor='hand2',
                      command=lambda k=i:mark(k)).pack(fill='x')
            tags=['Flex 弹性' if flex else 'Core 常规']
            if FREQ[i]==1:tags.append('Exclusive 专属')
            if no_door:tags.append('No door 非门奖')
            if m:sample=f'{offers:,} offers 次提供 · {take:g}% taken 选取' if offers else 'No data 暂无数据'
            else:sample=f'{n:,} games 局'+(' ⚠ small 样本少' if n<100 else '')
            text(card,'   '+sample+'  ·  '+' / '.join(tags))
        detail.config(text=('Offered count ≠ picks. 提供次数不等于选取次数。— No rate 暂无胜率' if m else
                    'Wins in games holding it. 持有该物品时的对局胜率。')+
                    (' * Missing rates excluded. 缺失数据不排名。' if comparing else
                    ' Tap choices, then Compare. 点选候选项后对比。'))
    for cb in (metric,scope):cb.bind('<<ComboboxSelected>>',draw)
    query.trace_add('write',draw)
    def sync():
        if not manual and w.winfo_ismapped() and (get_hero() or host.detected)!=current:draw()
        w.after(750,sync)
    draw()
    w.after(750,sync)
    return host
