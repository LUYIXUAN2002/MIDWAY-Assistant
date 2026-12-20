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

PRICES={int(i):n or None for i,n in json.loads(Path(__file__).with_name('prices.json').read_text()).items()}

def fee(i,parts):
    if i in ITEMS:return ITEMS[i]['fee']
    if i in SHOP:return SHOP[i]
    return PRICES[i]-sum(PRICES[j] for j in parts)

def breakdown(target,route,bag):
    """Expand subrecipes only when doing so uses more of this bag."""
    from itertools import product
    def variants(i):
        yield (i,),0
        for path in ROUTES.get(i,[]):
            for option in expand(i,path):yield option
    def expand(i,path):
        for group in product(*(variants(j) for j in path)):
            yield sum((pair[0] for pair in group),()),fee(i,path)+sum(pair[1] for pair in group)
    paths=ROUTES.get(target)
    choices=expand(target,paths[route]) if paths else [((target,),0)]
    best=None
    for parts,scroll in choices:
        missing=Counter(parts)-bag
        cost=None if any(PRICES[i] is None for i in missing) else scroll+sum(PRICES[i]*n for i,n in missing.items())
        key=(cost if cost is not None else float('inf'),sum(missing.values()),-sum((bag&Counter(parts)).values()))
        if best is None or key<best[0]:best=key,missing,scroll,cost
    return best[1:]

def pick_route(target,source,bag):
    options=[n for n,path in enumerate(ROUTES.get(target,())) if source in path]
    if not options:return 0
    def score(n):
        missing,scroll,cost=breakdown(target,n,bag)
        return (cost if cost is not None else float('inf'),sum(missing.values()),-sum((Counter(ROUTES[target][n])&bag).values()))
    return min(options,key=score)

def bill(target,route,bag,gold):
    if bag[target]:return '✓ Owned 已持有'
    missing,scroll,cost=breakdown(target,route,bag)
    parts=' + '.join(name(i)+(f' ×{n}' if n>1 else '') for i,n in missing.items())
    lines=['Need 尚缺  '+parts if parts else '✓ Parts ready 配件齐全']
    if cost is None:return lines[0]+'\nCheck shop price 请核对商店价格'
    lines.append(f'Est. cost 预计花费 {cost:,} G'+(f' · incl. scrolls 含卷轴 {scroll:,} G' if scroll else ''))
    if gold is None:lines.append('Gold unread · check shop / 金币未识别，请核对')
    else:lines.append(f'Gold 金币 {gold:,}  ·  '+(f'Short 还差 {cost-gold:,} G' if cost>gold else f'Enough 足够 · Left 剩余 {gold-cost:,} G'))
    return '\n'.join(lines)


def panel(parent,initial,close,inv=None,from_bag=False):
    host=tk.Frame(parent,bg=NAVY)
    history=[]
    bag=Counter()
    gold=None
    current_offers=()
    def cost_label():
        import live_shop as shop
        live=shop.quote(current_offers,focus)
        if live is None:return bill(focus,route,bag,gold)
        return 'Shop 商店 · '+shop.payment(live,gold)
    browsing=False
    quote=None
    def sync():
        nonlocal bag,gold,current_offers
        if inv is None:return
        current=Counter(i for i in inv.bag if i)
        changed=bag!=current or current_offers!=inv.shop
        current_offers=inv.shop
        bag,gold=current,inv.gold
        if not browsing:
            if changed:draw()
            elif quote is not None:quote.config(text=cost_label())
        host.after(350,sync)
    focus=initial or 102
    route=0
    def clear():
        nonlocal quote
        quote=None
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
        route=pick_route(i,focus,bag)
        focus=i
        draw()
    def back():
        nonlocal focus,route
        if not history:return close()
        focus,route=history.pop()
        draw()
    def grid(p,ids,columns=3,above=None):
        for j in range(columns):p.columnconfigure(j,weight=1,uniform='item')
        for pos,(i,n) in enumerate(Counter(ids).items()):
            text='\n'.join(NAMES[i])+(f' ×{n}' if n>1 else '')
            color='#193360'
            if inv is not None:
                if bag[i]>=n:
                    color='#116244'
                    text+='\n✓ Owned 已有'
                elif above and not bag[focus]:
                    color='#643C1F'
                    text+=f'\n{bag[i]}/{n} · Need 缺 {n-bag[i]}'
                elif above is False:
                    idx=pick_route(i,focus,bag)
                    missing,_,cost=breakdown(i,idx,bag)
                    color='#114D68' if not missing else '#193360'
                    import live_shop as shop
                    live=shop.quote(current_offers,i)
                    if live is not None:text+=f'\nShop 商店 {live:,} G'
                    elif cost is not None:text+=f'\n≈ {cost:,} G'
            tile=button(p,text,lambda k=i:visit(k),i)
            tile.config(bg=color)
            tile.grid(row=pos//columns,column=pos%columns,padx=2,pady=2,sticky='nsew')
    def browse():
        nonlocal browsing
        browsing=True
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
        grid(tiles,ids,cols,above)
        if above:lines()
    def cycle():
        nonlocal route
        route=(route+1)%len(ROUTES[focus])
        draw()
    def draw():
        nonlocal browsing,quote
        browsing=False
        clear()
        row=bar()
        button(row,'‹ Back 返回',back).pack(side='left')
        button(row,'All items 全部物品  ›',browse).pack(side='left',expand=True,fill='x',padx=4)
        button(row,'Bag 背包' if from_bag else 'Antiques 古董',close).pack(side='right')
        paths=ROUTES.get(focus,[])
        if len(paths)>1:
            button(host,f'Components 配件  ·  Route 路线 {route+1}/{len(paths)}   ›',cycle).pack(fill='x')
        else:label(host,'Components / 合成配件')
        branch(paths[route] if paths else [],True)
        fee=ITEMS[focus]['fee'] if focus in ITEMS else SHOP.get(focus)
        note=f'\nScroll 卷轴 {fee:,} G' if fee else ''
        button(host,'  '+'\n'.join(NAMES[focus])+note,browse,focus,True).pack(fill='x',padx=26)
        if inv is not None:
            quote=tk.Label(host,bg=INK,fg='#FFDB8C',font=('Segoe UI',-14,'bold'),wraplength=394,pady=5,
                           text=cost_label())
            quote.pack(fill='x',pady=3)
        label(host,'Upgrades / 可升级为')
        branch(sorted(PARENTS[focus],key=name),False)
        if inv is not None and focus in ITEMS and ITEMS[focus]['heroes'] and inv.selected_hero and inv.selected_hero not in ITEMS[focus]['heroes']:
            label(host,'Unavailable for this hero / 当前英雄不可合成')
        if inv is not None:label(host,'Estimated base prices · verify shop / 估算原价，请核对商店')
        if focus in ITEMS:label(host,'Antique recipe / 古董配方')
        elif focus in SHOP:label(host,'Shop example · verify price / 商店示例，请核对价格')
        elif paths:label(host,'Standard recipe · check shop / 常规配方，以商店为准')
        else:label(host,'Only recorded links shown / 仅显示已收录的关系')
    if inv is not None:
        bag=Counter(i for i in inv.bag if i)
        gold=inv.gold
        current_offers=inv.shop
    draw()
    sync()
    return host
