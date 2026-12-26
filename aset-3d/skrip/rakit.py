import bpy,pickle,json,struct,io,sys,collections
from garmen import *
from kulit import *
from scipy.spatial import cKDTree
bpy.ops.wm.read_factory_settings(use_empty=True)
d=solve();h,ha,ar=regions(d);V=d['V'];F=d['F'];FT=d['FT'];VT=d['VT'];G=d['G'];N=d['N'];S=d['S']
D=pickle.load(open('garmen.pkl','rb'));HJ=np.array(D['hijab'][0]);HF=np.array(D['hijab'][1]);KP,KF=D['shirt'];L=D['loop']
U='expression/units/asian/'
def T(*a):return sum(w*target(U+n) for n,w in a)*SC
morph=dict(blink=T(('eye-left-closure',1),('eye-right-closure',1)),squint=T(('eye-left-slit',.6),('eye-right-slit',.6)),
 smile=T(('mouth-corner-puller',.8),('mouth-retraction',.12)),frown=T(('mouth-depression',.8)),press=T(('mouth-compression',.7)),
 open=T(('mouth-open',.55)),oo=T(('mouth-pursing',.6),('mouth-open',.18)),part=T(('mouth-parling',.6)),
 browIn=T(('eyebrows-left-inner-up',.9),('eyebrows-right-inner-up',.9)),browUp=T(('eyebrows-left-up',.7),('eyebrows-right-up',.7)),browDown=T(('eyebrows-left-down',.6),('eyebrows-right-down',.6)))
hid=N.index('body');bf=F[G==hid];bt=FT[G==hid]
def subdivide(fs,ft,shapes,lv=1):
    """subsurf sekali untuk tiap bentuk, topologi sama"""
    u=np.unique(fs);m=-np.ones(len(V),int);m[u]=range(len(u));f=m[fs];res=[]
    for k,P in enumerate(shapes):
        o=newmesh('t%d'%k,P[u],f);uv=o.data.uv_layers.new(name='u');uv.data.foreach_set('uv',VT[ft].reshape(-1,2).ravel())
        md=o.modifiers.new('s','SUBSURF');md.levels=lv;md.render_levels=lv
        dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=e.to_mesh()
        co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=Mh(co.reshape(-1,3))
        if k==0:
            lv_=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',lv_);uvv=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uvv);uvv=uvv.reshape(-1,2)
            nl=len(me.polygons);assert (np.array([p.loop_total for p in me.polygons])==4).all();q=lv_.reshape(-1,4);quv=uvv.reshape(-1,4,2)
        res.append(co);e.to_mesh_clear();bpy.data.objects.remove(o)
    return res,q,quv
def nrm(P,T3):
    n=np.cross(P[T3[:,1]]-P[T3[:,0]],P[T3[:,2]]-P[T3[:,0]]);O=np.zeros_like(P)
    for k in range(3):np.add.at(O,T3[:,k],n)
    return O/np.maximum(np.linalg.norm(O,axis=1),1e-9)[:,None]
def split(q,quv,shapes):
    """satu titik per pasangan (titik,uv)"""
    key=np.c_[q.reshape(-1),np.round(quv.reshape(-1,2)*1e5).astype(int)];uq,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1,4)
    T3=np.r_[inv[:,[0,1,2]],inv[:,[0,2,3]]];old=uq[:,0];T0=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]
    return T3,old,quv.reshape(-1,2)[ix],T0
# ---- wajah: hanya bagian yang terlihat dari bukaan kerudung ----
c=V[bf].mean(1);face=(h[bf]>.5).all(1)&(np.abs(c[:,0])<.80)&(c[:,1]>3.55)&(c[:,1]<5.62)&(c[:,2]>.35)
names=list(morph);sh=[V]+[V+morph[k] for k in names]
res,q,quv=subdivide(bf[face],bt[face],sh,1);T3,old,uvF,T0=split(q,quv,res)
Pf=res[0][old];Nf=nrm(res[0],T0)[old];Mf=[(r-res[0])[old] for r in res[1:]];Mn=[(nrm(r,T0)-nrm(res[0],T0))[old] for r in res[1:]]
hand=(ha[bf]>.35).all(1);resH,qh,qhuv=subdivide(bf[hand],bt[hand],[V],1);T3h,oldh,uvH,T0h=split(qh,qhuv,resH);Ph=resH[0][oldh];Nh=nrm(resH[0],T0h)[oldh]
print('wajah',len(Pf),len(T3),'tangan',len(Ph),len(T3h))
# ---- AO ----
occ=[(HJ,HF.tolist()),(np.asarray(KP),KF),(res[0],T0.tolist()),(resH[0],T0h.tolist())]
allP=np.concatenate([o[0] for o in occ]);off=np.cumsum([0]+[len(o[0]) for o in occ]);allF=[[i+off[k] for i in f] for k,o in enumerate(occ) for f in o[1]]
bv=BVHTree.FromPolygons([Vector(p) for p in allP],allF)
dirs=np.random.default_rng(1).normal(size=(40,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None]
def ao(P,Nn,dist=1.3,step=1):
    out=np.ones(len(P))
    for i in range(0,len(P)):
        n=Nn[i];o=Vector(P[i]+n*.02);s=t=0
        for dr in dirs:
            c_=dr@n
            if c_<0:dr=-dr;c_=-c_
            t+=c_;hit=bv.ray_cast(o,Vector(dr),dist)
            s+=c_*(1 if hit[0] is None else .25*(hit[3]/dist)**.5)
        out[i]=s/t
    return out
aF=ao(res[0],nrm(res[0],T0),.9)[old];aH=ao(resH[0],nrm(resH[0],T0h),.8)[oldh]
hn=nrm(HJ,HF);aHJ=ao(HJ[::1],hn,.9);KP=np.asarray(KP);cuf=[]
for k in 'LR':cuf.append((d['J'][f'wrist.{k}'],d['J'][f'lowerarm01.{k}']))
KT=np.array([[f[0],f[i],f[i+1]] for f in KF for i in range(1,len(f)-1)]);
hv=V[np.unique(bf[(ha[bf]>.35).all(1)])];MP=[];MT=[];mo=0
for w_,e_ in cuf:
    fx=(w_-e_)/np.linalg.norm(w_-e_);c_=KP[KT].mean(1);t_=(c_-w_)@fx;rd=np.linalg.norm(c_-w_-t_[:,None]*fx,axis=1);KT=KT[~((t_>-.50)&(t_<1.2)&(rd<.9)&(c_[:,0]*w_[0]>0))]
    q=hv[(np.abs((hv-w_)@fx)<.16)&(hv[:,0]*w_[0]>0)]-w_;q=q-(q@fx)[:,None]*fx;ct=(q.max(0)+q.min(0))/2;q=q-ct;_,_,vt=np.linalg.svd(q);a1,a2=vt[0],vt[1];a1=a1-(a1@fx)*fx;a1/=np.linalg.norm(a1);a2=np.cross(fx,a1);r1=np.abs(q@a1).max()+.05;r2_=np.abs(q@a2).max()+.06;print('manset',r1.round(2),r2_.round(2))
    vt_=KP-w_;tv=vt_@fx;side_=KP[:,0]*w_[0]>0;pr=vt_-tv[:,None]*fx-ct;rr=np.linalg.norm(pr,axis=1);ell=1/np.sqrt((np.abs(pr@a1)/np.maximum(rr,1e-6)/r1)**2+(np.abs(pr@a2)/np.maximum(rr,1e-6)/r2_)**2)*1.12
    mk_=side_&(tv>-1.35)&(tv<.3)&(rr<1.0)&(KP[:,2]>1.45);w1=np.clip((tv+1.35)/.80,0,1)**1.5*mk_;KP=KP+pr*((ell/np.maximum(rr,1e-6)-1)*w1)[:,None]
    prof=[(-.62,1.10),(-.60,1.20),(-.52,1.22),(-.16,1.13),(-.03,1.10),(.0,1.06),(-.02,1.0),(-.3,.98)];nn_=40
    for i,(tt,sc_) in enumerate(prof):
        for j in range(nn_):
            an=j/nn_*2*np.pi;MP.append(w_+ct+fx*tt+a1*np.cos(an)*r1*sc_+a2*np.sin(an)*r2_*sc_)
    for i in range(len(prof)-1):
        for j in range(nn_):A_,B_=mo+i*nn_+j,mo+i*nn_+(j+1)%nn_;MT+=[[A_,B_,B_+nn_],[A_,B_+nn_,A_+nn_]]
    mo+=len(prof)*nn_
MP=np.array(MP);MT=np.array(MT);mn=nrm(MP,MT)
KP=np.r_[KP,MP];KT=np.r_[KT,MT+len(KP)-len(MP)];kn=nrm(KP,KT);aK=ao(KP,kn,1.1)
# ---- tekstur kulit ----
lash=[]
for s in 'lr':
    ce=V[np.unique(F[G==N.index(f'helper-{s}-eye')])].mean(0)
    for k in (1,2):
        f=F[G==N.index(f'helper-{s}-eyelashes-{k}')];E=collections.Counter()
        for a in f:
            for i in range(4):E[tuple(sorted((a[i],a[(i+1)%4])))]+=1
        rt=[]
        for (a,b) in E:
            da,db=np.linalg.norm(V[a]-ce),np.linalg.norm(V[b]-ce)
            if abs(da-db)>.018:rt.append(a if da<db else b)
        rt=np.array(sorted(set(rt),key=lambda i:V[i][0]));P_=V[rt];lash.append(np.concatenate([P_[i]+(P_[i+1]-P_[i])*np.linspace(0,1,14)[:,None] for i in range(len(P_)-1)]))
EY=V[np.unique(F[G==N.index('helper-l-eye')])].mean(0);EX,EH=EY[0],EY[1];dy_=EH-4.834;MY=V[np.unique(F[G==N.index('helper-upper-teeth')])][:,1].mean();print('mata di',EY.round(3),'gigi y',MY.round(3))
def pack(UV,T3,P,nbig):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n=len(UV);e=np.r_[T3[:,[0,1]],T3[:,[1,2]]];k,lb=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False)
    ar_=np.bincount(lb[T3[:,0]],np.linalg.norm(np.cross(P[T3[:,1]]-P[T3[:,0]],P[T3[:,2]]-P[T3[:,0]]),axis=1),k);od=np.argsort(-ar_);out=np.zeros_like(UV);print('pulau uv',k,ar_[od][:6].round(2))
    for r,c in enumerate(od):
        i=lb==c;q=UV[i];lo=q.min(0);sz=(q.max(0)-lo).max()+1e-9
        if r<nbig:w=(.93 if nbig==1 else .455);x=.005+(r%2)*.47;y=.005+(r//2)*.47
        else:w=.045;t=r-nbig;x=.945;y=.005+.05*(t%19)
        out[i]=(q-lo)/sz*w+[x,y]
    return out
def paint(UV,T3,P,A,size,isface):
    uv=pack(UV,T3,P,1 if isface else 2)
    B,m=raster(uv,T3,np.c_[P,A,UV],size);p=B[m][:,:3].astype(float);a=B[m][:,3]
    base=np.array([211,163,130.]);C=np.tile(base,(len(p),1));x,y,z=p.T;ax=np.abs(x)
    n1=noise3(p,2.1,1)-.5;n2=noise3(p,7,2)-.5;n3=noise3(p,28,3)-.5;n4=noise3(p,70,5)-.5
    C*=1+(n1*.05+n2*.05+n3*.045)[:,None];C+=np.c_[n2*5,-n2*2,-n2*3]
    H=n4*.5+n3*.35
    g=lambda cx,cy,sx,sy:np.exp(-(((ax-cx)/sx)**2+((y-dy_*(1 if cy>4.6 else .75)-cy)/sy)**2))
    def mix(k,col):
        nonlocal C;C=C*(1-k[:,None])+np.array(col,float)*k[:,None]
    if isface:
        mix(.30*g(.42,4.45,.20,.17),(208,122,100));mix(.26*g(0,4.44,.13,.12),(204,124,102));mix(.12*g(0,3.95,.2,.12),(200,128,104))
        mix(.16*g(0,5.25,.45,.25),(222,176,142));mix(.13*g(0,4.72,.06,.2),(226,180,148))
        mix(.24*g(.30,4.70,.17,.07),(168,112,92));mix(.26*g(.30,4.94,.18,.07),(172,116,92))   # bawah & kelopak mata
        mix(.10*g(0,4.28,.22,.05),(160,104,84))
        # bintik samar & tahi lalat kecil
        s=noise3(p,17,9);mix(.10*np.clip((s-.80)/.1,0,1)*g(.3,4.5,.32,.2),(150,92,66))
        mix(.75*np.exp(-(((x-.40)/.012)**2+((y-4.13)/.012)**2)),(92,52,40))
        # bibir dari topeng resmi
        lm=np.asarray(Image.open('mpfb/src/mpfb/data/textures/mpfb_lips.jpg').convert('L'),float)/255
        U0=B[m][:,4:6]
        px=np.clip((U0*[lm.shape[1],lm.shape[0]]).astype(int),0,lm.shape[0]-1);k=gaussian_filter(lm,lm.shape[0]/900)[lm.shape[0]-1-px[:,1],px[:,0]]
        k=np.clip(k*1.15,0,1)*((y>MY-.32)&(y<MY+.34)&(ax<.36));LM=np.median(y[k>.6]) if (k>.6).any() else MY;print('garis bibir',LM);lines=np.sin(x*150+n3*9)*.5+.5
        up=(y>LM);mix(k*.62,(196,116,104));mix(k*up*.18,(160,84,76));mix(k*.10*lines,(220,152,136));H+=k*lines*.8
        # garis bibir dalam
        # alis
        y=y-dy_+.028;im=alis();ix=np.clip((ax*im.shape[1]).astype(int),0,im.shape[1]-1);iy=np.clip(((5.4-y)/.7*im.shape[0]).astype(int),0,im.shape[0]-1)
        e=im[iy,ix]*((y>4.72)&(y<5.38)&(z>.75)&(ax<.62));mix(e*.80,(52,36,30));H+=e*.7
        # garis bulu mata
        for f in lash:
            dd=cKDTree(f).query(p)[0];mix(.70*np.exp(-(dd/.0135)**2),(52,32,28));mix(.16*np.exp(-(dd/.05)**2),(150,92,76))
    else:
        mix(.22*np.clip(n2+.4,0,1),(196,128,100))
    aa=np.clip(a,0,1);ao_=aa[:,None]**np.array([.45,.62,.70]);C*=.40+.62*ao_;C*=(.22+.78*np.clip((aa-.10)/.34,0,1))[:,None]
    im=np.zeros((size,size,3),np.float32);im[m]=np.clip(C,0,255);hh=np.zeros((size,size),np.float32);hh[m]=H
    # lebarkan tepi
    from scipy.ndimage import distance_transform_edt
    ii=distance_transform_edt(~m,return_indices=True)[1];im=im[ii[0],ii[1]];hh=hh[ii[0],ii[1]]
    hh=gaussian_filter(hh,.8);gy,gx=np.gradient(hh);k_=1.1 if isface else .8;nn=np.stack([-gx*k_,gy*k_,np.ones_like(gx)],-1);nn/=np.linalg.norm(nn,axis=2)[...,None]
    return uv,Image.fromarray(im.astype(np.uint8)),Image.fromarray(((nn*.5+.5)*255).astype(np.uint8))
uF,imF,nmF=paint(uvF,T3,Pf,aF,2048,True);uH,imH,nmH=paint(uvH,T3h,Ph,aH,1024,False)
imF.save('/tmp/face.png');imH.save('/tmp/hand.png')
# ---- bulu mata: helai segitiga di atas pita bawaan ----
lashP=[];lashM={k:[] for k in names};lashT=[]
r2=np.random.default_rng(7)
for s in 'lr':
    ec=np.unique(F[G==N.index(f'helper-{s}-eye')]);ce=V[ec].mean(0)
    for which in (1,2):
        f=F[G==N.index(f'helper-{s}-eyelashes-{which}')];uq=np.unique(f);dist=np.linalg.norm(V[uq]-ce,axis=1)
        E=collections.Counter()
        for a in f:
            for i in range(4):E[tuple(sorted((a[i],a[(i+1)%4])))]+=1
        # tiap pita: rusuk dari pangkal (dekat mata) ke ujung
        ribs=[]
        for (a,b),cnt in E.items():
            da,db=np.linalg.norm(V[a]-ce),np.linalg.norm(V[b]-ce)
            if abs(da-db)>.018:ribs.append((a,b) if da<db else (b,a))
        if not ribs:continue
        ribs.sort(key=lambda r:V[r[0]][0])
        low=V[[r[0] for r in ribs]][:,1].mean()<ce[1]-.03
        nn=(14 if low else 44)
        for n in range(nn):
            t=(n+.5+r2.normal(0,.25))/nn*(len(ribs)-1);t=np.clip(t,0,len(ribs)-1.001);i=int(t);w=t-i
            def g_(X):
                a0=X[ribs[i][0]]*(1-w)+X[ribs[i+1][0]]*w;b0=X[ribs[i][1]]*(1-w)+X[ribs[i+1][1]]*w;return a0,b0
            sd=X=V;a0,b0=g_(V);ln=(.38 if low else .82)*(.8+.4*r2.random());side=np.array([1,0,0])*(.0030 if not low else .0018)
            sk=r2.normal(0,.012);tipo=np.array([sk+(.008 if a0[0]>ce[0] else -.008)*(1 if not low else .5),(0.028 if not low else -.006),.008])
            k0=len(lashP);mid=a0+(b0-a0)*ln*.55;tip=a0+(b0-a0)*ln+tipo
            lashP+=[a0-side,a0+side,mid-side*.7,mid+side*.7,tip];lashT+=[[k0,k0+1,k0+3],[k0,k0+3,k0+2],[k0+2,k0+3,k0+4]]
            for k in names:
                da,db=g_(morph[k]);lashM[k]+=[da,da,da+(db-da)*ln*.55,da+(db-da)*ln*.55,da+(db-da)*ln]
lashP=np.array(lashP);lashT=np.array(lashT);print('bulu mata',len(lashT))
# ---- gigi & lidah ----
def group(n):
    f=F[G==N.index(n)];u,g_=sub(V,f);t=np.r_[g_[:,[0,1,2]],g_[:,[0,2,3]]];return u,t
parts=[group(n) for n in('helper-upper-teeth','helper-lower-teeth','helper-tongue')]
eyes={}
for s in 'lr':
    e=V[np.unique(F[G==N.index(f'helper-{s}-eye')])];A=np.c_[2*e,np.ones(len(e))];so=np.linalg.lstsq(A,(e**2).sum(1),rcond=None)[0];rr=np.sqrt(so[3]+so[:3]@so[:3]);eyes[s]=dict(c=(so[:3]/10).tolist(),r=float(rr/10));print('mata',s,so[:3].round(3),rr.round(3))
# ---- pita tepi kerudung ----
Lk=L[::4];n=len(Lk);tan=np.roll(Lk,-1,0)-np.roll(Lk,1,0);tan/=np.linalg.norm(tan,axis=1)[:,None];ref=Lk-np.array([0,4.6,.2]);b1=ref-(ref*tan).sum(1)[:,None]*tan;b1/=np.linalg.norm(b1,axis=1)[:,None];b2=np.cross(tan,b1)
bp=[];bt_=[];M8=8
for i in range(n):
    for k in range(M8):a=k/M8*2*np.pi;bp.append(Lk[i]+b1[i]*np.cos(a)*.03+b2[i]*np.sin(a)*.022)
for i in range(n):
    for k in range(M8):a,b,c_,d_=i*M8+k,((i+1)%n)*M8+k,((i+1)%n)*M8+(k+1)%M8,i*M8+(k+1)%M8;bt_+=[[a,b,c_],[a,c_,d_]]
bp=np.array(bp);bt_=np.array(bt_)[:,::-1]
if ((nrm(bp,bt_)*(bp-np.repeat(Lk,M8,0))).sum(1).mean()<0):bt_=bt_[:,::-1]
# ---- tulis GLB ----
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def weights(P,kind):
    if kind=='head':w=np.tile([0,0,1.],(len(P),1))
    else:
        y=P[:,1];hd=ss(2.75,3.45,y)*(1 if kind=='hijab' else 0);w=np.c_[1-hd,np.zeros(len(P)),hd]
    return w
buf=io.BytesIO();views=[];accs=[];meshes=[];nodes=[];imgs=[];texs=[];mats=[]
def acc(a,ct,ty,tgt=None,mm=False):
    a=np.ascontiguousarray(a);
    while buf.tell()%4:buf.write(b'\0')
    o=buf.tell();buf.write(a.tobytes());v=dict(buffer=0,byteOffset=o,byteLength=a.nbytes)
    if tgt:v['target']=tgt
    views.append(v);r=dict(bufferView=len(views)-1,componentType=ct,count=len(a) if ty!='SCALAR' else a.size,type=ty)
    if mm:r['min']=a.min(0).tolist();r['max']=a.max(0).tolist()
    accs.append(r);return len(accs)-1
def qn(a,mor=False):
    a=np.clip(a,-1,1)
    if mor:i=acc(np.c_[np.round(a*127),np.zeros(len(a))].astype('i1'),5120,'VEC3');views[-1]['byteStride']=4
    else:i=acc(np.c_[np.round(a*32767),np.zeros(len(a))].astype('i2'),5122,'VEC3');views[-1]['byteStride']=8
    accs[i]['normalized']=True;return i
def qw(w):
    q=np.round(w*255).astype(int);q[:,0]+=255-q.sum(1);i=acc(q.astype('u1'),5121,'VEC4',34962);accs[i]['normalized']=True;return i
def img(im,q=90):
    b=io.BytesIO();im.save(b,'JPEG',quality=q)
    while buf.tell()%4:buf.write(b'\0')
    o=buf.tell();buf.write(b.getvalue());views.append(dict(buffer=0,byteOffset=o,byteLength=len(b.getvalue())));imgs.append(dict(bufferView=len(views)-1,mimeType='image/jpeg'));texs.append(dict(source=len(imgs)-1));return len(texs)-1
def add(name,P,Nn,T3,mat,uv=None,col=None,mor=None,morn=None,kind='body'):
    at=dict(POSITION=acc((P/10).astype('f4'),5126,'VEC3',34962,True),NORMAL=qn(Nn))
    if uv is not None:u_=uv.copy();u_[:,1]=1-u_[:,1];at['TEXCOORD_0']=acc(u_.astype('f4'),5126,'VEC2',34962)
    if col is not None:
        c_=np.clip(np.c_[col,col,col,np.ones(len(col))]*255,0,255).astype('u1');at['COLOR_0']=acc(c_,5121,'VEC4',34962);accs[-1]['normalized']=True
    w=weights(P,kind);at['JOINTS_0']=acc(np.tile(np.array([0,1,2,0],'u1'),(len(P),1)),5121,'VEC4',34962);at['WEIGHTS_0']=qw(np.c_[w,np.zeros(len(P))])
    pr=dict(attributes=at,indices=acc(T3.astype('u4').ravel(),5125,'SCALAR',34963),material=mat);me=dict(name=name,primitives=[pr])
    if mor:pr['targets']=[dict(POSITION=acc((m/10).astype('f4'),5126,'VEC3',34962,True),**({'NORMAL':qn(morn[i],True)} if morn else {})) for i,m in enumerate(mor)];me['weights']=[0]*len(mor);me['extras']=dict(targetNames=names)
    meshes.append(me);nodes.append(dict(name=name,mesh=len(meshes)-1,skin=0))
def mat(name,col=(1,1,1),r=.6,tex=None,nt_=None):
    m=dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=[*col,1],roughnessFactor=r,metallicFactor=0),doubleSided=name in('kerudung','kemeja','bulumata'))
    if tex is not None:m['pbrMetallicRoughness']['baseColorTexture']=dict(index=tex)
    if nt_ is not None:m['normalTexture']=dict(index=nt_)
    mats.append(m);return len(mats)-1
tF,tN,tH,tHN=img(imF,92),img(nmF,85),img(imH,90),img(nmH,82)
add('wajah',Pf,Nf,T3,mat('kulit',r=.52,tex=tF,nt_=tN),uF,None,Mf,Mn,'head')
add('tangan',Ph,Nh,T3h,mat('kulittangan',r=.58,tex=tH,nt_=tHN),uH)
def dec(P,T3,A):return P,T3,A
add('kerudung',HJ,hn,HF,mat('kerudung',(.93,.93,.94),.9),HJ[:,[0,1]]*.5,.35+.65*aHJ,kind='hijab')
add('pita',bp,nrm(bp,bt_),bt_,mat('pita',(.90,.90,.91),.85),None,None,kind='hijab')
add('kemeja',KP,kn,KT,mat('kemeja',(.90,.92,.96),.88),KP[:,[0,1]]*.5,.35+.65*aK)
add('bulumata',lashP,nrm(lashP,lashT),lashT,mat('bulumata',(.02,.012,.01),.7),None,None,[np.array(lashM[k]) for k in names],None,'head')
for (u,t),nm,cl in zip(parts,('gigiatas','gigibawah','lidah'),((.86,.83,.76),(.84,.80,.73),(.62,.27,.26))):add(nm,V[u],nrm(V[u],t),t,mat(nm,cl,.35),None,None,[morph[k][u] for k in names],None,'head')
base=len(nodes);piv=[(0,.10,0),(0,.36,.01),(0,.40,.03)]
nodes+=[dict(name='badan',translation=piv[0],children=[base+1]),dict(name='leher',translation=[0,piv[1][1]-piv[0][1],piv[1][2]-piv[0][2]],children=[base+2]),dict(name='kepala',translation=[0,piv[2][1]-piv[1][1],piv[2][2]-piv[1][2]])]
ib=np.array([[1,0,0,0,0,1,0,0,0,0,1,0,-p[0],-p[1],-p[2],1] for p in piv],'f4')
sk=dict(joints=[base,base+1,base+2],inverseBindMatrices=acc(ib,5126,'MAT4'))
while buf.tell()%4:buf.write(b'\0')
bb=buf.getvalue()
js=dict(asset=dict(version='2.0',generator='GROOM-EDUVR',copyright='Dasar: MakeHuman (CC0)'),scene=0,scenes=[dict(nodes=list(range(base))+[base],extras=dict(eyes=eyes,wrist={k:(d['J'][f'wrist.{k}']/10).tolist() for k in 'LR'},head=(d['J']['head']/10).tolist()))],nodes=nodes,meshes=meshes,materials=mats,textures=texs,images=imgs,skins=[sk],accessors=accs,bufferViews=views,buffers=[dict(byteLength=len(bb))])
j=json.dumps(js).encode();j+=b' '*(-len(j)%4)
open('teman.glb','wb').write(struct.pack('<III',0x46546C67,2,12+8+len(j)+8+len(bb))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bb),0x004E4942)+bb)
print('GLB',(28+len(j)+len(bb))/1e6,'MB');json.dump(js['scenes'][0]['extras'],open('meta.json','w'))
