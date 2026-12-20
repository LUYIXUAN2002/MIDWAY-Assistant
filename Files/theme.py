from PIL import Image
from pathlib import Path
from functools import lru_cache
NAME='MIDWAY Assistant'
VERSION='1.03x'
TITLE=f'{NAME} {VERSION} · 迷乱奇境助手'
BLUE='#0021A5'
ORANGE='#FA4616'
NAVY='#091631'
TILE='#152B52'
INK='#080F25'
WHITE='#FFFFFF'
MUTED='#CDDEFF'
AMBER='#FFBF38'

ICON = Path(__file__).resolve().with_name('MIDWAY Assistant.ico')

@lru_cache(maxsize=12)
def mark(size=64):
    with Image.open(ICON) as icon:
        return icon.convert('RGBA').resize((size,size),Image.Resampling.LANCZOS)
