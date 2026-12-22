"""Acabados dibujados por codigo. La madera (madera_oscura.jpg y madera_clara.jpg) ya viene en texturas/."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
R=Path(__file__).parent.parent; O=R/'texturas'; N=1024
rng=np.random.default_rng(7)
fx=np.fft.fftfreq(N)[None,:]*N; fy=np.fft.fftfreq(N)[:,None]*N
def ruido(sx,sy,p=1.0):
    """ruido periodico (sin costuras); sx,sy = detalle en cada eje"""
    r=np.sqrt((fx/sx)**2+(fy/sy)**2); F=np.fft.fft2(rng.standard_normal((N,N)))/(1+r**2)**p
    v=np.fft.ifft2(F).real; return (v-v.mean())/v.std()
def guarda(a,n): Image.fromarray(a.clip(0,255).astype('uint8')).save(O/n,quality=92)
from PIL import ImageDraw
def vetas(n,ang,largo,quiebre,semilla):
    """lineas finas que siguen una direccion y se repiten sin corte"""
    r=np.random.default_rng(semilla); M=Image.new('L',(2*N,2*N)); D=ImageDraw.Draw(M)
    for _ in range(n):
        p=r.uniform(0,2*N,2); h=ang+r.normal(0,.22); g=0; f=r.uniform(.35,1); L=int(r.uniform(.3,1)*largo)
        for i in range(L):
            g=g*.8+r.normal(0,quiebre); h2=h+g; q=p+12*np.array([np.cos(h2),np.sin(h2)]); v=int(255*f*np.sin(np.pi*(i+.5)/L)**.4*r.uniform(.45,1))
            for ox in (-2*N,0,2*N):
                for oy in (-2*N,0,2*N): D.line([tuple(p+[ox,oy]),tuple(q+[ox,oy])],fill=v,width=5)
            p=q%(2*N) if ((q<0)|(q>=2*N)).any() else q
    return np.asarray(M.filter(ImageFilter.GaussianBlur(1)).resize((N,N),Image.LANCZOS),float)[...,None]/255
# meson negro con vetas doradas largas
c=np.ones((N,N,3))*[25,28,32]+(ruido(20,20)*1.6+ruido(4,4,1.5)*1.5)[...,None]
for n,s_,al,col in ((13,3,.8,(170,128,92)),(16,5,.35,(150,140,130))): v=vetas(n,.25,130,.05,s_)*al; c=c*(1-v)+np.array(col)*v
guarda(c,'meson.jpg')
s=np.ones((N,N,3))*[151,150,147]+(ruido(4,7,1.3)*5)[...,None]
for n,s_,al in ((9,8,.5),(8,9,.25)): v=vetas(n,-.45,60,.12,s_)*al; s=s*(1-v)+np.array([205,202,196])*v
s[:,:3]=s[:,-3:]=[188,187,183]; guarda(s,'salpicadero.jpg')
# piso: una baldosa de 60 x 60
p=np.ones((N,N,3))*[212,202,186]+(ruido(4,6,1.4)*1.0)[...,None]; p[:2]=p[-2:]=[228,221,208]; p[:,:2]=p[:,-2:]=[228,221,208]; guarda(p,'piso.jpg')
# ducha: baldosas de 60 x 30 trabadas, veta horizontal
d=np.ones((N,N,3))*[213,195,170]+(ruido(3,26,1.2)*6)[...,None]*[.8,1,1.25]; j=[232,222,205]
for y in (0,N//2): d[y:y+4]=j
d[:N//2,:4]=j; d[N//2:,N//2:N//2+4]=j; guarda(d,'ducha.jpg')
# franja superior de piedra gris
f=np.ones((N,N,3))*[138,130,121]+(ruido(8,40,1)*9)[...,None]; h=N//16
for i in range(16):
    x=0
    while x<N:
        L=int(rng.integers(90,300)); f[i*h:(i+1)*h,x:x+L]+=rng.normal(0,9); f[i*h:(i+1)*h,x:x+2]-=28; x+=L
    f[i*h:i*h+3]-=30
guarda(f,'franja_ducha.jpg')
# edificio de enfrente
e=np.ones((N,N,3))*[222,218,210]
for x0,x1,cc in ((130,390,(236,150,55)),(560,680,(226,190,120)),(800,1024,(205,204,206))): e[:,x0:x1]=cc
for i in range(8):
    y=i*128; e[y:y+34]=e[y:y+34]*.25+np.array([228,225,218])*.75
    for x in range(24,N,88):
        e[y+46:y+108,x:x+58]=[205,206,208]; e[y+50:y+104,x+4:x+54]=np.array([92,104,118])+rng.normal(0,18); e[y+50:y+104,x+28:x+30]=[205,206,208]
guarda(e,'edificio.jpg')
# muro vecino: revoque con una junta horizontal
v=np.ones((N,N,3))*[205,186,158]+(ruido(200,60,.7)*7+ruido(5,9,1.2)*4)[...,None]
for y in (300,330): v[y:y+5]*=.86
guarda(v,'pared_vecina.jpg')
