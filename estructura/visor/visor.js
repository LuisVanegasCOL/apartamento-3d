import * as THREE from 'three';
import {Reflector} from 'three/examples/jsm/objects/Reflector.js';
import {amoblar} from './muebles.js';
// la luz difusa ya viene calculada: del entorno solo se usan los reflejos
THREE.ShaderChunk.lights_fragment_maps=THREE.ShaderChunk.lights_fragment_maps.replace(/iblIrradiance \+= getIBLIrradiance\( geometryNormal \);/,'');
THREE.ShaderChunk.lights_fragment_maps+=`
#if defined(USE_LIGHTMAP)&&defined(RE_IndirectSpecular)
radiance*=clamp(dot(irradiance,vec3(.3333))/PI*1.25,.04,1.);
#endif
`;
const D=window.DATOS, bin=Uint8Array.from(atob(D.bin),c=>c.charCodeAt(0)).buffer;
const lienzo=document.getElementById('v');
const R=new THREE.WebGLRenderer({canvas:lienzo,antialias:true}); R.toneMapping=THREE.NeutralToneMapping; R.toneMappingExposure=1;
const esc=new THREE.Scene(), cam=new THREE.PerspectiveCamera(70,1,.03,80); cam.rotation.order='YXZ';
const S=D.S; const W=(x,y,z)=>new THREE.Vector3((494.8-x)*S,z,(y-188.4)*S);
const cargar=(u,color)=>new Promise(ok=>new THREE.TextureLoader().load(u,t=>{if(color)t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;ok(t)}));
const tex={},luz={};
await Promise.all([...Object.entries(D.tex).map(async([k,u])=>tex[k]=await cargar(u,true)),...Object.entries(D.luz).map(async([k,l])=>{const t=await cargar(l.img,true);t.flipY=false;t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;t.wrapS=t.wrapT=THREE.ClampToEdgeWrapping;t.channel=1;luz[k]=t})]);
const mats=[],altos=[],luces=[]; const gr=new THREE.Group(); esc.add(gr);
for(const g of D.grupos){
  const m=D.mat[g.m], geo=new THREE.BufferGeometry(), f=(o,n)=>new Float32Array(bin,o,n);
  geo.setAttribute('position',new THREE.BufferAttribute(f(g.p,g.nv*3),3));geo.setAttribute('normal',new THREE.BufferAttribute(f(g.n,g.nv*3),3));
  geo.setAttribute('uv',new THREE.BufferAttribute(f(g.u,g.nv*2),2));geo.setAttribute('uv1',new THREE.BufferAttribute(f(g.l,g.nv*2),2));
  geo.setIndex(new THREE.BufferAttribute(new Uint32Array(bin,g.i,g.ni),1));
  let mat; const col=new THREE.Color().setRGB(...m.c.map(v=>v/255),THREE.SRGBColorSpace);
  if(g.m==='luz'){mat=new THREE.MeshBasicMaterial({color:0xffffff});luces.push(mat)}
  else if(g.m==='espejo') continue;
  else{ mat=new THREE.MeshStandardMaterial({color:m.t?0xffffff:col,map:m.t?tex[m.t]:null,roughness:m.r,metalness:m.me});
    if(g.m.startsWith('vidrio')){Object.assign(mat,{transparent:true,opacity:g.m==='vidrio'?.10:.75,depthWrite:false});if(g.m==='vidrio_mate'){mat.emissive.set(0x9fb0b0);mat.userData.mate=1}}
    if(g.m==='hueco')mat.side=2;
    mat.userData.zona=g.z;mat.userData.piso=g.m==='piso';mats.push(mat)}
  const me=new THREE.Mesh(geo,mat); if(g.m.startsWith('vidrio'))me.renderOrder=3; gr.add(me); if(g.alto)altos.push(me);
}
// reflejo del piso brillante
const forma=new THREE.Shape(); [[198.6,188.4],[494.8,188.4],[494.8,475.5],[440,475.5],[440,529.5],[156.1,529.5],[156.1,491],[95,491],[95,297.8],[198.6,297.8]].forEach(([x,y],i)=>{const p=W(x,y,0);i?forma.lineTo(p.x,-p.z):forma.moveTo(p.x,-p.z)});
const sh={name:'piso',uniforms:{color:{value:null},tDiffuse:{value:null},textureMatrix:{value:null}},
 vertexShader:`uniform mat4 textureMatrix;varying vec4 q;varying vec3 w;void main(){q=textureMatrix*vec4(position,1.);w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`uniform sampler2D tDiffuse;varying vec4 q;varying vec3 w;
 void main(){vec3 v=normalize(cameraPosition-w);float c=clamp(v.y,0.,1.);float F=.08+.72*pow(1.-c,5.);vec2 p=q.xy/q.w;vec3 s=vec3(0.);float t=0.;
 for(int i=-3;i<=3;i++)for(int j=-1;j<=1;j++){float k=exp(-float(i*i)*.18-float(j*j)*.5);s+=k*texture2D(tDiffuse,p+vec2(float(j)*.0016,float(i)*.0022)).rgb;t+=k;}
 gl_FragColor=vec4(s/t,F);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`};
const piso=new Reflector(new THREE.ShapeGeometry(forma),{textureWidth:768,textureHeight:768,shader:sh,clipBias:.002}); piso.rotation.x=-Math.PI/2; piso.position.y=.0015; piso.material.transparent=true; piso.material.depthWrite=false; piso.renderOrder=2; esc.add(piso);
const e0=W(461.8,340.8,.955), e1=W(416.2,340.8,1.895);
const espejo=new Reflector(new THREE.PlaneGeometry(e1.x-e0.x,e1.y-e0.y),{textureWidth:1024,textureHeight:1024,color:0xb9c2c0}); espejo.position.set((e0.x+e1.x)/2,(e0.y+e1.y)/2,e0.z+.002); esc.add(espejo);
// exterior: edificios vecinos y cielo
const ext=[]; const plano=(w,h,x,y,z,ry,o)=>{const m=new THREE.MeshBasicMaterial({color:o.c||0xffffff,map:o.t||null,side:2});const p=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);p.position.set(x,y,z);p.rotation.y=ry;esc.add(p);ext.push([m,m.color.clone(),p]);};
const ed=tex.edificio.clone(); ed.repeat.set(2.4,2); ed.needsUpdate=true;
const pv=tex.pared_vecina.clone(); pv.repeat.set(2,10); pv.needsUpdate=true;
plano(60,34,14,-5,-26,0,{t:ed}); plano(5,40,-.7,0,-4.2,0,{t:pv}); plano(9,40,1.8,0,-8.7,Math.PI/2,{t:pv,c:0xf0cf90}); plano(2.6,40,-4.5,0,-4.18,0,{c:0xe6bf83});
plano(1.0,1.3,-2.15,1.6,-4.14,0,{c:0x5a6068}); plano(.05,1.3,-2.15,1.6,-4.13,0,{c:0xc9cbcd}); for(const y of [.93,2.27])plano(1.06,.05,-2.15,y,-4.13,0,{c:0xc9cbcd}); for(const x of [-2.66,-1.64])plano(.05,1.36,x,1.6,-4.13,0,{c:0xc9cbcd});
const cielo=new THREE.Color(0xe9f0f6);
// reflejos por zona
const zonas={sala:W(380,330,1.3),habitacion:W(185,395,1.35),bano:W(448,385,1.45)}, pm=new THREE.PMREMGenerator(R); let env={};
const ESTADO={modo:'dia'}; const M=amoblar({esc,cam,lienzo,gr,D,W,tex,pide:()=>pide(),estado:()=>({arriba})});
function modo(m){
  ESTADO.modo=m; const n=m==='noche', l=D.luz[m];
  for(const a of mats){a.lightMap=luz[m];a.lightMapIntensity=l.max*Math.PI;a.envMap=null;if(a.userData.mate)a.emissiveIntensity=n?.02:.55;a.needsUpdate=true}
  for(const a of luces)a.color.setScalar(n?2.2:1.6);
  for(const [a,c] of ext)a.color.copy(c).multiplyScalar(n?.05:1.05); esc.background=n?new THREE.Color(0x0b1020):cielo;
  M.luz(m); piso.visible=espejo.visible=false; M.oculta(false); const v=altos.map(a=>a.visible); altos.forEach(a=>a.visible=true);
  for(const z in zonas){const rt=new THREE.WebGLCubeRenderTarget(256,{type:THREE.HalfFloatType}),cc=new THREE.CubeCamera(.05,60,rt);cc.position.copy(zonas[z]);cc.update(R,esc);env[z]?.dispose();env[z]=pm.fromCubemap(rt.texture);rt.dispose()}
  altos.forEach((a,i)=>a.visible=v[i]); piso.visible=!arriba;espejo.visible=true;if(arriba)planta(true);
  M.oculta(true); M.env(env.sala.texture);
  for(const a of mats){if(a.userData.piso)continue;a.envMap=env[a.userData.zona].texture;a.envMapIntensity=a.roughness>.7?.4:1;a.needsUpdate=true}
  document.querySelectorAll('[data-modo]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.modo===m)); pide();
}
// camara
let yaw=0,pit=0,arriba=false,orb={a:.0,b:1.0,r:8.5}; const t=new Set(); let vel=new THREE.Vector3();
const VISTAS={entrada:[352,505,1.55,8,-8,78],cocina:[410,290,1.5,143,-12,72],sala:[300,322,1.5,-38,-10,80],salaventanas:[352,316,1.5,-14,-8,82],habitacion:[245,322,1.5,128,-12,80],closet:[125,330,1.5,-155,-8,80],bano:[405,388,1.5,-75,-22,82],ropas:[352,497,1.5,-45,-8,72]};
function ir(n){const v=Array.isArray(n)?n:VISTAS[n];planta(false);cam.position.copy(W(v[0],v[1],v[2]));yaw=-v[3]*Math.PI/180;pit=v[4]*Math.PI/180;cam.fov=v[5];ajusta();document.querySelectorAll('[data-ir]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.ir===n))}
function planta(s){arriba=s;ext.forEach(e=>e[2].visible=!s);esc.background=s?new THREE.Color(0xd9d6cf):ESTADO.modo==='noche'?new THREE.Color(0x0b1020):cielo;altos.forEach(a=>a.visible=!s);piso.visible=!s;document.getElementById('arriba').setAttribute('aria-pressed',s);if(s){document.querySelectorAll('[data-ir]').forEach(b=>b.setAttribute('aria-pressed',false));cam.fov=45}ajusta()}
function ajusta(){const w=lienzo.clientWidth||innerWidth,h=lienzo.clientHeight||innerHeight;R.setPixelRatio(Math.min(devicePixelRatio,1.5));R.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();pide()}
const libre=(x,z)=>D.libre.some(r=>x>=r[0]&&x<=r[2]&&z>=r[1]&&z<=r[3])&&!D.choca.some(r=>x>r[0]-.13&&x<r[2]+.13&&z>r[1]-.13&&z<r[3]+.13);
let pend=false,ult=0; function pide(){if(!pend){pend=true;requestAnimationFrame(cuadro)}}
function cuadro(ms){pend=false;const dt=Math.min((ms-ult)/1000,.05);ult=ms;
  if(arriba){const o=new THREE.Vector3(3.05,.6,2.6);cam.position.set(o.x+orb.r*Math.sin(orb.a)*Math.cos(orb.b),o.y+orb.r*Math.sin(orb.b),o.z+orb.r*Math.cos(orb.a)*Math.cos(orb.b));cam.lookAt(o);
    if(innerWidth<innerHeight&&orb.r<13&&!orb.t){orb.r=13;orb.t=1;pide()}}
  else{const f=(t.has('w')?1:0)-(t.has('s')?1:0),l=(t.has('d')?1:0)-(t.has('a')?1:0),v=new THREE.Vector3(l*Math.cos(yaw)-f*Math.sin(yaw),0,-l*Math.sin(yaw)-f*Math.cos(yaw)).normalize().multiplyScalar(1.5);
    vel.lerp(v,1-Math.exp(-dt*10));const p=cam.position,dentro=libre(p.x,p.z);if(vel.length()>.01){const nx=p.x+vel.x*dt,nz=p.z+vel.z*dt;if(!dentro||libre(nx,p.z))p.x=nx;if(!dentro||libre(p.x,nz))p.z=nz;pide()}
    cam.rotation.set(pit,yaw,0)}
  R.render(esc,cam)}
const T={arrowup:'w',arrowdown:'s',arrowleft:'a',arrowright:'d'};
addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey||e.target.tagName==='INPUT')return;let k=e.key.toLowerCase();k=T[k]||k;if('wasd'.includes(k)&&k.length===1){t.add(k);e.preventDefault();ult=performance.now();pide()}});
addEventListener('keyup',e=>{let k=e.key.toLowerCase();t.delete(T[k]||k)});addEventListener('blur',()=>t.clear());
let a=null; let mueb=false;lienzo.addEventListener('pointerdown',e=>{if(!e.isPrimary)return;document.activeElement?.blur?.();mueb=M.baja(e);a=[e.clientX,e.clientY];lienzo.setPointerCapture(e.pointerId)});const suelta=e=>{M.sube(e);mueb=false;a=null};lienzo.addEventListener('pointerup',suelta);lienzo.addEventListener('pointercancel',suelta);
lienzo.addEventListener('pointermove',e=>{if(!a||!e.isPrimary)return;if(mueb){M.mueve(e);return}const x=e.clientX-a[0],y=e.clientY-a[1];a=[e.clientX,e.clientY];if(arriba){orb.a-=x*.006;orb.b=Math.min(1.5,Math.max(.25,orb.b+y*.005))}else{const k=cam.fov/70*.0045;yaw+=x*k;pit=Math.min(1.4,Math.max(-1.4,pit+y*k))}pide()});
lienzo.addEventListener('wheel',e=>{e.preventDefault();if(arriba)orb.r=Math.min(16,Math.max(3,orb.r*(1+e.deltaY*.001)));else{cam.fov=Math.min(90,Math.max(30,cam.fov+e.deltaY*.03));cam.updateProjectionMatrix()}pide()},{passive:false});
document.querySelectorAll('[data-ir]').forEach(b=>b.onclick=()=>ir(b.dataset.ir));document.querySelectorAll('[data-modo]').forEach(b=>b.onclick=()=>modo(b.dataset.modo));document.getElementById('arriba').onclick=()=>planta(!arriba);
document.querySelectorAll('[data-tecla]').forEach(b=>{const k=b.dataset.tecla;b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);t.add(k);ult=performance.now();pide()};b.onpointerup=b.onpointercancel=()=>t.delete(k)});
addEventListener('resize',ajusta);
const H=new URLSearchParams(location.hash.slice(1));modo(H.get('modo')||'dia');H.get('v')==='arriba'?planta(true):H.has('v')?ir(H.get('v').includes(',')?H.get('v').split(',').map(Number):H.get('v')):ir('sala');M.inicia();if(H.has('amoblar'))M.abre(true);if(H.has('limpio'))document.querySelectorAll('.barra,#ayuda,#pad,#modelos').forEach(e=>e.remove());document.body.classList.add('listo');
window.APTO={M,ir,modo,planta,orb,render:()=>{R.render(esc,cam)},cam,info:()=>R.info.render};
