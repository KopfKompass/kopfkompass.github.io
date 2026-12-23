# Bilder für die Website: Nacht, Knäuel
from lib import *
import re,sys
O='/home/claude/web2/'
W,H,s=900,560,2
src=open('night.py').read().replace('W,H,s=794,1123,2; w,h=W*s,H*s','w,h=W*s,H*s')
a=src.index('n=noise(w,h,90'); b=src.index('ST=[(100'); 
Y,X=np.mgrid[0:H*s,0:W*s].astype(np.float32)/s; w,h=W*s,H*s
im=vgrad(w,h,[(0,'#2a2f7c'),(150*s,'#4a4197'),(265*s,'#8a5fae'),(345*s,'#e2919a'),(405*s,'#fbc08d'),(470*s,'#ffd9a0'),(560*s,'#ffd9a0')])
n=noise(w,h,90,5,2,7); n2=noise(w,h,40,4,5,9)
c=ss(.52,.72,n2)*np.exp(-((Y-320)/60)**2)*.6; im=im*(1-c[...,None])+c[...,None]*hx('#ffb9a0')
c=ss(.5,.72,n)*np.exp(-((Y-215)/80)**2)*.35; im=im*(1-c[...,None])+c[...,None]*hx('#b98cc8')
rn=random.Random(3); S,c=surf(W,H)
for k in range(260):
    y=300*rn.random()**1.3; x=rn.uniform(0,W); r=rn.choice([.7,.8,1.1,1.6]); c.set_source_rgba(1,.97,.86,(1-ss(150,300,y))*rn.uniform(.35,1)); c.arc(x,y,r,0,7); c.fill()
def funkel(x,y,r):
    c.move_to(x,y-r); 
    for q in range(4): a=-math.pi/2+(q+1)*math.pi/2; c.curve_to(x+math.cos(a-math.pi/2)*r*.12,y+math.sin(a-math.pi/2)*r*.12,x+math.cos(a)*r*.12,y+math.sin(a)*r*.12,x+math.cos(a)*r,y+math.sin(a)*r)
    c.set_source_rgba(1,.96,.8,.95); c.fill()
for p in((128,96,13),(610,62,10),(792,150,14),(505,170,8),(235,205,8)): funkel(*p)
over(im,S)
def glow(x,y,r,col,a):
    global im; d=np.hypot(X-x,Y-y); im=1-(1-np.clip(im,0,1))*(1-(np.exp(-(d/r)**1.25)*a)[...,None]*hx(col))
# Mondsichel
x,y,r=372,190,96; glow(x-10,y,190,'#ffe9b0',.42); u=(X-x)/r; v=(Y-y)/r; d=np.sqrt(u*u+v*v); m=1-ss(1-.012,1.0,d); d2=np.hypot(X-x-46,Y-y+26)/(r*.86); m*=ss(.985,1.01,d2)
l=np.clip(.62-.38*u*.8-.25*v,0,1.1)[...,None]; col=hx('#e79a2c')*(1-l)+hx('#fff0b4')*l; cr=noise(w,h,22,4,9); col=col*(1-.10*ss(.5,.7,cr))[...,None]
for qx,qy,qr in((-.72,.05,.13),(-.5,.52,.17),(-.1,.78,.12),(-.6,-.42,.09),(.32,.84,.07)):
    dd=np.hypot(u-qx,v-qy)/qr; col=col*(1-.13*(1-ss(.8,1,dd)))[...,None]+(.10*np.exp(-((dd-1)/.12)**2)*((u-qx)+(v-qy)>0))[...,None]
im=im*(1-m[...,None])+col*m[...,None]
i=src.index('xs=np.linspace'); body=src[i:src.index("im+=(np.random")]
D=1010-485-0  # Landschaft nach oben schieben
body=body.replace('np.linspace(-5,W+5,400)','np.linspace(-5,W+5,400)').replace('((918,16','((%d,20'%(918-D+8)).replace('(952,14','(%d,16'%(952-D+4)).replace('(986,12','(%d,12'%(986-D)).replace("X0,Y0=560,902","X0,Y0=620,%d"%(902-D)).replace('470<x<720','540<x<800').replace('((520,74),(722,92),(748,66),(500,50))','((575,84),(800,104),(832,76),(548,58),(60,96),(98,70))').replace('pine(c,x,1000,hh','pine(c,x,%d,hh'%(1000-D)).replace('ridge(1000','ridge(%d'%(1000-D)).replace('LinearGradient(0,990','LinearGradient(0,%d'%(990-D))
exec(body)
im+=(np.random.default_rng(1).normal(0,.006,(h,w,1))).astype(np.float32); save(O+'schlaf.jpg',im,92)

# Knäuel
src=open('yarn.py').read(); i=src.index("rn=random.Random(12)"); j=src.index('# Faden: Knäuel'); im=np.ones((h,w,3),np.float32)
code=src[i:j].replace('BX,BY,BR=628,176,112','BX,BY,BR=606,268,178'); exec(code)
k0=spline([(735,405),(720,470),(640,498),(520,486),(420,440),(352,372),(330,290),(296,214),(222,176),(142,200),(110,276),(140,350),(216,372),(278,326),(272,258),(216,236),(172,270),(186,318),(228,316),(238,284)],22)
S,c=surf(W,H); thread(c,k0,11)
S0,c0=surf(W,H); poly(c0,k0); c0.set_line_width(10); c0.set_source_rgb(0,0,0); c0.stroke(); shadow(S0,5,7,4,.42); over(im,S)
S0,c0=surf(W,H); c0.save(); c0.translate(BX+14,BY+BR*1.0); c0.scale(1,.17); c0.arc(0,0,BR*.98,0,7); c0.restore(); c0.fill(); shadow(S0,8,2,14,.6)
S0,c0=surf(W,H); c0.arc(BX,BY,BR*.95,0,7); c0.fill(); shadow(S0,12,14,20,.30)
S,c=surf(W,H); c.arc(BX,BY,BR*.86,0,7); c.set_source_rgb(*rgb('#4a160c')); c.fill(); thread(c,pts,12.5,zs); over(im,S)
bg=vgrad(w,h,[(0,'#f9d9b4'),(h,'#f4c79c')]); g=np.exp(-(((X-300)/420)**2+((Y-200)/300)**2))[...,None]*.5; bg=bg*(1-g)+hx('#ffeed6')*g; bg*=(.985+.03*noise(w,h,7,2,3))[...,None]
save(O+'gruebeln.jpg',im*bg,92)
