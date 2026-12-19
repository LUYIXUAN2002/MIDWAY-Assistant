from theme import BLUE,AMBER,ORANGE,TILE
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
    dx,dy=width/6,height/4
    if not getattr(canvas,'tiles',None):
        canvas.delete('all')
        canvas.tiles=[]
        for _ in cells:
            box=canvas.create_rectangle(0,0,0,0,fill=TILE)
            label=canvas.create_text(0,0,font=('Segoe UI',-max(15,int(min(dy*.50,dx*.43))),'bold'))
            canvas.tiles.append((box,label))
        canvas.previous=[None]*len(cells)
    for i,cell in enumerate(cells):
        if cell==canvas.previous[i]:continue
        a,b,code,color,weak=cell
        box,label=canvas.tiles[i]
        x=min(width-dx*.45,max(dx*.45,(a+.5)*dx))
        y=min(height-dy*.44,max(dy*.44,(b+.5)*dy))
        canvas.coords(box,x-dx*.44,y-dy*.43,x+dx*.44,y+dy*.43)
        canvas.coords(label,x,y)
        if canvas.previous[i] is None or canvas.previous[i][2:]!=cell[2:]:
            canvas.itemconfigure(box,outline=AMBER if weak else '#5076B4',width=2 if weak else 1)
            canvas.itemconfigure(label,text=code,fill=color)
        canvas.previous[i]=cell
