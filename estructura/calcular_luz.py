"""Calcula la luz del apartamento (ventanas, lamparas y rebotes) y la guarda en imagenes para el recorrido.
Uso: calcular_luz.py [calidad]   0.5 = borrador, 1 = normal, 2 = fino"""
import sys,json,time
from multiprocessing import Pool
import numpy as np
sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
import generar_modelo as G
Q=float(sys.argv[1]) if len(sys.argv)>1 and __name__=='__main__' else 1.0
CIELO=np.array([.93,.98,1.06]); SUELO=np.array([.80,.76,.71]); LAMP=np.array([1.0,.985,.95])
SIN={'vidrio','vidrio_mate','luz'}          # no tapan la luz
def escena():
    from embreex import rtcore_scene; from embreex.mesh_construction import TriangleMesh
    T=[];Nn=[];A=[];C=[]
    for k,(n,m,p,nn,uv) in enumerate(G.P):
        if m in SIN: continue
        t=G.triangulos(p,nn); v=p.reshape(-1,3); a,b=p.shape[:2]; ij=np.stack(np.divmod(np.arange(a*b),b),1)/[max(a-1,1),max(b-1,1)]
        T.append(v[t]);A.append(np.full(len(t),k));C.append(ij[t])
    T=np.concatenate(T).astype('f4');A=np.concatenate(A);C=np.concatenate(C).astype('f4')
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]
    s=rtcore_scene.EmbreeScene(); TriangleMesh(s,T); return s,T,n,A,C
def tapado(s,o,d,L):
    r=s.run(o.astype('f4'),d.astype('f4'),query='INTERSECT',output=True); return (r['primID']>=0)&(r['tfar']<L-2e-3)
def base(n):
    a=np.where(np.abs(n[:,1:2])>.9,[[1.,0,0]],[[0,1.,0]]); t=np.cross(a,n); t/=np.linalg.norm(t,axis=1)[:,None]; return t,np.cross(n,t)
def trabajo(a):
    pos,nor,q,sem=a; s,T,TN,A,C=escena(); r=np.random.default_rng(sem); n=len(pos); o=pos+nor*2e-3
    dia=np.zeros((n,3)); lam=np.zeros((n,3)); cor=r.random((n,2))
    for tipo,c,u,v,ln,pw in G.LUCES:
        c,u,v,ln=map(np.asarray,(c,u,v,ln)); area=4*np.linalg.norm(u)*np.linalg.norm(v); k=int((8 if tipo=='ventana' else 4)*max(1,q**.5)); k2=k*k if tipo=='ventana' else k*2
        lado=((o-c)@ln)>1e-3; mira=np.zeros(n,bool)
        for a_ in (-1,1):
            for b_ in (-1,1): mira|=((c+a_*u+b_*v-o)*nor).sum(1)>0
        id=np.where(lado&mira)[0]
        if not len(id): continue
        ac=np.zeros((len(id),3))
        for i in range(k2):
            h=np.stack([(i+.5)/k2+cor[id,0],i*.61803399+cor[id,1]],1)%1*2-1
            p=c+h[:,:1]*u+h[:,1:]*v; d=p-o[id]; L=np.linalg.norm(d,axis=1); d/=L[:,None]
            w=np.maximum((d*nor[id]).sum(1),0)*np.maximum(-(d@ln),0)/L**2; w=np.minimum(w,12); j=np.where(w>1e-5)[0]
            if not len(j): continue
            t=tapado(s,o[id][j],d[j],L[j]); j=j[~t]
            if tipo=='ventana': y=np.clip(d[j,1:2]*6+.5,0,1); ac[j]+=w[j,None]*(CIELO*2.2*y+SUELO*1.0*(1-y))
            else: ac[j]+=w[j,None]*LAMP
        (dia if tipo=='ventana' else lam)[id]+=ac*area/k2/np.pi*pw
    K=int(96*q); t,b=base(nor); hit=np.full((n,K),-1,'i4'); atras=np.zeros(n); fuera=np.zeros(n)
    for i in range(K):
        u1=((i+.5)/K+cor[:,0])%1; ph=2*np.pi*((i*.61803399+cor[:,1])%1); R=np.sqrt(u1)
        d=t*(R*np.cos(ph))[:,None]+b*(R*np.sin(ph))[:,None]+nor*np.sqrt(1-u1)[:,None]
        z=s.run(o.astype('f4'),d.astype('f4'),query='INTERSECT',output=True); pr=z['primID']; g=pr>=0; fuera+=~g
        bk=np.zeros(n,bool); bk[g]=(TN[pr[g]]*d[g]).sum(1)>0; atras+=bk; g&=~bk
        q_=pr[g]; uu,vv=z['u'][g][:,None],z['v'][g][:,None]; c=C[q_]; ij=c[:,0]*(1-uu-vv)+c[:,1]*uu+c[:,2]*vv
        k=A[q_]; hit[g,i]=OFF[k]+np.rint(ij[:,0]*(NU[k]-1)).astype(int)*NV[k]+np.rint(ij[:,1]*(NV[k]-1)).astype(int)
    return dia,lam,hit,atras/K,fuera/K
def tamano():
    nu,nv=[],[]
    for n,m,p,_,_ in G.P:
        a,b=p.shape[:2]
        if a==2 and b==2:
            L=[np.linalg.norm(p[1,0]-p[0,0]),np.linalg.norm(p[0,1]-p[0,0])]; g=.026 if max(L)>.5 else .016
            f=lambda x:int(np.clip(np.ceil(x/g)+1,2,260)); nu.append(f(L[0]) if L[0]>.012 else 2);nv.append(f(L[1]) if L[1]>.012 else 2)
        else: nu.append(a);nv.append(b)
    return np.array(nu),np.array(nv)
NU,NV=tamano(); OFF=np.concatenate([[0],np.cumsum(NU*NV)])
def puntos():
    X,N=[],[]
    for k,(n,m,p,nn,_) in enumerate(G.P):
        a,b=NU[k],NV[k]
        if p.shape[:2]==(2,2):
            e=lambda c:np.clip(np.linspace(0,1,c),.2/c,1-.2/c); i,j=np.meshgrid(e(a),e(b),indexing='ij'); i,j=i[...,None],j[...,None]
            f=lambda z:z[0,0]*(1-i)*(1-j)+z[1,0]*i*(1-j)+z[0,1]*(1-i)*j+z[1,1]*i*j; x,q=f(p),f(nn)
        else: x,q=p,nn
        q=q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1e-9); X.append(x.reshape(-1,3));N.append(q.reshape(-1,3))
    return np.concatenate(X),np.concatenate(N)
SONDA=dict(n=(22,4,19),o=(.05,.12,.05),p=(.285,.62,.285))   # rejilla de puntos en el aire
EJES=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],float)
def sondas():
    a,b,c=SONDA['n']; g=np.stack(np.meshgrid(range(c),range(b),range(a),indexing='ij'),-1)[...,::-1].reshape(-1,3)*SONDA['p']+SONDA['o']; return np.repeat(g,6,0),np.tile(EJES,(len(g),1))
def suaviza(img,ok,f=1.0):
    """promedio local solo entre puntos validos; rellena los tapados"""
    from scipy.ndimage import gaussian_filter
    s=(f,f,0); w=gaussian_filter(np.repeat(ok[...,None].astype(float),1,2),s,mode='nearest'); return gaussian_filter(img*ok[...,None],s,mode='nearest')/np.maximum(w,1e-6),w[...,0]
if __name__=='__main__':
    from PIL import Image
    t0=time.time(); X,N=puntos(); nt=len(X); xs,ns=sondas(); X,N=np.concatenate([X,xs]),np.concatenate([N,ns]); n=len(X); print('puntos',n,flush=True); tr=np.array_split(np.random.default_rng(1).permutation(n),12)
    with Pool(3) as p: R=p.map(trabajo,[(X[i],N[i],Q,k) for k,i in enumerate(tr)],chunksize=1)
    D=np.zeros((n,3));L=np.zeros((n,3));H=np.zeros((n,R[0][2].shape[1]),'i4');B=np.zeros(n);Fu=np.zeros(n)
    for i,r in zip(tr,R): D[i],L[i],H[i],B[i],Fu[i]=r
    print('rayos',round(time.time()-t0),'s',flush=True)
    alb=np.zeros((n,3)); srgb=lambda c:((np.array(c)/255+.055)/1.055)**2.4; interior=[(206,201,485,298),(105,298,485,483),(156,483,265,517),(265,307,430,522),(414,340,485,475)]
    for k,p in enumerate(G.P): alb[OFF[k]:OFF[k+1]]=np.minimum(srgb(G.M[p[1]][0]),.86)
    ok=B<.25; val=np.where(H>=0,ok[np.maximum(H,0)],False)
    X,N=X[:nt],N[:nt]; HS,BS=H[nt:],B[nt:]; DS,LS=D[nt:],L[nt:]; H,B,D,L,alb,Fu=H[:nt],B[:nt],D[:nt],L[:nt],alb[:nt],Fu[:nt]; n=nt; ok=B<.25; val=np.where(H>=0,ok[np.maximum(H,0)],False)
    q=X+N*.03; px=494.8-q[:,0]/G.S; py=q[:,2]/G.S+188.4; den=np.zeros(n,bool)   # caras exteriores: luz de calle
    for a,b,c,d in ((198.6,188.4,494.8,300),(95,297.8,494.8,475.5),(95,475,440,491),(156.1,490,440,529.5)): den|=(px>a)&(px<c)&(py>b)&(py<d)
    ext=(~(den&(q[:,1]>-.05)&(q[:,1]<G.TECHO+.05)))[:,None]*np.array([.24,.245,.25])
    def rebota(E0):
        E=E0.copy()
        for _ in range(5):
            J=E*alb; I=np.zeros_like(E); w=np.maximum((val|(H<0)).sum(1),1)
            for c in range(3): I[:,c]=(np.where(val,J[np.maximum(H,0),c],0)).sum(1)/w
            E=E0+I
        return I
    DI,LI=rebota(D),rebota(L)
    from scipy.ndimage import distance_transform_edt
    a,b,c=SONDA['n']; vs=(HS>=0)&ok[np.maximum(HS,0)]; ws=np.maximum((vs|(HS<0)).sum(1),1); mala=BS.reshape(c,b,a,6).mean(-1)>.12; ix=distance_transform_edt(mala,return_distances=False,return_indices=True)
    for nom,d0,di,ds in (('dia',D,DI,DS),('lamp',L,LI,LS)):
        J=(d0+di)*alb; z=ds+np.stack([np.where(vs,J[np.maximum(HS,0),q_],0).sum(1)/ws for q_ in range(3)],1); np.save(G.OUT/f'_sonda_{nom}.npy',z.reshape(c,b,a,6,3)[tuple(ix)].astype('f4'))
    out={'dia':np.zeros((n,3)),'lamp':np.zeros((n,3))}
    for k,p in enumerate(G.P):
        s=slice(OFF[k],OFF[k+1]); sh=(NU[k],NV[k]); g=ok[s].reshape(sh); pl=p[2].shape[:2]==(2,2)
        for nom,d,i in (('dia',D,DI),('lamp',L,LI)):
            d_,i_=d[s].reshape(*sh,3),i[s].reshape(*sh,3)
            if g.any() and pl and min(sh)>3:
                i2,_=suaviza(i_,g,1.6); d2,_=suaviza(d_,g,.6); r=d2+i2; lejos=~g
                if lejos.any():
                    f,w=suaviza(d_+i_,g,2.5); r[lejos]=f[lejos]
            else: r=d_+i_; 
            if g.any() and (~g).any() and not(pl and min(sh)>3): r[~g]=r[g].mean(0)
            out[nom][s]=r.reshape(-1,3)
    out['dia']+=ext
    # atlas
    W=2048; ordn=sorted(range(len(G.P)),key=lambda k:-(min(NU[k],NV[k]))); x=y=h=0; pos={}
    for k in ordn:
        a,b=max(NU[k],NV[k]),min(NU[k],NV[k])
        if x+a+2>W: x,y,h=0,y+h,0
        pos[k]=(x+1,y+1); x+=a+2; h=max(h,b+2)
    H_=y+h; H_=int(np.ceil(H_/4)*4); meta={}
    for nom in out:
        im=np.zeros((H_,W,3))
        for k in range(len(G.P)):
            z=out[nom][OFF[k]:OFF[k+1]].reshape(NU[k],NV[k],3); z=z if NU[k]<NV[k] else z.transpose(1,0,2)   # filas = lado corto
            x,y=pos[k]; im[y-1:y+z.shape[0]+1,x-1:x+z.shape[1]+1]=np.pad(z,((1,1),(1,1),(0,0)),mode='edge')
        np.save(G.OUT/f'_luz_{nom}.npy',im.astype('f4'))
    UV=[]
    for k in range(len(G.P)): UV.append((*map(int,pos[k]),int(NU[k]),int(NV[k])))
    json.dump(dict(W=W,H=H_,uv=UV),open(G.OUT/'_luz.json','w'))
    ins=(np.abs(N[:,1]+1)<.01)&(np.abs(X[:,1]-G.TECHO)<.01)
    print('atlas',W,H_,'validos',ok.mean().round(2),'techo dia',np.median(out['dia'][ins],0).round(3),'lamp',np.median(out['lamp'][ins],0).round(3),round(time.time()-t0),'s')
