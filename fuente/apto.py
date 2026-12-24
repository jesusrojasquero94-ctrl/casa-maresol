"""Casa Maresol: apartamento ficticio frente a la bahia de Miami. Modelo original de Qiu Agency.
Uso: python3 apto.py --escena sala --luz dia --ancho 4096 --muestras 64 --salida x.png
"""
import bpy, bmesh, math, random, sys, argparse, time
from mathutils import Vector, Matrix, Euler

R = random.Random(7)
D = bpy.data

# ------------------------------------------------------------------ utilidades
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def link(ob, col=None):
    (col or bpy.context.scene.collection).objects.link(ob); return ob

def mesh(name, verts, faces, mat=None, smooth=False):
    m = D.meshes.new(name); m.from_pydata(verts, [], faces); m.update()
    if mat: m.materials.append(mat)
    if smooth: m.polygons.foreach_set('use_smooth', [True]*len(m.polygons))
    return link(D.objects.new(name, m))

def box(name, x0, x1, y0, y1, z0, z1, mat, bev=0.0, seg=3, tag=None):
    v = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    cx, cy, cz = (x0+x1)/2, (y0+y1)/2, (z0+z1)/2
    v = [(a-cx, b-cy, c-cz) for a,b,c in v]
    f = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o = mesh(name, v, f, mat); o.location = (cx,cy,cz)
    if bev: bevel(o, bev, seg)
    if tag: o['tag'] = tag
    return o

def bevel(o, w, seg=3):
    m = o.modifiers.new('b','BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if seg > 1:
        w2 = o.modifiers.new('wn','WEIGHTED_NORMAL'); w2.keep_sharp = True

def lathe(name, prof, mat, loc=(0,0,0), n=48):
    v, f = [], []
    for (r,z) in prof:
        for i in range(n):
            a = 2*math.pi*i/n; v.append((r*math.cos(a), r*math.sin(a), z))
    for j in range(len(prof)-1):
        for i in range(n):
            k = (i+1)%n; f.append((j*n+i, j*n+k, (j+1)*n+k, (j+1)*n+i))
    if prof[0][0] > 1e-4: f.append(tuple(reversed(range(n))))
    if prof[-1][0] > 1e-4: f.append(tuple((len(prof)-1)*n+i for i in range(n)))
    o = mesh(name, v, f, mat, True); o.location = loc
    e = o.modifiers.new('e','EDGE_SPLIT'); e.split_angle = math.radians(40)
    return o

def cyl(name, r, z0, z1, x, y, mat, n=40, bev=0.0):
    b = min(bev, r*0.5, (z1-z0)*0.45)
    if b: prof = [(r-b,z0),(r-b*.3,z0+b*.3),(r,z0+b),(r,z1-b),(r-b*.3,z1-b*.3),(r-b,z1)]
    else: prof = [(r,z0),(r,z1)]
    return lathe(name, prof, mat, (x,y,0), n)

def tube(name, pts, r, mat, closed=False):
    c = D.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; c.use_fill_caps=True
    s = c.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points, pts): p.co = (*q,1)
    s.use_cyclic_u = closed
    c.materials.append(mat); return link(D.objects.new(name,c))

def cushion(name, sx, sy, sz, loc, mat, rot=(0,0,0), puff=0.35, pinch=0.0, wrinkle=0.006):
    """Cojin blando: caja subdividida con panza y costura."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=9, use_grid_fill=True)
    for v in bm.verts:
        x,y,z = v.co*2
        ex, ey = (1-abs(x)**2.6), (1-abs(y)**2.6)
        bulge = max(ex,0)**.5*max(ey,0)**.5
        h = (1-puff) + puff*bulge
        if pinch: h *= (1-pinch) + pinch*max(bulge,0.02)**.45
        k = 1 - 0.035*abs(z)**4
        # bordes: laterales un poco abombados
        lat = 1+0.03*(1-z*z)
        cornr = 1 - (0.05+0.05*pinch)*(abs(x)*abs(y))**6
        v.co = Vector((x*.5*sx*k*lat*cornr, y*.5*sy*k*lat*cornr, z*.5*sz*h))
    m = D.meshes.new(name); bm.to_mesh(m); bm.free(); m.materials.append(mat)
    m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    o = link(D.objects.new(name,m)); o.location = loc; o.rotation_euler = rot
    b = o.modifiers.new('b','BEVEL'); b.width=min(sx,sy,sz)*.16; b.segments=4; b.limit_method='ANGLE'; b.angle_limit=math.radians(50)
    s = o.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=2
    if wrinkle:
        t = D.textures.new(name+'t','CLOUDS'); t.noise_scale=.28; t.noise_depth=2
        d = o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=wrinkle*2.2; d.texture_coords='GLOBAL'
    return o

def parent(objs, loc, rz=0.0):
    e = link(D.objects.new('grp',None))
    for o in objs: o.parent = e
    e.location = loc; e.rotation_euler = (0,0,rz); return e

# ------------------------------------------------------------------ materiales
class M: pass
def hexc(h, a=1):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(a,)

def new_mat(name):
    m = D.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    t = m.node_tree; t.nodes.clear()
    out = t.nodes.new('ShaderNodeOutputMaterial')
    return m, t, out

def N(t, kind, **kw):
    n = t.nodes.new(kind)
    for k,v in kw.items():
        if k == 'inp':
            for a,b in v.items(): n.inputs[a].default_value = b
        else: setattr(n,k,v)
    return n

def princ(name, col, rough=.5, metal=0, spec=.5, bump=None, sheen=0, coat=0, trans=0, sss=0):
    m,t,out = new_mat(name)
    p = N(t,'ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = hexc(col) if isinstance(col,str) else col
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = spec
    if sheen: p.inputs['Sheen Weight'].default_value = sheen; p.inputs['Sheen Roughness'].default_value=.45
    if coat: p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value=.08
    if trans: p.inputs['Transmission Weight'].default_value = trans
    t.links.new(p.outputs[0], out.inputs[0])
    if bump:
        sc, st, dist = bump
        tc = N(t,'ShaderNodeTexCoord'); no = N(t,'ShaderNodeTexNoise'); no.inputs['Scale'].default_value=sc; no.inputs['Detail'].default_value=4
        b = N(t,'ShaderNodeBump'); b.inputs['Strength'].default_value=st; b.inputs['Distance'].default_value=dist
        t.links.new(tc.outputs['Object'], no.inputs['Vector']); t.links.new(no.outputs[0], b.inputs['Height']); t.links.new(b.outputs[0], p.inputs['Normal'])
    return m

def fabric(name, c1, c2, scale=260, rough=.92, sheen=.35, bump=.35):
    """Tejido: trama fina + variacion amplia de color."""
    m,t,out = new_mat(name); L=t.links.new
    tc = N(t,'ShaderNodeTexCoord')
    w1 = N(t,'ShaderNodeTexWave', wave_type='BANDS', bands_direction='DIAGONAL'); w1.inputs['Scale'].default_value=scale/6; w1.inputs['Distortion'].default_value=1.2
    n1 = N(t,'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=scale; n1.inputs['Detail'].default_value=3
    n2 = N(t,'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=2.2; n2.inputs['Detail'].default_value=3
    mx = N(t,'ShaderNodeMix', data_type='RGBA'); mx.inputs[6].default_value=hexc(c1); mx.inputs[7].default_value=hexc(c2)
    ad = N(t,'ShaderNodeMath', operation='MULTIPLY_ADD'); ad.inputs[1].default_value=.7;
    mu = N(t,'ShaderNodeMath', operation='MULTIPLY'); mu.inputs[1].default_value=.35
    L(tc.outputs['Object'], w1.inputs['Vector']); L(tc.outputs['Object'], n1.inputs['Vector']); L(tc.outputs['Object'], n2.inputs['Vector'])
    L(n2.outputs[0], mu.inputs[0]); L(n1.outputs[0], ad.inputs[0]); L(mu.outputs[0], ad.inputs[2]); L(ad.outputs[0], mx.inputs[0])
    p = N(t,'ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=.2
    p.inputs['Sheen Weight'].default_value=sheen; p.inputs['Sheen Roughness'].default_value=.4
    L(mx.outputs[2], p.inputs['Base Color'])
    b = N(t,'ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.004
    L(n1.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal']); L(p.outputs[0], out.inputs[0])
    return m

def wood(name, c1, c2, axis='X', scale=1.0, rough=.42):
    m,t,out = new_mat(name); L=t.links.new
    tc=N(t,'ShaderNodeTexCoord'); mp=N(t,'ShaderNodeMapping')
    s={'X':(1.1,13,13),'Y':(13,1.1,13),'Z':(13,13,1.1)}[axis]; mp.inputs['Scale'].default_value=tuple(q*scale for q in s)
    n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.1; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.62; n.inputs['Distortion'].default_value=.9
    r=N(t,'ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.72
    r.color_ramp.elements[0].color=hexc(c2); r.color_ramp.elements[1].color=hexc(c1)
    p=N(t,'ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=rough
    b=N(t,'ShaderNodeBump'); b.inputs['Strength'].default_value=.12; b.inputs['Distance'].default_value=.003
    L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector']); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color'])
    L(n.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); L(p.outputs[0],out.inputs[0]); return m

def terrazzo(name, base, chips, scale=42, rough=.16):
    m,t,out = new_mat(name); L=t.links.new
    geo=N(t,'ShaderNodeNewGeometry')
    v=N(t,'ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=scale; v.inputs['Randomness'].default_value=1
    v2=N(t,'ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value=scale*2.6
    r=N(t,'ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'
    cols=[base]+chips; e=r.color_ramp.elements
    e[0].position=0; e[0].color=hexc(base); e[1].position=.42; e[1].color=hexc(chips[0])
    for i,c in enumerate(chips[1:]):
        q=e.new(.42+.58*(i+1)/len(chips)); q.color=hexc(c)
    sep=N(t,'ShaderNodeSeparateColor'); lt=N(t,'ShaderNodeMath',operation='LESS_THAN'); lt.inputs[1].default_value=.36
    mx=N(t,'ShaderNodeMix',data_type='RGBA'); mx.inputs[6].default_value=hexc(base)
    r2=N(t,'ShaderNodeValToRGB'); r2.color_ramp.interpolation='CONSTANT'
    for i,(pos,c) in enumerate([(0,base),(.6,chips[-1]),(.82,chips[1])]):
        if i<2: r2.color_ramp.elements[i].position=pos; r2.color_ramp.elements[i].color=hexc(c)
        else: r2.color_ramp.elements.new(pos).color=hexc(c)
    sep2=N(t,'ShaderNodeSeparateColor'); lt2=N(t,'ShaderNodeMath',operation='LESS_THAN'); lt2.inputs[1].default_value=.3
    mx2=N(t,'ShaderNodeMix',data_type='RGBA')
    L(geo.outputs['Position'],v.inputs['Vector']); L(geo.outputs['Position'],v2.inputs['Vector'])
    L(v.outputs['Color'],sep.inputs[0]); L(sep.outputs[0],r.inputs[0]); L(v.outputs['Distance'],lt.inputs[0])
    L(v2.outputs['Color'],sep2.inputs[0]); L(sep2.outputs[1],r2.inputs[0]); L(v2.outputs['Distance'],lt2.inputs[0])
    mxb=N(t,'ShaderNodeMix',data_type='RGBA'); mxb.inputs[6].default_value=hexc(base)
    L(lt2.outputs[0],mxb.inputs[0]); L(r2.outputs[0],mxb.inputs[7])
    L(lt.outputs[0],mx.inputs[0]); L(mxb.outputs[2],mx.inputs[6]); L(r.outputs[0],mx.inputs[7])
    p=N(t,'ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=.5
    L(mx.outputs[2],p.inputs['Base Color'])
    n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.4; n.inputs['Detail'].default_value=5
    mr=N(t,'ShaderNodeMapRange'); mr.inputs['To Min'].default_value=rough*.75; mr.inputs['To Max'].default_value=rough*1.6
    L(geo.outputs['Position'],n.inputs['Vector']); L(n.outputs[0],mr.inputs[0]); L(mr.outputs[0],p.inputs['Roughness'])
    L(p.outputs[0],out.inputs[0]); return m

def marble(name, base, vein, vein2, scale=1.3, rough=.12, th=.045):
    m,t,out=new_mat(name); L=t.links.new
    geo=N(t,'ShaderNodeNewGeometry')
    n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.55; n.inputs['Distortion'].default_value=1.4
    a=N(t,'ShaderNodeMath',operation='SUBTRACT'); a.inputs[1].default_value=.5; b=N(t,'ShaderNodeMath',operation='ABSOLUTE')
    r=N(t,'ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=hexc(vein); e[1].position=th*2.4; e[1].color=hexc(base); q=e.new(th*.8); q.color=hexc(vein2)
    p=N(t,'ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=rough
    L(geo.outputs['Position'],n.inputs['Vector']); L(n.outputs[0],a.inputs[0]); L(a.outputs[0],b.inputs[0]); L(b.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color']); L(p.outputs[0],out.inputs[0]); return m

def tiles(name, c1, c2, grout, w, h, rough=.12, offset=0.0, axes='XZ', bump=.4):
    """Azulejo tipo zellige: cada pieza con su tono y su inclinacion."""
    m,t,out=new_mat(name); L=t.links.new
    geo=N(t,'ShaderNodeNewGeometry'); sp=N(t,'ShaderNodeSeparateXYZ'); cb=N(t,'ShaderNodeCombineXYZ')
    L(geo.outputs['Position'],sp.inputs[0]); L(sp.outputs[axes[0]],cb.inputs[0]); L(sp.outputs[axes[1]],cb.inputs[1])
    b=N(t,'ShaderNodeTexBrick'); b.offset=offset; b.squash=1
    b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=w; b.inputs['Row Height'].default_value=h; b.inputs['Mortar Size'].default_value=.0016; b.inputs['Mortar Smooth'].default_value=.3
    b.inputs['Color1'].default_value=hexc(c1); b.inputs['Color2'].default_value=hexc(c2); b.inputs['Mortar'].default_value=hexc(grout)
    L(cb.outputs[0],b.inputs['Vector'])
    n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; n.inputs['Detail'].default_value=2; L(geo.outputs['Position'],n.inputs['Vector'])
    p=N(t,'ShaderNodeBsdfPrincipled'); L(b.outputs['Color'],p.inputs['Base Color'])
    mr=N(t,'ShaderNodeMapRange'); mr.inputs['To Min'].default_value=rough; mr.inputs['To Max'].default_value=.8; L(b.outputs['Fac'],mr.inputs[0]); L(mr.outputs[0],p.inputs['Roughness'])
    bu=N(t,'ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.004; bu.invert=True; L(b.outputs['Fac'],bu.inputs['Height'])
    bn=N(t,'ShaderNodeBump'); bn.inputs['Strength'].default_value=.18; bn.inputs['Distance'].default_value=.01; L(n.outputs[0],bn.inputs['Height']); L(bu.outputs[0],bn.inputs['Normal'])
    L(bn.outputs[0],p.inputs['Normal']); L(p.outputs[0],out.inputs[0]); return m

def emis(name, col, s):
    m,t,out=new_mat(name); e=N(t,'ShaderNodeEmission'); e.inputs[0].default_value=hexc(col); e.inputs[1].default_value=s; t.links.new(e.outputs[0],out.inputs[0])
    if name in ('led','down'): m.cycles.emission_sampling='NONE'
    return m

def schlick(t,f0,k):
    """Reflejo segun el angulo, solo en la cara de entrada (evita el circulo de reflexion total)."""
    L=t.links.new; g=N(t,'ShaderNodeNewGeometry'); d=N(t,'ShaderNodeVectorMath',operation='DOT_PRODUCT'); L(g.outputs['Incoming'],d.inputs[0]); L(g.outputs['Normal'],d.inputs[1])
    a=N(t,'ShaderNodeMath',operation='ABSOLUTE'); L(d.outputs['Value'],a.inputs[0]); i=N(t,'ShaderNodeMath',operation='SUBTRACT'); i.inputs[0].default_value=1; L(a.outputs[0],i.inputs[1]); p=N(t,'ShaderNodeMath',operation='POWER'); p.inputs[1].default_value=5; L(i.outputs[0],p.inputs[0])
    m=N(t,'ShaderNodeMath',operation='MULTIPLY_ADD'); m.inputs[1].default_value=k; m.inputs[2].default_value=f0; L(p.outputs[0],m.inputs[0]); b=N(t,'ShaderNodeMath',operation='SUBTRACT'); b.inputs[0].default_value=1; L(g.outputs['Backfacing'],b.inputs[1]); q=N(t,'ShaderNodeMath',operation='MULTIPLY'); L(m.outputs[0],q.inputs[0]); L(b.outputs[0],q.inputs[1]); return q.outputs[0]

def window_glass(name, tint):
    """Vidrio arquitectonico: deja pasar toda la luz y solo para la camara oscurece el exterior (como una pelicula solar)."""
    m,t,out=new_mat(name); L=t.links.new
    tr=N(t,'ShaderNodeBsdfTransparent'); gl=N(t,'ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.0; gl.inputs[0].default_value=(1,1,1,1)
    lp=N(t,'ShaderNodeLightPath'); mxc=N(t,'ShaderNodeMix',data_type='RGBA'); mxc.inputs[6].default_value=(.97,.98,.98,1); mxc.inputs[7].default_value=(tint*.98,tint,tint*1.0,1)
    L(lp.outputs['Is Camera Ray'],mxc.inputs[0]); L(mxc.outputs[2],tr.inputs[0])
    fr=schlick(t,.045,.75)
    mu=N(t,'ShaderNodeMath',operation='MULTIPLY'); L(fr,mu.inputs[0]); L(lp.outputs['Is Camera Ray'],mu.inputs[1])
    ms=N(t,'ShaderNodeMixShader'); L(mu.outputs[0],ms.inputs[0]); L(tr.outputs[0],ms.inputs[1]); L(gl.outputs[0],ms.inputs[2]); L(ms.outputs[0],out.inputs[0]); return m

def sheer(name, col, dens=.55):
    m,t,out=new_mat(name); L=t.links.new
    a=N(t,'ShaderNodeBsdfDiffuse'); a.inputs[0].default_value=hexc(col); b=N(t,'ShaderNodeBsdfTranslucent'); b.inputs[0].default_value=hexc(col)
    c=N(t,'ShaderNodeBsdfTransparent'); m1=N(t,'ShaderNodeMixShader'); m1.inputs[0].default_value=.55; m2=N(t,'ShaderNodeMixShader'); m2.inputs[0].default_value=dens
    L(a.outputs[0],m1.inputs[1]); L(b.outputs[0],m1.inputs[2]); L(c.outputs[0],m2.inputs[1]); L(m1.outputs[0],m2.inputs[2]); L(m2.outputs[0],out.inputs[0]); return m

def leafmat(name, c1, c2):
    m,t,out=new_mat(name); L=t.links.new
    oi=N(t,'ShaderNodeObjectInfo'); tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=5; L(tc.outputs['Object'],n.inputs['Vector'])
    mx=N(t,'ShaderNodeMix',data_type='RGBA'); mx.inputs[6].default_value=hexc(c1); mx.inputs[7].default_value=hexc(c2); L(n.outputs[0],mx.inputs[0])
    p=N(t,'ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=.38; L(mx.outputs[2],p.inputs['Base Color'])
    tl=N(t,'ShaderNodeBsdfTranslucent'); L(mx.outputs[2],tl.inputs[0]); ms=N(t,'ShaderNodeMixShader'); ms.inputs[0].default_value=.28
    L(p.outputs[0],ms.inputs[1]); L(tl.outputs[0],ms.inputs[2]); L(ms.outputs[0],out.inputs[0]); return m

def rugmat(name):
    """Alfombra crema con arcos coral y verde mar."""
    m,t,out=new_mat(name); L=t.links.new
    tc=N(t,'ShaderNodeTexCoord'); sp=N(t,'ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0])
    w=N(t,'ShaderNodeTexWave',wave_type='RINGS',rings_direction='Z',wave_profile='SAW'); mp=N(t,'ShaderNodeMapping'); mp.inputs['Location'].default_value=(1.55,1.1,0); w.inputs['Scale'].default_value=.62; w.inputs['Distortion'].default_value=0
    L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],w.inputs['Vector'])
    r=N(t,'ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements
    e[0].position=0; e[0].color=hexc('EDE6D8'); e[1].position=.55; e[1].color=hexc('E8836B')
    for p_,c in [(.68,'EDE6D8'),(.78,'2F6F68'),(.84,'EDE6D8')]: e.new(p_).color=hexc(c)
    L(w.outputs[0],r.inputs[0])
    n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=170; n.inputs['Detail'].default_value=3; L(tc.outputs['Object'],n.inputs['Vector'])
    p=N(t,'ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=.95; p.inputs['Sheen Weight'].default_value=.3; L(r.outputs[0],p.inputs['Base Color'])
    b=N(t,'ShaderNodeBump'); b.inputs['Strength'].default_value=.8; b.inputs['Distance'].default_value=.008; L(n.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); L(p.outputs[0],out.inputs[0]); return m

def artmat(name, kind):
    """Cuadros abstractos originales hechos con formas procedurales."""
    m,t,out=new_mat(name); L=t.links.new
    tc=N(t,'ShaderNodeTexCoord'); v=N(t,'ShaderNodeTexVoronoi'); v.feature='SMOOTH_F1'; v.inputs['Scale'].default_value={0:1.7,1:2.4,2:1.2}[kind]; v.inputs['Smoothness'].default_value=.0
    n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.5; n.inputs['Distortion'].default_value=.6
    mp=N(t,'ShaderNodeMapping'); mp.inputs['Location'].default_value=(kind*3.1,kind*1.7,0)
    L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector'])
    r=N(t,'ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements
    pal=[['F3EBDD','E8836B','F2C879','2F6F68','17373A'],['F3EBDD','2F6F68','9CC7BD','E8836B','F3EBDD'],['F3EBDD','F2B9A5','E8836B','2F6F68','F2C879']][kind]
    e[0].position=0; e[0].color=hexc(pal[0]); e[1].position=.42; e[1].color=hexc(pal[1])
    for q,c in zip((.5,.57,.65),pal[2:]): e.new(q).color=hexc(c)
    L(n.outputs[0],r.inputs[0]); p=N(t,'ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=.75; L(r.outputs[0],p.inputs['Base Color'])
    n2=N(t,'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=90; b=N(t,'ShaderNodeBump'); b.inputs['Strength'].default_value=.25; b.inputs['Distance'].default_value=.003
    L(tc.outputs['Object'],n2.inputs['Vector']); L(n2.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); L(p.outputs[0],out.inputs[0]); return m

def make_mats(noche):
    M.wall=princ('wall','F1ECE3',.86,bump=(38,.05,.004)); M.ceil=princ('ceil','F6F3EC',.92)
    M.accent=princ('accent','2C6660',.8,bump=(30,.07,.004)); M.coral=princ('coral','E08A74',.82,bump=(30,.07,.004))
    M.trim=princ('trim','F7F4EE',.45); M.black=princ('blk','1B1D1D',.38); M.frame=princ('frame','2A2C2B',.35,metal=.6)
    M.brass=princ('brass','C79A4B',.24,metal=1); M.chrome=princ('chrome','D8DADA',.12,metal=1)
    M.floor=terrazzo('terrazzo','E9E3D7',['CFC3AF','6E9C93','E3A08D','A9A294','3F6E68'])
    M.floorbath=terrazzo('terrazzob','E7E9E3',['B9C9C1','4F8179','DDBFB0','9AA69F','2F5A55'],scale=60)
    M.deck=tiles('deck','CDBFA8','D8CDB9','A79C89',.6,.6,rough=.55,axes='XY',bump=.5)
    M.oak=wood('oak','C99B68','A8743F','Z'); M.oakx=wood('oakx','C99B68','A8743F','X'); M.oaky=wood('oaky','C99B68','A8743F','Y')
    M.walnut=wood('walnut','7A4E30','4A2C1A','X',rough=.36); M.walnuty=wood('walnuty','7A4E30','4A2C1A','Y',rough=.36); M.walnutz=wood('walnutz','7A4E30','4A2C1A','Z',rough=.36)
    M.zel=tiles('zel','2D6A62','3F857B','D8D2C4',.065,.195,rough=.09,axes='XZ'); M.zely=tiles('zely','2D6A62','3F857B','D8D2C4',.065,.195,rough=.09,axes='YZ')
    M.back=tiles('back','F0E9DC','E4DAC8','CFC5B2',.1,.1,rough=.1,axes='XZ')
    M.bath=tiles('bath','E9A492','F0B8A6','F0E4DA',.075,.15,rough=.1,axes='XZ',offset=.5); M.bathy=tiles('bathy','E9A492','F0B8A6','F0E4DA',.075,.15,rough=.1,axes='YZ',offset=.5)
    M.stone=marble('stone','EFEAE1','A99B86','D9CDBA'); M.green=marble('green','23483F','D5DDCF','5C8374',scale=1.7,th=.03)
    M.sofa=fabric('sofa','2F6A63','24544E'); M.boucle=fabric('boucle','EFE7DA','D9CFBF',scale=120,bump=.9); M.coralf=fabric('coralf','E58B74','D3745D'); M.cream=fabric('cream','F2ECE0','E2D9C8')
    M.linen=fabric('linen','F4F0E8','E9E3D8',scale=320,bump=.2,sheen=.15); M.sage=fabric('sage','9FBDB2','86A89C'); M.mustard=fabric('mustard','E2B45C','CE9C40')
    M.throw=fabric('throw','E08A74','EBA691',scale=90,bump=.9)
    M.rug=rugmat('rug'); M.rug2=fabric('rug2','E6DECF','D5CAB7',scale=90,bump=1.0); M.towel=fabric('towel','F5F1E9','E8E1D5',scale=140,bump=.9)
    M.cane=wood('cane','D9B47C','BE9156','Z',scale=2.2,rough=.5)
    M.terra=princ('terra','C9795B',.8,bump=(40,.2,.004)); M.ceram=princ('ceram','EDE7DB',.32,bump=(14,.08,.006)); M.ceramg=princ('ceramg','3B7A71',.12,coat=.5); M.ceramc=princ('ceramc','E48A72',.2,coat=.4)
    M.porc=princ('porc','F7F6F2',.06,coat=.6); M.mirror=princ('mirror','F5F7F7',.01,metal=1)
    M.leaf=leafmat('leaf','2E5B2C','5F8F45'); M.leaf2=leafmat('leaf2','1F4A2B','3E7546'); M.trunk=princ('trunk','7A6248',.9,bump=(30,.6,.01)); M.soil=princ('soil','2B211A',.98)
    M.glass=window_glass('glass',.95 if noche else .58); M.rail=window_glass('rail',.94); M.shower=window_glass('shower',.95)
    M.sheer=sheer('sheer','F7F3EA',.5)
    M.lemon=princ('lemon','F0C531',.38,bump=(60,.15,.003)); M.orange=princ('orange','EA8A2B',.42,bump=(70,.2,.003))
    M.screen=princ('screen','0B0D0E',.08,coat=.3)
    M.bulb=emis('bulb','FFD9A6',26 if noche else 5); M.shade=sheer('shade','F6E7CD',.93); M.led=emis('led','FFD3A0',9 if noche else 2.4); M.down=emis('down','FFDDB3',30 if noche else 7)
    M.bookc=[princ('bk%d'%i,c,.7) for i,c in enumerate(['E8836B','2F6F68','F3EBDD','E2B45C','17373A','C9D8CF','B9573F'])]
    M.pages=princ('pages','EFE8D8',.9)

# ------------------------------------------------------------------ mobiliario
H=2.85
def arch_shell(techo=True):
    X0,X1,Y1=0,12.5,6.6; w=.14
    fl=box('piso',X0-.15,X1+.15,-.15,Y1+.05,-.12,0,M.floor); fb=box('pisob',8.0,X1,0,2.5,0,.006,M.floorbath)
    if techo:
        c=box('techo',X0-.15,X1+.15,-.15,Y1+.05,H,H+.12,M.ceil,tag='techo')
        # plafon perimetral con luz indirecta (sala)
        for a in [(.0,8,0,.42),(.0,8,Y1-.42,Y1),(0,.42,.42,Y1-.42),(7.58,8,.42,Y1-.42)]:
            box('plafon',*a,H-.16,H-.005,M.ceil,.02,2,tag='techo')
        for a in [((.45,H-.05,.44),(7.55,.44)),]: pass
        for x0,x1,y0,y1 in [(.44,7.56,.43,.455),(.44,7.56,Y1-.455,Y1-.43),(.43,.455,.44,Y1-.44),(7.545,7.57,.44,Y1-.44)]:
            box('led',x0,x1,y0,y1,H-.05,H-.03,M.led,tag='techo')
    # muros
    box('muroO',-w,0,-w,Y1,0,H,M.wall); box('muroE',X1,X1+w,-w,Y1,0,H,M.wall)
    box('muroS1',0,6.45,-w,0,0,H,M.wall); box('muroS2',7.4,8,-w,0,0,H,M.wall); box('muroS3',6.45,7.4,-w,0,2.3,H,M.wall); box('muroS4',8,X1,-w,0,0,H,M.bath)
    # tabique sala / cuarto con puerta
    box('t1',7.94,8.06,0,2.62,0,H,M.wall); box('t2',7.94,8.06,3.56,Y1,0,H,M.wall); box('t3',7.94,8.06,2.62,3.56,2.3,H,M.wall)
    # bano / cuarto
    box('b1',8.06,8.6,2.5,2.62,0,H,M.wall); box('b2',9.45,X1,2.5,2.62,0,H,M.wall); box('b3',8.6,9.45,2.5,2.62,2.3,H,M.wall)
    box('zb1',8.061,8.075,0,2.5,0,H,M.wall); box('zb2',12.485,X1-.0005,0,2.5,0,H,M.bathy)
    box('nich',8.075,8.6,2.488,2.5,0,H,M.wall)
    # pared de acento detras de la cama
    box('acento',X1-.02,X1-.001,2.62,Y1,0,H,M.accent)
    # zocalos
    for a in [(0,.015,.7,Y1),(7.925,7.94,3.62,Y1),(7.925,7.94,0,2.56),(12.465,12.48,2.62,Y1),(8.06,8.075,3.62,Y1)]: box('zoc',*a,0,.09,M.trim,.004,2)
    for a in [(4.5,6.39,0,.015),(7.46,7.94,0,.015),(9.5,X1,2.62,2.635)]: box('zoc',*a,0,.09,M.trim,.004,2)
    # marcos de puerta
    def jamb(x0,x1,y0,y1,vert):
        t=.05
        if vert=='x':
            for yy in (y0,y1): box('mrc',x0-.015,x1+.015,yy-t/2,yy+t/2,0,2.33,M.oak,.006,2)
            box('mrc',x0-.015,x1+.015,y0-t/2,y1+t/2,2.28,2.33,M.oaky,.006,2)
        else:
            for xx in (x0,x1): box('mrc',xx-t/2,xx+t/2,y0-.015,y1+.015,0,2.33,M.oak,.006,2)
            box('mrc',x0-t/2,x1+t/2,y0-.015,y1+.015,2.28,2.33,M.oakx,.006,2)
    jamb(7.94,8.06,2.62,3.56,'x'); jamb(8.6,9.45,2.5,2.62,'y'); jamb(6.45,7.4,-w,0,'y')
    # puerta de entrada
    box('puerta',6.475,7.375,-.1,-.05,.005,2.28,M.walnutz,.004,2); cyl('pomo',.012,.98,1.16,7.28,-.012,M.brass); box('pomo2',7.272,7.288,-.06,-.012,1.0,1.015,M.brass); box('pomo3',7.272,7.288,-.06,-.012,1.125,1.14,M.brass)
    for i in range(1,6): box('ranura',6.475+i*.15,6.475+i*.15+.006,-.052,-.0495,.02,2.27,M.black)
    # ventanal: sala (4 hojas) y cuarto (2 hojas)
    def ventanal(x0,x1,n):
        y=Y1; z1=2.62
        box('dintel',x0,x1,y-.05,y+.09,z1,H,M.wall)
        box('riel',x0,x1,y-.04,y+.08,0,.03,M.frame); box('rielt',x0,x1,y-.04,y+.08,z1-.05,z1,M.frame)
        s=(x1-x0)/n
        for i in range(n+1): box('mont',x0+i*s-.022,x0+i*s+.022,y-.03,y+.07,0,z1,M.frame,.004,2)
        for i in range(n): box('vid',x0+i*s+.02,x0+(i+1)*s-.02,y+.018,y+.022,.03,z1-.05,M.glass)
    ventanal(0,7.94,4); ventanal(8.06,X1,3)
    # terraza
    box('terr',-.15,X1+.15,Y1+.05,9.0,-.14,-.02,M.deck); box('terrt',-.15,X1+.15,Y1+.05,9.0,H+.0,H+.2,M.ceil,tag='techo')
    box('terrl1',-.3,-.15,-.15,9.0,-.14,H+.2,M.trim); box('terrl2',X1+.15,X1+.3,-.15,9.0,-.14,H+.2,M.trim)
    box('bar',-.15,X1+.15,8.88,8.93,1.03,1.07,M.brass,.008,2); box('barb',-.15,X1+.15,8.87,8.94,-.02,.04,M.frame)
    for i in range(6):
        a=-.15+i*(X1+.3)/6; box('rv',a+.01,a+(X1+.3)/6-.01,8.9,8.91,.04,1.03,M.rail)

def cortina(x0,x1,y,mat,ondas=None,z0=.015,z1=2.72):
    n=int((x1-x0)*90); ond=ondas or (x1-x0)*9; v,f=[],[]; nz=14
    ph=R.random()*6
    for j in range(nz+1):
        z=z0+(z1-z0)*j/nz; am=.045*(1-.35*j/nz)
        for i in range(n+1):
            u=i/n; x=x0+(x1-x0)*u; v.append((x+.012*math.sin(u*ond*4+j*.3),y+am*math.sin(u*ond*2*math.pi+ph+.25*math.sin(j*.5+u*9))+.01*math.sin(u*31+j),z))
    for j in range(nz):
        for i in range(n): a=j*(n+1)+i; f.append((a,a+1,a+n+2,a+n+1))
    return mesh('cort',v,f,mat,True)

def leaf_mesh(L,W,curl,droop,seg=9,split=False):
    v,f=[],[]
    for i in range(seg+1):
        u=i/seg; w=W*math.sin(math.pi*min(1,u*.96+.04)**.75)*(1-.25*u); y=L*u*math.cos(droop*u*.9); z=-L*.5*droop*u*u+0
        for s in (-1,-.5,0,.5,1): v.append((s*w/2,y,z+abs(s)*curl*w))
    for i in range(seg):
        for k in range(4): a=i*5+k; f.append((a,a+1,a+6,a+5))
    return v,f

def monstera(x,y,z,h,n=13,mat=None,pot=None,pr=.19,ph=.36,big=1.0):
    if pot: maceta(x,y,z,pr,ph,pot); z+=ph*.92
    for i in range(n):
        a=i*2.4+R.random()*.4; hh=h*(.45+.55*(i/n))*(.85+.3*R.random()); lean=.18+.32*(1-i/n)
        top=Vector((x+math.cos(a)*lean*h*.6,y+math.sin(a)*lean*h*.6,z+hh))
        pts=[Vector((x+R.uniform(-.03,.03),y+R.uniform(-.03,.03),z)),Vector((x,y,z)).lerp(top,.5)+Vector((0,0,hh*.09)),top]
        sm=[]
        for k in range(9):
            u=k/8; sm.append(tuple(pts[0]*(1-u)**2+pts[1]*2*u*(1-u)+pts[2]*u*u))
        tube('tallo',sm,.006*big,mat or M.leaf)
        L=(.3+.16*R.random())*big; v,f=leaf_mesh(L,L*.78,.16,.9)
        o=mesh('hoja',v,f,mat or M.leaf,True); o.location=top; o.rotation_euler=(R.uniform(-.35,.15),R.uniform(-.25,.25),a-math.pi/2)
        o.modifiers.new('s','SUBSURF').render_levels=1

def palma(x,y,z,h,n=11,pot=None,pr=.22,ph=.42,L=.95):
    if pot: maceta(x,y,z,pr,ph,pot); z+=ph*.92
    for s in range(3):
        sx,sy=x+R.uniform(-.06,.06),y+R.uniform(-.06,.06); sh=h*(.55+.25*s/2)
        tube('tr',[(sx,sy,z),(sx+R.uniform(-.03,.03),sy+R.uniform(-.03,.03),z+sh*.5)],.013,M.trunk)
        for i in range(n//2+1):
            a=i*2*math.pi/(n//2+1)+s+R.random()*.5; el=R.uniform(.55,1.25); LL=L*R.uniform(.75,1.1); pts=[]
            for k in range(15):
                u=k/14; r=LL*u*math.cos(el*(1-.75*u)); zz=LL*(math.sin(el)*u-.62*u*u)
                pts.append(Vector((sx+math.cos(a)*r,sy+math.sin(a)*r,z+sh*.5+zz)))
            tube('raq',[tuple(p) for p in pts],.0045,M.leaf2)
            v,f=[],[]
            for k in range(2,15):
                p=pts[k]; d=(pts[k]-pts[k-1]).normalized(); side=d.cross(Vector((0,0,1))).normalized(); fl=.26*LL*math.sin(math.pi*(k/14)**.7*.93)+.03
                for sg in (-1,1):
                    tip=p+side*sg*fl+d*fl*.55-Vector((0,0,fl*.32)); mid=p.lerp(tip,.45)+Vector((0,0,.012)); w=d*.013
                    b=len(v); v+= [tuple(p),tuple(mid-w),tuple(tip),tuple(mid+w)]; f.append((b,b+1,b+2,b+3))
            mesh('fro',v,f,M.leaf2,True)

def maceta(x,y,z,r,h,mat):
    lathe('mac',[(r*.72,0),(r*.8,.01),(r,h*.92),(r*1.03,h*.94),(r*1.03,h),(r*.93,h),(r*.9,h*.9),(0,h*.9)],mat,(x,y,z)); cyl('tierra',r*.89,z+h*.86,z+h*.905,x,y,M.soil)

def jarron(x,y,z,k,mat,s=1.0):
    P={0:[(.05,0),(.09,.04),(.115,.12),(.1,.2),(.045,.27),(.04,.3),(.05,.32),(.042,.32),(.03,.28)],1:[(.06,0),(.075,.02),(.07,.18),(.085,.3),(.08,.3),(.062,.18),(.06,.03)],2:[(.07,0),(.13,.05),(.15,.11),(.12,.17),(.06,.2),(.055,.21),(.05,.2)]}[k]
    return lathe('jar',[(a*s,b*s) for a,b in P],mat,(x,y,z))

def ramas(x,y,z,h,n=7,mat=None):
    for i in range(n):
        a=R.random()*6.28; r=R.uniform(.08,.3)*h; pts=[(x+math.cos(a)*r*u**1.6,y+math.sin(a)*r*u**1.6,z+h*u*(1-.12*u)) for u in [k/8 for k in range(9)]]
        tube('ram',pts,.0028,M.trunk)
        for k in range(3,9):
            for sg in (-1,1):
                v,f=leaf_mesh(.075*h/.5,.034*h/.5,.2,.5,4); o=mesh('hj',v,f,mat or M.leaf,True); o.location=pts[k]; o.rotation_euler=(R.uniform(-.2,.6),R.uniform(-.4,.4),a+sg*1.1-1.57)

def libros(x,y,z,n,horizontal=True,rz=0.0):
    zz=z
    for i in range(n):
        w,d,t=R.uniform(.2,.27),R.uniform(.15,.2),R.uniform(.018,.034); m=R.choice(M.bookc)
        a=box('lib',-w/2,w/2,-d/2,d/2,0,t,m,.002,2); b=box('pag',-w/2+.004,w/2+.0008,-d/2+.004,d/2-.004,.003,t-.003,M.pages)
        a.location.z=t/2; g=parent([a,b],(x+R.uniform(-.008,.008),y+R.uniform(-.008,.008),zz),rz+R.uniform(-.14,.14)); zz+=t
    return zz

def libros_v(x0,x1,y,z):
    x=x0
    while x<x1-.03:
        t=R.uniform(.018,.04); h=R.uniform(.19,.28); d=R.uniform(.14,.18); box('libv',x,x+t,y-d/2,y+d/2,z,z+h,R.choice(M.bookc),.002,2); x+=t+.001

def sofa(x,y,rz,L=2.45,mat=None,cojines=True):
    m=mat or M.sofa; o=[]; Dp=.98
    o.append(box('sb',-L/2,L/2,-Dp/2,Dp/2,.12,.3,m,.045,5))
    o.append(box('sba',-L/2,L/2,Dp/2-.2,Dp/2,.3,.74,m,.085,6))
    for s in (-1,1): o.append(box('sbr',s*L/2-(.2 if s>0 else 0),s*L/2+(.2 if s<0 else 0),-Dp/2,Dp/2,.3,.58,m,.085,6))
    n=3 if L>2.2 else 2; w=(L-.42)/n
    for i in range(n):
        cx=-L/2+.21+w*(i+.5); o.append(cushion('asi',w*.995,.76,.2,(cx,-.1,.39),m,puff=.22)); o.append(cushion('esp',w*.98,.2,.46,(cx,.2,.68),m,rot=(-.16,0,0),puff=.12))
    for a in (-1,1):
        for b in (-1,1): o.append(cyl('pt',.022,0,.13,a*(L/2-.12),b*(Dp/2-.12),M.brass,20))
    if cojines:
        for cx,mt,rz2,sz in [(-L/2+.42,M.coralf,.25,.5),(-L/2+.78,M.cream,-.1,.44),(L/2-.42,M.mustard,-.3,.48)]:
            o.append(cushion('coj',sz,sz,.17,(cx,.03,.73),mt,rot=(1.22,0,rz2),puff=.75,pinch=.7))
    return parent(o,(x,y,0),rz)

def butaca(x,y,rz,mat=None):
    """Butaca de cana con asiento boucle."""
    m=mat or M.boucle; o=[]
    o.append(cushion('ba',.66,.64,.17,(0,-.02,.4),m,puff=.25)); o.append(cushion('bb',.62,.17,.5,(0,.29,.68),m,rot=(-.24,0,0),puff=.3))
    for s in (-1,1):
        X=s*.36
        o.append(tube('bm',[(X,-.33,0),(X,-.33,.56),(X,-.3,.6),(X,-.2,.61),(X,.28,.6),(X,.36,.56),(X,.41,0)],.019,M.cane))
        o.append(tube('bm2',[(X,-.33,.28),(X,.385,.28)],.014,M.cane))
        for k in range(8): o.append(tube('bv',[(X,-.27+k*.085,.28),(X,-.27+k*.085,.6)],.005,M.cane))
    for yy,zz in ((-.33,.28),(.385,.28)): o.append(tube('bt',[(-.36,yy,zz),(.36,yy,zz)],.016,M.cane))
    o.append(tube('bt2',[(-.36,.37,.56),(-.36,.47,.93),(.36,.47,.93),(.36,.37,.56)],.017,M.cane))
    return parent(o,(x,y,0),rz)

def silla(x,y,rz,mat=None):
    o=[cushion('sa',.47,.46,.075,(0,0,.455),mat or M.coralf,puff=.35)]; o.append(box('sba',-.23,.23,-.22,.22,.4,.425,M.walnut,.01,2))
    for a in (-1,1):
        o.append(tube('sp',[(a*.2,-.19,.41),(a*.225,-.225,0)],.015,M.walnutz)); o.append(tube('sp',[(a*.2,.19,.0),(a*.2,.2,.45),(a*.205,.245,.8)],.015,M.walnutz))
    pts=[]
    for k in range(13):
        u=-1+2*k/12; pts.append((u*.235,.255-.05*(u*u)+.02,.8))
    v,f=[],[]
    for (px,py,pz) in pts: v+=[(px,py-.012,.66),(px,py-.012,.83),(px,py+.012,.83),(px,py+.012,.66)]
    for i in range(12):
        for k in range(4): a=i*4+k; b=i*4+(k+1)%4; f.append((a,b,b+4,a+4))
    f+= [(3,2,1,0),(48,49,50,51)]
    r=mesh('resp',v,f,M.walnut); bevel(r,.008,3); o.append(r); return parent(o,(x,y,0),rz)

def banqueta(x,y,rz=0):
    o=[cushion('bqa',.4,.38,.09,(0,0,.67),M.coralf,puff=.35)]
    for a in (-1,1):
        for b in (-1,1): o.append(tube('bqp',[(a*.15,b*.14,.63),(a*.2,b*.19,0)],.012,M.brass))
    c=[(.185*a,.175*b,.22) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]; o.append(tube('bqr',c,.009,M.brass,True))
    o.append(tube('bqres',[(-.18,.17,.66),(-.19,.21,.86),(0,.235,.88),(.19,.21,.86),(.18,.17,.66)],.013,M.brass)); return parent(o,(x,y,0),rz)

def lampara_pie(x,y,h=1.55):
    cyl('lpb',.15,0,.025,x,y,M.brass,bev=.006); tube('lpt',[(x,y,.02),(x,y,h-.2)],.009,M.brass)
    lathe('lps',[(.21,h-.3),(.15,h)],M.shade,(x,y,0)); o=lathe('lpbu',[(.0,h-.22),(.035,h-.19),(.045,h-.15),(.03,h-.11),(0,h-.1)],M.bulb,(x,y,0)); return o

def lampara_mesa(x,y,z,mat):
    jarron(x,y,z,2,mat,1.05); cyl('lmt',.008,z+.2,z+.32,x,y,M.brass); lathe('lms',[(.17,z+.28),(.12,z+.5)],M.shade,(x,y,0)); lathe('lmb',[(0,z+.33),(.032,z+.36),(.032,z+.4),(0,z+.43)],M.bulb,(x,y,0))

def colgante(x,y,z,r,mat):
    """Pantalla de fibra en domo, con aros."""
    prof=[];
    for k in range(13):
        a=k/12*math.pi/2; prof.append((r*math.cos(a)+.001,z+r*.72*math.sin(a)))
    o=lathe('col',prof,mat,(x,y,0),64); s=o.modifiers.new('so','SOLIDIFY'); s.thickness=.006
    for k in range(0,12,1):
        rr,zz=prof[k]; tube('aro',[(x+(rr+.003)*math.cos(t*2*math.pi/48),y+(rr+.003)*math.sin(t*2*math.pi/48),zz) for t in range(48)],.004,M.cane,True)
    tube('cab',[(x,y,z+r*.72),(x,y,H)],.003,M.black); cyl('flo',.05,H-.025,H,x,y,M.brass,24)
    lathe('cb',[(0,z+.06),(.04,z+.1),(.05,z+.15),(.03,z+.2),(0,z+.22)],M.bulb,(x,y,0))

def cuadro(axis,c0,c1,z0,z1,pos,kind,marco=None,sg=1):
    mk=marco or M.oak; m=artmat('art%d_%d'%(kind,R.randint(0,999)),kind); t=.035
    def b(a0,a1,p0,p1,q0,q1,mt,bv=.003):
        if axis=='x': return box('cu',min(pos,pos+sg*p1),max(pos+sg*p0,pos+sg*p1) if p0 else max(pos,pos+sg*p1),a0,a1,q0,q1,mt,bv,2)
        return box('cu',a0,a1,min(pos,pos+sg*p1),max(pos,pos+sg*p1),q0,q1,mt,bv,2)
    b(c0,c1,0,.03,z0,z1,mk); b(c0+t*.6,c1-t*.6,0,.0325,z0+t*.6,z1-t*.6,M.trim,0); b(c0+t*2.2,c1-t*2.2,0,.0345,z0+t*2.2,z1-t*2.2,m,0)

def downlights(pts):
    for x,y in pts:
        cyl('dl',.045,H-.006,H-.002,x,y,M.trim)['tag']='techo'; cyl('dle',.03,H-.0075,H-.005,x,y,M.down)['tag']='techo'

def sala():
    # alfombra
    a=box('alf',-1.6,1.6,-1.25,1.25,0,.022,M.rug,.01,2); a.location=(5.55,4.95,.011)
    sofa(7.35,4.98,-math.pi/2); butaca(3.95,5.55,math.pi/2+.18); butaca(3.95,4.3,math.pi/2-.12)
    # mesas de centro (dos tambores)
    cyl('mc1',.46,.022,.36,5.6,5.15,M.green,64,bev=.012); cyl('mc2',.3,.022,.27,5.42,4.4,M.walnutz,56,bev=.012)
    zt=libros(5.72,5.02,.36,3,rz=.4); jarron(5.72,5.02,zt,2,M.ceramc,.55); jarron(5.42,5.34,.36,0,M.ceram,.85); ramas(5.42,5.34,.6,.5,8)
    lathe('bdj',[(.0,.27),(.13,.275),(.15,.295),(.145,.297),(.125,.283),(0,.28)],M.brass,(5.42,4.4,0))
    for i,(p,q) in enumerate([(0,0),(.05,.04),(-.045,.03)]): lathe('vel',[(0,0),(.028,0),(.028,.06+.02*i),(0,.06+.02*i)],M.ceram,(5.42+p,4.4+q,.284))
    # mesita y lampara de pie
    cyl('ms',.2,.48,.505,7.45,6.3-.02,M.stone,48,bev=.006) if False else None
    lampara_pie(7.62,3.76);
    cuadro('x',4.15,5.75,1.22,2.28,7.94,0,sg=-1)
    tube('manta',[],.01,M.throw) if False else None
    m=cushion('manta',.52,.95,.03,(7.2,5.72,.52),M.throw,rot=(0,0,0),puff=.05,wrinkle=.014)
    palma(7.45,6.2,0,1.5,13,M.ceram,.2,.38,L=.9)
    # consola de entrada
    box('co',7.56,7.93,.75,2.25,.74,.79,M.walnuty,.006,2);
    for yy in (.82,2.18):
        for xx in (7.6,7.89): box('cop',xx-.015,xx+.015,yy-.015,yy+.015,0,.74,M.brass)
    box('coe',7.58,7.92,.8,2.2,.2,.225,M.walnuty,.005,2)
    ob=lathe('esp',[(0,0),(.42,0),(.42,.004),(0,.004)],M.mirror,(7.93,1.5,1.62),96); ob.rotation_euler=(0,-math.pi/2,0)
    tube('espm',[(7.925,1.5+.425*math.cos(t*2*math.pi/72),1.62+.425*math.sin(t*2*math.pi/72)) for t in range(72)],.014,M.brass,True)
    lampara_mesa(7.74,1.98,.79,M.ceramg); libros(7.74,1.1,.79,3,rz=1.57); jarron(7.74,1.42,.79,1,M.terra,.7)
    for yy in (1.1,1.55,1.95): lathe('ces',[(.13,.225),(.155,.3),(.15,.42),(.14,.42),(.13,.24)],M.cane,(7.74,yy,0))
    # comedor junto al ventanal
    cyl('dt',.62,.72,.755,1.75,4.95,M.oakx,80,bev=.012); lathe('dtp',[(.33,0),(.33,.02),(.12,.1),(.1,.4),(.14,.66),(.28,.72)],M.oak,(1.75,4.95,0),64)
    for k in range(4): an=k*math.pi/2+.55; silla(1.75+.84*math.cos(an),4.95+.84*math.sin(an),an-math.pi/2,M.coralf if k%2 else M.sage)
    colgante(1.75,4.95,1.72,.36,M.cane)
    lathe('fr',[(.05,.755),(.16,.8),(.2,.87),(.19,.87),(.15,.805),(0,.775)],M.ceramg,(1.75,4.95,0))
    for i in range(9): bpy_s('nar',.04,(1.75+.085*math.cos(i*2.4)*(i>0)*(1 if i<6 else .5),4.95+.085*math.sin(i*2.4)*(i>0)*(1 if i<6 else .5),.83+(.055 if i>5 else 0)),M.orange if i%3 else M.lemon)
    # pared oeste: repisa + arte + planta
    box('rep',.0,.24,3.5,6.2,.38,.42,M.oaky,.006,2) if False else None
    cuadro('x',4.45,5.45,1.15,2.3,0,1,sg=1); monstera(.42,6.1,0,1.25,14,M.leaf,M.terra,.2,.36)
    # cortinas
    cortina(.05,.75,6.42,M.sheer); cortina(7.1,7.9,6.42,M.sheer)
    tube('barra',[(.02,6.42,2.725),(7.92,6.42,2.725)],.012,M.brass)
    # TV pequena oculta: panel de cana al sur
    box('bc',4.95,6.2,.0,.34,.0,.02,M.black) if False else None
    libs()
    downlights([(2.4,1.2),(4.6,1.2),(6.6,1.2),(3.4,3.3),(5.8,3.3)])

def libs():
    # librero empotrado junto a la entrada
    x0,x1=4.72,6.1
    box('lbk',x0,x1,0,.02,0,2.4,M.accent)
    for x in (x0,(x0+x1)/2,x1): box('lbv',x-.015,x+.015,0,.33,0,2.4,M.oak,.003,2)
    for z in (.02,.62,1.05,1.48,1.92,2.385): box('lbh',x0,x1,0,.33,z-.015,z+.015,M.oakx,.003,2)
    box('lbd1',x0+.02,(x0+x1)/2-.02,.31,.33,.04,.6,M.cane,.003,2); box('lbd2',(x0+x1)/2+.02,x1-.02,.31,.33,.04,.6,M.cane,.003,2)
    libros_v(4.76,5.1,.2,.635); jarron(5.25,.18,.635,2,M.ceramc,.8); libros_v(5.75,6.05,.2,1.065); jarron(5.58,.17,.635,0,M.ceram,.95); libros(5.88,.18,.635,4)
    libros(4.92,.18,1.065,3); jarron(5.22,.18,1.065,1,M.ceramg,.9); jarron(5.52,.17,1.065,2,M.ceram,.7); libros_v(4.98,5.36,.2,1.495); jarron(4.83,.17,1.495,0,M.terra,.9)
    libros(5.6,.18,1.495,2); jarron(5.92,.17,1.495,2,M.ceramg,.8); monstera(5.6,.18,1.935,.28,9,M.leaf,M.ceram,.075,.12,big=.42); jarron(4.95,.17,1.935,1,M.ceramc,.9); libros(5.95,.18,1.935,3)

def bpy_s(name,r,loc,mat):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=r); m=D.meshes.new(name); bm.to_mesh(m); bm.free(); m.materials.append(mat)
    m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); o=link(D.objects.new(name,m)); o.location=loc; o.scale=(1,1,.94); return o

def cocina():
    # mueble bajo + encimera + salpicadero + repisas
    x0,x1=.0,4.5
    box('kb',x0,x1,0,.58,.1,.87,M.oak,.002,2); box('kz',x0,x1,.0,.52,0,.1,M.black)
    n=7; s=(x1-x0)/n
    for i in range(n):
        box('kp',x0+i*s+.004,x0+(i+1)*s-.004,.58,.6,.11,.865,M.oak,.003,2); box('kt',x0+i*s+s*.3,x0+(i+1)*s-s*.3,.6,.622,.8,.812,M.brass,.003,2)
    box('ke',x0,x1,0,.63,.87,.905,M.stone,.004,3); box('ks',x0,x1,.0,.012,.905,2.0,M.back)
    box('kal',x0,x1,.0,.36,2.0,2.62,M.accent,.002,2)
    for i in range(6):
        q=(x1-x0)/6; box('kalp',x0+i*q+.004,x0+(i+1)*q-.004,.36,.378,2.005,2.615,M.accent,.003,2); box('kalt',x0+(i+(.88 if i%2==0 else .08))*q,x0+(i+(.9 if i%2==0 else .1))*q,.378,.395,2.05,2.2,M.brass,.002,2)
    box('kled',x0+.05,x1-.05,.3,.315,1.99,1.998,M.led); box('kalc',x0,x1,0,.36,2.62,H,M.wall)
    # placa, campana integrada, fregadero
    box('pl',2.95,3.7,.1,.55,.905,.911,M.screen,.003,2)
    for a,b in ((3.13,.22),(3.52,.22),(3.13,.43),(3.52,.43)): tube('pla',[(a+.075*math.cos(t*.2618),b+.075*math.sin(t*.2618),.9115) for t in range(24)],.0012,M.chrome,True)
    box('fg',1.05,1.7,.12,.5,.78,.9,M.chrome); box('fgh',1.08,1.67,.15,.47,.9045,.9065,M.frame)
    tube('gr',[(1.37,.08,.905),(1.37,.08,1.22),(1.37,.1,1.27),(1.37,.15,1.3),(1.37,.21,1.29),(1.37,.25,1.24),(1.37,.25,1.17)],.012,M.brass); tube('gr2',[(1.37,.08,.98),(1.44,.08,1.0)],.007,M.brass)
    # horno
    box('hor',3.0,3.62,.598,.606,.18,.72,M.screen,.004,2); tube('hort',[(3.06,.64,.68),(3.56,.64,.68)],.008,M.brass)
    # objetos
    box('tab',.35,.68,.03,.055,.905,1.33,M.walnutz,.012,3).rotation_euler=(.1,0,0); lathe('tab2',[(0,0),(.15,0),(.15,.018),(0,.018)],M.oak,(.72,.075,1.06)).rotation_euler=(math.pi/2-.12,0,0)
    jarron(.18,.2,.905,1,M.ceramg,.62);
    for i in range(5): tube('ut',[(.18+.01*i-.02,.2,.95),(.18+.03*i-.06,.2+.01*(i%2),1.2+.02*(i%3))],.005,M.oak)
    for i,mt in enumerate((M.ceram,M.ceramc,M.ceram)): lathe('tar',[(.05,0),(.055,.01),(.055,.14-.02*i),(.04,.15-.02*i),(0,.15-.02*i)],mt,(2.15+.14*i,.17,.905))
    monstera(4.2,.2,.905,.3,8,M.leaf,M.ceram,.08,.13,big=.45)
    # cafetera sencilla
    box('caf',2.6,2.78,.1,.36,.905,1.2,M.ceramg,.02,4); box('caf2',2.61,2.77,.2,.4,.905,.93,M.black,.006,2); cyl('caf3',.03,.93,.99,2.69,.31,M.porc)
    # refrigerador integrado en la pared oeste? columna alta
    # isla
    box('is',1.05,3.75,1.75,2.4,.08,.87,M.zel,.004,2); box('isz',1.1,3.7,1.8,2.35,0,.08,M.black)
    box('isl',1.049,1.0495,1.75,2.4,.08,.87,M.zely); box('isr',3.7502,3.751,1.75,2.4,.08,.87,M.zely)
    box('ie',.98,3.82,1.68,2.72,.87,.915,M.green,.008,3)
    for x in (1.45,2.4,3.35): banqueta(x,2.78,0+R.uniform(-.12,.12))
    for x in (1.75,3.05):
        lathe('gl',[(.002,1.98),(.06,1.965),(.1,1.93),(.125,1.87),(.13,1.83),(.124,1.83),(.118,1.87),(.09,1.92),(.0,1.965)],M.brass,(x,2.2,0),56); tube('glc',[(x,2.2,1.98),(x,2.2,H)],.003,M.black); cyl('glf',.045,H-.02,H,x,2.2,M.brass); bpy_s('glb',.042,(x,2.2,1.86),M.bulb)
    lathe('ibo',[(.06,.915),(.15,.95),(.2,1.0),(.19,1.0),(.14,.955),(0,.93)],M.ceram,(2.95,2.18,0))
    for i in range(8): bpy_s('lim',.036,(2.95+.09*math.cos(i*2.4)*(i<6)+.03*(i>5),2.18+.09*math.sin(i*2.4)*(i<6),.985+(.045 if i>5 else 0)),M.lemon)
    jarron(1.5,2.1,.915,0,M.ceramg,1.0); ramas(1.5,2.1,1.2,.62,9,M.leaf2); libros(2.15,2.0,.915,2,rz=.2)
    # copas en repisa abierta? omitido

def cuarto():
    cx,cy=11.25,4.62
    a=box('alfc',-1.35,1.35,-1.55,1.55,0,.02,M.rug2,.01,2); a.location=(10.65,cy,.01)
    # cabecero curvo tapizado en canales
    for i in range(11):
        y=cy-1.2+i*.24; hh=1.18+.22*math.sin(math.pi*(i+.5)/11); box('cab',12.32,12.47,y-.12,y+.12,.12,hh,M.coralf,.045,5)
    box('base',10.25,12.34,cy-.98,cy+.98,.14,.34,M.oakx,.02,3)
    for a_ in (10.35,12.1):
        for b_ in (-.85,.85): cyl('cp',.03,0,.14,a_,cy+b_,M.walnutz,20)
    cushion('col',2.04,1.92,.27,(11.3,cy,.46),M.linen,puff=.06,wrinkle=.003)
    cushion('edr',1.5,2.12,.17,(10.98,cy,.6),M.linen,puff=.1,wrinkle=.02)
    cushion('dob',.36,2.13,.1,(11.58,cy,.67),M.linen,puff=.25,wrinkle=.012)
    cushion('mnt',.62,2.17,.05,(10.52,cy,.695),M.throw,puff=.12,wrinkle=.02)
    for s in (-1,1):
        cushion('al1',.5,.78,.2,(12.12,cy+s*.48,.79),M.linen,rot=(0,-1.05,0),puff=.6,pinch=.45); cushion('al2',.46,.72,.19,(11.95,cy+s*.46,.78),M.sage,rot=(0,-.95,0),puff=.6,pinch=.45)
    cushion('al3',.32,.6,.15,(11.72,cy,.78),M.coralf,rot=(0,-.85,0),puff=.7,pinch=.5)
    for s in (-1,1):
        y=cy+s*1.38; box('mn',12.0,12.44,y-.23,y+.23,.2,.52,M.walnuty,.012,3); box('mnc',11.994,12.0,y-.21,y+.21,.22,.5,M.cane,.003,2);
        for q in (-1,1): cyl('mnp',.014,0,.2,12.22+q*.16,y-.17,M.brass,16); cyl('mnp',.014,0,.2,12.22+q*.16,y+.17,M.brass,16)
        lampara_mesa(12.25,y,.52,M.ceramg if s<0 else M.ceram)
    libros(12.12,cy-1.52,.52,2,rz=1.5); jarron(12.1,cy+1.26,.52,1,M.ceramc,.42)
    # banco al pie
    cushion('ban',.4,1.3,.12,(9.95,cy,.43),M.sofa,puff=.25);
    for q in (-.55,.55): tube('banp',[(9.82,cy+q,0),(9.82,cy+q,.37),(10.08,cy+q,.37),(10.08,cy+q,0)],.013,M.brass)
    # closet con puertas de cana en muro sur
    box('clo',9.75,12.45,2.62,3.0,0,2.45,M.oak,.004,2) if False else None
    # comoda con espejo en muro oeste
    box('com',8.08,8.52,4.15,5.75,.18,.82,M.walnuty,.012,3)
    for i in range(3):
        for j in range(2): box('comc',8.52,8.532,4.17+i*.527,4.17+i*.527+.505,.2+j*.31,.2+j*.31+.295,M.cane,.004,2);
    for i in range(3):
        for j in range(2): bpy_s('comt',.013,(8.545,4.42+i*.527,.35+j*.31),M.brass)
    for q in (4.25,5.65): cyl('comp',.018,0,.18,8.3,q,M.brass,18)
    box('tv',8.075,8.105,4.35,5.55,1.15,1.83,M.screen,.006,3)
    jarron(8.3,5.5,.82,0,M.ceramc,.9); ramas(8.3,5.5,1.08,.5,7,M.leaf); libros(8.3,4.42,.82,3,rz=1.5); jarron(8.3,4.75,.82,2,M.ceram,.55)
    cuadro('y',10.2,11.0,1.15,2.15,2.62,2); cuadro('y',11.15,11.95,1.15,2.15,2.62,1)
    butaca(9.0,6.0-.05,2.35,M.boucle) if False else None
    monstera(8.55,6.12,0,1.15,13,M.leaf,M.ceram,.19,.36)
    cortina(8.12,8.4,6.42,M.sheer) if False else None
    cortina(11.7,12.44,6.42,M.sheer); cortina(8.12,8.3,6.42,M.sheer); tube('barra2',[(8.08,6.42,2.725),(12.46,6.42,2.725)],.012,M.brass)
    colgante(10.6,cy,2.12,.3,M.cane); downlights([(9.2,3.3),(11.4,3.3)])

def bano():
    # mueble de lavabo flotante
    box('lv',8.35,10.15,.0,.5,.42,.8,M.oak,.004,2)
    for i in range(3): box('lvf',8.355+i*.6,8.355+i*.6+.585,.5,.518,.43,.79,M.oak,.004,2);
    for i in range(3): box('lvt',8.355+i*.6+.2,8.355+i*.6+.385,.518,.538,.73,.742,M.brass,.002,2)
    box('lve',8.32,10.18,.0,.53,.8,.84,M.green,.006,3)
    for x in (8.8,9.7):
        lathe('lbo',[(.08,.84),(.17,.87),(.205,.95),(.198,.955),(.16,.885),(0,.865)],M.porc,(x,.29,0),64)
        tube('lbg',[(x,.0,1.12),(x,.14,1.12),(x,.19,1.11),(x,.2,1.08)],.011,M.brass)
        for q in (-.1,.1): ob=cyl('lbl',.02,0,.03,0,0,M.brass,20); ob.location=(x+q,.012,1.12); ob.rotation_euler=(-math.pi/2,0,0)
        v,f=[],[]; W,Hh=.31,1.0; pts=[(-W,0),(W,0),(W,Hh-W)]+[(W*math.cos(t*math.pi/24),Hh-W+W*math.sin(t*math.pi/24)) for t in range(1,24)]+[(-W,Hh-W)]
        for a,b in pts: v.append((x+a,.016,1.28+b))
        ob=mesh('espb',v,[tuple(range(len(pts)))[::-1]],M.mirror); tube('espbm',[(x+a,.018,1.28+b) for a,b in pts],.011,M.brass,True)
    for x in (8.32,9.25,10.18):
        cyl('apl',.012,1.62,1.9,x,.09,M.brass,16); bpy_s('apb',.055,(x,.09,1.95),M.bulb); box('apr',x-.02,x+.02,0,.09,1.66,1.69,M.brass,.003,2)
    jarron(9.25,.2,.84,1,M.ceramc,.55); ramas(9.25,.2,1.0,.32,6,M.leaf);
    for i,(x,mt) in enumerate(((8.45,M.ceram),(10.02,M.ceramg),(9.93,M.ceram))): lathe('dis',[(.032,0),(.034,.1),(.012,.12),(.01,.15),(0,.15)],mt,(x,.2+.04*i,.84))
    for i in range(3): cushion('tl',.42,.28,.075,(9.95-.0,.27,.24+i*.0),M.towel) if False else None
    box('lvr',8.4,10.1,.02,.46,.17,.195,M.oakx,.004,2)
    for k,(x) in enumerate((8.75,9.25,9.75)):
        for i in range(3): cushion('tl',.36,.3,.075,(x,.25,.235+i*.07),M.towel if (i+k)%3 else M.sage,puff=.15,wrinkle=.004)
    # inodoro
    lathe('ino',[(.1,0),(.13,.01),(.12,.16),(.17,.32),(.2,.4),(.19,.42),(0,.42)],M.porc,(10.72,.42,0),64).scale=(.95,1.28,1); box('inot',10.52,10.92,0,.2,.36,.95,M.porc,.03,5)
    ob=lathe('inos',[(0,0),(.19,0),(.198,.012),(.19,.025),(0,.028)],M.porc,(10.72,.44,.42),64); ob.scale=(.95,1.25,1)
    # ducha con vidrio, banca y nicho
    box('duv',11.2,11.21,0,1.55,.02,2.15,M.shower); box('duf',11.195,11.215,0,1.55,.0,.02,M.brass); tube('dub',[(11.205,1.55,.0),(11.205,1.55,2.15)],.009,M.brass)
    tube('dut',[(11.95,.02,2.1),(11.95,.38,2.1),(11.95,.4,2.08)],.011,M.brass); lathe('duc',[(0,0),(.14,0),(.14,.012),(.02,.02),(.015,.05),(0,.05)],M.brass,(11.95,.4,2.03),48)
    for z in (1.1,1.3): ob=cyl('dug',.035,0,.03,0,0,M.brass,28); ob.location=(11.95,.0,z); ob.rotation_euler=(-math.pi/2,0,0)
    box('ban',12.05,12.48,.0,1.3,.0,.45,M.stone,.01,3); cyl('jab',.04,.45,.6,12.25,.25,M.ceramg); cushion('tlb',.34,.4,.07,(12.25,.95,.49),M.towel,puff=.15)
    box('dre',11.7,11.85,.35,.5,.0065,.009,M.brass)
    # toallero y planta
    tube('toa',[(9.7,2.44,1.25),(10.5,2.44,1.25)],.009,M.brass);
    o=cushion('toal',.42,.035,.6,(10.05,2.44,.96),M.towel,puff=.08,wrinkle=.008)
    box('ps',9.45,X_B,2.485,2.4995,0,1.1,M.bath); box('psc',9.45,X_B,2.478,2.4995,1.1,1.125,M.brass,.003,2)
    monstera(10.75,2.15,0,.8,11,M.leaf,M.ceramc,.15,.28,big=.8)
    a=box('alfb',-.55,.55,-.32,.32,0,.02,M.sage,.01,2); a.location=(9.25,1.05,.016)
    downlights([(9.2,1.35),(10.7,1.35),(11.85,.9)])
X_B=12.485

def tumbona(x,y,rz):
    o=[]
    for s in (-1,1): o.append(tube('tu',[(s*.33,-.95,.27),(s*.33,.35,.27),(s*.33,.95,.72)],.018,M.oak)); o.append(tube('tup',[(s*.33,-.8,0),(s*.33,-.8,.27)],.018,M.oak)); o.append(tube('tup',[(s*.33,.45,0),(s*.33,.45,.3)],.018,M.oak))
    for k in range(9): o.append(box('tul',-.33,.33,-.93+k*.14,-.93+k*.14+.07,.275,.29,M.oakx,.003,2))
    o.append(cushion('tuc',.62,1.32,.11,(0,-.3,.35),M.linen,puff=.15)); o.append(cushion('tur',.62,.74,.11,(0,.67,.62),M.linen,rot=(.64,0,0),puff=.15)); o.append(cushion('tuj',.42,.26,.12,(0,.83,.8),M.coralf,rot=(.64,0,0),puff=.6,pinch=.4))
    return parent(o,(x,y,-.02),rz)

def terraza():
    tumbona(10.2,7.75,math.pi+.12); tumbona(11.5,7.75,math.pi-.02); cyl('tm',.2,.38,.41,10.86,7.95,M.stone,48,bev=.006); tube('tmp',[(10.86,7.95,-.02),(10.86,7.95,.38)],.02,M.brass); cyl('tmb',.15,-.02,0,10.86,7.95,M.brass)
    lathe('vaso',[(.026,0),(.033,.12),(.031,.12),(.025,.01),(0,.01)],M.ceramg,(10.8,7.9,.41)); bpy_s('nart',.036,(10.95,8.0,.446),M.orange)
    # conjunto lounge
    a=box('alft',-1.35,1.35,-.8,.8,0,.012,M.rug2,.005,2); a.location=(3.6,7.85,-.014)
    sofa(3.7,7.12,math.pi,L=2.0,mat=M.cream,cojines=False).location.z=-.02
    for cx,mt,r in ((3.05,M.coralf,.2),(4.35,M.sage,-.25)): cushion('cjt',.46,.46,.16,(cx,7.14,.71),mt,rot=(-1.22,0,r),puff=.75,pinch=.7)
    butaca(1.75,8.0,math.pi/2-.15,M.cream).location.z=-.02; butaca(5.65,8.0,-math.pi/2+.15,M.cream).location.z=-.02
    cyl('mt',.4,-.0,.34,3.6,8.1,M.ceramg,64,bev=.02); jarron(3.5,8.1,.34,2,M.ceramc,.7); libros(3.75,8.12,.34,2)
    palma(.25,8.35,-.02,1.9,13,M.terra,.26,.48,L=1.15); palma(8.75,8.4,-.02,1.6,13,M.ceram,.25,.46,L=1.05); monstera(12.1,7.0,-.02,1.1,13,M.leaf,M.terra,.21,.4); monstera(.3,7.1,-.02,.9,11,M.leaf2,M.ceram,.19,.36)
    # luces de terraza
    for x in (1.2,3.6,6.4,9,11.4): cyl('dlt',.03,H-.006,H-.002,x,7.8,M.down)['tag']='techo'

# ------------------------------------------------------------------ exterior: bahia ficticia y perfil urbano generico
def exterior(noche):
    m,t,out=new_mat('agua'); L=t.links.new
    geo=N(t,'ShaderNodeNewGeometry'); p=N(t,'ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=.09
    n0=N(t,'ShaderNodeTexNoise'); n0.inputs['Scale'].default_value=.0022; n0.inputs['Detail'].default_value=5; n0.inputs['Distortion'].default_value=.6
    r=N(t,'ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.38; r.color_ramp.elements[1].position=.66
    r.color_ramp.elements[0].color=hexc('0F5A66' if not noche else '0B2430'); r.color_ramp.elements[1].color=hexc('3FA7A0' if not noche else '16414B')
    L(geo.outputs['Position'],n0.inputs['Vector']); L(n0.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color'])
    n1=N(t,'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=.16; n1.inputs['Detail'].default_value=7; n1.inputs['Roughness'].default_value=.62; L(geo.outputs['Position'],n1.inputs['Vector'])
    b=N(t,'ShaderNodeBump'); b.inputs['Strength'].default_value=.55; b.inputs['Distance'].default_value=1.6; L(n1.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); L(p.outputs[0],out.inputs[0])
    S=9000; mesh('agua',[(-S,-200,-64),(S,-200,-64),(S,S,-64),(-S,S,-64)],[(0,1,2,3)],m)
    # torres genericas con ventanas
    def torre(nm,col,frac):
        m,t,out=new_mat(nm); L=t.links.new
        geo=N(t,'ShaderNodeNewGeometry'); sp=N(t,'ShaderNodeSeparateXYZ'); ad=N(t,'ShaderNodeMath',operation='ADD'); cb=N(t,'ShaderNodeCombineXYZ'); L(geo.outputs['Position'],sp.inputs[0]); L(sp.outputs[0],ad.inputs[0]); L(sp.outputs[1],ad.inputs[1]); L(ad.outputs[0],cb.inputs[0]); L(sp.outputs[2],cb.inputs[1])
        br=N(t,'ShaderNodeTexBrick'); br.offset=0; br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=2.8 if noche else 4.6; br.inputs['Row Height'].default_value=3.4; br.inputs['Mortar Size'].default_value=.55; br.inputs['Color1'].default_value=(0,0,0,1); br.inputs['Color2'].default_value=(1,1,1,1); br.inputs['Bias'].default_value=0
        L(cb.outputs[0],br.inputs['Vector']); p=N(t,'ShaderNodeBsdfPrincipled'); mx=N(t,'ShaderNodeMix',data_type='RGBA'); mx.inputs[6].default_value=hexc('3E5C66'); mx.inputs[7].default_value=hexc(col); L(br.outputs['Fac'],mx.inputs[0]); L(mx.outputs[2],p.inputs['Base Color'])
        mr=N(t,'ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.12; mr.inputs['To Max'].default_value=.75; L(br.outputs['Fac'],mr.inputs[0]); L(mr.outputs[0],p.inputs['Roughness'])
        if noche:
            g=N(t,'ShaderNodeSeparateColor'); L(br.outputs['Color'],g.inputs[0]); gt=N(t,'ShaderNodeMath',operation='GREATER_THAN'); gt.inputs[1].default_value=1-frac; L(g.outputs[0],gt.inputs[0]); inv=N(t,'ShaderNodeMath',operation='SUBTRACT'); inv.inputs[0].default_value=1; L(br.outputs['Fac'],inv.inputs[1]); mu=N(t,'ShaderNodeMath',operation='MULTIPLY'); L(gt.outputs[0],mu.inputs[0]); L(inv.outputs[0],mu.inputs[1]); m3=N(t,'ShaderNodeMath',operation='MULTIPLY'); m3.inputs[1].default_value=.2; L(mu.outputs[0],m3.inputs[0]); p.inputs['Emission Color'].default_value=hexc('FFCF8F'); L(m3.outputs[0],p.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'
        L(p.outputs[0],out.inputs[0]); return m
    T=[torre('t%d'%i,c,f) for i,(c,f) in enumerate((('EDE8DE',.42),('D9DCDA',.35),('E9D9CC',.45),('C9D3D4',.38)))]
    verde=princ('verde','3E6B3A',.95,bump=(.4,1,2)); arena=princ('arena','E9DDC2',.95)
    Q=random.Random(21)
    # isla barrera al frente (este): franja baja con torres
    def isla(cx,cy,rx,ry,h=2.5,m=verde):
        v=[(cx,cy,-64+h)]; n=60
        for i in range(n): a=2*math.pi*i/n; k=1+.12*math.sin(3*a+cx)+.07*math.sin(7*a); v.append((cx+rx*k*math.cos(a),cy+ry*k*math.sin(a),-64+.3))
        mesh('isla',v,[(0,1+i,1+(i+1)%n) for i in range(n)],m,True)
    isla(300,1500,2600,120); isla(300,1492,2650,136,.8,arena); isla(-330,560,170,46); isla(-330,560,186,56,.7,arena); isla(430,760,210,52); isla(430,760,226,63,.7,arena)
    for i in range(120):
        x=Q.uniform(-1900,2300); y=1500+Q.uniform(-55,70); w=Q.uniform(20,46); d=Q.uniform(18,34); h=Q.choice((22,35,48,60,85,110,140)) * Q.uniform(.8,1.15)*(1.15 if abs(x-600)<450 else .8)
        box('tor',x-w/2,x+w/2,y-d/2,y+d/2,-62,-62+h,Q.choice(T))
        if Q.random()<.5: box('torc',x-w*.25,x+w*.25,y-d*.25,y+d*.25,-62+h,-62+h+Q.uniform(3,8),Q.choice(T))
    # torres laterales cercanas (orilla propia), norte y sur
    for i in range(26):
        s=-1 if i<13 else 1; x=s*Q.uniform(170,1500); y=Q.uniform(-140,70)-abs(x)*.02; w=Q.uniform(24,44); d=Q.uniform(24,40); h=Q.uniform(60,190); box('torl',x-w/2,x+w/2,y-d/2,y+d/2,-64,-64+h,Q.choice(T))
    # copas de arboles y casas en islas
    v0=princ('copa','4A7A3F',.95)
    for i in range(330):
        k=Q.random()
        if k<.3: a=Q.uniform(0,6.28); q=Q.random()**.5; x,y=-330+150*q*math.cos(a),560+36*q*math.sin(a)
        elif k<.62: a=Q.uniform(0,6.28); q=Q.random()**.5; x,y=430+188*q*math.cos(a),760+40*q*math.sin(a)
        else: x,y=Q.uniform(-2000,2500),1412+Q.uniform(-14,20)
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=Q.uniform(5,9)); me=D.meshes.new('cp');
        for q_ in bm.verts: q_.co*=Q.uniform(.86,1.12)
        bm.to_mesh(me); bm.free(); me.materials.append(v0); o=link(D.objects.new('cp',me)); o.location=(x,y,-59); o.scale=(1,1,.72)
        if i%9==0 and k<.62: ww=Q.uniform(9,15); box('casa',x-ww,x+ww,y-ww*.6,y+ww*.6,-63,-54,T[0])
    # puente bajo hacia la isla
    box('pte',900,912,60,1420,-56,-54.5,T[1]);
    for y in range(120,1420,70): box('ptp',903,909,y,y+4,-64,-56,T[1])
    # veleros
    bl=princ('casco','F6F5F0',.3);
    for x,y,s in ((-60,210,1),(90,340,1.2),(-190,460,1),(230,620,1.4),(20,620,1.2),(-150,330,1.3),(180,470,1.4)):
        v=[(-1.4*s,-4*s,-63),(1.4*s,-4*s,-63),(1.5*s,2*s,-63),(0,6*s,-62.8),(-1.5*s,2*s,-63),(-1*s,-3.6*s,-64),(1*s,-3.6*s,-64),(0,4.6*s,-64)]
        o=mesh('bo',v,[(0,1,2,3,4),(0,5,6,1),(1,6,7,3,2),(0,4,3,7,5)],bl); tube('mast',[(x,y+.5*s,-63),(x,y+.5*s,-63+13*s)],.09*s,bl); o.location=(x,y,0)
        mesh('vela',[(x,y+.3*s,-61.8),(x+.5*s,y-3.6*s,-61.8),(x,y+.4*s,-63+12.5*s)],[(0,1,2)],bl); mesh('vela2',[(x,y+.8*s,-62.2),(x-.4*s,y+5.6*s,-62.4),(x,y+.6*s,-63+11*s)],[(0,1,2)],bl)

def mundo(noche):
    sc=bpy.context.scene; w=D.worlds.new('w'); sc.world=w
    try: w.use_nodes=True
    except Exception: pass
    t=w.node_tree; t.nodes.clear(); out=t.nodes.new('ShaderNodeOutputWorld'); bg=t.nodes.new('ShaderNodeBackground'); s=t.nodes.new('ShaderNodeTexSky'); s.sky_type='MULTIPLE_SCATTERING'
    L=t.links.new
    if not noche: s.sun_elevation=math.radians(23); s.sun_rotation=math.radians(33); s.sun_intensity=.9; s.sun_size=math.radians(1.2); s.aerosol_density=.8; bg.inputs[1].default_value=.12
    else: s.sun_elevation=math.radians(1.2); s.sun_rotation=math.radians(-62); s.sun_disc=False; s.aerosol_density=2.6; s.air_density=1.3; s.ozone_density=3; bg.inputs[1].default_value=.16
    # nubes suaves mezcladas en el cielo
    tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.3,1.3,4.6); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.3; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.58; n.inputs['Distortion'].default_value=.35
    r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.52; r.color_ramp.elements[1].position=.78; r.color_ramp.elements[1].color=(.75,.75,.75,1)
    mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector']); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],mx.inputs[0]); L(s.outputs[0],mx.inputs[6])
    mx.inputs[7].default_value=(9,9.2,9.6,1) if not noche else (2.3,1.15,.95,1)
    L(mx.outputs[2],bg.inputs[0]); L(bg.outputs[0],out.inputs[0])

def relleno(noche):
    def area(x,y,z,sx,sy,e,col,rot=(0,0,0)):
        l=D.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=col; o=link(D.objects.new('a',l)); o.location=(x,y,z); o.rotation_euler=rot
        o.visible_camera=False; o.visible_glossy=False; return o
    w=(1,.8,.58) if noche else (1,.94,.86)
    k=1.0 if noche else 1.0
    area(3.6,3.0,H-.2,5.5,4.2,(52 if noche else 70)*k,w); area(10.3,4.6,H-.1,3,2.8,(24 if noche else 38)*k,w); area(10.2,1.25,H-.1,3.4,1.6,(46 if noche else 52)*k,w); area(6,7.8,H-.1,9,1.4,(20 if noche else 18),w)

CAMS={'sala':(5.0,3.35,1.52),'cocina':(3.0,3.55,1.52),'cuarto':(9.25,3.7,1.5),'bano':(10.05,1.42,1.5),'terraza':(7.05,7.75,1.55)}

def render_setup(a):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=a.muestras; c.use_adaptive_sampling=True; c.adaptive_threshold=a.umbral
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=2; c.transparent_max_bounces=12; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'; c.blur_glossy=.6
    try: c.use_light_tree=True
    except Exception: pass
    sc.render.threads_mode='AUTO'; sc.render.use_persistent_data=True
    v=sc.view_settings; v.view_transform='AgX'
    for lk in ('AgX - Medium High Contrast','Medium High Contrast'):
        try: v.look=lk; break
        except Exception: pass
    v.exposure=a.exposicion
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.color_depth='8'

def build(noche,techo=True,ext=True):
    reset(); make_mats(noche); arch_shell(techo); sala(); cocina(); cuarto(); bano(); terraza()
    if ext: exterior(noche); mundo(noche)
    relleno(noche)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--escena',default='sala'); p.add_argument('--luz',default='dia'); p.add_argument('--ancho',type=int,default=1024); p.add_argument('--muestras',type=int,default=24); p.add_argument('--umbral',type=float,default=.03); p.add_argument('--exposicion',type=float,default=0.0); p.add_argument('--salida',required=True)
    a=p.parse_args(); t0=time.time(); build(a.luz=='noche'); sc=bpy.context.scene; render_setup(a)
    for nm in a.escena.split(','):
        c=D.cameras.new(nm); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; c.clip_end=20000; c.clip_start=.02; o=link(D.objects.new(nm,c)); o.location=CAMS[nm]; o.rotation_euler=(math.pi/2,0,0); sc.camera=o
        sc.render.resolution_x=a.ancho; sc.render.resolution_y=a.ancho//2; sc.render.filepath=a.salida.replace('@',nm); t1=time.time(); bpy.ops.render.render(write_still=True); print('LISTO',nm,a.luz,round(time.time()-t1,1),'s; construir',round(t1-t0,1),flush=True)
if __name__=='__main__': main()
