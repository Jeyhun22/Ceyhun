from kit import *
s=reset(w=486,h=864,spp=9,world=.55);s.view_settings.exposure=.25;R=random.Random(21)
ma=[rock(f'p{i}',a,b,2.2,.6) for i,(a,b) in enumerate((((.30,.25,.20),(.70,.62,.52)),((.24,.20,.17),(.60,.53,.45)),((.36,.29,.22),(.78,.68,.55))))]
pro=[stone(f'pr{i}',R.uniform(.17,.29),R.uniform(.11,.19),R.uniform(.15,.25),ma[i%3],i+40,.045,4,R.uniform(.3,.55),.75) for i in range(18)]
for p in pro:p.location=(0,0,-90)
SL=math.radians(31);hz=lambda y:(y)*math.tan(SL)
# deep layer: fixed stones following the slope with a dug bowl at (0,0)
bowl=lambda x,y:max(0,1-((x/1.0)**2+((y-.05)/1.0)**2))**.55*1.35
def put(x,y,z,k,act):
    p=R.choice(pro);o=bpy.data.objects.new('s',p.data);bpy.context.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=[R.uniform(0,6.28) for _ in range(3)];o.scale=(k,k,k);return o
F=[];x=-2.6
while x<2.6:
    y=-2.6
    while y<6.5:
        X=x+R.uniform(-.06,.06);Y=y+R.uniform(-.06,.06);F.append(put(X,Y,hz(Y)-bowl(X,Y)-.07,R.uniform(.95,1.35),0));y+=.155
    x+=.165
A=[]
for i in range(520):
    X=R.uniform(-1.5,1.5);Y=R.uniform(.95,3.9);A.append(put(X,Y,hz(Y)+.14+R.uniform(0,.34),R.uniform(.6,1.15),1))
W=bpy.ops.rigidbody.world_add();rw=s.rigidbody_world;rw.substeps_per_frame=8;rw.solver_iterations=8;rw.point_cache.frame_start=1;rw.point_cache.frame_end=140
g=rough_grid('col',lambda u,v:((lerp(-3,3,u),lerp(-3,7,v),hz(lerp(-3,7,v))-bowl(lerp(-3,3,u),lerp(-3,7,v))-.03),(0,0,1)),70,110,ma[1],.05,2)
bpy.context.view_layer.objects.active=g;bpy.ops.rigidbody.object_add();g.rigid_body.type='PASSIVE';g.rigid_body.collision_shape='MESH';g.rigid_body.friction=.55
bpy.ops.object.select_all(action='DESELECT')
for o in A:o.select_set(True)
bpy.context.view_layer.objects.active=A[0];bpy.ops.rigidbody.objects_add(type='ACTIVE')
for o in A:b=o.rigid_body;b.collision_shape='CONVEX_HULL';b.friction=.42;b.restitution=.05;b.mass=1;b.linear_damping=.05
light('SUN',(0,0,0),4.2,(1,.86,.68),.03,(math.radians(48),0,math.radians(58)))
cam=camera(30);DUR=3.4;last=[0]
def draw(t):
    f=int(round(t*24))+1
    while last[0]<f:last[0]+=1;s.frame_set(last[0])
    u=t/DUR;look(cam,(lerp(.35,.1,u),lerp(-2.5,-2.1,u),lerp(2.75,2.5,u)),(0,.35,lerp(-.25,.0,u)))
if sys.argv[1]!='t':
    for i in range(1,int(sys.argv[1])+1):s.frame_set(i);last[0]=i
go(draw,DUR,'/tmp/bl/pile')
