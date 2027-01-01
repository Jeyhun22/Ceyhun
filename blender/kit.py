"""Small Blender (bpy) kit: rock materials, lights, camera and Cycles settings for short CPU renders."""
import bpy,math,random,sys,os
from mathutils import Vector,noise
def reset(w=486,h=864,spp=9,fps=24,world=.0):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.12;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='FAST';c.use_light_tree=True;c.max_bounces=3;c.diffuse_bounces=2;c.glossy_bounces=1;c.transparent_max_bounces=6;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=4
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.fps=fps;s.render.use_persistent_data=True;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.35,.5,.75,1);W.node_tree.nodes['Background'].inputs[1].default_value=world;return s
def rock(name,a=(.30,.17,.09),b=(.55,.36,.21),scale=1.2,bump=.55,rough=.95,strata=0,pits=1):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=next(x for x in n if x.type=='BSDF_PRINCIPLED');bs.inputs['Roughness'].default_value=rough;bs.inputs['Specular IOR Level'].default_value=.15
    tc=n.new('ShaderNodeTexCoord');g=tc.outputs['Object'];oi=n.new('ShaderNodeObjectInfo');ad=n.new('ShaderNodeVectorMath');ad.operation='ADD';sc=n.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs[0].default_value=(37,19,53);l.new(oi.outputs['Random'],sc.inputs[3]);l.new(g,ad.inputs[0]);l.new(sc.outputs[0],ad.inputs[1]);g=ad.outputs[0]
    def nz(s,d,r=.6):
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=s;t.inputs['Detail'].default_value=d;t.inputs['Roughness'].default_value=r;l.new(g,t.inputs['Vector']);return t.outputs[0]
    def mth(op,x,y):
        t=n.new('ShaderNodeMath');t.operation=op
        for i,v in enumerate((x,y)):
            if isinstance(v,(int,float)):t.inputs[i].default_value=v
            else:l.new(v,t.inputs[i])
        return t.outputs[0]
    big=nz(scale,4,.62);fine=nz(scale*9,3,.7);f=mth('ADD',mth('MULTIPLY',big,.7),mth('MULTIPLY',fine,.3))
    if strata:
        sx=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],sx.inputs[0]);w=mth('SINE',mth('ADD',mth('MULTIPLY',sx.outputs[2],strata),mth('MULTIPLY',big,7)),0);f=mth('ADD',f,mth('MULTIPLY',w,.07))
    r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.33;e[0].color=(*a,1);e[1].position=.68;e[1].color=(*b,1);l.new(f,r.inputs[0]);hv=n.new('ShaderNodeHueSaturation');l.new(r.outputs[0],hv.inputs['Color']);l.new(mth('ADD',mth('MULTIPLY',oi.outputs['Random'],.5),.75),hv.inputs['Value']);l.new(hv.outputs[0],bs.inputs['Base Color'])
    v=n.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=scale*3.2;l.new(g,v.inputs['Vector']);hgt=mth('ADD',mth('ADD',mth('MULTIPLY',big,1.3),mth('MULTIPLY',fine,.55)),mth('MULTIPLY',v.outputs['Distance'],.35*pits));bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.12/max(scale,.3);l.new(hgt,bp.inputs['Height']);l.new(bp.outputs[0],bs.inputs['Normal']);return m
def plain(name,c,rough=.6,metal=0,emit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if emit:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=emit
    return m
def obj(name,verts,faces,mat=None,smooth=False):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    if mat:me.materials.append(mat)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def light(kind,loc,energy,color=(1,.62,.3),size=.15,rot=None,**k):
    d=bpy.data.lights.new('l',kind);d.energy=energy;d.color=color
    if kind=='AREA':d.size=size
    elif kind!='SUN':d.shadow_soft_size=size
    for a,b in k.items():setattr(d,a,b)
    o=bpy.data.objects.new('l',d);o.location=loc;bpy.context.collection.objects.link(o)
    if rot:o.rotation_euler=rot
    return o
def camera(lens=28,fstop=0,focus=3):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);bpy.context.scene.camera=o
    if fstop:c.dof.use_dof=True;c.dof.aperture_fstop=fstop;c.dof.focus_distance=focus
    return o
def look(o,loc,at,roll=0):
    o.location=loc;q=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y');o.rotation_euler=q.to_euler();o.rotation_euler.rotate_axis('Z',roll)
def rough_grid(name,f,nu,nv,mat,amp=.1,sc=1,seed=0,smooth=True):
    """f(u,v)->(point,normal); pushed along the normal by fractal noise"""
    V=[];F=[]
    for j in range(nv+1):
        for i in range(nu+1):
            p,nn=f(i/nu,j/nv);p=Vector(p);V.append(p+Vector(nn)*amp*noise.fractal(p*sc+Vector((seed,seed*2,0)),.9,2.1,5))
    for j in range(nv):
        for i in range(nu):a=j*(nu+1)+i;F.append((a,a+1,a+nu+2,a+nu+1))
    return obj(name,V,F,mat,smooth)
def stone(name,w,h,d,mat,seed=0,amp=.05,cuts=5,rnd=.16,jag=0):
    import bmesh
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True)
    for v in bm.verts:
        c=v.co;r=Vector((c.x,c.y,c.z));m=max(abs(r.x),abs(r.y),abs(r.z));rr=r.normalized()*.66;c=r.lerp(rr,rnd);p=Vector((c.x*w,c.y*d,c.z*h));p*=1+jag*noise.noise(r*1.7+Vector((seed*3.1,seed,1)));p+=p.normalized()*amp*noise.fractal(p*3+Vector((seed*7.3,seed,3)),.9,2.1,4);v.co=p
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(mat);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
cl=lambda v,a=0,b=1:max(a,min(b,v));lerp=lambda a,b,t:a+(b-a)*t;seg=lambda t,a,b:cl((t-a)/(b-a));io=lambda t:t*t*(3-2*t);eo=lambda t:1-(1-t)**3
def go(draw,dur,out):
    """python scene.py t 0.5 2.1  -> stills;  python scene.py a b -> frames a..b"""
    s=bpy.context.scene;fps=s.render.fps;os.makedirs(out,exist_ok=True);import time
    A=sys.argv[1:]
    L=[(float(t),f'{out}/t_{float(t):05.2f}.jpg') for t in A[1:]] if A and A[0]=='t' else [(i/fps,f'{out}/{i:04d}.jpg') for i in range(int(A[0]),min(int(A[1]),int(dur*fps)))]
    for t,f in L:
        if A[0]!='t' and os.path.exists(f):continue
        a=time.time();draw(t);s.render.filepath=f;bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-a,1),flush=True)
