"""Monitor-relative selection converted to physical desktop coordinates."""
import tkinter as tk
from theme import BLUE,NAVY,WHITE,ORANGE,INK,MUTED

def bounds(display,start,end,fixed=None):
    w,h=display['width'],display['height']
    ax,ay=start
    bx,by=end
    if fixed:
        dx,dy=fixed
        if not (0<dx<=w and 0<dy<=h):raise ValueError('Size must fit the monitor / 尺寸不能超过屏幕')
        x=min(max(bx,0),w-dx)
        y=min(max(by,0),h-dy)
    else:
        x,x1=sorted(min(max(u,0),w) for u in (ax,bx))
        y,y1=sorted(min(max(u,0),h) for u in (ay,by))
        dx,dy=x1-x,y1-y
    return dict(left=x+display['left'],top=y+display['top'],width=dx,height=dy)

def contains(display,area):
    return all(display[k]<=area[k] and area[k]+area[d]<=display[k]+display[d]
               for k,d in [('left','width'),('top','height')])

def label(area):
    return 'Full screen 全屏' if area is None else f"Selected area 选定区域 • {area['width']} × {area['height']}"

def position(win,x,y):
    # Tk interprets negative offsets as distances from the right/bottom.
    import ctypes as ct
    from ctypes import wintypes as wt
    win.update_idletasks()
    hwnd=ct.windll.user32.GetAncestor
    hwnd.argtypes=[wt.HWND,wt.UINT]
    hwnd.restype=wt.HWND
    handle=hwnd(win.winfo_id(),2)
    ct.windll.user32.SetWindowPos(wt.HWND(handle),wt.HWND(-1),x,y,0,0,0x0011)

def choose(root,display,current,accept,edit_keys,test=None,testing=False,events=None,playing=False,updater=None,opacity=None):
    if getattr(root,'in_settings',False):return
    root.in_settings=True
    previous=[(w,w.pack_info()) for w in root.pack_slaves()]
    for w,_ in previous:w.pack_forget()
    page=tk.Frame(root,bg=NAVY,padx=14,pady=12)
    page.pack(fill='both',expand=True)
    def clear():
        if opacity:opacity.save()
        for child in page.winfo_children():child.destroy()
    def close():
        clear()
        page.destroy()
        root.in_settings=False
        for w,opts in previous:
            if w.winfo_exists() and (w.winfo_class()!='Label' or w.cget('text')):w.pack(**opts)
        root.focus_set()
    def line(text,color=WHITE):
        t=tk.Label(page,text=text,bg=NAVY,fg=color,font=('Segoe UI',-14),justify='left',wraplength=390)
        t.pack(anchor='w',pady=4)
        return t
    def button(text,command,primary=False):
        b=tk.Button(page,text=text,command=command,relief='flat',bg=BLUE if primary else '#162E54',fg=WHITE,
                    cursor='hand2',font=('Segoe UI',-15,'bold'),pady=6,anchor='w',padx=12)
        b.pack(fill='x',pady=3)
        return b
    def header(title,back):
        row=tk.Frame(page,bg=NAVY,width=376,height=38)
        row.pack(fill='x',pady=(0,9))
        row.pack_propagate(False)
        tk.Button(row,text='‹  Back 返回',command=back,fg=WHITE,bg=BLUE,font=('Segoe UI',-14,'bold'),
                  relief='flat',cursor='hand2').pack(side='left')
        tk.Label(row,text=title,font=('Segoe UI',-18,'bold'),bg=NAVY,fg=WHITE).pack(side='left',padx=14)
    def open_child(fn):
        clear()
        fn(page,menu)
    def choose_area():
        clear()
        header('Monitor area 监测区域',menu)
        def finish(area):
            nonlocal current
            current=area
            accept(area)
            menu()
        line('Current 当前   ·   '+label(current),MUTED)
        button('Full screen 全屏',lambda:finish(None),current is None)
        line('Drag on the preview, or type a size and click to place.\n在预览图上拖动框选，或输入宽高后点击定位。')
        row=tk.Frame(page,bg=NAVY)
        row.pack(pady=6)
        fields=[]
        for title in ('Width 宽度','Height 高度'):
            tk.Label(row,text=title,bg=NAVY,fg=WHITE,font=('Segoe UI',-14)).pack(side='left')
            e=tk.Entry(row,width=7,font=('Segoe UI',-16),justify='center')
            e.pack(side='left',padx=7)
            fields.append(e)
        def preview():
            vals=[f.get().strip() for f in fields]
            fixed=None
            if any(vals):
                try:
                    fixed=tuple(map(int,vals))
                    bounds(display,(0,0),(0,0),fixed)
                except (ValueError,OverflowError):
                    info.config(text='Enter a valid width and height / 请输入有效宽高')
                    return
            from PIL import Image,ImageTk
            import mss
            try:
                with getattr(mss,'MSS',mss.mss)() as cap:
                    shot=cap.grab(display)
                img=Image.frombytes('RGB',shot.size,shot.rgb)
                img.thumbnail((376,230))
                canvas.photo=ImageTk.PhotoImage(img)
            except Exception:
                info.config(text='Capture failed / 截屏失败')
                return
            canvas.delete('all')
            w,h=img.size
            canvas.config(width=w,height=h)
            canvas.create_image(0,0,anchor='nw',image=canvas.photo)
            canvas.pack(before=info,pady=4)
            start=None
            def point(e):
                return round(e.x*display['width']/w),round(e.y*display['height']/h)
            def press(e):
                nonlocal start
                start=point(e)
            def draw(e):
                if start is None:return
                r=bounds(display,start,point(e),fixed)
                x=(r['left']-display['left'])*w/display['width']
                y=(r['top']-display['top'])*h/display['height']
                canvas.delete('box')
                canvas.create_rectangle(x,y,x+r['width']*w/display['width'],y+r['height']*h/display['height'],outline=ORANGE,width=2,tags='box')
                info.config(text=label(r))
                return r
            def release(e):
                r=draw(e)
                if r and r['width'] and r['height']:finish(r)
            canvas.bind('<Button-1>',press)
            canvas.bind('<B1-Motion>',draw)
            canvas.bind('<ButtonRelease-1>',release)
            info.config(text='Click to place / 点击定位' if fixed else 'Drag to select / 拖动框选')
        button('Select area 框选区域',preview,current is not None)
        canvas=tk.Canvas(page,highlightthickness=0,cursor='crosshair')
        info=line('Include the full game view and banner.\n请包含游戏画面与横幅。',MUTED)
    def launch(fn):
        close()
        fn()
    def menu():
        clear()
        header('Settings 设置',close)
        if opacity:
            line('Opacity 不透明度    ·    20–100%',MUTED)
            opacity.slider(page)
        button('Monitor area 监测区域     ›',choose_area)
        button('Shortcuts 快捷键     ›',lambda:open_child(edit_keys))
        if updater:button('Updates 更新',lambda:open_child(updater.panel))
        if test or events:line('Test mode 测试模式',MUTED)
        if test:button('Exit sideshows 退出杂耍表演' if testing else 'Sideshows 杂耍表演     ›',lambda:launch(test))
        if events:button('Exit events 退出往期小游戏' if playing else 'Event games 往期小游戏     ›',lambda:launch(events))
    menu()
    return page

def select_rectangle(root,display,fixed,prompt=None):
    win=tk.Toplevel(root)
    win.overrideredirect(True)
    win.attributes('-topmost',True)
    win.attributes('-alpha',.39)
    win.geometry(f"{display['width']}x{display['height']}")
    canvas=tk.Canvas(win,bg='#000000',cursor='crosshair',highlightthickness=0)
    canvas.pack(fill='both',expand=True)
    tip='Click to place 点击定位' if fixed else (prompt or 'Drag around the game view 框选游戏画面')
    hint=canvas.create_text(display['width']//2,36,text=tip+'   •   Right-click to cancel 右键取消',fill=WHITE,font=('Segoe UI',-17,'bold'))
    start=None
    result=None
    def paint(e):
        if not fixed and start is None:return
        rect=bounds(display,start or (0,0),(e.x,e.y),fixed)
        x=rect['left']-display['left'];y=rect['top']-display['top']
        w,h=rect['width'],rect['height']
        canvas.delete('region')
        canvas.create_rectangle(x,y,x+w-1,y+h-1,outline=ORANGE,width=5,fill=BLUE,tags='region')
        canvas.itemconfig(hint,text=f'{w} × {h} px   •   {tip}   •   Right-click to cancel 右键取消')
        canvas.tag_raise(hint)
        return rect
    def press(e):
        nonlocal start
        start=(e.x,e.y)
        paint(e)
    def release(e):
        nonlocal result
        if start is None:return
        rect=paint(e)
        if rect['width'] and rect['height']:
            result=rect
            win.destroy()
    canvas.bind('<ButtonPress-1>',press)
    canvas.bind('<B1-Motion>',paint)
    if fixed:canvas.bind('<Motion>',paint)
    canvas.bind('<ButtonRelease-1>',release)
    win.bind('<Button-3>',lambda e:win.destroy())
    try:
        position(win,display['left'],display['top'])
        win.grab_set()
        win.focus_force()
        root.wait_window(win)
    finally:
        if win.winfo_exists():win.destroy()
    return result
