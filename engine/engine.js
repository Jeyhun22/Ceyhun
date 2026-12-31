// Shared engine for every East of Everywhere episode: look, props, post-processing, captions.
import * as THREE from 'three';
import {EffectComposer,RenderPass,EffectPass,BloomEffect,SMAAEffect,VignetteEffect} from 'postprocessing';
import {N8AOPostPass} from 'n8ao';
export {THREE};
export const W=1080,H=1920;
export const P={ink:'#08191B',mint:'#BFDDD2',red:'#F4442E',sul:'#F7CB2D',white:'#F5F7EF',teal:'#0D4F52'};
export const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,t)=>a+(b-a)*t,seg=(t,a,b)=>cl((t-a)/(b-a));
export const io=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,eo=t=>1-Math.pow(1-t,3);
export const rng=s=>()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296};
export const col=c=>new THREE.Color(c);
export const mat=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.9,metalness:0,...o});
export const glow=(c,k=1)=>{const m=new THREE.MeshBasicMaterial({color:c});m.color.multiplyScalar(k);return m};
export const box=(w,h,d)=>new THREE.BoxGeometry(w,h,d),cyl=(a,b,h,n=20)=>new THREE.CylinderGeometry(a,b,h,n),sph=(r,n=16)=>new THREE.SphereGeometry(r,n,n);
export function add(p,g,m,x=0,y=0,z=0,sh=true){const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=sh;p.add(o);return o}
export function person(c,s=1){const g=new THREE.Group();add(g,new THREE.CapsuleGeometry(.17*s,.42*s,4,12),mat(c),0,.4*s);add(g,sph(.155*s),mat('#EDB98A'),0,.93*s);return g}
// brand sun: red disc that dissolves into dots
export function sunDisc(size,color=P.red){const c=document.createElement('canvas');c.width=c.height=1024;const x=c.getContext('2d');x.fillStyle=color;x.beginPath();x.arc(512,512,500,0,7);x.fill();x.globalCompositeOperation='destination-out';for(let j=0;j<15;j++)for(let i=-14;i<15;i++){x.beginPath();x.arc(512+i*38+(j%2?19:0),1012-j*38,lerp(20,1.6,j/14),0,7);x.fill()}const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return new THREE.Mesh(new THREE.PlaneGeometry(size,size),new THREE.MeshBasicMaterial({map:t,transparent:true,fog:false}))}
export function stage(canvas,{bg=P.mint,fov=30,ao=1.2,aoRadius=1.6,bloom=.5,threshold=.92,shadow=[-20,20,20,-20],sun=[-13,16,30],target=[0,0,0]}={}){
 const R=new THREE.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});R.setPixelRatio(1);R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;
 const scene=new THREE.Scene();scene.background=col(bg);const cam=new THREE.PerspectiveCamera(fov,W/H,.5,400);
 const hemi=new THREE.HemisphereLight('#FFF7E8','#C98A60',1.7);scene.add(hemi);
 const dir=new THREE.DirectionalLight('#FFE9C8',2.5);dir.position.set(...sun);dir.target.position.set(...target);dir.castShadow=true;dir.shadow.mapSize.set(2048,2048);[dir.shadow.camera.left,dir.shadow.camera.right,dir.shadow.camera.top,dir.shadow.camera.bottom]=shadow;dir.shadow.camera.near=1;dir.shadow.camera.far=140;dir.shadow.bias=-.0006;dir.shadow.normalBias=.03;scene.add(dir,dir.target);
 const S={R,scene,cam,hemi,dir};S.post=()=>post(S,{ao,aoRadius,bloom,threshold});return S}
export function post(S,{ao=1.2,aoRadius=1.6,bloom=.5,threshold=.92}){const c=new EffectComposer(S.R,{frameBufferType:THREE.HalfFloatType});c.setSize(W,H,false);c.addPass(new RenderPass(S.scene,S.cam));
 if(ao>0){const n=new N8AOPostPass(S.scene,S.cam,W,H);n.setQualityMode('Low');Object.assign(n.configuration,{aoRadius,intensity:ao*2,distanceFalloff:1,halfRes:true,gammaCorrection:false,color:new THREE.Color('#2a0f08')});c.addPass(n);S.aoPass=n}
 S.bloom=new BloomEffect({intensity:bloom,luminanceThreshold:threshold,luminanceSmoothing:.15,mipmapBlur:true,radius:.6});c.addPass(new EffectPass(S.cam,S.bloom,new SMAAEffect(),new VignetteEffect({offset:.32,darkness:.36})));S.composer=c;S.render=()=>c.render(1/30);return S}
// camera: keys = [t,x,y,z,dist,yaw,pitch]
export function camPath(cam,keys,t){let i=0;while(i<keys.length-2&&t>=keys[i+1][0])i++;const a=keys[i],b=keys[i+1],u=io(seg(t,a[0],b[0]));const v=a.map((q,j)=>j==4?Math.exp(lerp(Math.log(q),Math.log(b[j]),u)):lerp(q,b[j],u));const[,x,y,z,d,yw,pt]=v;cam.position.set(x+Math.sin(yw)*Math.cos(pt)*d,y+Math.sin(pt)*d,z+Math.cos(yw)*Math.cos(pt)*d);cam.lookAt(x,y,z);return v}
export function plate(x,s,X,Y,sz,bg,fg,k=1){x.save();x.font=sz+'px "Archivo Black"';const w=x.measureText(s).width+sz*.7,h=sz*1.34;x.beginPath();x.rect(X,Y-h,w*eo(cl(k)),h);x.clip();x.fillStyle=bg;x.fillRect(X,Y-h,w,h);x.textAlign='left';x.fillStyle=fg;x.fillText(s,X+sz*.35,Y-h*.255);x.restore()}
// English word-by-word captions with a smaller Turkish line under them
const NOB=['a','the','of','to','in','on','for','and','by','it','its','one','no','with','is','are','even','around','just','so','more','than'];
export class Captions{constructor(T,{y=1345}={}){this.T=T;this.y=y;const CH=[];for(const l of T.lines){const ws=l.cap.split(' ');let cur=null;ws.forEach((w,i)=>{const len=cur?cur.map(a=>a.w).join(' ').length+1+w.length:99;if(!cur||len>17||/[.,?]$/.test(cur[cur.length-1].w)){cur=[];CH.push(cur)}cur.push({w,s:l.w[i],e:i+1<ws.length?l.w[i+1]:l.e})})}
  for(let i=0;i<CH.length-1;i++){const a=CH[i],b=CH[i+1],lw=a[a.length-1];if(a.length>1&&NOB.includes(lw.w.toLowerCase())&&b.map(q=>q.w).join(' ').length+lw.w.length<18){a.pop();b.unshift(lw)}}this.CH=CH}
 draw(x,t){const CH=this.CH;const k=CH.findIndex((c,i)=>t>=c[0].s-.03&&t<(CH[i+1]?CH[i+1][0].s-.03:99));
  if(k>=0){const c=CH[k];if(t<=c[c.length-1].e+.35){const p=eo(seg(t,c[0].s-.03,c[0].s+.1));let sz=88;x.font=sz+'px "Archivo Black"';let w=x.measureText(c.map(a=>a.w).join(' ')).width;if(w>900){sz*=900/w;w=900}x.save();x.translate(525,this.y);x.scale(lerp(.88,1,p),lerp(.88,1,p));x.font=sz+'px "Archivo Black"';x.textAlign='left';x.lineJoin='round';x.lineWidth=20;x.strokeStyle=P.ink;let X=-w/2;for(const a of c){x.strokeText(a.w,X,0);X+=x.measureText(a.w+' ').width}X=-w/2;for(const a of c){x.fillStyle=t>=a.s-.02&&t<a.e?P.sul:P.white;x.fillText(a.w,X,0);X+=x.measureText(a.w+' ').width}x.restore()}}
  const L=this.T.lines,i=L.findIndex((l,j)=>t>=l.s-.05&&t<(L[j+1]?Math.min(L[j+1].s-.05,l.e+.6):l.e+.4));if(i>=0&&L[i].tr){x.font='600 40px "Inter"';x.textAlign='center';const ws=L[i].tr.split(' '),full=x.measureText(L[i].tr).width;const rows=[];if(full<=820)rows.push(L[i].tr);else{let best=1,bd=1e9;for(let q=1;q<ws.length;q++){const m=Math.max(x.measureText(ws.slice(0,q).join(' ')).width,x.measureText(ws.slice(q).join(' ')).width);if(m<bd){bd=m;best=q}}rows.push(ws.slice(0,best).join(' '),ws.slice(best).join(' '))}
   x.lineJoin='round';rows.forEach((r,j)=>{const Y=this.y+68+j*52;x.lineWidth=11;x.strokeStyle=P.ink;x.strokeText(r,525,Y);x.fillStyle='#E4F3EC';x.fillText(r,525,Y)})}}}
// page entry point: build(canvas,T) -> {S, frame(t), overlay(x,t)}
export function run(build){window.go=async T=>{const g=document.createElement('canvas');g.width=W;g.height=H;const o=document.getElementById('o'),x=o.getContext('2d');await Promise.all([document.fonts.load('80px "Archivo Black"'),document.fonts.load('600 40px "Inter"')]);T.L={};T.lines.forEach(l=>T.L[l.id]=l);const e=await build(g,T);if(!e.S.render)e.S.post();const caps=new Captions(T);window.draw=t=>{e.frame(t);e.S.render();x.drawImage(g,0,0);e.overlay&&e.overlay(x,t);caps.draw(x,t)};return T.dur}}
