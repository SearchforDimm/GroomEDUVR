import numpy as np, json, os
R='mh/makehuman/data/'
def load():
    V=[];VT=[];F=[];FT=[];G=[];g=None;names=[]
    for l in open(R+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': VT.append([float(x) for x in p[1:3]])
        elif p[0]=='g':
            if p[1] not in names: names.append(p[1])
            g=names.index(p[1])
        elif p[0]=='f':
            a=[q.split('/') for q in p[1:]]
            F.append([int(q[0])-1 for q in a]);FT.append([int(q[1])-1 for q in a]);G.append(g)
    return np.array(V),np.array(VT),np.array(F),np.array(FT),np.array(G),names
def target(path,n=19158):
    d=np.zeros((n,3))
    for l in open(R+'targets/'+path+('' if path.endswith('.target') else '.target')):
        p=l.split()
        if len(p)==4 and p[0][0]!='#': d[int(p[0])]=[float(x) for x in p[1:]]
    return d
def shape(V,child=.62,gender='female',mods={}):
    y=1-child;V=V.copy()
    for age,w in (('child',child),('young',y)):
        V+=w*target(f'macrodetails/asian-{gender}-{age}')
        V+=w*target(f'macrodetails/universal-{gender}-{age}-averagemuscle-averageweight')
    for k,w in mods.items(): V+=w*target(k)
    return V
def skel(V):
    s=json.load(open(R+'rigs/default.mhskel'));J={k:V[v].mean(0) for k,v in s['joints'].items()}
    B={}
    for b,d in s['bones'].items(): B[b]=dict(head=J[d['head']],tail=J[d['tail']],parent=d['parent'])
    w=json.load(open(R+'rigs/default_weights.mhw'))['weights']
    return B,w
def rot(axis,deg):
    a=np.asarray(axis,float);a/=np.linalg.norm(a);t=np.radians(deg);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])
    return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def pose(V,B,W,rots):
    """rots: bone->3x3 world-space rotation about bone head (applied before parents)"""
    M={}
    def mat(b):
        if b in M: return M[b]
        L=np.eye(4)
        if b in rots:
            h=B[b]['head'];L[:3,:3]=rots[b];L[:3,3]=h-rots[b]@h
        p=B[b]['parent'];M[b]=(mat(p)@L) if p else L
        return M[b]
    out=np.zeros_like(V);tot=np.zeros(len(V));H=np.c_[V,np.ones(len(V))]
    for b,l in W.items():
        if b not in B: continue
        m=mat(b);i=np.array([x[0] for x in l],int);w=np.array([x[1] for x in l])
        if len(i)==0: continue
        np.add.at(out,i,(H[i]@m.T)[:,:3]*w[:,None]);np.add.at(tot,i,w)
    k=tot>1e-6;out[k]/=tot[k,None];out[~k]=V[~k];return out,M
