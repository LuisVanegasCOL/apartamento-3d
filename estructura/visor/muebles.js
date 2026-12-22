import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
// ---------- catalogo: medidas en metros [ancho, fondo, alto] ----------
const C={crudo:'#d9cfbf',gris:'#8d9093',carbon:'#3f4347',verde:'#6d7f6a',azul:'#4c6478',terracota:'#b5694a',blanco:'#f1f0ec',negro:'#26272a',mostaza:'#c2943f',rosa:'#c9a096',rojo:'#a3182c',fucsia:'#ff3d8f',morado:'#6f2c8c',roble:'#c9a981',nogal:'#7b5a41'};
const TELAS=['crudo','gris','carbon','verde','azul','terracota','mostaza','rosa'],MADERAS=['roble','nogal','blanco','negro'],LISOS=['blanco','gris','negro','crudo','verde','azul','terracota'];
export const CAT={
 cama:{n:'Cama',g:'Habitación',m:[1.40,1.98,1.0],c:'crudo',p:TELAS,h:(k,w,d,a)=>{const b=.30;k.caja(w,b-.06,d,0,.06,0,'c',.03);k.caja(w,a-.06,.08,0,.06,-d/2+.04,'c',.03);k.caja(w-.04,.22,d-.1,0,b,.05,'#f4f2ee',.07);k.caja(w+.02,.07,d*.62,0,b+.18,d*.19,'c2',.03);const q=w>1.2?2:1;for(let i=0;i<q;i++)k.caja(w/q*.82,.13,.40,(i-(q-1)/2)*w/q,b+.20,-d/2+.36,'#fbfaf8',.06);for(const x of[-1,1])for(const z of[-1,1])k.caja(.05,.06,.05,x*(w/2-.08),0,z*(d/2-.08),'nogal')}},
 infantil:{n:'Cama infantil',g:'Habitación',m:[.70,1.40,.70],c:'blanco',p:MADERAS,h:(k,w,d,a)=>{k.caja(w,.05,d,0,.18,0,'c',.01);k.caja(w-.05,.12,d-.05,0,.23,0,'#fbfaf8',.04);k.caja(w-.04,.05,d*.58,0,.33,d*.17,'azul',.02);k.caja(w*.6,.08,.24,0,.35,-d/2+.2,'#ffffff',.035);for(const z of[-1,1])k.caja(w,a-(z>0?.2:0),.03,0,0,z*(d/2-.015),'c',.01);for(const x of[-1,1]){k.caja(.02,.05,d*.5,x*(w/2-.01),.48,-d*.24,'c',.006);k.caja(.02,.32,.03,x*(w/2-.01),.18,0,'c',.004)}}},
 noche:{n:'Mesa de noche',g:'Habitación',m:[.40,.35,.50],c:'roble',p:MADERAS,h:cajonera(2,.12)},
 comoda:{n:'Cómoda',g:'Habitación',m:[.80,.42,.85],c:'roble',p:MADERAS,h:cajonera(4,.08)},
 escritorio:{n:'Escritorio',g:'Habitación',m:[1.0,.50,.75],c:'roble',p:MADERAS,h:(k,w,d,a)=>{k.caja(w,.03,d,0,a-.03,0,'c',.006);k.caja(w*.34,.12,d-.06,w*.3,a-.15,0,'c',.004);patas(k,w,d,a-.03,'negro')}},
 sofa:{n:'Sofá',g:'Sala',m:[1.60,.80,.80],c:'gris',p:TELAS,h:(k,w,d,a)=>{const r=.14;k.caja(w,.24,d,0,.12,0,'c',.05);k.caja(w-.02,a-.2,.18,0,.2,-d/2+.10,'c',.07);for(const x of[-1,1])k.caja(r,.44,d,x*(w-r)/2,.12,0,'c',.05);const q=w>1.9?3:w>1.1?2:1,u=(w-2*r)/q;for(let i=0;i<q;i++){const x=(i-(q-1)/2)*u;k.caja(u-.01,.14,d-.2,x,.34,.08,'c',.05);k.caja(u-.03,a-.44,.15,x,.45,-d/2+.25,'c',.07)}patitas(k,w,d,.12)}},
 sillon:{n:'Sillón',g:'Sala',m:[.72,.75,.80],c:'verde',p:TELAS,h:(k,w,d,a)=>{k.caja(w,.2,d,0,.18,0,'c',.06);k.caja(w-.16,.13,d-.18,0,.36,.05,'c',.06);k.caja(w,a-.22,.16,0,.2,-d/2+.09,'c',.07);for(const x of[-1,1])k.caja(.11,.38,d,x*(w/2-.055),.2,0,'c',.05);patitas(k,w,d,.18)}},
 centro:{n:'Mesa de centro',g:'Sala',m:[.80,.45,.40],c:'roble',p:MADERAS,h:(k,w,d,a)=>{k.caja(w,.035,d,0,a-.035,0,'c',.01);k.caja(w-.12,.02,d-.10,0,.13,0,'c',.004);patas(k,w,d,a-.035,'negro')}},
 tv:{n:'Mueble de TV',g:'Sala',m:[1.20,.35,.45],c:'roble',p:MADERAS,h:(k,w,d,a)=>{k.caja(w,a-.12,d,0,.12,0,'c',.006);const q=w>1?3:2;for(let i=0;i<q;i++)k.caja(w/q-.012,a-.15,.012,(i-(q-1)/2)*w/q,.135,d/2+.006,'c2',.003);patitas(k,w,d,.12);const t=w*.82;k.caja(t,t*.57,.03,0,a+.06,-.05,'#101114',.006);k.caja(t*.4,.012,.18,0,a,-.05,'negro');k.caja(.05,.07,.03,0,a,-.05,'negro')}},
 tvpared:{n:'Televisor de pared',g:'Sala',m:[.97,.05,.56],c:'negro',p:['negro','blanco'],pared:1,h:(k,w,d,a)=>{k.caja(w,a,d,0,0,0,'c',.005,{r:.4});k.caja(w-.016,a-.02,.003,0,.012,d/2+.001,'#0b0c0f',.001,{r:.08})}},
 biblioteca:{n:'Estantería',g:'Sala',m:[.70,.30,1.70],c:'roble',p:MADERAS,h:(k,w,d,a)=>{for(const x of[-1,1])k.caja(.022,a,d,x*(w/2-.011),0,0,'c');const q=Math.max(2,Math.round(a/.36));for(let i=0;i<=q;i++)k.caja(w-.044,.022,d,0,i*(a-.022)/q,0,'c');k.caja(w-.044,a,.008,0,0,-d/2+.004,'c2');const L=['terracota','crudo','azul','verde','mostaza','blanco','carbon'];for(let i=0;i<q;i++){let x=-w/2+.05,j=0;const y=i*(a-.022)/q+.022,H=(a-.022)/q-.022;while(x<w*(i%2?.05:.28)&&x<w/2-.08){const g=.022+((i*7+j*5)%4)*.006;k.caja(g,H*(.62+((i*3+j*7)%5)*.05),d*.66,x+g/2,y,-.02,L[(i*2+j)%7]);x+=g+.003;j++}}}},
 lampara:{n:'Lámpara de pie',g:'Sala',m:[.38,.38,1.50],c:'crudo',p:TELAS,h:(k,w,d,a)=>{k.cil(w*.36,w*.36,.02,0,0,0,'negro');k.cil(.011,.011,a-.2,0,.02,0,'negro');k.cil(w*.36,w*.5,.28,0,a-.28,0,'c',.35)}},
 comedor:{n:'Mesa de comedor',g:'Comedor',m:[.90,.70,.75],c:'roble',p:MADERAS,h:(k,w,d,a)=>{k.caja(w,.035,d,0,a-.035,0,'c',.01);patas(k,w,d,a-.035,'c')}},
 redonda:{n:'Mesa redonda',g:'Comedor',m:[.80,.80,.75],c:'blanco',p:MADERAS,redonda:1,h:(k,w,d,a)=>{k.cil(w/2,w/2,.03,0,a-.03,0,'c',0,48);k.cil(.035,.035,a-.05,0,.02,0,'negro');k.cil(w*.27,w*.27,.02,0,0,0,'negro',0,36)}},
 silla:{n:'Silla',g:'Comedor',m:[.44,.48,.82],c:'crudo',p:[...TELAS,'negro'],h:(k,w,d,a)=>{k.caja(w,.06,d-.04,0,.43,.02,'c',.025);k.caja(w-.04,a-.56,.035,0,.56,-d/2+.03,'c',.015);for(const x of[-1,1]){k.caja(.028,.43,.028,x*(w/2-.03),0,d/2-.03,'roble');k.caja(.028,a-.1,.028,x*(w/2-.03),0,-d/2+.03,'roble')}}},
 butaco:{n:'Butaco de barra',g:'Comedor',m:[.36,.36,.62],c:'negro',p:LISOS,h:(k,w,d,a)=>{k.caja(w,.05,d,0,a-.05,0,'c',.02);patas(k,w,d,a-.05,'roble');k.caja(w-.05,.02,.02,0,.2,d/2-.03,'roble')}},
 nevera:{n:'Nevera',g:'Electrodomésticos',m:[.60,.60,1.60],c:'gris',p:['gris','blanco','negro'],h:(k,w,d,a)=>{const f=a*.32,o={r:.3,me:.35};k.caja(w,a-.03,d-.05,0,.03,-.025,'c',.01,o);k.caja(w-.006,a-f-.045,.045,0,.035,d/2-.0225,'c',.012,o);k.caja(w-.006,f-.012,.045,0,a-f+.006,d/2-.0225,'c',.012,o);for(const[y,l]of[[a-f-.42,.36],[a-f+.06,.24]])k.caja(.016,l,.02,-w/2+.05,y,d/2+.012,'negro',.005)}},
 lavadora:{n:'Lavadora',g:'Electrodomésticos',m:[.60,.55,.85],c:'blanco',p:['blanco','gris','negro'],h:(k,w,d,a)=>{const o={r:.3,me:.1};k.caja(w,a,d-.03,0,0,-.015,'c',.015,o);k.caja(w-.01,.11,.03,0,a-.12,d/2-.015,'c2',.006,o);k.disco(w*.33,.03,0,a*.45,d/2-.02,'gris');k.disco(w*.26,.04,0,a*.45,d/2-.015,'#1c2126')}},
 micro:{n:'Microondas',g:'Electrodomésticos',m:[.46,.35,.27],c:'negro',p:['negro','gris','blanco'],sube:.85,h:(k,w,d,a)=>{k.caja(w,a,d,0,0,0,'c',.008,{r:.35});k.caja(w*.68,a-.05,.006,-w*.13,.025,d/2+.002,'#0d0e10',.002,{r:.1});k.caja(.012,a-.08,.02,w*.24,.04,d/2+.01,'gris')}},
 tapete:{n:'Tapete',g:'Decoración',m:[1.40,1.0,.012],c:'crudo',p:TELAS,plano:1,h:(k,w,d,a)=>{k.caja(w,a,d,0,0,0,'c',.004,{r:1});for(const x of[-1,1])k.caja(.035,.002,d-.12,x*(w/2-.09),a,0,'c2');for(const z of[-1,1])k.caja(w-.215,.002,.035,0,a,z*(d/2-.078),'c2')}},
 planta:{n:'Planta',g:'Decoración',m:[.45,.45,1.10],c:'blanco',p:LISOS,h:(k,w,d,a)=>{const p=Math.min(.3,a*.28),r=Math.min(w*.32,.17);k.cil(r,r*.78,p,0,0,0,'c',0,28);k.cil(r*.9,r*.9,.01,0,p-.02,0,'#4b3a2c');const n=16;for(let i=0;i<n;i++){const t=i/n,g=i*2.4;k.hoja(p-.03,a*(.62+.38*((i*5)%7)/7)-p,w/2*(.55+.45*((i*3)%5)/5),g,.055+.02*t)}}},
 perro:{n:'Cama para perro',g:'Decoración',m:[.70,.50,.18],c:'gris',p:TELAS,h:(k,w,d,a)=>{k.caja(w-.06,.07,d-.06,0,0,0,'c',.03);k.caja(w-.2,.07,d-.2,0,.05,0,'#efe9de',.03);for(const z of[-1,1])k.caja(w,a*(z>0?.65:1),.11,0,0,z*(d/2-.055),'c',.05);for(const x of[-1,1])k.caja(.11,a,d,x*(w/2-.055),0,0,'c',.05)}},
 redondacama:{n:'Cama redonda',g:'😈🍆',m:[1.90,1.90,.60],c:'rojo',p:['rojo','morado','negro','crudo'],tela:1,redonda:1,h:(k,w,d,a)=>{const r=w/2;k.cil(r,r*.96,.26,0,.05,0,'negro',0,56);k.cil(r-.03,r-.03,.22,0,.31,0,'c',0,56);k.cil(r-.10,r-.03,.05,0,.53,0,'c',0,56);for(const x of[-1,1])k.caja(.55,.14,.36,x*.32,.57,-r*.60,'#f6eef0',.06);k.caja(.38,.12,.24,0,.58,-r*.30,'fucsia',.05);k.aro(r+.005,.012,.06,'fucsia',1)}},
 jacuzzi:{n:'Jacuzzi',g:'😈🍆',m:[1.40,1.40,.70],c:'blanco',p:['blanco','negro','morado'],h:(k,w,d,a)=>{const b=.16,o={r:.15};for(const z of[-1,1])k.caja(w,a,b,0,0,z*(d-b)/2,'c',.05,o);for(const x of[-1,1])k.caja(b,a,d-.04,x*(w-b)/2,0,0,'c',.05,o);k.caja(w-.1,.12,d-.1,0,.02,0,'c',.02,o);k.caja(w-b*1.6,.01,d-b*1.6,0,a-.13,0,'#58b9d6',.002,{r:.05,em:.5});for(let i=0;i<46;i++){const g=i*2.4,q=Math.sqrt(i/46)*(w/2-b-.06);k.bola(.018+.022*((i*7)%5)/5,Math.cos(g)*q,a-.118,Math.sin(g)*q,'#ffffff',{r:.3})}for(const x of[-1,1])k.cil(.02,.02,.10,x*.09,a,-d/2+.08,'gris')}},
 tubo:{n:'Tubo',g:'😈🍆',m:[.40,.40,2.19],c:'gris',p:['gris','mostaza'],redonda:1,h:(k,w,d,a)=>{const o={r:.12,me:1};k.cil(.024,.024,a-.02,0,.01,0,'c',o);k.cil(w/2,w/2,.025,0,0,0,'c',o,40);k.cil(.07,.07,.03,0,a-.03,0,'c',o)}},
 curvo:{n:'Sillón curvo',g:'😈🍆',m:[.55,1.40,.75],c:'rojo',p:['rojo','morado','negro'],h:(k,w,d,a)=>{const P=[];for(let i=0;i<=40;i++){const t=i/40;P.push([-d/2+d*t,a*(.50+.50*Math.cos(Math.PI*2*t*.82)*(t<.61?1:.55))*.62+a*.38])}k.perfil(P,.07,w,'c');k.caja(w*.8,.04,d*.7,0,0,0,'negro',.01)}},
 neon:{n:'Corazón de neón',g:'😈🍆',m:[.80,.04,.70],c:'fucsia',p:['fucsia','rojo','morado'],pared:1,h:(k,w,d,a)=>{for(const e of[1,.68]){const P=[];for(let i=0;i<60;i++){const t=i/60*Math.PI*2;P.push([16*Math.sin(t)**3/33*w*e,a*.54+(13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t))/30*a*e,.012])}k.tubo(P,.011,'c')}}},
 espejo:{n:'Espejo',g:'😈🍆',m:[1.20,.03,1.20],c:'mostaza',p:['mostaza','negro','blanco'],pared:1,h:(k,w,d,a)=>{k.caja(w,a,d,0,0,0,'c',.004);k.caja(w-.07,a-.07,.004,0,.035,d/2+.001,'#e6e9ec',.001,{r:.03,me:1})}},
 disco:{n:'Bola de espejos',g:'😈🍆',m:[.26,.26,.34],c:'gris',p:['gris','mostaza','fucsia'],techo:1,redonda:1,h:(k,w,d,a)=>{const G=k.bola(w/2,0,w/2,0,'c',{r:.12,me:1,plano:1});k.cil(.004,.004,a-w,0,w,0,'negro')}},
 cuadro:{n:'Cuadro',g:'Decoración',m:[.60,.03,.80],c:'negro',p:['negro','roble','blanco'],pared:1,h:(k,w,d,a)=>{k.caja(w,a,d,0,0,0,'c',.003);k.caja(w-.03,a-.03,.004,0,.015,d/2+.001,'#f3efe6');const s=Math.min(w,a);k.disco(s*.19,.003,w*.10,a*.62,d/2+.002,'terracota');k.caja(w*.52,a*.20,.003,-w*.08,a*.24,d/2+.0035,'verde');k.caja(w*.30,a*.26,.003,w*.12,a*.17,d/2+.005,'mostaza')}}
};
// ---------- propuestas completas ----------
const p=(t,x,z,r=0,m,c,y)=>({t,x,z,r,m:m||[...CAT[t].m],c:c||CAT[t].c,y:y??CAT[t].sube??0});
const lavado=()=>p('lavadora',1.30,4.78,90,[.60,.55,.85]),neveraG=()=>p('nevera',3.02,4.80,270,[.60,.60,1.62]);
const sala=(c,s=1.5)=>[p('sofa',.95,.62,0,[s,.80,.80],c),p('tvpared',.76,2.163,180,null,null,1.0)];
const doble=(c)=>[p('cama',4.97,3.31,270,[1.40,1.98,1.0],c),p('noche',5.77,2.38,270,[.40,.35,.50]),p('cuadro',5.985,3.31,270,[.80,.03,.55],'roble',1.3)];
export const PROPUESTAS=[
 {n:'Persona sola',i:()=>[...sala('gris'),p('tapete',.98,1.42,0,[1.3,.75,.012]),p('nevera',3.05,4.80,270,[.50,.52,1.20],'gris'),lavado(),p('cama',5.43,2.86,0,[1.0,1.95,.95],'verde'),p('noche',4.70,2.06,0),p('butaco',2.40,2.50,180),p('butaco',2.79,2.50,180),p('sillon',4.0,.62,0,[.70,.72,.80],'terracota'),p('planta',4.18,1.42,0,[.42,.42,1.0])]},
 {n:'Pareja con hijo',i:()=>[...sala('azul'),p('tapete',.98,1.42,0,[1.3,.75,.012]),neveraG(),lavado(),...doble('crudo'),p('infantil',4.08,.91,0),p('comedor',2.72,.53,0,[.75,.60,.75]),p('silla',2.24,.53,90),p('silla',3.20,.53,270),p('silla',2.72,.98,180)]},
 {n:'Pareja con perro',i:()=>[...sala('terracota'),p('tapete',.98,1.42,0,[1.3,.75,.012]),neveraG(),lavado(),...doble('gris'),p('redonda',2.75,.66,0,[.70,.70,.75]),p('silla',2.24,.66,90),p('silla',3.26,.66,270),p('perro',4.05,.50,0),p('planta',4.18,1.42,0,[.42,.42,1.0])]},
 {n:'Trabajo remoto',i:()=>[...sala('verde'),p('centro',.98,1.42,0,[.70,.40,.38]),neveraG(),lavado(),...doble('azul'),p('escritorio',4.16,.78,270,[1.10,.55,.75]),p('silla',3.70,.78,90,null,'negro'),p('biblioteca',3.86,1.52,180,[.75,.30,1.70]),p('butaco',2.40,2.50,180),p('butaco',2.79,2.50,180)]},
 {n:'😈🍆',noche:1,i:()=>[p('redondacama',5.10,3.10,270,[1.75,1.75,.60]),p('neon',5.985,3.08,270,null,null,1.15),p('jacuzzi',.87,.92),p('neon',.165,.92,90,[.60,.04,.52],'morado',1.2),p('tubo',2.74,1.25,0,[.40,.40,2.19]),p('disco',1.95,1.45,0),p('curvo',4.10,.92,0),p('espejo',.76,2.165,180,[1.1,.03,1.1],null,.75),neveraG(),lavado()]}
];
const MESAS=new Set(['comedor','redonda','escritorio']),ASIENTOS=new Set(['silla','butaco']);
function patas(k,w,d,a,c){for(const x of[-1,1])for(const z of[-1,1])k.caja(.035,a,.035,x*(w/2-.03),0,z*(d/2-.03),c)}
function patitas(k,w,d,a){for(const x of[-1,1])for(const z of[-1,1])k.caja(.035,a,.035,x*(w/2-.07),0,z*(d/2-.07),'nogal')}
function cajonera(q,b){return(k,w,d,a)=>{k.caja(w,a-b,d-.015,0,b,-.0075,'c',.005);const h=(a-b-.02)/q;for(let i=0;i<q;i++){k.caja(w-.02,h-.01,.015,0,b+.012+i*h,d/2-.0075,'c2',.003);k.caja(Math.min(.14,w*.3),.01,.016,0,b+h*(i+.72),d/2+.008,'negro')}patitas(k,w,d,b)}}
const MADERA=new Set(['roble','nogal']);

export function amoblar(ctx){
 const {esc,cam,lienzo,gr,D,W,tex,pide,estado}=ctx, S=D.S, $=q=>document.querySelector(q);
 // ---- luz del cuarto para los muebles ----
 const sonda={}; for(const m in D.sonda.d){const f=new Float32Array(Uint8Array.from(atob(D.sonda.d[m]),c=>c.charCodeAt(0)).buffer),[a,b,c]=D.sonda.n,h=new Uint16Array(a*b*c*6*4);
  for(let z=0;z<c;z++)for(let y=0;y<b;y++)for(let x=0;x<a;x++)for(let e=0;e<6;e++){const i=(((z*b+y)*a+x)*6+e)*3,o=(((e*c+z)*b+y)*a+x)*4;for(let q=0;q<3;q++)h[o+q]=THREE.DataUtils.toHalfFloat(f[i+q]);h[o+3]=THREE.DataUtils.toHalfFloat(1)}
  const t=new THREE.Data3DTexture(h,a,b,c*6);t.type=THREE.HalfFloatType;t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;sonda[m]=t}
 const uS={value:null},uO={value:new THREE.Vector3(...D.sonda.o)},uP={value:new THREE.Vector3(...D.sonda.p)},uN={value:new THREE.Vector3(...D.sonda.n)};
 const luzMueble=s=>{Object.assign(s.uniforms,{sonda:uS,sO:uO,sP:uP,sN:uN});
  s.vertexShader='varying vec3 vPm;varying vec3 vNm;\n'+s.vertexShader.replace('#include <fog_vertex>','#include <fog_vertex>\nvPm=(modelMatrix*vec4(transformed,1.)).xyz;vNm=mat3(modelMatrix)*objectNormal;');
  s.fragmentShader='precision highp sampler3D;uniform sampler3D sonda;uniform vec3 sO,sP,sN;varying vec3 vPm;varying vec3 vNm;\nvec3 lee(float e,vec3 g){return texture(sonda,vec3((g.xy+.5)/sN.xy,(e*sN.z+g.z+.5)/(6.*sN.z))).rgb;}\n'+s.fragmentShader.replace('#include <lights_fragment_maps>',`
   {vec3 g=clamp((vPm-sO)/sP,vec3(0.),sN-1.),n=normalize(vNm),q=n*n;if(!gl_FrontFacing)n=-n;
   vec3 E=q.x*lee(n.x>0.?0.:1.,g)+q.y*lee(n.y>0.?2.:3.,g)+q.z*lee(n.z>0.?4.:5.,g);irradiance+=E*PI;}
   #include <lights_fragment_maps>
   radiance*=clamp(dot(irradiance,vec3(.3333))/PI*1.1,.04,1.);`).replace('#include <tonemapping_fragment>',`
   // NeutralToneMapping resta un pie de hasta .04: se devuelve para conservar el color de telas y maderas
   {vec3 k=gl_FragColor.rgb;float m=min(k.r,min(k.g,k.b));gl_FragColor.rgb=k+(m<.04?sqrt(m/6.25)-m:.04);}
   #include <tonemapping_fragment>`)};
 // ---- piezas ----
 const lienzoTela=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),i=x.createImageData(128,128);for(let k=0;k<128*128;k++){const u=k%128,v=k>>7,g=226+((u>>1)+(v>>1))%2*12+Math.random()*17;i.data.set([g,g,g,255],k*4)}x.putImageData(i,0,0);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t})();
 const cacheM=new Map();
 function material(nom,o={}){const k=nom+JSON.stringify(o);if(cacheM.has(k))return cacheM.get(k);const mad=MADERA.has(nom.replace('*','')),osc=nom.endsWith('*'),base=nom.replace('*','');
  const col=new THREE.Color(C[base]||base);if(mad)col.set(base==='roble'?'#ffffff':'#8a6b58');if(osc)col.multiplyScalar(.86);
  const m=new THREE.MeshStandardMaterial({color:col,roughness:o.r??(mad?.55:o.tela?.95:.6),metalness:o.me??0,map:mad?tex['madera_clara.jpg']:o.tela?lienzoTela:null,side:o.hoja?2:0,flatShading:!!o.plano,emissive:o.em?new THREE.Color(C[base]||base):0x000000,emissiveIntensity:o.em||0});
  m.onBeforeCompile=luzMueble;m.customProgramCacheKey=()=>'mueble';cacheM.set(k,m);return m}
 const uvs=(g,esc)=>{const p=g.attributes.position,n=g.attributes.normal,u=g.attributes.uv;for(let i=0;i<p.count;i++){const X=Math.abs(n.getX(i)),Y=Math.abs(n.getY(i)),Z=Math.abs(n.getZ(i));if(Y>X&&Y>Z)u.setXY(i,p.getZ(i)/esc[0],p.getX(i)/esc[1]);else if(X>Z)u.setXY(i,p.getZ(i)/esc[0],p.getY(i)/esc[1]);else u.setXY(i,p.getX(i)/esc[0],p.getY(i)/esc[1])}};
 function arma(it){const d=CAT[it.t],g=new THREE.Group(),[w,f,a]=it.m,telas=d.tela||d.p[0]==='crudo';
  const mm=(c,o)=>{const n=c==='c'?it.c:c==='c2'?it.c+'*':c;const tela=(c==='c'||c==='c2')&&telas&&!MADERA.has(it.c);return material(n,{...(tela?{tela:1}:{}),...o})};
  const pon=(geo,c,o,x,y,z)=>{const m=mm(c,o);uvs(geo,m.map===lienzoTela?[.12,.12]:[.9,1.8]);const q=new THREE.Mesh(geo,m);q.position.set(x,y,z);g.add(q);return q};
  const k={caja:(w,h,d,x,y,z,c,r=.003,o)=>pon(new RoundedBoxGeometry(Math.max(w,.002),Math.max(h,.002),Math.max(d,.002),r>.02?4:2,Math.min(r,w/2.01,h/2.01,d/2.01)),c,o,x,y+h/2,z),
   cil:(r1,r2,h,x,y,z,c,em=0,s=24)=>pon(new THREE.CylinderGeometry(r1,r2,h,s),c,typeof em==='object'?em:em?{em}:undefined,x,y+h/2,z),
   bola:(r,x,y,z,c,o)=>pon(o?.plano?new THREE.IcosahedronGeometry(r,4):new THREE.SphereGeometry(r,10,8),c,o,x,y,z),
   aro:(r,g,y,c,em)=>{const G=new THREE.TorusGeometry(r,g,8,64);G.rotateX(Math.PI/2);return pon(G,c,{em},0,y,0)},
   tubo:(P,r,c)=>pon(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P.map(q=>new THREE.Vector3(...q)),true),120,r,8,true),c,{em:1},0,0,0),
   perfil:(P,y0,w,c)=>{const s=new THREE.Shape();s.moveTo(P[0][0],y0);for(const q of P)s.lineTo(q[0],q[1]);s.lineTo(P.at(-1)[0],y0);const G=new THREE.ExtrudeGeometry(s,{depth:w-.06,bevelSize:.03,bevelThickness:.03,bevelOffset:-.03,bevelSegments:4});G.translate(0,0,-(w-.06)/2);G.rotateY(-Math.PI/2);return pon(G,c,{r:.35},0,0,0)},
   disco:(r,h,x,y,z,c)=>{const G=new THREE.CylinderGeometry(r,r,h,36);G.rotateX(Math.PI/2);return pon(G,c,{r:.3},x,y,z)},
   hoja:(y0,alto,sale,ang,an)=>{const n=8,P=[],I=[];for(let i=0;i<=n;i++){const t=i/n,r=sale*t*t,y=y0+alto*(t-.18*t*t*t),e=an*Math.sin(Math.PI*Math.min(1,t*.93+.05))**.8;for(const s of[-1,1])P.push(Math.cos(ang)*r-Math.sin(ang)*e*s,y,Math.sin(ang)*r+Math.cos(ang)*e*s);if(i)I.push(2*i-2,2*i-1,2*i,2*i-1,2*i+1,2*i)}const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(P,3));G.setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(P.length/3*2),2));G.setIndex(I);G.computeVertexNormals();const q=new THREE.Mesh(G,material('#5f7f4f',{hoja:1,r:.6}));g.add(q)}};
  d.h(k,w,f,a);
  if(!d.pared&&!d.plano&&!d.techo){const s=new THREE.Mesh(new THREE.PlaneGeometry(w+.24,f+.24),matSombra);s.rotation.x=-Math.PI/2;s.position.y=.004;s.renderOrder=1;s.userData.sombra=1;g.add(s)}
  return g}
 const matSombra=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),i=x.createImageData(128,128);const e=v=>{const t=Math.min(1,Math.max(0,Math.min(v,127-v)/26));return t*t*(3-2*t)};for(let k=0;k<16384;k++)i.data.set([20,16,12,e(k%128)*e(k>>7)*135],k*4);x.putImageData(i,0,0);return new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(c),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2})})();
 // ---- estado ----
 let items=[],sel=null,activo=false,hist=[],sig=1; const raiz=new THREE.Group();esc.add(raiz);
 const marco=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1,1,1)),new THREE.LineBasicMaterial({color:0x1f7a5c,depthTest:false,transparent:true}));marco.renderOrder=10;marco.visible=false;esc.add(marco);
 const copia=()=>items.map(({t,m,c,x,z,y,r})=>({t,m:[...m],c,x,z,y,r}));
 // "Mi diseño" conserva lo que la persona edita aunque despues mire una propuesta
 let mio=null; const menu=$('#modelo'),pon=(k,v)=>{try{localStorage.setItem(k,v)}catch{}},toma=k=>{try{return localStorage.getItem(k)}catch{return null}};
 const elegido=v=>{const o=menu.querySelector('[value=mio]');o.hidden=o.disabled=!mio;menu.value=v;document.body.classList.toggle('pasion',!!PROPUESTAS[v]?.noche)};
 const guarda=(v='mio')=>{if(v==='mio'){mio=copia();pon('apto-mio',JSON.stringify(mio))}pon('apto-diseno',JSON.stringify(copia()));pon('apto-modelo',v);elegido(v)};
 const marca=()=>{hist.push(JSON.stringify(copia()));if(hist.length>60)hist.shift();$('#deshacer').disabled=false};
 function refresca(it){if(it.o){raiz.remove(it.o);it.o.traverse(q=>q.geometry?.dispose())}it.o=arma(it);it.o.traverse(q=>q.userData.it=it);raiz.add(it.o);coloca(it)}
 function coloca(it){it.o.position.set(it.x,it.y||0,it.z);it.o.rotation.y=it.r*Math.PI/180}
 function carga(L){for(const i of items){raiz.remove(i.o);i.o.traverse(q=>q.geometry?.dispose())}items=[];for(const i of L){if(!CAT[i.t])continue;const n={...i,m:[...i.m],id:sig++};items.push(n);refresca(n)}elige(null)}
 // ---- choques: rectangulos girados ----
 const rect=it=>({x:it.x,z:it.z,w:it.m[0]/2,d:it.m[1]/2,r:it.r*Math.PI/180,y0:it.y||0,y1:(it.y||0)+it.m[2]});
 const ejes=q=>[[Math.cos(q.r),-Math.sin(q.r)],[Math.sin(q.r),Math.cos(q.r)]];
 function toca(a,b,h=.012){if(a.y0>=b.y1-.005||b.y0>=a.y1-.005)return false;const A=ejes(a),B=ejes(b),dx=b.x-a.x,dz=b.z-a.z;for(const e of[...A,...B]){const p=q=>{const E=ejes(q);return q.w*Math.abs(E[0][0]*e[0]+E[0][1]*e[1])+q.d*Math.abs(E[1][0]*e[0]+E[1][1]*e[1])};if(Math.abs(dx*e[0]+dz*e[1])>=p(a)+p(b)-h)return false}return true}
 const aRect=o=>({x:(o[0]+o[2])/2,z:(o[1]+o[3])/2,w:(o[2]-o[0])/2,d:(o[3]-o[1])/2,r:0,y0:o[4],y1:o[5]});
 const OBST=D.obst.map(o=>({...aRect(o.q),n:o.n})),PASO=D.paso.map(o=>({...aRect(o.q),n:o.n}));
 const dentro=(x,z)=>D.libre.some(r=>x>=r[0]&&x<=r[2]&&z>=r[1]&&z<=r[3]);
 function avisos(it){const d=CAT[it.t],a=rect(it),L=[];if(d.pared)return L;if(!dentro(it.x,it.z))return['Está fuera del apartamento'];if(d.plano)return L;
  const n=new Set;for(const o of OBST)if(toca(a,o))n.add(o.n);for(const o of n)L.push('Choca con '+o);
  for(const b of items)if(b!==it&&!CAT[b.t].plano&&!CAT[b.t].pared&&!(MESAS.has(it.t)&&ASIENTOS.has(b.t)||MESAS.has(b.t)&&ASIENTOS.has(it.t))&&toca(a,rect(b)))L.push('Choca con: '+CAT[b.t].n.toLowerCase());
  for(const o of PASO)if(toca(a,o,.03))L.push(o.n);return L}
 // ---- interfaz ----
 const lista=$('#catalogo');{const op=(v,n)=>{const o=document.createElement('option');o.value=v;o.textContent=n;menu.append(o)};op('vacio','Vacío');PROPUESTAS.forEach((q,i)=>op(i,q.n));op('mio','Mi diseño');elegido('vacio');menu.onchange=()=>{propone(menu.value);menu.blur()}}{let g='';for(const t in CAT){const d=CAT[t];if(d.g!==g){g=d.g;const h=document.createElement('h3');h.textContent=g;lista.append(h)}const b=document.createElement('button');b.dataset.agrega=t;b.innerHTML=`<span>${d.n}</span><small>${d.m.slice(0,2).map(v=>Math.round(v*100)).join(' × ')}</small>`;b.onclick=()=>agrega(t);lista.append(b)}}
 let deNoche=false;
 function propone(v){const q=PROPUESTAS[v],noche=$('[data-modo=noche]');marca();carga(v==='mio'?mio:q?q.i():[]);guarda(v);
  if(q?.noche&&noche.getAttribute('aria-pressed')!=='true'){noche.click();deNoche=true}else if(!q?.noche&&deNoche){$('[data-modo=dia]').click();deNoche=false}estadoSel();pide()}
 function elige(it){sel=it;$('#ficha').hidden=!it;$('#catalogo').hidden=!!it;marco.visible=!!it&&activo;if(it){const d=CAT[it.t];$('#f-nombre').textContent=d.n;['ancho','fondo','alto'].forEach((k,i)=>{const e=$('#f-'+k);e.value=Math.round(it.m[i]*1000)/10;e.closest('label').hidden=(d.plano&&i===2)||(d.pared&&i===1)||(d.redonda&&i===1)});
   $('#f-colores').replaceChildren(...d.p.map(c=>{const b=document.createElement('button');b.className='color';b.style.background=C[c];b.title=b.ariaLabel=c;b.setAttribute('aria-pressed',c===it.c);b.onclick=()=>{marca();it.c=c;refresca(it);elige(it);guarda()};return b}));$('#f-giro').hidden=!!d.pared}estadoSel();pide()}
 function estadoSel(){const e=$('#f-aviso');let mal=0;for(const i of items)if(avisos(i).length)mal++;$('#resumen').textContent=items.length?`${items.length} ${items.length===1?'mueble':'muebles'}`+(mal?`, ${mal} con aviso`:', todo cabe'):'Toca un mueble para ponerlo';$('#resumen').classList.toggle('mal',mal>0);
  if(!sel)return;const L=avisos(sel);e.textContent=L.length?L.join('. ')+'.':'Cabe bien aquí.';e.classList.toggle('mal',L.length>0);marco.material.color.set(L.length?0xc8362a:0x1f7a5c);marco.position.set(sel.x,(sel.y||0)+sel.m[2]/2,sel.z);marco.rotation.y=sel.r*Math.PI/180;marco.scale.set(sel.m[0]+.02,sel.m[2]+.02,sel.m[1]+.02);marco.visible=activo}
 const ray=new THREE.Raycaster(),pl=new THREE.Plane(new THREE.Vector3(0,1,0),0);
 const apunta=(cx,cy)=>{const r=lienzo.getBoundingClientRect();ray.setFromCamera(new THREE.Vector2((cx-r.left)/r.width*2-1,1-(cy-r.top)/r.height*2),cam)};
 const visibles=()=>gr.children.filter(o=>o.visible&&o.material.opacity>.5);
 function agrega(t){const d=CAT[t],it={t,m:[...d.m],c:d.c,x:0,z:0,y:d.techo?D.techo-d.m[2]:d.sube||0,r:0,id:sig++};marca();
  if(d.pared){it.y=1.0;const r=lienzo.getBoundingClientRect();let ok=false;for(const[u,v]of[[.5,.4],[.35,.4],[.65,.4],[.5,.55],[.2,.4],[.8,.4]]){apunta(r.left+r.width*u,r.top+r.height*v);if(enPared(it)){ok=true;break}}if(!ok){const p=W(485.2,265,0);it.x=p.x+.015;it.z=p.z;it.r=90}}
  else{const r=lienzo.getBoundingClientRect();apunta(r.left+r.width/2,r.top+r.height*.6);const q=new THREE.Vector3();if(!ray.ray.intersectPlane(pl,q)||!dentro(q.x,q.z)){const b=estado().arriba?W(400,265,0):cam.position;q.set(b.x,0,b.z)}
   const seVe=()=>{const v=new THREE.Vector3(it.x,it.m[2]/2,it.z).project(cam);return v.z<1&&Math.abs(v.x)<.8&&v.y<.75&&v.y>-.7};
   let mejor=null;for(const vista of[true,false]){if(mejor)break;busca:for(const giro of[0,90,180,270])for(let R=0;R<4.2;R+=.12)for(let k=0;k<(R?20:1);k++){it.x=q.x+R*Math.cos(k*.314);it.z=q.z+R*Math.sin(k*.314);it.r=giro;if((!vista||seVe())&&!avisos(it).length&&(!mejor||R<mejor[0])){mejor=[R,it.x,it.z,giro];continue busca}}}
   if(mejor)[,it.x,it.z,it.r]=mejor;else{it.x=q.x;it.z=q.z;it.r=0}}
  items.push(it);refresca(it);elige(it);guarda();const v=new THREE.Vector3(it.x,(it.y||0)+it.m[2]/2,it.z).project(cam);if(v.z>1||Math.abs(v.x)>1||Math.abs(v.y)>1)$('#f-aviso').textContent+=' Quedó fuera de tu vista: mira alrededor o usa Desde arriba.'}
 function enPared(it){const h=ray.intersectObjects(visibles(),false)[0];if(!h||!h.face||Math.abs(h.face.normal.y)>.3)return false;const n=h.face.normal;it.x=h.point.x+n.x*.017;it.z=h.point.z+n.z*.017;it.y=Math.min(D.techo-it.m[2]-.02,Math.max(.1,h.point.y-it.m[2]/2));it.r=Math.atan2(n.x,n.z)*180/Math.PI;return true}
 function iman(it){ // se pega a la pared si queda a menos de 7 cm
  const a=((it.r%90)+90)%90;if(a>1&&a<89)return;const giro=Math.round(it.r/90)%2,w=(giro?it.m[1]:it.m[0])/2,d=(giro?it.m[0]:it.m[1])/2;
  for(const o of OBST){if((it.y||0)>=o.y1||it.m[2]+(it.y||0)<=o.y0)continue;const dx=it.x-o.x,dz=it.z-o.z,gx=Math.abs(dx)-o.w-w,gz=Math.abs(dz)-o.d-d;if(gz<-.03&&gx<.07&&gx>-.15&&gx>gz)it.x-=Math.sign(dx)*(gx-.002);else if(gx<-.03&&gz<.07&&gz>-.15&&gz>gx)it.z-=Math.sign(dz)*(gz-.002)}}
 let arr=null;
 const control={get activo(){return activo},
  baja(e){if(!activo)return false;apunta(e.clientX,e.clientY);const h=ray.intersectObjects([...raiz.children.flatMap(g=>g.children.filter(m=>!m.userData.sombra)),...visibles()],false)[0],it=h?.object.userData.it;arr={x:e.clientX,y:e.clientY,it:null};if(!it){arr.fondo=1;return false}
   elige(it);const q=new THREE.Vector3();pl.constant=-(it.y||0);ray.ray.intersectPlane(pl,q);arr={it,dx:it.x-q.x,dz:it.z-q.z,movio:false,x:e.clientX,y:e.clientY};return true},
  mueve(e){if(!arr?.it)return false;const it=arr.it;if(!arr.movio){if(Math.hypot(e.clientX-arr.x,e.clientY-arr.y)<5)return true;marca();arr.movio=true}apunta(e.clientX,e.clientY);
   if(CAT[it.t].pared)enPared(it);else{const q=new THREE.Vector3();pl.constant=-(it.y||0);if(ray.ray.intersectPlane(pl,q)&&q.distanceTo(cam.position)<18){const x=q.x+arr.dx,z=q.z+arr.dz;if(dentro(x,z)){it.x=x;it.z=z;if(!CAT[it.t].plano)iman(it)}}}
   coloca(it);estadoSel();pide();return true},
  sube(e){const a=arr;arr=null;if(a?.it){if(a.movio)guarda();return true}if(activo&&a?.fondo&&e&&Math.hypot(e.clientX-a.x,e.clientY-a.y)<5)elige(null);return false},
  luz(m){uS.value=sonda[m];const n=m==='noche';for(const[k,x]of cacheM)if(k.includes('"em"'))x.emissiveIntensity=n?1.1:.35},
  env(t){for(const x of cacheM.values()){x.envMap=t;x.envMapIntensity=x.roughness>.7?.35:.9;x.needsUpdate=true}envA=t},
  oculta(v){raiz.visible=v;if(!v)marco.visible=false;else if(sel)estadoSel()},
  items:()=>copia(),agrega,avisos:()=>items.map(i=>[i.t,avisos(i)]),mover:(i,x,z,r)=>{Object.assign(items[i],{x,z,r:r??items[i].r});coloca(items[i]);estadoSel();pide()},carga};
 let envA=null;const mat0=material;material=function(n,o){const m=mat0(n,o);if(envA&&!m.envMap){m.envMap=envA;m.envMapIntensity=m.roughness>.7?.35:.9}return m};
 function abre(v){activo=v;document.body.classList.toggle('amoblando',v);$('#amoblar').setAttribute('aria-pressed',v);if(!v)elige(null);estadoSel();window.dispatchEvent(new Event('resize'))}
 $('#amoblar').onclick=()=>abre(!activo);$('#cerrar').onclick=()=>abre(false);$('#volver').onclick=()=>elige(null);
 ['ancho','fondo','alto'].forEach((k,i)=>$('#f-'+k).onchange=e=>{if(!sel)return;const v=Math.min(300,Math.max(k==='fondo'?3:15,parseFloat(String(e.target.value).replace(',','.'))||0))/100;marca();sel.m[i]=v;if(CAT[sel.t].redonda&&i===0)sel.m[1]=v;refresca(sel);elige(sel);guarda()});
 const gira=g=>{if(!sel)return;marca();sel.r=(sel.r+g+360)%360;coloca(sel);estadoSel();guarda();pide()};$('#g90').onclick=()=>gira(90);$('#g15').onclick=()=>gira(15);
 const quita=()=>{if(!sel)return;marca();raiz.remove(sel.o);items=items.filter(i=>i!==sel);elige(null);guarda()};$('#f-quitar').onclick=quita;
 $('#f-duplicar').onclick=()=>{if(!sel)return;marca();const n={...sel,m:[...sel.m],o:null,id:sig++};for(const[x,z]of[[1,0],[-1,0],[0,1],[0,-1]]){const c=Math.cos(sel.r*Math.PI/180),s=Math.sin(sel.r*Math.PI/180),a=x*(sel.m[0]+.03),b=z*(sel.m[1]+.03);n.x=sel.x+a*c+b*s;n.z=sel.z-a*s+b*c;if(!avisos(n).length)break}items.push(n);refresca(n);elige(n);guarda()};
 const deshace=()=>{if(!hist.length)return;const l=JSON.parse(hist.pop());carga(l);guarda();$('#deshacer').disabled=!hist.length;estadoSel()};$('#deshacer').onclick=deshace;
 $('#vaciar').onclick=()=>{if(items.length)propone('vacio')};
 const codifica=()=>items.map(i=>[i.t,...i.m.map(v=>Math.round(v*1000)),i.c,Math.round(i.x*1000),Math.round(i.z*1000),Math.round((i.y||0)*1000),Math.round(i.r)].join('.')).join('_');
 const descifra=s=>s.split('_').filter(Boolean).map(q=>{const a=q.split('.'),n=j=>Number(a[j]);return{t:a[0],m:[n(1)/1000,n(2)/1000,n(3)/1000],c:a[4],x:n(5)/1000,z:n(6)/1000,y:n(7)/1000,r:n(8)}}).filter(i=>CAT[i.t]&&C[i.c]&&[...i.m,i.x,i.z,i.y,i.r].every(Number.isFinite)&&i.m.every(v=>v>0&&v<=3));
 $('#compartir').onclick=async()=>{const u=(location.protocol==='file:'?D.enlace:location.href.split('#')[0])+(PROPUESTAS[menu.value]?'#m='+menu.value:'#d='+codifica()),b=$('#compartir');try{if(navigator.share&&matchMedia('(pointer:coarse)').matches){await navigator.share({title:'Nuestro apartamento',url:u});return}await navigator.clipboard.writeText(u);b.textContent='Enlace copiado'}catch(e){if(e.name==='AbortError')return;prompt('Copia este enlace:',u)}setTimeout(()=>b.textContent='Compartir',2200)};
 addEventListener('keydown',e=>{if(!activo||/INPUT/.test(e.target.tagName))return;if((e.key==='Delete'||e.key==='Backspace')&&sel){e.preventDefault();quita()}else if(e.key.toLowerCase()==='r'&&sel)gira(90);else if(e.key==='Escape')elige(null);else if(e.key.toLowerCase()==='z'&&(e.ctrlKey||e.metaKey)){e.preventDefault();deshace()}});
 control.inicia=()=>{const d=new URLSearchParams(location.hash.slice(1)).get('d'),pm=new URLSearchParams(location.hash.slice(1)).get('m');let l=null,v='mio';const lee=k=>{try{return JSON.parse(toma(k)||'null')}catch{return null}};mio=lee('apto-mio');if(d){l=descifra(d);if(l.length)mio=l}else{l=lee('apto-diseno');v=toma('apto-modelo')||(l?.length?'mio':'vacio');if(v==='mio'&&!mio)mio=l||[];if(PROPUESTAS[v]?.noche){$('[data-modo=noche]').click();deNoche=true}}if(l?.length)carga(l);if(d&&!l.length)v='vacio';elegido(v);if(PROPUESTAS[pm])propone(pm);if(d||pm)addEventListener('hashchange',()=>location.reload());estadoSel()};
 control.codifica=codifica;control.descifra=descifra;control.abre=abre;return control}
