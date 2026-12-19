"""Only prune intact, manifest-matched releases owned by this installation."""
import hashlib
import json
import os
from pathlib import Path
import re
if __package__:
    from .boot import read, version
else:
    from boot import read, version

MANIFEST='Files/release-files.json'

def manifest(z):
    # Called by the packager, before creating either release.
    records={n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n!=MANIFEST}
    z.writestr(MANIFEST,json.dumps(records,separators=(',',':')))

def linked(p):
    return p.is_symlink() or getattr(p,'is_junction',lambda:False)()

def intact(root):
    if linked(root) or not root.is_dir():return False
    files=set()
    for here,dirs,names in os.walk(root):
        for name in dirs+names:
            if linked(Path(here)/name):return False
        files.update((Path(here)/name).relative_to(root).as_posix() for name in names)
    if MANIFEST not in files or '.midway-managed' not in files:return False
    if not re.fullmatch('[a-f0-9]{64}',(root/'.midway-managed').read_text('ascii')):return False
    data=json.loads((root/MANIFEST).read_text('utf8'))
    if not isinstance(data,dict) or not {'Files/app.py','Files/boot.py','Files/theme.py'}<=data.keys():return False
    if files!=set(data)|{MANIFEST,'.midway-managed'}:return False
    for name,expected in data.items():
        with (root/name).open('rb') as stream:
            if hashlib.file_digest(stream,'sha256').hexdigest()!=expected:return False
    return True

def prune(folder,current):
    if not folder.is_dir() or linked(folder) or read(folder,'current')!=current:return
    prior=read(folder,'previous')
    for path in folder.iterdir():
        try:
            if version(path.name)>=version(current) or path.name==prior:continue
            if path.name in (read(folder,'pending'),read(folder,'queued')):continue
            if not intact(path):continue
            if read(folder,'current')!=current or read(folder,'previous')!=prior:return
            # Only touch the exact files listed by the distribution. Never recursively
            # delete a user's folder or new files added since verification.
            names=json.loads((path/MANIFEST).read_text('utf8'))
            for name in names:
                rel=Path(name)
                if rel.anchor or '..' in rel.parts:raise ValueError()
                (path/rel).unlink()
            (path/MANIFEST).unlink()
            (path/'.midway-managed').unlink()
            for here,_,_ in os.walk(path,topdown=False):Path(here).rmdir()
        except (ValueError,OSError,TypeError):continue
