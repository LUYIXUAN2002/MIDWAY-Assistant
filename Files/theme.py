from PIL import Image
from pathlib import Path
from functools import lru_cache
NAME='SHUFFLE-Traker'
VERSION='1.01b'
TITLE=f'{NAME} {VERSION}'
BLUE='#0021A5'
ORANGE='#FA4616'
NAVY='#06143A'
INK='#080F25'
WHITE='#FFFFFF'
MUTED='#CFDDFF'
AMBER='#FFBF38'

ICON = Path(__file__).resolve().with_name('SHUFFLE-Traker.ico')

@lru_cache(maxsize=12)
def mark(size=64):
    with Image.open(ICON) as icon:
        return icon.convert('RGBA').resize((size,size),Image.Resampling.LANCZOS)
