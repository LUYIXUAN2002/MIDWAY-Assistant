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

def choose(root,display,current,accept,edit_keys,test=None,testing=False,events=None,playing=False,updater=None):
    dlg=tk.Toplevel(root)
    dlg.title('Settings 设置')
    dlg.transient(root)
    dlg.attributes('-topmost',True)
    dlg.resizable(False,False)
    dlg.configure(bg=BLUE)
    box=tk.Frame(dlg,bg=NAVY,padx=20,pady=16)
    box.pack(padx=4,pady=4)
    def line(text,color=WHITE):
        t=tk.Label(box,text=text,bg=NAVY,fg=color,font=('Segoe UI',-14),justify='left')
        t.pack(anchor='w',pady=5)
        return t
    def button(text,command):
        tk.Button(box,text=text,command=command,relief='flat',bg=ORANGE,fg=INK,
                  cursor='hand2',font=('Segoe UI',-16,'bold'),pady=6).pack(fill='x',pady=6)
    line('Current 当前   •   '+label(current))
    def finish(value):
        dlg.destroy()
        accept(value)
    button('Full screen 全屏',lambda:finish(None))
    line('Leave both fields blank to drag a rectangle.\nFor an exact size, enter pixels and click to place.\n留空可拖动框选。指定大小时，请输入像素值后点击定位。',MUTED)
    row=tk.Frame(box,bg=NAVY)
    row.pack(pady=4)
    fields=[]
    for title in ('Width 宽度','Height 高度'):
        tk.Label(row,text=title,bg=NAVY,fg=WHITE,font=('Segoe UI',-14)).pack(side='left')
        e=tk.Entry(row,width=7,font=('Segoe UI',-16),justify='center')
        e.pack(side='left',padx=7)
        fields.append(e)
    def begin():
        vals=[f.get().strip() for f in fields]
        fixed=None
        if any(vals):
            try:
                fixed=tuple(map(int,vals))
                bounds(display,(0,0),(0,0),fixed)
            except (ValueError,OverflowError):
                info.config(text='Enter two positive sizes that fit the monitor.\n宽高应为正数且不能超过屏幕。')
                return
        dlg.grab_release()
        dlg.withdraw()
        root.withdraw()
        try:
            region=select_rectangle(root,display,fixed)
        finally:
            root.deiconify()
        if region is not None:finish(region)
        else:
            dlg.deiconify()
            dlg.grab_set()
            dlg.focus_force()
    button('Select area 框选区域',begin)
    info=line('Include the full game view and BEGIN banner.\n请包含完整游戏画面和 BEGIN 横幅。',MUTED)
    actions=tk.Frame(box,bg=NAVY)
    actions.pack(fill='x')
    def updates():
        box.pack_forget()
        def back():
            updater.view.destroy()
            box.pack(padx=4,pady=4)
        updater.panel(dlg,back)
    for title,fn in [('Shortcuts 快捷键',lambda:edit_keys(dlg)),('Updates 更新',updates)]:
        if fn is updates and updater is None:continue
        tk.Button(actions,text=title,command=fn,bg=BLUE,fg=WHITE,cursor='hand2',
                  relief='flat',font=('Segoe UI',-15,'bold'),pady=6).pack(side='left',fill='x',expand=True,padx=2)
    if test:
        def toggle_test():
            dlg.destroy()
            test()
        button('Exit test mode 退出测试模式' if testing else 'Test mode · Sideshows 测试模式 · 杂耍表演',toggle_test)
    if events:
        def toggle_events():
            dlg.destroy()
            events()
        button('Exit events 退出往期小游戏' if playing else 'Test mode · Event games 测试模式 · 往期小游戏',toggle_events)
    dlg.update_idletasks()
    position(dlg,display['left']+(display['width']-dlg.winfo_reqwidth())//2,
             display['top']+(display['height']-dlg.winfo_reqheight())//2)
    dlg.grab_set()
    dlg.focus_force()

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
