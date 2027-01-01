from kit import *
s=reset();R=random.Random(4)
st=rock('stone',(.17,.135,.105),(.55,.46,.36),2.2,.7);mo=rock('mortar',(.16,.11,.075),(.34,.25,.17),5,.5);ro=rock('room',(.13,.09,.06),(.38,.28,.19),1.1,.8)
B=[];z=-1.9;row=0
while z<2.75:
    h=R.uniform(.24,.36);x=-1.75+R.uniform(-.25,0)
    while x<1.75:
        w=R.uniform(.34,.72);o=stone('b',w-.03,h-.03,.34,st,len(B),.035);c=(x+w/2,R.uniform(-.025,.025),z+h/2);o.location=c;o.rotation_euler=(0,R.uniform(-.015,.015),0);B.append([o,Vector(c),w,h]);x+=w
    z+=h;row+=1
HC=Vector((.12,0,.18));HR=.86;core=[b for b in B if ((b[1].x-HC.x)/.72)**2+((b[1].z-HC.z)/.92)**2<1]
for b in B:b.append(b in core);b.append([R.uniform(-.6,.6),R.uniform(2.2,5),R.uniform(-.3,1.5)]);b.append([R.uniform(-5,5) for _ in range(3)])
# mortar as a slab with a hole: four strips behind the stones
for(x,zc,w,h)in[(-1.45,0,1.5,4.4),(1.75,0,1.6,4.4),(.1,-1.55,1.9,1.5),(.1,2.15,1.9,2.2)]:stone('m',w,h,.2,mo,9,.03,8).location=(x,.06,zc)
plug=stone('plug',1.9,2.4,.12,mo,3,.03,8);plug.location=(.1,.1,.15)
# the unknown room
rough_grid('back',lambda u,v:((lerp(-3,3,u),4.6-1.2*(2*u-1)**2,lerp(-2,2.6,v)),(0,-1,0)),90,70,ro,.5,.9,1)
rough_grid('ceil',lambda u,v:((lerp(-3,3,u),lerp(.3,5,v),2.0-.5*(2*u-1)**2),(0,0,-1)),80,70,ro,.4,.9,2)
rough_grid('floor',lambda u,v:((lerp(-3,3,u),lerp(-4,5,v),-1.9),(0,0,1)),90,120,ro,.16,1.4,3)
for q in(-1,1):rough_grid('side',lambda u,v:((q*2.3,lerp(.3,5,u),lerp(-2,2.4,v)),(-q,0,0)),70,60,ro,.45,.9,5+q)
deb=[];
for i in range(70):o=stone('d',.05,.04,.045,st,i,.01,1);k=R.uniform(.35,1.5);o.scale=(k,k,k);deb.append((o,[R.uniform(-1.3,1.3),R.uniform(-2.6,-.3),R.uniform(-.4,2.4)],R.uniform(-.6,.6),R.uniform(-.6,.8),[R.uniform(-9,9) for _ in range(3)],R.random()<.35))
# hammer
H=bpy.data.objects.new('H',None);bpy.context.collection.objects.link(H)
hd=stone('head',.2,.2,.42,plain('iron',(.10,.10,.11),.42,.85),1,.008,4);hd.parent=H;hn=bpy.ops.mesh.primitive_cylinder_add(radius=.028,depth=1.7,vertices=18);hn=bpy.context.object;hn.parent=H;hn.location=(0,0,-.85);hn.data.materials.append(rock('wood',(.18,.09,.04),(.42,.25,.12),3,.25))
light('AREA',(-1.5,-2.6,1.5),95,(1,.84,.66),.45,(math.radians(62),0,math.radians(-32)));light('POINT',(1.5,-1.9,-1.2),4,(.55,.7,1),.3);inn=light('POINT',(1.7,3.2,.2),0,(1,.66,.36),.25);rim=light('POINT',(-1.1,2.4,.3),0,(1,.56,.26),.2)
# dust cards
D=[]
for i in range(5):
    m=bpy.data.materials.new('dust');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();ou=n.new('ShaderNodeOutputMaterial');mx=n.new('ShaderNodeMixShader');tr=n.new('ShaderNodeBsdfTransparent');df=n.new('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(.75,.6,.45,1);tx=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');nz=n.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1.3;nz.inputs['Detail'].default_value=6;gr=n.new('ShaderNodeTexGradient');gr.gradient_type='SPHERICAL';mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';sb=n.new('ShaderNodeMath');sb.operation='SUBTRACT';sb.inputs[1].default_value=.38;k=n.new('ShaderNodeMath');k.operation='MULTIPLY';k.use_clamp=True;k.inputs[1].default_value=0
    l.new(tx.outputs['Object'],mp.inputs[0]);l.new(mp.outputs[0],nz.inputs[0]);l.new(tx.outputs['Object'],gr.inputs[0]);l.new(nz.outputs[0],sb.inputs[0]);l.new(sb.outputs[0],mu.inputs[0]);l.new(gr.outputs[1] if len(gr.outputs)>1 else gr.outputs[0],mu.inputs[1]);l.new(mu.outputs[0],k.inputs[0]);l.new(k.outputs[0],mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(df.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],ou.inputs[0])
    o=obj('dust',[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[(0,1,2,3)],m);o.visible_shadow=False;D.append((o,k,mp,i))
cam=camera(30);DUR=4.72;h1,h2,h3=.5,1.45,2.5;HIT=[h1,h2,h3]
def ham(t):
    p=.0
    for h in HIT:
        if h-.42<=t<h:return 1-seg(t,h-.42,h)**2.6
        if h<=t<h+.5:return eo(seg(t,h,h+.5))
    return 1
def draw(t):
    u=ham(t);out=eo(seg(t,h3+.1,h3+.7));H.location=(.35+.55*u+1.6*out,-.42-1.15*u-.8*out,.3+.42*u-1.6*out);H.rotation_euler=(-.25-.95*u,.42,.18+.25*u)
    sh=sum(.03*math.exp(-(t-h)*9)*math.sin((t-h)*70) for h in HIT if t>=h)
    for o,c,w,h,cr,v,r in B:
        d=math.hypot(c.x-HC.x,c.z-HC.z);push=0
        for i,hh in enumerate(HIT[:2]):
            if t>=hh:push+=(.05+.05*i)*max(0,1-d/.75)*eo(seg(t,hh,hh+.08))
        o.location=c+Vector((0,push,0));o.rotation_euler=(push*.8*(c.z-HC.z),0,-push*1.1*(c.x-HC.x))
        if cr and t>=h3:
            q=t-h3-d*.05
            if q>0:
                z=c.z+v[2]*q-4.9*q*q;f=-1.75;qq=q
                if z<f:z=f;qq=(v[2]+math.sqrt(max(0,v[2]**2+19.6*(c.z-f))))/9.8
                o.location=(c.x+v[0]*qq,c.y+push+v[1]*qq*.8,z);o.rotation_euler=[a*min(q,qq) for a in r]
    plug.hide_render=t>=h3;e=eo(seg(t,h3,h3+.8));inn.data.energy=22*e;rim.data.energy=5*e
    for i,(o,v,x,z,w,early) in enumerate(deb):
        h=h1 if early and i%2 else h2 if early else h3;q=t-h;o.hide_render=q<0 or q>1.6;q=max(q,0);o.location=(HC.x+x*.9+v[0]*q,-.25+v[1]*q,HC.z+z+v[2]*q-4.9*q*q);o.rotation_euler=[a*q for a in w]
    for o,k,mp,i in D:
        a=0;sz=1
        for j,h in enumerate(HIT):
            if t>=h:q=t-h;a=max(a,(.7,1.0,2.6)[j]*math.exp(-q*(2.8,2.4,1.9)[j])*seg(q,0,.08));sz=.7+q*.9+.1*i
        k.inputs[1].default_value=a*(.6+.12*i);o.location=(HC.x+(-.3+.15*i),-.45-.22*i,HC.z-.1+.05*i+.1*t);o.scale=(sz,1,sz*1.1);mp.inputs[1].default_value=(i*3.1,t*.25,i+t*.12)
    p=io(seg(t,h3+.35,DUR+.3));look(cam,(lerp(-.32,.1,seg(t,0,h3))+sh*.5,lerp(lerp(-4.0,-3.5,seg(t,0,h3)),-1.7,p),lerp(.12,.2,p)+sh),(.1,lerp(0,3,p),lerp(.1,.12,p)),sh*.3)
go(draw,DUR,'/tmp/bl/wall')
