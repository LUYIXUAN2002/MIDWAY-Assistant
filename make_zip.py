from Files.maintenance import manifest
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import re

version=re.search(r"VERSION='([^']+)'",Path('Files/theme.py').read_text(encoding='utf8'))[1]
with ZipFile(f'MIDWAY-Assistant-{version}-Windows.zip','w',ZIP_DEFLATED) as z:
    # The repository links stay on the previous release while Windows tests run.
    guide=Path('README.md').read_text(encoding='utf8')
    guide=re.sub(r'releases/download/v[^/]+/MIDWAY-Assistant-[^/]+?-Windows-x64.zip',
                 f'releases/download/v{version}/MIDWAY-Assistant-{version}-All-You-Can-Eat-Windows-x64.zip',guide)
    guide=re.sub(r'releases/download/v[^/]+/MIDWAY-Assistant-[\d.]+[a-z]-Windows.zip',
                 f'releases/download/v{version}/MIDWAY-Assistant-{version}-Windows.zip',guide)
    guide=re.sub(r'需安装 Python · [\d.]+[a-z] ·',f'需安装 Python · {version} ·',guide)
    z.writestr('README.md',guide)
    for f in ['START-HERE.txt','Antiques.html','MIDWAY Assistant.exe','docs/all-you-can-eat.svg','docs/a-la-carte.svg']:
        z.write(f)
    for f in sorted(Path('Files').iterdir()):
        if f.is_file() and f.suffix in {'.py','.npy','.npz','.json','.txt','.ico','.cmd'}:
            z.write(f)
with ZipFile(f'MIDWAY-Assistant-{version}-Windows.zip','a',ZIP_DEFLATED) as z:
    manifest(z)
