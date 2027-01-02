"""Pamukkale reconstruction: hotels on the white terraces. HOTEL=stand|fall python blender/hotel.py t 1 | a b"""
from kit import *
mode=os.environ.get('HOTEL','stand')
s=reset(w=486,h=864,spp=9,world=.75);s.view_settings.exposure=-.15;R=random.Random(7)
trav=rock('tr',(.62,.58,.52),(.92,.90,.86),1.4,.35,.8,strata=34,pits=.3)
water=plain('wa',(.08,.42,.50),.08);soil=rock('so',(.26,.19,.11),(.45,.35,.2),2,.6)
old=rock('ol',(.42,.32,.2),(.66,.54,.36),3,.5)
wall=[plain(f'w{i}',c,.7) for i,c in enumerate(((.78,.66,.48),(.70,.45,.30),(.72,.72,.68)))]
glass=plain('gl',(.025,.05,.08),.12);roof=plain('ro',(.38,.09,.05),.6);trim=plain('tm',(.86,.84,.80),.6)
import bmesh
def box(name,sz,loc,mat,bev=.008):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co.x*=sz[0];v.co.y*=sz[1];v.co.z*=sz[2]
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.materials.append(mat);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.location=loc
    return o
# terraces: scalloped steps falling toward the camera (-y), each rim holding a pool
def lobe(x,k):return .34*abs(math.sin(x*1.5+k*1.9))+.16*abs(math.sin(x*3.7+k*.7))
for k in range(8):
    z=-k*.34;front=-.2-k*.62
    def slab(u,v,k=k,z=z,front=front):
        x=lerp(-6,6,u);y0=front-lobe(x,k);y=lerp(y0,front+1.25,v);lip=.035 if v<.07 else 0
        return ((x,y,z+lip-(0 if v>0.001 else .02)),(0,0,1))
    rough_grid(f't{k}',slab,150,14,trav,.022,3,k)
    def face(u,v,k=k,z=z,front=front):
        x=lerp(-6,6,u);y0=front-lobe(x,k)-.05*math.sin(v*math.pi);return ((x,y0+.06*v*0,lerp(z-.40,z+.03,v)),(0,-1,0))
    rough_grid(f'f{k}',face,220,6,trav,.05,6,k+3)
    def pool(u,v,k=k,z=z,front=front):
        x=lerp(-6,6,u);y0=front-lobe(x,k)+.07;y=lerp(y0,max(y0+.05,front+.08),v);return ((x,y,z+.014),(0,0,1))
    obj_=rough_grid(f'p{k}',pool,120,2,water,0,1,0,False)
rough_grid('plateau',lambda u,v:((lerp(-7,7,u),lerp(.95,7,v),.03),(0,0,1)),40,30,soil,.04,1)
# ancient columns and blocks between the hotels
for x,y,h in ((-1.75,1.25,.55),(-1.52,1.25,.72),(-1.29,1.25,.38),(1.55,1.35,.62),(1.80,1.35,.46)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=14,radius=.062,depth=h,location=(x,y,h/2+.03));c=bpy.context.object;c.data.materials.append(old);box('cap',(.17,.17,.05),(x,y,h+.055),old)
for i in range(46):
    p=stone(f'r{i}',R.uniform(.07,.22),R.uniform(.06,.16),R.uniform(.05,.12),old,i,.02,3,.2,.3);p.location=(R.uniform(-2.4,2.4),R.uniform(1.0,2.6),.06);p.rotation_euler.z=R.uniform(0,3.1)
cells=[]
def hotel(cx,cy,nx,nz,wm):
    w=.19
    for i in range(nx):
        for j in range(nz):
            x=cx+(i-(nx-1)/2)*w;z=.04+j*w+w/2
            b=box('c',(w-.004,.42,w-.004),(x,cy,z),wm);cells.append(b)
            g=box('g',(w*.52,.012,w*.58),(0,0,0),glass);g.parent=b;g.location=(0,-.214,0)
            f=box('s',(w*.62,.03,w*.07),(0,0,0),trim);f.parent=b;f.location=(0,-.222,-w*.33)
        t=box('ro',(w-.004,.5,.07),(cx+(i-(nx-1)/2)*w,cy,.04+nz*w+.035),roof);cells.append(t)
hotel(-.78,1.75,6,5,wall[0]);hotel(.62,1.62,5,6,wall[2]);hotel(-.05,3.0,8,6,wall[1])
def bush(x,y,k):
    for i in range(7):
        o=stone(f'b{k}{i}',.16,.16,.2,bpy.data.materials.get('bu') or plain('bu',(.025,.09,.025),.9),i+k*9,.07,4,.9);o.location=(x+R.uniform(-.09,.09),y+R.uniform(-.06,.06),.12+R.uniform(-.03,.12))
for k,(x,y) in enumerate(((-2.1,2.0),(1.65,2.1),(2.2,1.3),(-2.3,1.1),(-1.5,2.9),(1.3,3.2),(.05,1.3))):bush(x,y,k)
dust=[]
if mode=='fall':
    bpy.ops.rigidbody.world_add();rw=s.rigidbody_world;rw.substeps_per_frame=10;rw.solver_iterations=10;rw.point_cache.frame_end=140
    g=box('ground',(14,6,.1),(0,4,-.01),soil);bpy.context.view_layer.objects.active=g;bpy.ops.rigidbody.object_add();g.rigid_body.type='PASSIVE'
    for o in cells:
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.rigidbody.object_add();b=o.rigid_body;b.collision_shape='BOX';b.mass=1;b.friction=.5;b.use_margin=True;b.collision_margin=0.0
        b.kinematic=True;o.keyframe_insert('location',frame=1);o.keyframe_insert('rotation_euler',frame=1)
        hit=int(12+o.location.z*4+R.uniform(0,5)+(8 if o.location.y>2.5 else 0))
        low=o.location.z<.45 or R.random()<.28
        b.keyframe_insert('kinematic',frame=hit);b.kinematic=False;b.keyframe_insert('kinematic',frame=hit+1)
        if low:
            o.keyframe_insert('location',frame=hit-2);o.location=(o.location.x+R.uniform(-.18,.18),o.location.y+R.uniform(-.45,.1),o.location.z*.6);o.rotation_euler=(R.uniform(-.8,.8),R.uniform(-.8,.8),R.uniform(-.5,.5));o.keyframe_insert('location',frame=hit+1);o.keyframe_insert('rotation_euler',frame=hit+1)
    dm=bpy.data.materials.new('du');dm.use_nodes=True;nt=dm.node_tree.nodes;ln=dm.node_tree.links;nt.remove(next(x for x in nt if x.type=='BSDF_PRINCIPLED'));out=next(x for x in nt if x.type=='OUTPUT_MATERIAL')
    pv=nt.new('ShaderNodeVolumePrincipled');pv.inputs['Color'].default_value=(.96,.9,.8,1);ln.new(pv.outputs[0],out.inputs['Volume'])
    for i in range(34):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(R.uniform(-1.4,1.2),R.uniform(1.4,3.1),.1));d=bpy.context.object;m=dm.copy();d.data.materials.append(m);dust.append((d,R.uniform(.5,1.5),R.uniform(.22,.5),next(x for x in m.node_tree.nodes if x.type=='PRINCIPLED_VOLUME'),d.location.copy()))
light('SUN',(0,0,0),3.4,(1,.9,.76),.03,(math.radians(50),0,math.radians(38)))
cam=camera(34);DUR=3.6;last=[0]
def draw(t):
    u=t/DUR
    if mode=='fall':
        f=int(round(t*24))+1
        while last[0]<f:last[0]+=1;s.frame_set(last[0])
        for d,t0,r,pv,p0 in dust:
            a=cl((t-t0)/2.2);d.hide_render=a<=0;k=.05+r*eo(a);d.scale=(k,k,k*.8);d.location=(p0.x,p0.y-.5*a,p0.z+.5*a*r);pv.inputs['Density'].default_value=3.0*(1-a*.6)
        look(cam,(lerp(.15,0,u),lerp(-4.6,-4.9,u),1.75),(0,1.5,.35))
    else:
        look(cam,(lerp(-.55,.15,io(u)),lerp(-6.9,-6.0,u),lerp(2.75,2.35,u)),(0,.9,.15))
if mode=='fall' and sys.argv[1]!='t':
    for i in range(1,int(sys.argv[1])+1):s.frame_set(i);last[0]=i
go(draw,DUR,'/tmp/bl/hotel_'+mode)
