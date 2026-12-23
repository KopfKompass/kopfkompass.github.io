# Rauchmelder mit Toaster; Karte mit Kompass; Gefühlsrad; Ausschnitte
from lib import *
O='/home/claude/web2/'; W,H,s=900,560,2; w,h=W*s,H*s; Y,X=np.mgrid[0:h,0:w].astype(np.float32)/s
def lg(c,x0,y0,x1,y1,st):
    g=cairo.LinearGradient(x0,y0,x1,y1); [g.add_color_stop_rgba(p,*rgb(q),a) for p,q,a in st]; c.set_source(g)
def rr(c,x,y,a,b,r): c.new_sub_path(); c.arc(x+a-r,y+r,r,-1.571,0); c.arc(x+a-r,y+b-r,r,0,1.571); c.arc(x+r,y+b-r,r,1.571,3.142); c.arc(x+r,y+r,r,3.142,4.713); c.close_path()
def schatten(im,f,sg,op,dx=0,dy=0):
    S,c=surf(W,H); f(c); c.fill(); _,a=arr(S); a=cv2.warpAffine(a[...,0],np.float32([[1,0,dx*s],[0,1,dy*s]]),(w,h)); im*=1-blur(a,sg*s)[...,None]*op*np.array([.8,.9,1],np.float32)
# --- Angst: nur der Toast raucht
im=vgrad(w,h,[(0,'#bcd7ee'),(300*s,'#dcebf4'),(h,'#f4ead9')]); im*=(.985+.03*noise(w,h,260,3,1))[...,None]
S,c=surf(W,H)      # Fliesen
c.set_line_width(2.4); c.set_source_rgba(1,1,1,.75)
for y in range(306,470,54): c.move_to(0,y); c.line_to(W,y); c.stroke()
for r_,y in enumerate(range(306,470,54)):
    for x in range(-20+(r_%2)*45,W,90): c.move_to(x,y); c.line_to(x,y+54); c.stroke()
over(im,S); T=462
wd=vgrad(w,h,[(0,'#d9a468'),(T*s,'#e0ad72'),(h,'#a86f3d')]); gr=noise(w,h,7,3,5,40); wd*=(.84+.30*gr)[...,None]; m=ss(-.6,.6,Y-T)[...,None]; im=im*(1-m)+wd*m; k=np.exp(-np.clip(T-Y,0,999)/9)*(Y<=T); im*=1-(k*.2)[...,None]
schatten(im,lambda c:(c.save(),c.translate(262,492),c.scale(1,.12),c.arc(0,0,176,0,7),c.restore()),9,.6)
S,c=surf(W,H)
for x,d in((196,0),(286,10)):   # Toastscheiben
    c.save(); c.translate(x-58,218+d); 
    def brot(q): c.move_to(6+q,130); c.line_to(6+q,48); c.curve_to(-18+q,18,14+q,q,42,q); c.line_to(76,q); c.curve_to(106-q,q,136-q,18,112-q,48); c.line_to(112-q,130); c.close_path()
    brot(0); c.set_source_rgb(*rgb('#8a4a1d')); c.fill(); brot(7); lg(c,0,0,110,120,[(0,'#f3c57c',1),(.6,'#d98d3f',1),(1,'#a85a22',1)]); c.fill(); c.restore()
    r=random.Random(x); 
    for q in range(26): c.set_source_rgba(.42,.2,.07,.28); c.arc(x-40+r.uniform(0,88),246+d+r.uniform(0,60),r.uniform(1.2,4),0,7); c.fill()
rr(c,96,304,318,176,44); lg(c,96,304,96,480,[(0,'#f0765a',1),(.18,'#e2553a',1),(.75,'#c23c27',1),(1,'#8f2616',1)]); c.fill()
rr(c,112,310,286,20,10); c.set_source_rgba(1,1,1,.28); c.fill(); rr(c,124,338,18,96,9); lg(c,124,338,142,338,[(0,'#ffffff',.5),(1,'#ffffff',0)]); c.fill()
for x in(134,226): rr(c,x,300,136,11,5); c.set_source_rgb(*rgb('#4d140c')); c.fill()
rr(c,402,350,30,18,8); c.set_source_rgb(*rgb('#2c2f45')); c.fill(); c.arc(330,424,25,0,7); c.set_source_rgb(*rgb('#f6ead8')); c.fill(); c.arc(330,424,18,0,7); lg(c,315,406,345,442,[(0,'#ffffff',1),(1,'#c9bca8',1)]); c.fill(); c.set_line_width(4); c.set_source_rgb(*rgb('#c23c27')); c.move_to(330,424); c.line_to(340,411); c.stroke()
for x in(136,356): rr(c,x,474,34,12,5); c.set_source_rgb(*rgb('#2c2f45')); c.fill()
over(im,S)
S,c=surf(W,H); c.set_line_cap(1)     # Rauchfäden
for x,a,l,q0 in((178,15,7,.0),(214,17,9,.7),(270,15,8,.35),(304,13,6,1.1)):
    P=np.array([(x+t*(175+x*.12)*t+a*math.sin(t*8.2+q0)*(.5+t),224-t*168) for t in np.linspace(0,1,90)])
    for i in range(len(P)-2): t=i/len(P); c.set_source_rgba(.52,.54,.62,.55*(1-t)**.75*min(1,t*7)); c.set_line_width(l*(1+2.8*t)); c.move_to(*P[i]); c.line_to(*P[i+2]); c.stroke()
q,a=arr(S); q=blur(q,3.2*s); a=blur(a,3.2*s)[...,None] if a.ndim==2 else blur(a[...,0],3.2*s)[...,None]; im=im*(1-a)+q
S,c=surf(W,H); c.set_line_cap(1); CX,CY=628,150
for r,al in((128,1),(182,.72),(236,.42)): c.set_source_rgba(*rgb('#ea5a1a'),al); c.set_line_width(15); c.arc(CX,CY-10,r,.78,3.1416-.78); c.stroke()
over(im,S); M=cairo.ImageSurface.create_from_png('/home/claude/quellen/tools/feinschliff/bilder/melder.png'); S,c=surf(W,H); c.translate(CX-377*.60,-16); c.scale(.60,.60); c.set_source_surface(M,0,0); c.paint(); _,al=arr(S); a=blur(cv2.warpAffine(al[...,0],np.float32([[1,0,16],[0,1,22]]),(w,h)),20); im*=1-a[...,None]*.32; over(im,S)
im+=np.random.default_rng(1).normal(0,.005,(h,w,1)).astype(np.float32); save(O+'angst.jpg',im,92)
# --- Karte mit Kompass (Startseite)
W,H=1200,560; w,h=W*s,H*s; Y,X=np.mgrid[0:h,0:w].astype(np.float32)/s
z=noise(w,h,420,4,11); z=(z-z.min())/(z.max()-z.min()); k=ss(0,1,(X-60)/900); z=z*.75+.25*k
land=hx('#f6e7c4'); wal=hx('#c5d9a3'); hoch=hx('#e9b98a'); meer=hx('#9fd0d8'); tief=hx('#5fa9ba')
t=ss(.36,.52,z)[...,None]; im=wal*(1-t)+land*t; t=ss(.60,.80,z)[...,None]; im=im*(1-t)+hoch*t
u=ss(.10,.335,z)[...,None]; sea=tief*(1-u)+meer*u; a=ss(.334,.340,z)[...,None]; im=sea*(1-a)+im*a
gx=cv2.Sobel(blur(z,3),cv2.CV_32F,1,0); gy=cv2.Sobel(blur(z,3),cv2.CV_32F,0,1); im*=(1-np.clip((gx+gy)*14,-.12,.12))[...,None]
gm=np.sqrt(gx*gx+gy*gy)/8+1e-6; st=.045; f=np.abs(((z/st)%1)-.5); ln=1-ss(0,1.3,(0.5-f)*st/gm); col=np.where((z>.337)[...,None],hx('#9a6b35'),hx('#ffffff')); im=im*(1-ln[...,None]*.42)+col*ln[...,None]*.42
e=np.abs(z-.337)/gm; e=(1-ss(1.6,3.2,e))[...,None]; im=im*(1-e)+hx('#2f7d8c')*e
for q,cu in((1/6,0),(2/6,0),(.5,0),(4/6,0),(5/6,0)): d=np.abs(X-W*q-(Y-280)*.0); im*=1-(np.exp(-(d/5)**2)*.05)[...,None]; im+=((np.exp(-((d-3)/2)**2))*.02)[...,None]
im*=(1-np.exp(-(np.abs(Y-280)/5)**2)*.05)[...,None]; im*=(.975+.05*noise(w,h,5,2,3))[...,None]
S,c=surf(W,H); c.set_line_cap(1); c.set_line_join(1); PF=spline([(60,470),(170,420),(250,330),(230,230),(320,150),(430,158),(510,196),(590,186),(650,206),(700,240)],24)
poly(c,PF); c.set_source_rgba(1,1,1,.85); c.set_line_width(13); c.stroke(); poly(c,PF); c.set_source_rgb(*rgb('#cc4a2e')); c.set_line_width(7); c.set_dash([1,17]); c.stroke(); c.set_dash([])
r=random.Random(4)
def zAt(x,y): return z[int(np.clip(y*s,0,h-1)),int(np.clip(x*s,0,w-1))]
n=0
for _ in range(4000):   # Bäume im Grünen, Berge oben
    x,y=r.uniform(20,W-20),r.uniform(30,H-20); v=zAt(x,y); dp=np.min(np.hypot(PF[:,0]-x,PF[:,1]-y))
    if dp<34 or math.hypot(x-880,y-280)<255: continue
    if .36<v<.47 and n<110: 
        n+=1; g=r.uniform(.8,1.35); c.set_source_rgba(.2,.3,.1,.22); c.save(); c.translate(x+5*g,y+1); c.scale(1,.35); c.arc(0,0,9*g,0,7); c.restore(); c.fill()
        for q in range(3): yy=y-q*8*g; b_=(11-q*2.6)*g; c.move_to(x-b_,yy); c.line_to(x,yy-15*g); c.line_to(x+b_,yy); c.close_path(); c.set_source_rgb(*rgb(('#3f7a4a','#4f8f55','#66a562')[q])); c.fill()
bg=[]
for _ in range(3000):
    x,y=r.uniform(30,W-30),r.uniform(60,H-20); v=zAt(x,y)
    if v>.70 and np.min(np.hypot(PF[:,0]-x,PF[:,1]-y))>58 and math.hypot(x-880,y-280)>265 and all(math.hypot(x-p,y-q)>62 for p,q in bg) and len(bg)<9: bg.append((x,y))
for x,y in sorted(bg,key=lambda p:p[1]):
    g=r.uniform(.9,1.3); A=(x-34*g,y);B=(x,y-52*g);C=(x+36*g,y); poly(c,[A,B,C],1); c.set_source_rgb(*rgb('#8c6a86')); c.fill(); poly(c,[B,C,(x+6*g,y)],1); c.set_source_rgb(*rgb('#6a4f73')); c.fill(); poly(c,[B,(x-13*g,y-32*g),(x-4*g,y-37*g),(x+3*g,y-29*g),(x+13*g,y-33*g)],1); c.set_source_rgb(1,.98,.95); c.fill()
for x,y,col in((60,470,'#cc4a2e'),): c.arc(x,y,13,0,7); c.set_source_rgb(1,1,1); c.fill(); c.arc(x,y,8.5,0,7); c.set_source_rgb(*rgb(col)); c.fill()
over(im,S)
CX,CY,R=880,280,214; schatten(im,lambda c:c.arc(CX,CY,R,0,7),16,.62,14,20); schatten(im,lambda c:c.arc(CX,CY,R,0,7),4,.4,3,5)
d=np.hypot(X-CX,Y-CY); an=np.arctan2(Y-CY,X-CX); L=.5+.5*np.cos(an+2.3)
def ring(r0,r1,hi,lo,bau):   # gewölbter Messingring
    global im; q=np.clip((d-r0)/(r1-r0),0,1); nz=np.sin(q*math.pi); side=(q-.5)*2; l=np.clip(.5+.5*np.cos(an+2.3)*side*bau+.18*nz,0,1); sp=np.exp(-((an+2.3+math.pi)%(2*math.pi)-math.pi)**2/.10)*nz**3*.55; c_=hx(lo)*(1-l[...,None])+hx(hi)*l[...,None]+sp[...,None]*hx('#fff3c8'); m=(ss(r0-.5,r0+.5,d)*(1-ss(r1-.5,r1+.5,d)))[...,None]; im=im*(1-m)+c_*m
ring(R-30,R,'#f6cf72','#8a5516',1); ring(R-38,R-30,'#a8701f','#5c3608',-1)
m=(1-ss(R-38.5,R-37.5,d))[...,None]; fc=hx('#fffaf0')*(1-(d/R)[...,None]*.10); fc=fc*(1-.16*(np.exp(-((R-38-d)/9)**2)*(1-L))[...,None]); im=im*(1-m)+fc*m
S,c=surf(W,H); c.translate(CX,CY); RI=R-46
for q in range(72):
    a=q*math.pi/36; l=20 if q%18==0 else 14 if q%6==0 else 7; c.set_line_width(3.4 if q%18==0 else 2 if q%6==0 else 1.2); c.set_source_rgb(*rgb('#1D1B2F')); c.move_to(math.cos(a)*RI,math.sin(a)*RI); c.line_to(math.cos(a)*(RI-l),math.sin(a)*(RI-l)); c.stroke()
F=['#F2B200','#F07F2D','#CC4A2E','#BE3A72','#6A4BA6','#262F6E']; r1,r0=RI-30,RI-46
for q in range(6): c.new_path(); c.arc(0,0,r1,q*math.pi/3-1.5+.03,(q+1)*math.pi/3-1.5-.03); c.arc_negative(0,0,r0,(q+1)*math.pi/3-1.5-.03,q*math.pi/3-1.5+.03); c.close_path(); c.set_source_rgb(*rgb(F[q])); c.fill()
for q in range(8):
    a=q*math.pi/4; l=(104,64)[q%2]
    for sg in(-1,1): poly(c,[(0,0),(math.cos(a)*l,math.sin(a)*l),(math.cos(a+sg*math.pi/8)*(24,18)[q%2],math.sin(a+sg*math.pi/8)*(24,18)[q%2])],1); c.set_source_rgba(*rgb('#dccda8' if sg>0 else '#f0e4c6'),1); c.fill()
over(im,S)
def nadel(c,dx=0,dy=0):
    c.translate(CX+dx,CY+dy); c.rotate(.50)
S0,c=surf(W,H); nadel(c,7,11); poly(c,[(0,-138),(21,0),(0,138),(-21,0)],1); c.fill(); _,a=arr(S0); im*=1-blur(a[...,0],9)[...,None]*.38
S,c=surf(W,H); nadel(c)
for P_,q in(([(0,-138),(21,0),(0,0)],'#a8331b'),([(0,-138),(-21,0),(0,0)],'#e2603f'),([(0,138),(21,0),(0,0)],'#1a2154'),([(0,138),(-21,0),(0,0)],'#3a469a')): poly(c,P_,1); c.set_source_rgb(*rgb(q)); c.fill()
c.arc(0,0,13,0,7); g=cairo.RadialGradient(-4,-5,1,0,0,13); g.add_color_stop_rgb(0,1,.95,.7); g.add_color_stop_rgb(1,.75,.48,.1); c.set_source(g); c.fill(); over(im,S)
gl=np.exp(-(((X-CX+70)/95)**2+((Y-CY+95)/48)**2)**2)*(d<R-38)*.30; im=im*(1-gl[...,None])+gl[...,None]
save(O+'kompass.jpg',im,92)
# --- Gefühle: Aquarellrad auf farbigem Papier
W,H=900,560; w,h=W*s,H*s; Y,X=np.mgrid[0:h,0:w].astype(np.float32)/s
wc=cv2.imread('wc.jpg')[...,::-1].astype(np.float32)/255; wc=cv2.resize(wc,None,fx=.735,fy=.735,interpolation=cv2.INTER_AREA); hh,ww=wc.shape[:2]
im=np.ones((h,w,3),np.float32)*hx('#fdf3e3')
A='/home/claude/quellen/gefuehle/assets/'
for f,x,y,r in(('freude',90,60,300),('trauer',830,470,330),('liebe',830,70,280),('staunen',60,500,290)):
    q=cv2.imread(A+f'wash_{f}.jpg')[...,::-1].astype(np.float32)/255; q=q[170:730,170:730]; q=cv2.resize(q,(w,w),interpolation=cv2.INTER_CUBIC)[:h]; a=np.exp(-(np.hypot(X-x,Y-y)/r)**2.6)*(.7+.6*noise(w,h,60,4,int(x)))*.62; a=np.clip(a,0,1)[...,None]; im=im*(1-a)+q*a
ox,oy=(w-ww)//2,(h-hh)//2; y0=max(0,-oy); q=np.ones_like(im); q[max(0,oy):max(0,oy)+min(h,hh-y0),ox:ox+ww]=wc[y0:y0+h]; E_=np.minimum(np.minimum(X,W-X),np.minimum(Y,H-Y))
D=np.hypot(X-W/2,Y-H/2); rad=(1-ss(272,282,D+(noise(w,h,40,3,8)-.5)*14))[...,None]; im=im*(1-rad*.86)+hx('#fffdf8')*rad*.86; im*=q
save(O+'gefuehle.jpg',im,92)
