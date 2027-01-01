from kit import *
from shapely.geometry import Polygon,box as bx
from shapely.ops import unary_union
s=reset(world=.05);s.view_settings.exposure=.5;R=random.Random(12)
fr=rock('front',(.15,.085,.05),(.50,.31,.19),.55,.7,strata=1.5);ins=rock('in',(.22,.13,.08),(.58,.38,.23),1.0,.7);st=rock('st',(.22,.19,.15),(.62,.55,.45),1.6,.5)
def rough(p,a=.1):
    q=p.segmentize(.22);f=lambda c:[(x+a*noise.noise(Vector((x*1.3,y*1.3,3))),y+a*noise.noise(Vector((x*1.3,y*1.3,9)))) for x,y in c];return Polygon(f(q.exterior.coords),[f(i.coords) for i in q.interiors])
def arch(a,b,y,h):
    r=min((b-a)/2,h*.6);return Polygon([(a,y),(b,y),(b,y+h-r)]+[(b-r+r*math.cos(t*math.pi/16),y+h-r+r*math.sin(t*math.pi/16)) for t in range(1,9)]+[(a+r+r*math.cos(t*math.pi/16),y+h-r+r*math.sin(t*math.pi/16)) for t in range(8,16)]+[(a,y+h-r)])
H=[];RO=[];LV=9;Y=lambda k:-5.2-k*3.7
for k in range(LV):
    y=Y(k);x=-8.6+R.uniform(0,1.2);L=[]
    while x<7.6:
        w=R.uniform(1.9,4.3);
        if x+w>8.9:break
        if not(x<.9 and x+w>-.5) or k==LV-1:L.append((x,x+w,R.uniform(1.75,2.5)))
        x+=w+R.uniform(.5,1.1)
    for a,b,h in L:H.append(arch(a,b,y,h));RO.append((a,b,y,h,k))
    H.append(bx(L[0][0]+.5,y,L[-1][1]-.5,y+1.15))
    if k<LV-1:
        xa=R.choice((-6.2,-3.6,3.4,5.6));d=1 if xa<0 else -1;y2=Y(k+1);H.append(Polygon([(xa,y),(xa,y+1.3),(xa+d*.5,y+1.3),(xa+d*3.3,y2+1.35),(xa+d*3.3,y2),(xa+d*2.7,y2)]))
        for i in range(9):o=stone('s',.36,.17,1.5,st,i+k,.02,2);o.location=(xa+d*(.15+i*.3),1.5,y-.2-i*.41)
H+=[bx(-.25,Y(LV-1)+.5,.55,.4),bx(-7.8,-2.5,-4.6,-.5),bx(-5,-2.5,-2.9,-1.3),Polygon([(-3.3,-2.5),(-2.9,-1.3),(-1.4,Y(0)+1.3),(-1.4,Y(0)),(-2.0,Y(0))])]
E_=rough(bx(-10.5,-42,10.5,0),.0).difference(unary_union([rough(h) for h in H]).buffer(0))
for P in(E_.geoms if hasattr(E_,'geoms') else [E_]):
    if P.area<.05:continue
    cu=bpy.data.curves.new('e','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=1.6;cu.bevel_depth=.05;cu.bevel_resolution=1
    for ring in[P.exterior]+list(P.interiors):
        c=list(ring.coords)[:-1];sp=cu.splines.new('POLY');sp.points.add(len(c)-1);sp.use_cyclic_u=True
        for p,(x,y) in zip(sp.points,c):p.co=(x,y,0,1)
    cu.materials.append(fr);o=bpy.data.objects.new('e',cu);bpy.context.collection.objects.link(o);o.rotation_euler=(math.pi/2,0,0);o.location=(0,1.6,0)
rough_grid('back',lambda u,v:((lerp(-11,11,u),3.25,lerp(-43,0,v)),(0,-1,0)),150,290,ins,.28,.8,4)
for a,b,y,h,k in RO:
    x=(a+b)/2+R.uniform(-.3,.3);light('POINT',(x,1.3,y+h*.62),R.uniform(26,46)*(b-a)/3,(1,R.uniform(.55,.66),R.uniform(.24,.34)),.08);e=bpy.ops.mesh.primitive_uv_sphere_add(radius=.06,location=(x,1.5,y+h*.62));bpy.context.object.data.materials.append(plain('e',(1,.7,.35),emit=14))
    n=int((b-a)/.62)
    for i in range(n):
        if R.random()<.62:
            q=R.uniform(.24,.42);p=[(0,0),(.5,0),(.95,.55),(1,1.0),(.62,1.55),(.42,1.72),(.6,1.95)];V=[];F=[]
            for j in range(18):
                t=j/18*2*math.pi;V+=[(r*q*.62*math.cos(t),r*q*.62*math.sin(t),zz*q) for r,zz in p]
            for j in range(18):
                for m in range(6):F.append((j*7+m,((j+1)%18)*7+m,((j+1)%18)*7+m+1,j*7+m+1))
            obj('jar',V,F,st,True).location=(a+.5+i*.62,R.uniform(1.7,2.6),y-.02)
gr=rock('ground',(.16,.12,.07),(.40,.31,.19),.6,.6);rough_grid('g',lambda u,v:((lerp(-40,40,u),lerp(-.05,60,v),.03),(0,0,1)),120,90,gr,.25,.35,8)
w=rock('house',(.34,.27,.19),(.70,.60,.46),1.4,.5)
for x,y,a,h in((-6.2,2.0,3.6,2.7),(-1.9,4.6,2.8,2.2),(3.4,2.4,3.2,2.5),(7.4,4.4,3.0,3.2)):
    stone('h',a,h,2.6,w,x,.05,8).location=(x,y,h/2);stone('r',a+.3,.22,2.9,w,x+1,.03,6).location=(x,y,h+.05)
    for i in(-1,1):o=stone('win',.5,.62,.1,plain('wg',(1,.62,.25),emit=3.5),i,0,1);o.location=(x+i*a*.25,y-1.33,h*.58)
for i,(x,y,h) in enumerate(((-12,24,11),(-5,32,15),(3,27,10),(10,34,16),(17,26,12),(-20,30,14))):
    rough_grid('c',lambda u,v:((x+h*.32*(1-v)**.8*math.cos(u*6.2832),y+h*.32*(1-v)**.8*math.sin(u*6.2832),h*v),(math.cos(u*6.2832),math.sin(u*6.2832),0)),40,40,w,.5,.4,i)
light('SUN',(0,0,0),1.1,(.55,.68,1),.05,(math.radians(52),0,math.radians(-28)));light('AREA',(-9,-14,-8),1150,(.92,.86,.82),9,(math.radians(82),0,math.radians(-32)))
cam=camera(30);DUR=3.25
def draw(t):
    u=seg(t,.18,2.35);e=u*u*u*(u*(6*u-15)+10);z=lerp(-1.9,-33.2,e);d=lerp(17,21,math.sin(math.pi*e))-3.2*seg(t,1.9,3.9);look(cam,(lerp(-1.6,1.2,e),-d,z+lerp(1.2,.3,e)),(lerp(-1.5,.2,e),0,z))
go(draw,DUR,'/tmp/bl/deep')
