"""Render de las propiedades. python3 render.py casa nodo|planta|previa|todos dia|noche --ancho 4096 --muestras 20 --salida dir"""
import argparse, math, os, sys, time
p=argparse.ArgumentParser(); p.add_argument('casa'); p.add_argument('que'); p.add_argument('luz'); p.add_argument('--ancho',type=int,default=4096); p.add_argument('--muestras',type=int,default=20); p.add_argument('--umbral',type=float,default=.03); p.add_argument('--previa',action='store_true'); p.add_argument('--salida',default='out'); a=p.parse_args(); sys.argv=sys.argv[:1]
import bpy, casas, apto as A
from mathutils import Vector
t0=time.time(); noche=a.luz=='noche'; nodos=casas.construir(a.casa,noche); a.exposicion=0; A.render_setup(a); sc=bpy.context.scene; ex=casas.C[a.casa]['exp']; os.makedirs(a.salida,exist_ok=True); print('construir',round(time.time()-t0,1),len(bpy.data.objects),'objetos',flush=True)
def tirar(nm,w,h):
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.filepath=f'{a.salida}/{a.casa}-{nm}-{a.luz}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('LISTO',a.casa,nm,a.luz,round(time.time()-t),'s',flush=True)
def cam(nm,loc,rot):
    c=bpy.data.cameras.new(nm); o=bpy.data.objects.new(nm,c); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; c.clip_end=20000; c.clip_start=.02; sc.camera=o; return c
def expo(v): e=len(v)>4; sc.view_settings.exposure=ex[(2 if e else 0)+(1 if noche else 0)]
if a.que in('planta',):
    bpy.context.view_layer.update(); sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; P=[o for o in bpy.data.objects if o.type in('MESH','CURVE') and o.name.split('.')[0] in('piso','terr')]; pts=[o.matrix_world@Vector(c) for o in P for c in o.bound_box]
    x0,x1,y0,y1=min(q.x for q in pts)-.4,max(q.x for q in pts)+.4,min(q.y for q in pts)-.4,max(q.y for q in pts)+.4
    for o in bpy.data.objects:
        if o.get('tag') in('techo','lejos') or o.name.split('.')[0] in('fronda','tron','coco','sot','harb','copa','ramg','perl','perv','jz','harc','gui','gub','sue','col','colgante','aro','cab','cb','flo_','far','fb','fc','fr_','ar','arl','arc_','bol','gv','gb','gl','glc','glb','viga','dut','duc','sot','som'): o.visible_camera=False
    c=cam('planta',((x0+x1)/2,(y0+y1)/2,min(2.08,A.H-.02)),(0,0,0)); c.type='ORTHO'; W=x1-x0; Hh=y1-y0; c.ortho_scale=max(W,Hh); sc.view_settings.exposure=ex[1 if noche else 0]-.25; w=2048 if W>=Hh else int(2048*W/Hh); h=int(w*Hh/W); tirar('planta',w//2*2,h//2*2); open(f'{a.salida}/{a.casa}-planta.txt','w').write(f'{x0} {x1} {y0} {y1}')
else:
    for k in (nodos if a.que in('previa','todos') else a.que.split(',')):
        v=nodos[k]; expo(v)
        if a.que=='previa' or a.previa: c=cam(k,v[:3],(math.radians(83),0,-math.radians(v[3]))); c.lens_unit='FOV'; c.angle=math.radians(92); tirar(k,a.ancho,int(a.ancho*.64))
        else: c=cam(k,v[:3],(math.pi/2,0,0)); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; tirar(k,a.ancho,a.ancho//2)
