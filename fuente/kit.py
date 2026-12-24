"""Biblioteca para las propiedades conceptuales de Qiu Agency: arquitectura, materiales, muebles y vistas.
Se apoya en apto.py (Casa Maresol). Coordenadas en metros: x a la derecha, y hacia la vista, z arriba."""
import bpy, bmesh, math, random
from mathutils import Vector
import apto as A
from apto import *
pi=math.pi

class en:
    """Todo lo que se crea dentro queda agrupado y colocado en (x,y,z) con giro rz."""
    def __init__(s,x,y,rz=0,z=0): s.p=(x,y,z); s.r=rz
    def __enter__(s): s.a=set(D.objects)
    def __exit__(s,*k):
        e=link(D.objects.new('grp',None))
        for o in set(D.objects)-s.a:
            if o.parent is None and o is not e: o.parent=e
        e.location=s.p; e.rotation_euler=(0,0,s.r)
def semilla(n): A.R.seed(n)
R=A.R

# ---------------------------------------------------------------- materiales
def _p(t,rough=.5,spec=.5):
    p=N(t,'ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=spec; return p
def _uv(t):
    """Coordenada plana segun la cara: sirve en muros x, muros y y pisos."""
    L=t.links.new; g=N(t,'ShaderNodeNewGeometry'); sp=N(t,'ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); sn=N(t,'ShaderNodeSeparateXYZ'); L(g.outputs['True Normal'],sn.inputs[0])
    def ab(k):
        a=N(t,'ShaderNodeMath',operation='ABSOLUTE'); L(sn.outputs[k],a.inputs[0]); b=N(t,'ShaderNodeMath',operation='GREATER_THAN'); b.inputs[1].default_value=.7; L(a.outputs[0],b.inputs[0]); return b.outputs[0]
    u=N(t,'ShaderNodeMix',data_type='FLOAT'); L(ab(0),u.inputs[0]); L(sp.outputs[0],u.inputs[2]); L(sp.outputs[1],u.inputs[3])
    v=N(t,'ShaderNodeMix',data_type='FLOAT'); L(ab(2),v.inputs[0]); L(sp.outputs[2],v.inputs[2]); L(sp.outputs[1],v.inputs[3])
    c=N(t,'ShaderNodeCombineXYZ'); L(u.outputs[0],c.inputs[0]); L(v.outputs[0],c.inputs[1]); return c.outputs[0],g.outputs['Position']
def _bump(t,h,p,s,d,prev=None):
    b=N(t,'ShaderNodeBump'); b.inputs['Strength'].default_value=s; b.inputs['Distance'].default_value=d; t.links.new(h,b.inputs['Height'])
    if prev: t.links.new(prev,b.inputs['Normal'])
    t.links.new(b.outputs[0],p.inputs['Normal']); return b.outputs[0]
def azulejo(name,c1,c2,junta,w,h,rough=.12,offset=0.0,bump=.4,mort=.0016,onda=.15,giro=0,grano=None):
    m,t,out=new_mat(name); m['col']=c1; L=t.links.new; uv,pos=_uv(t)
    if giro: mp=N(t,'ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,giro); L(uv,mp.inputs[0]); uv=mp.outputs[0]
    b=N(t,'ShaderNodeTexBrick'); b.offset=offset; b.squash=1
    for k,v in (('Scale',1),('Brick Width',w),('Row Height',h),('Mortar Size',mort),('Mortar Smooth',.3),('Color1',hexc(c1)),('Color2',hexc(c2)),('Mortar',hexc(junta))): b.inputs[k].default_value=v
    L(uv,b.inputs['Vector']); p=_p(t,rough); col=b.outputs['Color']
    n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; n.inputs['Detail'].default_value=3; L(pos,n.inputs['Vector'])
    if grano:                                   # veta de madera a lo largo de la tabla
        mp=N(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,22,1); L(uv,mp.inputs[0]); n.inputs['Scale'].default_value=2.4; n.inputs['Detail'].default_value=8; n.inputs['Distortion'].default_value=.7; L(mp.outputs[0],n.inputs['Vector'])
        mx=N(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=grano; r=N(t,'ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[0].color=(.35,.3,.26,1); r.color_ramp.elements[1].position=.62; L(n.outputs[0],r.inputs[0]); L(col,mx.inputs[6]); L(r.outputs[0],mx.inputs[7]); col=mx.outputs[2]
    L(col,p.inputs['Base Color']); mr=N(t,'ShaderNodeMapRange'); mr.inputs['To Min'].default_value=rough; mr.inputs['To Max'].default_value=.8; L(b.outputs['Fac'],mr.inputs[0]); L(mr.outputs[0],p.inputs['Roughness'])
    bu=N(t,'ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.004; bu.invert=True; L(b.outputs['Fac'],bu.inputs['Height']); _bump(t,n.outputs[0],p,onda,.006,bu.outputs[0]); L(p.outputs[0],out.inputs[0]); return m
def tarima(name,c1,c2,w=.18,l=1.9,rough=.38,giro=0): return azulejo(name,c1,c2,'3A2A1E',l,w,rough,.37,.35,.0012,.06,giro,grano=.55)
def ladrillo(name,c1,c2,junta): return azulejo(name,c1,c2,junta,.23,.072,.85,.5,1.0,.008,.9)
def damero(name,c1,c2,s=.6,rough=.1):
    m,t,out=new_mat(name); m['col']=c1; L=t.links.new; uv,pos=_uv(t); k=N(t,'ShaderNodeTexChecker'); k.inputs['Scale'].default_value=1/s; k.inputs[1].default_value=hexc(c1); k.inputs[2].default_value=hexc(c2); ad=N(t,'ShaderNodeVectorMath'); ad.inputs[1].default_value=(.003,.003,.31); L(uv,ad.inputs[0]); L(ad.outputs[0],k.inputs[0])
    b=N(t,'ShaderNodeTexBrick'); b.offset=0
    for q,v in (('Scale',1),('Brick Width',s),('Row Height',s),('Mortar Size',.0015)): b.inputs[q].default_value=v
    L(uv,b.inputs['Vector']); p=_p(t,rough); mx=N(t,'ShaderNodeMix',data_type='RGBA'); L(b.outputs['Fac'],mx.inputs[0]); L(k.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=hexc('C9C2B6'); L(mx.outputs[2],p.inputs['Base Color']); n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=3; L(pos,n.inputs['Vector']); mr=N(t,'ShaderNodeMapRange'); mr.inputs['To Min'].default_value=rough*.7; mr.inputs['To Max'].default_value=rough*1.7; L(n.outputs[0],mr.inputs[0]); L(mr.outputs[0],p.inputs['Roughness']); L(p.outputs[0],out.inputs[0]); return m
def estuco(name,c1,c2,esc=1.1,rough=.85,bump=.12,poros=0):
    """Cal, microcemento, hormigon o travertino (con poros)."""
    m,t,out=new_mat(name); m['col']=c1; L=t.links.new; uv,pos=_uv(t); n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=esc; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.62; n.inputs['Distortion'].default_value=.5
    v=pos
    if poros: mp=N(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,9,1); L(uv,mp.inputs[0]); v=mp.outputs[0]
    L(v,n.inputs['Vector']); r=N(t,'ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.68; r.color_ramp.elements[0].color=hexc(c2); r.color_ramp.elements[1].color=hexc(c1); L(n.outputs[0],r.inputs[0]); p=_p(t,rough,.4); L(r.outputs[0],p.inputs['Base Color'])
    n2=N(t,'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=34; n2.inputs['Detail'].default_value=5; L(pos,n2.inputs['Vector']); _bump(t,n2.outputs[0],p,bump,.004); L(p.outputs[0],out.inputs[0]); return m
def losa(name,c1,c2,junta,s=.9,s2=None,rough=.3): return azulejo(name,c1,c2,junta,s,s2 or s,rough,0,.35,.0018,.05)
def arte(name,pal,esc=1.5,tipo='manchas',des=0):
    m,t,out=new_mat(name); m['col']=pal[1]; L=t.links.new; tc=N(t,'ShaderNodeTexCoord'); mp=N(t,'ShaderNodeMapping'); mp.inputs['Location'].default_value=(des*3.1,des*1.7,des*.9); L(tc.outputs['Object'],mp.inputs[0])
    r=N(t,'ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements; n=len(pal)
    if tipo=='manchas': q=N(t,'ShaderNodeTexNoise'); q.inputs['Scale'].default_value=esc; q.inputs['Distortion'].default_value=.6; q.inputs['Detail'].default_value=1; pos=[0]+[.4+.26*i/(n-1) for i in range(1,n)]
    elif tipo=='arcos': q=N(t,'ShaderNodeTexWave',wave_type='RINGS',rings_direction='SPHERICAL',wave_profile='SAW'); q.inputs['Scale'].default_value=esc*.3; pos=[i/n for i in range(n)]
    else: q=N(t,'ShaderNodeTexVoronoi',distance='MANHATTAN'); q.inputs['Scale'].default_value=esc; pos=[i/n for i in range(n)]
    L(mp.outputs[0],q.inputs['Vector']); src=q.outputs[0]
    if tipo=='cubos': sc=N(t,'ShaderNodeSeparateColor'); L(q.outputs['Color'],sc.inputs[0]); src=sc.outputs[0]
    L(src,r.inputs[0]); e[0].position=0; e[0].color=hexc(pal[0]); e[1].position=pos[1]; e[1].color=hexc(pal[1])
    for a,c in zip(pos[2:],pal[2:]): e.new(a).color=hexc(c)
    p=_p(t,.75,.3); L(r.outputs[0],p.inputs['Base Color']); L(p.outputs[0],out.inputs[0]); return m
def rayas(name,c1,c2,w=.12,eje=0):
    m,t,out=new_mat(name); m['col']=c1; L=t.links.new; tc=N(t,'ShaderNodeTexCoord'); sp=N(t,'ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); a=N(t,'ShaderNodeMath',operation='PINGPONG'); a.inputs[1].default_value=w; L(sp.outputs[eje],a.inputs[0]); g=N(t,'ShaderNodeMath',operation='GREATER_THAN'); g.inputs[1].default_value=w/2; L(a.outputs[0],g.inputs[0]); mx=N(t,'ShaderNodeMix',data_type='RGBA'); mx.inputs[6].default_value=hexc(c1); mx.inputs[7].default_value=hexc(c2); L(g.outputs[0],mx.inputs[0]); p=_p(t,.9,.2); L(mx.outputs[2],p.inputs['Base Color']); L(p.outputs[0],out.inputs[0]); return m
def agua(name,c1,c2,esc,bump,rough=.05,espuma=None):
    """Mar o canal. espuma=(y de la orilla): rompe olas hacia la arena."""
    m,t,out=new_mat(name); m['col']=c2; L=t.links.new; g=N(t,'ShaderNodeNewGeometry'); p=_p(t,rough); n0=N(t,'ShaderNodeTexNoise'); n0.inputs['Scale'].default_value=esc*.02; n0.inputs['Detail'].default_value=5; L(g.outputs['Position'],n0.inputs['Vector']); r=N(t,'ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[1].position=.66; r.color_ramp.elements[0].color=hexc(c1); r.color_ramp.elements[1].color=hexc(c2); L(n0.outputs[0],r.inputs[0]); col=r.outputs[0]
    n1=N(t,'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=esc; n1.inputs['Detail'].default_value=7; n1.inputs['Roughness'].default_value=.6; mp=N(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.45,1,1); L(g.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],n1.inputs['Vector'])
    if espuma is not None:
        sp=N(t,'ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); mr=N(t,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=espuma; mr.inputs['From Max'].default_value=espuma+130; L(sp.outputs[1],mr.inputs[0]); r2=N(t,'ShaderNodeValToRGB'); r2.color_ramp.elements[0].color=hexc('8FD6CB'); r2.color_ramp.elements[1].color=hexc(c1); r2.color_ramp.elements.new(.3).color=hexc(c2); L(mr.outputs[0],r2.inputs[0])
        w=N(t,'ShaderNodeTexWave',bands_direction='Y',wave_profile='SAW'); w.inputs['Scale'].default_value=.022; w.inputs['Distortion'].default_value=5; w.inputs['Detail'].default_value=3; w.inputs['Detail Scale'].default_value=.6; L(g.outputs['Position'],w.inputs['Vector']); gt=N(t,'ShaderNodeMapRange'); gt.inputs['From Min'].default_value=.86; gt.inputs['From Max'].default_value=.97; L(w.outputs[0],gt.inputs[0])
        nf=N(t,'ShaderNodeTexNoise'); nf.inputs['Scale'].default_value=.9; nf.inputs['Detail'].default_value=8; L(g.outputs['Position'],nf.inputs['Vector']); mf=N(t,'ShaderNodeMapRange'); mf.inputs['From Min'].default_value=.42; mf.inputs['From Max'].default_value=.6; L(nf.outputs[0],mf.inputs[0]); a=N(t,'ShaderNodeMath',operation='MULTIPLY'); L(gt.outputs[0],a.inputs[0]); L(mf.outputs[0],a.inputs[1]); cl=N(t,'ShaderNodeMapRange'); cl.inputs['From Min'].default_value=espuma+75; cl.inputs['From Max'].default_value=espuma+20; L(sp.outputs[1],cl.inputs[0]); a2=N(t,'ShaderNodeMath',operation='MULTIPLY'); L(a.outputs[0],a2.inputs[0]); L(cl.outputs[0],a2.inputs[1])
        mx=N(t,'ShaderNodeMix',data_type='RGBA'); L(a2.outputs[0],mx.inputs[0]); L(r2.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.85,.88,.87,1); col=mx.outputs[2]
    L(col,p.inputs['Base Color']); _bump(t,n1.outputs[0],p,.5,bump); L(p.outputs[0],out.inputs[0]); return m
def agua_piscina(noche):
    """Superficie de piscina: deja ver el fondo con tinte turquesa y refleja el cielo."""
    m,t,out=new_mat('piscina'); m['col']='4FB9B4'; L=t.links.new; g=N(t,'ShaderNodeNewGeometry'); n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.6; n.inputs['Detail'].default_value=3; n.inputs['Distortion'].default_value=1; L(g.outputs['Position'],n.inputs['Vector']); b=N(t,'ShaderNodeBump'); b.inputs['Strength'].default_value=.35; b.inputs['Distance'].default_value=.05; L(n.outputs[0],b.inputs['Height'])
    tr=N(t,'ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.66,.95,.96,1); gl=N(t,'ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02; L(b.outputs[0],gl.inputs['Normal']); f=A.schlick(t,.03,.8); ms=N(t,'ShaderNodeMixShader'); L(f,ms.inputs[0]); L(tr.outputs[0],ms.inputs[1]); L(gl.outputs[0],ms.inputs[2]); L(ms.outputs[0],out.inputs[0]); return m
def piel(name,c): return princ(name,c,.45,bump=(90,.12,.002))

BASE=dict(pared='F1ECE3',techo='F6F3EC',acento='2C6660',zocalo='F7F4EE',metal=('C79A4B',.24),marco=('2A2C2B',.35),
  roble=('C99B68','A8743F'),nogal=('7A4E30','4A2C1A'),encimera=('EFEAE1','A99B86','D9CDBA'),piedra=('23483F','D5DDCF','5C8374'),
  sofa=('2F6A63','24544E'),t1=('E58B74','D3745D'),t2=('F2ECE0','E2D9C8'),t3=('9FBDB2','86A89C'),t4=('E2B45C','CE9C40'),manta=('E08A74','EBA691'),alfombra=('E6DECF','D5CAB7'),
  cana=('D9B47C','BE9156'),cer1='3B7A71',cer2='E48A72',cer3='EDE7DB',maceta='C9795B',luz='FFD9A6',tinte=.58,
  cuadros=['F3EBDD','E8836B','F2C879','2F6F68','17373A'])
def materiales(noche,**k):
    """Repinta la biblioteca de Casa Maresol con la paleta de cada propiedad."""
    p={**BASE,**k}; A.make_mats(noche); q=lambda a,b:p[a][b]
    M.wall=princ('wall',p['pared'],.86,bump=(38,.05,.004)); M.ceil=princ('ceil',p['techo'],.92); M.accent=princ('accent',p['acento'],.8,bump=(30,.07,.004)); M.trim=princ('trim',p['zocalo'],.45)
    M.brass=princ('metal',q('metal',0),q('metal',1),metal=1); M.frame=princ('marco',q('marco',0),q('marco',1),metal=.4)
    for n,ax in (('oak','Z'),('oakx','X'),('oaky','Y')): setattr(M,n,wood(n,*p['roble'],ax))
    for n,ax in (('walnutz','Z'),('walnut','X'),('walnuty','Y')): setattr(M,n,wood(n,*p['nogal'],ax,rough=.36))
    M.stone=marble('stone',*p['encimera']); M.green=marble('green',*p['piedra'],scale=1.7,th=.03)
    M.sofa=fabric('sofa',*p['sofa']); M.coralf=fabric('t1',*p['t1']); M.cream=fabric('t2',*p['t2']); M.boucle=fabric('boucle',*p['t2'],scale=120,bump=.9); M.sage=fabric('t3',*p['t3']); M.mustard=fabric('t4',*p['t4']); M.throw=fabric('manta',*p['manta'],scale=90,bump=.9); M.rug2=fabric('alf2',*p['alfombra'],scale=90,bump=1.0)
    M.cane=wood('cane',*p['cana'],'Z',scale=2.2,rough=.5); M.ceramg=princ('c1',p['cer1'],.12,coat=.5); M.ceramc=princ('c2',p['cer2'],.2,coat=.4); M.ceram=princ('c3',p['cer3'],.32,bump=(14,.08,.006)); M.terra=princ('mac',p['maceta'],.8,bump=(40,.2,.004))
    M.glass=window_glass('glass',.95 if noche else p['tinte']); M.bulb=emis('bulb',p['luz'],26 if noche else 5)
    cu=p['cuadros']; M.bookc=[princ('bk%d'%i,c,.7) for i,c in enumerate(cu+['F3EBDD','C9D8CF'])]; M.cu=cu; M.noche=noche
    M.lisa=princ('lisa',p['acento'],.35,coat=.2); M.arena=princ('arena','CDB990',.95,bump=(3,.5,.05)); M.cesped=fabric('cesped','5E8A3E','3F6B2C',scale=60,bump=1.0,sheen=0); M.vela=princ('velo','F6F2EA',.9)
    return p

# ---------------------------------------------------------------- arquitectura
def _seg(a,b,d0,d1,z0,z1,t,mat,off=0,nm='muro'):
    (x0,y0),(x1,y1)=a,b
    if abs(y0-y1)<1e-6: s=1 if x1>x0 else -1; u,v=sorted((x0+s*d0,x0+s*d1)); return box(nm,u,v,y0-t/2+off,y0+t/2+off,z0,z1,mat)
    s=1 if y1>y0 else -1; u,v=sorted((y0+s*d0,y0+s*d1)); return box(nm,x0-t/2+off,x0+t/2+off,u,v,z0,z1,mat)
def muro(a,b,huecos=(),t=.14,z1=None,mat=None,zoc=(1,1)):
    """Muro recto con huecos (d0,d1,z0,z1[,'arco'|'marco']) medidos desde a."""
    z1=z1 or A.H; mat=mat or M.wall; Lg=math.dist(a,b); d=0; hs=sorted(huecos)
    for h in hs+[(Lg,Lg,0,0)]:
        if h[0]-d>1e-3:
            _seg(a,b,d,h[0],0,z1,t,mat)
            for s,o in zip(zoc,(1,-1)):
                if s: _seg(a,b,d,h[0],0,.09,.014,M.trim,o*(t/2+.007),'zoc')
        if h[1]>h[0]:
            if h[2]>0:
                _seg(a,b,h[0],h[1],0,h[2],t,mat)
            k=h[4] if len(h)>4 else ''
            if k=='arco': _arco(a,b,h[0],h[1],h[3],z1,t,mat)
            elif h[3]<z1-1e-3: _seg(a,b,h[0],h[1],h[3],z1,t,mat)
            if k=='marco':
                for e in (h[0]+.02,h[1]-.02): _seg(a,b,e-.022,e+.022,h[2],h[3],t+.03,M.oak,0,'mrc')
                _seg(a,b,h[0],h[1],h[3]-.045,h[3]+.003,t+.036,M.oakx if abs(a[1]-b[1])<1e-6 else M.oaky,0,'mrc')
        d=max(d,h[1])
def _pt(a,b,d,z,off):
    L=math.dist(a,b); ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L; return (a[0]+ux*d-uy*off,a[1]+uy*d+ux*off,z)
def _arco(a,b,d0,d1,zt,z1,t,mat):
    r=(d1-d0)/2; c=(d0+d1)/2; n=28; v=[]
    for i in range(n+1):
        an=pi-pi*i/n; d=c+r*math.cos(an); z=zt-r+r*math.sin(an)
        for o in (-t/2,t/2): v+= [_pt(a,b,d,z,o),_pt(a,b,d,z1,o)]
    f=[]
    for i in range(n): k=i*4; f+=[(k,k+4,k+5,k+1),(k+2,k+3,k+7,k+6),(k,k+2,k+6,k+4)]
    mesh('muro',v,f,mat)
def ventana(a,b,z0,z1,n=2,hz=(),marco=None,g=.045,vid=None):
    """Carpinteria y vidrio entre a y b. hz: alturas de travesanos."""
    fr=marco or M.frame; Lg=math.dist(a,b)
    for i in range(n+1): d=min(max(i*Lg/n,g/2),Lg-g/2); _seg(a,b,d-g/2,d+g/2,z0,z1,.08,fr,0,'mont')
    for z in (z0+g/2,z1-g/2,*hz): _seg(a,b,0,Lg,z-g/2 if z in (z0+g/2,z1-g/2) else z-g/3,z+g/2 if z in (z0+g/2,z1-g/2) else z+g/3,.07,fr,0,'mont')
    _seg(a,b,.01,Lg-.01,z0+.01,z1-.01,.006,vid or M.glass,0,'vid')
def piso(x0,x1,y0,y1,mat,z=0,e=.12): return box('piso',x0,x1,y0,y1,z-e,z,mat)
def techo(x0,x1,y0,y1,mat=None,z=None,e=.12): z=z or A.H; return box('techo',x0,x1,y0,y1,z,z+e,mat or M.ceil,tag='techo')
def cornisa_led(x0,x1,y0,y1,w=.38):
    H=A.H
    for a in ((x0,x1,y0,y0+w),(x0,x1,y1-w,y1),(x0,x0+w,y0+w,y1-w),(x1-w,x1,y0+w,y1-w)): box('plafon',*a,H-.16,H-.005,M.ceil,.02,2,tag='techo')
    for a in ((x0+w+.02,x1-w-.02,y0+w+.01,y0+w+.035),(x0+w+.02,x1-w-.02,y1-w-.035,y1-w-.01),(x0+w+.01,x0+w+.035,y0+w,y1-w),(x1-w-.035,x1-w-.01,y0+w,y1-w)): box('led',*a,H-.05,H-.03,M.led,tag='techo')
def vigas(x0,x1,ys,mat=None,h=.2,w=.14):
    for y in ys: box('viga',x0,x1,y-w/2,y+w/2,A.H-h,A.H,mat or M.oakx,.006,2,tag='techo')
def panel(a,b,z0,z1,mat,lado=1,e=.012,nm='panel'): return _seg(a,b,0,math.dist(a,b),z0,z1,2*e,mat,0,nm)
def listones(a,b,z0,z1,mat=None,lado=1,paso=.055,w=.032,e=.03,fondo=None):
    lado*=_sg(a,b); Lg=math.dist(a,b); panel(a,b,z0,z1,fondo or M.black,lado,.006); n=int(Lg/paso); mat=mat or M.oak
    for i in range(n): d=(i+.5)*Lg/n; _seg(a,b,d-w/2,d+w/2,z0,z1,e,mat,lado*(e/2+.006),'liston')
def molduras(a,b,n,z0=.25,z1=2.3,lado=1,mat=None):
    Lg=math.dist(a,b); w=Lg/n
    for i in range(n):
        p,q=i*w+.13,(i+1)*w-.13
        for (u,v,s,t) in ((p,q,z0,z0+.03),(p,q,z1-.03,z1),(p,p+.03,z0,z1),(q-.03,q,z0,z1)): _seg(a,b,u,v,s,t,.02,mat or M.wall,lado*.01,'mold')
def puerta(a,b,d0,d1,mat=None,alto=2.25,lado=1):
    _seg(a,b,d0+.03,d1-.03,.005,alto-.04,.045,mat or M.walnutz,0,'puerta'); _seg(a,b,d1-.13,d1-.115,.95,1.2,.05,M.brass,lado*.05,'pomo')
def _sg(a,b): return -1 if abs(a[0]-b[0])<1e-6 else 1
def cuadro(a,b,d0,d1,z0,z1,mat,lado=1,marco=None):
    lado*=_sg(a,b)
    _seg(a,b,d0,d1,z0,z1,.03,marco or M.oak,lado*.015,'cu'); _seg(a,b,d0+.02,d1-.02,z0+.02,z1-.02,.033,M.trim,lado*.0165,'cu'); k=min(.09,(d1-d0)*.09)
    o=_seg(a,b,d0+k,d1-k,z0+k,z1-k,.036,mat,lado*.018,'lienzo'); return o
def alfombra(x,y,sx,sy,mat,z=0,redonda=False,rz=0):
    if redonda: o=cyl('alf',sx/2,0,.02,0,0,mat,72,bev=.008); o.location=(x,y,z+.001); return o
    o=box('alf',-sx/2,sx/2,-sy/2,sy/2,0,.02,mat,.01,2); o.location=(x,y,z+.011); o.rotation_euler=(0,0,rz); return o
def focos(pts):
    A.downlights(pts)
def relleno(cuartos,noche,k=1.0):
    """Luz suave de relleno por cuarto: (x0,x1,y0,y1,intensidad)."""
    for x0,x1,y0,y1,e in cuartos:
        l=D.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=(x1-x0)*.75; l.size_y=(y1-y0)*.75; l.energy=e*(x1-x0)*(y1-y0)*(1.35 if noche else 2.7)*k; l.color=(1,.8,.58) if noche else (1,.94,.86); o=link(D.objects.new('a',l)); o.location=((x0+x1)/2,(y0+y1)/2,A.H-.19); o.visible_camera=False; o.visible_glossy=False

# ---------------------------------------------------------------- muebles (origen al centro, frente hacia -y)
def cama(tipo='canales',w=1.92,ropa=None,manta=None,coj=None):
    """Cabecera en +y; pies hacia -y."""
    r=ropa or M.linen; mt=manta or M.throw; c=coj or [M.sage,M.coralf]; Lc=2.04; h=Lc/2
    if tipo=='tarima': box('tar',-w/2-.35,w/2+.35,-h-.25,h+.1,0,.2,M.oaky,.012,3); z=.2
    else:
        z=.34; box('base',-w/2-.03,w/2+.03,-h-.03,h+.02,.14,z,M.oaky if tipo!='tapizada' else M.boucle,.03,3)
        for a in (-1,1):
            for b in (-1,1): cyl('pc',.03,0,.14,a*(w/2-.12),b*(h-.14),M.walnutz,20)
    hw=w/2+.12
    if tipo=='canales':
        n=11
        for i in range(n): x=-hw+(i+.5)*2*hw/n; hh=1.12+.24*math.sin(pi*(i+.5)/n); box('cab',x-hw/n,x+hw/n,h+.02,h+.17,.12,hh,M.coralf,.045,5)
    elif tipo=='tapizada':
        n=48; v=[]; q=[]
        for i in range(n+1): a=pi*i/n; q.append((-(hw+.28)*math.cos(a),.18*math.sin(a)**.5+h-.12))
        o=[]
        for k in range(24): u=-1+2*(k+.5)/24; x=u*(hw+.25); y=h+.1-.32*abs(u)**4; o.append(box('cab',x-(hw+.25)/24-.004,x+(hw+.25)/24+.004,y,y+.14,.08,1.05,M.boucle,.03,3))
    elif tipo=='cana':
        for k in range(4):
            rr=hw-.02-k*.2; tube('arc',[(rr*math.cos(t),h+.08,.55+rr*.85*math.sin(t)) for t in [pi*j/40 for j in range(41)]],.02 if k==0 else .013,M.cane)
        for a in (-1,1): tube('arcp',[(a*(hw-.02),h+.08,0),(a*(hw-.02),h+.08,.55)],.02,M.cane)
        for j in range(1,16): t=pi*j/16; tube('ray',[(.36*math.cos(t),h+.08,.55+.3*math.sin(t)),((hw-.03)*math.cos(t),h+.08,.55+(hw-.03)*.85*math.sin(t))],.007,M.cane)
    elif tipo in('panel','tarima'):
        box('cab',-hw-.55,hw+.55,h+.06,h+.12,0 if tipo=='tarima' else .15,1.15,M.walnut,.006,2)
        for i in range(1,8): x=-hw-.55+i*(2*hw+1.1)/8; box('cabr',x-.003,x+.003,h+.058,h+.0601,.16,1.14,M.black)
        cushion('cabc',w-.05,.1,.42,(0,h-.0,.82),M.boucle,puff=.1)
    elif tipo=='dosel':
        for a in (-1,1):
            for b in (-1,1): box('dos',a*(w/2+.05)-.025,a*(w/2+.05)+.025,b*(h+.05)-.025,b*(h+.05)+.025,0,2.25,M.brass,.004,2)
            box('dosl',a*(w/2+.05)-.02,a*(w/2+.05)+.02,-h-.05,h+.05,2.21,2.25,M.brass)
            box('dosw',-w/2-.05,w/2+.05,a*(h+.05)-.02,a*(h+.05)+.02,2.21,2.25,M.brass)
        cushion('cab',w,.13,.85,(0,h-.02,.75),M.coralf,puff=.08)
    cushion('col',w,Lc,.25,(0,0,z+.12),r,puff=.06,wrinkle=.003); cushion('edr',w+.2,1.5,.17,(0,-.3,z+.26),r,puff=.1,wrinkle=.02); cushion('dob',w+.21,.36,.1,(0,.3,z+.33),r,puff=.25,wrinkle=.012); cushion('mnt',w+.25,.62,.05,(0,-.74,z+.355),mt,puff=.12,wrinkle=.02)
    for s in (-1,1): cushion('al1',.78,.5,.2,(s*.48,.84,z+.46),r,rot=(1.05,0,0),puff=.6,pinch=.45); cushion('al2',.72,.46,.19,(s*.46,.67,z+.45),c[0],rot=(.95,0,0),puff=.6,pinch=.45)
    cushion('al3',.62,.32,.15,(0,.45,z+.44),c[1],rot=(.85,0,0),puff=.7,pinch=.5)
def mesita(mat=None,lamp=None,redonda=False):
    if redonda: cyl('mn',.23,0,.5,0,0,mat or M.stone,56,bev=.02); z=.5
    else:
        box('mn',-.24,.24,-.21,.21,.18,.52,mat or M.walnut,.012,3); box('mnc',-.22,.22,-.216,-.21,.2,.5,M.cane,.003,2); z=.52
        for a in (-1,1):
            for b in (-1,1): cyl('mnp',.013,0,.18,a*.19,b*.16,M.brass,16)
    lampara_mesa(0,.02,z,lamp or M.ceramg); libros(-.05,-.12,z,1)
def mesa_redonda(r=.62,mat=None,pie=None,h=.755):
    cyl('dt',r,h-.035,h,0,0,mat or M.oakx,80,bev=.012); lathe('dtp',[(.33,0),(.33,.02),(.12,.1),(.1,.4),(.14,.62),(.28,h-.035)],pie or M.oak,(0,0,0),64)
def mesa_rect(L=2.2,W=.95,mat=None,pata=None,h=.755,tipo='patas'):
    box('dt',-L/2,L/2,-W/2,W/2,h-.04,h,mat or M.oakx,.012,3)
    if tipo=='patas':
        for a in (-1,1):
            for b in (-1,1): lathe('dtp',[(.028,0),(.042,h-.04)],pata or M.oak,(a*(L/2-.14),b*(W/2-.12),0),24)
    else:
        for a in (-1,1): cyl('dtp',.24,0,h-.04,a*(L/2-.5),0,pata or M.green,56,bev=.01)
def silla2(mat=None):
    """Silla envolvente tapizada."""
    m=mat or M.coralf; cushion('sa',.5,.48,.12,(0,0,.44),m,puff=.3); n=15
    v=[];f=[]
    for i in range(n+1):
        a=pi*(-.12+1.24*i/n); hh=.78-.1*abs(1-2*i/n)**3
        for (r,z) in ((.235,.38),(.235,hh),(.285,hh),(.285,.38)): v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(n):
        for k in range(4): p=i*4+k; q=i*4+(k+1)%4; f.append((p,q,q+4,p+4))
    f+=[(3,2,1,0),(n*4,n*4+1,n*4+2,n*4+3)]; o=mesh('resp',v,f,m); bevel(o,.022,4)
    for a in (-1,1):
        for b in (-1,1): tube('sp',[(a*.16,b*.15,.4),(a*.21,b*.2,0)],.012,M.walnutz)
def silla3(mat=None):
    """Silla de madera con respaldo curvo y asiento tejido."""
    box('sa',-.23,.23,-.21,.21,.43,.455,mat or M.rug2,.012,3)
    for a in (-1,1): tube('sp',[(a*.2,-.2,0),(a*.2,-.19,.45),(a*.24,-.12,.66)],.014,M.oak); tube('sp',[(a*.19,.21,0),(a*.18,.21,.45),(a*.2,.2,.66)],.014,M.oak)
    tube('rs',[(.26*math.cos(t),.24*math.sin(t)-.02,.67+.06*math.sin(t)) for t in [pi*(-.12+1.24*j/20) for j in range(21)]],.015,M.oak); tube('rs2',[(0,.215,.73),(-.05,.2,.46)],.01,M.oak); tube('rs2',[(0,.215,.73),(.05,.2,.46)],.01,M.oak)
def butaca2(mat=None):
    """Butaca redonda de boucle."""
    m=mat or M.boucle; cyl('bb',.34,.05,.3,0,0,m,56,bev=.05); cushion('ba',.62,.6,.2,(0,-.04,.38),m,puff=.3); n=22; v=[];f=[]
    for i in range(n+1):
        a=pi*(-.14+1.28*i/n); hh=.74-.16*abs(1-2*i/n)**2.4
        for (r,z) in ((.3,.2),(.29,hh-.05),(.33,hh),(.4,hh),(.44,hh-.06),(.42,.12)): v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(n):
        for k in range(6): p=i*6+k; q=i*6+(k+1)%6; f.append((p,q,q+6,p+6))
    f+=[tuple(range(5,-1,-1)),tuple(n*6+k for k in range(6))]; o=mesh('br',v,f,m,True); s=o.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=2
def sofa_l(L=3.2,F=1.75,mat=None,izq=True,coj=None):
    """Sofa modular bajo con chaise."""
    m=mat or M.sofa; s=-1 if izq else 1; box('sb',-L/2,L/2,-.5,.5,.06,.24,m,.05,5); X=s*(L/2-.5); box('sb',X-.5,X+.5,-F,-.45,.06,.24,m,.05,5)
    n=3; w=L/n
    for i in range(n): x=-L/2+w*(i+.5); cushion('asi',w*.995,.98,.24,(x,0,.35),m,puff=.2); cushion('esp',w*.95,.26,.44,(x,.38,.62),m,rot=(-.1,0,0),puff=.2)
    cushion('asi',1.0,F-.45,.24,(X,-(F+.45)/2,.35),m,puff=.2); cushion('esp',.26,.8,.4,(s*(L/2-.1),-.1,.6),m,puff=.2)
    for i,(x,mt) in enumerate(zip((-L/2+.45,-L/2+.95,L/2-.55,L/2-1.05),coj or (M.coralf,M.cream,M.mustard,M.cream))): cushion('coj',.5-.04*(i%2),.48-.04*(i%2),.17,(x,.16-.05*(i%2),.68),mt,rot=(1.2,0,R.uniform(-.25,.25)),puff=.75,pinch=.7)
def sofa_curvo(rad=2.0,ang=1.5,mat=None,coj=None):
    """Sofa curvo; el centro de la curva queda hacia -y."""
    m=mat or M.sofa; n=36; v=[];f=[]; pf=[(rad-.95,.06),(rad-.97,.3),(rad-.93,.42),(rad-.4,.44),(rad-.3,.46),(rad-.28,.74),(rad-.22,.8),(rad-.08,.8),(rad-.02,.74),(rad,.4),(rad-.02,.06)]; K=len(pf)
    for i in range(n+1):
        u=-1+2*i/n; a=pi/2+u*ang/2; e=1-.06*max(0,abs(u)-.9)*10*.6
        for r,z in pf: c=rad-.5; rr=c+(r-c)*e; v.append((rr*math.cos(a),rr*math.sin(a)-rad+.5,z*(e if z>.1 else 1)))
    for i in range(n):
        for k in range(K): p=i*K+k; q=i*K+(k+1)%K; f.append((p,q,q+K,p+K))
    f+=[tuple(range(K-1,-1,-1)),tuple(n*K+k for k in range(K))]; o=mesh('scv',v,f,m,True); s=o.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=2
    for u,mt in zip((-.76,-.36,.62),coj or (M.coralf,M.cream,M.mustard)): a=pi/2+u*ang/2; r=rad-.45; cushion('coj',.48,.46,.17,(r*math.cos(a),r*math.sin(a)-rad+.5,.66),mt,rot=(1.2,0,a-pi/2),puff=.75,pinch=.7)
def mesa_centro(tipo='tambores',m1=None,m2=None):
    a,b=m1 or M.green,m2 or M.walnutz
    if tipo=='tambores': cyl('mc1',.46,.02,.36,0,0,a,64,bev=.012); cyl('mc2',.3,.02,.27,-.62,-.32,b,56,bev=.012); zt=libros(.12,-.1,.36,3,rz=.4); jarron(.12,-.1,zt,2,M.ceramc,.55); jarron(-.16,.2,.36,0,M.ceram,.85); ramas(-.16,.2,.6,.5,8)
    elif tipo=='organica':
        for (x,y,r,h,mt) in ((0,0,.55,.33,a),(.72,.28,.36,.25,b)):
            n=64; pf=[(1,h-.05),(1,h),(0,h)]; v=[(r*(1+.13*math.cos(2*t+x)+.07*math.sin(3*t))*math.cos(t)+x,r*(1+.13*math.cos(2*t+x)+.07*math.sin(3*t))*math.sin(t)*.8+y,z) for z in (h-.055,h) for t in [2*pi*i/n for i in range(n)]]; f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]; o=mesh('mc',v,f,mt); bevel(o,.018,3)
            for k in range(3): t=k*2.09+.5; cyl('mcp',.05,0,h-.05,x+r*.55*math.cos(t),y+r*.42*math.sin(t),mt,28)
        libros(.1,-.05,.33,3,rz=.3); jarron(-.22,.08,.33,1,M.ceramg,.8); ramas(-.22,.08,.55,.42,6)
    else: box('mc',-.65,.65,-.38,.38,.28,.33,a,.012,3); box('mc3',-.6,.6,-.33,.33,.08,.1,b,.005,2); [cyl('mcp',.018,0,.28,x*.6,y*.33,M.brass,20) for x in (-1,1) for y in (-1,1)]; libros(.25,0,.33,3,rz=.2); jarron(-.25,.05,.33,2,M.ceramc,.7); libros(-.2,0,.1,4)
def consola(L=1.5,mat=None):
    box('co',-L/2,L/2,-.18,.18,.74,.79,mat or M.walnut,.006,2)
    for x in (-L/2+.05,L/2-.05):
        for y in (-.14,.14): box('cop',x-.012,x+.012,y-.012,y+.012,0,.74,M.brass)
    lampara_mesa(L/2-.25,0,.79,M.ceramg); libros(-L/2+.3,0,.79,3); jarron(-.02,0,.79,1,M.terra,.7)
def espejo_redondo(r=.42):
    """En el plano xz, mirando a -y."""
    o=lathe('esp',[(0,0),(r,0),(r,.004),(0,.004)],M.mirror,(0,-.012,0),96); o.rotation_euler=(pi/2,0,0); tube('espm',[((r+.005)*math.cos(t*2*pi/72),-.012,(r+.005)*math.sin(t*2*pi/72)) for t in range(72)],.014,M.brass,True)
def tv_mueble(L=2.0,mat=None,tv=True):
    box('com',-L/2,L/2,-.21,.21,.16,.5,mat or M.walnut,.012,3); n=4
    for i in range(n): w=L/n; box('comc',-L/2+i*w+.012,-L/2+(i+1)*w-.012,-.222,-.21,.18,.48,M.cane,.004,2)
    for x in (-L/2+.12,L/2-.12): cyl('comp',.018,0,.16,x,0,M.brass,18)
    if tv: box('tv',-.68,.68,.16,.19,.78,1.56,M.screen,.006,3)
    jarron(L/2-.2,0,.5,0,M.ceramc,.8); ramas(L/2-.2,0,.72,.4,6); libros(-L/2+.3,0,.5,3)
def librero(W=1.6,Hh=2.3,cols=2,filas=5,fondo=None,mat=None):
    mx,mz=mat or M.oakx,mat or M.oak; box('lbk',-W/2,W/2,.13,.15,0,Hh,fondo or M.accent)
    for i in range(cols+1): x=-W/2+i*W/cols; box('lbv',x-.014,x+.014,-.17,.14,0,Hh,mz,.003,2)
    for j in range(filas+1): z=.02+j*(Hh-.035)/filas; box('lbh',-W/2,W/2,-.17,.14,z-.014,z+.014,mx,.003,2)
    s=(Hh-.035)/filas
    for i in range(cols):
        for j in range(filas):
            a=-W/2+i*W/cols+.05; b=a+W/cols-.1; z=.036+j*s; k=R.random()
            if k<.38: libros_v(a,a+(b-a)*R.uniform(.45,.75),0,z); jarron(b-.1,0,z,R.randint(0,2),R.choice((M.ceram,M.ceramc,M.ceramg,M.terra)),.62*min(1,s/.42))
            elif k<.65: zz=libros((a+b)/2+.08,0,z,R.randint(2,4)); jarron(a+.1,0,z,R.randint(0,2),R.choice((M.ceram,M.ceramc,M.ceramg)),.75*min(1,s/.42))
            elif k<.85: jarron((a+b)/2-.1,0,z,1,M.ceramg,.8*min(1,s/.42)); jarron((a+b)/2+.12,0,z,2,M.ceram,.8*min(1,s/.42))
            else: libros_v(a,b,0,z)
def cocina(L=4.2,arriba='muebles',frente=None,enc=None,salpica=None,alto=None,horno=.62,freg=.28):
    """Linea de cocina: fondo en y=0, frente hacia -y, de x=0 a x=L."""
    f=frente or M.oak; e=enc or M.stone; H=A.H; zt=alto or min(2.62,H-.02); box('kb',0,L,-.58,0,.1,.87,f,.002,2); box('kz',0,L,-.52,0,0,.1,M.black); n=max(3,round(L/.62)); s=L/n
    for i in range(n): box('kp',i*s+.004,(i+1)*s-.004,-.6,-.58,.11,.865,f,.003,2); box('kt',i*s+s*.3,(i+1)*s-s*.3,-.622,-.6,.8,.812,M.brass,.003,2)
    box('ke',0,L,-.63,0,.87,.905,e,.004,3); box('ks',0,L,-.012,0,.905,zt if arriba=='repisas' else 1.98,salpica or M.back)
    if arriba=='muebles':
        box('kal',0,L,-.36,0,1.98,zt,f,.002,2); q=L/n
        for i in range(n): box('kalp',i*q+.004,(i+1)*q-.004,-.378,-.36,1.985,zt-.005,f,.003,2)
        box('kled',.05,L-.05,-.315,-.3,1.97,1.978,M.led)
        if zt<H-.05: box('kalc',0,L,-.36,0,zt,H,M.wall)
    else:
        for z in (1.45,1.85): box('rep',.15,L-.15,-.25,-.01,z,z+.035,M.oakx,.005,2)
        for i in range(int(L/.42)):
            x=.35+i*.42
            if x<L-.25: jarron(x,-.13,1.485,R.randint(0,2),R.choice((M.ceram,M.ceramc,M.ceramg)),.5); lathe('taz',[(.03,0),(.045,.01),(.05,.08),(.046,.08),(.04,.015),(0,.012)],R.choice((M.ceram,M.ceramc)),(x+.18,-.13,1.485)); [lathe('pla',[(.04,0),(.11,.015),(.108,.02),(0,.008)],M.ceram,(x+.05,-.13,1.885+k*.014)) for k in range(4)]
    xh=L*horno; box('pl',xh-.38,xh+.38,-.55,-.1,.905,.911,M.screen,.003,2); box('hor',xh-.31,xh+.31,-.606,-.598,.18,.72,M.screen,.004,2); tube('hort',[(xh-.25,-.64,.68),(xh+.25,-.64,.68)],.008,M.brass)
    xf=L*freg; box('fgh',xf-.3,xf+.3,-.48,-.15,.9045,.9065,M.frame); tube('gr',[(xf,-.08,.905),(xf,-.08,1.22),(xf,-.1,1.27),(xf,-.15,1.3),(xf,-.21,1.29),(xf,-.25,1.24),(xf,-.25,1.17)],.012,M.brass); tube('gr2',[(xf,-.08,.98),(xf+.07,-.08,1.0)],.007,M.brass)
    box('tab',.25,.55,-.055,-.03,.905,1.3,M.walnutz,.012,3).rotation_euler=(-.1,0,0); xo=(xf+xh)/2
    for i,mt in enumerate((M.ceram,M.ceramc,M.ceram)): lathe('tar',[(.05,0),(.055,.01),(.055,.14-.02*i),(.04,.15-.02*i),(0,.15-.02*i)],mt,(xo-.14+.13*i,-.17,.905))
    box('caf',L-.45,L-.27,-.36,-.1,.905,1.2,M.ceramg,.02,4); box('caf2',L-.44,L-.28,-.4,-.2,.905,.93,M.black,.006,2); monstera(L-.13,-.2,.905,.26,7,M.leaf,M.ceram,.07,.12,big=.4)
def torre_alta(W=.7,mat=None,hn=False):
    """Columna: refrigerador integrado u horno."""
    f=mat or M.oak; zt=min(2.62,A.H-.02); box('ta',0,W,-.6,0,.05,zt,f,.002,2); box('tap',.004,W-.004,-.62,-.6,.1,1.9,f,.003,2); box('tap',.004,W-.004,-.62,-.6,1.91,zt-.01,f,.003,2); box('tat',.05,.064,-.645,-.62,.9,1.5,M.brass,.003,2)
    if hn: box('hor',.06,W-.06,-.626,-.619,1.0,1.5,M.screen,.004,2)
def isla(L=2.6,W=.95,cuerpo=None,tapa=None,n=3,banco=None,pend='cupulas',zp=1.85):
    """Centro en el origen; banquetas hacia -y."""
    box('is',-L/2+.05,L/2-.05,-W/2+.27,W/2-.03,.08,.87,cuerpo or M.oak,.004,2); box('isz',-L/2+.1,L/2-.1,-W/2+.32,W/2-.08,0,.08,M.black); box('ie',-L/2,L/2,-W/2,W/2,.87,.915,tapa or M.green,.008,3)
    for i in range(n):
        with en(-L/2+L*(i+.5)/n,-W/2-.12,pi+R.uniform(-.12,.12)): banqueta(0,0)
    lathe('ibo',[(.06,.915),(.15,.95),(.2,1.0),(.19,1.0),(.14,.955),(0,.93)],M.ceram,(L*.22,.05,0))
    for i in range(8): bpy_s('lim',.036,(L*.22+.09*math.cos(i*2.4)*(i<6)+.03*(i>5),.05+.09*math.sin(i*2.4)*(i<6),.985+(.045 if i>5 else 0)),M.orange if i%3==0 else M.lemon)
    jarron(-L*.3,.08,.915,0,M.ceramg,1.0); ramas(-L*.3,.08,1.2,.6,9,M.leaf2); libros(-.05,.05,.915,2,rz=.2)
    if pend=='cupulas':
        for x in (-L*.25,L*.25): lathe('gl',[(.002,zp+.12),(.06,zp+.105),(.1,zp+.07),(.125,zp+.01),(.13,zp-.03),(.124,zp-.03),(.118,zp+.01),(.09,zp+.06),(.0,zp+.105)],M.brass,(x,0,0),56); tube('glc',[(x,0,zp+.12),(x,0,A.H)],.003,M.black); bpy_s('glb',.042,(x,0,zp),M.bulb)
    elif pend=='barra': tube('bar',[(-L*.36,0,zp),(L*.36,0,zp)],.018,M.brass); box('barl',-L*.35,L*.35,-.012,.012,zp-.024,zp-.016,M.bulb); [tube('glc',[(x,0,zp),(x,0,A.H)],.0025,M.black) for x in (-L*.3,L*.3)]
    elif pend=='bolas':
        for x in (-L*.3,0,L*.3): bpy_s('bol',.11,(x,0,zp),M.globo); tube('glc',[(x,0,zp+.1),(x,0,A.H)],.003,M.brass)
def globos(x,y,z,n=6,r=.4):
    tube('gv',[(x,y,z),(x,y,A.H)],.008,M.brass)
    for i in range(n): a=i*2*pi/n; q=r*(.55+.45*(i%2)); zz=z-.12+.22*(i%3); p=(x+q*math.cos(a),y+q*math.sin(a),zz); tube('gb',[(x,y,z+.1),p],.006,M.brass); bpy_s('bol',.085+.03*(i%2),p,M.globo)
def aros(x,y,z,rs=(.55,.38),dz=.22):
    for k,r in enumerate(rs):
        t=[2*pi*i/72 for i in range(72)]; tube('ar',[(x+r*math.cos(a),y+r*math.sin(a),z+k*dz) for a in t],.014,M.brass,True); tube('arl',[(x+(r-.012)*math.cos(a),y+(r-.012)*math.sin(a),z+k*dz-.008) for a in t],.008,M.bulb,True)
        for a in (0,2.09,4.19): tube('arc',[(x+r*math.cos(a),y+r*math.sin(a),z+k*dz),(x,y,A.H)],.0018,M.black)
def farol(x,y,z,r=.36):
    o=bpy_s('far',r,(x,y,z),M.shade); o.scale=(1,1,.8); bpy_s('fb',.06,(x,y,z),M.bulb); tube('fc',[(x,y,z+r*.8),(x,y,A.H)],.003,M.black)
    for k in range(-6,7): zz=k/7; q=r*math.sqrt(1-zz*zz)*1.004; tube('fr',[(x+q*math.cos(t*2*pi/40),y+q*math.sin(t*2*pi/40),z+zz*r*.8) for t in range(40)],.0025,M.cane,True)
def aplique(z=1.75):
    """En la pared y=0, hacia -y."""
    cyl('apl',.012,z-.12,z+.12,0,-.08,M.brass,16); bpy_s('apb',.055,(0,-.08,z+.18),M.bulb); box('apr',-.02,.02,-.08,0,z-.02,z+.02,M.brass,.003,2)
def lavabo(L=1.6,n=2,espejo='arco',frente=None,enc=None):
    """Fondo en y=0, frente hacia -y, centrado en x."""
    f=frente or M.oak; box('lv',-L/2,L/2,-.5,0,.42,.8,f,.004,2); box('lve',-L/2-.03,L/2+.03,-.53,0,.8,.84,enc or M.green,.006,3); k=3
    for i in range(k): box('lvf',-L/2+i*L/k+.005,-L/2+(i+1)*L/k-.005,-.518,-.5,.43,.79,f,.004,2); box('lvt',-L/2+(i+.3)*L/k,-L/2+(i+.7)*L/k,-.538,-.518,.73,.742,M.brass,.002,2)
    for i in range(n):
        x=-L/2+L*(i+.5)/n; lathe('lbo',[(.08,.84),(.17,.87),(.205,.95),(.198,.955),(.16,.885),(0,.865)],M.porc,(x,-.27,0),64); tube('lbg',[(x,0,1.12),(x,-.14,1.12),(x,-.19,1.11),(x,-.2,1.08)],.011,M.brass); W,Hh=.31,1.0
        if espejo=='arco': pts=[(-W,0),(W,0),(W,Hh-W)]+[(W*math.cos(t*pi/24),Hh-W+W*math.sin(t*pi/24)) for t in range(1,24)]+[(-W,Hh-W)]
        elif espejo=='redondo': pts=[(.36*math.cos(t*2*pi/60),.42+.36*math.sin(t*2*pi/60)) for t in range(60)]
        else: pts=[(-W,0),(W,0),(W,.9),(-W,.9)]
        mesh('espb',[(x+a,-.016,1.24+b) for a,b in pts],[tuple(range(len(pts)))],M.mirror); tube('espbm',[(x+a,-.018,1.24+b) for a,b in pts],.011,M.brass,True)
    for x in ([-L/2,L/2] if n==1 else [-L/2,0,L/2]): cyl('apl',.012,1.62,1.9,x,-.09,M.brass,16); bpy_s('apb',.055,(x,-.09,1.95),M.bulb); box('apr',x-.02,x+.02,-.09,0,1.66,1.69,M.brass,.003,2)
    jarron(L/2-.18,-.18,.84,1,M.ceramc,.5); ramas(L/2-.18,-.18,.98,.28,5); box('lvr',-L/2+.05,L/2-.05,-.46,-.02,.17,.195,M.oakx,.004,2)
    for x in (-L*.3,0,L*.3):
        for i in range(3): cushion('tl',.36,.3,.075,(x,-.25,.235+i*.07),M.towel if i!=1 else M.sage,puff=.15,wrinkle=.004)
def inodoro():
    lathe('ino',[(.1,0),(.13,.01),(.12,.16),(.17,.32),(.2,.4),(.19,.42),(0,.42)],M.porc,(0,-.42,0),64).scale=(.95,1.28,1); box('inot',-.2,.2,-.2,0,.36,.95,M.porc,.03,5); o=lathe('inos',[(0,0),(.19,0),(.198,.012),(.19,.025),(0,.028)],M.porc,(0,-.44,.42),64); o.scale=(.95,1.25,1)
def ducha(x=0):
    """Cabezal en la pared y=0."""
    tube('dut',[(x,-.02,2.1),(x,-.38,2.1),(x,-.4,2.08)],.011,M.brass); lathe('duc',[(0,0),(.14,0),(.14,.012),(.02,.02),(.015,.05),(0,.05)],M.brass,(x,-.4,2.03),48); box('dre',x-.08,x+.08,-.48,-.32,.0065,.011,M.brass)
    for z in (1.1,1.3): o=cyl('dug',.035,0,.03,0,0,M.brass,28); o.location=(x,0,z); o.rotation_euler=(pi/2,0,0)
def banera(mat=None,patas=False):
    z=.12 if patas else 0; o=lathe('bnr',[(.26,z),(.3,z+.02),(.36,z+.3),(.4,z+.56),(.41,z+.58),(.39,z+.58),(.34,z+.3),(.27,z+.1),(0,z+.08)],mat or M.porc,(0,0,0),72); o.scale=(2.05,1,1)
    if patas: [bpy_s('bnp',.06,(a*.5,b*.2,.07),M.brass) for a in (-1,1) for b in (-1,1)]
    tube('bng',[(-.95,0,0),(-.95,0,.85),(-.92,0,.92),(-.85,0,.94),(-.72,0,.92),(-.7,0,.86)],.013,M.brass); box('bnt',.1,.3,-.44,.44,z+.585,z+.605,M.oaky,.006,2); jarron(.2,-.2,z+.605,2,M.ceramc,.35); cushion('bntl',.17,.26,.05,(.2,.18,z+.63),M.towel,puff=.2)
def sombrilla(x,y,mat,z=0,r=1.35,h=2.35):
    cyl('sob',.25,z,z+.07,x,y,M.stone,40,bev=.01); cyl('som',.022,z,z+h+.1,x,y,M.oak,20); v=[(x,y,z+h+.08)]; n=8; f=[]
    for i in range(n): a=2*pi*i/n; v.append((x+r*math.cos(a),y+r*math.sin(a),z+h-.35))
    for i in range(n): f.append((0,1+i,1+(i+1)%n))
    if isinstance(mat,tuple): ob=mesh('sot',v,f,mat[0]); ob.data.materials.append(mat[1]); [setattr(p,'material_index',i%2) for i,p in enumerate(ob.data.polygons)]
    else: mesh('sot',v,f,mat)
def hamaca(p,q,mat,flecha=.75):
    a,b=Vector(p),Vector(q); n=26; v=[];f=[]; d=(b-a); s=d.cross(Vector((0,0,1))).normalized()
    for i in range(n+1):
        u=i/n; c=a.lerp(b,u)-Vector((0,0,flecha*4*u*(1-u))); w=.52*math.sin(pi*u)**.45
        for k in range(9): t=-1+k/4; v.append(tuple(c+s*w*t+Vector((0,0,.2*abs(t)**2*math.sin(pi*u)))))
    for i in range(n):
        for k in range(8): j=i*9+k; f.append((j,j+1,j+10,j+9))
    mesh('ham',v,f,mat,True); cushion('coj',.5,.36,.14,tuple(a.lerp(b,.74)-Vector((0,0,flecha*4*.74*.26-.1))),M.coralf,rot=(0,.3,math.atan2(d.y,d.x)),puff=.6,pinch=.5)
def fogata(x,y,z,noche,r=.55):
    cyl('fog',r,z,z+.38,x,y,M.stone,64,bev=.02); cyl('fog2',r*.55,z+.375,z+.385,x,y,M.black,48)
    if noche: fl=emis('fuego','FF8A2E',14); [lathe('fl',[(0,0),(.035,.05),(.03,.13),(0,.26+.1*R.random())],fl,(x+R.uniform(-.17,.17),y+R.uniform(-.17,.17),z+.38),14) for i in range(11)]
def piscina(x0,x1,y0,y1,noche,z=0,prof=1.3,tile=None,borde=None):
    """Vaso, borde y agua. El hueco del piso lo deja quien la usa."""
    t=tile or azulejo('vaso','7CC9C4','62B7B5','D9EFEA',.05,.05,.2); b=borde or M.stone; zf=z-prof; e=.02
    box('pif',x0-.1,x1+.1,y0-.1,y1+.1,zf-.1,zf,t)
    for a in ((x0-.1,x0,y0-.1,y1+.1),(x1,x1+.1,y0-.1,y1+.1),(x0,x1,y0-.1,y0),(x0,x1,y1,y1+.1)): box('pim',*a,zf,z-.03,t)
    for a in ((x0-.35,x0+.02,y0-.35,y1+.35),(x1-.02,x1+.35,y0-.35,y1+.35),(x0,x1,y0-.35,y0+.02),(x0,x1,y1-.02,y1+.35)): box('pib',*a,z-.05,z+.025,b,.008,2)
    w=mesh('agu',[(x0,y0,z-.09),(x1,y0,z-.09),(x1,y1,z-.09),(x0,y1,z-.09)],[(0,1,2,3)],agua_piscina(noche))
    if noche:
        lz=emis('luzp','BFF3FF',30)
        for x in (x0+(x1-x0)*.25,x0+(x1-x0)*.75): cyl('lzp',.09,0,.01,0,0,lz,24).rotation_euler=(pi/2,0,0); D.objects[-1] if False else None; bpy.context.scene.collection.objects[-1].location=(x,y0+.012,z-.62)
        l=D.lights.new('lp','AREA'); l.size=x1-x0-.6; l.shape='RECTANGLE'; l.size_y=.5; l.energy=95; l.color=(.6,.95,1); o=link(D.objects.new('lp',l)); o.location=((x0+x1)/2,(y0+y1)/2,z-.14); o.visible_camera=False; o.visible_glossy=False
    return w

# ---------------------------------------------------------------- vegetacion exterior
_fr={}
def _fronda(L):
    k=round(L,1)
    if k in _fr and _fr[k].name in D.meshes: return _fr[k]
    v,f=[],[]; n=30; pts=[]
    for i in range(n+1): u=i/n; pts.append(Vector((L*u*.92,0,L*(.34*u-.72*u*u))))
    for i in range(1,n+1):
        p=pts[i]; d=(pts[i]-pts[i-1]).normalized(); fl=.34*L*math.sin(pi*(i/n)**.62*.95)+.04; up=Vector((-d.z,0,d.x))
        for sg in (-1,1):
            side=Vector((0,sg,0)); tip=p+side*fl*.8+d*fl*.5-Vector((0,0,fl*.42)); mid=p.lerp(tip,.4)+up*.03; w=d*.028*L/2; b=len(v); v+=[tuple(p-w*.6),tuple(mid-w),tuple(tip),tuple(mid+w),tuple(p+w*.6)]; f.append((b,b+1,b+2,b+3,b+4))
    for i in range(n): b=len(v); w=Vector((0,.018*(1-i/n)+.004,0)); v+=[tuple(pts[i]-w),tuple(pts[i+1]-w),tuple(pts[i+1]+w),tuple(pts[i]+w)]; f.append((b,b+1,b+2,b+3))
    m=D.meshes.new('fronda'); m.from_pydata(v,[],f); m.materials.append(M.leaf2); _fr[k]=m; return m
def palmera(x,y,z,h=6,L=2.3,n=17,inc=.35):
    a=R.random()*6.28; dx,dy=math.cos(a)*inc,math.sin(a)*inc; P=[(x+dx*(u**2)*h*.18,y+dy*(u**2)*h*.18,z+h*u) for u in [i/12 for i in range(13)]]
    c=tube('tron',P,.13,M.trunk)
    for i,p in enumerate(c.data.splines[0].points): p.radius=1.35-.6*(i/12)+(.25 if i==0 else 0)
    T=P[-1]
    for i in range(n):
        o=link(D.objects.new('fronda',_fronda(L))); k=i/n; o.location=T; o.rotation_euler=(R.uniform(-.25,.25),.75-1.5*k+R.uniform(-.12,.12),i*2.4); o.scale=(1,1,1)*Vector((1,1,1)) if False else (R.uniform(.85,1.1),)*3
    [bpy_s('coco',.11,(T[0]+.18*math.cos(k*2.1),T[1]+.18*math.sin(k*2.1),T[2]-.12),M.trunk) for k in range(3)]
def seto(x0,x1,y0,y1,z,h,dens=130,mat=None):
    """Seto de hojas; para el visor se exporta solo la caja."""
    b=box('seto',x0+.06,x1-.06,y0+.06,y1-.06,z,z+h-.06,mat or M.leaf2); v,f=leaf_mesh(.17,.1,.15,.6,3); m=D.meshes.new('hset'); m.from_pydata(v,[],f); m.materials.append(M.leaf2); m2=m.copy(); m2.materials.clear(); m2.materials.append(M.leaf)
    A_=2*(x1-x0+y1-y0)*h+(x1-x0)*(y1-y0); 
    for i in range(int(min(5200,A_*dens*1.5))):
        q=R.random()*A_; t=(x1-x0)*(y1-y0)
        if q<t: p=(R.uniform(x0,x1),R.uniform(y0,y1),z+h-.05); r=(R.uniform(.1,1),0,R.random()*6.28)
        elif R.random()<(x1-x0)/(x1-x0+y1-y0): s=R.choice((0,1)); p=(R.uniform(x0,x1),(y0,y1)[s]+(.04,-.04)[s],z+R.random()*h); r=(R.uniform(-1,.5),0,(pi,0)[s]+R.uniform(-.9,.9))
        else: s=R.choice((0,1)); p=((x0,x1)[s]+(.04,-.04)[s],R.uniform(y0,y1),z+R.random()*h); r=(R.uniform(-1,.5),0,(pi/2,-pi/2)[s]+R.uniform(-.9,.9))
        o=link(D.objects.new('hset',m if R.random()<.35 else m2)); o.location=p; o.rotation_euler=r; o['tag']='noexp'; o.scale=(R.uniform(.7,1.4),)*3
def arbol(x,y,z,h=5,r=2.2):
    """Arbol de copa ancha (hojas como laminas)."""
    tube('tron',[(x,y,z),(x+.1,y,z+h*.35),(x,y+.1,z+h*.6)],.16,M.trunk)
    for k in range(6): a=k*1.05; tube('ramg',[(x,y,z+h*.4),(x+r*.55*math.cos(a),y+r*.55*math.sin(a),z+h*.8)],.06,M.trunk)
    v,f=leaf_mesh(.26,.15,.15,.6,3); m=D.meshes.new('harb'); m.from_pydata(v,[],f); m.materials.append(M.leaf if R.random()<.5 else M.leaf2)
    for i in range(2300):
        a=R.random()*6.28; u=R.uniform(-1,1); q=R.uniform(.55,1.0); s=math.sqrt(1-u*u); o=link(D.objects.new('harb',m)); o.location=(x+r*q*s*math.cos(a),y+r*q*s*math.sin(a),z+h*.82+r*.5*q*u); o.rotation_euler=(R.uniform(-1,1),R.uniform(-1,1),R.random()*6.28); o.scale=(R.uniform(.8,1.5),)*3; o['tag']='noexp'
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r*.62); me=D.meshes.new('copa'); bm.to_mesh(me); bm.free(); me.materials.append(M.leaf2); o=link(D.objects.new('copa',me)); o.location=(x,y,z+h*.82); o.scale=(1,1,.5)
def pasto(x0,x1,y0,y1,z,n=2600):
    """Matas de cesped repetidas sobre el suelo verde."""
    ms=[]
    for q in range(3):
        v,f=[],[]
        for i in range(70):
            a=R.random()*6.28; r=.2*R.random()**.5; x,y=r*math.cos(a),r*math.sin(a); h=R.uniform(.03,.07); t=R.random()*6.28; w=.004; dx,dy=R.gauss(0,.02),R.gauss(0,.02); b=len(v); v+=[(x-w*math.cos(t),y-w*math.sin(t),0),(x+w*math.cos(t),y+w*math.sin(t),0),(x+dx,y+dy,h)]; f.append((b,b+1,b+2))
        m=D.meshes.new('pst'); m.from_pydata(v,[],f); m.materials.append(M.leaf if q else M.leaf2); ms.append(m)
    for i in range(n): o=link(D.objects.new('pst',R.choice(ms))); o.location=(R.uniform(x0,x1),R.uniform(y0,y1),z); o.rotation_euler=(0,0,R.random()*6.28); o.scale=(R.uniform(.8,1.3),)*3; o['tag']='noexp'
def suelo(x0,x1,y0,y1,z,mat,G=900):
    """Terreno alrededor de un hueco (para no cortar piscinas)."""
    for a in ((-G,G,-G,y0),(-G,G,y1,G),(-G,x0,y0,y1),(x1,G,y0,y1)):
        if a[1]>a[0] and a[3]>a[2]: mesh('sue',[(a[0],a[2],z),(a[1],a[2],z),(a[1],a[3],z),(a[0],a[3],z)],[(0,1,2,3)],mat)
def mata(x,y,z,h=.8,n=9): monstera(x,y,z,h,n,R.choice((M.leaf,M.leaf2)),big=1.3)

# ---------------------------------------------------------------- vistas (se marcan 'lejos': no van en la maqueta)
class lejos:
    def __enter__(s): s.a=set(D.objects)
    def __exit__(s,*k):
        for o in set(D.objects)-s.a: o['tag']='lejos'
def torres(noche):
    """Fachadas genericas con ventanas (encendidas de noche)."""
    def f(nm,col,vid,frac,w=4.6,h=3.4,mort=.55):
        m,t,out=new_mat(nm); L=t.links.new; uv,_=_uv(t); br=N(t,'ShaderNodeTexBrick'); br.offset=0
        for k,v in (('Scale',1),('Brick Width',w),('Row Height',h),('Mortar Size',mort),('Color1',(0,0,0,1)),('Color2',(1,1,1,1)),('Bias',0)): br.inputs[k].default_value=v
        L(uv,br.inputs['Vector']); p=_p(t); mx=N(t,'ShaderNodeMix',data_type='RGBA'); mx.inputs[6].default_value=hexc(vid); mx.inputs[7].default_value=hexc(col); L(br.outputs['Fac'],mx.inputs[0]); L(mx.outputs[2],p.inputs['Base Color']); mr=N(t,'ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.1; mr.inputs['To Max'].default_value=.75; L(br.outputs['Fac'],mr.inputs[0]); L(mr.outputs[0],p.inputs['Roughness'])
        if noche:
            b2=N(t,'ShaderNodeTexBrick'); b2.offset=0
            for k,v in (('Scale',1),('Brick Width',2.3),('Row Height',h),('Mortar Size',.32),('Color1',(0,0,0,1)),('Color2',(1,1,1,1)),('Bias',0)): b2.inputs[k].default_value=v
            L(uv,b2.inputs['Vector']); g=N(t,'ShaderNodeSeparateColor'); L(b2.outputs['Color'],g.inputs[0]); a=N(t,'ShaderNodeMath',operation='GREATER_THAN'); a.inputs[1].default_value=1-frac*.62; L(g.outputs[0],a.inputs[0]); i=N(t,'ShaderNodeMath',operation='SUBTRACT'); i.inputs[0].default_value=1; mxf=N(t,'ShaderNodeMath',operation='MAXIMUM'); L(br.outputs['Fac'],mxf.inputs[0]); L(b2.outputs['Fac'],mxf.inputs[1]); L(mxf.outputs[0],i.inputs[1]); u=N(t,'ShaderNodeMath',operation='MULTIPLY'); L(a.outputs[0],u.inputs[0]); L(i.outputs[0],u.inputs[1]); pw=N(t,'ShaderNodeMath',operation='POWER'); pw.inputs[1].default_value=5; L(g.outputs[0],pw.inputs[0]); q0=N(t,'ShaderNodeMath',operation='MULTIPLY'); L(u.outputs[0],q0.inputs[0]); L(pw.outputs[0],q0.inputs[1]); q=N(t,'ShaderNodeMath',operation='MULTIPLY'); q.inputs[1].default_value=.42; L(q0.outputs[0],q.inputs[0]); p.inputs['Emission Color'].default_value=hexc('FFCF8F'); L(q.outputs[0],p.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'
        L(p.outputs[0],out.inputs[0]); return m
    return [f('t0','E4DED2','4A666F',.42,9.5,3.5,.42),f('t1','AEB9BB','4E6D78',.38,2.4,3.6,.14),f('t2','DCC9B8','46606B',.45,14,3.4,.5),f('t3','7E989F','5E7F8A',.4,1.9,3.7,.1),f('t4','EFEAE0','54747D',.36,24,3.4,.62),f('t5','9FAFB2','3F5C68',.4,1.6,7.2,.12)]
def vista_ciudad(noche,z,seed=3,frente=70,bahia=900):
    """Ciudad alta: torres cercanas, calles y la bahia detras."""
    Q=random.Random(seed); T=torres(noche); v=princ('verde','4C7340',.95); c=princ('calle','4A4C4E',.9); ac=princ('acera','A7A49C',.9)
    with lejos():
        mesh('suelo',[(-3000,-3000,z),(3000,-3000,z),(3000,bahia,z),(-3000,bahia,z)],[(0,1,2,3)],ac); mesh('mar',[(-9000,bahia,z-1),(9000,bahia,z-1),(9000,9000,z-1),(-9000,9000,z-1)],[(0,1,2,3)],agua('mar','0E4A5C' if not noche else '0B2230','3B9AA0' if not noche else '1A3E4C',.05,1.5,.1))
        for y in range(-720,int(bahia),95): box('cal',-3000,3000,y-8,y+8,z,z+.2,c)
        for x in range(-1400,1500,110): box('cal',x-8,x+8,-900,bahia,z,z+.21,c)
        for ix in range(-13,14):
            for iy in range(-8,int((bahia-60)/95)):
                x=ix*110+Q.uniform(-14,14); y=40+iy*95+47+Q.uniform(-10,10); d=math.hypot(x,y); 
                if -70<y<frente and abs(x)<62: continue
                k=Q.random(); hh=Q.uniform(18,60) if k<.45 else Q.uniform(60,140) if k<.8 else Q.uniform(130,230)
                if abs(x)<95 and y<bahia: hh=min(hh,Q.uniform(12,-z*.45))
                w,dd=Q.uniform(24,38),Q.uniform(22,36); m=Q.choice(T); box('tor',x-w/2,x+w/2,y-dd/2,y+dd/2,z,z+hh,m)
                if hh>70: box('torc',x-w*.32,x+w*.32,y-dd*.32,y+dd*.32,z+hh,z+hh+Q.uniform(4,14),Q.choice(T))
                if Q.random()<.4: box('pod',x-w*.7,x+w*.7,y-dd*.7,y+dd*.7,z,z+Q.uniform(8,15),Q.choice(T))
        cp=princ('copa','4F7D3E',.95); mc=[]
        for q in range(3):
            bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=5); [setattr(w_,'co',w_.co*Q.uniform(.8,1.15)) for w_ in bm.verts]; me=D.meshes.new('cp'); bm.to_mesh(me); bm.free(); me.materials.append(cp); mc.append(me)
        for i in range(3600):
            if i%2: x=round(Q.uniform(-1300,1300)/110)*110+Q.choice((-11.5,11.5)); y=Q.uniform(-300,bahia-8)
            else: x=Q.uniform(-1300,1300); y=40+round(Q.uniform(-3,(bahia-60)/95))*95+Q.choice((-11.5,11.5))
            o=link(D.objects.new('cp',Q.choice(mc))); o.location=(x,y,z+3.2); o.scale=(Q.uniform(.6,1.2),)*3
        for i in range(60): x=Q.uniform(-2600,2600); w=Q.uniform(22,46); hh=Q.uniform(25,130); box('tor',x-w/2,x+w/2,bahia+2100,bahia+2130,z,z+hh,Q.choice(T))
        mesh('isl',[(-3000,bahia+2000,z+1),(3000,bahia+2000,z+1),(3000,bahia+2400,z+9),(-3000,bahia+2400,z+9)],[(0,1,2,3)],v)
def vista_canal(noche,z=-1.3,orilla=150):
    """Casas y palmeras al otro lado del agua, con la ciudad al fondo."""
    Q=random.Random(11); T=torres(noche); v=princ('verde','55803F',.95,bump=(.6,1,1.5)); w=princ('casaw','F4F1EA',.7); tj=princ('teja','B5694A',.8); vd=emis('ven','FFCF8F',1.6) if noche else princ('ven','4A6A74',.1)
    with lejos():
        mesh('mar',[(-9000,17.5,z),(9000,17.5,z),(9000,9000,z),(-9000,9000,z)],[(0,1,2,3)],agua('mar','0F5A66' if not noche else '0B2633','4FB0AA' if not noche else '1D4854',.9,.22,.06))
        mesh('ori',[(-900,orilla,z+1.2),(900,orilla,z+1.2),(900,orilla+260,z+3),(-900,orilla+260,z+3)],[(0,1,2,3)],v); box('mur',-900,900,orilla-1,orilla,z-1,z+1.4,w)
        for i in range(26):
            x=-520+i*41+Q.uniform(-6,6); y=orilla+22+Q.uniform(0,10); a,b,h=Q.uniform(11,16),Q.uniform(7,10),Q.choice((4.5,7.5,8)); box('casa',x-a,x+a,y-b,y+b,z+1,z+1+h,w); box('casat',x-a-.8,x+a+.8,y-b-.8,y+b+.8,z+1+h,z+1.6+h,Q.choice((w,tj)))
            for k in range(6):
                for q in range(1 if h<5 else 2): box('ven',x-a+1.4+k*(2*a-2)/6,x-a+1.4+k*(2*a-2)/6+(2*a-2)/9,y-b-.05,y-b,z+1.8+q*3.5,z+4+q*3.5,vd)
            box('mue',x-1,x+1,orilla-14,orilla,z+.6,z+.9,M.oaky)
        for i in range(70): palmera(Q.uniform(-540,540),orilla+Q.uniform(4,40),z+1.2,Q.uniform(7,13),3.4,12)
        cp=princ('copa','47763A',.95)
        for i in range(150): r=Q.uniform(3,6.5); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r); [setattr(q,'co',q.co*Q.uniform(.85,1.13)) for q in bm.verts]; me=D.meshes.new('cp'); bm.to_mesh(me); bm.free(); me.materials.append(cp); o=link(D.objects.new('cp',me)); o.location=(Q.uniform(-560,560),orilla+Q.uniform(34,75),z+3); o.scale=(1,1,.8)
        for i in range(110): x=Q.uniform(-2300,2300); g=Q.uniform(24,44); hh=Q.choice((40,60,90,120,160,190))*Q.uniform(.8,1.1)*(1.2 if abs(x-500)<500 else .7); y=2300+Q.uniform(-150,250); box('tor',x-g/2,x+g/2,y-15,y+15,0,hh,Q.choice(T))
def vista_oceano(noche,z,orilla=60):
    """Playa ancha y mar abierto hasta el horizonte."""
    Q=random.Random(5)
    with lejos():
        mesh('are',[(-4000,-900,z),(4000,-900,z),(4000,orilla-12,z),(-4000,orilla-12,z),(4000,orilla+30,z-2),(-4000,orilla+30,z-2)],[(0,1,2,3),(3,2,4,5)],M.arena); mesh('mar',[(-12000,orilla-6,z-.35),(12000,orilla-6,z-.35),(12000,16000,z-.35),(-12000,16000,z-.35)],[(0,1,2,3)],agua('mar','0B5470' if not noche else '10283A','2FA3AE' if not noche else '2A5662',.25,.5,.09,orilla))
        for i in range(46):
            x=Q.uniform(-150,150); y=Q.uniform(orilla*.35,orilla-8)
            if abs(x)<5 and y<14: continue
            c=Q.choice((M.coralf,M.cream,M.sage,M.mustard)); sombrilla(x,y,c,z-.3,1.5,2.3); box('tb',x+.5,x+1.2,y-1,y+.9,z-.2,z+.12,M.linen,.03,2)
        for i in range(34): s=Q.choice((-1,1)); palmera(s*Q.uniform(14,170),Q.uniform(2,16),z-.1,Q.uniform(6,11),2.9,15)
        bl=princ('casco','F6F5F0',.3)
        for x,y,s in ((-90,420,2),(160,700,2.4),(40,1100,3)): o=mesh('bo',[(-1.4*s,-4*s,z),(1.4*s,-4*s,z),(1.5*s,2*s,z),(0,6*s,z+.3),(-1.5*s,2*s,z),(-s,-3.6*s,z-1),(s,-3.6*s,z-1),(0,4.6*s,z-1)],[(0,1,2,3,4),(0,5,6,1),(1,6,7,3,2),(0,4,3,7,5)],bl); o.location=(x,y,0); mesh('vela',[(x,y+.3*s,z+1),(x+.5*s,y-3.6*s,z+1),(x,y+.4*s,z+12*s)],[(0,1,2)],bl)
def vista_jardin(noche,x0,x1,y0,y1,z=-.05,arboles=9):
    """Jardin cerrado con cesped, setos, palmeras y copas de los vecinos."""
    Q=random.Random(8)
    box('ces',x0-1,x1+1,y0,y1+1,z-.1,z,M.cesped); pasto(x0,x1,y0,y1-.6,z,int((x1-x0)*(y1-y0)*22)); seto(x0,x1,y1-.7,y1,z,2.3); seto(x0-.7,x0,y0,y1,z,2.3); seto(x1,x1+.7,y0,y1,z,2.3)
    with lejos():
        mesh('sue',[(-900,-900,z-.12),(900,-900,z-.12),(900,900,z-.12),(-900,900,z-.12)],[(0,1,2,3)],M.cesped); w=princ('casaw','F1ECE2',.7); tj=princ('teja','A9654A',.8)
        seto(-6,21,-6.6,-6,z,2.3); [arbol(-3+i*6.5,-10-(i%2)*2,z,7,3) for i in range(4)]
        for i in range(9): x=-90+i*23+Q.uniform(-4,4); y=y1+22+Q.uniform(0,10); box('casa',x-7,x+7,y-5,y+5,z,z+4,w); mesh('casat',[(x-8,y-6,z+4),(x+8,y-6,z+4),(x+8,y+6,z+4),(x-8,y+6,z+4),(x-5,y,z+6.4),(x+5,y,z+6.4)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],tj)
        for i in range(arboles): arbol(x0-6+(x1-x0+12)*i/(arboles-1)+Q.uniform(-1.5,1.5),y1+Q.uniform(4,9),z,Q.uniform(6,9),Q.uniform(2.6,3.8))
        for i in range(12): palmera(Q.uniform(x0-25,x1+25),y1+Q.uniform(3,24),z,Q.uniform(8,13),2.8,15)
def vista_barrio(noche,z):
    """Barrio de galerias: naves bajas con murales, calle y torres lejanas."""
    Q=random.Random(4); T=torres(noche); c=princ('calle','55575A',.9); ac=princ('acera','B5B1A8',.9); az=princ('azo','D8D4CB',.9); li=princ('linea','F0D060',.7)
    P=[['F7E7CE','F0503A','F9B233','1B4B8F','12263F'],['0F3D5E','22A39F','F3EFE0','F2668B','F9B233'],['F2668B','7A2E8E','F9B233','22A39F','F7E7CE'],['1D1D2B','F0503A','F7E7CE','22A39F','F9B233']]
    with lejos():
        mesh('sue',[(-2500,-200,z),(2500,-200,z),(2500,2500,z),(-2500,2500,z)],[(0,1,2,3)],ac); box('cal',-900,900,7,18,z,z+.05,c); [box('lin',x,x+3,12.4,12.6,z+.05,z+.06,li) for x in range(-300,300,8)]
        x=-190; i=0
        while x<190:
            w=Q.uniform(18,34); h=Q.uniform(5.5,9.5); y=23; o=box('nave',-w/2,w/2,-13,13,-h/2,h/2,arte('mu%d'%i,P[i%4],Q.choice((.13,.2,.28)),Q.choice(('manchas','arcos','cubos')),i)); o.location=(x+w/2,y+13,z+h/2); box('nat',x,x+w,y,y+26,z+h,z+h+.25,az); [box('ac',x+3+k*6,x+5+k*6,y+8,y+10,z+h,z+h+1.4,ac) for k in range(int(w/7))]; x+=w+Q.uniform(1,5); i+=1
        for i in range(220): x=Q.uniform(-700,700); y=Q.uniform(62,560); w=Q.uniform(14,34); h=Q.uniform(5,16); box('nave',x-w/2,x+w/2,y-10,y+10,z,z+h,Q.choice(T+[az,az]))
        for i in range(90): x=Q.uniform(-1700,1700); y=Q.uniform(1000,1900); w=Q.uniform(26,44); box('tor',x-w/2,x+w/2,y-15,y+15,z,z+Q.uniform(60,210),Q.choice(T))
        for i in range(24): palmera(-130+i*11+Q.uniform(-2,2),Q.choice((5.2,20.5)),z,Q.uniform(6,9),2.4,13)
        cars=[princ('car%d'%k,q,.2,coat=1) for k,q in enumerate(('F4F4F2','20262C','C8402F','2F6F8F'))]
        for i in range(16): x=-110+i*14+Q.uniform(-2,2); m=Q.choice(cars); box('car',x-2.1,x+2.1,16,17.8,z+.3,z+.95,m,.2,4); box('car2',x-1.2,x+1,16.15,17.65,z+.9,z+1.45,M.screen,.18,4)
def cielo(noche,elev=23,rot=33,nubes=1.0):
    A.mundo(noche); s=[n for n in bpy.context.scene.world.node_tree.nodes if n.type=='TEX_SKY'][0]
    if not noche: s.sun_elevation=math.radians(elev); s.sun_rotation=math.radians(rot)
    else: s.sun_rotation=math.radians(rot-95)
def luz_ext(noche,*ps):
    """Luces calidas de exterior (solo al atardecer): (x,y,z,tamano,vatios[,hacia arriba])."""
    if not noche: return
    for p in ps:
        l=D.lights.new('e','AREA'); l.size=p[3]; l.energy=p[4]; l.color=(1,.72,.42); o=link(D.objects.new('e',l)); o.location=p[:3]; o.visible_camera=False; o.visible_glossy=False
        if len(p)>5: o.rotation_euler=(pi,0,0)
def globo(noche):
    """Vidrio opalino para lamparas de bola."""
    M.globo=emis('globo','FFE6C4',7 if noche else 2.2)
