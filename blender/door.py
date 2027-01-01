from kit import *
s=reset();R=random.Random(9);s.view_settings.exposure=.75
ro=rock('rock',(.17,.12,.08),(.52,.38,.26),1.5,.75);ds=rock('disc',(.24,.20,.16),(.60,.53,.44),2.6,.6)
# wall facing the camera with a passage (x -.62..*.62, z -1.0..0.95) - built as a grid that skips the opening
def front(u,v):return((lerp(-3.2,3.2,u),0,lerp(-1.9,2.9,v)),(0,-1,0))
o=rough_grid('front',front,190,150,ro,.13,1.6,1);import bmesh
bm=bmesh.new();bm.from_mesh(o.data)
inh=lambda p:abs(p.x)<.62 and -1.5<p.z<.62 or (p.z>=.6 and (p.x/.62)**2+((p.z-.6)/.42)**2<1)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if inh(f.calc_center_median())],context='FACES');bm.to_mesh(o.data);bm.free()
def tun(u,v):
    a=lerp(-.28,1.28,u)*math.pi;x=.66*math.cos(a);z=.45+.6*math.sin(a)
    if u<.18 or u>.82:x=.66*(1 if u<.5 else -1);z=lerp(-1.55,.45,(u/.18) if u<.5 else (1-u)/.18)
    return((x+.18*math.sin(v*3),lerp(.0,7,v),z),(-math.cos(a),0,-math.sin(a)))
rough_grid('tun',tun,70,150,ro,.13,1.7,2);rough_grid('floor',lambda u,v:((lerp(-3.4,3.4,u),lerp(-6,7,v),-1.5),(0,0,1)),110,170,ro,.1,1.7,3)
rough_grid('ceil',lambda u,v:((lerp(-3.4,3.4,u),lerp(-6,.1,v),2.1-.35*(2*u-1)**2),(0,0,-1)),90,80,ro,.25,1.1,4)
for q in(-1,1):rough_grid('side',lambda u,v:((q*2.7,lerp(-6,.1,u),lerp(-1.9,2.6,v)),(-q,0,0)),80,70,ro,.3,1.1,6+q)
# disc: a lathe with a hole, chipped edge
RAD=1.32;prof=[(.13,-.2),(.16,-.23),(.9,-.25),(1.22,-.22),(1.32,-.14),(1.32,.14),(1.22,.22),(.9,.25),(.16,.23),(.13,.2)];V=[];F=[];N=150
fp=[]
for a,b in zip(prof,prof[1:]+prof[:1]):
    n=max(1,int(math.hypot(a[0]-b[0],a[1]-b[1])/.07));fp+=[(lerp(a[0],b[0],i/n),lerp(a[1],b[1],i/n)) for i in range(n)]
M=len(fp)
for i in range(N):
    t=i/N*2*math.pi
    for r,y in fp:
        p=Vector((r*math.cos(t),y,r*math.sin(t)));k=noise.fractal(p*2.6+Vector((5,1,2)),.9,2.1,5);V.append(p*(1+.03*k)+Vector((0,(1 if y>0 else -1)*.035*k,0)))
for i in range(N):
    for j in range(M):a=i*M+j;b=i*M+(j+1)%M;c=((i+1)%N)*M+(j+1)%M;d=((i+1)%N)*M+j;F.append((a,b,c,d))
disc=obj('disc',V,F,ds,True)
back=light('AREA',(.1,5.6,.5),260,(1,.62,.30),1.0,(math.radians(-96),0,0));light('POINT',(.25,3.0,.5),16,(1,.5,.2),.15)
light('AREA',(-2.0,-3.2,1.5),16,(.62,.76,1),1.0,(math.radians(55),0,math.radians(-28)));lamp=light('POINT',(1.9,-1.5,.25),13,(1,.66,.36),.06)
deb=[]
for i in range(40):o=stone('d',.05,.05,.04,ro,i,.01,1);k=R.uniform(.3,1.2);o.scale=(k,k,k);deb.append((o,R.uniform(-2.2,.6),R.uniform(-.75,-.3),R.uniform(.5,1.6)))
cam=camera(26);DUR=5.76;t0,t1=.55,4.35
def draw(t):
    u=seg(t,t0,t1);e=u*u*(1.9-.9*u);x=lerp(-2.35,-.02,e);hit=max(0,t-t1);x+=.035*math.exp(-hit*6)*math.sin(hit*26) if hit else 0;disc.location=(x,-.42,-1.42+RAD);disc.rotation_euler=(0,(x+2.35)/RAD,0)
    sh=.008*math.sin(t*55)*(1 if t0<t<t1 else 0)*min(1,e*4)+.035*math.exp(-hit*8)*math.sin(hit*60)*(hit>0)
    for i,(o,dx,y,v) in enumerate(deb):
        q=t-(t0+.3+i*.09);o.hide_render=q<0;q=max(q,0);z=1.5*1-4.9*q*q;o.location=(dx,y,max(z,-1.44));o.rotation_euler=(q*3*v,q*5,0)
    lamp.data.energy=13*(1+.08*math.sin(t*17)+.05*math.sin(t*29));look(cam,(lerp(.75,.25,io(t/DUR)),lerp(-5.0,-4.3,io(t/DUR)),.1+sh),(-.05,0,-.1+sh),sh*.25)
go(draw,DUR,'/tmp/bl/door')
