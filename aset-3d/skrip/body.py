# menyusun tubuh berpose: hanya kepala dan tangan sebagai kulit; badan selalu berupa lapisan baju
from mhlib import *
SC=1.13
def align(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
MODS={'head/head-round':.30,'head/head-age-decr':.30,'chin/chin-width-decr':.10,'chin/chin-height-decr':.15,'mouth/mouth-scale-horiz-decr':.22,'mouth/mouth-scale-vert-decr':.04,
 'mouth/mouth-upperlip-volume-decr':.32,'mouth/mouth-lowerlip-volume-decr':.36,'mouth/mouth-upperlip-height-decr':.05,'mouth/mouth-lowerlip-height-decr':.10,'nose/nose-scale-horiz-decr':.18,'nose/nose-point-up':.18,'nose/nose-hump-decr':.2}
for q in 'lr':MODS.update({f'eyes/{q}-eye-scale-incr':.55,f'eyes/{q}-eye-height2-incr':.22,f'eyes/{q}-eye-bag-decr':.4,f'cheek/{q}-cheek-volume-incr':.18})
def build(P=None):
    V,VT,F,FT,G,N=load()
    import os
    mods={k:w for k,w in MODS.items() if os.path.exists(R+'targets/'+k+'.target')}
    for k in MODS:
        if k not in mods: print('tak ada',k)
    S=shape(V,.55,'female',mods);B,W=skel(S)
    rots={}
    cfg=P or dict(R=dict(el=(-.45,-1.75,.42),fo=(.78,.42,1.55),roll=70,wr=(0,0,0)),L=dict(el=(.5,-1.75,.5),fo=(-1.05,.2,1.5),roll=-35,wr=(0,0,0)))
    for s in 'LR':
        c=cfg[s]
        up=B[f'upperarm01.{s}']['head'];elb=B[f'lowerarm01.{s}']['head'];wr=B[f'wrist.{s}']['head']
        Ru=align(elb-up,np.array(c['el'],float));rots[f'upperarm01.{s}']=Ru
        d=wr-elb;t=Ru.T@np.array(c['fo'],float);Rl=align(d,t)
        # putar lengan bawah: separuh di lowerarm02, sisanya di pergelangan
        rots[f'lowerarm01.{s}']=Rl
        ax=d/np.linalg.norm(d)
        rots[f'lowerarm02.{s}']=rot(ax,c['roll']*.6)
        rots[f'wrist.{s}']=rot(ax,c['roll']*.4)@rot((1,0,0),c['wr'][0])@rot((0,1,0),c['wr'][1])@rot((0,0,1),c['wr'][2])
        for k,a in c.get('fing',{}).items():
            # tekuk jari terhadap sumbu lokal
            b=f'{k}.{s}'
            rots[b]=rot(np.array(a[:3],float),a[3])
    Pz,M=pose(S,B,W,rots)
    return dict(V=Pz*SC,S=S*SC,VT=VT,F=F,FT=FT,G=G,N=N,B=B,W=W,M=M)
def regions(d):
    W=d['W'];n=len(d['V']);head=np.zeros(n);hand=np.zeros(n);arm=np.zeros(n);tot=np.zeros(n)
    face=[b for b in W if b not in d['B'] or True]
    def under(b,roots):
        while b:
            if b in roots: return True
            b=d['B'][b]['parent']
        return False
    for b,l in W.items():
        if b not in d['B']: continue
        i=np.array([x[0] for x in l],int);w=np.array([x[1] for x in l])
        if len(i)==0: continue
        np.add.at(tot,i,w)
        if under(b,('neck01',)): np.add.at(head,i,w)
        if under(b,('wrist.L','wrist.R')): np.add.at(hand,i,w)
        if under(b,('upperarm01.L','upperarm01.R')): np.add.at(arm,i,w)
    tot[tot==0]=1;return head/tot,hand/tot,arm/tot
