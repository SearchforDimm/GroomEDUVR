import bpy,math,numpy as np,pickle
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.ndimage import gaussian_filter,gaussian_filter1d,maximum_filter1d
from pose2 import *
Bl=lambda P:np.c_[P[:,0],-P[:,2],P[:,1]]     # MH(y atas) -> Blender(z atas)
Mh=lambda P:np.c_[P[:,0],P[:,2],-P[:,1]]
def newmesh(name,P,F,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(Bl(np.asarray(P)).tolist(),[],[list(map(int,f)) for f in F]);me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
def sub(V,fs):
    u=np.unique(fs);m=-np.ones(len(V),int);m[u]=range(len(u));return u,m[fs]
def evalmesh(o):
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=e.to_mesh();P=np.array([o.matrix_world@v.co for v in me.vertices]);F=[list(p.vertices) for p in me.polygons];e.to_mesh_clear();return Mh(P),F
def lap(P,F,it,lam=.5,mask=None):
    n=len(P);E=set()
    for f in F:
        for a,b in zip(f,list(f[1:])+[f[0]]):E.add((min(a,b),max(a,b)))
    E=np.array(list(E));deg=np.bincount(E.ravel(),minlength=n)[:,None];P=P.copy()
    for _ in range(it):
        s=np.zeros_like(P);np.add.at(s,E[:,0],P[E[:,1]]);np.add.at(s,E[:,1],P[E[:,0]])
        q=P+lam*(s/np.maximum(deg,1)-P);P=q if mask is None else P+(q-P)*mask[:,None]
    return P
def normals(P,F):
    T=np.array([[f[0],f[i],f[i+1]] for f in F for i in range(1,len(f)-1)]);n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,T[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d=solve();h,ha,ar=regions(d);V=d['V'];F=d['F'];G=d['G'];N=d['N'];S=d['S']
    # ---------- kemeja ----------
    t=F[G==N.index('helper-tights')];up=t[(S[t][:,:,1]>-1.5*SC).all(1)&(ha[t]<.42).all(1)&(S[t][:,:,1]<3.35*SC).all(1)]
    u,f=sub(V,up);P=V[u];A=ar[u]
    P=lap(P,f,60,.5,np.clip(1-A*2,0,1));P=lap(P,f,3)
    col=newmesh('badan',P,f);col.modifiers.new('s','SUBSURF').render_levels=1;col.modifiers['s'].levels=1
    nn=normals(P,f);arm=np.clip(A,0,1)
    # jarak ke pergelangan => lengan makin longgar lalu mengerut di manset
    dw=np.minimum(*[np.linalg.norm(P-d['J'][f'wrist.{k}'],axis=1) for k in 'LR']);cf=np.clip((dw-.12)/.55,0,1);print('manset',dw.min().round(2))
    Q=P+nn*((.10+.13*arm)*cf+.045*(1-cf))[:,None]
    sh=newmesh('kemeja',Q,f);sh.modifiers.new('s','SUBSURF').levels=2
    bpy.context.view_layer.objects.active=sh;sh.select_set(True);bpy.ops.object.modifier_apply(modifier='s')
    col.modifiers.new('c','COLLISION');col.collision.thickness_outer=.05;col.collision.cloth_friction=20
    # pin: manset & kerah & bawah
    me=sh.data;co=np.array([v.co for v in me.vertices]);
    import collections
    ec=collections.Counter();[ec.update([tuple(sorted(e)) for e in p.edge_keys]) for p in me.polygons]
    bd=sorted({v for e,c in ec.items() if c==1 for v in e});vg=sh.vertex_groups.new(name='pin');vg.add(bd,1.0,'REPLACE')
    c=sh.modifiers.new('cl','CLOTH');s=c.settings;s.quality=6;s.mass=.25;s.tension_stiffness=18;s.compression_stiffness=12;s.shear_stiffness=6;s.bending_stiffness=.25;s.shrink_min=-.07;s.vertex_group_mass='pin';s.air_damping=2
    c.collision_settings.distance_min=.03;c.collision_settings.use_self_collision=False
    sc=bpy.context.scene;sc.gravity=(0,0,-9.8);sc.frame_start=1;sc.frame_end=36
    c.point_cache.frame_end=36
    for fr in range(1,37):sc.frame_set(fr)
    KP,KF=evalmesh(sh);print('kemeja',len(KP),KP.min(0).round(2),KP.max(0).round(2))
    bodyP,bodyF=evalmesh(col)
    # ---------- kerudung ----------
    bf=F[G==N.index('body')];hf=bf[(h[bf]>.5).all(1)];hu,hf2=sub(V,hf);HP=V[hu]
    allP=np.r_[HP,KP];allF=[list(x) for x in hf2]+[[i+len(HP) for i in x] for x in KF if KP[x][:,1].mean()>.75 and KP[x][:,2].mean()<1.55]
    bvh=BVHTree.FromPolygons([Vector(p) for p in allP],allF)
    nt=320;th=np.linspace(0,2*np.pi,nt,endpoint=False)     # 0 = depan (+z)
    yc=4.75;zc=.42;elev=np.radians(np.linspace(88,0,46));ys=np.arange(yc-.05,.75,-.045)
    def cast(o,dr):
        o=Vector(o);dr=Vector(dr).normalized();far=o+dr*5;hit=bvh.ray_cast(far,-dr,5)
        return 5-hit[3] if hit[0] is not None else 0
    R1=np.array([[cast((0,yc,zc),(math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e))) for a in th] for e in elev])
    zcy=lambda y:zc-.12*np.clip((3.9-y)/1.5,0,1)
    R2=np.array([[cast((0,y,zcy(y)),(math.sin(a),0,math.cos(a))) for a in th] for y in ys])
    R=np.r_[R1,R2];n1=len(elev)
    R=np.maximum(R,gaussian_filter(R,(3,14),mode=('nearest','wrap')));g_=gaussian_filter(R,(3,12),mode=('nearest','wrap'));mx=np.clip((np.arange(len(R))-14)/16,0,1)[:,None]*(np.arange(len(R))<n1+14)[:,None];R=np.maximum(R,g_)*(1-mx)+(g_+.03)*mx if False else np.where(np.arange(len(R))[:,None]<n1+14,np.maximum(gaussian_filter(R,(5,10),mode=('nearest','wrap')),R*.992),R)
    dy=.045
    # tirai: kain jatuh, tidak masuk ke leher
    front=np.clip(np.cos(th),0,1);k=.20*front+.10*(1-front)
    for i in range(n1,len(R)):R[i]=np.maximum(R[i],R[i-1]-k*dy)
    for i in range(len(R)-2,n1-1,-1):R[i]=np.maximum(R[i],R[i+1]-1.02*dy)
    R=gaussian_filter(R,(3,6),mode=('nearest','wrap'));RR=np.r_[R1,R2];lo=np.r_[np.zeros(n1),np.clip((3.6-ys)/.3,0,1)][:,None];R=np.where(lo>0,np.maximum(R,RR*lo+R*(1-lo)),R);cr=np.clip((26-np.arange(len(R)))/10,0,1)[:,None];R=np.maximum(R,RR*cr)+.085
    # lipatan
    Y=np.r_[yc+R[:n1].mean(1)*np.sin(elev),ys][:,None]*np.ones(nt);T=np.where(th>np.pi,th-2*np.pi,th)[None]*np.ones((len(R),1))
    X=R*np.sin(T);low=np.clip((3.95-Y)/1.6,0,1)
    fan=np.arctan2(X,np.maximum(4.05-Y,.15));fr=np.clip(np.cos(T)*1.6,0,1)
    def crease(x,p=2.2):return (1-np.abs(np.sin(x)))**p
    w=.12*low**.7*fr*(crease(fan*4.2+.5+.35*np.sin(Y*2.1))-.35)+.075*low**.8*fr*(crease(fan*7.3-1.1+.5*np.sin(Y*1.4+1))-.35)
    side=1-fr;w+=.13*low*side*(crease(T*4.1+.4*np.sin(Y*1.7),1.8)-.4)+.06*low*side*(crease(T*9.7+.6*np.sin(Y*2.3+2),2)-.4)
    # kerut halus di pipi & samping kepala, mengikuti arah tarikan ke dagu
    ck=np.exp(-((np.abs(T)-1.15)/.35)**2)*np.clip((5.0-Y)/.8,0,1)*np.clip((Y-3.4)/.5,0,1)
    w+=.03*ck*(crease(np.abs(T)*13+Y*1.2,2)-.35)
    R=R+w
    P1=np.stack([R[:n1]*np.sin(th)*np.cos(elev)[:,None],yc+R[:n1]*np.sin(elev)[:,None],zc+R[:n1]*np.cos(th)*np.cos(elev)[:,None]],-1)
    P2=np.stack([R[n1:]*np.sin(th),np.repeat(ys[:,None],nt,1),zcy(ys)[:,None]+R[n1:]*np.cos(th)],-1)
    PG=np.r_[P1,P2];nr=len(PG)
    cy,ax_,top,bot=4.44,.715,.83,.90
    def field(p):
        x,y,z=p[:,0],p[:,1],p[:,2];b=np.where(y>cy,top+.045*np.exp(-(x/.16)**2),bot);e=np.where(y>cy,2.35,2.05)
        v=((np.abs(x)/ax_)**e+(np.abs(y-cy)/b)**e)**(1/e)-1
        return np.where(z>.42,v,np.maximum(v,.05)+.3)
    seg=np.linalg.norm(np.diff(PG,axis=0),axis=2);arc=np.r_[np.zeros((1,nt)),np.cumsum(seg,0)]
    i0=np.argmin(np.abs(Y[:,0]-3.95));arc=arc-arc[i0]
    hemL=2.95*np.clip(np.cos(th),0,1)**1.3+2.05*np.abs(np.sin(th))**1.2*(np.cos(th)>-9)+2.5*np.clip(-np.cos(th),0,1)**1.3
    hemL=gaussian_filter1d(hemL,6,mode='wrap')*(1+.012*np.sin(4*th+1))
    P=PG.reshape(-1,3).copy();hv=(hemL[None]-arc).reshape(-1)
    idx=np.arange(nr*nt).reshape(nr,nt);j=np.arange(nt);j2=(j+1)%nt;T3=[]
    for i in range(nr-1):
        T3.append(np.c_[idx[i,j],idx[i+1,j],idx[i+1,j2]]);T3.append(np.c_[idx[i,j],idx[i+1,j2],idx[i,j2]])
    cap=len(P);P=np.r_[P,[[0,yc+R[0].mean(),zc]]];hv=np.r_[hv,9];T3.append(np.c_[np.full(nt,cap),idx[0,j],idx[0,j2]]);T3=np.concatenate(T3)
    def clip(P,T,s,ex=None):
        P=list(map(np.array,P));s=list(s);ex=None if ex is None else list(ex);cache={};out=[]
        def cut(a,b):
            k=(min(a,b),max(a,b))
            if k not in cache:
                t=s[a]/(s[a]-s[b]);P.append(P[a]+(P[b]-P[a])*t);s.append(0.);cache[k]=len(P)-1
                if ex is not None:ex.append(ex[a]+(ex[b]-ex[a])*t)
            return cache[k]
        for t in T:
            i=[int(x) for x in t];k=[s[x]>0 for x in i];n=sum(k)
            if n==3:out.append(i)
            elif n==0:continue
            else:
                poly=[]
                for q in range(3):
                    a,b=i[q],i[(q+1)%3]
                    if k[q]:poly.append(a)
                    if k[q]!=k[(q+1)%3]:poly.append(cut(a,b))
                out+= [[poly[0],poly[q],poly[q+1]] for q in range(1,len(poly)-1)]
        return np.array(P),np.array(out),(None if ex is None else np.array(ex))
    P,T3,hv=clip(P,T3,field(P),hv);P,T3,_=clip(P,T3,hv)
    u=np.unique(T3);m=-np.ones(len(P),int);m[u]=range(len(u));P=P[u];faces=m[T3]
    # satukan titik yang nyaris berimpit
    from scipy.spatial import cKDTree
    pr=cKDTree(P).query_pairs(.012,output_type='ndarray');pr=pr[(P[pr[:,0]][:,1]<5.4)];par=np.arange(len(P))
    for a,b in pr:
        while par[a]!=a:a=par[a]
        while par[b]!=b:b=par[b]
        par[max(a,b)]=min(a,b)
    for i in range(len(par)):
        r=i
        while par[r]!=r:r=par[r]
        par[i]=r
    faces=par[faces];faces=faces[(faces[:,0]!=faces[:,1])&(faces[:,1]!=faces[:,2])&(faces[:,0]!=faces[:,2])]
    u=np.unique(faces);m=-np.ones(len(P),int);m[u]=range(len(u));P=P[u];faces=m[faces]
    ec=collections.Counter()
    for f_ in faces:
        for a,b in ((0,1),(1,2),(2,0)):ec[(min(f_[a],f_[b]),max(f_[a],f_[b]))]+=1
    nb=collections.defaultdict(list)
    for (a,b),c_ in ec.items():
        if c_==1:nb[a].append(b);nb[b].append(a)
    P=lap(P,[list(x) for x in faces],2,.35,np.array([0. if i in nb else 1. for i in range(len(P))]))
    hb=BVHTree.FromPolygons([Vector(p) for p in HP],[list(x) for x in hf2])
    eb=np.array([a for a in nb if P[a][1]>3.5 and P[a][2]>.3]);dd=cKDTree(P[eb]).query(P)[0]
    for i in np.where((dd<.5)&(P[:,1]>3.3))[0]:
        co,no,_,_d=hb.find_nearest(Vector(P[i]));w_=max(0,1-dd[i]/.5)**2;tg=np.array(co+no*.05);P[i]=P[i]*(1-w_)+tg*w_
    for _ in range(6):
        Pn=P.copy()
        for a,l in nb.items():Pn[a]=P[a]*.5+P[l].mean(0)*.5
        P=Pn
    # kontur bukaan (untuk pita jahitan)
    start=int(eb[np.argmax(P[eb][:,1])]);loop=[start];prev=-1
    while True:
        nx=[q for q in nb[loop[-1]] if q!=prev]
        if not nx or nx[0]==start or len(loop)>4000:break
        prev=loop[-1];loop.append(nx[0])
    L=P[loop];
    for k_ in range(3):L[:,k_]=gaussian_filter1d(L[:,k_],7,mode='wrap')
    P[loop]=L;near=cKDTree(L).query(P)[0];isb=np.zeros(len(P),bool);isb[loop]=1
    mk=np.clip(1-near/.22,0,1);mk[isb]=0;hm=[i for i in nb if not isb[i]];mk[hm]=0
    P=lap(P,[list(x) for x in faces],25,.5,mk)
    loopP=P[loop];faces=faces.tolist()
    print('kerudung',len(P),len(faces),P.min(0).round(2),P.max(0).round(2))
    pickle.dump(dict(shirt=(KP,KF),hijab=(P,faces),loop=loopP,body=(bodyP,bodyF)),open('garmen.pkl','wb'))
if __name__=='__main__':main()
