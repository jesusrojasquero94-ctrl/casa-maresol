"""Convierte una escena en la maqueta del visor. python3 malla.py casa carpeta
Salida: casa.npz con triangulos simplificados, atlas UV y enlaces entre puntos de vista."""
import sys, json, math, numpy as np
k,out=sys.argv[1:3]; sys.argv=sys.argv[:1]
import bpy, casas, apto as A, xatlas, fast_simplification as fs, trimesh
nod=casas.construir(k,False); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
VID={'glass','rail','shower'}; SOL={'fronda':('leaf2',1,1.0),'harc':('arce',3,1.7),'jz':('leaf',4,1.9),'harb':('leaf',6,2.2)}; FUERA={'hset','pst','pas','coco','ram','aro','raq','fr','gui','mur'}
# pasos por puertas que no quedan en linea recta entre dos puntos de vista
VIA={'islamarina':[('sala','cuarto',3.6,7.02),('cuarto','bano',3.08,6.3),('entrada','cuarto2',3.6,1.92),('cocina','bano2',3.6,4.23),('ventana','balcon',4.75,9.75),('cuarto','balcon',2.35,9.75)],'maresol':[('cuarto','bano',9.02,2.56)],'coralina':[('sala','cuarto',9.6,3.65),('cuarto','bano',10.55,2.9)],'ambar':[('sala','cuarto',9.0,3.9),('cuarto','bano',9.97,2.8)],'nocturna':[('entrada','cuarto',5.0,3.6),('cuarto','bano',4.05,2.7)],'mandarina':[('salon2','cuarto',10.6,3.7),('cuarto','bano',11.47,2.6)],'duna':[('sala','cuarto',4.8,3.57),('cuarto','bano',3.95,2.6)],'kumo':[('cuarto','bano',14.15,2.9)],'jazmin':[('sala','cuarto',4.6,3.45),('cuarto','bano',3.72,2.6)]}
def lin(m):
    if m is None: return (200,200,200)
    if 'col' in m: h=m['col'].lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
    c=None
    for n in m.node_tree.nodes:
        if n.type=='VALTORGB': c=n.color_ramp.elements[-1].color
        elif n.type=='TEX_BRICK': c=n.inputs['Color1'].default_value
        elif n.type=='MIX' and c is None: c=n.inputs[6].default_value
        elif n.type in('BSDF_PRINCIPLED',) and c is None and not n.inputs['Base Color'].is_linked: c=n.inputs['Base Color'].default_value
        elif n.type in('BSDF_DIFFUSE','EMISSION') and c is None: c=n.inputs[0].default_value
    c=c or (.6,.6,.6); return tuple(int(255*max(0,min(1,(12.92*x if x<.0031308 else 1.055*x**(1/2.4)-.055)))) for x in c[:3])
def palma_ligera(L):
    from mathutils import Vector
    n=13; pts=[Vector((L*u*.92,0,L*(.34*u-.72*u*u))) for u in [i/n for i in range(n+1)]]; v=[];f=[]
    for i in range(1,n+1):
        p=pts[i]; d=(pts[i]-pts[i-1]).normalized(); fl=.34*L*math.sin(math.pi*(i/n)**.62*.95)+.04; w=d*.062*L/2
        for g in (-1,1): t=p+Vector((0,g,0))*fl*.8+d*fl*.5-Vector((0,0,fl*.42)); m=p.lerp(t,.45)+Vector((0,0,.03)); b=len(v); v+=[p-w*.5,m-w,t,m+w,p+w*.5]; f+=[(b,b+1,b+3),(b,b+3,b+4),(b+1,b+2,b+3)]
    return np.array(v,np.float32),np.array(f,np.int32)
if k=='kumo': FUERA|={'ces','seto','copa'}
V=[];F=[];col=[];flg=[];sV=[];sF=[];sC=[]; nv=ns=0; cnt={}; vid=[]
for o in bpy.data.objects:
    if o.type not in('MESH','CURVE'): continue
    b=o.name.split('.')[0]; tag=o.get('tag')
    if tag=='lejos' or b in FUERA: continue
    cnt[b]=cnt.get(b,0)+1; sol=SOL.get(b)
    if tag=='noexp' and not sol: continue
    if sol and cnt[b]%sol[1]: continue
    e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); n=len(m.vertices); t=len(m.loop_triangles)
    if not t: continue
    v=np.empty(n*3,np.float32); m.vertices.foreach_get('co',v); v=v.reshape(-1,3); f=np.empty(t*3,np.int32); m.loop_triangles.foreach_get('vertices',f); f=f.reshape(-1,3); mt=m.materials[0] if len(m.materials) else None; e.to_mesh_clear()
    if sol: v=v*sol[2]
    if b=='fronda': v,f=palma_ligera(float(v[:,0].max())/.92)
    M=np.array(o.matrix_world); v=v@M[:3,:3].T+M[:3,3]
    d=float(np.linalg.norm(v.max(0)-v.min(0)))
    if b in('fronda','tron') and (v[:,1].mean()<-1 or k=='duna'): continue          # palmeras de atras: taparian la maqueta
    if mt and mt.name.split('.')[0] in VID: vid.append((v,f)); continue
    if d<.05: continue
    # soldar y simplificar segun el tamano visible de la pieza
    q=np.round(v/.0008).astype(np.int64); u,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); v=v[ix]; f=inv.reshape(-1)[f]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    if b=='fronda': obj=len(f)
    else: obj=max(36,min(1500,170*d**1.1+26))
    if b in('hoja','fro','hj','tallo','cort'): obj=max(10,{'hoja':16,'fro':40,'hj':4,'tallo':16,'cort':900}[b])
    if d>1.5 and len(f)<700: obj=len(f)          # piezas largas con canto: simplificarlas las deforma
    if len(f)>obj*1.15:
        try: v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_reduction=min(.985,1-obj/len(f)),agg=5)
        except Exception as ex: print('simplify',b,ex)
    if not len(f): continue
    if sol: sV.append(v); sF.append(f+ns); ns+=len(v); sC.append(np.tile(lin(mt),(len(v),1)))
    else: V.append(v); F.append(f+nv); nv+=len(v); col.append(np.tile(lin(mt),(len(v),1))); flg.append(np.full(len(v),1 if tag=='techo' else 0))
V=np.concatenate(V).astype(np.float32); F=np.concatenate(F).astype(np.uint32); col=np.concatenate(col); flg=np.concatenate(flg); print(k,'triangulos',len(F),'solidos',sum(map(len,sF)),flush=True)
at=xatlas.Atlas(); at.add_mesh(V,F); co=xatlas.ChartOptions(); co.max_iterations=1; co.max_cost=8; po=xatlas.PackOptions(); po.resolution=2048; po.padding=2; po.bilinear=True; po.create_image=False; po.bruteForce=False
at.generate(co,po); vm,fi,uv=at[0]; print('atlas',at.width,at.height,'util',round(at.utilization if not hasattr(at.utilization,'__len__') else at.utilization[0],2),'verts',len(vm),flush=True)
# enlaces: linea libre a la altura de los ojos y de la cintura
tm=trimesh.Trimesh(V,F,process=False); ray=trimesh.ray.ray_pyembree.RayMeshIntersector(tm); ns_=list(nod); lk=[]
for i,a in enumerate(ns_):
    for j in range(i+1,len(ns_)):
        p,q=np.array(nod[a][:3]),np.array(nod[ns_[j]][:3]); L=np.linalg.norm(q-p); ok=0
        for z in (0,-.35): d=(q-p)/L; o=p+[0,0,z]; h,_,_=ray.intersects_location([o],[d]); ok+=not len(h) or min(np.linalg.norm(h-o,axis=1))>L
        if ok==2 and L<11: lk.append((i,j,round(float(L),2)))
via=[]
for a,b,x,y in VIA.get(k,[]):
    i,j=ns_.index(a),ns_.index(b); p,q=nod[a],nod[b]; lk=[l for l in lk if {l[0],l[1]}!={i,j}]+[(i,j,round(math.dist(p[:2],(x,y))+math.dist(q[:2],(x,y)),2))]; via.append((i,j,x,y))
if k=='coralina': lk=[l for l in lk if {ns_[l[0]],ns_[l[1]]}!={'cuarto','muelle'}]
# conexo: si algo queda aislado, une por la distancia mas corta
comp=list(range(len(ns_)))
def raiz(x):
    while comp[x]!=x: x=comp[x]
    return x
for i,j,_ in lk: comp[raiz(i)]=raiz(j)
while len({raiz(i) for i in range(len(ns_))})>1:
    c=min((np.linalg.norm(np.subtract(nod[ns_[i]][:2],nod[ns_[j]][:2])),i,j) for i in range(len(ns_)) for j in range(len(ns_)) if raiz(i)!=raiz(j)); lk.append((c[1],c[2],round(float(c[0]),2))); comp[raiz(c[1])]=raiz(c[2]); print('union forzada',ns_[c[1]],ns_[c[2]])
print('enlaces',[(ns_[i],ns_[j]) for i,j,_ in lk])
np.savez_compressed(f'{out}/{k}.npz',V=V[vm],F=fi,uv=uv,col=col[vm],flg=flg[vm],sV=np.concatenate(sV) if sV else np.zeros((0,3)),sF=np.concatenate(sF) if sF else np.zeros((0,3),int),sC=np.concatenate(sC) if sC else np.zeros((0,3)),nod=json.dumps({a:list(v[:4]) for a,v in nod.items()}),lk=np.array(lk),via=json.dumps(via),H=A.H)
