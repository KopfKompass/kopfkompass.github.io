import numpy as np, cv2, math, random, cairocffi as cairo
def noise(w,h,cell,oct=4,seed=0,ax=1.0):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); a=1; t=0
    for k in range(oct):
        c=cell/2**k
        if c<1.5: break
        gw,gh=int(w/(c*ax))+4,int(h/c)+4
        g=r.random((gh,gw),dtype=np.float32); big=cv2.resize(g,(int(gw*c*ax)+1,int(gh*c)+1),interpolation=cv2.INTER_CUBIC)
        o+=a*big[int(c):int(c)+h,int(c*ax):int(c*ax)+w]; t+=a; a*=.5
    return o/t
def hx(c): return np.array([int(c[i:i+2],16)/255 for i in(1,3,5)],np.float32)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def vgrad(w,h,stops):
    ys=[s[0] for s in stops]; cs=np.array([hx(s[1]) for s in stops]); y=np.arange(h)
    r=np.stack([np.interp(y,ys,cs[:,i]) for i in range(3)],1).astype(np.float32); return np.repeat(r[:,None,:],w,1)
def surf(w,h,s=2):
    S=cairo.ImageSurface(cairo.FORMAT_ARGB32,w*s,h*s); c=cairo.Context(S); c.scale(s,s); return S,c
def arr(S):
    a=np.frombuffer(bytes(S.get_data()),np.uint8).reshape(S.get_height(),S.get_width(),4).astype(np.float32)/255; return a[...,2::-1].copy(),a[...,3:].copy()
def over(bg,S,op=1.0):
    c,a=arr(S); bg*=1-a*op; bg+=c*op; return bg
def rgb(c): return tuple(float(v) for v in hx(c))
def mix(a,b,t): A,B=hx(a),hx(b); return '#%02x%02x%02x'%tuple(int(round(255*float(v))) for v in A+(B-A)*t)
def save(n,im,q=90): cv2.imwrite(n,(np.clip(im,0,1)*255+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_PROGRESSIVE,1])
def blur(im,s):
    k=4 if s>8 else 1
    if k==1: return cv2.GaussianBlur(im,(0,0),s)
    h,w=im.shape[:2]; r=cv2.GaussianBlur(cv2.resize(im,(w//k,h//k),interpolation=cv2.INTER_AREA),(0,0),s/k); return cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC)
def spline(P,n=24):
    P=[np.array(p,float) for p in P]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(P)-2):
        for k in range(n):
            t=k/n; o.append(.5*((2*P[i])+(P[i+1]-P[i-1])*t+(2*P[i-1]-5*P[i]+4*P[i+1]-P[i+2])*t*t+(3*P[i]-P[i-1]-3*P[i+1]+P[i+2])*t**3))
    o.append(P[-2]); return np.array(o)
def poly(c,p,close=False):
    c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]
    if close: c.close_path()
