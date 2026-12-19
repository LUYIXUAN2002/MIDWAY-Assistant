"""Regenerate hero-name descriptors with Pillow. Only needed to update the roster."""
from hero_reader import features
from inventory import NAMES
from PIL import Image,ImageFont,ImageDraw
import numpy as np
from pathlib import Path

def render(text,font,spacing):
    canvas=Image.new('L',(700,60))
    d=ImageDraw.Draw(canvas)
    x=2.
    for ch in text.upper():
        d.text((round(x),1),ch,font=font,fill=255)
        x+=font.getlength(ch)+spacing
    return canvas.crop(canvas.getbbox())

def build():
    fonts=['/usr/share/fonts/truetype/artifacts/lato/Lato_700Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc']
    rows=[]
    for j,path in enumerate(fonts):
        zh=j>=3
        f=ImageFont.truetype(path,28,index=2 if zh else 0)
        for i in range(10,41):
            for gap in ([0,3,6] if zh else [0,2,4,6,8]):
                im=render(NAMES[i][int(zh)],ImageFont.truetype(path,24,index=2) if zh and i==21 and gap==3 else f,gap)
                for h in ((7,10,11,13,14,15) if zh and i==21 else (7,10,14)):
                    a=im.resize((round(im.width*h/im.height),h),Image.Resampling.LANCZOS)
                    ratio,vec=features(np.asarray(a))
                    rows.append((i,ratio,vec))
                    if zh and i==21:
                        for brightness in (180,210,245):
                            scaled=np.clip((np.asarray(a,dtype=float)*brightness/255-48)*1.5,0,255)
                            rows.append((i,*features(scaled)))
    ids,aspect,vectors=zip(*rows)
    np.savez_compressed(Path(__file__).with_name('hero_names.npz'),ids=ids,aspect=aspect,vectors=np.clip(np.rint(np.array(vectors)*420),-127,127).astype(np.int8))
if __name__=='__main__':build()
