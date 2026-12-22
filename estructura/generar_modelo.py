"""Modelo 3D del apartamento vacio, tal como se ve en los videos. Metros, Y arriba, piso en Y=0.
La planta usa las coordenadas del plano, en espejo. Al medir en sitio, cambia las ALTURAS y vuelve a ejecutar
generar_modelo.py, calcular_luz.py y generar_recorrido.py, en ese orden."""
from pathlib import Path
import numpy as np
OUT=Path(__file__).parent; TEX=OUT.parent/'texturas'
S,X0,Y0=0.015389,494.8,188.4
# ---- ALTURAS (m) calculadas con los videos (calcular_alturas.py), +-5 a 8 cm: confirmar en sitio ----
TECHO=2.20; VIGA=2.05; PUERTA=2.05; PUERTA_ENTRADA=2.03; CLOSET=2.10
VENT=(.93,2.16); VENT_DUCHA=(1.40,2.05)
MESON=0.85; ALTOS=1.43; ENCHAPE_ROPAS=1.50; ZOCALO=.08
# ---------------------------------------------------
# material: color, rugosidad, metal, textura, (ancho, alto) de la textura en metros
M=dict(
 muro=((238,238,236),.9,0,None,None), techo=((244,243,240),.95,0,None,None),
 piso=((212,202,186),.12,0,'piso.jpg',(.6,.6)), zocalo=((174,163,147),.35,0,None,None),
 madera_oscura=((143,127,112),.55,0,'madera_oscura.jpg',(.9,1.8)), madera_clara=((184,157,130),.5,0,'madera_clara.jpg',(.9,1.8)),
 meson=((27,29,32),.12,0,'meson.jpg',(1.3,1.3)), salpicadero=((152,151,148),.18,0,'salpicadero.jpg',(.6,.6)),
 ducha=((213,195,170),.25,0,'ducha.jpg',(.6,.6)), franja=((138,130,121),.6,0,'franja_ducha.jpg',(.6,.6)),
 blanco_brillo=((240,242,243),.12,0,None,None), blanco=((240,240,238),.4,0,None,None), loza=((246,246,244),.08,0,None,None),
 enchape=((228,229,229),.15,0,None,None), aluminio=((178,181,183),.35,.8,None,None), cromo=((205,207,210),.12,1,None,None),
 acero=((186,184,180),.28,1,None,None), galvanizado=((170,173,175),.42,.9,None,None), negro=((24,24,26),.45,0,None,None),
 oro=((196,158,84),.25,1,None,None), liston=((184,134,86),.55,0,None,None), blackout=((205,184,153),.85,0,None,None),
 amarillo=((224,184,32),.5,0,None,None), rojo=((186,30,36),.4,0,None,None), oscuro=((58,68,82),.15,0,None,None),
 hueco=((120,108,94),.9,0,None,None), vidrio=((205,225,228),.03,0,None,None), vidrio_mate=((190,200,200),.4,0,None,None),
 espejo=((225,232,232),.02,1,None,None), luz=((255,255,255),.5,0,None,None))
P=[]      # parches: (pieza, material, posiciones[nu,nv,3], normales, uv)
LUCES=[]  # (tipo, centro, eje_u, eje_v, normal, potencia)
def W(x,y,z): return np.array([(X0-x)*S,z,(y-Y0)*S],float)
def parche(n,pos,m,uv,nor):
    pos=np.asarray(pos,float); nor=np.asarray(nor,float); nor=nor/np.maximum(np.linalg.norm(nor,axis=-1,keepdims=True),1e-9)
    P.append((n,m,pos,nor,np.asarray(uv,float)))
def giro(p,g):
    """gira alrededor de un punto del plano; g=(x,y,grados)"""
    c=W(g[0],g[1],0); a=np.radians(g[2]); q=p-c; r=q.copy()
    r[...,0]=q[...,0]*np.cos(a)-q[...,2]*np.sin(a); r[...,2]=q[...,0]*np.sin(a)+q[...,2]*np.cos(a); return r+c
def cajam(n,lo,hi,m,g=None,horiz=False):
    lo,hi=np.array(lo,float),np.array(hi,float); assert (hi>lo).all(),n
    tw,th=M[m][4] or (1,1); off=(0,0)
    if m.startswith('madera'): k=sum(map(ord,n))*7919; off=((k%101)/101,(k%67)/67)
    for eje in range(3):
        for s in (0,1):
            u,v=[(2,1),(0,2),(0,1)][eje]; q=np.zeros((2,2,3)); q[...,eje]=(lo,hi)[s][eje]
            q[0,:,u]=lo[u];q[1,:,u]=hi[u];q[:,0,v]=lo[v];q[:,1,v]=hi[v]
            nn=np.zeros((2,2,3)); nn[...,eje]=2*s-1
            uv=np.stack([q[...,u],q[...,v]],-1)
            if horiz: uv=uv[...,::-1]
            uv=uv/[tw,th]+off
            if g: q=giro(q,g); z=W(g[0],g[1],0); nn=giro(nn+z,g)-z
            parche(n,q,m,uv,nn)
def box(n,a,b,c,d,z0,z1,m,g=None,horiz=False):
    """a,b,c,d = x1,y1,x2,y2 en puntos del PDF; z = alturas en metros"""
    cajam(n,[(X0-c)*S,z0,(b-Y0)*S],[(X0-a)*S,z1,(d-Y0)*S],m,g,horiz)
def normales(p,cerrado):
    q=np.concatenate([p[-2:-1],p,p[1:2]]) if cerrado else p
    du=np.gradient(q,axis=0)[1:-1] if cerrado else np.gradient(q,axis=0)
    return np.cross(du,np.gradient(p,axis=1))
def loft(n,anillos,m,dentro=False,filo=False,tapa=None):
    """anillos: lista de contornos cerrados [k,3] (primer punto = ultimo)"""
    a=np.stack(anillos,1)
    for i in (range(a.shape[1]-1) if filo else [None]):
        p=a if i is None else a[:,i:i+2]; nn=normales(p,True); f=p-p.mean((0,1))
        ref=f.copy(); ref[...,1]*=.3
        if (nn*ref).sum()<0: nn=-nn
        if dentro: nn=-nn
        parche(n,p,m,np.zeros(p.shape[:2]+(2,)),nn)
    if tapa is not None:
        for j,s in tapa: r=a[:,j]; c=np.broadcast_to(r[:-1].mean(0),r.shape); parche(n,np.stack([c,r],1),m,np.zeros((len(r),2,2)),np.broadcast_to([0,s,0],(len(r),2,3)))
def aro(cx,cy,z,rx,ry,k=25,e=2.0,corte=None):
    """ovalo (e=2) o rectangulo redondeado (e>2); radios en metros"""
    t=np.linspace(0,2*np.pi,k)+np.pi/4; c,s=np.cos(t),np.sin(t); r=(abs(c)**e+abs(s)**e)**(-1/e)
    if e>50: r=1/np.maximum(abs(c),abs(s))
    x,y=c*r*rx,s*r*ry; o=W(cx,cy,z); return np.stack([o[0]+x,np.full(k,o[1]),o[2]+y],-1)
def tubo(n,pts,r,m,k=9,extremos=True):
    p=np.array(pts,float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
    b=np.cross(t[0],[0.31,.9,.2]); an=[]
    for i in range(len(p)):
        b=b-t[i]*(b@t[i]); b/=np.linalg.norm(b); c=np.cross(t[i],b); th=np.linspace(0,2*np.pi,k)[:,None]; an.append((np.cos(th)*b+np.sin(th)*c))
    a=np.stack(an,1); parche(n,p[None]+a*r,m,np.zeros(a.shape[:2]+(2,)),a)
    if extremos:
        for j,s in ((0,-1),(-1,1)): q=np.stack([np.broadcast_to(p[j],(k,3)),p[j]+a[:,j]*r],1); parche(n,q,m,np.zeros((k,2,2)),np.broadcast_to(t[j]*s,(k,2,3)))
def curva(pts,k=14):
    """curva suave (Catmull-Rom) por los puntos dados"""
    p=np.array(pts,float); p=np.concatenate([[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]]); o=[]
    for i in range(1,len(p)-2):
        for t in np.linspace(0,1,k,endpoint=False): o.append(.5*(2*p[i]+(p[i+1]-p[i-1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t+(3*p[i]-p[i-1]-3*p[i+1]+p[i+2])*t**3))
    return np.array(o+[p[-2]])
def cil(n,c,d,L,r,m,k=17): c=np.array(c,float); d=np.array(d,float); tubo(n,[c,c+d*L],r,m,k)
def pared(n,x,y,z,cara,w,h,m,t=.008):
    """placa pegada a un muro. cara: x+ x- z+ z- (hacia donde mira, en metros reales)"""
    c=W(x,y,z); s=1 if cara[1]=='+' else -1; e=0 if cara[0]=='x' else 2; o=2-e
    lo,hi=c.copy(),c.copy(); lo[1]-=h/2;hi[1]+=h/2;lo[o]-=w/2;hi[o]+=w/2; lo[e],hi[e]=sorted((c[e],c[e]+s*t)); cajam(n,lo,hi,m)
def toma(n,x,y,z,cara):
    pared(n,x,y,z,cara,.115,.075,'blanco',.009); e=0 if cara[0]=='x' else 2; s=1 if cara[1]=='+' else -1
    for d in (-.026,.026):
        for q in (-.006,.006):
            c=W(x,y,z); c[2-e]+=d+q; c[e]+=s*.009; lo=c-[.0012,.006,.0012]; hi=c+[.0012,.006,.0012]; cajam(n+'_ranura',lo,hi,'negro')
def interruptor(n,x,y,z,cara): pared(n,x,y,z,cara,.075,.115,'blanco',.009); pared(n+'_tecla',x,y,z,cara,.026,.045,'blanco',.014)
def ventana(n,a,b,c,d,h,hojas=2,rej=False):
    box(f'muro_bajo_{n}',a,b,c,d,0,h[0],'muro');box(f'muro_alto_{n}',a,b,c,d,h[1],TECHO,'muro')
    y=b+(d-b)*.42;t=1.6;w=2.0;m='aluminio'
    box(f'marco_{n}_inf',a,y-t,c,y+t,h[0],h[0]+.035,m);box(f'marco_{n}_sup',a,y-t,c,y+t,h[1]-.035,h[1],m)
    for i,x in enumerate((a,c-w)): box(f'marco_{n}_l{i}',x,y-t,x+w,y+t,h[0]+.035,h[1]-.035,m)
    g=c-w
    if rej:
        g=c-(c-a)*.17; box(f'marco_{n}_rej',g-w,y-t,g,y+t,h[0]+.035,h[1]-.035,m); k=int((h[1]-h[0]-.07)/.045)
        for i in range(k):
            z=h[0]+.037+i*.045; lo,hi=W(c-w,y-1,z),W(g,y+.6,z+.04)
            q=np.array([[[lo[0],z,lo[2]],[lo[0],z+.043,hi[2]]],[[hi[0],z,lo[2]],[hi[0],z+.043,hi[2]]]]); q[:,0,2],q[:,1,2]=hi[2],lo[2]
            parche(f'rejilla_{n}',q,m,np.zeros((2,2,2)),np.broadcast_to([0,.5,1],(2,2,3))); parche(f'rejilla_{n}',q-[0,.002,.002],m,np.zeros((2,2,2)),np.broadcast_to([0,-.5,-1],(2,2,3)))
        g-=w
    x0=a+w; med=(x0+g)/2
    for i,(p,q,dy) in enumerate(((x0,med+1,-.7),(med-1,g,.7))):
        for x in (p,q-1.6): box(f'hoja_{n}_{i}',x,y+dy-.6,x+1.6,y+dy+.6,h[0]+.035,h[1]-.035,m)
        for z in (h[0]+.035,h[1]-.065): box(f'hoja_{n}_{i}',p+1.6,y+dy-.6,q-1.6,y+dy+.6,z,z+.03,m)
        box(f'vidrio_{n}_{i}',p+1.6,y+dy-.1,q-1.6,y+dy+.1,h[0]+.065,h[1]-.065,'vidrio')
    box(f'seguro_{n}',med-.5,y+1.3,med+.5,y+1.9,(h[0]+h[1])/2-.03,(h[0]+h[1])/2+.03,'negro')
    LUCES.append(('ventana',W((a+c)/2,b,(h[0]+h[1])/2),[(c-a)*S/2,0,0],[0,(h[1]-h[0])/2,0],[0,0,1],1.0))
def blackout(n,a,c,y,z,baja=.24):
    """persiana recogida arriba, como en el video final"""
    box(f'blackout_{n}_tela',a,y+1.5,c,y+1.7,z-baja,z-.02,'blackout');box(f'blackout_{n}_base',a,y+1.2,c,y+2,z-baja-.022,z-baja,'blackout')
    tubo(f'blackout_{n}_rollo',[W(a,y+2.3,z-.035),W(c,y+2.3,z-.035)],.026,'blackout',15)
    for x in (a-.6,c): box(f'blackout_{n}_soporte',x,y,x+.6,y+4.2,z-.07,z,'blanco')
    tubo(f'blackout_{n}_cadena',[W(a-.3,y+3.6,z-.05),W(a-.3,y+3.6,z-1.45)],.0022,'blanco',5)
def panel_led(n,x,y,w,z=TECHO):
    c=W(x,y,z); cajam(n,c-[w/2,.035,w/2],c+[w/2,0,w/2],'blanco'); q=w/2-.018
    parche(n+'_luz',[[c+[-q,-.036,-q],c+[-q,-.036,q]],[c+[q,-.036,-q],c+[q,-.036,q]]],'luz',np.zeros((2,2,2)),np.broadcast_to([0,-1,0],(2,2,3)))
    LUCES.append(('lampara',c-[0,.04,0],[q,0,0],[0,0,q],[0,-1,0],1.0))
def ojo(n,x,y,z,r=.055,p=1.0):
    c=W(x,y,z); tubo(n,[c,c-[0,.006,0]],r+.014,'blanco',25)
    t=np.linspace(0,2*np.pi,25); a=c-[0,.0075,0]+np.stack([np.cos(t),0*t,np.sin(t)],-1)*r
    parche(n+'_luz',np.stack([np.broadcast_to(c-[0,.0075,0],a.shape),a],1),'luz',np.zeros((25,2,2)),np.broadcast_to([0,-1,0],(25,2,3)))
    LUCES.append(('lampara',c-[0,.012,0],[r*.88,0,0],[0,0,r*.88],[0,-1,0],p))
def manija(n,c,sale,lado,m='cromo'):
    """roseta y palanca; sale = direccion hacia fuera de la hoja; lado = direccion de la palanca"""
    c,s,l=np.array(c,float),np.array(sale,float),np.array(lado,float); cil(n,c,s,.012,.027,m); cil(n,c+s*.012,s,.035,.010,m,11)
    tubo(n,curva([c+s*.045,c+s*.052+l*.03,c+s*.05+l*.12],5),.008,m)

# ============ OBRA ============
for i,w in enumerate([(198.6,188.4,274.7,201.2),(335.8,188.4,362.9,201.2),(476.5,188.4,485.2,201.2),(485.2,188.4,494.8,475.5),
 (198.6,201.2,206.4,297.8),(198.6,297.8,278.5,307.4),(95,297.8,124.6,307.4),(95,307.4,104.6,491),(104.6,483.2,156.1,491),
 (156.1,483.2,163.8,529.5),(163.8,516.7,265.6,529.5),(265.6,355.6,278.5,529.5),(278.5,521.8,324.8,529.5),(382.8,521.8,430.4,529.5),
 (406.6,330.6,485.2,340.3),(406.6,340.3,414.4,366),(246.2,483.2,265.6,516.7),
 (400.2,407.8,429.1,438.2),(382.8,438.2,429.1,444.6),(422.8,444.6,429.1,462.7),(422.8,462.7,440,472.3),(430.4,472.3,440,529.5),(469.1,462.7,485.2,475.5)]):
    box(f'muro_{i:02d}',*w,0,TECHO,'muro')
# muro de la ventana grande, con el hueco cuadrado de ventilacion
box('muro_hueco_lado',465.8,188.4,467,201.2,0,TECHO,'muro');box('muro_hueco_bajo',467,188.4,476.5,201.2,0,.20,'muro')
box('muro_hueco_alto',467,188.4,476.5,201.2,.37,TECHO,'muro');box('hueco_fondo',467,188.4,476.5,193,.20,.37,'hueco')
box('dintel_entrada',324.8,521.8,382.8,529.5,PUERTA_ENTRADA,TECHO,'muro')
box('dintel_habitacion',265.6,307.4,278.5,355.6,PUERTA,TECHO,'muro')
box('dintel_bano',406.6,366,414.4,407.8,PUERTA,TECHO,'muro')
ventana('sala_grande',362.9,188.4,465.8,201.2,VENT,rej=True); ventana('sala_pequena',274.7,188.4,335.8,201.2,VENT)
ventana('habitacion',124.6,297.8,198.6,307.4,VENT)
for n,z0,z1,m in (('piso',-.10,0,'piso'),('techo',TECHO,TECHO+.10,'techo')):
    for i,r in enumerate([(198.6,188.4,494.8,297.8),(95,297.8,494.8,475.5),(95,475.5,440,491),(156.1,491,440,529.5)]): box(f'{n}_{i}',*r,z0,z1,m)
box('viga_sala_a',335.8,201.2,343.6,297.8,VIGA,TECHO,'muro');box('viga_sala_b',278.5,297.8,343.6,307.4,VIGA,TECHO,'muro')
box('viga_cocina',278.5,366,350,521.8,VIGA,TECHO,'muro');box('viga_ropas',413,454,422.8,462.7,1.95,TECHO,'muro');box('viga_ropas_b',413,472.3,430.4,521.8,1.95,TECHO,'muro');box('viga_ropas_c',413,462.7,422.8,472.3,1.95,TECHO,'muro')
# guardaescobas: (x1,y1,x2,y2) por dentro de cada muro
T=.65
for i,(a,b,c,d) in enumerate([(206.4,201.2,485.2,201.2+T),(485.2-T,201.2+T,485.2,330.6),(406.6,330.6-T,485.2-T,330.6),(406.6-T,330.6-T,406.6,363.4),
 (206.4,201.2+T,206.4+T,297.8),(206.4+T,297.8-T,278.5,297.8),(278.5,297.8,278.5+T,304.8),(278.5,358.2,278.5+T,366),
 (400.2-T,407.8,400.2,438.2),(400.2-T,407.8-T,406.6,407.8),(382.8-T,438.2-T,400.2-T,438.2),(382.8-T,438.2,382.8,444.6),(430.4-T,472.3,430.4,521.8),(385.4,521.8-T,430.4-T,521.8),(318.7,521.8-T,322.2,521.8),
 (104.6,307.4,263,307.4+T),(104.6,322.6,104.6+T,468.1),(104.6,483.2-T,161.2,483.2),(248.8,483.2-T,265.6,483.2),(265.6-T,358.2,265.6,483.2-T),
 (414.4,340.3,485.2,340.3+T),(485.2-T,340.3+T,485.2,406),(414.4,340.3+T,414.4+T,363.4)]):
    box(f'guardaescoba_{i:02d}',a,b,c,d,0,ZOCALO,'zocalo')
# ============ COCINA ============
box('base_a',278.5,400,310,478,0,.09,'zocalo');box('base_b',278.5,371,345,400,0,.09,'zocalo')
box('cuerpo_bajo',278.5,403,312.7,478,.09,MESON-.075,'blanco');box('cuerpo_peninsula',278.5,368.3,347.7,401.7,.09,MESON-.075,'blanco')
box('perfil_a',278.5,403,311.8,478,MESON-.075,MESON-.04,'aluminio');box('perfil_b',278.5,369.5,346.8,400.7,MESON-.075,MESON-.04,'aluminio')
def frentes(n,eje,fijo,cortes,z0,z1,m='madera_clara',g=.12):
    for i in range(len(cortes)-1):
        a,b=cortes[i]+g,cortes[i+1]-g
        if eje=='x': box(f'{n}_{i}',fijo[0],a,fijo[1],b,z0,z1,m)
        else: box(f'{n}_{i}',a,fijo[0],b,fijo[1],z0,z1,m)
F0,F1=.092,MESON-.078; z=(F0+F1)/2
frentes('cajon_cocina_bajo','x',(312.7,314),(403,432),F0,z-.002);frentes('cajon_cocina_alto','x',(312.7,314),(403,432),z+.002,F1)
frentes('puerta_cocina','x',(312.7,314),(432,455,478),F0,F1)
frentes('peninsula_sala','y',(367,368.3),(282,314.5,347.7),F0,F1);frentes('peninsula_cocina','y',(401.7,403),(314,331,347.7),F0,F1)
box('peninsula_costado',347.7,367,349,403,F0,F1,'madera_clara')
Lx,Ly,Rx,Ry=298.5,452.5,.165,.245   # lavaplatos bajo el meson
hx,hy=Rx/S+1.2,Ry/S+1.2
for i,r in enumerate([(278.5,366,315.5,Ly-hy),(278.5,Ly+hy,315.5,478),(278.5,Ly-hy,Lx-hx,Ly+hy),(Lx+hx,Ly-hy,315.5,Ly+hy),(315.5,366,350,404.5)]): box(f'meson_{i}',*r,MESON-.04,MESON,'meson')
k=49; q=aro(Lx,Ly,MESON,hx*S,hy*S,k,99); r=aro(Lx,Ly,MESON,Rx,Ry,k,5)
parche('meson_borde_lavaplatos',np.stack([r,q],1),'meson',np.stack([r,q],1)[...,[0,2]]/1.3,np.broadcast_to([0,1,0],(k,2,3)))
loft('meson_canto_lavaplatos',[r,aro(Lx,Ly,MESON-.04,Rx,Ry,k,5)],'meson',dentro=True)
loft('lavaplatos',[aro(Lx,Ly,MESON-.04,Rx+.004,Ry+.004,k,5),aro(Lx,Ly,MESON-.10,Rx,Ry,k,5),aro(Lx,Ly,MESON-.17,Rx*.96,Ry*.97,k,4.6),aro(Lx,Ly,MESON-.20,Rx*.85,Ry*.9,k,4),aro(Lx,Ly,MESON-.207,Rx*.6,Ry*.65,k,3)],'acero',dentro=True,tapa=[(-1,1)])
cil('desague',W(Lx,Ly+4,MESON-.207),[0,1,0],.004,.045,'cromo',21);cil('desague_centro',W(Lx,Ly+4,MESON-.203),[0,1,0],.002,.028,'negro',17)
box('salpicadero_negro',278.5,366,279.8,478,MESON,MESON+.10,'meson');box('salpicadero_negro_b',279.8,476.7,315.5,478,MESON,MESON+.10,'meson')
box('salpicadero',278.5,366,279.1,478,MESON+.10,ALTOS,'salpicadero')
g0=W(284.5,452.5,MESON); cil('grifo_base',g0,[0,1,0],.10,.020,'cromo'); cil('grifo_palanca',g0+[-.0,.055,0],[-.62,0,.78],.05,.013,'cromo',11)
tubo('grifo_cuello',curva([g0+[0,.10,0],g0+[0,.24,0],g0+[-.03,.345,0],g0+[-.085,.36,0],g0+[-.125,.30,0]],7),.011,'negro',11); cil('grifo_salida',g0+[-.125,.302,0],[-.17,-.985,0],.05,.0125,'cromo')
toma('toma_cocina',279.1,430,1.10,'x-')
# estufa de 4 puestos, perillas del lado de la pared
e0,e1=W(347,401,MESON),W(309.5,369,MESON); lo,hi=np.minimum(e0,e1),np.maximum(e0,e1); cajam('estufa',lo,hi+[0,.022,0],'loza')
w=(hi-lo)[0]-.085; dz=(hi-lo)[2]
for i in range(2):
    a=lo[0]+.012+i*w/2; b=a+w/2-.012; z0,z1=lo[2]+.03,hi[2]-.03; y=MESON+.058
    for x in (a,b-.007): cajam('parrilla',[x,y,z0],[x+.007,y+.008,z1],'negro')
    for zz in (z0,(z0+z1)/2-.0035,z1-.007): cajam('parrilla',[a,y,zz],[b,y+.008,zz+.007],'negro')
    for x in (a,b-.007):
        for zz in (z0,z1-.007): cajam('parrilla_pata',[x,MESON+.022,zz],[x+.007,y,zz+.007],'negro')
    for j in range(2):
        c=np.array([(a+b)/2,MESON+.022,z0+(z1-z0)*(.25+.5*j)]); R=.036 if (i+j)%2 else .044
        cil('quemador',c,[0,1,0],.012,R,'aluminio',21);cil('quemador_tapa',c+[0,.012,0],[0,1,0],.008,R*.8,'negro',21)
        for d in ((1,0),(-1,0),(0,1),(0,-1)):
            v=np.array([d[0],0,d[1]]); p,q=c+v*.022,c+v*((b-a)/2 if d[0] else (z1-z0)/4); p[1]=q[1]=y; cajam('parrilla',np.minimum(p,q)-[.003,0,.003],np.maximum(p,q)+[.003,.008,.003],'negro')
for j in range(4): cil('perilla',[hi[0]-.04,MESON+.022,lo[2]+dz*(.2+.2*j)],[0,1,0],.024,.017,'negro',15)
box('costado_altos',278.5,366,301.5,367.2,ALTOS,VIGA,'madera_clara');box('altos_cuerpo',278.5,367.2,300.2,478,ALTOS,VIGA,'blanco')
frentes('altos_puerta','x',(300.2,301.5),(367.2,389.4,411.5,433.7,455.8,478),ALTOS-.012,VIGA-.012,'blanco_brillo')
box('cajon_extractor',313.5,370.5,348.5,400.5,VIGA-.13,VIGA,'madera_clara',horiz=True);box('cajon_extractor_borde',312,369,350,402,VIGA-.15,VIGA-.13,'madera_clara',horiz=True)
box('panel_nevera',278.5,478,317.5,479.2,0,VIGA,'blanco_brillo');box('altos_nevera',278.5,479.2,316.2,521.8,1.67,VIGA,'blanco')
frentes('altos_nevera_puerta','x',(316.2,317.5),(479.2,500.5,521.8),1.665,VIGA-.012,'blanco_brillo'); toma('toma_nevera',278.5,508,1.15,'x-')
for i,y in enumerate((392,425,458)): ojo(f'luz_cocina_{i}',309,y,VIGA)
ojo('luz_entrada',362,490,TECHO)
# ============ ROPAS ============
h=ENCHAPE_ROPAS
box('enchape_ropas_a',383.5,444.6,422.8,445.1,0,h,'enchape');box('enchape_ropas_b',422.3,445.1,422.8,472.3,0,h,'enchape');box('enchape_ropas_c',422.8,472.3,430.4,472.8,0,h,'enchape')
a,b,c,d=386.6,445.1,422.3,473.5; z0,z1=.62,.88; w=1.6
box('lavadero_f',a,b,a+w,d,z0,z1,'loza');box('lavadero_i',a+w,b,c,b+w,z0,z1,'loza');box('lavadero_d',a+w,d-w,c,d,z0,z1,'loza');box('lavadero_t',c-w,b+w,c,d-w,z0,z1+.05,'loza')
box('lavadero_fondo',a+w,b+w,c-w,d-w,z0,z0+.02,'loza'); m=a+w+(c-a)*.55
q=np.array([[W(a+w,b+w,z1-.03),W(a+w,d-w,z1-.03)],[W(m,b+w,z0+.12),W(m,d-w,z0+.12)]]); parche('lavadero_rampa',q,'loza',np.zeros((2,2,2)),np.broadcast_to([.4,1,0],(2,2,3)))
q=np.array([[W(m,b+w,z0+.12),W(m,d-w,z0+.12)],[W(m,b+w,z0+.02),W(m,d-w,z0+.02)]]); parche('lavadero_escalon',q,'loza',np.zeros((2,2,2)),np.broadcast_to([-1,0,0],(2,2,3)))
for i in range(5):
    f=.12+.17*i; p=W(a+w,b+w+1.5,z1-.03)*(1-f)+W(m,b+w+1.5,z0+.12)*f; q=p.copy(); q[2]=W(0,d-w-1.5,0)[2]; tubo('lavadero_costilla',[p,q],.007,'loza',7)
g=W(422.3,460,1.08); cil('grifo_lavadero',g,[1,0,0],.07,.011,'cromo',11); tubo('grifo_lavadero',curva([g+[.07,0,0],g+[.10,-.005,0],g+[.105,-.05,0]],5),.010,'cromo'); cil('grifo_lavadero_llave',g+[.045,.01,0],[0,1,0],.035,.013,'cromo',11)
# calentador (foto): en el muro que separa del pasillo
hx0,hx1,yy=393.8,412.7,445.1; box('calentador',hx0,yy,hx1,yy+8.6,1.36,1.83,'blanco'); f=yy+8.6; cx=(hx0+hx1)/2
box('calentador_franja',cx-1.3,f,cx+1.3,f+.15,1.52,1.825,'negro');box('calentador_franja_b',cx-1.3,f,cx+1.3,f+.15,1.37,1.46,'negro')
for x,z in ((cx,1.49),(cx+3.8,1.44),(cx-3.8,1.44)): cil('calentador_perilla',W(x,f,z),[0,0,1],.022,.021,'cromo',19)
for zc in (1.45,1.74):
    for j in range(3): box('calentador_rejilla',hx0-.1,yy+2.2+j*1.9,hx0,yy+3+j*1.9,zc-.05,zc+.05,'negro')
box('calentador_etiqueta',hx0-.08,yy+2,hx0,yy+6.6,1.56,1.63,'amarillo')
tubo('ducto_calentador',curva([W(cx,yy+4.6,1.83),W(cx,yy+4.6,1.93),W(cx,yy+4.6,2.01),W(cx+3,yy+5.5,2.07),W(cx+10.4,yy+7.5,2.08)],7),.054,'galvanizado',21)
for x,x2,m1 in ((cx+4,cx+5,'galvanizado'),(cx,cx+1.5,'amarillo'),(cx-4,cx-3.5,'galvanizado')):
    tubo('manguera',curva([W(x,yy+4.5,1.36),W(x,yy+4.8,1.24),W(x2+(3 if m1=='amarillo' else 0),yy+4.4,1.12),W(x2,yy+2.6,1.03),W(x2,yy,1.0)],7),.009 if m1!='amarillo' else .011,m1)
cil('llave_gas',W(cx+1.5,yy+3.6,1.05),[0,0,1],.03,.014,'amarillo',11);cil('llave_agua',W(cx-3.5,yy+3.6,1.05),[0,0,1],.03,.014,'rojo',11)
toma('toma_lavadora',430.4,492,1.15,'x+')
for y,z in ((498,1.0),(502,.93)): cil('conexion_lavadora',W(430.4,y,z),[1,0,0],.035,.013,'cromo',13)
# tablero electrico e interruptores
pared('tablero',400.2,424,1.50,'x+',.25,.33,'blanco',.018);pared('tablero_tapa',400.2,424,1.52,'x+',.20,.15,'oscuro',.024);pared('tablero_aviso',400.2,418.5,1.375,'x+',.025,.022,'amarillo',.0195)
interruptor('interruptor_entrada',391,438.2,1.10,'z-');interruptor('interruptor_sala',413,330.6,1.10,'z-');interruptor('interruptor_sala_b',273,297.8,1.10,'z-');interruptor('interruptor_habitacion',212,307.4,1.10,'z+')
# ============ SALA ============
toma('toma_sala_a',485.2,226,.31,'x+');toma('toma_sala_b',345.5,201.2,.31,'z+');toma('toma_sala_c',354,201.2,.31,'z+');toma('toma_sala_d',462,330.6,.31,'z-');toma('toma_sala_e',453.5,330.6,.31,'z-')
panel_led('panel_sala',412,262,.30)
c=W(262,297.8,1.80); cajam('aplique_sala',c-[.11,.11,.035],c+[.11,.11,0],'blanco'); q=.095
parche('aplique_sala_luz',[[c+[-q,-q,-.036],c+[-q,q,-.036]],[c+[q,-q,-.036],c+[q,q,-.036]]],'luz',np.zeros((2,2,2)),np.broadcast_to([0,0,-1],(2,2,3)))
LUCES.append(('lampara',c-[0,0,.04],[q,0,0],[0,q,0],[0,0,-1],.5))
blackout('sala_grande',361,467,201.2,TECHO-.005);blackout('sala_pequena',273,335.2,201.2,TECHO-.005);blackout('habitacion',123,200,307.4,TECHO-.005)
# ============ HABITACION ============
for k,(y0,n) in enumerate(((307.6,7),(468.2,7))):
    box(f'listones_fondo_{k}',104.6,y0,105,y0+n*2.14,0,TECHO-.005,'liston')
    for i in range(n): box(f'liston_{k}_{i}',105,y0+.3+i*2.14,106.6,y0+1.75+i*2.14,0,TECHO-.005,'liston')
toma('toma_habitacion_a',104.6,447,.31,'x-');toma('toma_habitacion_b',265.6,420,.31,'x+')
box('closet_marco_i',161.2,482.4,163.8,483.2,0,CLOSET+.04,'madera_oscura');box('closet_marco_d',246.2,482.4,248.8,483.2,0,CLOSET+.04,'madera_oscura')
box('closet_a',163.8,484.0,206,485.2,0.012,CLOSET,'madera_oscura');box('closet_b',204,485.7,246.2,486.9,0.012,CLOSET,'madera_oscura')
box('closet_dintel',163.8,483.2,246.2,489,CLOSET+.04,TECHO,'muro');box('closet_cabezal',161.2,482.2,248.8,483.2,CLOSET+.04,TECHO-.005,'madera_oscura');box('closet_riel',163.8,483.2,246.2,488,CLOSET,CLOSET+.04,'aluminio');box('closet_riel_piso',163.8,483.4,246.2,487.4,0,.01,'aluminio')
box('closet_tirador_a',165.2,483.75,166.2,484,.95,1.15,'cromo');box('closet_tirador_b',243.8,485.45,244.8,485.7,.95,1.15,'cromo')
panel_led('panel_habitacion',185,395,.30)
# ============ PUERTAS ============
def marco(n,eje,a,b,c,d,h):
    """jambas y cabezal de madera a los dos lados del vano"""
    m='madera_oscura'; e=2.6; s=.7
    if eje=='x':  # muro con caras en x=a y x=c, vano entre y=b y y=d
        box(n+'_1',a-s,b-e,c+s,b+.01,0,h+.04,m);box(n+'_2',a-s,d-.01,c+s,d+e,0,h+.04,m);box(n+'_3',a-s,b+.01,c+s,d-.01,h-.02,h+.04,m)
marco('marco_habitacion','x',265.6,307.4+2.6,278.5,355.6,PUERTA);marco('marco_bano','x',406.6,366,414.4,407.8-2.6,PUERTA)
g=(265.0,310.4,-24); box('puerta_habitacion',220,310.4,265.0,312.9,0.01,PUERTA-.03,'madera_oscura',g)
def gp(x,y,z,g): return giro(W(x,y,z),g)
def gd(v,g): o=W(g[0],g[1],0); return giro(np.array(v,float)+o,g)-o
for y,s in ((310.4,-1),(312.9,1)): manija('manija_habitacion',gp(224,y,1.0,g),gd([0,0,s],g),gd([-1,0,0],g))
g=(415.0,404.6,8); box('puerta_bano',415.0,402.1,452,404.6,0.01,PUERTA-.03,'madera_oscura',g)
for y,s in ((402.1,-1),(404.6,1)): manija('manija_bano',gp(448.5,y,1.0,g),gd([0,0,s],g),gd([1,0,0],g))
box('puerta_entrada',326.4,524,381.2,526.6,0.008,PUERTA_ENTRADA-.025,'blanco')
box('marco_entrada_1',322.2,521.0,326.4,527,0,PUERTA_ENTRADA+.04,'blanco');box('marco_entrada_2',381.2,521.0,385.4,527,0,PUERTA_ENTRADA+.04,'blanco');box('marco_entrada_3',326.4,521.0,381.2,527,PUERTA_ENTRADA-.025,PUERTA_ENTRADA+.04,'blanco')
for a,b,c,d in ((334,335,.18,1.85),(372.6,373.6,.18,1.85),(335,372.6,.18,.195),(335,372.6,1.835,1.85)): box('puerta_entrada_moldura',a,523.5,b,524,c,d,'blanco')
cil('cerrojo',W(330.5,524,1.32),[0,0,-1],.02,.030,'oro',21); box('chapa',328.6,523.4,332.4,524,.98,1.05,'oro'); manija('manija_entrada',W(330.5,523.5,1.015),[0,0,-1],[-1,0,0],'cromo')
# ============ BANO ============
B=1.05
box('muro_bajo_ducha',440,462.7,469.1,475.5,0,VENT_DUCHA[0],'muro');box('muro_alto_ducha',440,462.7,469.1,475.5,VENT_DUCHA[1],TECHO,'muro')
FR=1.80; e=.6   # enchape beige y franja de piedra gris arriba
def ench(n,a,b,c,d,z0,z1):
    for m,p,q in (('ducha',z0,min(z1,FR)),('franja',max(z0,FR),z1)):
        if q>p: box(f'{n}_{m}',a,b,c,d,p,q,m)
ench('ducha_izq',429.1,409,429.1+e,462.7,0,TECHO);ench('ducha_der',485.2-e,409,485.2,462.7,0,TECHO)
ench('ducha_f1',429.1+e,462.7-e,440,462.7,0,TECHO);ench('ducha_f2',469.1,462.7-e,485.2-e,462.7,0,TECHO);ench('ducha_f3',440,462.7-e,469.1,462.7,0,VENT_DUCHA[0]);ench('ducha_f4',440,462.7-e,469.1,462.7,VENT_DUCHA[1],TECHO)
box('piso_ducha',429.1+e,409.5,485.2-e,462.7-e,0,.006,'ducha');box('bordillo_ducha',429.1,406.2,485.2,409.5,0,.06,'ducha')
cil('sifon',W(457,440,.006),[0,1,0],.003,.045,'cromo',21)
y=469;zm=VENT_DUCHA[0]+.33;a,c=440,469.1
for r in ((a,y-1.5,c,y+1.5,VENT_DUCHA[0],VENT_DUCHA[0]+.03),(a,y-1.5,c,y+1.5,VENT_DUCHA[1]-.03,VENT_DUCHA[1]),(a,y-1.5,a+2,y+1.5,VENT_DUCHA[0]+.03,VENT_DUCHA[1]-.03),(c-2,y-1.5,c,y+1.5,VENT_DUCHA[0]+.03,VENT_DUCHA[1]-.03),(a+2,y-1.5,c-2,y+1.5,zm,zm+.03)): box('marco_ducha',*r,'aluminio')
box('vidrio_mate_ducha',a+2,y-.15,c-2,y+.15,VENT_DUCHA[0]+.03,zm,'vidrio_mate')
for i in range(6): zz=zm+.032+i*.047; box('rejilla_ducha',a+2,y-1.2,c-2,y-.6,zz,zz+.036,'aluminio')
LUCES.append(('ventana',W((a+c)/2,475.5,(VENT_DUCHA[0]+zm)/2+.05),[(c-a)*S/2,0,0],[0,.2,0],[0,0,-1],.35))
box('vidrio_ducha_fijo',454,407.6,484.6,408.1,.06,1.85,'vidrio');box('vidrio_ducha_puerta',429.4,408.2,455,408.7,.065,1.85,'vidrio')
box('perfil_ducha',484.6,407.3,485.2,408.4,.06,1.85,'aluminio');cil('perilla_ducha',W(451.5,408.2,1.0),[0,0,-1],.03,.014,'cromo',15);cil('perilla_ducha',W(451.5,408.7,1.0),[0,0,1],.03,.014,'cromo',15)
c=W(485.2-e,440,B); cil('mezclador',c,[1,0,0],.012,.038,'cromo',21);cil('mezclador',c,[1,0,0],.05,.017,'cromo',15);tubo('mezclador_palanca',[c+[.045,0,0],c+[.06,-.07,0]],.007,'cromo')
c=W(478.5,462.7-e,1.18); o=np.array([c[0],0,0]);
def concha(s,y,z): t=np.linspace(0,2*np.pi,25); return np.stack([c[0]+.062*s*np.cos(t),np.full(25,y),c[2]+z-.045*s*np.sin(t)*np.where(np.sin(t)>0,1,.1)],-1)
loft('jabonera',[concha(.55,c[1]-.03,-.006),concha(1,c[1],-.006),concha(.85,c[1],-.008),concha(.5,c[1]-.012,-.01)],'loza',tapa=[(-1,1),(0,-1)])
for y in (386,396):
    c=W(485.2,y,1.62); pared('gancho_base',485.2,y,1.62,'x+',.035,.075,'loza',.01)
    for d in (-.022,.022): tubo('gancho',curva([c+[.008,-.01,d*.3],c+[.035,-.018,d],c+[.05,.012,d*1.3]],5),.007,'loza')
c=W(485.2,398,.68); pared('papelera',485.2,398,.68,'x+',.16,.09,'loza',.015)
for d in (-.07,.07): cajam('papelera_brazo',c+[.015,-.03,d-.008],c+[.06,.01,d+.008],'loza')
tubo('papelera_eje',[c+[.045,-.01,-.062],c+[.045,-.01,.062]],.008,'loza')
# sanitario
sx,sy=468,346.5; box('sanitario_tanque',sx-12.5,340.95,sx+12.5,352.6,.40,.74,'loza');box('sanitario_tapa_tanque',sx-13.1,340.95,sx+13.1,353.2,.74,.77,'loza');cil('sanitario_boton',W(sx,346.8,.77),[0,1,0],.006,.022,'cromo',17)
cy=367; loft('sanitario',[aro(sx,362,0,.105,.20,29,3),aro(sx,362,.10,.095,.19,29,3),aro(sx,363,.22,.115,.205,29,2.6),aro(sx,cy-1.5,.33,.165,.235,29,2.3),aro(sx,cy-1,.385,.18,.245,29,2.3),aro(sx,cy-1,.40,.18,.245,29,2.3)],'loza')
loft('sanitario_asiento',[aro(sx,cy-1,.40,.184,.25,33,2.3),aro(sx,cy-1,.418,.186,.252,33,2.3),aro(sx,cy-1,.436,.182,.248,33,2.3),aro(sx,cy-1,.446,.165,.232,33,2.3)],'loza',tapa=[(-1,1)])
# lavamanos con sifon a la vista
lx,ly=430,354.5; ax=lambda z,a,b,dy=0:aro(lx,ly+dy,z,a,b,41,2.6)
loft('lavamanos',[ax(.70,.09,.075,-2),ax(.755,.17,.14,-1),ax(.81,.215,.195),ax(.835,.225,.205),ax(.845,.22,.20)],'loza')
loft('lavamanos_borde',[ax(.845,.22,.20),ax(.845,.185,.145,1.2),],'loza'); P[-1]=(P[-1][0],P[-1][1],P[-1][2],np.broadcast_to([0.,1,0],P[-1][3].shape),P[-1][4])
loft('lavamanos_taza',[ax(.845,.185,.145,1.2),ax(.80,.17,.13,1.2),ax(.755,.12,.09,1.2),ax(.74,.05,.04,1.2)],'loza',dentro=True,tapa=[(-1,1)])
cil('lavamanos_desague',W(lx,ly+1.2,.741),[0,1,0],.002,.019,'cromo',15)
g=W(lx,343.6,.845); cil('grifo_lavamanos',g,[0,1,0],.085,.017,'cromo');tubo('grifo_lavamanos',[g+[0,.055,0],g+[0,.05,.085]],.011,'cromo');cil('grifo_lavamanos_llave',g+[0,.085,0],[0,1,0],.022,.021,'cromo')
tubo('sifon_lavamanos',curva([W(lx,ly,.70),W(lx,ly,.55),W(lx,ly-1,.46),W(lx,ly-4,.46),W(lx,ly-6,.53),W(lx,340.6,.54)],7),.018,'galvanizado',13);cil('sifon_lavamanos_vaso',W(lx,ly,.47),[0,1,0],.09,.027,'galvanizado')
box('espejo_canto',416,340.3,462,340.75,.95,1.90,'aluminio'); q=[[W(416.2,340.8,.955),W(416.2,340.8,1.895)],[W(461.8,340.8,.955),W(461.8,340.8,1.895)]]
parche('espejo',q,'espejo',np.zeros((2,2,2)),np.broadcast_to([0,0,1],(2,2,3)))
ojo('luz_bano',447,380,TECHO,.075,2.2);ojo('luz_ducha',457,432,TECHO,.055,1.8)

def triangulos(pos,nor):
    """indices de la rejilla, con la cara hacia la normal"""
    a,b=pos.shape[:2]; i,j=np.meshgrid(range(a-1),range(b-1),indexing='ij'); q=(i*b+j).ravel(); t=np.concatenate([np.stack([q,q+b,q+b+1],1),np.stack([q,q+b+1,q+1],1)])
    p,n=pos.reshape(-1,3),nor.reshape(-1,3); c=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); ok=np.linalg.norm(c,axis=1)>1e-12; t,c=t[ok],c[ok]
    if len(t) and (c*n[t].mean(1)).sum()<0: t=t[:,::-1]
    return t
def exporta(nombre,quita=()):
    import trimesh; from trimesh.visual.material import PBRMaterial; from PIL import Image
    mats={}
    for k,(c,r,me,t,_) in M.items():
        d=dict(name=k,metallicFactor=float(me),roughnessFactor=float(r),baseColorFactor=[*((255,)*3 if t else c),70 if k=='vidrio' else 255])
        if t: d['baseColorTexture']=Image.open(TEX/t)
        if k=='vidrio': d['alphaMode']='BLEND'
        if k=='luz': d['emissiveFactor']=[1,1,1]
        mats[k]=PBRMaterial(**d)
    sc=trimesh.Scene(); grupos={}
    for p in P:
        if not p[0].startswith(quita or ('\0',)): grupos.setdefault((p[0],p[1]),[]).append(p)
    for (n,m),l in grupos.items():
        V,N,U,F,o=[],[],[],[],0
        for _,_,pos,nor,uv in l: V.append(pos.reshape(-1,3));N.append(nor.reshape(-1,3));U.append(uv.reshape(-1,2));F.append(triangulos(pos,nor)+o);o+=len(V[-1])
        g=trimesh.Trimesh(np.concatenate(V),np.concatenate(F),vertex_normals=np.concatenate(N),process=False); g.visual=trimesh.visual.TextureVisuals(uv=np.concatenate(U),material=mats[m]); sc.add_geometry(g,node_name=n,geom_name=n)
    sc.export(OUT/nombre); return sc
if __name__=='__main__':
    a=exporta('apartamento_3d.glb');exporta('apartamento_3d_sin_techo.glb',('techo','viga','cajon_extractor','panel_','luz_','blackout','ducto'))
    print('piezas',len({p[0] for p in P}),'parches',len(P),'medidas',a.extents.round(2),'triangulos',sum(len(triangulos(p[2],p[3])) for p in P),'luces',len(LUCES))
