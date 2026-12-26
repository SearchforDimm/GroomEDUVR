import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom
rng=np.random.default_rng(4)
def noise3(P,f,seed=0):
    r=np.random.default_rng(seed);g=r.random((32,32,32));q=(P*f)%32;i=np.floor(q).astype(int);t=q-i;t=t*t*(3-2*t);i%=32;j=(i+1)%32
    x0,y0,z0=i.T;x1,y1,z1=j.T;u,v,w=t.T
    c=lambda a,b,k:g[a,b,k]
    return ((c(x0,y0,z0)*(1-u)+c(x1,y0,z0)*u)*(1-v)+(c(x0,y1,z0)*(1-u)+c(x1,y1,z0)*u)*v)*(1-w)+((c(x0,y0,z1)*(1-u)+c(x1,y0,z1)*u)*(1-v)+(c(x0,y1,z1)*(1-u)+c(x1,y1,z1)*u)*v)*w
def raster(UV,T,A,size):
    """interpolasi atribut titik ke ruang UV"""
    out=np.zeros((size,size,A.shape[1]),np.float32);m=np.zeros((size,size),bool)
    p=UV*[size,size];p[:,1]=size-p[:,1]
    for t in T:
        a,b,c=p[t];x0,y0=np.floor(np.minimum(np.minimum(a,b),c)-1).astype(int);x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)+1).astype(int)
        x0=max(x0,0);y0=max(y0,0);x1=min(x1,size-1);y1=min(y1,size-1)
        if x1<=x0 or y1<=y0:continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-12:continue
        v=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;w=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d;u=1-v-w
        k=(u>=-.02)&(v>=-.02)&(w>=-.02)
        yy,xx=np.where(k);out[y0+yy,x0+xx]=u[k][:,None]*A[t[0]]+v[k][:,None]*A[t[1]]+w[k][:,None]*A[t[2]];m[y0+yy,x0+xx]=1
    return out,m
def alis(px=900):
    """gambar alis dari tampak depan: helai demi helai. area x 0..1, y 4.7..5.4"""
    W,H=px,int(px*.7);im=np.zeros((H,W),np.float32)
    from PIL import ImageDraw
    big=Image.new('L',(W*2,H*2),0);dr=ImageDraw.Draw(big)
    def pt(x,y):return (x*W*2,(5.4-y)/.7*H*2)
    for n in range(330):
        t=rng.random();x=.125+.415*t;yb=5.035+.075*np.sin(min(t/.68,1)*np.pi/2)-.10*max(0,t-.62)**1.2*2.2
        th=.036*(1-.72*t**1.6)*(.65+.35*min(t/.12,1));y=yb+(rng.random()-.5)*2*th
        ang=np.radians(72*(1-t)**1.6+8-24*t)+rng.normal(0,.10);L=.052+.022*rng.random()
        if y>yb:ang-=.35*(y-yb)/th
        p=[pt(x+L*s*np.cos(ang-.35*s),y+L*s*np.sin(ang-.35*s)) for s in np.linspace(0,1,5)]
        c=int(120+100*rng.random())
        for q in range(4):dr.line([p[q],p[q+1]],fill=c,width=[4,4,3,2][q])
    im=np.asarray(big.resize((W,H),Image.LANCZOS),np.float32)/255
    im=np.maximum(im,.62*gaussian_filter(im,7));return np.clip(im,0,1)
