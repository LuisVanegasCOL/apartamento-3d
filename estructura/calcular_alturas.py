"""Estima las alturas del apartamento con 7 tomas de los videos.
Las posiciones en planta (x,y del PDF) se conocen; la camara y las alturas se resuelven juntas."""
import numpy as np
from scipy.optimize import least_squares
S,X0,Y0=0.015389,494.8,188.4
# alturas (m) y medidas de cocina (puntos del plano): valor inicial y margen admitido
H=dict(TECHO=(2.4,.4),VIGA=(2.2,.4),VENT=(1.,.3),MESON=(.9,.1),ALTOS=(1.45,.3),PENT=(2.1,.25),CLOSET=(2.3,.4),ZOC=(.075,.012),RESP=(.10,.03),HUECO0=(.3,.2),HUECO1=(.45,.2),TOMA=(.35,.2),
       altos_x=(301.5,3),panel_x=(317.5,4),pen_x=(350,6),coc_y0=(366,4),pen_y1=(404.5,5),panel_y=(478,6))
# toma: (video, pose inicial [x,y,h,giro,incl], puntos [x, y, altura, u, v]); None = coordenada libre sobre la linea
T={
'v1_487':(1,[420,320,1.5,29,-5],[(362.9,201.2,'VENT',147,530),(335.8,201.2,'VENT',277,547),(362.9,201.2,'TECHO',135,96),(335.8,201.2,'VIGA',270,111),(343.6,201.2,'VIGA',220,118),(None,201.2,'ZOC',0,772),(None,201.2,'ZOC',200,833)]),
'v2_399':(2,[320,330,1.5,-55,-12],[(485.2,201.2,'TECHO',198,55),(485.2,201.2,'ZOC',190,451),(465.8,201.2,'VENT',222,311),(362.9,201.2,'VENT',462,367),(None,201.2,'ZOC',480,614),(485.2,None,'ZOC',0,484),(485.2,None,'TECHO',0,18),(None,201.2,'HUECO1',219,416),(None,201.2,'HUECO0',219,447),(485.2,None,'TOMA',137,420)]),
'v2_431':(2,[400,262,1.5,144,-8],[('pen_x','coc_y0','MESON',317,567),('pen_x','pen_y1','MESON',422,512),(278.5,'coc_y0','MESON',7,492),('altos_x','coc_y0','ALTOS',74,312),('altos_x','coc_y0','VIGA',72,97),('altos_x','panel_y','ALTOS',353,320),('altos_x','panel_y','VIGA',360,195),('panel_x','panel_y','VIGA',410,190),('pen_x','coc_y0','VIGA',315,33),(None,'coc_y0',0,148,792),(None,'coc_y0',0,250,838)]),
'v1_536':(1,[360,290,1.5,150,-5],[('altos_x','coc_y0','VIGA',93,198),('altos_x','coc_y0','ALTOS',110,445),(278.5,'coc_y0','ALTOS',18,449),('altos_x','panel_y','VIGA',346,286),('altos_x','panel_y','ALTOS',354,416),('panel_x','panel_y','VIGA',400,277),('panel_x','panel_y','MESON+RESP',418,524),('pen_x','coc_y0','VIGA',418,102),('pen_x','coc_y0','TECHO',418,20),(278.5,'coc_y0','MESON',32,672),(278.5,'coc_y0','MESON+RESP',31,646),(324.8,521.8,'PENT',462,294)]),
'v1_540':(1,[320,335,1.5,184,-12],[(324.8,521.8,'PENT',244,224),(382.8,521.8,'PENT',434,203),('panel_x','panel_y','VIGA',201,188),('panel_x','panel_y','MESON+RESP',231,485),('altos_x','panel_y','VIGA',131,194),('altos_x','panel_y','ALTOS',151,359),(278.5,'panel_y','MESON+RESP',84,506)]),
'v1_346':(1,[215,350,1.5,140,0],[(104.6,483.2,'TECHO',82,270),(104.6,483.2,'ZOC',86,836),(161.2,483.2,'CLOSET',277,232),(104.6,468.2,'TECHO',10,256),(None,483.2,'TECHO',200,247)]),
'v1_349':(1,[215,350,1.5,160,0],[(161.2,483.2,'CLOSET',97,115),(161.2,483.2,0,118,811),(None,483.2,'TECHO',0,122),(None,483.2,'ZOC',0,763),(None,483.2,'ZOC',90,788),(205,485,0,279,841)])}
nom=list(H); val0=[H[k][0] for k in nom]; sig=np.array([H[k][1] for k in nom]); esc=np.where(np.array(val0)>50,10.,.1)
lib=[(t,i,j) for t in T for i,p in enumerate(T[t][2]) for j in (0,1) if p[j] is None]
def arma():
    x=[0.]*len(nom)+[0.,0.]
    for t in T: x+=[0.]*6
    return np.array(x+[0.]*len(lib))
def lee(x):
    v={k:a+b*e for k,a,b,e in zip(nom,val0,x,esc)}; f={1:720*np.exp(x[len(nom)]),2:720*np.exp(x[len(nom)+1])}; return v,f
def val(p,v):
    if isinstance(p,str): return sum(v[k] for k in p.split('+'))
    return p
ini={}
def residuo(x,quita=None,dev=False):
    v,f=lee(x); r=[]; o=len(nom)+2; n=len(nom)+2+6*len(T); L={k:x[n+i] for i,k in enumerate(lib)}; por={}
    for q,t in enumerate(T):
        vid,p0,pts=T[t]; d=x[o+6*q:o+6*q+6]; c=np.array([(X0-p0[0])*S+d[0],p0[2]+d[1],(p0[1]-Y0)*S+d[2]]); g=np.radians(p0[3])+d[3]; e=np.radians(p0[4])+d[4]; ro=d[5]
        F=np.array([np.sin(g)*np.cos(e),np.sin(e),-np.cos(g)*np.cos(e)]); R=np.array([np.cos(g),0,np.sin(g)]); U=np.cross(R,F); a=[]
        for i,(px,py,h,u,w) in enumerate(pts):
            px=300+100*L[(t,i,0)] if px is None else val(px,v); py=330+100*L[(t,i,1)] if py is None else val(py,v)
            z=np.array([(X0-px)*S,val(h,v),(py-Y0)*S])-c; k=max(z@F,.05); a1,b1=f[vid]*(z@R)/k,-f[vid]*(z@U)/k
            uu=239+a1*np.cos(ro)-b1*np.sin(ro); vv=425+a1*np.sin(ro)+b1*np.cos(ro); a+=[(uu-u)/4,(vv-w)/4]
        por[t]=a; r+=[] if t==quita else a
        r+=[d[0]/.8,d[1]/.25,d[2]/.8,d[3]/.7,d[4]/.4,d[5]/.1]
    r+=list((np.array([v[k] for k in nom])-val0)/sig)+[x[len(nom)]/.25,x[len(nom)+1]/.25]+[q*.05 for q in L.values()]
    return (por,v,f) if dev else np.array(r)
def ajusta(quita=None): return least_squares(residuo,arma(),loss='soft_l1',f_scale=1.5,args=(quita,),max_nfev=300)
if __name__=='__main__':
    s=ajusta(); por,v,f=residuo(s.x,None,True)
    C=np.linalg.pinv(s.jac.T@s.jac); dev=np.sqrt(np.diag(C))[:len(nom)]*esc
    print('focal',{k:round(a) for k,a in f.items()}); [print(t,'error px',np.round(np.sqrt(np.mean(np.square(a))*2)*4,1),'max',np.round(max(map(abs,a))*4,1)) for t,a in por.items()]
    otras=[residuo(ajusta(t).x,None,True)[1] for t in T]
    for k,d in zip(nom,dev): u=[o[k] for o in otras]; print(f'{k:8s} {v[k]:.3f}  +-{d:.3f}   al quitar una toma: {min(u):.3f} a {max(u):.3f}')
