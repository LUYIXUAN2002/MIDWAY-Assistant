"""Locate HUD health/mana bar pairs in a normalized frame."""
import numpy as np
import cv2

def bars(img):
    roi=img[36:428,110:890]
    green=cv2.inRange(roi,(39,48,0),(220,241,84))
    blue=cv2.inRange(roi,(0,27,62),(142,190,255))
    r,g,b=cv2.split(roi)
    green[(cv2.subtract(g,r)<3)|(cv2.subtract(g,b)<36)]=0
    blue[(cv2.subtract(b,g)<25)|(cv2.subtract(b,r)<45)]=0
    # Require an elongated bar with a second bar immediately below it.
    green=cv2.morphologyEx(green,cv2.MORPH_CLOSE,np.ones((1,4),'B'))
    green=cv2.morphologyEx(green,cv2.MORPH_OPEN,np.ones((1,25),'B'))
    found=[]
    for piece in cv2.findContours(green,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]:
        x,y,w,h=cv2.boundingRect(piece)
        if not (28<=w<=77 and 2<=h<=8):continue
        strip=blue[y+h:y+h+6,x:x+w]
        if strip.size and (strip.sum(1).max()>255*10):
            found.append((110+x+w/2,36+y+h/2))
    return found

def covered(points,centers):
    if not centers:return np.zeros(len(points),bool)
    dx,dy=(points[:,None]-np.array(centers)).transpose(2,0,1)
    return ((abs(dx)<39)&(dy>=-20)&(dy<79)).any(1)
