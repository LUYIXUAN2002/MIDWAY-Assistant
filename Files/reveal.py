from grid import *
def measure(im,p):
    pitch=np.repeat(np.diff(p[:,0].reshape(4,6),axis=1).mean(1),6)
    scale=pitch/95
    # The reward is projected slightly outwards from the pedestal.
    x,y=p.T
    x=x+(x-450)*.049+np.maximum(x-640,0)*.07
    y=y-(17-6*(r==3))*scale
    u,v=np.mgrid[-17:16,-22:23]
    X=(x[:,None,None]+scale[:,None,None]*v).round().astype(int)
    Y=(y[:,None,None]+scale[:,None,None]*u).round().astype(int)
    t=im[Y.clip(0,505),X.clip(0,899)]
    R,G,B=t.astype('i').transpose(3,0,1,2)
    def count(a):return a.sum((1,2))
    bright=(R>217)&(G>210)&(B>164)
    blue=(B>R+29)&(B>G+15)&(B>180)&(G>127)&(R<177)
    red=(R>150)&(G<R-37)&(B<126)
    blow=(im[120:430:3,200:800:3,0]>251).mean()>.04
    if blow:
        bright=(R>240)&(G>226)&(B>186)
        blue=(B>210)&(G>100)&(R<174)&(B>R+60)&(B>G+28)
        red=(R>202)&(G<156)&(B<105)
        blue=blue&(cv2.dilate(bright.astype("B").transpose(1,2,0),np.ones((9,9),"B")).transpose(2,0,1)>0)
    area=[]
    for mask in bright:
        _,_,stats,centers=cv2.connectedComponentsWithStats(mask.astype("B"))
        groups=[w*h*.55+n*.45 for (_,_,w,h,n),(x0,y0) in zip(stats[1:],centers[1:]) if y0<29 and n>6 and n>.38*w*h]
        area.append(max(groups,default=0))
    warm=count((R>226)&(G>193)&(B>120))
    return np.stack([area,count(blue),count(red),warm,np.full(24,blow)],1)
def identify(history):
    v=np.array(history)
    sizes=np.median(v[:,:,0],0)
    hdr=v[:,:,4].mean()>.5
    blue=np.percentile(v[:,:,1],88 if hdr else 65,axis=0)
    red=np.percentile(v[:,:,2],60,axis=0)
    out=[]
    for i,z in enumerate(sizes):
        if red[i]>55:label,weak='Heart',red[i]<90
        elif blue[i]>(40 if hdr else 23) or (z<16 and np.percentile(v[:,i,1],85)>18):label,weak='book',blue[i]<39
        elif z<8 and np.median(v[:,i,3])<55:label,weak='?',True
        else:label,weak=('goldB' if z>=188 else 'goldS'),abs(z-188)<48 or z<35
        out.append((None,label,weak or len(v)<3))
    return out
