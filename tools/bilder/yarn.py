from lib import *
W,H,s=794,1123,2; w,h=W*s,H*s
n=noise(w,h,340,3,1); f=noise(w,h,5,2,2); fb=noise(w,h,9,2,3,9)
im=np.ones((h,w,3),np.float32)
rn=random.Random(12); C='#b8472a'
def thread(c,P,w_,z=None,col=C):
    """P Nx2, Faden mit Drall; z steuert Helligkeit + Reihenfolge"""
    P=np.array(P); d=np.hypot(*np.diff(P,axis=0).T); u=np.concatenate([[0],np.cumsum(d)]); N=int(u[-1]/1.6); t=np.linspace(0,u[-1],N)
    Q=np.stack([np.interp(t,u,P[:,0]),np.interp(t,u,P[:,1])],1); zz=np.zeros(N) if z is None else np.interp(t,u,z)
    st=8 if z is not None else N-1; segs=[(zz[min(i+st//2,N-1)],i) for i in range(0,N-1,st)]; segs.sort()
    c.set_line_cap(0 if z is not None else 1); c.set_line_join(1)
    for q,i in segs:
        j=min(i+st+2,N); p=Q[i:j]
        if len(p)<2: continue
        k=1 if z is None else (.52+.48*ss(-1,.75,q)); 
        lp=0
        if z is not None: m=p[len(p)//2]; lp=-(m[0]-BX)/BR*.16-(m[1]-BY)/BR*.20
        kk=float(np.clip(k+lp,.28,1.18)); cc=lambda a: tuple(min(1,v*kk) for v in rgb(a))
        poly(c,p); c.set_source_rgb(*[v*.42 for v in cc(col)]); c.set_line_width(w_+1.7); c.stroke()
        poly(c,p); c.set_source_rgb(*cc(mix(col,'#5c1c10',.35))); c.set_line_width(w_); c.stroke()
        T=np.gradient(p,axis=0); T/=np.maximum(np.hypot(T[:,0],T[:,1])[:,None],1e-6); Nn=np.stack([-T[:,1],T[:,0]],1); 
        sg=np.where((Nn@np.array([-.5,-.85]))>0,1,-1)[:,None]
        poly(c,p+Nn*sg*w_*.10); c.set_source_rgb(*cc(col)); c.set_line_width(w_*.66); c.stroke()
        poly(c,p+Nn*sg*w_*.2); c.set_source_rgba(*cc(mix(col,'#ffb48a',.55)),.55); c.set_line_width(w_*.26); c.stroke()
        c.set_line_width(max(.6,w_*.13))
        for a in range(0,len(p),max(2,int(w_*.42))):
            g=i+a; x=p[a]; tt,nn=T[a],Nn[a]; e=w_*.46
            c.move_to(*(x-nn*e-tt*e*.75)); c.curve_to(*(x-nn*e*.3-tt*e*.1),*(x+nn*e*.3+tt*e*.1),*(x+nn*e+tt*e*.75)); c.set_source_rgba(*[v*.34 for v in cc(col)],.55); c.stroke()
def shadow(S,dx,dy,sg,op):
    global im; _,a=arr(S); a=cv2.warpAffine(a[...,0],np.float32([[1,0,dx*s],[0,1,dy*s]]),(w,h)); a=blur(a,sg*s); im*=1-(a*op)[...,None]*np.array([.75,.95,1.1],np.float32)
BX,BY,BR=628,176,112
# Knäuel
pts=[];zs=[]; ax=np.array([.2,.9,.3])
for k in range(62):
    ax=ax+np.array([rn.gauss(0,.55) for _ in range(3)]); ax/=np.linalg.norm(ax); a=np.cross(ax,[.3,.1,1]); a/=np.linalg.norm(a); b=np.cross(ax,a); rr=BR*(.80+.20*min(1,k/40))*(1+rn.uniform(-.02,.03)); off=rn.uniform(-.5,.5); q=math.sqrt(1-off*off)
    if k>=57: rr*=1.08+.05*(k-56)
    for t in np.linspace(0,6.0,60): 
        v=(a*math.cos(t)+b*math.sin(t))*q+ax*off; pts.append((BX+v[0]*rr,BY+v[1]*rr)); zs.append(v[2]+k*.0015)
zs=np.array(zs)
# Faden: Knäuel -> Ring -> gerade
CX,CY,R=397,636,166
ring=[(CX+R*(1+.0*k)*math.cos(t),CY+R*math.sin(t)) for k,t in enumerate(np.linspace(-1.15,-1.15+2*math.pi*1.985,60))]
pre=[(700,262),(724,330),(690,372),(640,352),(652,310),(700,318),(716,380),(650,436),(560,446)]
ring2=[(CX+(R+ (6 if i%2 else -5)*math.sin(i*.5) + 5*math.sin(i*.23))*math.cos(t),CY+(R+5*math.sin(i*.31))*math.sin(t)) for i,t in enumerate(np.linspace(-1.05,-1.05+8.86,64))]
tail=[(330,806),(232,826),(140,848),(78,890),(58,950),(74,1006),(130,1034),(230,1038),(400,1036),(560,1037),(690,1036),(730,1036)]
S,c=surf(W,H); L=spline(pre+ring2+tail,14); thread(c,L,7.5)
S0,c0=surf(W,H); poly(c0,L); c0.set_line_width(7); c0.set_source_rgb(0,0,0); c0.stroke(); shadow(S0,3.5,5,3.2,.42); 
for q in range(9): r_=random.Random(q); e=[(729,1036+(q-4)*.7),(738,1036+(q-4)*1.5+r_.uniform(-1,1)),(747+r_.uniform(-3,3),1036+(q-4)*2.5+r_.uniform(-2,2))]; poly(c,spline(e,8)); c.set_source_rgb(*rgb(r_.choice(['#b8472a','#8f3018','#d0633f']))); c.set_line_width(1.1); c.stroke()
over(im,S)
S0,c0=surf(W,H); c0.save(); c0.translate(BX+10,BY+BR*.98); c0.scale(1,.17); c0.arc(0,0,BR*.98,0,7); c0.restore(); c0.fill(); shadow(S0,6,2,11,.6)
S0,c0=surf(W,H); c0.arc(BX,BY,BR*.95,0,7); c0.fill(); shadow(S0,10,12,16,.30)
S,c=surf(W,H); c.arc(BX,BY,BR*.86,0,7); c.set_source_rgb(*rgb('#4a160c')); c.fill(); thread(c,pts,8.2,zs); over(im,S)
save('yarn.jpg',im,88)
