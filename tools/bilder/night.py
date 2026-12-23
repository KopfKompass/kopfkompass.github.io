from lib import *
W,H,s=794,1123,2; w,h=W*s,H*s
Y,X=np.mgrid[0:h,0:w].astype(np.float32); X/=s; Y/=s
im=vgrad(w,h,[(k*s,c) for k,c in((0,'#fff6d8'),(250,'#ffe9ae'),(395,'#ffd08a'),(505,'#fbae86'),(585,'#e98f92'),(645,'#7a56a5'),(735,'#43398a'),(860,'#1f2560'),(1010,'#131a4a'))])
n=noise(w,h,90,5,2,7); n2=noise(w,h,40,4,5,9)
c=ss(.54,.74,n)*np.exp(-((Y-420)/200)**2)*.5; im=im*(1-c[...,None])+c[...,None]*hx('#fff4d6')
c=ss(.52,.72,n2)*np.exp(-((Y-615)/70)**2)*.55; im=im*(1-c[...,None])+c[...,None]*hx('#f7a79a')
rn=random.Random(3); S,c=surf(W,H)
for k in range(330):
    y=640+300*rn.random()**.7; x=rn.uniform(0,W); q=ss(640,800,y); r=rn.choice([.5,.6,.8,1.1]); c.set_source_rgba(1,.97,.86,float(q)*rn.uniform(.3,.9)); c.arc(x,y,r,0,7); c.fill()
over(im,S)
# Lauf von Sonne und Mond
ST=[(100,318,34,'sun'),(84,430,31,'low'),(88,540,29,'set'),(84,654,24,'cres'),(100,764,37,'moon')]
def glow(x,y,r,col,a): 
    global im; d=np.hypot(X-x,Y-y); im=1-(1-np.clip(im,0,1))*(1-(np.exp(-(d/r)**1.25)*a)[...,None]*hx(col))
P=spline([(150,200)]+[(x,y) for x,y,_,_ in ST]+[(150,900)],20); S,c=surf(W,H); 
for k in range(0,len(P)-1): c.set_source_rgba(1,1,1,.75); c.set_line_width(2.2); c.set_dash([1,7]); c.set_line_cap(1)
poly(c,P[8:-6]); c.stroke(); over(im,S)
glow(100,318,60,'#fff3b0',.8); glow(84,430,62,'#ffe08a',.7); glow(88,540,56,'#ffd08a',.6); glow(84,654,36,'#c9b4ff',.22); glow(100,764,78,'#aab4ff',.36)
cr=noise(w,h,18,4,9)
for x,y,r,k in ST:
    u=(X-x)/r; v=(Y-y)/r; d=np.sqrt(u*u+v*v); a=1-ss(1-.03,1.0,d)
    z=np.sqrt(np.clip(1-d*d,0,1))
    if k in('sun','low','set'):
        A,B={'sun':('#ffe169','#f6ab1c'),'low':('#ffc84e','#ef7f22'),'set':('#ff9d57','#d9482f')}[k]; t=(z**.6)[...,None]; col=hx(B)*(1-t)+hx(A)*t
        if k=='set': a=a*(1-ss(.18,.2,v))
    elif k=='cres':
        d2=np.hypot(X-x-11,Y-y+7)/(r*.86); a=a*ss(.98,1.02,d2); col=np.ones_like(im)*hx('#fff0c2')
    else:
        l=np.clip((-.45*u-.4*v+.8*z)*1.05+.12,0,1)[...,None]; col=(hx('#7f86b8')*(1-l)+hx('#fffbe9')*l)*(1-.16*ss(.55,.7,cr))[...,None]
        for qx,qy,qr in((-.3,-.25,.2),(.25,.1,.26),(-.15,.42,.15),(.4,-.4,.12),(-.55,.15,.1),(.05,-.55,.09)):
            dd=np.hypot(u-qx,v-qy)/qr; col=col*(1-.10*(1-ss(.8,1,dd)))[...,None]+(.07*np.exp(-((dd-1)/.12)**2)*((u-qx)+(v-qy)>0))[...,None]
    im=im*(1-a[...,None])+col*a[...,None]
S,c=surf(W,H); c.set_source_rgba(1,.95,.8,.9); c.set_line_width(1.6)
for q,l in((560-4,34),(560+2,22)): pass
over(im,S)
# Hügel
xs=np.linspace(-5,W+5,400)
def ridge(b,a,sd,f): 
    r=random.Random(sd); ph=[r.uniform(0,6.3) for _ in range(5)]; return b-a*sum(np.sin(xs/W*f*(q+1)+ph[q])/(q+1.3) for q in range(5))
def pine(c,x,y,hh,col,r):
    c.set_source_rgb(*rgb(col)); c.rectangle(x-hh*.02,y-hh*.1,hh*.04,hh*.12); c.fill(); n=9; L=[];R=[]
    for k in range(n): t=(k+.6)/n; ww=hh*.21*t**.9*r.uniform(.85,1.1); yy=y-hh+hh*.93*t; L+=[(x-ww*.45,yy-hh*.05),(x-ww,yy)]; R+=[(x+ww*.45,yy-hh*.05),(x+ww,yy)]
    poly(c,[(x,y-hh)]+L+R[::-1],1); c.fill()
for i,(b,a,col,col2) in enumerate(((918,16,'#3a3a86','#2a2c6c'),(952,14,'#292d6c','#1d2258'),(986,12,'#1c2256','#141a46'))):
    y=ridge(b,a,i+3,3.2+i); S,c=surf(W,H); r=random.Random(i+9)
    for k in range((38,30,22)[i]): 
        x=r.uniform(0,W); 
        if i==2 and 470<x<720: continue
        pine(c,x,float(np.interp(x,xs,y))+3,r.uniform(20,40)+i*12,mix(col,col2,.3),r)
    g=cairo.LinearGradient(0,b-20,0,b+90); g.add_color_stop_rgb(0,*rgb(col)); g.add_color_stop_rgb(1,*rgb(col2)); c.move_to(-5,H+9); [c.line_to(p,q) for p,q in zip(xs,y)]; c.line_to(W+5,H+9); c.close_path(); c.set_source(g); c.fill(); over(im,S)
    f=np.exp(-((Y-(b+34))/22)**2)*.10; im=im*(1-f[...,None])+f[...,None]*hx('#8f93d6')
# Haus
S,c=surf(W,H); X0,Y0=560,902
def q(p,col): poly(c,p,1); c.set_source_rgb(*rgb(col)); c.fill()
g=cairo.LinearGradient(X0,0,X0+76,0); g.add_color_stop_rgb(0,*rgb('#5a5aa8')); g.add_color_stop_rgb(1,*rgb('#3f418c')); poly(c,[(X0,Y0+34),(X0+38,Y0+2),(X0+76,Y0+34),(X0+76,Y0+92),(X0,Y0+92)],1); c.set_source(g); c.fill()
q([(X0+76,Y0+34),(X0+140,Y0+30),(X0+140,Y0+86),(X0+76,Y0+92)],'#2c2f70')
q([(X0+38,Y0-4),(X0+106,Y0-6),(X0+148,Y0+33),(X0+80,Y0+37)],'#7a4a70'); q([(X0+38,Y0-4),(X0-8,Y0+36),(X0-5,Y0+41),(X0+38,Y0+4),(X0+80,Y0+41),(X0+83,Y0+37)],'#a05c74')
q([(X0+104,Y0-22),(X0+116,Y0-22),(X0+116,Y0+8),(X0+104,Y0+0)],'#5d3d66')
for k in range(7): c.set_source_rgba(1,1,1,.05); c.set_line_width(1); c.move_to(X0+46+k*9,Y0+3+0*k); c.line_to(X0+86+k*9.2,Y0+36); c.stroke()
def win(x,y,a,b,sk=0):
    g=cairo.RadialGradient(x+a/2,y+b*.6,1,x+a/2,y+b*.6,b); g.add_color_stop_rgb(0,1,.93,.62); g.add_color_stop_rgb(1,.98,.68,.25); poly(c,[(x,y),(x+a,y+sk),(x+a,y+b+sk),(x,y+b)],1); c.set_source(g); c.fill(); c.set_source_rgb(*rgb('#3a2a4a')); c.set_line_width(1.5); c.move_to(x+a/2,y+sk/2); c.line_to(x+a/2,y+b+sk/2); c.move_to(x,y+b/2); c.line_to(x+a,y+b/2+sk); c.stroke()
win(X0+27,Y0+44,22,24); win(X0+94,Y0+48,20,18,-1.6)
g=None; c.rectangle(X0+53,Y0+62,15,30); c.set_source_rgb(*rgb('#6b3f56')); c.fill()
over(im,S); glow(X0+38,Y0+56,34,'#ffb84a',.42); glow(X0+104,Y0+57,26,'#ffb84a',.30); glow(X0+40,Y0+100,46,'#ffb84a',.16)
S,c=surf(W,H); r=random.Random(2)
for x,hh in((520,74),(722,92),(748,66),(500,50)): pine(c,x,1000,hh,'#10153c',r)
y=ridge(1000,5,12,3); c.move_to(-5,H+9); [c.line_to(p,q_) for p,q_ in zip(xs,y)]; c.line_to(W+5,H+9); c.close_path(); g=cairo.LinearGradient(0,990,0,H); g.add_color_stop_rgb(0,*rgb('#151b48')); g.add_color_stop_rgb(1,*rgb('#0e1236')); c.set_source(g); c.fill(); over(im,S)
im+=(np.random.default_rng(1).normal(0,.006,(h,w,1))).astype(np.float32)
save('night.jpg',im,88)
