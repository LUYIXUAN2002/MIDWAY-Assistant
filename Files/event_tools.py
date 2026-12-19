"""Local hints for player-entered positions. No game input or network calls."""
from collections import Counter
import json
import numpy as np
from PIL import Image
from shortcuts import PATH

GAMES=[
("Dragon Chess","龙棋","Look for four or five in a row. Match a charged gem with its own color to activate it.","优先寻找四连或五连。技能宝石与同色宝石消除时会触发技能。"),
("Spleen Sweeper","扫雷","Count all eight neighbors. Reserve Echo Slash for a guess when it is available.","数字包含斜角的邻格。遇到必须猜的情况时，若回音重斩可用就留给该格。"),
("Gone Fishin'","池塘钓鱼","Cast near a fish. Wait for the splash before clicking. Tap to hold the catch bar over the fish.","把浮标抛到鱼附近，等水花出现再点。轻点微调捕获条，保持覆盖鱼的位置。"),
("Bat Racer","蝙蝠竞速","Watch the next opening. Use short taps before you drop below the gap.","盯住下一个缺口，在掉到缺口下方之前轻点调整高度。"),
("Oasis Fishing","绿洲钓鱼","Hold to raise the bar and release early as the fish changes direction. Protect your streak.","按住抬高捕获条，鱼转向时提前松开。优先保持连钓。"),
("Sand Fishing","沙海捕鱼","Aim directly at the moving creature with the spear. Wait until you can see its path through the sand.","用矛直接瞄准移动目标。等沙丘间露出移动路线再出手。"),
("Sleet Fighter","冰原格斗","Keep just outside the opponent’s reach. Step in after a missed attack and back away after your hit.","保持在对手攻击范围外，趁对方打空时上前反击，命中后退开。"),
("Zaug’s Lair","扎格巢穴","Match shield color to incoming shots to absorb them. Use the opposite color against enemies when clear.","护盾与来袭弹幕同色可吸收子弹。安全时切到敌人的反色输出。"),
("Castle Carnage","城堡攻坚","Try the supports under clustered targets. Adjust one thing per retry, angle or strength.","先瞄准密集目标下方的支撑点。重试时一次只调整角度或力度。"),
("Spoon Man","炸弹迷宫","Plan an exit before planting. Move around a corner and allow extra room after range upgrades.","放炸弹前先找退路。绕到墙角后躲避，爆炸范围升级后留出更多距离。"),
("Nest of Thorns","荆棘之巢","Keep a path out of the crowd. Focus upgrades on a damage source before taking on a mini-boss.","绕开怪群并保留出口。先集中升级一种输出手段，再挑战小首领。"),
("Pick the Lock","开锁","Yellow scores 1,000. Blue adds 1.5 s. After a hit, look the other way as the pick reverses.","黄色加 1000 分，蓝色加 1.5 秒。命中后注意锁针反向。"),
("Boot Breaker","击靴打砖块","Aim behind the bricks. Gold is worth 50 points. Center the paddle before the next level.","尽量把球送到砖墙后面。金砖值 50 分，进下一关前把挡板移回中间。"),
("Blimp Jump","飞艇跳跃","Use green platforms to reset your route. Blue platforms move and clouds disappear. Avoid spikes.","在绿色平台上重新规划路线。蓝色平台会移动，云朵会消失，注意尖刺。"),
("Automaton Assembly","机械组装","Deliver stacks for a multiplier. Bank your current stack before a bomb can scatter the crates.","叠箱交付可获得倍率。炸弹可能打散箱子，危险时提前交付。"),
("Automaton Attack","机械突袭","Keep a clean typing streak to build the multiplier. Use the one-minute timer below for practice.","连续正确输入可提高倍率。可用下方一分钟倒计时练习。")]
MILESTONES={11:(6000,12000,18000,24000),12:(10000,20000),13:(10000,20000,30000),14:(1500,8000,25000),15:(1000,2500)}
def record(index,score,path=PATH.with_name('event-scores.json')):
    if type(score)!=int or not 0<=index<len(GAMES) or not 0<=score<=999999999:raise ValueError()
    recent={}
    if path.exists():
        recent=json.loads(path.read_text(encoding='utf8'))
        if not isinstance(recent,dict):raise ValueError()
    key=GAMES[index][0]
    old=recent.get(key,[])
    if not isinstance(old,list) or not all(type(n)==int for n in old):raise ValueError()
    if score:
        recent[key]=old+[score]
        path.parent.mkdir(parents=True,exist_ok=True)
        tmp=path.with_suffix('.tmp')
        tmp.write_text(json.dumps(recent),encoding='utf8')
        tmp.replace(path)
    return recent.get(key,[])

def neighborhood(pos,h,w):
    r,c=pos
    return {(i,j) for i in range(max(0,r-1),min(h,r+2)) for j in range(max(0,c-1),min(w,c+2)) if (i,j)!=pos}

def mines(board):
    """? unknown, F confirmed flag, . revealed without clue, digits 0..8."""
    h,w=len(board),len(board[0])
    safe=set()
    flags={(r,c) for r,row in enumerate(board) for c,v in enumerate(row) if v=='F'}
    known=set(flags)
    clues=[(neighborhood((r,c),h,w),int(v)) for r,row in enumerate(board) for c,v in enumerate(row) if v.isdigit()]
    while True:
        before=len(safe)+len(known)
        rules={}
        def infer(cells,n):
            if not 0<=n<=len(cells) or rules.get(cells,n)!=n:raise ValueError()
            if n==0:safe.update(cells)
            elif n==len(cells):known.update(cells)
            elif cells:rules[cells]=n
            if safe & known:raise ValueError()
        for adj,n in clues:
            unknown=frozenset(p for p in adj if board[p[0]][p[1]]=='?' and p not in known and p not in safe)
            infer(unknown,n-len(adj & known))
        pairs=list(rules.items())
        for a,x in pairs:
            for b,y in pairs:
                if a<b:infer(b-a,y-x)
        if len(safe)+len(known)==before:return safe,known-flags

def swaps(board):
    """Prefer long immediate lines. Ignore unknown cells, abilities and cascades."""
    b=[list(row) for row in board]
    h,w=len(b),len(b[0])
    def matches(r,c):
        if b[r][c]=='?':return []
        groups=[]
        for dr,dc in ((0,1),(1,0)):
            cells={(r,c)}
            for sign in (1,-1):
                i,j=r+sign*dr,c+sign*dc
                while 0<=i<h and 0<=j<w and b[i][j]==b[r][c]:
                    cells.add((i,j))
                    i+=sign*dr
                    j+=sign*dc
            if len(cells)>=3:groups.append(cells)
        return groups
    out=[]
    for r in range(h):
        for c in range(w):
            for i,j in ((r+1,c),(r,c+1)):
                if i>=h or j>=w or b[r][c]==b[i][j] or '?' in (b[r][c],b[i][j]):continue
                b[r][c],b[i][j]=b[i][j],b[r][c]
                groups=matches(r,c)+matches(i,j)
                if groups:out.append((max(map(len,groups)),len(set.union(*groups)),(r,c),(i,j)))
                b[r][c],b[i][j]=b[i][j],b[r][c]
    return sorted(out,key=lambda m:(-m[0],-m[1],m[2],m[3]))

PALETTE={'R':'#f36362','O':'#ff9c42','Y':'#f6dc59','G':'#59d688','B':'#61adff','P':'#c693ff'}
def read_gems(image,h,w):
    arr=np.asarray(image.convert('RGB').resize((w*24,h*24),Image.Resampling.BILINEAR).convert('HSV'))
    board=[]
    for i in range(h):
        row=[]
        for j in range(w):
            patch=arr[i*24+3:i*24+21,j*24+3:j*24+21]
            hue,s,v=patch.transpose(2,0,1)
            colored=hue[(s>=95)&(v>=85)]
            votes=Counter('ROYGBPR'[n] for n in np.searchsorted([10,28,48,115,180,239],colored))
            key,n=votes.most_common(1)[0] if votes else ('?',0)
            row.append(key if n>=30 and n>=.53*len(colored) else '?')
        board.append(row)
    return board

def panel(parent,close):
    import tkinter as tk
    from tkinter import ttk
    import time
    from theme import INK,WHITE,BLUE,NAVY,ORANGE,MUTED,AMBER
    w=tk.Frame(parent,bg=NAVY,padx=6,pady=4)
    def line(box,s,color=WHITE):
        l=tk.Label(box,text=s,bg=NAVY,fg=color,wraplength=406,justify='left',anchor='w',font=('Segoe UI',-13))
        l.pack(fill='x',pady=2)
        return l
    def row(box):
        f=tk.Frame(box,bg=NAVY)
        f.pack(fill='x',pady=2)
        return f
    def button(box,s,fn,bg=BLUE,fg=WHITE):
        btn=tk.Button(box,text=s,command=fn,bg=bg,fg=fg,font=('Segoe UI',-12,'bold'),padx=3,pady=4,cursor='hand2',relief='flat')
        btn.pack(side='left',fill='x',expand=True,padx=1)
        return btn
    def combo(box,values,width):
        cb=ttk.Combobox(box,values=values,state='readonly',font=('Segoe UI',-13),width=width)
        cb.current(0)
        cb.pack(side='left',padx=2,expand=True,fill='x')
        return cb
    top=row(w)
    tk.Label(top,text='Event games · TEST / 往期小游戏 · 测试',bg=NAVY,fg=AMBER,font=('Segoe UI',-14,'bold')).pack(side='left',padx=6)
    button(top,'Exit 退出',close)
    group=combo(row(w),['Crownfall / 倾天之战  ·  11','Dark Carnival I / 暗黑狂欢第一幕  ·  5'],30)
    pick=combo(row(w),[''],30)
    content=row(w)
    def choose(event=None):
        for child in content.winfo_children():child.destroy()
        idx=pick.current()+(11 if group.current() else 0)
        en,zh,tip,cn=GAMES[idx]
        line(content,tip+'\n'+cn,MUTED)
        if idx<2:puzzle(content,idx)
        if idx==15:
            timer=row(content)
            end=[0]
            def countdown():
                left=max(0,int(end[0]-time.monotonic()+.999))
                start.config(text=f'{left} s 秒' if left else 'Again 再练一次',state='disabled' if left else 'normal')
                if left:timer.after(200,countdown)
            def go():
                end[0]=time.monotonic()+60
                countdown()
            start=button(timer,'Start 60 s / 开始 60 秒练习',go)
        score=row(content)
        tk.Label(score,text='Score 分数',bg=NAVY,fg=WHITE).pack(side='left')
        entry=tk.Entry(score,width=10)
        entry.pack(side='left',padx=4)
        summary=line(content,'',AMBER)
        def update(save=False):
            try:
                value=int(entry.get()) if save else 0
                if save and value<1:raise ValueError()
                scores=record(idx,value)
            except (ValueError,OSError):
                summary.config(text='Check score or local file / 请检查分数或本地记录')
                return
            entry.delete(0,'end')
            best=max(scores,default=0)
            msg=f'Runs 次数 {len(scores)}   Best 最高 {best:,}'
            if scores:msg+=f'   Last 上次 {scores[-1]:,}'
            goal=next((n for n in MILESTONES.get(idx,()) if n>best),0)
            if goal:msg+=f'\nNext 目标 {goal:,}  ·  Gap 还差 {goal-best:,}'
            summary.config(text=msg)
        button(score,'Log score 记录分数',lambda:update(True))
        update()
    def puzzle(box,idx):
        gem=idx==0
        dims=row(box)
        for label in ['Rows 行','Cols 列']:
            tk.Label(dims,text=label,bg=NAVY,fg=MUTED).pack(side='left')
            field=combo(dims,list(range(3,21)),3)
            field.current(5)
            if label.startswith('Rows'):rows=field
            else:cols=field
        line(box,'Select a color, then paint cells. ? skips a tile.\n选色后点击格子。问号表示未知。' if gem else 'Enter the entire board. ? covered · F flag · . open\n请录入完整棋盘。? 未翻开，F 已标雷，点号已翻开无数字。')
        palette=row(box)
        board=[]
        brush=tk.StringVar(value='R' if gem else '1')
        for v in (list(PALETTE)+['?'] if gem else list('012345678F.?')):
            tk.Radiobutton(palette,text=v,value=v,variable=brush,indicatoron=False,selectcolor=WHITE,
                bg=PALETTE.get(v,MUTED) if gem else MUTED,fg=INK,font=('Segoe UI',-12,'bold'),padx=3).pack(side='left',expand=True,fill='x')
        canvas=tk.Canvas(box,bg=NAVY,highlightthickness=0)
        canvas.pack()
        status=line(box,'',AMBER)
        cell=1
        def draw(highlight=None):
            canvas.delete('all')
            for r,values in enumerate(board):
                for c,v in enumerate(values):
                    x,y=c*cell,r*cell
                    mark=(highlight or {}).get((r,c))
                    color=PALETTE.get(v,INK) if gem else (BLUE if v=='?' else MUTED)
                    if not gem and mark:color='#71edbb' if mark=='✓' else '#ff8268'
                    canvas.create_rectangle(x+1,y+1,x+cell-1,y+cell-1,fill=color,
                        outline=WHITE if mark else NAVY,width=3 if mark and gem else 1)
                    canvas.create_text(x+cell/2,y+cell/2,text=mark if mark and not gem else v,
                        fill=WHITE if color in (BLUE,INK) else INK,font=('Segoe UI',-min(14,cell-2),'bold'))
        def reset(e=None):
            nonlocal cell
            h,b=int(rows.get()),int(cols.get())
            cell=min(31,395//b,275//h)
            board[:]=[['?']*b for _ in range(h)]
            canvas.config(width=cell*b,height=cell*h)
            status.config(text='Check the grid first / 请先核对棋盘')
            draw()
        def paint(e):
            r,c=e.y//cell,e.x//cell
            if 0<=r<len(board) and 0<=c<len(board[0]):
                board[r][c]=brush.get()
                draw()
                status.config(text='Edited • analyze again / 已修改，请重新分析')
        def solve():
            draw()
            if gem:
                moves=swaps(board)
                if not moves:status.config(text='No visible match / 已知格子内未找到消除');return
                longest,total,a,b=moves[0]
                draw({a:'A',b:'B'})
                coord=lambda p:f'{chr(65+p[0])}{p[1]+1}'
                status.config(text=f'Swap 交换 {coord(a)} ↔ {coord(b)} · Line 连 {longest} · Total 共 {total}\nA = top row 首行，1 = left column 最左列')
            else:
                try:safe,flags=mines(board)
                except ValueError:status.config(text='Conflicting clues / 请检查数字及旗标');return
                draw({**dict.fromkeys(safe,'✓'),**dict.fromkeys(flags,'!')})
                status.config(text=f'✓ Safe 安全 {len(safe)}    ! Mine 地雷 {len(flags)}' if safe or flags else 'No deduction • no guess / 暂无确定解，不猜测')
        def scan():
            import mss,selection
            root=w.winfo_toplevel()
            try:
                with getattr(mss,'MSS',mss.mss)() as cap:
                    x=root.winfo_rootx()+root.winfo_width()//2
                    y=root.winfo_rooty()+root.winfo_height()//2
                    monitor=next(m for m in cap.monitors[1:] if m['left']<=x<m['left']+m['width'] and m['top']<=y<m['top']+m['height'])
                    root.withdraw()
                    try:
                        area=selection.select_rectangle(root,monitor,None,'Gems only / 仅框选宝石棋盘')
                        if not area:return
                        if min(area['width']/len(board[0]),area['height']/len(board))<6:raise ValueError()
                        import ctypes
                        ctypes.windll.dwmapi.DwmFlush()
                        shot=cap.grab(area)
                        image=Image.frombytes('RGB',shot.size,shot.bgra,'raw','BGRX')
                    finally:root.deiconify()
                board[:]=read_gems(image,len(board),len(board[0]))
                draw()
                status.config(text='Estimated colors • correct errors before analyzing / 请先修正颜色')
            except Exception:status.config(text='Capture failed • enter manually / 截图失败，请手动输入')
        rows.bind('<<ComboboxSelected>>',reset)
        cols.bind('<<ComboboxSelected>>',reset)
        canvas.bind('<Button-1>',paint)
        canvas.bind('<B1-Motion>',paint)
        reset()
        actions=row(box)
        if gem:button(actions,'Scan 截图',scan)
        button(actions,'Analyze 分析',solve,ORANGE,INK)
        button(actions,'Reset 重置',reset)
    def populate(e=None):
        entries=GAMES[11:] if group.current() else GAMES[:11]
        pick.config(values=[f'{en} / {zh}' for en,zh,*_ in entries])
        pick.current(0)
        choose()
    group.bind('<<ComboboxSelected>>',populate)
    pick.bind('<<ComboboxSelected>>',choose)
    populate()
    return w
