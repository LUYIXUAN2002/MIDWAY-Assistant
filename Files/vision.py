from pathlib import Path
import cv2,numpy as np
glyph=np.load(Path(__file__).with_name('glyph.npy'),allow_pickle=False)
templates=[cv2.resize(glyph,(round(56*s),round(20*s))) for s in (1,.91,1.1,.8,1.2)]
def begin(img):
    roi=img[62:156,350:550].min(2).astype('f')
    if (roi>150).sum()<55:return False
    for g in templates:
        _,v,_,(x,y)=cv2.minMaxLoc(cv2.matchTemplate(roi,g,cv2.TM_CCOEFF_NORMED))
        if v>.565:
            patch=roi[y:y+len(g),x:x+g.shape[1]]
            if patch[g>.7].mean()>148 and patch.std()>19:return True
    # Overexposed recordings can merge the letters into a white strip.
    region=img[62:156,350:550].astype('f')
    purple=(region[:,:,2]-region[:,:,1]>26)&(region[:,:,2]-region[:,:,0]>13)
    if purple.mean()<.12:return False
    for g in templates[:3]:
        h,w=g.shape
        corr=cv2.matchTemplate(roi,cv2.GaussianBlur(g,(0,0),1.7),cv2.TM_CCOEFF_NORMED)
        _,v,_,(x,y)=cv2.minMaxLoc(corr[11:64,33:102])
        x+=33;y+=11
        if v<.51:continue
        strip=roi[y+4:y+h-4,x+4:x+w-4]
        side=purple[y:y+h,x-31:x].mean()+purple[y:y+h,x+w:x+w+31].mean()
        if max((roi[y+4:y+h-4,j:j+13]>195).mean() for j in (x-13,x+w))>.27:continue
        if (strip>195).mean()>.72 and side>.82 and (strip>200).mean(0).min()>.15:return True
    return False

# Only the lettering is used. The image behind it and replay UI can change.
_pause=np.load(Path(__file__).with_name('pause.npy'),allow_pickle=False)
_words=[cv2.resize(_pause,(w,round(w*29/249)),interpolation=cv2.INTER_AREA)
        for w in (109,107,111,104,114,100,119,95,125)]
def pause_score(img):
    band=img[157:216,349:551].min(2)
    if np.count_nonzero(band>140)<45:return 0.
    ink=cv2.convertScaleAbs(cv2.subtract(band,105),alpha=2)
    best=0.
    for word in _words:
        score=cv2.minMaxLoc(cv2.matchTemplate(ink,word,cv2.TM_CCOEFF_NORMED))[1]
        best=max(best,score)
        if best>.68:break
    return best
