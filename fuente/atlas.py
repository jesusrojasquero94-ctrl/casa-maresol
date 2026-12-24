"""Pinta la maqueta con los propios renders: cada punto toma el color del panorama que mejor lo ve.
python3 atlas.py casa dir_npz dir_panos dir_salida [ancho]"""
import sys, json, gzip, ctypes, subprocess, os, struct, numpy as np, cv2
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
k,dn,dp,ds=sys.argv[1:5]; S=int(sys.argv[5]) if len(sys.argv)>5 else 2048
z=np.load(f'{dn}/{k}.npz'); V=z['V'].astype(np.float32); F=z['F'].astype(np.int32); uv=z['uv'].astype(np.float32); flg=z['flg']; nod=json.loads(str(z['nod'])); H=float(z['H'])
C='''#include <math.h>
void ras(const float*uv,const int*F,int nt,int S,int*tri,float*ba){for(int t=0;t<nt;t++){float x[3],y[3];for(int i=0;i<3;i++){x[i]=uv[2*F[3*t+i]]*S-.5f;y[i]=uv[2*F[3*t+i]+1]*S-.5f;}
float d=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]);if(fabsf(d)<1e-9)continue;int a=(int)floorf(fminf(x[0],fminf(x[1],x[2]))-1),b=(int)ceilf(fmaxf(x[0],fmaxf(x[1],x[2]))+1),c=(int)floorf(fminf(y[0],fminf(y[1],y[2]))-1),e=(int)ceilf(fmaxf(y[0],fmaxf(y[1],y[2]))+1);
if(a<0)a=0;if(c<0)c=0;if(b>=S)b=S-1;if(e>=S)e=S-1;for(int j=c;j<=e;j++)for(int i=a;i<=b;i++){float u=((i-x[0])*(y[2]-y[0])-(x[2]-x[0])*(j-y[0]))/d,v=((x[1]-x[0])*(j-y[0])-(i-x[0])*(y[1]-y[0]))/d,w=1-u-v;
float m=fminf(u,fminf(v,w));int in=m>=-1e-4f;int q=j*S+i;if(in||(tri[q]<0&&m>-.6f)){float cu=fminf(1,fmaxf(0,u)),cv=fminf(1-cu,fmaxf(0,v));tri[q]=in?t:-2-t;ba[2*q]=cu;ba[2*q+1]=cv;}}}}'''
so='/tmp/ras.so'
if not os.path.exists(so): open('/tmp/ras.c','w').write(C); subprocess.check_call(['gcc','-O3','-march=native','-shared','-fPIC','-o',so,'/tmp/ras.c','-lm'])
l=ctypes.CDLL(so); tri=np.full(S*S,-1,np.int32); ba=np.zeros(S*S*2,np.float32); f_=lambda a:a.ctypes.data_as(ctypes.c_void_p); l.ras(f_(np.ascontiguousarray(uv)),f_(np.ascontiguousarray(F)),len(F),S,f_(tri),f_(ba))
ix=np.nonzero(tri!=-1)[0]; t=tri[ix]; t=np.where(t<0,-2-t,t); b=ba.reshape(-1,2)[ix]; T=F[t]; w0=(1-b[:,0]-b[:,1])[:,None]; P=V[T[:,0]]*w0+V[T[:,1]]*b[:,:1]+V[T[:,2]]*b[:,1:]; n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; Nn=n[t].astype(np.float32); base=z['col'][T[:,0]].astype(np.float32); te=flg[T[:,0]]==1
sc=rs.EmbreeScene(); TriangleMesh(sc,V[F].astype(np.float32)); no=F[flg[F[:,0]]!=1]; s2=rs.EmbreeScene(); TriangleMesh(s2,V[no].astype(np.float32))
print(k,'texeles',len(ix),flush=True)
def leer(nm,l_):
    for e in('webp','png'):
        p=f'{dp}/{k}-{nm}-{l_}.{e}'
        if os.path.exists(p): return cv2.imread(p,-1)
    return None
luces=[x for x in('dia','noche') if leer(list(nod)[0],x) is not None]; ac={x:np.zeros((len(ix),3),np.float32) for x in luces}; W=np.zeros(len(ix),np.float32)
for nm,(x,y,zz,_) in nod.items():
    c=np.array([x,y,zz],np.float32); d=P-c; L=np.linalg.norm(d,axis=1); u=d/(L[:,None]+1e-9); co=np.abs((u*Nn).sum(1)); g=np.nonzero(L<26)[0]; o=np.broadcast_to(c,(len(g),3)).astype(np.float32).copy(); h=sc.run(o,u[g].copy(),query='DISTANCE'); g=g[h>L[g]-.012-.004*L[g]]
    w=(co[g]+.03)**1.6/(L[g]**2+.4); w=w**1.7
    mx=((np.arctan2(u[g,0],u[g,1])/(2*np.pi)+.5)%1).astype(np.float32); my=(.5-np.arcsin(np.clip(u[g,2],-1,1))/np.pi).astype(np.float32)
    for l_ in luces:
        im=leer(nm,l_)[:,:,:3]; hh,ww=im.shape[:2]
        if ww>4*S//2 or ww>3000: im=cv2.resize(im,(ww//2,hh//2),interpolation=cv2.INTER_AREA); hh,ww=im.shape[:2]
        N_=30000; q=np.concatenate([cv2.remap(im,(mx[i:i+N_]*ww-.5)[None],(my[i:i+N_]*hh-.5)[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)[0] for i in range(0,len(g),N_)]) if len(g) else np.zeros((0,3)); ac[l_][g]+=q[:,::-1]*w[:,None]
    W[g]+=w
ok=W>1e-9
for l_ in luces: ac[l_][ok]/=W[ok][:,None]
# vista cenital para lo que mira hacia arriba
pl=leer('planta','dia')
if pl is not None:
    x0,x1,y0,y1=map(float,open(f'{dp}/{k}-planta.txt').read().split()); g=np.nonzero((np.abs(Nn[:,2])>.35)&~te&(P[:,2]<H-.05)&(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1))[0]; o=P[g]+np.array([0,0,.02],np.float32); up=np.tile(np.array([[0,0,1]],np.float32),(len(g),1)); g=g[s2.run(o.astype(np.float32).copy(),up,query='DISTANCE')>1e3]; hh,ww=pl.shape[:2]
    mx=((P[g,0]-x0)/(x1-x0)*ww-.5).astype(np.float32); my=((y1-P[g,1])/(y1-y0)*hh-.5).astype(np.float32); N_=30000
    for l_ in luces:
        im=leer('planta',l_)
        if im is None: im=pl
        q=np.concatenate([cv2.remap(im,mx[i:i+N_][None],my[i:i+N_][None],cv2.INTER_LINEAR)[0] for i in range(0,len(g),N_)]).astype(np.float32); a=q[:,3]>250 if q.shape[1]==4 else np.ones(len(q),bool); a&=q[:,:3].sum(1)>24; q=q[:,2::-1]; gg=g[a]; q=q[a]; both=ok[gg]; gan=np.clip(np.median(ac[l_][gg[both]],0)/(np.median(q[both],0)+1),.6,1.7) if both.sum()>500 else 1; q=np.clip(q*gan,0,255); nd=np.minimum(W[gg]*6,.35)[:,None]*both[:,None]; ac[l_][gg]=q*(1-nd)+ac[l_][gg]*nd
    ok[gg]=True
print('vistos',round(ok.mean(),3),flush=True)
# lo que ningun punto ve: color del material por la luz media de su zona
vx=np.floor((P-P.min(0))/.6).astype(np.int64); dm=vx.max(0)+1; key=vx[:,0]*dm[1]*dm[2]+vx[:,1]*dm[2]+vx[:,2]; tot=int(dm.prod())
for l_ in luces:
    r=np.clip((ac[l_].mean(1)+4)/(base.mean(1)+12),.05,1.5); s=np.bincount(key[ok],r[ok],tot).reshape(dm); c=np.bincount(key[ok],minlength=tot).astype(float).reshape(dm)
    from scipy.ndimage import gaussian_filter as gf
    s1,c1=gf(s,.8),gf(c,.8); s3,c3=gf(s,3),gf(c,3); rr=np.where(c1>5,s1/(c1+1e-9),(s3+.35*1e-3)/(c3+1e-3)).reshape(-1); no_=~ok; ac[l_][no_]=base[no_]*np.clip(rr[key[no_]],.86 if l_=='dia' else .4,1.08)[:,None]*.95
    I=np.zeros((S*S,3),np.float32); I[ix]=ac[l_]; I=I.reshape(S,S,3); m=np.zeros(S*S,np.uint8); m[ix]=1; m=m.reshape(S,S); I=np.clip(I,0,255)
    for _ in range(5): bl=cv2.blur(I*m[...,None],(3,3)); wb=cv2.blur(m.astype(np.float32),(3,3)); nu=(m==0)&(wb>0); I[nu]=bl[nu]/wb[nu][:,None]; m[nu]=1
    I[m==0]=I[ix.size and m>0].mean(0) if False else (128,122,112); cv2.imwrite(f'{ds}/maqueta-{ {"dia":"day","noche":"sunset"}[l_] }.webp',I[:,:,::-1].astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,80])
# malla comprimida
sV,sF,sC=z['sV'].astype(np.float32),z['sF'].astype(np.int64),z['sC'].astype(np.uint8); A_=np.concatenate([V,sV]) if len(sV) else V; lo,hi=A_.min(0),A_.max(0); q=np.round((A_-lo)/(hi-lo)*65535).astype(np.uint16); u16=np.zeros((len(A_),2),np.uint16); u16[:len(V)]=np.round(np.clip(uv,0,1)*65535); cc=np.zeros((len(A_),4),np.uint8); cc[:len(V),3]=flg; 
if len(sV): cc[len(V):,:3]=sC; cc[len(V):,3]=2
I=np.concatenate([F.reshape(-1).astype(np.int64),sF.reshape(-1)+len(V)]); dl=lambda a:np.diff(a.astype(np.int64),axis=0,prepend=np.zeros((1,)+a.shape[1:],np.int64)); zz=lambda a:np.where(a>=0,2*a,-2*a-1)
di=zz(dl(I)).astype(np.uint32); body=b''.join([dl(q[:,j]).astype(np.uint16).view(np.uint8).reshape(-1,2).T.tobytes() for j in range(3)]+[dl(u16[:,j]).astype(np.uint16).view(np.uint8).reshape(-1,2).T.tobytes() for j in range(2)]+[cc.T.tobytes(),di.view(np.uint8).reshape(-1,4).T.tobytes()])
hd=struct.pack('<4I6f',len(A_),len(I),len(F)*3,0,*lo,*hi); open(f'{ds}/maqueta.bin','wb').write(gzip.compress(hd+body,9)); json.dump(dict(nod=nod,lk=z['lk'].tolist(),via=json.loads(str(z['via'])),H=H),open(f'{ds}/red.json','w')); print('bin',os.path.getsize(f'{ds}/maqueta.bin')//1024,'KB','atlas',os.path.getsize(f'{ds}/maqueta-day.webp')//1024,'KB')
