from Files.maintenance import manifest,MANIFEST
from pathlib import Path
import sys, zipfile
base=Path(sys.argv[1])
packages=Path(sys.argv[2])
with zipfile.ZipFile("MIDWAY-Assistant-1.03s-Windows.zip") as app, zipfile.ZipFile("MIDWAY-Assistant-1.03s-All-You-Can-Eat-Windows-x64.zip","w",zipfile.ZIP_DEFLATED) as out:
    for n in app.namelist():
        if n==MANIFEST:continue
        data=app.read(n)
        if n=='README.md':
            data=b"**All You Can Eat edition / "+'自助餐版** — Python included / 已内置 Python。\n\n'.encode()+data
        out.writestr(n,data)
    for root,folder in [(base,'Files/Runtime/'),(packages,'Files/Runtime/Lib/site-packages/')]:
        for f in sorted(root.rglob('*')):
            rel=f.relative_to(root)
            if not f.is_file() or '__pycache__' in rel.parts or f.suffix in ('.pyc','.whl'):continue
            if root==base:
                if rel.parts[0] not in ('DLLs','Lib','tcl','python.exe','pythonw.exe','LICENSE.txt') and f.suffix.lower()!='.dll':continue
                if 'site-packages' in rel.parts:continue
            elif rel.parts[0]=='bin':continue
            out.write(f,folder+rel.as_posix())
    for n in ['python.exe','pythonw.exe','python312.dll','Lib/encodings/__init__.py','DLLs/_tkinter.pyd','tcl/tcl8.6/init.tcl','tcl/tk8.6/tk.tcl','Lib/site-packages/cv2/cv2.pyd','Lib/site-packages/mss/__init__.py','Lib/site-packages/PIL/Image.py','Lib/site-packages/numpy/__init__.py']:
        assert 'Files/Runtime/'+n in out.namelist(),n
with zipfile.ZipFile("MIDWAY-Assistant-1.03s-All-You-Can-Eat-Windows-x64.zip","a",zipfile.ZIP_DEFLATED) as out:
    manifest(out)
