"""Read the small lower-right gold counter. Reject ambiguous digits."""
import cv2,numpy as np,json
from pathlib import Path
from functools import lru_cache

def area(game):
    h=game['height']
    return dict(left=game['left']+game['width']-round(130*h/1152),
                top=game['top']+round(1098*h/1152),width=round(130*h/1152),height=round(36*h/1152))

def digits(image):
    a=cv2.resize(np.asarray(image),(130,36)).astype(np.int16)
    r,g,b=a.transpose(2,0,1)
    mask=((r>170)&(g>127)&(b<165)&(r-b>80)).astype('uint8')
    boxes=sorted((x,y,w,h) for x,y,w,h,n in cv2.connectedComponentsWithStats(mask)[2][1:] if 13<=h<=23 and 4<=w<=16 and 13<x<110)
    if not boxes or len(boxes)>5:return []
    centers=[x+w/2 for x,y,w,h in boxes]
    if abs((centers[0]+centers[-1])/2-61)>4:return []
    if any(not 12<=v-u<=27 for u,v in zip(centers,centers[1:])):return []
    return [cv2.resize(mask[y:y+h,x:x+w].astype(np.float32),(12,18),interpolation=cv2.INTER_AREA) for x,y,w,h in boxes]

@lru_cache(1)
def templates():
    rows=json.loads(Path(__file__).with_name('digits.json').read_text())
    return [(k,np.array(v,np.float32)/15) for k,v in rows]

def read(image):
    value=''
    for digit in digits(image):
        scores={}
        for k,t in templates():
            scores[k]=min(scores.get(k,1.),float(np.mean(np.abs(t-digit))))
        order=sorted(scores,key=scores.get)
        if scores[order[0]]>.21 or scores[order[1]]-scores[order[0]]<.035:return None
        value+=order[0]
    return int(value) if value else None
