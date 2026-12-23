# Zuschnitte: Kachel 960x672 (10:7) und Kopfbild 1600x660, WebP + JPG für Link-Vorschau
import cv2,numpy as np
A='/home/claude/art/';O='/home/claude/web2/'
R={ # Quelle, Kachel (x,y,Breite), Kopfbild (x,y,Breite)
 'schlaf':(O+'schlaf.jpg',(180,0,1600),(0,140,1800)),'gruebeln':(O+'gruebeln.jpg',(150,0,1600),(60,130,1740)),'angst':(O+'angst.jpg',(120,0,1600),(0,40,1800)),'gefuehle':(O+'gefuehle.jpg',(100,0,1600),(0,190,1800)),
 'stress':(A+'forest.jpg',(110,0,1370),(120,372,1350)),'skills':(None,(1010,0,1238),(560,0,2100)),'achtsamkeit':(A+'zen.jpg',(300,470,1080),(30,560,1520)),
 'werte':(A+'sill.jpg',(20,1190,1500),(20,1345,1548)),'lebenslinie':(A+'leben.jpg',(1296,0,734),(1000,0,1200))}
for n,(p,k,b) in R.items():
    im=cv2.imread(p or '/home/claude/quellen/tools/feinschliff/bilder/see.jpg'); H,W=im.shape[:2]
    for t,(x,y,w),(tw,th) in(('k',k,(960,672)),('w',b,(1600,660))):
        h=round(w*th/tw); assert x+w<=W and y+h<=H,(n,t,x+w,W,y+h,H); q=cv2.resize(im[y:y+h,x:x+w],(tw,th),interpolation=cv2.INTER_AREA if w>tw else cv2.INTER_CUBIC); cv2.imwrite(f'{O}b/{n}-{t}.webp',q,[64,82]); 
        if t=='w': cv2.imwrite(f'{O}b/{n}.jpg',cv2.resize(q[:,170:1430],(1200,628),interpolation=cv2.INTER_AREA),[1,80])
im=cv2.imread(O+'kompass.jpg'); 
cv2.imwrite(O+'b/kompass-w.webp',cv2.resize(im,(1920,896),interpolation=cv2.INTER_AREA),[64,82]); cv2.imwrite(O+'b/kompass-k.webp',cv2.resize(im[:,1000:2400][:, :],(1000,800),interpolation=cv2.INTER_AREA),[64,82]); cv2.imwrite(O+'b/kompass.jpg',cv2.resize(im[:,300:2400],(1200,640),interpolation=cv2.INTER_AREA)[6:634],[1,80])
q=im[560-440:560+440,1760-440:1760+440].copy(); Y,X=np.mgrid[0:880,0:880]; a=np.clip(428-np.hypot(X-440,Y-440)+.5,0,1)*255; q=np.dstack([q,a.astype(np.uint8)])[8:872,8:872]; cv2.imwrite(O+'b/kompass-frei.webp',cv2.resize(q,(640,640),interpolation=cv2.INTER_AREA),[64,84])
