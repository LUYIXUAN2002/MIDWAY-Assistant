"""GitHub release checks, opt-in downloads and staged activation on next launch."""
from pathlib import Path
import os,queue,threading
from boot import BASE,UPDATES,read,write,version
from theme import VERSION

REPO='LUYIXUAN2002/MIDWAY-Assistant'
API='https://api.github.com/repos/'+REPO+'/releases/latest'
WEB='https://github.com/'+REPO+'/releases'
BACKUP=WEB+'/latest/download/midway.json'
BUNDLED=(BASE/'Files/Runtime/python.exe').is_file()
LIMIT=180*1024**2

def release(data,installed=VERSION,bundled=BUNDLED):
    import re
    if data.get('draft') or data.get('prerelease'):return
    tag=data['tag_name']
    if not tag.startswith('v'):raise ValueError()
    v=tag[1:]
    if version(v)<=version(installed):return
    suffix='All-You-Can-Eat-Windows-x64.zip' if bundled else 'Windows.zip'
    name=f'MIDWAY-Assistant-{v}-{suffix}'
    url=f'{WEB}/download/{tag}/{name}'
    for asset in data['assets']:
        if asset['name']!=name:continue
        digest=asset.get('digest') or ''
        size=asset['size']
        if (asset.get('browser_download_url')!=url or asset.get('state')!='uploaded'
            or not re.fullmatch('sha256:[0-9a-f]{64}',digest) or not 0<size<=LIMIT):
            raise ValueError('Invalid asset')
        return v,url,size,digest[7:]
    raise ValueError('Missing edition')

def fetch(url):
    import urllib.request as http
    from urllib.parse import urlsplit
    class Trusted(http.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            u=urlsplit(newurl)
            if u.scheme!='https' or u.netloc not in ('github.com','release-assets.githubusercontent.com','objects.githubusercontent.com'):
                raise ValueError('Untrusted redirect')
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    req=http.Request(url,headers={'User-Agent':'MIDWAY-Assistant/'+VERSION})
    return http.build_opener(Trusted).open(req,timeout=15)

def problem(exc):
    from urllib.error import HTTPError
    import ssl,socket
    if isinstance(exc,HTTPError):
        if exc.code==429 or (exc.code==403 and (exc.headers or {}).get('X-RateLimit-Remaining')=='0'):
            return 'GitHub rate limit. Retry later. / 请求次数超限，请稍后重试'
        return f'GitHub HTTP {exc.code} / GitHub 请求失败 {exc.code}'
    reason=getattr(exc,'reason',exc)
    if isinstance(reason,ssl.SSLError):return 'TLS check failed / 安全连接验证失败'
    if isinstance(reason,TimeoutError):return 'Connection timed out / 连接超时'
    if isinstance(reason,socket.gaierror):return 'DNS lookup failed / 域名解析失败'
    if isinstance(reason,PermissionError):return 'Access denied / 访问被拒绝'
    if isinstance(reason,OSError):return 'Connection or file error / 连接或文件错误'
    return 'Invalid update data / 更新数据无效'

def check():
    import json
    from http.client import HTTPException
    for url in (API,BACKUP):
        try:
            with fetch(url) as response:
                data=json.loads(response.read(1024*1024))
            if url==BACKUP:
                if data.get('draft') or data.get('prerelease'):raise ValueError()
                # Check the backup schema even if this release is already installed.
                release(data,'0.00')
            return release(data)
        except (OSError,HTTPException,ValueError,KeyError,TypeError,AttributeError):
            if url==BACKUP:raise

def unpack(archive,dest,v,bundled,wait=lambda:None):
    import stat,zipfile,re
    with zipfile.ZipFile(archive) as z:
        entries=z.infolist()
        if len(entries)>15000 or sum(e.file_size for e in entries)>650*1024**2:raise ValueError()
        seen=set()
        for e in entries:
            parts=e.filename.rstrip('/').split('/')
            if (stat.S_ISLNK(e.external_attr>>16) or any(not a or a.endswith((' ','.'))
                or ':' in a or '\\' in a or Path(a).is_reserved() for a in parts)
                or e.filename.casefold() in seen):raise ValueError('Unsafe archive path')
            seen.add(e.filename.casefold())
        required={'Files/app.py','Files/theme.py','Files/boot.py','Files/updates.py','Antiques.html','Files/run.cmd'}
        if not required.issubset(z.namelist()):raise ValueError('Incomplete archive')
        if ('Files/Runtime/python.exe' in z.namelist())!=bundled:raise ValueError('Wrong edition')
        if not re.search(r"(?m)^VERSION='"+re.escape(v)+r"'\r?$",z.read('Files/theme.py').decode()):raise ValueError()
        for e in entries:
            wait()
            z.extract(e,dest)

def stage(asset,folder=UPDATES,bundled=BUNDLED,progress=lambda n:None,wait=lambda:None):
    import hashlib,tempfile
    v,url,size,digest=asset
    version(v)
    folder.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        archive=Path(tmp)/'update.zip'
        dest=Path(tmp)/'app'
        h=hashlib.sha256()
        total=0
        with fetch(url) as response, archive.open('wb') as f:
            while True:
                wait()
                block=response.read(256*1024)
                if not block:break
                total+=len(block)
                if total>size:raise ValueError()
                h.update(block)
                f.write(block)
                progress(total*100//size)
        if total!=size or h.hexdigest()!=digest:raise ValueError('Digest mismatch')
        wait()
        unpack(archive,dest,v,bundled,wait)
        wait()
        target=folder/v
        (dest/'.midway-managed').write_text(digest,encoding='ascii')
        if target.exists():
            from maintenance import intact
            if v in (read(folder,'current'),read(folder,'previous')) or not intact(target):raise ValueError()
            # Keep an earlier failed attempt separate until replacement succeeds.
            target.rename(Path(tmp)/'old')
        dest.rename(target)
        write(folder,'queued',v)

class Updater:
    def __init__(self,root,busy,notice,restart=None):
        self.restart=restart
        self.on_exit=False
        self.trial=bool(os.environ.get('MIDWAY_TRIAL'))
        self.root,self.busy,self.notice=root,busy,notice
        self.channel=queue.Queue()
        self.block=threading.Event()
        self.running=False
        self.asset=None
        self.auto_job=False
        self.cancel=threading.Event()
        self.pref=UPDATES/'mode.txt'
        try:mode=self.pref.read_text(encoding='ascii').strip()
        except (OSError,ValueError):mode='notify'
        self.mode=mode if mode in ('manual','notify','auto') else 'notify'
        self.pending=read(UPDATES,'queued') or read(UPDATES,'pending')
        if self.pending==VERSION:self.pending=''
        self.view=None
        self.failed=False
        self.status='Ready to check / 可检查更新'
        if os.environ.pop('MIDWAY_FALLBACK',''):
            self.mode='manual'
            try:write(UPDATES,'mode.txt','manual')
            except OSError:pass
            self.status='Startup failed. Previous version restored. / 新版启动失败，已恢复旧版'
            self.notice(self.status)
        elif self.pending:
            self.status=f'{self.pending} ready / 更新已就绪'
            self.notice(self.status)
        else:root.after(3000,self.startup)

    def startup(self):
        if self.mode!='manual' and not self.pending and not self.running and not self.asset:
            self.run()

    def choose(self,mode):
        try:write(UPDATES,'mode.txt',mode)
        except OSError:
            self.status='Cannot save. Use a writable folder. / 无法保存，请放在可写文件夹'
            self.paint()
            return
        self.mode=mode
        if self.auto_job and mode!='auto':self.cancel.set()
        self.paint()
        if mode=='auto' and not self.running and not self.pending:self.run(bool(self.asset),True)

    def run(self,download=False,automatic=False):
        if self.running or self.pending or (download and not self.asset):return
        self.running=True
        self.failed=False
        self.auto_job=download and automatic
        self.cancel.clear()
        self.downloading=download
        self.block.set() if self.busy() else self.block.clear()
        self.status='Downloading / 下载中' if download else 'Checking GitHub / 正在检查更新'
        self.paint()
        def wait():
            while self.block.is_set():
                if self.cancel.wait(.25):raise InterruptedError()
            if self.cancel.is_set():raise InterruptedError()
        def worker():
            try:
                if download:
                    wait()
                    stage(self.asset,progress=lambda n:self.channel.put(('progress',n)),wait=wait)
                    self.channel.put(('done',self.asset[0]))
                else:self.channel.put(('checked',check()))
            except InterruptedError:self.channel.put(('cancel',None))
            except Exception as exc:self.channel.put(('failed',problem(exc)))
        threading.Thread(target=worker,daemon=True).start()
        self.root.after(100,self.poll)

    def poll(self):
        if self.busy():self.block.set()
        else:self.block.clear()
        while not self.channel.empty():
            key,value=self.channel.get_nowait()
            if key=='progress':
                self.status=f'Downloading / 下载中  {value}%'
                continue
            self.running=False
            self.auto_job=False
            if key=='checked':
                self.asset=value
                if value:
                    self.status=f'{value[0]} available / 发现新版本  ·  {value[2]/1048576:.1f} MB'
                    self.notice(self.status)
                    if self.mode=='auto':
                        self.run(True,True)
                        return
                else:self.status='Up to date / 已是最新版本'
            elif key=='done':
                self.pending=value
                self.status=f'{value} ready / 更新已就绪'
                self.notice(self.status)
            elif key=='cancel':self.status='Cancelled / 已取消'
            else:
                self.failed=True
                self.status=value
                self.asset=None
        self.paint()
        if self.running:self.root.after(150,self.poll)

    def apply_update(self,now):
        if not self.pending or read(UPDATES,'queued')!=self.pending:
            self.status='Update unavailable / 更新不可用'
        elif not now:
            self.on_exit=True
            self.status='Update on exit. Open the same EXE next time.\n退出后更新，下次打开原程序即可。'
            self.notice(self.status)
        elif self.busy():
            self.status='Stop monitoring first. / 请先停止监测。'
        else:
            try:
                if self.restart and self.restart():return
            except OSError:
                self.status='Restart failed. Reopen manually. / 请手动重新打开应用。'
        self.paint()

    def closing(self):
        self.cancel.set()
        if self.on_exit and not self.trial and self.pending==read(UPDATES,'queued'):
            from boot import promote
            try:promote(UPDATES)
            except OSError:pass  # An interrupted handoff is retried by the starter.

    def paint(self):
        if self.view is None or not self.view.winfo_exists():return
        waiting=self.running and self.downloading and self.block.is_set()
        self.label.config(text='Waiting for tracking to stop / 等待监测结束' if waiting else self.status)
        self.action.config(state='disabled' if self.running or self.pending else 'normal',
                           text='Download update 下载更新' if self.asset and not self.pending else 'Check now 立即检查')
        if self.failed:
            self.browser.pack(fill='x',pady=3,before=self.back)
        else:self.browser.pack_forget()
        if self.pending:
            self.defer.config(text='Scheduled\n已安排' if self.on_exit else 'Update on Exit\n退出后更新')
            self.action.pack_forget()
            if not self.choices.winfo_manager():
                self.choices.pack(fill='x',before=self.back)
        for m,b in self.buttons.items():
            b.config(bg='#FA4616' if m==self.mode else '#152B52',fg='#080F25' if m==self.mode else 'white')

    def panel(self,parent,close):
        import tkinter as tk
        from theme import NAVY,WHITE,BLUE,MUTED
        self.view=tk.Frame(parent,bg=NAVY,padx=16,pady=14)
        self.view.pack(fill='both',expand=True)
        def line(text,color=WHITE,size=15):
            t=tk.Label(self.view,text=text,bg=NAVY,fg=color,wraplength=370,justify='left',font=('Segoe UI',-size))
            t.pack(anchor='w',pady=6)
            return t
        def button(text,fn):
            b=tk.Button(self.view,text=text,command=fn,bg=BLUE,fg=WHITE,relief='flat',cursor='hand2',
                        font=('Segoe UI',-15,'bold'),pady=5)
            b.pack(fill='x',pady=3)
            return b
        line('Updates 更新  ·  '+VERSION,WHITE,19)
        line('All You Can Eat 自助餐版' if BUNDLED else 'À La Carte 单点版',MUTED)
        self.buttons={m:button(title,lambda m=m:self.choose(m)) for m,title in [
            ('manual','Manual only 仅手动检查'),('notify','Check at startup 启动时检查'),
            ('auto','Auto-update 自动更新')]}
        line('Auto-update downloads while idle. Reopen the app to apply.\n空闲时自动下载，下次打开应用时生效。',MUTED,14)
        self.label=line(self.status)
        self.action=button('',lambda:self.run(bool(self.asset)))
        self.choices=tk.Frame(self.view,bg=NAVY)
        for now,title in [(True,'Restart Now\n立即重启'),(False,'Update on Exit\n退出后更新')]:
            choice=tk.Button(self.choices,text=title,command=lambda n=now:self.apply_update(n),
                      bg='#FA4616' if now else BLUE,fg='#080F25' if now else WHITE,
                      font=('Segoe UI',-15,'bold'),cursor='hand2',relief='flat')
            choice.pack(side='left',expand=True,fill='both',padx=2)
            if not now:self.defer=choice
        import webbrowser
        self.browser=button('Open releases 打开发布页',lambda:webbrowser.open(WEB+'/latest'))
        self.back=button('Back 返回',close)
        self.paint()
