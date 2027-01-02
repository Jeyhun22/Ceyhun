"""Pamukkale reconstruction, second look: natural terraces, low 3-storey hotels with balconies, haze, slow real-scale collapse.
HOTEL=stand|front|dry|road|fall python blender/hotel2.py t 1 | a b     (1 unit is about 9 m)"""
from kit import *
import numpy as np,bmesh
mode=os.environ.get('HOTEL','stand');SPP=int(os.environ.get('SPP','20'))
s=reset(w=540,h=960,spp=SPP,world=0);R=random.Random(11);rg=np.random.default_rng(5);s.view_settings.exposure=-.35;s.cycles.volume_step_rate=3;s.cycles.volume_max_steps=64
HAZE=(.80,.72,.62);DUR=3.6
# ---- sky
W=s.world.node_tree;bg=W.nodes['Background'];tc=W.nodes.new('ShaderNodeTexCoord');sp=W.nodes.new('ShaderNodeSeparateXYZ');rp=W.nodes.new('ShaderNodeValToRGB');W.links.new(tc.outputs['Generated'],sp.inputs[0]);W.links.new(sp.outputs[2],rp.inputs[0]);W.links.new(rp.outputs[0],bg.inputs[0]);e=rp.color_ramp.elements
e[0].position=0;e[0].color=(.90,.74,.56,1);e[1].position=.5;e[1].color=(.10,.24,.50,1);m=rp.color_ramp.elements.new(.12);m.color=(.55,.60,.64,1);bg.inputs[1].default_value=.85
# ---- noise
def vn(x,y,seed):
    r=np.random.default_rng(seed).random((256,256));xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);fx=x-xi;fy=y-yi;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);g=lambda a,b:r[a%256,b%256]
    return (g(xi,yi)*(1-fx)+g(xi+1,yi)*fx)*(1-fy)+(g(xi,yi+1)*(1-fx)+g(xi+1,yi+1)*fx)*fy
def fbm(x,y,seed,o=5):return sum(vn(x*2**i,y*2**i,seed+i)*.5**i for i in range(o))/sum(.5**i for i in range(o))
def grid(name,X,Y,Z,mat,attr=None):
    ny,nx=X.shape;V=np.stack([X,Y,Z],-1).reshape(-1,3);a=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)).ravel();F=np.stack([a,a+1,a+nx+1,a+nx],1)
    me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel().astype('f'));me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel().astype('i'));me.polygons.add(len(F));me.polygons.foreach_set('loop_start',(np.arange(len(F))*4).astype('i'));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',[True]*len(F))
    if attr is not None:at=me.attributes.new('wat','FLOAT','POINT');at.data.foreach_set('value',attr.ravel().astype('f'))
    me.materials.append(mat);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
# ---- materials
def N(m,k,**i):
    n=m.node_tree.nodes.new(k)
    for a,b in i.items():n.inputs[a.replace('_',' ')].default_value=b
    return n
def bsdf(m):return next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
trav=plain('trav',(.9,.88,.83),.75);L=trav.node_tree.links;b=bsdf(trav);at=N(trav,'ShaderNodeAttribute');at.attribute_name='wat';mx=N(trav,'ShaderNodeMix');mx.data_type='RGBA'
n1=N(trav,'ShaderNodeTexNoise',Scale=1.6,Detail=8,Roughness=.65);r1=N(trav,'ShaderNodeValToRGB');e=r1.color_ramp.elements;e[0].position=.36;e[0].color=(.55,.47,.36,1);e[1].position=.56;e[1].color=(.93,.90,.85,1);tcx=N(trav,'ShaderNodeTexCoord');mp=N(trav,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(3.2,1,.5);L.new(tcx.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],n1.inputs['Vector']);L.new(n1.outputs[0],r1.inputs[0])
def val(m,v):q=m.node_tree.nodes.new('ShaderNodeValue');q.outputs[0].default_value=v;return q.outputs[0]
def M(m,op,a,b=0.,c=0.,clamp=False):
    q=m.node_tree.nodes.new('ShaderNodeMath');q.operation=op;q.use_clamp=clamp
    for i,z in enumerate((a,b,c)):
        if isinstance(z,(int,float)):q.inputs[i].default_value=z
        else:m.node_tree.links.new(z,q.inputs[i])
    return q.outputs[0]
LEVEL,GREY=val(trav,1),val(trav,0);n3=N(trav,'ShaderNodeTexNoise',Scale=1.1,Detail=4);L.new(tcx.outputs['Object'],n3.inputs['Vector'])
WET=M(trav,'MULTIPLY',at.outputs['Fac'],M(trav,'MULTIPLY',M(trav,'SUBTRACT',M(trav,'MULTIPLY',LEVEL,1.25),n3.outputs[0]),7,clamp=True))
gm=N(trav,'ShaderNodeMix');gm.data_type='RGBA';gm.blend_type='MULTIPLY';gm.inputs[7].default_value=(.40,.385,.36,1);L.new(r1.outputs[0],gm.inputs[6]);L.new(M(trav,'MULTIPLY',M(trav,'SUBTRACT',M(trav,'MULTIPLY',GREY,2.0),n3.outputs[0]),2.5,clamp=True),gm.inputs[0])
L.new(WET,mx.inputs[0]);L.new(gm.outputs[2],mx.inputs[6]);mx.inputs[7].default_value=(.16,.50,.56,1)
ar=N(trav,'ShaderNodeAttribute');ar.attribute_name='road';rm=N(trav,'ShaderNodeMix');rm.data_type='RGBA';L.new(ar.outputs['Fac'],rm.inputs[0]);L.new(mx.outputs[2],rm.inputs[6]);rc=N(trav,'ShaderNodeValToRGB');rc.color_ramp.elements[0].color=(.045,.043,.042,1);rc.color_ramp.elements[1].color=(.13,.125,.12,1);L.new(n3.outputs[0],rc.inputs[0]);L.new(rc.outputs[0],rm.inputs[7]);L.new(rm.outputs[2],b.inputs['Base Color'])
mr=N(trav,'ShaderNodeMapRange');mr.inputs[3].default_value=.8;mr.inputs[4].default_value=.05;L.new(WET,mr.inputs[0]);L.new(mr.outputs[0],b.inputs['Roughness'])
n2=N(trav,'ShaderNodeTexNoise',Scale=26,Detail=6,Roughness=.7);L.new(tcx.outputs['Object'],n2.inputs['Vector']);bp=N(trav,'ShaderNodeBump',Distance=.02);mr2=N(trav,'ShaderNodeMapRange');mr2.inputs[3].default_value=.75;mr2.inputs[4].default_value=.03;L.new(WET,mr2.inputs[0]);L.new(mr2.outputs[0],bp.inputs['Strength']);L.new(n2.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
def wallmat(name,c,dirty=.5):
    m=plain(name,c,.85);b=bsdf(m);L=m.node_tree.links;a=N(m,'ShaderNodeAttribute');a.attribute_name='rest';mp=N(m,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(5,5,1.1);L.new(a.outputs['Vector'],mp.inputs[0]);n=N(m,'ShaderNodeTexNoise',Scale=1.7,Detail=8,Roughness=.68);L.new(mp.outputs[0],n.inputs['Vector']);r=N(m,'ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.34;e[0].color=(*[x*(1-dirty) for x in c],1);e[1].position=.60;e[1].color=(*c,1);L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color'])
    q=N(m,'ShaderNodeTexNoise',Scale=60,Detail=3);L.new(a.outputs['Vector'],q.inputs['Vector']);bp=N(m,'ShaderNodeBump',Distance=.01,Strength=.35);L.new(q.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
stucco=[wallmat('s0',(.72,.64,.50)),wallmat('s1',(.76,.73,.67)),wallmat('s2',(.60,.44,.33))]
conc=wallmat('conc',(.42,.40,.37),.45);glass=plain('glass',(.02,.035,.045),.07);curt=plain('curt',(.55,.50,.42),.9);dark=plain('dark',(.02,.018,.016),.9);rail=plain('rail',(.10,.075,.05),.5);tile=wallmat('tile',(.36,.13,.07),.5)
soil=rock('so',(.24,.17,.10),(.44,.34,.21),2,.6);old=rock('ol',(.42,.33,.22),(.68,.57,.41),3,.5)
# ---- terraces as one height field: contour steps of a warped slope make round basins
nx,ny=1000,760;x=np.linspace(-3.4,3.4,nx);v=np.linspace(0,1,ny);y=.72-5.6*v**1.25;X,Y=np.meshgrid(x,y)
wx=X+.35*(fbm(X*1.3+9,Y*1.3,3)-.5);wy=Y+.35*(fbm(X*1.3,Y*1.3+5,7)-.5)
bil=np.abs(vn(wx*1.55+20,wy*.75+3,21)*2-1)*.95+np.abs(vn(wx*3.4+2,wy*1.7+8,22)*2-1)*.42
S=(.62-Y)*2.35+bil*1.15+.10*fbm(X*9,Y*9,31,3);S=np.maximum(S,0);k=np.floor(S);f=S-k
H=.27;drop=np.clip((f-.80)/.20,0,1);drop=drop*drop*(3-2*drop)
rim=np.exp(-((f-.78)/.045)**2)*.030;basin=-.018*np.clip((.74-f)/.05,0,1)*np.clip(f/.05,0,1)
Z=-(k+drop)*H+rim+basin;drip=np.clip((f-.80)/.05,0,1)*(1-np.clip((f-.985)/.015,0,1));Z+=drip*.05*(fbm(X*16,Y*3,41,3)-.5);Z+=.012*(fbm(X*6,Y*6,51)-.5)*(1-np.clip((.74-f)/.03,0,1))
wat=np.clip((.735-f)/.03,0,1)*np.clip((f-.015)/.03,0,1)*(k>=1)*np.clip((fbm(X*.9+4,Y*1.1,61,2)-.36)/.05,0,1)
Z=np.where(wat>.5,-k*H-.008,Z);road=np.zeros_like(Z)
if mode in('road','grey'):
    yr=-1.55+.34*np.sin(X*1.15+.5);zr=-1.42+.16*X;dd=np.abs(Y-yr);q=np.clip((.30-dd)/.07,0,1);q=q*q*(3-2*q);Z=Z*(1-q)+(zr+.004*fbm(X*20,Y*20,91,2))*q;road=np.clip((.215-dd)/.012,0,1);wat=wat*(1-np.clip((.33-dd)/.05,0,1))
terr=grid('terr',X,Y,Z,trav,wat);ra=terr.data.attributes.new('road','FLOAT','POINT');ra.data.foreach_set('value',road.ravel().astype('f'))
if mode in('road','grey'):
    for i in range(26):
        xx=-3.2+i*.25;p=stone(f'kb{i}',.05,.055,.05,bpy.data.materials.get('kb') or plain('kb',(.78,.76,.72),.8),i,.004,2,.1);p.location=(xx,-1.55+.34*math.sin(xx*1.15+.5)-.245,-1.42+.16*xx+.03)
px,py=np.meshgrid(np.linspace(-9,9,260),np.linspace(.6,11,200));grid('plateau',px,py,.0+.05*(fbm(px*1.5,py*1.5,71)-.5)+np.clip(py-4,0,9)*.03,soil)
# hills far away
for d,h,sd in((16,1.5,81),(26,3.4,82)):
    hx=np.linspace(-16,16,300);t=np.linspace(0,1,12);HX,T=np.meshgrid(hx,t);top=h*(.35+fbm(hx*.16+sd,hx*0,sd,6));grid(f'hill{d}',HX,d+T*3,T*top[None,:]-.2,soil)
def box(name,sz,loc,mat,bev=0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for q in bm.verts:q.co.x*=sz[0];q.co.y*=sz[1];q.co.z*=sz[2]
    return fin(name,bm,loc,mat)
def fin(name,bm,loc,mat):
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    for q in (mat if isinstance(mat,(list,tuple)) else [mat]):me.materials.append(q)
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT');c=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',c);a.data.foreach_set('vector',(c.reshape(-1,3)+np.array(loc,'f')).ravel());o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.location=loc;return o
def multi(name,parts,loc,mats):
    bm=bmesh.new()
    for (sx,sy,sz),(cx,cy,cz),mi in parts:
        r=bmesh.ops.create_cube(bm,size=1)
        for q in r['verts']:q.co=Vector((q.co.x*sx+cx,q.co.y*sy+cy,q.co.z*sz+cz))
        for fc in {fc for q in r['verts'] for fc in q.link_faces}:fc.material_index=mi
    return fin(name,bm,loc,mats)
W_,H_,D_=.36,.31,.62;bodies=[]
def hotel(cx,cy,nx,nz,st):
    for i in range(nx):
        for j in range(nz):
            x0=cx+(i-(nx-1)/2)*W_;z0=.03+j*H_;open_=R.random()
            # front panel: a frame around a balcony door, with curtain, glass, balcony slab and bars
            dw,dh=W_*.56,H_*.70;fw=(W_-dw)/2;P=[((fw,.03,H_),(-(dw+fw)/2,0,0),0),((fw,.03,H_),((dw+fw)/2,0,0),0),((dw,.03,H_-dh),(0,0,dh/2),0),
               ((dw*.5,.008,dh),(-dw*.25,.012,-(H_-dh)/2),1),((dw*.5,.008,dh),(dw*.25,.020,-(H_-dh)/2),2 if open_<.45 else 1),((.012,.02,dh),(0,-.002,-(H_-dh)/2),3),((dw,.02,.012),(0,-.002,dh/2-(H_-dh)/2),3)]
            if j>0:
                P+=[((W_*.94,.13,.016),(0,-.075,-H_/2+.01),4),((W_*.94,.008,.010),(0,-.136,-H_/2+.115),3)]+[((.006,.006,.10),(W_*.94*(q/8-.5),-.136,-H_/2+.065),3) for q in range(9)]
                if R.random()<.35:P.append(((.07,.05,.05),(W_*.3,-.09,-H_/2+.05),5))
            bodies.append((multi('fr',P,(x0,cy-D_/2,z0+H_/2),[stucco[st],glass,curt,rail,conc,stucco[1]]),j,x0))
            for half in(-1,1):bodies.append((box('sl',(W_*.985,D_*.47,.022),(x0,cy+half*D_*.245,z0+H_-.012),conc),j,x0))
            bodies.append((box('bk',(W_*.985,.03,H_*.90),(x0,cy+D_/2,z0+H_*.45),stucco[st]),j,x0))
            bodies.append((box('wl',(.022,D_*.90,H_*.88),(x0-W_/2,cy,z0+H_*.44),stucco[st] if i==0 else conc),j,x0))
            if i==nx-1:bodies.append((box('wl',(.022,D_*.90,H_*.88),(x0+W_/2,cy,z0+H_*.44),stucco[st]),j,x0))
        x0=cx+(i-(nx-1)/2)*W_;zt=.03+nz*H_
        bodies.append((multi('pp',[((W_*.99,.03,.085),(0,0,0),0),((W_*.99,.06,.014),(0,-.005,.048),1)],(x0,cy-D_/2-.005,zt+.045),[stucco[st],tile]),nz,x0))
    for q in range(3):o=box('tank',(.10,.10,.11),(cx+R.uniform(-.4,.4)*nx*W_,cy+.05,.03+nz*H_+.06),curt);bodies.append((o,nz,o.location.x))
hotel(-.62,1.62,4,3,0);hotel(.92,1.95,4,3,1);hotel(.05,3.5,7,3,2)
# ruins in front of and between the hotels
for x,y_,h in ((-1.55,.98,.62),(-1.34,.98,.34),(.16,.98,.58),(.34,1.0,.22),(1.62,1.1,.50)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.045,depth=h,location=(x,y_,h/2));c=bpy.context.object;c.data.materials.append(old);c.rotation_euler=(R.uniform(-.03,.03),R.uniform(-.03,.03),0)
    o=stone('cap',.14,.045,.14,old,int(x*9),.008,3,.1);o.location=(x,y_,h+.02)
for i in range(70):
    p=stone(f'r{i}',R.uniform(.04,.15),R.uniform(.04,.10),R.uniform(.04,.10),old,i,.016,3,.2,.3);p.location=(R.uniform(-2,2),R.uniform(.72,1.15),.02);p.rotation_euler.z=R.uniform(0,3.1)
# trees: cypress and scrub made of many small leaf cards
leaf=[plain(f'lf{i}',c,.9) for i,c in enumerate(((.030,.060,.022),(.050,.085,.030),(.075,.10,.045)))]
def tree(x,y_,h,w,n,k):
    V=[];F=[]
    for _ in range(n):
        u=R.random()**.8;r=w*(1-u)**.6*R.uniform(.55,1) if h>w*3 else w*math.sqrt(max(0,1-(2*u-1)**2))*R.uniform(.6,1);a=R.uniform(0,6.28);c=Vector((x+r*math.cos(a),y_+r*math.sin(a),.03+u*h));z=R.uniform(.012,.028);d1=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()*z;d2=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()*z*.6;q=len(V);V+=[c-d1,c-d2,c+d1,c+d2];F.append((q,q+1,q+2,q+3))
    obj('tr',V,F,leaf[k])
for x,y_,h in ((-1.62,1.9,1.25),(-1.78,2.3,1.45),(.16,1.75,1.05),(.20,2.6,1.35),(1.78,1.6,1.15),(-1.5,3.0,1.3)):tree(x,y_,h,.13,3600,0)
for i in range(16):tree(R.uniform(-2.1,2.1),R.uniform(.85,1.2),R.uniform(.09,.18),R.uniform(.08,.15),700,R.choice((1,2)))
# ---- aerial haze in every surface shader
for m in bpy.data.materials:
    nt=m.node_tree;out=next((q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'),None)
    if not out or not out.inputs[0].links:continue
    src=out.inputs[0].links[0].from_socket;cd=nt.nodes.new('ShaderNodeCameraData');a=nt.nodes.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=-.050;a.inputs[2].default_value=.20;a.use_clamp=False;nt.links.new(cd.outputs['View Z Depth'],a.inputs[0]);ex=nt.nodes.new('ShaderNodeMath');ex.operation='EXPONENT';mn=nt.nodes.new('ShaderNodeMath');mn.operation='MINIMUM';mn.inputs[1].default_value=0;nt.links.new(a.outputs[0],mn.inputs[0]);nt.links.new(mn.outputs[0],ex.inputs[0]);em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(*HAZE,1);em.inputs[1].default_value=.9;mi=nt.nodes.new('ShaderNodeMixShader');nt.links.new(ex.outputs[0],mi.inputs[0]);nt.links.new(em.outputs[0],mi.inputs[1]);nt.links.new(src,mi.inputs[2]);nt.links.new(mi.outputs[0],out.inputs[0])
# ---- collapse
if mode=='fall':
    s.gravity=(0,0,-1.25);bpy.ops.rigidbody.world_add();rw=s.rigidbody_world;rw.substeps_per_frame=14;rw.solver_iterations=16;rw.point_cache.frame_end=120
    def rb(o,typ='ACTIVE',shape='BOX'):
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.rigidbody.object_add();b=o.rigid_body;b.type=typ;b.collision_shape=shape;b.friction=.8;b.restitution=.02;b.use_margin=True;b.collision_margin=0;return b
    g=box('ground',(20,6,.2),(0,3.66,-.09),soil);g.hide_render=True;rb(g,'PASSIVE')
    for o,j,x0 in bodies:
        b=rb(o,shape='CONVEX_HULL');b.linear_damping=.16;b.angular_damping=.45;b.mass=.3;back=o.location.y>2.9
        hit=int(5+j*5+abs(x0+.5)*6+R.uniform(0,7)+(12 if back else 0));b.kinematic=True;b.keyframe_insert('kinematic',frame=1);o.keyframe_insert('location',frame=1);o.keyframe_insert('rotation_euler',frame=1)
        p=o.location.copy();o.keyframe_insert('location',frame=hit-1);o.keyframe_insert('rotation_euler',frame=hit-1)
        o.location=p+Vector((R.uniform(-.004,.004),R.uniform(-.010,.002),-.004));o.rotation_euler=(R.uniform(-.012,.02),R.uniform(-.016,.016),R.uniform(-.008,.008));o.keyframe_insert('location',frame=hit);o.keyframe_insert('rotation_euler',frame=hit);b.keyframe_insert('kinematic',frame=hit);b.kinematic=False;b.keyframe_insert('kinematic',frame=hit+1)
    for i in range(170):
        x=R.uniform(-1.4,1.6);o=stone(f'd{i}',R.uniform(.02,.07),R.uniform(.02,.05),R.uniform(.02,.05),conc,i,.008,2,.2,.3);o.location=(x,R.uniform(1.25,2.0),R.uniform(.25,1.0));b=rb(o);b.linear_damping=.1;b.mass=.05;b.kinematic=True;h=int(8+o.location.z*10+abs(x+.5)*6);b.keyframe_insert('kinematic',frame=h);b.kinematic=False;b.keyframe_insert('kinematic',frame=h+1)
    dm=bpy.data.materials.new('dust');dm.use_nodes=True;n=dm.node_tree.nodes;l=dm.node_tree.links;n.clear();out=n.new('ShaderNodeOutputMaterial');pv=n.new('ShaderNodeVolumePrincipled');pv.inputs['Color'].default_value=(.93,.86,.76,1);pv.inputs['Anisotropy'].default_value=.25;l.new(pv.outputs[0],out.inputs['Volume'])
    def val(v):q=n.new('ShaderNodeValue');q.outputs[0].default_value=v;return q.outputs[0]
    pv.inputs['Emission Color'].default_value=(.86,.77,.65,1)
    def M(op,a,b=0.,c=0.):
        q=n.new('ShaderNodeMath');q.operation=op
        for i,z in enumerate((a,b,c)):
            if isinstance(z,(int,float)):q.inputs[i].default_value=z
            else:l.new(z,q.inputs[i])
        return q.outputs[0]
    gp=n.new('ShaderNodeNewGeometry').outputs['Position'];xyz=n.new('ShaderNodeSeparateXYZ');l.new(gp,xyz.inputs[0]);GROW,DENS,FLOW=val(0),val(0),val(0)
    mv=n.new('ShaderNodeVectorMath');mv.operation='ADD';cb=n.new('ShaderNodeCombineXYZ');l.new(M('MULTIPLY',FLOW,.35),cb.inputs[1]);l.new(M('MULTIPLY',FLOW,-.55),cb.inputs[2]);l.new(gp,mv.inputs[0]);l.new(cb.outputs[0],mv.inputs[1]);tn=n.new('ShaderNodeTexNoise');tn.noise_dimensions='4D';tn.inputs['Scale'].default_value=2.1;tn.inputs['Detail'].default_value=5;tn.inputs['Roughness'].default_value=.62;tn.inputs['Distortion'].default_value=.5;l.new(mv.outputs[0],tn.inputs['Vector']);l.new(M('MULTIPLY',FLOW,.25),tn.inputs['W'])
    # soft body: distance from the heap, in units that grow with time
    dx=M('DIVIDE',M('SUBTRACT',xyz.outputs[0],.1),M('ADD',M('MULTIPLY',GROW,1.5),.9));dy=M('DIVIDE',M('SUBTRACT',xyz.outputs[1],1.55),M('ADD',M('MULTIPLY',GROW,1.0),.5));dz=M('DIVIDE',xyz.outputs[2],M('ADD',M('MULTIPLY',GROW,1.25),.08));rr=M('SQRT',M('ADD',M('ADD',M('MULTIPLY',dx,dx),M('MULTIPLY',dy,dy)),M('MULTIPLY',dz,dz)))
    d=M('MULTIPLY',M('SUBTRACT',M('ADD',M('SUBTRACT',1,rr),M('MULTIPLY',tn.outputs[0],1.5)),.80),2.2);sm=n.new('ShaderNodeClamp');l.new(d,sm.inputs[0]);dd=M('MULTIPLY',sm.outputs[0],DENS);l.new(dd,pv.inputs['Density']);l.new(M('MULTIPLY',dd,.33),pv.inputs['Emission Strength'])
    dom=box('dom',(6,3.6,2.9),(0,1.75,1.42),dm)
light('SUN',(0,0,0),4.3,(1,.80,.56),.012,(math.radians(62),0,math.radians(58)))
cam=camera(46);last=[0]
def draw(t):
    u=t/DUR
    if mode=='fall':
        f=int(round(t*24))+1
        while last[0]<f:last[0]+=1;s.frame_set(last[0])
        LEVEL.default_value=.12;GREY.default_value=.9;g=eo(cl((t-.30)/3.0))
        for q,v_ in((GROW,g),(DENS,5.0*cl((t-.25)/.5)*(1-.45*u)),(FLOW,t)):q.default_value=v_
        sh=.010*math.exp(-max(0,t-.45)*1.6)*(t>.45);look(cam,(.35-.10*u+sh*math.sin(t*61),-3.55-.25*u,1.30+sh*math.sin(t*47)),(.05,1.6,.42+sh))
    elif mode=='front':look(cam,(lerp(-1.15,-.85,u),lerp(-1.55,-1.15,u),.16),(lerp(-.35,-.45,u),1.3,lerp(.56,.60,u)))
    elif mode=='dry':LEVEL.default_value=1-io(cl((t-.25)/1.9));look(cam,(lerp(.55,.25,u),lerp(-4.5,-4.1,u),lerp(.55,.25,u)),(.05,-.9,-.72))
    elif mode=='road':LEVEL.default_value=.10;look(cam,(lerp(-1.25,-.55,io(u)),lerp(-4.1,-3.9,u),lerp(.35,.15,u)),(.15,-1.1,-1.0))
    elif mode=='grey':LEVEL.default_value=0;GREY.default_value=io(cl((t-.1)/1.5));look(cam,(lerp(.30,.15,u),lerp(-4.9,-4.5,u),lerp(.75,.65,u)),(0,-.7,-.62))
    else:look(cam,(lerp(-.75,.10,io(u)),lerp(-4.9,-4.15,u),lerp(1.75,1.45,u)),(0,1.5,.10))
if mode=='fall' and sys.argv[1]!='t':
    for i in range(1,int(sys.argv[1])+1):s.frame_set(i);last[0]=i
go(draw,DUR,'/tmp/bl/h2_'+mode)
