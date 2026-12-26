import bpy,math,random,sys,numpy as np,pickle,cv2
from PIL import Image,ImageDraw,ImageFilter
from mathutils import Vector
import garmen as g
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
# koordinat Blender: x kanan (dari pemirsa), y = -z three (menjauh = +y), z atas. Tokoh di (0,0)
W,DB,DF,H=6.6,4.6,3.2,3.1    # lebar, ke belakang tokoh, ke belakang pemirsa, tinggi
def M(name,build):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.8;b.inputs['Specular IOR Level'].default_value=.0
    def n(t,**k):
        x=nt.nodes.new(t)
        for a,v in k.items():
            if a in x.inputs:x.inputs[a].default_value=v
            else:setattr(x,a,v)
        return x
    build(nt,b,n,lambda a,b_:nt.links.new(a,b_));return m
def ramp(n,cols):
    r=n('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position,e[0].color=cols[0][0],(*cols[0][1],1);e[1].position,e[1].color=cols[-1][0],(*cols[-1][1],1)
    for p,c in cols[1:-1]:q=e.new(p);q.color=(*c,1)
    return r
def flat(c):return lambda nt,b,n,l:b.inputs['Base Color'].__setattr__('default_value',(*c,1))
def noisy(c1,c2,s=6,d=6):
    def f(nt,b,n,l):
        co=n('ShaderNodeTexCoord');t=n('ShaderNodeTexNoise',Scale=s,Detail=d);l(co.outputs['Object'],t.inputs['Vector']);r=ramp(n,[(.35,c1),(.65,c2)]);l(t.outputs[0],r.inputs[0]);l(r.outputs[0],b.inputs['Base Color'])
    return f
def wood(c1,c2,ax=0,s=1):
    def f(nt,b,n,l):
        co=n('ShaderNodeTexCoord');mp=n('ShaderNodeMapping');sv=[22*s,22*s,22*s];sv[ax]=1.3*s;mp.inputs['Scale'].default_value=sv;l(co.outputs['Object'],mp.inputs[0])
        t=n('ShaderNodeTexNoise',Scale=1.6,Detail=9,Roughness=.62,Distortion=.8);l(mp.outputs[0],t.inputs['Vector']);r=ramp(n,[(.28,c1),(.5,tuple((a+b_)/2 for a,b_ in zip(c1,c2))),(.72,c2)]);l(t.outputs[0],r.inputs[0]);l(r.outputs[0],b.inputs['Base Color'])
    return f
def tiles(nt,b,n,l):
    co=n('ShaderNodeTexCoord');t=n('ShaderNodeTexBrick',offset=0.0);t.inputs['Scale'].default_value=1;t.inputs['Brick Width'].default_value=.4;t.inputs['Row Height'].default_value=.4;t.inputs['Mortar Size'].default_value=.004;t.inputs['Color1'].default_value=(.62,.57,.48,1);t.inputs['Color2'].default_value=(.56,.51,.43,1);t.inputs['Mortar'].default_value=(.24,.21,.18,1)
    l(co.outputs['Object'],t.inputs['Vector']);k=n('ShaderNodeTexNoise',Scale=9,Detail=8);l(co.outputs['Object'],k.inputs['Vector']);mx=n('ShaderNodeMixRGB',blend_type='MULTIPLY');mx.inputs[0].default_value=.35;l(t.outputs[0],mx.inputs[1]);l(k.outputs[0],mx.inputs[2]);l(mx.outputs[0],b.inputs['Base Color'])
def wall(nt,b,n,l):
    co=n('ShaderNodeTexCoord');s=n('ShaderNodeSeparateXYZ');l(co.outputs['Object'],s.inputs[0]);r=ramp(n,[(0,(.105,.23,.235)),(.37,(.105,.23,.235)),(.371,(.70,.63,.50)),(1,(.70,.63,.50))]);r.color_ramp.interpolation='CONSTANT';dv=n('ShaderNodeMath',operation='DIVIDE');dv.inputs[1].default_value=H;l(s.outputs[2],dv.inputs[0]);l(dv.outputs[0],r.inputs[0])
    k=n('ShaderNodeTexNoise',Scale=2.2,Detail=9,Roughness=.65);l(co.outputs['Object'],k.inputs['Vector']);q=ramp(n,[(.3,(.80,.80,.80)),(.6,(1,1,1))]);l(k.outputs[0],q.inputs[0]);mx=n('ShaderNodeMixRGB',blend_type='MULTIPLY');mx.inputs[0].default_value=1;l(r.outputs[0],mx.inputs[1]);l(q.outputs[0],mx.inputs[2]);l(mx.outputs[0],b.inputs['Base Color'])
mt=dict(lantai=M('lantai',tiles),dinding=M('dinding',wall),plafon=M('plafon',noisy((.72,.72,.69),(.80,.80,.77),3)),kayu=M('kayu',wood((.20,.095,.04),(.46,.26,.12))),kayu2=M('kayu2',wood((.15,.07,.03),(.36,.19,.09),2)),kusen=M('kusen',wood((.30,.16,.07),(.44,.26,.13),2)),papan=M('papan',noisy((.80,.82,.82),(.86,.88,.88),2)),alu=M('alu',flat((.55,.56,.58))),gabus=M('gabus',noisy((.36,.22,.12),(.50,.33,.19),40)),besi=M('besi',flat((.12,.13,.15))),
 kipas=M('kipas',flat((.75,.76,.76))),hijau=M('hijau',noisy((.03,.10,.03),(.10,.24,.07),14)),pot=M('pot',flat((.42,.17,.09))))
import os
def paper(i):
    """poster dan kertas tugas buatan sendiri"""
    r=random.Random(i);w,h=[(420,560),(560,400),(400,400)][i%3];bg=[(244,232,196),(206,226,222),(246,214,188),(226,222,240),(250,246,232)][i%5];im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im);ac=[(190,70,52),(32,104,110),(210,140,40),(70,84,140)][i%4]
    d.rectangle((0,0,w,int(h*.17)),fill=ac);d.rectangle((w*.12,h*.065,w*.88,h*.105),fill=(255,255,250))
    k=i%4
    if k==0:
        for q in range(5):d.ellipse((w*.1+q*w*.16,h*.3+(q%2)*40,w*.1+q*w*.16+58,h*.3+(q%2)*40+58),fill=[(222,160,60),(200,84,60),(60,130,120),(90,96,160),(150,170,80)][q])
    elif k==1:
        pts=[(w*.1+q*w*.1,h*(.75-.35*r.random())) for q in range(9)];d.line(pts,fill=ac,width=7)
    elif k==2:
        for q in range(4):d.rectangle((w*.14+q*w*.19,h*(.7-.09*r.randint(1,5)),w*.14+q*w*.19+w*.13,h*.74),fill=[ac,(60,120,120),(220,160,70),(120,120,160)][q])
    else:
        d.polygon([(w*.5,h*.24),(w*.8,h*.68),(w*.2,h*.68)],fill=(96,150,120));d.ellipse((w*.62,h*.24,w*.76,h*.24+w*.14),fill=(238,190,80))
    for q in range(4):d.rectangle((w*.1,h*(.79+.045*q),w*(.6+.3*r.random()),h*(.79+.045*q)+7),fill=(96,92,88))
    p=f'/tmp/poster{i}.png';im.save(p);return p
def pmat(i):
    def f(nt,b,n,l):t=n('ShaderNodeTexImage');t.image=bpy.data.images.load(paper(i));l(t.outputs[0],b.inputs['Base Color'])
    return M('poster%d'%i,f)
coll=dict(ruang=[],perabot=[],meja=[])
def link(o,grp):bpy.context.collection.objects.link(o);coll[grp].append(o);return o
def box(grp,m,c,s,rz=0,bev=0,name='b'):
    x,y,z=[a/2 for a in s];V=[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)];F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);o=bpy.data.objects.new(name,me);me.materials.append(mt[m] if isinstance(m,str) else m);o.location=c;o.rotation_euler[2]=rz;link(o,grp)
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=2
    return o
def plane(grp,m,pts,uv=True):
    me=bpy.data.meshes.new('p');me.from_pydata(pts,[],[(0,1,2,3)]);u=me.uv_layers.new(name='UVMap')
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]):u.data[i].uv=c
    me.materials.append(mt[m] if isinstance(m,str) else m);o=bpy.data.objects.new('p',me);return link(o,grp)
x0,x1,y0,y1=-W/2,W/2,-DF,DB
plane('ruang','lantai',[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)]);plane('ruang','plafon',[(x0,y1,H),(x1,y1,H),(x1,y0,H),(x0,y0,H)])
plane('ruang','dinding',[(x0,y1,0),(x1,y1,0),(x1,y1,H),(x0,y1,H)]);plane('ruang','dinding',[(x1,y0,0),(x0,y0,0),(x0,y0,H),(x1,y0,H)])
plane('ruang','dinding',[(x1,y1,0),(x1,y0,0),(x1,y0,H),(x1,y1,H)])
# dinding kiri berjendela
wy=[(-2.4,-.9),(-.45,1.05),(1.5,3.0)];zb,zt=1.0,2.45
def lw(a,b,c,d):plane('ruang','dinding',[(x0,a,c),(x0,b,c),(x0,b,d),(x0,a,d)])
lw(y0,y1,0,zb);lw(y0,y1,zt,H);prev=y0
for a,b in wy:lw(prev,a,zb,zt);prev=b
lw(prev,y1,zb,zt)
for a,b in wy:
    m_=(a+b)/2
    for y,w_ in((a,.07),(b,.07),(m_,.055)):box('ruang','kusen',(x0+.02,y,(zb+zt)/2),(.12,w_,zt-zb+.07),bev=.006)
    for z in(zb,zt,2.02):box('ruang','kusen',(x0+.02,m_,z),(.13 if z==zb else .11,b-a+.07,.06),bev=.006)
    box('ruang','kusen',(x0+.09,m_,zb-.02),(.2,b-a+.18,.035),bev=.006)
    for s in(-1,1):          # kisi-kisi atas
        for k in range(4):o=box('ruang','kusen',(x0+.02,m_+s*(b-a)/4,2.09+k*.09),(.075,(b-a)/2-.07,.01));o.rotation_euler[1]=math.radians(38)
# pinggiran lantai
for c,s in(((0,y1-.012,.06),(W,.024,.12)),((x1-.012,(y0+y1)/2,.06),(.024,DB+DF,.12)),((x0+.012,(y0+y1)/2,.06),(.024,DB+DF,.12))):box('ruang','kayu2',c,s)
# papan pajangan belakang + poster
box('ruang','gabus',(-.55,y1-.02,1.72),(2.7,.03,1.2));
for c,s in(((-.55,y1-.03,2.34),(2.78,.05,.05)),((-.55,y1-.03,1.10),(2.78,.05,.05)),((-1.92,y1-.03,1.72),(.05,.05,1.28)),((.82,y1-.03,1.72),(.05,.05,1.28))):box('ruang','kusen',c,s,bev=.006)
def poster(i,cx,cz,w,h,rot=0,yy=None):
    c,s=math.cos(rot),math.sin(rot);P=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)];plane('ruang',pmat(i),[(cx+a*c-b*s,(yy or y1-.04),cz+a*s+b*c) for a,b in P])
for i,(cx,cz,w,h,r) in enumerate([(-1.58,1.86,.40,.54,.03),(-1.08,1.97,.44,.32,-.04),(-1.10,1.45,.30,.30,.05),(-.58,1.74,.42,.56,-.015),(-.02,1.98,.42,.30,.04),(-.05,1.50,.30,.40,-.05),(.46,1.76,.36,.48,.03),(-1.62,1.33,.28,.20,-.06)]):poster(i,cx,cz,w,h,r)
# lemari buku & pintu di dinding belakang kanan
box('ruang','kusen',(2.15,y1-.03,1.05),(1.02,.09,2.12),bev=.01);box('ruang','kayu2',(2.15,y1-.085,1.03),(.86,.05,2.0),bev=.008)
for z in(.55,1.45):box('ruang','kayu',(2.15,y1-.115,z),(.62,.02,.62),bev=.012)
box('ruang','alu',(1.80,y1-.15,1.02),(.03,.07,.12),bev=.006)
# jam dinding
def cyl(grp,m,c,r,h_,ax='z',seg=40):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h_,vertices=seg,location=c,rotation=(math.radians(90) if ax=='y' else 0,0,0));o=bpy.context.object;bpy.context.collection.objects.unlink(o);o.data.materials.append(mt[m]);return link(o,grp)
cyl('ruang','besi',(1.27,y1-.03,2.42),.17,.05,'y');cyl('ruang','papan',(1.27,y1-.058,2.42),.15,.01,'y')
for a,l_,w_ in((math.radians(145),.085,.012),(math.radians(-60),.12,.008)):o=box('ruang','besi',(1.27+math.sin(a)*l_/2,y1-.067,2.42+math.cos(a)*l_/2),(w_,.004,l_));o.rotation_euler[1]=a
# lampu & kipas
for y in(1.2,3.3):box('ruang','kipas',(-1.2,y,H-.05),(.16,1.25,.07),bev=.01)
cyl('perabot','kipas',(.9,2.2,H-.18),.025,.36);cyl('perabot','kipas',(.9,2.2,H-.38),.12,.1)
for k in range(3):a=k*2.094+.4;o=box('perabot','kipas',(.9+math.cos(a)*.42,2.2+math.sin(a)*.42,H-.38),(.62,.13,.012),rz=a)
# meja & kursi
def desk(grp,x,y,rz=0,full=True):
    def P(dx,dy):return(x+dx*math.cos(rz)-dy*math.sin(rz),y+dx*math.sin(rz)+dy*math.cos(rz))
    T=.675;D=.48;L=1.2
    box(grp,'kayu',(*P(0,0),T-.0135),(L,D,.027),rz,.006)
    for sx in(-1,1):
        for sy in(-1,1):box(grp,'kayu2',(*P(sx*(L/2-.05),sy*(D/2-.05)),(T-.027)/2),(.045,.045,T-.027),rz,.004)
        box(grp,'kayu2',(*P(sx*(L/2-.05),0),T-.075),(.022,D-.1,.09),rz)
    box(grp,'kayu2',(*P(0,-(D/2-.05)),T-.17),(L-.12,.018,.28),rz);box(grp,'kayu2',(*P(0,.0),T-.16),(L-.12,D-.12,.014),rz)
def chair(grp,x,y,rz=0):
    def P(dx,dy):return(x+dx*math.cos(rz)-dy*math.sin(rz),y+dx*math.sin(rz)+dy*math.cos(rz))
    box(grp,'kayu',(*P(0,0),.43),(.40,.38,.022),rz,.006)
    for sx in(-1,1):box(grp,'kayu2',(*P(sx*.175,-.165),.21),(.036,.036,.42),rz,.003);box(grp,'kayu2',(*P(sx*.175,.17),.43),(.036,.036,.86),rz,.003)
    for z in(.60,.72,.83):box(grp,'kayu',(*P(0,.172),z),(.35,.018,.075),rz,.004)
desk('meja',0,-.40);chair('meja',0,.16)          # meja tokoh (tepi belakang di y=-.16)
for i,(x,y) in enumerate([(-1.75,.45),(1.75,.5),(-1.75,1.85),(0,1.75),(1.75,1.9),(-1.75,3.2),(0,3.15),(1.7,3.2),(1.85,-1.0),(-1.9,-1.1)]):
    r=random.uniform(-.03,.03);desk('perabot',x,y,r);chair('perabot',x-.28,y+.44,r+random.uniform(-.12,.12));chair('perabot',x+.29,y+.46,r+random.uniform(-.12,.12))
# benda kecil
col=[(.55,.12,.09),(.10,.24,.36),(.72,.50,.16),(.14,.33,.24),(.80,.76,.68)]
bm=[M('buku%d'%i,flat(c)) for i,c in enumerate(col)];kr=M('kertas',flat((.82,.80,.74)))
def books(grp,x,y,z,n,sd,rz0=0):
    q=random.Random(sd)
    for i in range(n):
        w,l_,t=q.uniform(.15,.19),q.uniform(.21,.25),q.uniform(.012,.028);r=rz0+q.uniform(-.2,.2);box(grp,kr,(x,y,z+t/2),(w-.006,l_-.006,t*.72),r);box(grp,bm[q.randrange(5)],(x,y,z+t-.002),(w,l_,.003),r,.001);box(grp,bm[q.randrange(5)],(x,y,z+.002),(w,l_,.003),r);z+=t
books('meja',-.44,-.36,.675,2,5,.25);books('perabot',1.75,.5,.675,3,2);books('perabot',-1.95,1.85,.675,2,8);books('perabot',.2,3.1,.675,4,9)
# tas di kursi sebelah
def bag(x,y,z,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.scale=(.30,.16,.40);bpy.context.collection.objects.unlink(o);o.data.materials.append(m);s=o.modifiers.new('b','BEVEL');s.width=.18;s.segments=5;link(o,'perabot')
bag(1.45,.86,.65,bm[1]);bag(-2.05,2.24,.65,bm[0])
# pot tanaman di ambang jendela
for y in(-.1,2.6):
    cyl('ruang','pot',(x0+.13,y,1.07),.055,.12)
    for k in range(16):
        a=random.random()*6.28;t=random.uniform(.1,.24);p=Vector((x0+.13,y,1.12));q=p+Vector((math.cos(a)*t*.6,math.sin(a)*t*.6,t));s_=Vector((-math.sin(a),math.cos(a),0))*.022;mid=(p+q)/2+Vector((0,0,.03));plane('ruang','hijau',[p,mid-s_,q,mid+s_])
# penghalang cahaya: tokoh
D=pickle.load(open('garmen.pkl','rb'));blk=[]
for P,F in(D['shirt'],D['hijab']):
    o=g.newmesh('halang',np.asarray(P)/10+[0,.67,0],F);w=M('putih',flat((.8,.8,.82)));o.data.materials.append(w);blk.append(o)
# cahaya
sun=bpy.data.lights.new('sun','SUN');sun.energy=13;sun.angle=.025;sun.color=(1,.74,.46);so=bpy.data.objects.new('sun',sun);so.rotation_euler=Vector((-1,-.30,.47)).to_track_quat('Z','Y').to_euler();bpy.context.collection.objects.link(so)
for a,b in wy:
    l=bpy.data.lights.new('w','AREA');l.shape='RECTANGLE';l.size=b-a;l.size_y=zt-zb;l.energy=170;l.color=(.86,.92,1);o=bpy.data.objects.new('w',l);o.location=(x0-.12,(a+b)/2,(zb+zt)/2);o.rotation_euler=Vector((-1,0,0)).to_track_quat('Z','Y').to_euler();bpy.context.collection.objects.link(o)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.5
fl=bpy.data.lights.new('isi','AREA');fl.energy=34;fl.size=4;fl.color=(1,.95,.88);fo=bpy.data.objects.new('isi',fl);fo.location=(.4,-1.6,3.0);bpy.context.collection.objects.link(fo)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.max_bounces=5;sc.view_settings.view_transform='Standard'
objs={}
for k,l in coll.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in l:
        o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.convert(target='MESH')
    # simpan uv gambar, lalu gabung
    for o in l:
        if not o.data.uv_layers:o.data.uv_layers.new(name='UVMap')
        o.data.uv_layers[0].name='UVMap'
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);bpy.ops.object.join();o=bpy.context.object;o.name=k;objs[k]=o
    o.data.uv_layers.new(name='LM');o.data.uv_layers['LM'].active=True
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0012 if k!='meja' else .003,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
    print(k,len(o.data.polygons))
# gambar berposter memakai UVMap
for m in bpy.data.materials:
    if m.name.startswith('poster'):
        nt=m.node_tree;u=nt.nodes.new('ShaderNodeUVMap');u.uv_map='UVMap';t=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0];nt.links.new(u.outputs[0],t.inputs[0])
if '--lihat' in sys.argv:
    c=bpy.data.cameras.new('c');c.lens=22;o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);o.location=(0,-1.32,1.2);o.rotation_euler=(Vector((0,0,1.05))-Vector(o.location)).to_track_quat('-Z','Y').to_euler();sc.camera=o;sc.render.resolution_x,sc.render.resolution_y=960,600;sc.cycles.samples=48;sc.cycles.use_denoising=True;sc.render.filepath='/tmp/room.png';bpy.ops.render.render(write_still=True);sys.exit()
def bake(o,kind,size,spp):
    im=bpy.data.images.new(o.name+kind,size,size,float_buffer=True,alpha=False);nds=[]
    for s in o.data.materials:
        n=s.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;s.node_tree.nodes.active=n;nds.append((s,n))
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;sc.cycles.samples=spp;b=sc.render.bake;b.margin=6;b.use_pass_direct=b.use_pass_indirect=(kind=='L');b.use_pass_color=(kind=='C')
    bpy.ops.object.bake(type='DIFFUSE');a=np.array(im.pixels[:],np.float32).reshape(size,size,4)[::-1,:,:3].copy()
    for s,n in nds:s.node_tree.nodes.remove(n)
    return a
out={}
for k,(cs,ls,spp) in dict(ruang=(2048,1024,72),perabot=(2048,1024,56),meja=(1024,512,160)).items():
    o=objs[k];C=bake(o,'C',cs,3);L=bake(o,'L',ls,spp)
    L=np.log1p(np.clip(L,0,30)).astype(np.float32);L=cv2.bilateralFilter(L,7,.22,3);L=cv2.bilateralFilter(L,5,.12,2);L=np.expm1(cv2.resize(L,(cs,cs),interpolation=cv2.INTER_CUBIC))
    X=C*np.clip(L,0,None);X=X*1.0;X=X*(2.51*X+.03)/(X*(2.43*X+.59)+.14)      # tonemap ACES
    X=np.clip(X,0,1);X=np.where(X<=.0031308,X*12.92,1.055*X**(1/2.4)-.055);Image.fromarray((X*255).astype(np.uint8)).save(f'lm_{k}.jpg',quality=86)
    me=o.data;me.calc_loop_triangles();uv=me.uv_layers['LM'].data;P=[];U=[]
    for t in me.loop_triangles:
        for li in t.loops:
            v=me.vertices[me.loops[li].vertex_index].co;P.append((v.x,v.z,-v.y));U.append(tuple(uv[li].uv))
    out[k]=(np.array(P,'f4'),np.array(U,'f4'));print(k,'selesai',len(P)//3,flush=True)
pickle.dump(out,open('room.pkl','wb'))
