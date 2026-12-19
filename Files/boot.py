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
        write(UPDATES,'current',VERSION)
        write(UPDATES,'pending','')

def launch(folder=UPDATES,base=BASE):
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
        try:
            if not (files/'app.py').is_file():raise FileNotFoundError()
            result=subprocess.run([str(exe),'-E','-s','-B','app.py'],cwd=files,env=env)
            if not trial and not result.returncode:return
            if trial and read(folder,'current')==v and not read(folder,'pending'):
                if result.returncode:raise SystemExit(result.returncode)
                return
        except OSError:pass
        if trial and read(folder,'pending')==v:write(folder,'pending','')
        if not trial:write(folder,'current','')
        os.environ['MIDWAY_FALLBACK']='1'
    os.environ.pop('MIDWAY_TRIAL',None)
    runpy.run_path(str(base/'Files/app.py'),run_name='__main__')

if __name__=='__main__':launch()
