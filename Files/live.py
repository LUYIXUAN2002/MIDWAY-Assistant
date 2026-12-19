from theme import BLUE,AMBER,ORANGE
import numpy as np
from rewardmap import CODES,COLORS

def live_data(w):
    # Coordinates are snapshots, never shared mutable arrays.
    moving=w.state=='Tracking'
    pts=w.pos if moving else w.anchor
    grid=w.slots if moving else w.anchor
    grid=grid.reshape(4,6,2)
    rows=grid[:,:,1].mean(1)
    center=grid[:,:,0].mean(1)
    pitches=np.maximum(1,(grid[:,-1,0]-grid[:,0,0])/5)
    y=pts[:,1]
    rx=(pts[:,0]-np.interp(y,rows,center))/np.interp(y,rows,pitches)+2.5
    ry=np.interp(y,rows,np.arange(4))
    ry=np.where(y<rows[0],(y-rows[0])/max(1,rows[1]-rows[0]),ry)
    ry=np.where(y>rows[3],3+(y-rows[3])/max(1,rows[3]-rows[2]),ry)
    cells=[]
    for i,(_,label,amb) in enumerate(w.rewards):
        missing=moving and (w.broken[i] or w.miss[i]>=3)
        weak=amb or (moving and w.doubt[i])
        if missing:label='?'
        cells.append((float(rx[i]),float(ry[i]),CODES[label],COLORS[label],bool(weak)))
    return cells

def paint_live(canvas,cells,width,height):
    canvas.delete('all')
    dx,dy=width/6,height/4
    for i in range(24):
        x,y=(i%6+.5)*dx,(i//6+.5)*dy
        canvas.create_oval(x-2,y-2,x+2,y+2,fill=ORANGE,outline='')
    for a,b,code,color,weak in cells:
        x=min(width-dx*.42,max(dx*.42,(a+.5)*dx))
        y=min(height-dy*.4,max(dy*.4,(b+.5)*dy))
        canvas.create_rectangle(x-dx*.41,y-dy*.39,x+dx*.41,y+dy*.39,fill=BLUE,outline=AMBER if weak else '#5376FF',width=2 if weak else 1)
        canvas.create_text(x,y,text=code,fill=color,font=('Segoe UI',-max(10,int(min(dy*.48,dx*.41))),'bold'))
