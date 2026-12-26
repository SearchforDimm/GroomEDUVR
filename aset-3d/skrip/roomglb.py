import pickle,numpy as np,json,struct,io
R=pickle.load(open('room.pkl','rb'));buf=io.BytesIO();V=[];A=[];M=[];N=[];T=[];I=[];K=[]
def bv(b):
    while buf.tell()%4:buf.write(b'\0')
    o=buf.tell();buf.write(b);V.append(dict(buffer=0,byteOffset=o,byteLength=len(b)));return len(V)-1
for k,(P,U) in R.items():
    U=U.copy();U[:,1]=1-U[:,1];X=np.c_[P,U].astype('f4');u,inv=np.unique(X.round(5),axis=0,return_inverse=True);inv=inv.ravel()
    p=u[:,:3].astype('f4');A.append(dict(bufferView=bv(p.tobytes()),componentType=5126,count=len(p),type='VEC3',min=p.min(0).tolist(),max=p.max(0).tolist()))
    A.append(dict(bufferView=bv(u[:,3:].astype('f4').tobytes()),componentType=5126,count=len(p),type='VEC2'));A.append(dict(bufferView=bv(inv.astype('u4').tobytes()),componentType=5125,count=len(inv),type='SCALAR'))
    I.append(dict(bufferView=bv(open(f'lm_{k}.jpg','rb').read()),mimeType='image/jpeg'));T.append(dict(source=len(I)-1));K.append(dict(name=k,doubleSided=True,extensions=dict(KHR_materials_unlit={}),pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(T)-1),metallicFactor=0)))
    a=len(A);M.append(dict(name=k,primitives=[dict(attributes=dict(POSITION=a-3,TEXCOORD_0=a-2),indices=a-1,material=len(K)-1)]));N.append(dict(name=k,mesh=len(M)-1))
while buf.tell()%4:buf.write(b'\0')
bb=buf.getvalue();j=json.dumps(dict(asset=dict(version='2.0'),extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=list(range(len(N))))],nodes=N,meshes=M,materials=K,textures=T,images=I,accessors=A,bufferViews=V,buffers=[dict(byteLength=len(bb))])).encode();j+=b' '*(-len(j)%4)
open('kelas.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(bb))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bb),0x004E4942)+bb);print('kelas',len(bb)/1e6)
