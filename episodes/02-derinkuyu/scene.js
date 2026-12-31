import {THREE,post,run,plate as PLT} from '../../engine/engine.js';
import pc from 'polygon-clipping';
const W=1080,H=1920;
const P={ink:'#08191B',mint:'#BFDDD2',red:'#F4442E',sul:'#F7CB2D',white:'#F5F7EF',teal:'#0D4F52'};
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,t)=>a+(b-a)*t,seg=(t,a,b)=>cl((t-a)/(b-a));
const io=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,eo=t=>1-Math.pow(1-t,3);
const rng=s=>()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296};
const LV=8,X0=-11,X1=11,DEP=4.6,BOT=-38;
const floorY=k=>-7.2-k*3.9;            // floor of level k
const TYPES=['stable','kitchen','wine','homes','school','store','church','well'];
const HERD=[];let R,scene,cam,T,L={},people,PN=0,PD=[],walls=[],lamps=[],wheel,bricks=[],man,arm,bucket,rope,air,AN=220,sun,dir,hemi,extras={},raiders=[],flames=[];
const col=c=>new THREE.Color(c);
const mat=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.95,metalness:0,...o});
function arch(x0,x1,y,h){const w=x1-x0,r=Math.min(w/2,h*.55),pts=[[x0,y],[x1,y],[x1,y+h-r]];const cx1=x1-r,cx0=x0+r;for(let i=1;i<=7;i++){const a=i/7*Math.PI/2;pts.push([cx1+Math.cos(a)*r,y+h-r+Math.sin(a)*r])}for(let i=0;i<=7;i++){const a=Math.PI/2+i/7*Math.PI/2;pts.push([cx0+Math.cos(a)*r,y+h-r+Math.sin(a)*r])}pts.push([x0,y]);return [pts]}
const rect=(x0,y0,x1,y1)=>[[[x0,y0],[x1,y0],[x1,y1],[x0,y1],[x0,y0]]];
const quad=p=>[[...p,p[0]]];
const ROOMS=[];
function carve(){const r=rng(17);const S=[];
 for(let k=0;k<LV;k++){const y=floorY(k);const n=k==6?3:4;const splits=[-10.2];let layout;
  if(k==6)layout=[[-9.6,-6.2,2.2],[-4.4,3.8,3.15],[5.6,9.4,2.2]];
  else if(k==7)layout=[[-8.6,-5.4,2],[-3.6,-.8,2.1],[.6,3.6,2.4],[5.4,8.8,2]];
  else if(k==4)layout=[[-10,-6.6,2.2],[-5.2,-.7,2.9],[3,6,2.2],[7.2,10,2.1]];
  else if(k==2)layout=[[-10.1,-5.9,2.5],[-1.6,.6,2.3],[3.1,6.4,2.4],[7.5,10.1,2.1]];
  else layout=[[-10.1,-7+r()*.4,2.3],[-5.6+r()*.4,-2.1,2.45],[3,5.9+r()*.5,2.4],[7.3,10.1,2.2]];
  layout.forEach(([a,b,h])=>{ROOMS.push({k,a,b,h,y});S.push(arch(a,b,y,h))});
  S.push(rect(layout[0][0]+.5,y,layout[layout.length-1][1]-.5,y+1.35));
  if(k<LV-1){const y2=floorY(k+1),left=k%2==0;const xa=left?-6.4:6.9,d=left?1:-1;const xs=xa,xe=xa+d*3.1;S.push(quad([[xs-.75,y],[xs+.75,y],[xe+.75,y2],[xe-.75,y2]].map((p,i)=>p)));S.push(quad([[xs-.75,y],[xs+.75,y],[xs+.75,y+1.3],[xs-.75,y+1.3]]));S.push(quad([[xs+.75*d,y+1.25],[xs-.75*d,y],[xe-.75*d,y2],[xe+.75*d,y2+1.3]]))}
 }
 S.push(arch(-5.75,-1.9,floorY(2),2.85));
 // basement + first tunnel
 S.push(rect(-9.6,-3.35,-5.7,-.75));S.push(rect(-5.2,-3.35,-2.2,-1.75));S.push(quad([[-3.6,-3.35],[-2.2,-3.35],[-.4,floorY(0)],[-1.8,floorY(0)]]));S.push(quad([[-3.6,-1.8],[-2.2,-1.8],[-.4,floorY(0)+1.4],[-1.8,floorY(0)+1.4]]));
 S.push(quad([[-3.6,-3.35],[-2.2,-1.8],[-.4,floorY(0)+1.4],[-1.8,floorY(0)]]));
 S.push(rect(-5.75,-3.35,-5.1,-1.45));
 // shafts
 S.push(rect(1.35,-37.2,2.35,1));S.push(rect(-10.75,floorY(5)+.3,-10.35,1));S.push(rect(6.55,floorY(6)+.3,6.95,1));S.push(rect(10.3,floorY(4)+.3,10.7,1));S.push(rect(-6,floorY(7)+.4,-5.6,-7.3));
 S.push(rect(-10.75,floorY(1)+.5,-9.9,floorY(1)+.8));S.push(rect(-10.75,floorY(3)+.5,-9.9,floorY(3)+.8));S.push(rect(-10.75,floorY(5)+.5,-9.9,floorY(5)+.8));S.push(rect(10,floorY(0)+.6,10.7,floorY(0)+.9));S.push(rect(10,floorY(2)+.6,10.7,floorY(2)+.9));S.push(rect(9.9,floorY(4)+.6,10.7,floorY(4)+.9));
 const holes=pc.union(...S.map(p=>p));
 return pc.difference(rect(X0,BOT,X1,0),holes)}
function strataTex(){const c=document.createElement('canvas');c.width=1408;c.height=2432;const x=c.getContext('2d');const cs=['#D98A55','#CE7B48','#DB935F','#C97444','#D4844F','#BF6B3E','#C87443','#B76338','#AD5C36','#A05330'];let y=0;const r=rng(4);const s=c.height/38;const n=cs.length;for(let i=0;i<n;i++){x.fillStyle=cs[i];x.beginPath();const y0=i/n*c.height;x.moveTo(0,y0);for(let X=0;X<=c.width;X+=32)x.lineTo(X,y0+Math.sin(X*.006+i*2)*16+Math.sin(X*.019+i)*7);x.lineTo(c.width,c.height);x.lineTo(0,c.height);x.fill()}
 for(let i=0;i<900;i++){const X=r()*c.width,Y=r()*c.height,q=2+r()*r()*13;x.fillStyle=r()>.5?'rgba(255,220,180,.16)':'rgba(70,25,10,.13)';x.beginPath();x.ellipse(X,Y,q*1.7,q*.8,r()*.5,0,7);x.fill()}
 for(let i=0;i<70;i++){x.strokeStyle='rgba(80,30,12,.16)';x.lineWidth=2+r()*2;x.beginPath();let X=r()*c.width,Y=r()*c.height;x.moveTo(X,Y);for(let j=0;j<4;j++){X+=30+r()*50;Y+=(r()-.5)*16;x.lineTo(X,Y)}x.stroke()}
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.ClampToEdgeWrapping;t.repeat.set(1/22,1/38);t.offset.set(.5,1);t.anisotropy=4;return t}
function levelTex(k){const c=document.createElement('canvas');c.width=1408;c.height=250;const x=c.getContext('2d');x.fillStyle='#5A2A17';x.fillRect(0,0,1408,250);const s=64;x.globalCompositeOperation='lighter';ROOMS.filter(o=>o.k==k).forEach(o=>{const X=((o.a+o.b)/2+11)*s,w=(o.b-o.a)*s,Y=250-(o.h*.62)*s;const g=x.createRadialGradient(X,Y,4,X,Y,w*.72);g.addColorStop(0,'#FFC35A');g.addColorStop(.35,'#D9782F');g.addColorStop(1,'rgba(120,45,15,0)');x.fillStyle=g;x.fillRect(X-w,0,w*2,250)});x.globalCompositeOperation='source-over';const r=rng(k+3);for(let i=0;i<260;i++){x.fillStyle='rgba(60,20,8,.12)';x.fillRect(r()*1408,r()*250,14+r()*20,2+r()*3)}const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t}
function add(g,m,x,y,z,p=scene,sh=true){const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=sh;o.receiveShadow=true;p.add(o);return o}
const box=(w,h,d)=>new THREE.BoxGeometry(w,h,d),cyl=(a,b,h,n=16)=>new THREE.CylinderGeometry(a,b,h,n),sph=(r,n=12)=>new THREE.SphereGeometry(r,n,n);
function house(x,z,w,h,c,p=scene){const g=new THREE.Group();g.position.set(x,0,z);p.add(g);add(box(w,h,2.4),mat(c),0,h/2,0,g);add(box(w+.24,.2,2.64),mat('#F5E9D2'),0,h+.1,0,g);const win=mat('#164A4D');const n=Math.max(1,Math.floor(w/1.1));for(let i=0;i<n;i++){const X=(i-(n-1)/2)*1.05;if(i==0){add(box(.5,1.05,.08),mat('#8C3B22'),X,.53,1.22,g)}else add(box(.42,.5,.08),win,X,h*.58,1.22,g);if(h>2.2)add(box(.42,.45,.08),win,X,h*.82,1.22,g)}return g}
function person(c,s=1){const g=new THREE.Group();add(new THREE.CapsuleGeometry(.17*s,.42*s,4,10),mat(c),0,.4*s,0,g);add(sph(.155*s),mat('#EDB98A'),0,.93*s,0,g);return g}
function animal(kind,x,y,z,s=1,flip=1){const g=new THREE.Group();g.position.set(x,y,z);g.scale.set(flip*s,s,s);scene.add(g);HERD.push(g);const sheep=kind==0,body=sheep?'#F7F1E3':kind==1?'#8A4B2A':'#F0E2CC',head=sheep?'#3B2A22':kind==1?'#6E3820':'#F0E2CC';
 const b=add(new THREE.CapsuleGeometry(sheep?.32:.31,sheep?.42:.72,6,14),mat(body),0,sheep?.66:.82,0,g);b.rotation.z=Math.PI/2;if(sheep)for(let i=0;i<9;i++)add(sph(.17,8),mat(body),-.4+i%5*.2,.78+(i%2)*.14,(i%3-1)*.17,g);
 const hx=sheep?.56:.78,hy=sheep?.86:1.15;if(!sheep){const n=add(cyl(.14,.2,.5,10),mat(body),.6,1.0,0,g);n.rotation.z=-.7}
 const h=add(new THREE.CapsuleGeometry(.12,.2,4,10),mat(head),hx+.05,hy,0,g);h.rotation.z=1.15;for(const q of[-1,1]){add(sph(.028,6),new THREE.MeshBasicMaterial({color:sheep?'#fff':'#1b100a'}),hx+.1,hy+.07,.1*q,g,false);const e=add(new THREE.ConeGeometry(.05,.17,6),mat(sheep?head:'#E9D9B8'),hx-.08,hy+.15,.1*q,g);e.rotation.x=q*.7}
 if(kind==2)for(const[a,c]of[[-.25,.95],[.15,.75]])add(sph(.16,8),mat('#5A3423'),a,c,.21,g);
 for(const a of sheep?[-.26,.26]:[-.42,.42])for(const q of[-.15,.15])add(cyl(.055,.045,sheep?.42:.55,7),mat(sheep?'#3B2A22':'#4A2A1B'),a,sheep?.2:.27,q,g);const t=add(cyl(.025,.035,.42,6),mat(head),sheep?-.55:-.72,sheep?.7:.78,0,g);t.rotation.z=-.35;return g}
function jar(x,y,z,s=1,c='#E9A25F'){const p=[[0,0],[.14,0],[.26,.18],[.28,.36],[.17,.56],[.12,.64],[.17,.7]].map(a=>new THREE.Vector2(a[0]*s,a[1]*s));add(new THREE.LatheGeometry(p,14),mat(c,{side:THREE.DoubleSide}),x,y,z)}
export async function init3(canvas,tj){T=tj;T.lines.forEach(l=>L[l.id]=l);
 R=new THREE.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:true});R.setSize(W,H,false);R.setPixelRatio(1);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.outputColorSpace=THREE.SRGBColorSpace;
 scene=new THREE.Scene();scene.background=col(P.mint);cam=new THREE.PerspectiveCamera(30,W/H,.5,300);
 hemi=new THREE.HemisphereLight('#FFF7E8','#C98A60',1.7);scene.add(hemi);
 dir=new THREE.DirectionalLight('#FFE9C8',2.5);dir.position.set(-13,16,30);dir.target.position.set(0,-17,0);scene.add(dir,dir.target);dir.castShadow=true;dir.shadow.mapSize.set(2048,3072);Object.assign(dir.shadow.camera,{left:-20,right:20,top:28,bottom:-26,near:1,far:90});dir.shadow.bias=-.0006;dir.shadow.normalBias=.03;
 // earth
 const mp=carve();const front=mat('#ffffff',{map:strataTex()}),side=mat('#B9643A',{side:THREE.DoubleSide});
 mp.forEach(poly=>{const sh=new THREE.Shape(poly[0].slice(0,-1).map(p=>new THREE.Vector2(...p)));poly.slice(1).forEach(h=>sh.holes.push(new THREE.Path(h.slice(0,-1).map(p=>new THREE.Vector2(...p)))));const g=new THREE.ExtrudeGeometry(sh,{depth:DEP,bevelEnabled:false,curveSegments:6});g.translate(0,0,-DEP);const m=new THREE.Mesh(g,[front,side]);m.castShadow=m.receiveShadow=true;scene.add(m)});
 add(box(22,38,6),mat('#8F4726'),0,-19,-DEP-3.2);
 for(let k=0;k<LV;k++){const m=new THREE.MeshBasicMaterial({map:levelTex(k)});const b=add(new THREE.PlaneGeometry(22,3.9),m,0,floorY(k)+1.95,-DEP+.02,scene,false);b.receiveShadow=false;walls.push(m)}
 const bm=new THREE.MeshBasicMaterial({color:'#A65B33'});add(new THREE.PlaneGeometry(4,3),bm,-7.6,-2.1,-DEP+.03,scene,false);extras.tun=new THREE.MeshBasicMaterial({color:'#2A120A'});add(new THREE.PlaneGeometry(6,5.2),extras.tun,-2.6,-3.6,-DEP+.025,scene,false);
 // ground
 add(box(22.3,.5,DEP+6.6),mat('#E9C083'),0,.02,-DEP/2-3.05);
 // holes in ground for shafts: rims
 [[1.85,.75],[-10.55,.3],[6.75,.3],[10.5,.3]].forEach(([x,r],i)=>{add(new THREE.TorusGeometry(r,.13,8,20),mat('#CFC4AE'),x,.34,-1.2).rotation.x=Math.PI/2;const d=add(new THREE.CircleGeometry(r,20),new THREE.MeshBasicMaterial({color:'#1B0D08'}),x,.29,-1.2,scene,false);d.rotation.x=-Math.PI/2});
 house(-7.6,-2.6,3.9,2.7,'#F4E3C3');house(-3.4,-4.6,2.9,2.1,'#E88A5A');house(5,-3.6,3,2.3,'#F0D3A2');house(8.7,-4.6,2.8,3,'#D96C45');house(1.6,-6.4,3,2.4,'#F4E3C3');house(-10.3,-6.4,2.4,2,'#E9A66C');
 // fairy chimneys
 [[-9,-15,7],[-5.5,-19,10],[-1,-16,6.4],[3.5,-20,11],[7.5,-16,7.4],[12,-19,9],[-14,-19,9.4],[16,-21,8]].forEach(([x,z,h],i)=>{add(new THREE.ConeGeometry(h*.27,h,9),mat(i%2?'#E3A877':'#D9925F'),x,h/2-.2,z);add(new THREE.ConeGeometry(h*.12,h*.2,8),mat('#9A5230'),x,h*.94,z)});
 add(box(120,.4,60),mat('#DDB07A'),0,-.45,-39,scene,false);
 [[-5.2,-1.1],[5.2,-1],[9.6,-1.3]].forEach(([x,z])=>{add(cyl(.09,.12,.9),mat('#6B3B20'),x,.7,z);add(sph(.62,9),mat('#2F7F6B'),x,1.55,z)});
 // sun
 const sc=document.createElement('canvas');sc.width=sc.height=512;const sx=sc.getContext('2d');sx.fillStyle=P.red;sx.beginPath();sx.arc(256,256,250,0,7);sx.fill();sx.globalCompositeOperation='destination-out';for(let j=0;j<15;j++)for(let i=-14;i<15;i++){sx.beginPath();sx.arc(256+i*19+(j%2?9.5:0),506-j*19,lerp(10,.8,j/14),0,7);sx.fill()}const st=new THREE.CanvasTexture(sc);st.colorSpace=THREE.SRGBColorSpace;sun=add(new THREE.PlaneGeometry(24,24),new THREE.MeshBasicMaterial({map:st,transparent:true}),3,11,-60,scene,false);
 // furniture
 const r=rng(8);ROOMS.forEach(o=>{const y=o.y,t=TYPES[o.k],w=o.b-o.a,cx=(o.a+o.b)/2;const lm=new THREE.MeshBasicMaterial({color:'#FFE08A'});add(sph(.11,8),lm,cx,y+o.h-.42,-DEP+.5,scene,false);
  if(t=='stable'){animal(Math.floor(r()*3)%2?2:1,o.a+.95,y,-1.5,.95,1);animal(0,o.b-.85,y,-1.1,.95,-1);if(w>2.7)animal(0,cx+.1,y,-2.6,.85,1);add(box(w*.5,.3,.5),mat('#D9A441'),cx,y+.15,-4)}
  if(t=='kitchen'){add(cyl(.42,.55,.6),mat('#7A3A22'),cx-.6,y+.3,-3);const f=add(new THREE.ConeGeometry(.24,.6,8),new THREE.MeshBasicMaterial({color:'#FFB02E'}),cx-.6,y+.85,-3,scene,false);flames.push(f);add(box(1.1,.55,.6),mat('#A5683C'),cx+.8,y+.27,-3.6);jar(cx+.6,y+.55,-3.6,.55);jar(cx+1.05,y+.55,-3.5,.5,'#C9713F')}
  if(t=='wine'){for(let i=0;i<Math.floor(w/1);i++){const c=add(cyl(.42,.42,.8,14),mat('#8A4A28'),o.a+.7+i*.98,y+.43,-3.7);c.rotation.x=Math.PI/2;const c2=add(cyl(.435,.435,.09,14),mat('#2B2320'),o.a+.7+i*.98,y+.43,-3.42);c2.rotation.x=Math.PI/2}if(w>2.4){add(cyl(.8,.9,.5,18),mat('#CBBBA0'),cx,y+.25,-2.2);add(cyl(.66,.66,.06,18),mat('#7B1E3A'),cx,y+.5,-2.2)}}
  if(t=='homes'){add(box(1.2,.28,.7),mat('#2F7F86'),o.a+1,y+.14,-3.7);add(box(.3,.16,.6),mat('#F5F0E0'),o.a+.6,y+.34,-3.7);if(w>2.9){add(box(1.1,.28,.7),mat('#D9A441'),o.b-1,y+.14,-3.7)}}
  if(t=='school'&&w>4){for(let i=0;i<3;i++){add(box(.9,.1,.35),mat('#8A4A28'),cx-1.3+i*1.2,y+.42,-2.6);add(box(.8,.42,.1),mat('#6E3A20'),cx-1.3+i*1.2,y+.2,-2.6)}add(box(1.6,.9,.06),mat('#164A4D'),cx,y+1.35,-DEP+.12)}
  if(t=='store'||(t=='school'&&w<4)){for(let i=0;i<Math.floor(w/.62);i++)jar(o.a+.55+i*.62,y,-3.4-(i%2)*.6,1.05,['#E9A25F','#D98147','#F0BC7D'][i%3])}
  if(t=='church'){if(w>5){for(const q of[-3.1,-1.7,1.7,3.1]){add(cyl(.17,.2,2.2,12),mat('#F0D9B5'),cx+q,y+1.1,-3.6)}add(box(.12,.95,.1),mat('#F7CB2D',{emissive:'#7A5200'}),cx,y+1.55,-DEP+.15);add(box(.55,.12,.1),mat('#F7CB2D',{emissive:'#7A5200'}),cx,y+1.72,-DEP+.15);add(box(1.4,.7,.6),mat('#F4E6CC'),cx,y+.35,-4)}else add(box(1.6,.3,.5),mat('#A5683C'),cx,y+.15,-3.7)}
  if(t=='well'){if(o.a<1&&o.b>2){}else jar(cx,y,-3.2,1.2)}
 });
 extras.water=add(box(1,1.1,DEP-.2),new THREE.MeshStandardMaterial({color:'#35B7B9',emissive:'#0B5F66',roughness:.2}),1.85,-36.7,-DEP/2,scene,false);
 // stairs steps
 for(let k=0;k<LV-1;k++){const left=k%2==0,xa=left?-6.4:6.9,d=left?1:-1;for(let i=0;i<9;i++){add(box(.42,.2,1.6),mat('#E6B07C'),xa+d*(.1+i*.345),floorY(k)-.3-i*.43,-2.6)}}
 // people
 PN=210;const bg=new THREE.CapsuleGeometry(.15,.36,3,8),hg=sph(.14,8);people={b:new THREE.InstancedMesh(bg,mat('#fff'),PN),h:new THREE.InstancedMesh(hg,mat('#fff'),PN)};const cs=['#F4442E','#F7CB2D','#F5F7EF','#1F8A8C','#8E3B8A','#2C6E49','#E87A3E','#3E6FB0'];const hs=['#EDB98A','#D79A6B','#F1C9A0'];
 for(let i=0;i<PN;i++){const o=ROOMS[Math.floor(r()*ROOMS.length)];const lay=ROOMS.filter(q=>q.k==o.k);const lo=lay[0].a+.7,hi=lay[lay.length-1].b-.7;const ST=o.k==0;PD.push({x:o.a+.4+r()*(o.b-o.a-.8),y:o.y,z:ST?-2.9-r()*.9:-.7-r()*2.6,k:o.k,sp:r()<.55?(.25+r()*.6)*(r()<.5?-1:1):0,lo,hi,ph:r()*9,s:.8+r()*.4});people.b.setColorAt(i,col(cs[Math.floor(r()*cs.length)]));people.h.setColorAt(i,col(hs[Math.floor(r()*3)]))}
 for(const m of[people.b,people.h]){m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;scene.add(m)}
 // 1963 man
 man=new THREE.Group();man.position.set(-7,-3.35,-1.7);scene.add(man);const mm=person('#2F6FA8',1.5);man.add(mm);arm=new THREE.Group();arm.position.set(.2,1.0,.25);man.add(arm);add(box(.14,.14,.14),mat('#EDB98A'),.1,0,0,arm);add(cyl(.05,.05,1.3,8),mat('#8A5A30'),.1,.55,0,arm);add(box(.55,.3,.3),mat('#4A5558',{metalness:.3}),.1,1.2,0,arm);
 const pl=new THREE.PointLight('#FFDFA0',14,7,1.6);pl.position.set(-7.4,-1.5,-.6);scene.add(pl);const bl=add(sph(.13,8),new THREE.MeshBasicMaterial({color:'#FFF1B0'}),-7.6,-1.25,-2.4,scene,false);add(cyl(.015,.015,.4,5),mat('#222'),-7.6,-.95,-2.4);add(box(1,.7,.7),mat('#8A5A30'),-9,-3,-3.4);
 const rb=rng(31);for(let i=0;i<7;i++)for(let j=0;j<5;j++){const m=add(box(.5,.25,.72),mat(rb()>.5?'#C9A27C':'#B98B63'),-5.45,-3.2+i*.275,-.45-j*.8+(i%2?.2:0));bricks.push({m,p:m.position.clone(),v:[1.8+rb()*3.4,1.5+rb()*3,(rb()-.3)*2.2],w:[rb()*8,rb()*8]})}
 // stone wheel at level 2, x range between rooms: doorway
 const wy=floorY(2);extras.door=add(new THREE.CircleGeometry(.95,28),new THREE.MeshBasicMaterial({color:'#3A0D0C'}),-2.95,wy+.95,-1.32,scene,false);
 add(box(4.2,2.95,.3),mat('#C4703F'),-3.8,wy+1.4,-1.6);
 wheel=new THREE.Group();scene.add(wheel);const wc=add(cyl(1.12,1.12,.42,36),mat('#D8CDB8'),0,0,0,wheel);wc.rotation.x=Math.PI/2;const wr=add(new THREE.TorusGeometry(.78,.05,8,32),mat('#A89B84'),0,0,.22,wheel);const wh=add(new THREE.CircleGeometry(.2,20),new THREE.MeshBasicMaterial({color:'#241812'}),0,0,.225,wheel,false);for(let i=0;i<6;i++){const q=add(box(.07,.42,.03),mat('#A89B84'),Math.cos(i*1.047)*.5,Math.sin(i*1.047)*.5,.215,wheel);q.rotation.z=i*1.047-Math.PI/2}
 for(let i=0;i<3;i++){const g=person('#C22B2B',1.25);add(new THREE.ConeGeometry(.24,.34,10),mat('#8D9AA0',{metalness:.4,roughness:.5}),0,1.36,0,g);add(cyl(.025,.025,2,6),mat('#D9C9A5'),.3,.85,.1,g);scene.add(g);raiders.push(g)}
 extras.pushers=[person('#F7CB2D',1.2),person('#F5F7EF',1.2)];extras.pushers.forEach(g=>scene.add(g));
 // bucket
 bucket=new THREE.Group();scene.add(bucket);add(cyl(.27,.2,.42,14),mat('#7A4A28'),0,0,0,bucket);add(cyl(.28,.28,.06,14),mat('#33383A'),0,.12,0,bucket);rope=add(cyl(.035,.035,1,6),mat('#F0DFB8'),1.85,0,-1.2);
 add(box(.12,1.7,.12),mat('#6B3B20'),1.05,1.05,-1.2);add(box(.12,1.7,.12),mat('#6B3B20'),2.65,1.05,-1.2);add(box(1.9,.14,.14),mat('#6B3B20'),1.85,1.95,-1.2);const wl=add(cyl(.2,.2,.9,14),mat('#A5683C'),1.85,1.75,-1.2);wl.rotation.z=Math.PI/2;
 extras.lady=person('#8E3B8A',1.45);extras.lady.position.set(3.2,.27,-.9);scene.add(extras.lady);extras.kid=person('#1F8A8C',1.05);extras.kid.position.set(.35,.27,-.8);scene.add(extras.kid);
 // air
 air=new THREE.InstancedMesh(new THREE.CapsuleGeometry(.05,.5,3,6),new THREE.MeshBasicMaterial({color:'#D8FFF6',transparent:true,opacity:.95}),AN);air.frustumCulled=false;scene.add(air);
 return T.dur}
const M4=new THREE.Matrix4(),Q=new THREE.Quaternion(),V=new THREE.Vector3(),SC=new THREE.Vector3(),E3=new THREE.Euler();
function camAt(t){const k=[ // t,x,y,dist,yaw,pitch
 [0,0,-16.5,76,.16,.02],[L.a1.e-.1,0,-16.5,70,.05,.02],[L.a2.s+.75,0,2.2,34,-.04,.1],[L.b1.s-.15,0,2.4,32,-.1,.1],
 [L.b1.s+.9,-7,-1.6,13.5,-.16,.05],[L.b2.s-.1,-6.6,-1.9,12,-.05,.04],[L.b2.e,-4.6,-2.6,12.5,.18,.03],
 [L.c1.s+.3,-2.6,-4.6,15,.12,.02],[L.c1.e-.25,0,-19,72,-.1,.02],[L.d1.s-.32,0,-19,70.5,-.1,.02],
 [L.d1.s+.18,4.45,floorY(0)+.75,10.5,.1,.07],[L.d1.s+.5,4.55,floorY(0)+.75,10,.13,.07],[L.d1.s+.86,8.7,floorY(1)+.75,10,-.1,.07],[L.d1.s+1.24,8.75,floorY(1)+.75,9.6,-.14,.07],[L.d1.s+1.62,8.8,floorY(2)+.75,10,-.1,.09],[L.d1.s+2.2,8.75,floorY(2)+.75,9.5,-.15,.09],[L.d1.s+2.62,-.3,floorY(6)+1.1,13,.1,.05],[L.e1.s-.1,-.2,floorY(6)+1.5,13,.04,.05],
 [L.e1.s+.9,1,-13,40,.1,.02],[L.e2.e-.3,1,-19,66,-.08,.02],[L.f1.s,1,-18,64,-.08,.02],
 [L.f1.e-.7,-3.5,floorY(2)+.75,11.5,-.14,.05],[L.f2.s+1.6,-3.5,floorY(2)+.75,10.4,.02,.05],[L.f2.e,-3.4,floorY(2)+.75,9.8,.14,.05],
 [L.g1.s+.2,-1,-4,30,.1,.05],[L.g1.e-.2,1.85,1.2,15,-.12,.12],[L.g2.s+1.7,1.9,1,14,-.02,.1],[L.g2.e-.1,1.9,-4,20,.06,.03],[L.g3.s+1.7,1.5,-21,30,.1,.01],[T.dur-.25,0,-16.5,74,.16,.02],[T.dur+.1,0,-16.5,76,.16,.02]];
 let i=0;while(i<k.length-2&&t>=k[i+1][0])i++;const a=k[i],b=k[i+1],u=io(seg(t,a[0],b[0]));return a.map((v,j)=>j==3?Math.exp(lerp(Math.log(v),Math.log(b[j]),u)):lerp(v,b[j],u))}
function bucketY(t){const a=L.g1.e-.2;return t<a||t>T.dur-.45?1.1:lerp(1.1,-35.9,Math.pow(seg(t,L.g2.s+.3,T.dur-.5),1.35))}
export function draw3(t){const c=camAt(t);const[,x,y,d,yw,pt]=c;cam.position.set(x+Math.sin(yw)*d,y+Math.sin(pt)*d,Math.cos(yw)*d);cam.lookAt(x,y,-1.5);sun.position.x=3+cam.position.x*.3;
 // level lights
 const cs=L.c1.s;for(let k=0;k<LV;k++){let b=1;if(t>L.b1.s-.2&&t<cs+3)b=eo(seg(t,cs+.55+k*.26,cs+.95+k*.26));walls[k].color.setScalar(lerp(.1,1,b));}
 const dark=(t>L.b1.s-.2&&t<cs+3)?1-eo(seg(t,cs+.4,cs+2.6)):0;hemi.intensity=lerp(1.7,1.15,dark);
 extras.tun.color.set('#2A120A').lerp(col('#C9702F'),t>L.b1.s-.2?eo(seg(t,L.c1.s+.2,L.c1.s+.9)):1);
 // people
 const alive=t<L.b1.s-.2||t>=cs+.5&&t<L.g1.s+.4||t>T.dur-1.3;HERD.forEach(h=>h.visible=!(t>L.b1.s-.2&&t<cs+.8||t>L.g1.s+.3&&t<T.dur-1.1));for(let i=0;i<PN;i++){const p=PD[i];let X=p.x;if(p.sp){const w=p.hi-p.lo;let u=((p.x-p.lo+p.sp*t)%(2*w)+2*w)%(2*w);X=p.lo+(u<w?u:2*w-u)}
  if(p.k==2&&t>L.f1.s-.3&&t<L.g1.s+.4&&X>-6&&X<-1.6)X=-9.5+(i%9)*.35;
  let s=p.s;if(!alive)s=0;else if(t>=cs+.5&&t<cs+3.2)s*=eo(seg(t,cs+.7+p.k*.26,cs+1.1+p.k*.26));else if(t>=L.g1.s+.1&&t<L.g1.s+.4)s*=1-seg(t,L.g1.s+.1,L.g1.s+.4);else if(t>T.dur-1.3)s*=eo(seg(t,T.dur-1.3+p.k*.08,T.dur-.8+p.k*.08));
  const bob=p.sp?Math.abs(Math.sin(t*7+p.ph))*.05:Math.sin(t*2+p.ph)*.012;Q.setFromEuler(E3.set(0,0,p.sp?Math.sin(t*7+p.ph)*.06:0));M4.compose(V.set(X,p.y+.34*s+bob,p.z),Q,SC.setScalar(Math.max(s,.0001)));people.b.setMatrixAt(i,M4);M4.compose(V.set(X,p.y+.8*s+bob,p.z),Q,SC);people.h.setMatrixAt(i,M4)}people.b.instanceMatrix.needsUpdate=people.h.instanceMatrix.needsUpdate=true;
 flames.forEach((f,i)=>{f.scale.set(1+.15*Math.sin(t*13+i),1+.25*Math.sin(t*17+i*2),1);});
 // hammer + bricks
 const hit=L.b1.s+(L.b1.e-L.b1.s)*.72,inB=t>L.b1.s-.3&&t<L.c1.s+1.4;man.visible=inB;const sw=[hit-1.7,hit-.85,hit];let a=.55;for(const h of sw){if(t>h-.55&&t<=h)a=lerp(.75,-1.45,Math.pow(seg(t,h-.28,h),2))+(t<h-.28?0:0);else if(t>h&&t<h+.3)a=lerp(-1.45,.55,eo(seg(t,h,h+.3)))}arm.rotation.z=a;
 bricks.forEach((b,i)=>{const q=t-hit-.02*((i*7)%5);const hidden=t>L.c1.s+2;b.m.visible=!hidden&&t>L.b1.s-.3||t<.0;if(q<=0){let j=0;for(const h of sw)if(t>h&&t<h+.15)j=.05*Math.sin(t*90+i);b.m.position.set(b.p.x+j,b.p.y,b.p.z);b.m.rotation.set(0,0,0)}else{const u=Math.min(q,1.6);let Y=b.p.y+b.v[1]*u-6*u*u;const fl=-3.22+((i*13)%7)*.02;b.m.position.set(b.p.x+b.v[0]*Math.min(u,.75),Math.max(Y,fl),b.p.z+b.v[2]*Math.min(u,.75));const w=Y>fl?u:.7;b.m.rotation.set(b.w[0]*w,0,-b.w[1]*w)}});
 // wheel
 const wy=floorY(2),rs=L.f2.s+.15,re=L.f2.s+1.75,inF=t>L.f1.s-.4&&t<L.g1.s+.5;const wx=lerp(-4.75,-2.95,io(seg(t,rs,re)));wheel.position.set(wx,wy+1.12,-1.02);wheel.rotation.z=-(wx+4.75)/1.12;
 raiders.forEach((g,i)=>{g.visible=inF;const u=seg(t,L.f1.s+.2,rs+1);g.position.set(-2.95+(i-1)*.45,wy+.08,-1.28-.0-i*.004);g.scale.setScalar(lerp(.35,1,eo(u)));g.position.z=-1.27;g.position.y=wy+lerp(.42,.05,eo(u))+Math.abs(Math.sin(t*9+i))*.05;g.scale.z=.05});
 extras.pushers.forEach((g,i)=>{g.visible=inF;g.position.set(wx-1.45-i*.5,wy,-.75-i*.3);g.rotation.z=t<re?-.22-.05*Math.sin(t*12+i):0});
 // bucket
 const by=bucketY(t);bucket.position.set(1.85,by,-1.2);rope.scale.y=Math.max(.01,1.75-by-.2);rope.position.y=(1.75+by+.2)/2;
 const post=t>L.g1.s+.4&&t<T.dur-1.2;extras.lady.visible=true;extras.lady.rotation.z=t>L.g2.s&&t<L.g2.e+1?.06*Math.sin(t*8):0;extras.kid.position.y=.27+Math.abs(Math.sin(t*5))*.12;
 // air streaks
 const ar=eo(seg(t,L.e2.s-.1,L.e2.s+.3))*(1-seg(t,L.f1.s+.1,L.f1.s+.6));const lanes=[[1.85,-35],[-10.55,floorY(5)+.4],[6.75,floorY(6)+.4],[10.5,floorY(4)+.4]];const r=rng(77);for(let i=0;i<AN;i++){const l=lanes[i%4],o=r(),v=9+r()*5,z=-.5-r()*2,dx=(r()-.5)*(i%4?.16:.6);const len=1-l[1];const u=((o*len+v*Math.max(0,t-L.e2.s))%len);M4.compose(V.set(l[0]+dx,1-u,z),Q.identity(),SC.setScalar(ar>0?ar*(1.1+(i%3)*.4):.0001));air.setMatrixAt(i,M4)}air.instanceMatrix.needsUpdate=true;
 const g=seg(t,L.g1.s,L.g1.e);if(t>L.g1.s&&t<T.dur-1){walls.forEach((w,k)=>w.color.setScalar(lerp(1,.5,g)))}else if(t>=T.dur-1)walls.forEach((w,k)=>w.color.setScalar(lerp(.5,1,seg(t,T.dur-1,T.dur-.4))));
}
const plate=(x,s,X,Y,z,b,f,k)=>PLT(x,s,X,Y,z,b,f,k);
export function overlay(x,t){
 if(t>L.b1.s&&t<L.b2.e)plate(x,'1963',80,360,120,P.red,P.white,seg(t,L.b1.s,L.b1.s+.35));if(t>L.b1.s+.6&&t<L.b2.e)plate(x,'DERINKUYU, TURKEY',80,440,50,P.ink,P.white,seg(t,L.b1.s+.6,L.b1.s+1));
 if(t>L.c1.s+1.3&&t<L.d1.s-.05){const m=Math.round(85*io(seg(t,L.c1.s+1,L.c1.e-.3)));plate(x,m+' m',80,360,130,P.red,P.white,1);plate(x,'BELOW GROUND',80,440,50,P.ink,P.white,1)}
 const D=L.d1,n=(a,b,s)=>{const p=lerp(D.s,D.e,a),q=lerp(D.s,D.e,b);if(t>=p&&t<q)plate(x,s,80,380,96,P.red,P.white,seg(t,p,p+.2))};n(0,.2,'STABLES');n(.2,.44,'KITCHENS');n(.44,.76,'WINE PRESSES');n(.76,1.09,'A CHURCH');
 if(t>L.e2.s+.4&&t<L.f1.s)plate(x,'50+ AIR SHAFTS',80,380,92,P.red,P.white,seg(t,L.e2.s+.4,L.e2.s+.7));
 const h=lerp(L.f2.s,L.f2.e,.46);if(t>h&&t<L.f2.e+.2)plate(x,'~ 500 kg',80,380,120,P.red,P.white,seg(t,h,h+.25));
}
run(async(c,T)=>{await init3(c,T);const S=post({R,scene,cam},{ao:1.5,aoRadius:1.1,bloom:.45,threshold:.8});return{S,frame:draw3,overlay}});
