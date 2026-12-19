from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
with ZipFile('MIDWAY-Assistant-1.03e-Windows.zip','w',ZIP_DEFLATED) as z:
    for f in ['START-HERE.txt','README.md','Antiques.html','MIDWAY Assistant.exe','docs/download-windows.svg']:
        if f=='README.md' and '1.03d' in Path(f).read_text(encoding='utf8').splitlines()[0]:
            guide=Path(f).read_text(encoding='utf8').replace('1.03d','1.03e',7).replace('raw/refs/heads/main/MIDWAY-Assistant-1.03e','releases/download/v1.03e/MIDWAY-Assistant-1.03e')
            z.writestr(f,guide)
        else:z.write(f)
    for f in sorted(Path('Files').iterdir()):
        if f.is_file() and f.suffix in {'.py','.npy','.npz','.json','.txt','.ico','.cmd'}:
            if f=='README.md' and '1.03d' in Path(f).read_text(encoding='utf8').splitlines()[0]:
            guide=Path(f).read_text(encoding='utf8').replace('1.03d','1.03e',7).replace('raw/refs/heads/main/MIDWAY-Assistant-1.03e','releases/download/v1.03e/MIDWAY-Assistant-1.03e')
            z.writestr(f,guide)
        else:z.write(f)
