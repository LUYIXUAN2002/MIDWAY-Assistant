"""Small starter kept in the original installation. No network access here."""
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile

BASE=Path(__file__).resolve().parent.parent
if BASE.parent.name=='.midway-updates' and re.fullmatch(r'\d+\.\d+[a-z]?',BASE.name):
    BASE=BASE.parent.parent
UPDATES=BASE/'.midway-updates'

def version(value):
    m=re.fullmatch(r'([0-9]{1,4})\.([0-9]{1,4})([a-z]?)',value)
    if not m:raise ValueError('Invalid version')
    return int(m[1]),int(m[2]),m[3]

def read(folder,key):
    try:
        text=(folder/key).read_text(encoding='ascii').strip()
        version(text)
        return text
    except (OSError,ValueError):return ''

def write(folder,key,value):
    folder.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=folder,delete=False,encoding='ascii') as f:
        f.write(value)
    os.replace(f.name,folder/key)

def ready():
    """A candidate becomes current only after its window has initialized."""
    marker=os.environ.pop('MIDWAY_TRIAL','')
    if not marker:return
    from theme import VERSION
    if marker==VERSION and read(UPDATES,'pending')==VERSION:
        previous=read(UPDATES,'current')
        if previous!=VERSION:write(UPDATES,'previous',previous)
        write(UPDATES,'current',VERSION)
        write(UPDATES,'pending','')

def promote(folder):
    # Store downloads separately so an earlier trial can exit normally even if
    # another update arrives in the same session (including the 1.03h launcher).
    if not read(folder,'pending') and read(folder,'queued'):
        os.replace(folder/'queued',folder/'pending')
        return True
    return False

def legacy_handoff():
    # 1.03h only knows 'pending'. Re-enter the starter before creating any UI.
    if not os.environ.get('MIDWAY_TRIAL') and promote(UPDATES):
        launch()
        raise SystemExit(0)

def launch(folder=UPDATES,base=BASE):
    promote(folder)
    current=read(folder,'current')
    pending=read(folder,'pending')
    bundled=(base/'Files/Runtime/python.exe').is_file()
    for v in dict.fromkeys((pending,current)):
        if not v:continue
        files=folder/v/'Files'
        trial=v==pending
        env=os.environ.copy()
        env.pop('MIDWAY_TRIAL',None)
        if trial:env['MIDWAY_TRIAL']=v
        exe=files/'Runtime/python.exe' if bundled else Path(sys.executable)
        if bundled and Path(sys.executable).name.lower()=='pythonw.exe':
            exe=exe.with_name('pythonw.exe')
        try:
            if not (files/'app.py').is_file():raise FileNotFoundError()
            result=subprocess.run([str(exe),'-E','-s','-B','app.py'],cwd=files,env=env)
            if not trial and not result.returncode:return
            if trial and read(folder,'current')==v and read(folder,'pending')!=v:
                if result.returncode:raise SystemExit(result.returncode)
                return
        except OSError:pass
        if trial and read(folder,'pending')==v:write(folder,'pending','')
        if not trial:write(folder,'current','')
        os.environ['MIDWAY_FALLBACK']='1'
    os.environ.pop('MIDWAY_TRIAL',None)
    runpy.run_path(str(base/'Files/app.py'),run_name='__main__')

def hide_legacy_console():
    # In-place upgrades still start through the original installation's run.cmd.
    if os.name!='nt' or Path(sys.executable).name.lower()=='pythonw.exe':return
    import ctypes as ct
    kernel=ct.windll.kernel32
    kernel.GetConsoleWindow.restype=ct.c_void_p
    hwnd=kernel.GetConsoleWindow()
    title=ct.create_unicode_buffer(256)
    kernel.GetConsoleTitleW(title,len(title))
    # Leave other applications' terminals alone.
    if hwnd and re.fullmatch(r'(?:Administrator: )?MIDWAY Assistant [0-9]+[.][0-9]+[a-z]?',title.value):
        ct.windll.user32.ShowWindow(ct.c_void_p(hwnd),0)

def main():
    if Path(sys.executable).name.lower()!='pythonw.exe':
        launch()
        return
    # pythonw has no standard streams. Report a failed start instead of silently exiting.
    import ctypes as ct
    with open(os.devnull,'w') as sink:
        if sys.stdout is None:sys.stdout=sink
        if sys.stderr is None:sys.stderr=sink
        try:
            launch()
            return
        except SystemExit as exc:
            if not exc.code:return
        except Exception:pass
        ct.windll.user32.MessageBoxW(None,
            'Startup failed. Extract the entire ZIP to a new folder and try again.\n启动失败。请完整解压到新文件夹后重试。',
            'MIDWAY Assistant',0x10)
        raise SystemExit(1)

if __name__=='__main__':main()
