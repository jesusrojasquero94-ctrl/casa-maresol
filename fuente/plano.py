"""Maqueta sin techo: planta cenital para el plano interactivo y vista isometrica."""
import bpy, math, sys
sys.argv=sys.argv[:1]
import apto
from apto import *
apto.build(False,techo=False,ext=False); apto.mundo(False)
for o in list(bpy.data.objects):
    if o.get('tag')=='techo': bpy.data.objects.remove(o)
for l in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(l)
sc=bpy.context.scene
class A: muestras=20; umbral=.03; exposicion=-.35
apto.render_setup(A); sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'
s=[n for n in sc.world.node_tree.nodes if n.type=='TEX_SKY'][0]; s.sun_elevation=math.radians(56); s.sun_rotation=math.radians(-40); s.sun_intensity=.35
def cam(orto,loc,rot,scale=None,lens=50,w=1920,h=1420,out='x.png'):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; c.clip_end=500
    if orto: c.type='ORTHO'; c.ortho_scale=scale
    else: c.lens=lens
    sc.camera=o; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.filepath=out; bpy.ops.render.render(write_still=True); print('LISTO',out,flush=True)
cam(True,(6.25,4.43,30),(0,0,0),scale=13.2,out='../final/planta.png')
t=Vector((6.25,4.2,.6)); p=Vector((-7.5,21.5,17.5)); r=(t-p).to_track_quat('-Z','Y').to_euler()
cam(False,p,r,lens=58,w=2000,h=1400,out='../final/maqueta.png')
