from body import *
def ik(s,g,l1,l2,pole):
    d=g-s;L=min(np.linalg.norm(d),(l1+l2)*.999);u=d/np.linalg.norm(d)
    a=(l1*l1-l2*l2+L*L)/(2*L);h=np.sqrt(max(l1*l1-a*a,0));p=pole-(pole@u)*u;p/=np.linalg.norm(p)
    e=s+u*a+p*h;return e
def solve(sit=dict(R=(-.62,.42,2.25),L=(.62,.42,2.25)),palm=dict(R=(.75,.55,-.35),L=(-.75,.55,-.35)),curl=38,hd=dict(R=(.25,.25,1),L=(-.25,.25,1))):
    V,VT,F,FT,G,N=load();import os
    mods={k:w for k,w in MODS.items() if os.path.exists(R+'targets/'+k+'.target')}
    S=shape(V,.62,'female',mods);B,W=skel(S);rots={}
    for s in 'LR':
        sg=1 if s=='L' else -1
        up=B[f'upperarm01.{s}']['head'];el=B[f'lowerarm01.{s}']['head'];wr=B[f'wrist.{s}']['head']
        e=ik(up,np.array(sit[s]),np.linalg.norm(el-up),np.linalg.norm(wr-el),np.array([sg*.55,-1,-.25]))
        g=up+(e-up)
        Ru=align(el-up,e-up);rots[f'upperarm01.{s}']=Ru
        fo=np.array(sit[s])-e;ax=(wr-el)/np.linalg.norm(wr-el);Rl0=align(wr-el,Ru.T@fo);rots[f'lowerarm01.{s}']=Rl0
        mid=B[f'finger3-1.{s}']['head'];ix=B[f'finger2-1.{s}']['head'];pk=B[f'finger5-1.{s}']['head']
        nrm=np.cross(ix-wr,pk-wr)*(-sg);nrm/=np.linalg.norm(nrm)   # arah telapak
        if True:
            # telapak dari ibu jari: sisi tempat ibu jari menekuk
            th=B[f'finger1-3.{s}']['tail']-(ix+pk)/2
            if th@nrm<0:nrm=-nrm
        hdir=(mid-wr)/np.linalg.norm(mid-wr)
        # orientasi tangan sasaran
        def frame(a,b):
            a=a/np.linalg.norm(a);b=b-(b@a)*a;b/=np.linalg.norm(b);return np.c_[a,b,np.cross(a,b)]
        T=frame(np.array(hd[s],float),np.array(palm[s],float))@frame(hdir,nrm).T
        Q=(Ru@Rl0).T@T            # rotasi total pergelangan di ruang lokal
        # bagi puntiran ke lowerarm02
        q=Q;tw=np.arctan2(ax@np.array([q[2,1]-q[1,2],q[0,2]-q[2,0],q[1,0]-q[0,1]]),1+np.trace(q))*2*180/np.pi
        tw=(tw+180)%360-180
        t2=rot(ax,tw*.55);rots[f'lowerarm02.{s}']=t2;rots[f'wrist.{s}']=t2.T@Q
        print(s,'puntir',round(tw))
        c=np.cross(hdir,nrm)
        for f in (2,3,4,5):
            for j,k in ((1,.75),(2,1.15),(3,.8)):
                b=f'finger{f}-{j}.{s}';dv=B[b]['tail']-B[b]['head'];cx=np.cross(dv/np.linalg.norm(dv),nrm);cx/=np.linalg.norm(cx)
                rots[b]=rot(cx,curl*k*(1+.08*(f-2)))
        dv=B[f'finger1-2.{s}']['tail']-B[f'finger1-2.{s}']['head'];cx=np.cross(dv/np.linalg.norm(dv),(ix-wr)/np.linalg.norm(ix-wr));cx/=np.linalg.norm(cx)
        rots[f'finger1-2.{s}']=rot(cx,18);rots[f'finger1-3.{s}']=rot(cx,22)
    Pz,M=pose(S,B,W,rots);J={b:(M[b]@np.r_[B[b]['head'],1])[:3]*SC for b in B}
    return dict(V=Pz*SC,S=S*SC,VT=VT,F=F,FT=FT,G=G,N=N,B=B,W=W,M=M,J=J)
