"""Read the six main HUD slots and compare them with the offline recipe guide."""
from collections import Counter
from itertools import product
from functools import lru_cache
from pathlib import Path
import json, io, os, queue, threading
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

GUIDE=Path(__file__).resolve().parent.parent/'Antiques.html'
def read_data():
    text=GUIDE.read_text(encoding='utf8').split('const {items,names}=',1)[1]
    return json.JSONDecoder().raw_decode(text)[0]
data=read_data()
NAMES={int(k):v for k,v in data['names'].items()}
ITEMS={x['id']:x for x in data['items']}
ICONS={"42":"vambrace","43":"reaver","45":"mystic_staff","46":"eagle","48":"consecrated_wraps","49":"pipe","50":"buckler","52":"enchanted_quiver","53":"dragon_lance","55":"necronomicon_3","56":"dagon_5","58":"pelt_of_the_old_wolf","59":"hyperstone","60":"talisman_of_evasion","62":"boots","63":"force_staff","64":"aether_lens","66":"ring_of_health","67":"ogre_axe","69":"chasm_stone","70":"mithril_hammer","72":"phylactery","73":"lesser_crit","75":"sange","76":"vanguard","77":"wind_lace","79":"vampire_fangs","81":"broom_handle","82":"broadsword","83":"relic","85":"falcon_blade","86":"mage_slayer","88":"phase_boots","89":"mask_of_madness","91":"quickening_charm","92":"ultimate_orb","94":"keen_optic","96":"fairys_trinket","98":"power_treads","100":"solar_crest","101":"glimmer_cape","103":"kaya","104":"yasha","105":"kaya_and_sange","106":"sange_and_yasha","107":"yasha_and_kaya","108":"bracer","109":"null_talisman","110":"wraith_band","112":"radiance","113":"crimson_guard","115":"demon_edge","118":"desolator","119":"helm_of_iron_will","120":"staff_of_wizardry","121":"fluffy_hat","122":"mantle","123":"sobi_mask","124":"ring_of_protection","125":"pers"}
ICONS={int(k):v for k,v in ICONS.items()}
# The display catalog includes finished items. Only ingredients participate in recognition.
ART={int(k):v for k,v in json.JSONDecoder().raw_decode(
    GUIDE.read_text(encoding='utf8').split('const icons=',1)[1])[0].items()}
@lru_cache(None)
def thumbnails():
    return json.JSONDecoder().raw_decode(GUIDE.read_text(encoding='utf8').split('const thumbnails=',1)[1])[0]

def thumbnail(i):
    import base64
    with Image.open(io.BytesIO(base64.b64decode(EXTRA[i][3] if i in EXTRA else thumbnails()[str(i)]))) as im:
        return im.convert('RGB')

BAG=json.loads(Path(__file__).with_name('bag_parts.json').read_text(encoding='utf8'))
EXTRA={int(i):x for i,x in BAG['extra'].items()}
UPGRADES={int(i):x for i,x in BAG['routes'].items()}
NAMES.update({i:x[1:3] for i,x in EXTRA.items()})
SCAN={**ICONS,**{i:x[0] for i,x in EXTRA.items()}}

def name(i):
    return ' / '.join(NAMES[i])

@lru_cache(None)
def options(i):
    # A component can be owned whole or built from its own ingredients.
    if i not in ITEMS:return [((i,),0)]
    x=ITEMS[i]
    result=[((i,),0)]
    for route in x['routes']:
        for choice in product(*(options(p) for p in route)):
            result.append((sum((p for p,f in choice),()),x['fee']+sum(f for p,f in choice)))
    return result

def plans(slots,hero=0):
    have=Counter(i for i in slots if i)
    rows=[]
    for i,x in ITEMS.items():
        if hero and x['heroes'] and hero not in x['heroes']:continue
        best=None
        for parts,fee in options(i)[1:]:
            need=Counter(parts)
            used=sum((need & have).values())
            if not used:continue
            missing=tuple((need-have).elements())
            score=(len(missing),-used,fee)
            if best is None or score<best[0]:best=(score,i,missing,fee,tuple((need & have).elements()))
        if best:rows.append(best)
    return sorted(rows)

def next_steps(slots,hero=0):
    # Standard shop components are leads only. Event prices and scrolls can differ.
    have=Counter(i for i in slots if i)
    steps=[]
    for upgrade,parts in UPGRADES.items():
        if have[upgrade]:continue
        need=Counter(parts)
        used=need & have
        if not used:continue
        targets=[row[1] for row in plans([upgrade],hero)]
        if not targets:continue
        missing=tuple((need-have).elements())
        steps.append((len(missing),-sum(used.values()),upgrade,targets[0],missing))
    return sorted(steps)

def summary(slots,hero,matches,steps):
    if matches:
        complete=sum(not row[2] for row in matches)
        return f'{complete} complete 配件齐全 · {len(matches)-complete} partial 尚缺配件'
    if steps:return 'Possible upgrades below / 下方可查看升级方向'
    if not any(slots):return 'No matches yet. Click a slot to correct it. / 暂未识别，请点击格子修正'
    if hero and (plans(slots) or next_steps(slots)):
        return 'No route for this hero. Check hero above. / 当前英雄无匹配，请核对英雄'
    return 'No Antique uses these matches. Check unrecognized slots. / 暂无合成，请核对未识别格子'

def suggest(slots,hero=0):
    return [x[:4] for x in plans(slots,hero)]

def describe(ids):
    return ' + '.join(name(i)+(f' ×{n}' if n>1 else '') for i,n in Counter(ids).items())

def region(game,replay=False):
    h=game['height']
    x,y,width,height=(132,1003,219,108) if replay else (168,1004,211,104)
    return dict(left=round(game['left']+game['width']/2+x*h/1152),
                top=game['top']+round(y*h/1152),width=round(width*h/1152),height=round(height*h/1152))

def capture_area(game):
    a,b=region(game),region(game,True)
    return dict(left=b['left'],top=b['top'],width=a['left']+a['width']-b['left']+round(40*game['height']/1152),height=b['height'])

def aligned(frame,game):
    # Dividers run the full height of the two inventory rows. Their luminance
    # varies less than pixels running through the centre of an item or ability.
    area=capture_area(game)
    # Normalize once. HUD position varies with the hero's ability bar.
    cols=np.asarray(frame.convert('L').resize((287,108)),float)[5:-5].std(axis=0)
    smooth=np.convolve(cols,[1/3]*3,mode='same')
    score=smooth[70:147]+smooth[140:217]
    x=int(score.argmin())
    observer=smooth[73]+smooth[146]
    if observer+3<score[x] or (x<9 and observer<=score[x]+1):
        rect=region(game,True)
    else:
        # Keep a stable anchor when several adjacent columns are equally dark.
        if score[36]<=score[x]+3 or score[x]>60:x=36
        elif score[23]<=score[x]+3:x=23
        elif score[69]<=score[x]+3:x=69
        rect=region(game)
        rect['left']-=round((36-x)*game['height']/1152)
    dx,dy=rect['left']-area['left'],rect['top']-area['top']
    return frame.crop((dx,dy,dx+rect['width'],dy+rect['height'])),rect

def tiles(frame):
    w,h=frame.size
    return [frame.crop((round(c*w/3),round(r*h/2),round((c+1)*w/3),round((r+1)*h/2)))
            for r in range(2) for c in range(3)]

MASK=np.ones((10,14),dtype=bool)
MASK[:3,:5]=MASK[-3:,:4]=MASK[-3:,-6:]=False

def descriptor(im):
    a=np.asarray(im.convert('RGB').resize((16,12),Image.Resampling.BILINEAR),dtype=np.float32)[1:-1,1:-1]
    # Exclude HUD hotkeys, charges and mana costs in the corners.
    a=a[MASK]
    a=a-a.mean()
    return a.ravel()/max(1.,np.linalg.norm(a))

def variants(im):
    w,h=im.size
    for inset in (0,.055,.105):
        for dx,dy in [(0,0),(-.04,0),(.04,0),(0,-.05),(0,.05)]:
            pic=im.resize((64,48),Image.Resampling.BILINEAR)
            canvas=Image.new('RGB',(72,56),(24,24,24))
            canvas.paste(pic,(4+round(dx*64),4+round(dy*48)))
            yield descriptor(canvas.crop((4-inset*40,4-inset*34,68+inset*40,52+inset*34)))

BOOT_HASH=0x4e6c85f2a4159ea413e6685403e01de69efde97e87ed831060
def boot_signature(pic):
    # Compact comparison of the brown boot silhouette from the live HUD sample.
    a=np.asarray(pic.convert('L').resize((12,9)),dtype=int)
    bits=np.concatenate([(a[:,1:]>a[:,:-1]).ravel(),(a[1:]>a[:-1]).ravel()])
    return int.from_bytes(np.packbits(bits).tobytes(),'big')

class Matcher:
    def __init__(self,images):
        self.images=images.copy()
        self.ids=list(images)
        self.bank=np.array([list(variants(pic)) for pic in images.values()])
    def match(self,pic):
        a=np.asarray(pic.convert('RGB'),dtype=float)
        if a[:,:,0].mean()>a[:,:,2].mean()+12 and (boot_signature(pic)^BOOT_HASH).bit_count()<=24:
            return 62
        if not self.ids:return 0
        if a.mean(axis=2).std()<12:return 0
        scores=np.einsum('ijk,k->ij',self.bank,descriptor(pic)).max(axis=1)
        order=scores.argsort()
        if scores[order[-1]]<.82 or (len(order)>1 and scores[order[-1]]-scores[order[-2]]<.08):return 0
        return self.ids[order[-1]]

def load_bank(out,stop):
    cache=Path(os.getenv('LOCALAPPDATA',str(Path.home())))/'SHUFFLE-Traker'/'icons'
    def fetch(pair):
        i,key=pair
        if stop.is_set():return None
        # Keep existing full-resolution scanner references, even when offline.
        try:
            with Image.open(cache/(key+'.png')) as im:
                if im.format=='PNG' and max(im.size)<=512:return i,im.convert('RGB')
        except (OSError,ValueError,SyntaxError):pass
        return i,thumbnail(i)
    try:
        with ThreadPoolExecutor(max_workers=6) as pool:
            images=dict(x for x in pool.map(fetch,SCAN.items()) if x)
            if stop.is_set():return
            bank=Matcher(images)
            out.put(bank)
            # Don't delay the scanner while downloading the remaining display art.
            extra={i:k for i,k in ART.items() if i not in ICONS}
            out.put(dict(x for x in pool.map(fetch,extra.items()) if x))
    except Exception:
        if 'bank' not in locals():out.put(Matcher({}))

class Stable:
    def __init__(self):
        self.previous=None
        self.slots=[0]*6
    def update(self,seen):
        if self.previous is not None:
            for j,i in enumerate(seen):
                if i==self.previous[j]:self.slots[j]=i
        self.previous=list(seen)
        return self.slots.copy()

class AutoWatch:
    """Poll a small bottom HUD crop. Commit a complete board only after two equal reads."""
    def __init__(self):
        self.slots=[0]*6
        self.last=None
        self.previous=None
        self.location=None
        self.idle=0
    def read(self,frame,location,bank):
        if self.location and isinstance(location,dict) and 'width' in location and all(
                location[k]==self.location[k] for k in ('width','height','top')) and abs(
                location['left']-self.location['left'])<=max(2,location['width']//65):
            location=self.location
        if location!=self.location:
            self.__init__()
            self.location=location.copy()
        stamp=np.asarray(frame.resize((48,24)),dtype=np.int16)
        changed=self.last is None or np.max(abs(stamp-self.last))>=12
        self.idle+=1
        if changed or self.idle>=8 or self.previous!=self.slots:
            self.last=stamp
            self.idle=0
            ids=[bank.match(t) for t in tiles(frame)]
            if self.previous is not None:
                for j,i in enumerate(ids):
                    if i==self.previous[j]:self.slots[j]=i
            self.previous=ids
        return self.slots.copy()

def panel(root,game,open_tree=None):
    import balance,time,gate
    import live_shop as shop
    import tkinter as tk
    from tkinter import ttk
    import mss,hero_reader
    from PIL import ImageTk
    from theme import BLUE,NAVY,WHITE,ORANGE,MUTED,INK
    w=tk.Frame(root,bg=NAVY,padx=5,pady=4)
    def line(text,color=MUTED):
        lab=tk.Label(w,text=text,font=('Segoe UI',-13),bg=NAVY,fg=color,justify='left',anchor='w',wraplength=398)
        lab.pack(fill='x',pady=2)
        return lab
    def btn(parent,text,fn,bg=BLUE):
        b=tk.Button(parent,text=text,command=fn,font=('Segoe UI',-13,'bold'),relief='flat',
                    cursor='hand2',bg=bg,fg=WHITE if bg!=ORANGE else INK,pady=4)
        b.pack(side='left',expand=True,fill='both',padx=2)
        return b
    def row():
        f=tk.Frame(w,bg=NAVY)
        f.pack(fill='x',pady=3)
        return f
    w.inventory_panel=True
    w.bag=(0,)*6
    w.gold=None
    pending_gold=None
    w.shop=()
    market=shop.Watch()
    exits=gate.Watch()
    next_read=0
    previous_report=None
    w.notice=""
    gate_label=line('',WHITE)
    gate_label.pack_forget()
    market_view=tk.Frame(w,bg=NAVY)
    def render_shop(offers):
        nonlocal previous_report
        w.shop=offers
        key=(offers,w.bag,w.selected_hero,w.gold)
        if key==previous_report:return
        previous_report=key
        for c in market_view.winfo_children():c.destroy()
        if not offers:
            market_view.pack_forget()
            return
        if not market_view.winfo_manager():
            market_view.pack(fill='x',before=hero)
            if w.winfo_ismapped():root.master.yview_moveto(0)
        wallet=f'{w.gold:,} G' if w.gold is not None else '—'
        tk.Label(market_view,text=f'Shop 商店 · {wallet}    ◆ Linked 可搭配',bg=BLUE,fg=WHITE,font=('Segoe UI',-14,'bold')).pack(fill='x')
        for plain,part,j,txt,color,i in shop.lines(offers,w.bag,w.selected_hero,w.gold):
            b=tk.Label(market_view,text=txt,fg=color,bg=INK if plain else '#13405A',wraplength=391,
                       justify='left',anchor='w',font=('Segoe UI',-13,'normal' if plain else 'bold'),pady=4)
            if open_tree and isinstance(i,int) and i not in shop.OTHER:
                b.configure(cursor='hand2')
                b.bind('<Button-1>',lambda e,k=i:open_tree(k))
            b.pack(fill='x',pady=1)
        tk.Label(market_view,text='Detected prices · Verify in game / 识别价格，请核对',bg=NAVY,fg=MUTED).pack()
    def hint(msg):
        if w.shop:
            first=shop.lines(w.shop,w.bag,w.selected_hero,w.gold)[0]
            w.notice=first[3] if not first[0] else 'Shop open • See Items / 商店已打开，请查看背包'
        else:w.notice=msg
        if not msg:gate_label.pack_forget()
        else:
            gate_label.config(text=msg,fg='#FFDB8C')
            if not gate_label.winfo_manager():
                gate_label.pack(fill='x',before=hero)
                if w.winfo_ismapped():root.master.yview_moveto(0)

    w.selected_hero=0
    reader=hero_reader.HeroLock()
    automatic=True
    heroes=['Auto / 自动识别','All heroes / 全部英雄']+[name(i) for i in range(10,41)]
    w.offer=tk.Label(w,bg=INK,fg='#80F1BB',wraplength=395,justify='left',font=('Segoe UI',-14,'bold'),pady=5)
    w.monitor_paused=False
    hero=ttk.Combobox(w,values=heroes,state='readonly',font=('Segoe UI',-14),width=43)
    hero.current(0)
    hero.pack(fill='x',pady=3)
    def choose_hero(event):
        nonlocal automatic,reader
        idx=hero.current()
        automatic=idx==0
        reader=hero_reader.HeroLock()
        w.selected_hero=idx+8 if idx>=2 else 0
        w.focus_set()
        refresh()
    def detect_hero(pic):
        new=reader.feed(hero_reader.identify(pic))
        if new!=w.selected_hero:
            w.selected_hero=new
            hero.set('Auto 自动 • '+name(new) if new else heroes[0])
            refresh()
    line('Click for tree · Right-click to edit / 点击查看合成树，右键修正',WHITE)
    watch=AutoWatch()
    pins={}
    result=queue.Queue()
    stop=threading.Event()
    bank=Matcher({})
    loading=True
    thumbs=[None]*6
    pictures={}
    @lru_cache(maxsize=300)
    def photo(i,height):
        if i not in pictures:return ''
        pic=pictures[i].resize((round(height*1.375),height),Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(pic,master=w)
    def draw_icons(strip,ids,height):
        for widget in strip.winfo_children():widget.destroy()
        for i in ids:
            icon=photo(i,height)
            if icon:
                part=tk.Label(strip,image=icon,bg=INK,borderwidth=0,padx=0,pady=0)
                part.photo=icon
                part.pack(side='left',padx=1)

    paused=False
    page=0
    last=None
    buttons=[]
    rows=[row(),row()]
    def edit(j):
        dialog=tk.Frame(w,bg=NAVY,padx=8,pady=6,highlightthickness=2,highlightbackground=BLUE)
        dialog.place(x=0,y=0,relwidth=1,relheight=1)
        dialog.lift()
        tk.Label(dialog,text='Search item / 搜索物品',fg=WHITE,bg=NAVY).pack()
        query=tk.Entry(dialog,font=('Segoe UI',-16))
        query.pack(fill='x')
        box=tk.Listbox(dialog,width=41,height=6,font=('Segoe UI',-14),exportselection=False)
        box.pack(side='bottom',fill='both',expand=True)
        found=[]
        def update(e=None):
            found[:]=sorted([i for i in SCAN if query.get().strip().casefold() in name(i).casefold()],key=name)
            box.delete(0,'end')
            for i in found:box.insert('end',name(i))
            if found:box.selection_set(0)
        def setslot(i):
            if i is None:pins.pop(j,None)
            else:pins[j]=(i,watch.slots[j])
            dialog.destroy()
            refresh()
        def confirm(e=None):
            if box.curselection():setslot(found[box.curselection()[0]])
        actions=tk.Frame(dialog,bg=NAVY)
        actions.pack(fill='x',before=box)
        btn(actions,'Cancel 取消',dialog.destroy)
        btn(actions,'Auto 自动',lambda:setslot(None))
        btn(actions,'Empty 空',lambda:setslot(0))
        btn(actions,'Use 确定',confirm,ORANGE)
        box.bind('<Double-1>',confirm)
        query.bind('<KeyRelease>',lambda e:update() if e.keysym not in ('Return','Escape') else None)
        update()
        query.focus_set()
    empty=tk.PhotoImage(master=w,width=1,height=1)
    for j in range(6):
        b=btn(rows[j//3],'—',lambda j=j:open_tree(w.bag[j]) if open_tree and w.bag[j] else edit(j),INK)
        b.bind('<Button-3>',lambda e,j=j:edit(j))
        b.config(image=empty,compound='left',width=124,height=44,padx=2,font=('Segoe UI',-13),wraplength=95)
        buttons.append(b)
    status=line('Loading icons • 正在加载图标')
    controls=row()
    def toggle():
        nonlocal paused
        paused=not paused
        w.monitor_paused=paused
        w.offer.pack_forget()
        render_shop(market.feed(()))
        hint('')
        pause.config(text='Resume 继续' if paused else 'Pause 暂停')
        if not paused and loading:status.config(text='Loading icons • 正在加载图标')
    pause=btn(controls,'Pause 暂停',toggle)
    def clear():
        pins.clear()
        refresh()
    btn(controls,'Unpin 取消锁定',clear)
    headline=line('',WHITE)
    best=line('','#78F1AE')
    legend=row()
    for title,color in [('● Parts complete 配件齐全','#78F1AE'),('● Linked 可搭配','#FFD064')]:
        tk.Label(legend,text=title,bg=NAVY,fg=color,font=('Segoe UI',-13,'bold')).pack(side='left',padx=5)
    heading=line('',WHITE)
    cards=[]
    for _ in range(3):
        box=tk.Frame(w,bg=INK)
        box.pack(fill='x',pady=2)
        labels=[]
        for color in (WHITE,'#83F2BC','#FFBD80'):
            band=tk.Frame(box,bg=INK)
            strip=tk.Frame(band,bg=INK)
            strip.pack(side='left')
            label=tk.Label(band,fg=color,bg=INK,anchor='w',justify='left',wraplength=395,font=('Segoe UI',-14,'bold' if not labels else 'normal'))
            label.pack(side='left',fill='x',expand=True)
            labels.append((band,strip,label))
        cards.append(labels)
    more=line('',MUTED)
    nav=row()
    def turn(delta):
        nonlocal page
        page+=delta
        refresh()
    prev=btn(nav,'‹   Prev 上页',lambda:turn(-1))
    nxt=btn(nav,'Next 下页   ›',lambda:turn(1))
    line('Check gold in shop • 请在商店确认金币')
    def refresh():
        nonlocal page,last
        for j in list(pins):
            if pins[j][1]!=watch.slots[j]:pins.pop(j)
        slots=[pins[j][0] if j in pins else i for j,i in enumerate(watch.slots)]
        w.bag=tuple(slots)
        key=(w.bag,w.selected_hero,automatic)
        if key!=last:
            page=0
            if w.winfo_ismapped() and isinstance(root.master,tk.Canvas):
                root.master.yview_moveto(0)
        last=key
        for j,i in enumerate(slots):
            item_image=photo(i,24) or thumbs[j] or empty
            buttons[j].photo=item_image
            buttons[j].config(image=item_image,text=('• ' if j in pins else '')+('\n'.join(NAMES[i]) if i else ('—' if j in pins else '·')),
                              bg=BLUE if j in pins else INK)
        matches=plans(slots,w.selected_hero)
        prev.config(state='normal' if page else 'disabled')
        nxt.config(state='normal' if (page+1)*3<len(matches) else 'disabled')
        steps=next_steps(slots,w.selected_hero)
        headline.config(text=summary(slots,w.selected_hero,matches,steps))
        if matches:
            _,target,missing,fee,_=matches[0]
            best.config(text=name(target)+'  ·  '+(f'Need 尚缺 {len(missing)}' if missing else
                        (f'Scroll 卷轴 {fee:,} G' if fee else 'Parts ready 配件齐全')),
                        fg='#FFD064' if missing else '#78F1AE')
        elif steps:
            _,_,upgrade,target,_=steps[0]
            best.config(text=name(upgrade)+' → '+name(target),fg='#FFD064')
        else:best.config(text='')
        more.config(text='Shop paths · verify in shop / 升级方向 · 请核对商店\n'+'\n'.join(
            name(u)+' → '+name(t) for _,_,u,t,_ in steps[:3]) if steps else '')
        heading.config(text=(f'Builds 合成   {page+1} / {(len(matches)+2)//3}' if matches else '')+
                       ('  ·  All heroes 全部英雄' if not w.selected_hero and (matches or steps) else ''))
        if nav.winfo_manager() and len(matches)<=3:nav.pack_forget()
        if len(matches)>3 and not nav.winfo_manager():nav.pack(fill='x',pady=3,before=more)
        for n,c in enumerate(cards):
            idx=page*3+n
            if idx>=len(matches):
                for band,strip,lab in c:band.pack_forget()
                continue
            score,i,missing,fee,held=matches[idx]
            light='● ' if w.selected_hero else '○ '
            title=light+name(i)
            c[0][2].config(fg=('#FFD064' if missing else '#78F1AE') if w.selected_hero else WHITE)
            own='✓  '+describe(held)
            need='+  '+describe(missing) if missing else 'Parts complete / 配件齐全'
            if fee:need+=f'   •   Scrolls / 卷轴 {fee:,} G'
            groups=((i,),held,missing+((44,) if fee else ()))
            for (band,strip,lab),text,ids,height in zip(c,(title,own,need),groups,(24,17,17)):
                draw_icons(strip,ids,height)
                lab.config(text=text,wraplength=395-len(ids)*(round(height*1.375)+3))
                if not band.winfo_manager():band.pack(fill='x',padx=6)
    hero.bind('<<ComboboxSelected>>',choose_hero)
    def tick():
        try:scan()
        except Exception as exc:
            if not stop.is_set():
                status.config(text='Read error / 读取失败 · '+type(exc).__name__)
                w.after(600,tick)
    def scan():
        nonlocal bank,watch,loading,pending_gold,next_read
        if stop.is_set():return
        while not result.empty():
            update=result.get()
            if isinstance(update,Matcher):
                bank=update
                loading=False
                watch.last=None
                pictures.update(bank.images)
            else:pictures.update(update)
            photo.cache_clear()
            refresh()
        if not paused:
            try:
                view=game()
                if view is None:
                    render_shop(market.feed(()))
                    hint('')
                    w.gold=pending_gold=None
                    status.config(text='Dota minimized / 游戏最小化')
                    w.after(300,tick)
                    return
                with getattr(mss,'MSS',mss.mss)() as grab:
                    if automatic:
                        try:
                            head=grab.grab(hero_reader.hud_box(view))
                            detect_hero(Image.frombytes('RGB',head.size,head.rgb))
                        except (OSError,ValueError,RuntimeError,KeyError):
                            pass
                    screen=grab.grab(capture_area(view))
                    raw=Image.frombytes('RGB',screen.size,screen.rgb)
                    try:
                        shot=grab.grab(balance.area(view))
                        value=balance.read(Image.frombytes('RGB',shot.size,shot.rgb))
                    except (ValueError,OSError,RuntimeError,KeyError):
                        value=None
                    w.gold=value if value==pending_gold else None
                    pending_gold=value
                    if time.monotonic()>=next_read:
                        next_read=time.monotonic()+.36
                        def capture(rect):
                            frame=grab.grab(rect)
                            return Image.frombytes('RGB',frame.size,frame.rgb)
                        try:
                            listing=market.check(capture,view,w.selected_hero)
                            render_shop(listing)
                            hint('' if market.last is not None else exits.check(capture,view))
                        except Exception:
                            render_shop(market.feed(()))
                            hint('')

                frame,area=aligned(raw,view)
                old=watch.slots.copy()
                previous_location=watch.location
                new=watch.read(frame,area,bank)
                moved=previous_location!=watch.location
                if moved and previous_location is not None:pins.clear()
                if watch.idle==0:
                    for j,pic in enumerate(tiles(frame)):
                        thumbs[j]=ImageTk.PhotoImage(pic.resize((45,33),Image.Resampling.LANCZOS),master=w)
                        if not new[j] and j not in pins:
                            buttons[j].config(image=thumbs[j])
                if new!=old or moved:refresh()
                if w.shop:render_shop(w.shop)
                count=sum(bool(pins[j][0] if j in pins else i) for j,i in enumerate(new))
                info='Loading / 加载中' if loading else ('Click for tree 点击查看图鉴' if bank.ids else 'No icons 图标加载失败')
                status.config(text=f'Matched 已匹配 {count}/6   •   '+info)
            except Exception as exc:
                render_shop(market.feed(()))
                hint('')
                w.gold=pending_gold=None
                status.config(text='Last scan · retrying / 上次结果 · 重试中 '+type(exc).__name__)
        elif paused:status.config(text='Paused / 已暂停')
        # Confirm changed slots quickly. Slow down while paused or stable.
        delay=750 if paused else 90 if watch.previous!=watch.slots else 330 if watch.idle>=3 else 210
        w.after(delay,tick)
    w.bind('<Destroy>',lambda e:stop.set() if e.widget==w else None,add='+')
    refresh()
    threading.Thread(target=load_bank,args=(result,stop),daemon=True).start()
    tick()
    return w
