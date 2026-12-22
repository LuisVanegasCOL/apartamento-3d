"""Junta el modelo, los acabados y la luz calculada en un solo archivo: index.html"""
import json,base64,io
import numpy as np
from PIL import Image
import generar_modelo as G
L=json.load(open(G.OUT/'_luz.json')); dia,lamp=(np.load(G.OUT/f'_luz_{k}.npy') for k in ('dia','lamp'))
MEZCLA={'dia':dia*2.7+lamp*58,'noche':lamp*115}
def blancos(im,f=.8,gan=False):   # balance de blancos, como hace la camara
    m=np.median(im[im.sum(2)>.05],0); return (m.mean()/m)**f
SO={k:np.load(G.OUT/f'_sonda_{k}.npy') for k in ('dia','lamp')}; SO={'dia':SO['dia']*2.7+SO['lamp']*58,'noche':SO['lamp']*115}
GAN={k:blancos(v,gan=True) for k,v in MEZCLA.items()}; MEZCLA={k:v*GAN[k] for k,v in MEZCLA.items()}
ALTO=('techo','viga','cajon_extractor','panel_sala','panel_habitacion','luz_','blackout','ducto','dintel','muro_alto')
def zona(p):
    x,_,z=p.reshape(-1,3).mean(0); px=494.8-x/G.S; py=z/G.S+188.4
    return 'bano' if px>407 and py>335 and not (py>444 and px<429.2) and py<476 else 'habitacion' if px<272 and py>303 else 'sala'
g={}
for k,(n,m,p,nn,uv) in enumerate(G.P):
    x,y,a,b=L['uv'][k]; q=p.shape; i,j=np.meshgrid(np.linspace(0,a-1,q[0]),np.linspace(0,b-1,q[1]),indexing='ij')
    if a>=b: i,j=j,i
    l=np.stack([(x+j+.5)/L['W'],(y+i+.5)/L['H']],-1); t=G.triangulos(p,nn)
    if len(t): g.setdefault((m,zona(p),n.startswith(ALTO)),[]).append((p,nn,uv,l,t))
b=bytearray(); gr=[]
def pon(a): o=len(b); b.extend(a.tobytes()); return o
for (m,z,alto),v in g.items():
    F,o=[],0
    for e in v: F.append(e[4]+o); o+=e[0].shape[0]*e[0].shape[1]
    c=[np.concatenate([e[i].reshape(-1,d) for e in v]).astype('<f4') for i,d in ((0,3),(1,3),(2,2),(3,2))]; F=np.concatenate(F).astype('<u4')
    gr.append(dict(m=m,z=z,alto=alto,nv=o,ni=F.size,p=pon(c[0]),n=pon(c[1]),u=pon(c[2]),l=pon(c[3]),i=pon(F)))
def uri(f,t): return f'data:image/{t};base64,'+base64.b64encode(f).decode()
luz={}
for k,im in MEZCLA.items():
    mx=float(np.percentile(im,99.7)); s=np.clip(im/mx,0,1); s=np.where(s<=.0031308,s*12.92,1.055*s**(1/2.4)-.055)*255+np.random.default_rng(0).random(s.shape)
    f=io.BytesIO(); Image.fromarray(np.clip(s,0,255).astype('u1')).save(f,'PNG'); luz[k]=dict(max=mx,img=uri(f.getvalue(),'png'))
tex={m[3]:uri((G.TEX/m[3]).read_bytes(),'jpeg') for m in G.M.values() if m[3]}; tex.update({k:uri((G.TEX/f'{k}.jpg').read_bytes(),'jpeg') for k in ('edificio','pared_vecina')})
r=lambda x1,y1,x2,y2:[(494.8-x2)*G.S,(y1-188.4)*G.S,(494.8-x1)*G.S,(y2-188.4)*G.S]
libre=[r(206.4,201.2,485.2,330.6),r(278.5,297.8,406.6,521.8),r(382.8,472.3,430.4,521.8),r(104.6,307.4,265.6,483.2),r(260,307.4,285,355.6),r(400,366,420,407.8),r(414.4,340.3,485.2,462.7)]
cajas={}
for n,m,p,_,_ in G.P: cajas.setdefault(n,[]).append(p.reshape(-1,3))
choca=[]
for n,v in cajas.items():
    v=np.concatenate(v); lo,hi=v.min(0),v.max(0)
    if n.startswith(('muro','cuerpo','meson','altos','panel_nevera','lavadero_','sanitario','lavamanos_borde','closet_','calentador')) and lo[1]<1.4 and hi[1]>.35 and not n.startswith('meson_'): choca.append([round(float(q),3) for q in (lo[0],lo[2],hi[0],hi[2])])
NOM=(('muro','la pared'),('dintel','la pared'),('viga','una viga'),('closet_','el clóset'),('cuerpo','el mueble de cocina'),('altos_nevera','los muebles sobre la nevera'),('altos','los muebles altos'),('panel_nevera','el panel de la nevera'),('meson','el mesón'),('cajon_ext','el cajón de la estufa'),('lavadero_','el lavadero'),('calentador','el calentador'),('sanitario','el sanitario'),('lavamanos','el lavamanos'),('vidrio_ducha','la ducha'),('peninsula','el mueble de cocina'),('puerta_cocina','el mueble de cocina'),('cajon_cocina','el mueble de cocina'),('liston_','los listones'),('puerta_entrada','la puerta de entrada'),('marco_habitacion','el marco de la puerta'),('marco_bano','el marco de la puerta'))
obst=[]
for n,v in cajas.items():
    q=next((b for a,b in NOM if n.startswith(a)),None)
    if not q: continue
    v=np.concatenate(v); lo,hi=v.min(0),v.max(0); obst.append(dict(n=q,q=[round(float(z),3) for z in (lo[0],lo[2],hi[0],hi[2],lo[1],hi[1])]))
paso=[dict(n=n,q=[*map(lambda z:round(z,3),r(*c)),0,2]) for n,c in (('Estorba la puerta de la habitación',(219,307.4,265.6,355.6)),('Tapa el paso a la habitación',(265.6,310,300,355.6)),('Estorba la puerta del baño',(414.4,372,452,406)),('Tapa el paso al baño',(378,366,414.4,407.8)),('Estorba la puerta de entrada',(326,466,381,521.8)),('Tapa el clóset',(163.8,452,246.2,483.2)),('Tapa la estufa o el lavaplatos',(317.5,404.5,352,478)))]
SD=dict(n=[22,4,19],o=[.05,.12,.05],p=[.285,.62,.285])   # igual que SONDA en calcular_luz.py
SD['d']={k:base64.b64encode((v*GAN[k]).astype('<f4').tobytes()).decode() for k,v in SO.items()}
D=dict(techo=G.TECHO,obst=obst,paso=paso,sonda=SD,enlace='https://luisvanegascol.github.io/apartamento-3d/',S=G.S,bin=base64.b64encode(b).decode(),grupos=gr,mat={k:dict(c=v[0],r=v[1],me=v[2],t=v[3]) for k,v in G.M.items()},tex=tex,luz=luz,libre=libre,choca=choca)
V=G.OUT/'visor'; h=(V/'plantilla.html').read_text(encoding='utf-8'); js=(V/'visor.min.js').read_text(encoding='utf-8').replace('</script','<\\/script')
h=h.replace('/*DATOS*/',json.dumps(D)).replace('/*VISOR*/',js); o=G.OUT.parent/'index.html'; o.write_text(h,encoding='utf-8'); print('index.html',round(o.stat().st_size/1e6,1),'MB; grupos',len(gr),{k:round(v['max'],2) for k,v in luz.items()})
