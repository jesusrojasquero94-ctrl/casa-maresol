"""Las diez propiedades conceptuales. Todas son ficticias y originales de Qiu Agency."""
from kit import *
import kit, apto as A
LEJ={'agua','isla','tor','torc','torl','cp','casa','pte','ptp','bo','mast','vela','vela2'}
C={}
def casa(H,exp=(.75,.9,.15,.8)):
    def d(f): C[f.__name__]=dict(f=f,H=H,exp=exp); return f
    return d
def baranda(a,b,z=0,postes=0):
    L=math.dist(a,b); kit._seg(a,b,0,L,z+.03,z+1.03,.012,M.rail,0,'rv'); kit._seg(a,b,0,L,z+1.03,z+1.07,.05,M.brass,0,'bar'); kit._seg(a,b,0,L,z-.02,z+.04,.07,M.frame,0,'barb')
def deck(x0,x1,y0,y1,mat,hueco=None,z=-.02,e=.2):
    if not hueco: return piso(x0,x1,y0,y1,mat,z,e)
    a,b,c,d=hueco; a-=.09; b+=.09; c-=.09; d+=.09
    for r in ((x0,x1,y0,c),(x0,x1,d,y1),(x0,a,c,d),(b,x1,c,d)): piso(*r,mat,z,e)
def cort(x0,x1,y,z1,mat=None): cortina(x0,x1,y,mat or M.sheer,z1=z1)
def tumb(x,y,rz=0,mat=None): A.tumbona(x,y,rz)
def sillas(x,y,pts,f,mats):
    for i,(dx,dy,rz) in enumerate(pts):
        with en(x+dx,y+dy,rz): f(mats[i%len(mats)])
def ronda(r,n,des=.5): return [(r*math.cos(2*pi*i/n+des),r*math.sin(2*pi*i/n+des),2*pi*i/n+des-pi/2) for i in range(n)]
def recta(L,W,n): return [(-L/2+L*(i+.5)/n,s*(W/2+.12),0 if s>0 else pi) for s in (1,-1) for i in range(n)]
def bano(x0,x1,y1,noche,muro_ducha,espejo='arco',L=1.7,n=2,tub=False,patas=False,frente=None,enc=None,izq=False,lav=None,d=1.15):
    """Bano al sur: lavabo e inodoro contra y=0, ducha en un extremo con vidrio."""
    w=x1-x0; s=-1 if izq else 1; xe=x0 if izq else x1
    a,b=sorted((xe,xe-s*d)); panel((a,.075),(b,.075),0,A.H,muro_ducha,1,.02); panel((xe-s*.075,0),(xe-s*.075,y1),0,A.H,muro_ducha,s,.02)
    with en((a+b)/2,.09,pi): ducha()
    kit._seg((xe-s*d,.07),(xe-s*d,1.5),0,1.43,.02,2.15,.01,M.shower,0,'duv'); kit._seg((xe-s*d,.07),(xe-s*d,1.5),1.42,1.44,0,2.15,.02,M.brass,0,'duf')
    xl=lav or (xe-s*(d+.95+L/2)); 
    with en(xl,.075,pi): lavabo(L,n,espejo,frente,enc)
    with en(xe-s*(d+.42),.075,pi): inodoro()
    if tub:
        with en(tub[0],tub[1],tub[2] if len(tub)>2 else 0): banera(patas=patas)

# ================================================================= 1. villa frente al canal
@casa(3.5,(.3,.75,-.02,1.0))
def coralina(n):
    materiales(n,pared='F4F0E8',acento='D9775F',sofa=('EFE8DB','DCD2C1'),t1=('DB7A62','C5654F'),t3=('8FB7B0','749D96'),t4=('D9B98A','C7A371'),manta=('D9775F','E59A84'),roble=('D3B48B','B8935F'),nogal=('A97C52','7D5735'),metal=('8A6A45',.32),marco=('6B5743',.4),encimera=('F3EEE4','CBB79B','E4D8C4'),piedra=('E9D9C3','B98F69','D8BE9E'),cer1='D9775F',cer2='2E8079',cuadros=['F6EEE2','DB7A62','F0C9A8','2E8079','1E4B50']); globo(n)
    tr=losa('trav','D8C7AC','CBB899','A8977C',1.2,.8,.3); te=losa('trave','D9CBB2','CCBC9F','AE9D82',1.0,1.0,.55); fl=estuco('cal','F1EBDF','E9E0D0',.7)
    piso(-.1,14.9,-.1,7.1,tr); techo(-.4,15.2,-.4,9.2,e=.35)
    muro((0,0),(14.8,0),[(8.2,9.2,0,2.4,'marco')]); puerta((0,0),(14.8,0),8.2,9.2,alto=2.4)
    muro((0,0),(0,7),[(3.6,6.4,.9,2.9)]); ventana((0,3.6),(0,6.4),.9,2.9,3); muro((14.8,0),(14.8,7)); muro((9.6,0),(9.6,7),[(3.15,4.15,0,2.6,'arco')]); muro((9.6,2.9),(14.8,2.9),[(.5,1.4,0,2.3,'marco')])
    muro((0,7),(14.8,7),[(.25,9.35,0,3.05),(9.95,14.55,0,3.05)],t=.2); ventana((.25,7),(9.35,7),0,3.05,4); ventana((9.95,7),(14.55,7),0,3.05,3)
    cornisa_led(.07,9.53,.07,6.9); vigas(9.67,14.73,(3.7,4.6,5.5,6.4))
    # cocina e isla
    with en(4.9,.075,pi): cocina(3.9,'repisas',frente=M.walnut,salpica=azulejo('sal','F3ECE0','E8DCCB','D9CDBB',.07,.2,.1))
    with en(.98,.075,pi): torre_alta(.88,M.walnutz)
    with en(2.7,2.35,pi): isla(2.8,1.0,M.walnutz,M.green,3,pend='cupulas',zp=2.0)
    with en(2.5,5.25): mesa_rect(2.4,1.0,M.oakx,M.green,tipo='tambor')
    sillas(2.5,5.25,recta(2.2,1.0,3),silla2,[M.cream,M.coralf]); globos(2.5,5.25,2.35,7,.55); lathe('fr',[(.05,.755),(.16,.8),(.2,.87),(.19,.87),(.15,.805),(0,.775)],M.ceramg,(2.5,5.25,0)); 
    for i in range(6): bpy_s('nar',.04,(2.5+.08*math.cos(i*1.05),5.25+.08*math.sin(i*1.05),.84),M.orange if i%2 else M.lemon)
    # sala
    alfombra(7.0,3.9,3.6,3.2,M.rug2)
    with en(7.35,2.35,pi): sofa_l(3.3,1.8)
    with en(6.9,4.0,0,.02): mesa_centro('organica',M.green,M.stone)
    for x,r in ((5.55,.5),(7.9,-.35)):
        with en(x,5.65,r): butaca2(M.coralf if r>0 else M.cream)
    with en(9.3,5.6,-pi/2): consola(1.6,M.walnut)
    with en(9.52,5.6,-pi/2,1.75): espejo_redondo(.5)
    cuadro((9.53,0),(9.53,7),1.0,2.7,1.1,2.5,arte('a1',M.cu,1.0,des=2),1); palma(.55,6.35,0,2.0,15,M.ceram,.27,.5,L=1.25); monstera(9.05,.6+.75,0,1.3,13,M.leaf,M.terra,.22,.4); cort(.3,1.1,6.8,3.05); cort(8.6,9.3,6.8,3.05); focos([(5.5,1.2),(7.2,1.2),(5.2,3.5),(3.8,3.7),(8.9,2.6)])
    # cuarto
    panel((14.73,2.97),(14.73,7),0,A.H,M.accent,1)
    alfombra(12.9,5.0,2.8,3.2,M.rug2)
    with en(13.55,5.0,-pi/2): cama('tapizada',manta=M.throw,coj=[M.cream,M.coralf])
    for y in (3.55,6.45):
        with en(14.4,y,-pi/2): mesita(M.stone,M.ceramg,True)
    with en(9.95,5.6,pi/2): tv_mueble(1.8)
    farol(12.3,5.0,2.55,.42); cort(10.0,10.5,6.8,3.05); cort(13.7,14.5,6.8,3.05); palma(10.1,6.5,0,1.6,13,M.ceram,.2,.38,L=.95)
    cuadro((9.6,2.97),(14.8,2.97),2.0,2.9,1.2,2.4,arte('a2',M.cu,1.3,'arcos',3),1); focos([(11.2,3.6),(13,3.6)])
    bano(9.67,14.73,2.83,n,azulejo('bz','E8A08C','DE8D78','F2E3D8',.05,.2,.1),'arco',1.7,2,enc=M.stone); alfombra(11.6,1.4,1.3,.7,M.rug2); monstera(10.0,2.45,0,.9,10,M.leaf,M.ceram,.16,.3); focos([(10.8,1.4),(12.3,1.4),(14.1,.9)])
    # exterior
    deck(-1.2,16,7.1,17.3,te,(1,9.5,10.2,14.2)); piscina(1,9.5,10.2,14.2,n,-.02,1.3,borde=te)
    box('dint',-.42,15.22,9.0,9.23,3.2,3.87,M.wall,tag='techo'); [box('col',x-.16,x+.16,8.75,9.07,0,3.5,M.wall) for x in (-.2,4.8,9.6,15.0)]
    for x in (11.2,12.3,13.9,15.0): tumb(x,12.4,pi)
    sombrilla(11.75,13.7,M.cream); sombrilla(14.45,13.7,M.cream)
    with en(12.4,8.1): mesa_rect(2.2,.95,M.oakx)
    sillas(12.4,8.1,recta(2.0,.95,3),silla3,[M.rug2])
    with en(3.4,8.15,0): sofa(0,0,0,2.2,M.cream)
    with en(3.4,8.15-.95+.02,0): cyl('mt',.35,0,.3,0,0,M.green,56,bev=.02)
    seto(-1.9,-1.2,7.1,17.2,-.1,1.7); seto(16,16.7,7.1,17.2,-.1,1.7); [palmera(x,y,-.1,h,2.5) for x,y,h in ((-.4,16.3,7),(15.3,16.2,8),(3.2,16.4,6.2),(-2.6,9,9),(17.6,10,9.5),(-1.5,-3,9),(5,-4,10),(12,-3.5,9),(16,-3,8))]
    box('mue',11.2,13.2,17.3,24,-.3,-.12,M.oaky); [cyl('pil',.12,-2,.35,x,y,M.oak,20) for x in (11.2,13.2) for y in (18.5,21,23.8)]; box('mur',-60,76,17.2,17.5,-2.5,.02,te)
    suelo(-1.25,16.05,-.4,17.2,-.16,M.cesped,900) if False else None
    with lejos():
        for a in ((-900,900,-900,-.1),(-900,-1.25,-.1,17.2),(16.05,900,-.1,17.2)): mesh('sue',[(a[0],a[2],-.16),(a[1],a[2],-.16),(a[1],a[3],-.16),(a[0],a[3],-.16)],[(0,1,2,3)],M.cesped)
    luz_ext(n,(3.4,8.1,3.3,1.6,30),(8,8.1,3.3,1.6,26),(12.4,8.1,3.3,1.6,30),(-.4,15.9,.0,.3,26,1),(15.3,15.8,.0,.3,26,1),(3.2,16,.0,.3,26,1)); vista_canal(n); cielo(n,30,40); relleno([(0,9.6,0,7,1.25),(9.7,14.7,3,7,1.1),(9.7,14.7,0,2.8,2.2)],n)
    return dict(sala=(5.1,3.75,1.55,60),cocina=(3.9,3.75,1.55,215),comedor=(4.55,5.9,1.55,165),cuarto=(11.35,5.9,1.5,110),bano=(11.6,1.75,1.5,170),terraza=(6.4,8.2,1.6,5,'e'),piscina=(10.4,11.3,1.6,250,'e'),muelle=(10.2,15.7,1.6,20,'e'))

# ================================================================= 2. estudio en el barrio de galerias
@casa(4.2,(.5,.8,.0,.8))
def mural(n):
    P=['F7E7CE','F0503A','F9B233','1B4B8F','12263F']
    materiales(n,pared='ECE9E3',acento='1F4FA8',sofa=('2350A6','183E86'),t1=('F2705B','DB5744'),t2=('EFEAE0','DCD4C6'),t3=('F2B53C','DE9E25'),t4=('F28AA0','DE6F88'),manta=('F2B53C','F6C968'),roble=('B98A58','8F6238'),nogal=('5A4030','36251A'),metal=('1C1D1F',.42),marco=('17181A',.4),encimera=('D9D6CF','8C8983','B5B1A9'),piedra=('2A2C30','8A8D92','4B4E54'),cer1='1F4FA8',cer2='F0503A',cuadros=P); globo(n)
    hm=estuco('horm','B9B6B0','9D9A94',.9,.55,.1); lb=ladrillo('lad','B4593F','8F4231','C9BFB2'); mi=estuco('micro','2A5BB5','2350A3',1.4,.6)
    piso(-.1,8.5,-.1,7.9,hm); techo(-.2,8.6,-.2,9.7,hm); muro((0,0),(8.4,0),[(4.6,5.6,0,2.3,'marco')]); puerta((0,0),(8.4,0),4.6,5.6,M.lisa); muro((0,0),(0,7.8)); muro((8.4,0),(8.4,7.8),mat=lb,zoc=(0,0))
    muro((0,7.8),(8.4,7.8),[(.15,8.25,0,3.85)],t=.2,mat=hm); ventana((.15,7.8),(8.25,7.8),0,3.85,8,(1.05,2.45),g=.05); vigas(0,8.4,(2.6,5.2),hm,.35,.3); [tube('duc',[(.1,y,3.65),(8.3,y,3.65)],.13,M.chrome) for y in (4.0,)]
    o=panel((.07,2.9),(.07,7.7),0,4.2,arte('muralg',P,.55,'manchas',4),-1,.012)
    # bano caja azul
    muro((5.9,0),(5.9,2.4),[(1.3,2.15,0,2.2,'marco')],.12,2.6,mi,(0,0)); muro((5.9,2.4),(8.33,2.4),(),.12,2.6,mi,(0,0)); box('techo',5.84,8.33,0,2.46,2.6,2.7,mi,tag='techo')
    bano(5.96,8.33,2.34,n,azulejo('bz','F2705B','E85F49','F7E7CE',.1,.1,.12),'redondo',.76,1,frente=M.walnut,enc=M.stone,lav=6.37,d=.92)
    for o in [o for o in D.objects if o.name.startswith('ino')]: pass
    # cocina negra
    neg=princ('negro','1B1D20',.42); 
    with en(4.35,.075,pi): cocina(3.5,'repisas',neg,M.stone,azulejo('sal','F9B233','F2A51E','F7E7CE',.12,.12,.12))
    with en(.82,.075,pi): torre_alta(.74,neg)
    with en(2.35,2.3,pi): isla(2.5,.9,neg,M.oakx,3,pend='bolas',zp=2.15)
    # sala
    alfombra(2.1,5.5,3.0,3.0,arte('alfm',['EFEAE0','F0503A','EFEAE0','F9B233','1B4B8F'],.8,'arcos',1))
    with en(.72,5.5,pi/2): sofa_l(3.1,1.7,izq=True,coj=(M.coralf,M.sage,M.mustard,M.cream))
    with en(2.45,5.2,.4,.02): mesa_centro('tambores',M.lisa,M.walnutz)
    with en(3.75,6.6,-.9): butaca2(M.sage)
    with en(3.95,4.35,-2.2): butaca2(M.mustard)
    lampara_pie(.5,7.35,1.75); palma(4.85,7.4,0,1.5,13,M.lisa,.2,.36,L=.72); 
    # dormitorio en tarima tras mampara de acero
    ventana((5.25,4.9),(5.25,7.65),0,2.7,4,(1.05,),vid=M.shower); box('tarm',5.35,8.33,4.05,7.65,0,.14,M.oakx,.01,2)
    with en(7.22,5.85,-pi/2,.14): cama('tarima',1.7,manta=M.throw,coj=[M.mustard,M.coralf])
    ne=emis('neon','FF4F7B',14 if n else 6); tube('neo',[(8.31,5.0+.055*i,2.55+.34*math.sin(i*.42)+.12*math.sin(i*.9)) for i in range(32)],.014,ne)
    with en(6.4,2.75,0): pass
    with en(7.35,2.62,pi): librero(1.5,2.2,2,5,M.lisa,M.walnut)
    monstera(5.65,7.25,.14,1.2,12,M.leaf,M.ceram,.2,.36); focos([(1.5,1.3),(3.4,1.3),(2,3.6),(4.4,4),(6.8,3.4)]); globos(2.2,5.5,2.7,6,.45)
    # balcon
    piso(-.2,8.6,7.9,9.7,hm,-.02,.2); baranda((-.15,9.6),(8.55,9.6)); box('mb',-.35,-.2,7.8,9.7,-.2,4.4,hm); box('mb',8.6,8.75,7.8,9.7,-.2,4.4,hm)
    with en(1.2,8.7,pi/2+.2): butaca(0,0,0,M.cream)
    with en(2.9,8.75,-pi/2-.2): butaca(0,0,0,M.mustard)
    cyl('mt',.24,0,.45,2.05,8.95,M.coralf if False else M.ceramc,48,bev=.02); mata(6.2,9.2,0); monstera(7.9,8.6,-.02,1.2,12,M.leaf,M.lisa,.2,.36); palma(.2,9.2,-.02,1.5,13,M.terra,.2,.36,L=.8)
    vista_barrio(n,-9.5); cielo(n,30,-28); relleno([(0,5.3,0,7.7,1.25),(5.4,8.3,2.6,7.7,1.1)],n)
    l=D.lights.new('b','AREA'); l.size=1.4; l.energy=42 if n else 55; l.color=(1,.9,.8); o=link(D.objects.new('b',l)); o.location=(7.1,1.2,2.55); o.visible_camera=False; o.visible_glossy=False
    return dict(sala=(3.55,5.5,1.55,285),cocina=(4.55,2.2,1.55,250),centro=(4.65,3.55,1.55,330),cama=(5.75,3.5,1.55,40),bano=(6.75,1.45,1.5,165),ventana=(4.55,5.85,1.55,215),balcon=(4.6,8.7,1.6,5,'e'))

# ================================================================= 3. bungalow con jardin
@casa(3.0,(.38,.75,-.05,1.35))
def jazmin(n):
    materiales(n,pared='F6F1E6',acento='8CA184',sofa=('F0E9DB','DDD3C0'),t1=('C9785B','B36247'),t2=('F4EEE1','E3DAC8'),t3=('93AB8B','7A9372'),t4=('E3BE6B','CFA750'),manta=('93AB8B','AFC3A6'),alfombra=('E9DFC9','D8CBB0'),roble=('C49A6C','A0744A'),nogal=('8A5E3C','5E3C24'),metal=('B08D57',.3),marco=('F5F1E8',.45),encimera=('F2EDE2','B5A78F','DCD2BF'),piedra=('F2EDE2','B5A78F','DCD2BF'),cer1='6F8F6A',cer2='C9785B',cuadros=['F4EEE1','93AB8B','E3BE6B','C9785B','44583F']); globo(n)
    bt=azulejo('barro','B9775A','A86749','D8C8B2',.3,.3,.45,.5,.5,.004); ve=princ('verdeg','7F9678',.45); tb=tarima('tab','C89F72','AF8354',.16,1.8)
    piso(-.1,15.1,-.1,6.3,tb); piso(10.3,15.1,-.1,6.25,bt,.004,.01); piso(-.1,4.55,-.1,2.55,damero('dam','F2ECDF','8CA184',.3,.2),.004,.01); techo(-.5,15.5,-.5,7.2,e=.18)
    muro((0,0),(15,0),[(5.2,6.2,0,2.3,'marco'),(7.2,9.4,.95,2.35),(11.6,13.4,1.15,2.3)]); puerta((0,0),(15,0),5.2,6.2,ve,2.3); ventana((7.2,0),(9.4,0),.95,2.35,3,(1.65,)); ventana((11.6,0),(13.4,0),1.15,2.3,3)
    muro((0,0),(0,6.2),[(3.6,5.2,.9,2.3)]); ventana((0,3.6),(0,5.2),.9,2.3,2,(1.6,)); muro((15,0),(15,6.2)); muro((4.6,0),(4.6,6.2),[(3.0,3.9,0,2.25,'marco')]); muro((0,2.6),(4.6,2.6),[(3.3,4.15,0,2.25,'marco')]); muro((10.4,0),(10.4,6.2),[(2.0,4.6,0,2.55,'arco')],.22)
    muro((0,6.2),(15,6.2),[(.8,3.8,0,2.4),(5.2,9.8,0,2.4),(11.2,14.4,0,2.4)],t=.2)
    for a,b,k in ((.8,3.8,4),(5.2,9.8,6),(11.2,14.4,4)): ventana((a,6.2),(b,6.2),0,2.4,k,(.6,1.2,1.8),g=.05)
    vigas(4.67,10.3,(1,2.1,3.2,4.3,5.4)); vigas(10.5,14.93,(1,2.1,3.2,4.3,5.4)); molduras((0,6.1),(.8,6.1),1,lado=-1) if False else None
    # sala
    alfombra(7.5,3.4,3.4,2.6,M.rug2)
    with en(7.5,1.35,pi): sofa(0,0,0,2.4,M.cream)
    with en(7.5,3.15,.0,.02): mesa_centro('rect',M.oakx,M.cane)
    for x,r in ((5.75,pi/2+.35),(9.25,-pi/2-.35)):
        with en(x,3.9,r): butaca(0,0,0,M.sage)
    with en(4.85,5.0,pi/2): librero(1.5,2.3,2,5,ve,M.oak)
    with en(4.9,1.7,pi/2): consola(1.2,M.walnut)
    with en(4.68,1.7,pi/2,1.65): espejo_redondo(.36)
    cuadro((10.29,0),(10.29,6.2),.35,1.55,1.1,2.2,arte('a1',M.cu,1.2,des=5),1); colgante(7.5,3.3,2.05,.36,M.cane); lampara_pie(9.75,.6,1.6); palma(9.45,5.55,0,1.6,13,M.terra,.2,.36,L=.72); cort(4.85,5.3,6.02,2.6); cort(9.7,10.1,6.02,2.6); focos([(5.8,1.2),(9.3,2.6)])
    # cocina comedor
    with en(14.93,.12,-pi/2-pi/2): cocina(4.3,'repisas',ve,M.oakx,azulejo('sal','F6F1E4','EDE5D3','D9CFBC',.1,.1,.1),horno=.18,freg=.56)
    with en(12.6,3.9): mesa_redonda(.7,M.oakx,M.oak)
    sillas(12.6,3.9,ronda(.95,5),silla3,[M.rug2]); farol(12.6,3.9,2.0,.34); jarron(12.6,3.9,.755,0,M.ceramg,.9); ramas(12.6,3.9,1.0,.5,9); cort(10.7,11.3,6.02,2.6); cort(14.3,14.8,6.02,2.6)
    with en(14.65,5.3,-pi/2): librero(1.1,1.9,1,4,ve,M.oak)
    monstera(10.85,.7+.6,0,1.1,12,M.leaf,M.terra,.19,.35); focos([(12.6,1.5),(11.4,2.6),(14,2.6)])
    # cuarto
    panel((0,2.67),(4.6,2.67),0,1.15,ve,1); alfombra(2.1,4.5,2.6,2.6,M.rug2)
    with en(1.95,3.85,pi): cama('dosel',1.75,manta=M.throw,coj=[M.sage,M.coralf])
    for x in (.62,3.28):
        with en(x,2.95,pi): mesita(M.walnut,M.ceramc)
    with en(.4,5.6,pi/2): butaca(0,0,0,M.cream) if False else None
    colgante(1.95,4.2,2.42,.26,M.cane); cort(.35,.85,6.02,2.6); cort(3.75,4.2,6.02,2.6); monstera(4.2,5.65,0,1.1,12,M.leaf,M.ceram,.17,.32); cuadro((4.53,0),(4.53,6.2),4.2,5.3,1.15,2.1,arte('a2',M.cu,1.6,des=8),1); focos([(4.0,3.3),(1,5.4)])
    bano(.07,4.53,2.53,n,azulejo('bz','8FA887','7F9A76','F2ECDF',.075,.15,.1,.5),'arco',1.35,1,enc=M.stone,frente=M.oak,izq=True,lav=2.95); 
    with en(3.55,1.7,pi/2) if False else en(2.1,1.98,0): pass
    panel((2.0,2.53),(4.53,2.53),0,.01,M.wall) if False else None
    monstera(4.2,.5,0,.8,9,M.leaf,M.terra,.14,.26,big=.8); focos([(1.8,1.4),(3.4,1.4),(.7,.9)])
    # patio
    deck(3.6,15.6,6.3,10.4,bt); deck(-.6,3.6,6.3,8.2,bt); vista_jardin(n,-3.5,18,6.4,17.5,-.08)
    for x in (5.2,8.0,10.8): [box('per',x-.07,x+.07,y-.07,y+.07,0,2.6,M.oak) for y in (6.75,9.9)]; box('perv',x-.05,x+.05,6.4,10.3,2.6,2.78,M.oaky)
    for i in range(13): box('perl',4.8,11.2,6.5+i*.3,6.55+i*.3,2.78,2.88,M.oakx)
    v,f=leaf_mesh(.12,.06,.15,.6,3); mh=D.meshes.new('hjz'); mh.from_pydata(v,[],f); mh.materials.append(M.leaf); fl=D.meshes.new('fjz'); v,f=leaf_mesh(.05,.03,.1,.3,2); fl.from_pydata(v,[],f); fl.materials.append(M.porc)
    for i in range(2600): o=link(D.objects.new('jz',mh if i%4 else fl)); o.location=(R.uniform(4.7,11.3),R.uniform(8.0,10.3),2.86+R.gauss(0,.07)-(.25*R.random() if R.random()<.3 else 0)); o.rotation_euler=(R.uniform(-1,1),R.uniform(-1,1),R.random()*6.28); o['tag']='noexp'
    with en(8.0,8.3): mesa_rect(2.4,.95,M.oakx)
    sillas(8.0,8.3,recta(2.2,.95,3),silla3,[M.rug2]); hamaca((12.0,11.2,1.75),(15.8,12.6,1.75),rayas('hr','F4EEE1','C9785B',.09,1)); [cyl('poh',.07,-.1,2.1,x,y,M.oak,20) for x,y in ((11.9,11.16),(15.9,12.64))]
    for y0,x0,x1 in ((6.6,4.0,12.0),(10.5,4.0,12.0)): P=[(x0+(x1-x0)*i/24,y0,2.98-.16*abs(math.sin(i*pi/8))) for i in range(25)]; tube('gui',P,.005,M.black); [bpy_s('gub',.028,(p[0],p[1],p[2]-.04),M.bulb) for p in P[1::2]]
    with en(1.4,7.3,pi): sofa(0,0,0,1.9,M.sage,False)
    for x,y in ((-.2,8.7),(3.9,11.2),(5.6,12.5),(9.6,13.8),(1.2,12.8),(16.6,9.5),(-1.8,10.6)): mata(x,y,-.08,1.0,11)
    [palmera(x,y,-.1,h,2.3) for x,y,h in ((-2.2,15.5,6),(16.8,15,7),(-2,-3,8),(6,-4,9),(14,-4,8))]
    luz_ext(n,(6.6,8.3,2.55,1.6,34),(9.4,8.3,2.55,1.6,34),(1.4,7.6,2.7,1.2,22),(16.6,14.6,.1,.3,30,1),(-2,15.2,.1,.3,30,1),(7,16.6,.1,.4,34,1),(12.5,16.6,.1,.4,34,1)); cielo(n,38,20); relleno([(4.7,10.3,0,6.2,1.3),(10.5,15,0,6.2,1.3),(0,4.5,2.7,6.2,1.3),(0,4.5,0,2.5,2.4)],n)
    return dict(sala=(6.2,4.9,1.55,150),salon2=(8.9,2.75,1.55,300),cocina=(11.5,2.3,1.55,120),comedor=(13.9,4.9,1.55,235),cuarto=(3.75,4.75,1.5,235),bano=(2.35,1.75,1.5,150),pergola=(5.9,9.3,1.6,75,'e'),jardin=(8.9,12.2,1.6,195,'e'))

# ================================================================= 4. casa pop con patio
@casa(3.1,(.3,.6,-.08,.75))
def mandarina(n):
    P=['FFF4E4','FF7A2F','FFB3C7','A9CF46','E5386D']
    materiales(n,pared='FFF6EA',acento='FF8A3D',sofa=('F58FAE','E07596'),t1=('FF8A3D','EE7327'),t2=('FFF4E4','F0E2CC'),t3=('B5D35A','9DBD40'),t4=('FFC94D','F2B52E'),manta=('FF8A3D','FFA768'),alfombra=('FFF1DE','F2DFC4'),roble=('D9AE78','BC8A50'),nogal=('A8683A','7B4823'),metal=('E3E5E6',.1),marco=('FFFDF8',.35),encimera=('FFF9F0','F0C9A8','FBE8D6'),piedra=('F7A9BD','FFF4E4','F9C6D2'),cana=('E6BE86','CC9C5E'),cer1='E5386D',cer2='FF7A2F',maceta='FF7A2F',cuadros=P); globo(n)
    dm=damero('dam','FFF6EA','FF8A3D',.5,.12); d2=damero('dam2','FFF6EA','F7A9BD',.3,.15); lm=princ('lima','B5D35A',.32,coat=.3); ro=princ('rosa','F9B7C8',.7); te=losa('terra','F6DCC6','F0CFB4','FFF4E4',.6,.6,.5)
    piso(-.1,15.1,-.1,6.4,dm); piso(10.7,15.1,2.6,6.35,tarima('tab','E6C59A','D6AE7C',.16,1.6),.004,.01); piso(10.7,15.1,-.1,2.55,d2,.004,.01); techo(-.4,15.4,-.4,7.4,e=.22)
    muro((0,0),(15,0),[(6.0,7.0,0,2.35,'marco')]); puerta((0,0),(15,0),6.0,7.0,princ('fucsia','E5386D',.3,coat=.3),2.35); muro((0,0),(0,6.3)); muro((15,0),(15,6.3)); muro((10.6,0),(10.6,6.3),[(3.2,4.2,0,2.45,'arco')]); muro((10.6,2.6),(15,2.6),[(.45,1.3,0,2.2,'arco')])
    muro((4.4,0),(4.4,6.3),[(.9,3.0,0,2.7,'arco'),(3.5,5.6,0,2.7,'arco')],.24,mat=ro)
    muro((0,6.3),(15,6.3),[(.6,3.8,0,2.5),(5.0,10.0,0,2.5),(11.3,14.4,0,2.5)],t=.2); ventana((.6,6.3),(3.8,6.3),0,2.5,3); ventana((5,6.3),(10,6.3),0,2.5,4); ventana((11.3,6.3),(14.4,6.3),0,2.5,3)
    # cocina lima
    with en(.075,.35,pi/2): cocina(4.6,'repisas',lm,M.stone,azulejo('sal','FFB3C7','F99FB7','FFF6EA',.1,.1,.1),horno=.35,freg=.7)
    with en(.95,.075,pi): torre_alta(.75,lm) if False else None
    with en(2.75,3.15): mesa_redonda(.72,M.stone,M.lisa)
    sillas(2.75,3.15,ronda(.92,4,.8),silla2,[M.coralf,M.sofa,M.sage,M.mustard]); globos(2.75,3.15,2.25,8,.5)
    lathe('fr',[(.05,.755),(.16,.8),(.2,.87),(.19,.87),(.15,.805),(0,.775)],M.ceramg,(2.75,3.15,0)); [bpy_s('nar',.045,(2.75+.09*math.cos(i*1.05),3.15+.09*math.sin(i*1.05),.845),M.orange) for i in range(6)]
    with en(3.6,.4,pi): consola(1.1,M.lisa)
    palma(.5,5.8,0,1.6,13,M.lisa,.2,.36,L=.9); focos([(1.6,1.5),(3.5,1.6),(2.0,5.0)])
    # sala
    alfombra(7.4,3.3,3.3,3.3,arte('alfm',['FFF4E4','FF7A2F','FFF4E4','E5386D','B5D35A'],.95,'arcos',0),redonda=True)
    with en(7.5,1.5,pi): sofa_curvo(2.1,1.5,coj=(M.coralf,M.cream,M.sage))
    with en(7.35,3.3,0,.02): mesa_centro('organica',M.green,M.lisa)
    for x,r in ((5.75,.75),(9.2,-.75)):
        with en(x,4.85,r): butaca2(M.mustard if r>0 else M.sage)
    o=panel((5.2+2.1,.07),(9.9,.07),.0,3.1,arte('muralm',P,.6,'arcos',2),1); aros(7.4,3.3,2.45,(.6,.4)); lampara_pie(9.95,.7,1.7); monstera(10.15,5.75,0,1.3,13,M.leaf,M.ceramg,.2,.38); palma(4.95,5.8,0,1.7,13,M.lisa,.21,.38,L=.95)
    with en(10.3,1.7,-pi/2): tv_mueble(1.7,M.lisa); focos([(6,3),(9,3)])
    # cuarto rosa
    panel((14.93,2.67),(14.93,6.3),0,3.1,ro,1); alfombra(12.9,4.45,2.6,2.6,M.rug2,redonda=True)
    with en(13.8,4.45,-pi/2): cama('canales',1.8,manta=M.throw,coj=[M.sofa,M.mustard])
    for y in (3.1,5.8):
        with en(14.62,y,-pi/2): mesita(M.lisa,M.ceramg,True)
    with en(10.95,5.35,pi/2): librero(1.2,2.0,2,4,ro,M.oak)
    globos(12.6,4.45,2.5,5,.32); cort(10.9,11.4,6.1,2.7); cort(14.3,14.8,6.1,2.7); focos([(11.6,3.2),(13,3.2)])
    bano(10.67,14.93,2.53,n,azulejo('bz','FF9A5C','FF8A45','FFF4E4',.05,.05,.1),'redondo',1.5,2,frente=lm,enc=M.stone); alfombra(12.3,1.35,.9,.9,M.sofa,redonda=True); focos([(11.8,1.3),(13.2,1.3),(14.3,.8)])
    # patio con piscina
    deck(-1.2,16.2,6.4,15.2,te,(4.2,10.8,9.6,12.8)); piscina(4.2,10.8,9.6,12.8,n,-.02,1.2,azulejo('vaso','FFB3C7','F7A0B8','FFF4E4',.08,.08,.2),M.stone)
    st=(princ('so1','FF8A3D',.9),princ('so2','FFF8EE',.9)); sombrilla(12.6,11.9,st); sombrilla(2.5,11.9,st)
    for x in (12.0,13.3): tumb(x,11.2,pi)
    for x in (1.9,3.0): tumb(x,11.2,pi)
    with en(7.5,7.9): mesa_redonda(.55,M.stone,M.lisa)
    sillas(7.5,7.9,ronda(.85,4,.8),silla3,[M.coralf])
    fl=princ('flot','FF6F91',.25,coat=.5); a=[2*pi*i/40 for i in range(40)]; tube('flo',[(8.9+.42*math.cos(t),11.6+.42*math.sin(t),-.03) for t in a],.13,fl,True); tube('flo2',[(6.3+.36*math.cos(t),10.7+.36*math.sin(t),-.03) for t in a],.12,princ('flot2','FFC94D',.25,coat=.5),True)
    w=muro((-1.2,15.2),(16.2,15.2),(),.2,2.4,ro,(0,0)); muro((-1.2,6.4),(-1.2,15.2),(),.2,2.4,ro,(0,0)); muro((16.2,6.4),(16.2,15.2),(),.2,2.4,ro,(0,0)); [ (maceta(x,14.4,-.02,.3,.55,M.lisa),arbol(x,14.4,.3,1.9,.75)) for x in (.5,4.5,11.5,14.5)]
    [palmera(x,y,-.1,h,2.4) for x,y,h in ((7.6,17,8),(-2.6,13,8.5),(17.8,12,9),(2,18,9.5),(13,18,8),(0,-3,8),(8,-4,9),(15,-3,8))]
    with lejos(): suelo(-1.2,16.2,-.1,15.2,-.3,M.cesped); [arbol(-22+i*7,24+3*math.sin(i*2),-.2,8,3.2) for i in range(8)]
    cielo(n,36,28); relleno([(4.6,10.5,0,6.3,1.3),(0,4.3,0,6.3,1.3),(10.7,15,2.7,6.3,1.2),(10.7,15,0,2.5,2.4)],n)
    return dict(sala=(6.9,5.3,1.55,175),salon2=(9.6,3.9,1.55,250),cocina=(3.35,4.75,1.55,215),cuarto=(12.0,5.6,1.5,125),bano=(12.4,1.75,1.5,165),patio=(9.9,8.6,1.6,320,'e'),piscina=(8.3,14.1,1.6,188,'e'))

# ================================================================= 5. casa patio japandi
@casa(2.9,(.55,.9,.1,1.25))
def kumo(n):
    materiales(n,pared='EFE9DE',acento='B9AD98',techo='F3EEE4',zocalo='EFE9DE',sofa=('CFC5B3','B8AD9A'),t1=('A8583F','8F4730'),t2=('F0EADF','DED5C5'),t3=('8A8F7C','737866'),t4=('C7A878','B09161'),manta=('8A8F7C','A3A894'),alfombra=('DDD3C1','CBBFA9'),roble=('C9A77C','A98455'),nogal=('4B3527','2B1D14'),metal=('26241F',.45),marco=('2A2723',.45),encimera=('55514A','8C867B','6E695F'),piedra=('3E3C38','77726A','57534C'),cer1='3F443B',cer2='A8583F',cer3='E3DACA',maceta='57524A',cuadros=['EFE7D8','3F443B','C7A878','A8583F','2A2723']); globo(n)
    ta=tarima('tab','D2B58D','BE9C6F',.2,2.2,.4); mc=estuco('mc','DAD0BF','CDC1AD',1.0,.7); pz=losa('piz','4A4946','403F3C','2E2D2B',.6,.6,.45); gr=estuco('grav','CFC8BA','A9A294',30,.95,.9)
    piso(-.1,6.05,-.1,8.1,ta); piso(6.05,9.95,-.1,1.45,ta); piso(9.95,15.1,-.1,8.1,ta); piso(10.07,15,-.0,2.83,pz,.005,.01); techo(-.4,6.4,-.4,8.8,e=.2); techo(6.4,9.6,-.4,1.8,e=.2); techo(9.6,15.4,-.4,8.8,e=.2)
    muro((0,0),(15,0),[(7.0,8.0,0,2.3,'marco')],mat=mc); puerta((0,0),(15,0),7.0,8.0,M.walnutz,2.3); muro((0,0),(0,8),mat=mc); muro((15,0),(15,8),mat=mc)
    muro((6,1.4),(6,8),[(.1,6.5,0,2.5)],.12); ventana((6,1.5),(6,7.9),0,2.5,4); muro((10,1.4),(10,8),[(1.75,6.5,0,2.5)],.12); ventana((10,3.15),(10,7.9),0,2.5,3); muro((6,1.4),(10,1.4),[(.1,3.9,0,2.5)],.12); ventana((6.1,1.4),(9.9,1.4),0,2.5,3)
    muro((10,0),(10,1.4),(),.12) if False else None; muro((10,2.9),(15,2.9),[(3.7,4.6,0,2.3,'marco')])
    muro((10.0,1.4),(12.0,1.4),(),.1) if False else None
    muro((0,8),(6,8),[(.8,5.2,0,2.5)]); ventana((.8,8),(5.2,8),0,2.5,3); muro((10,8),(15,8),[(1.0,4.2,0,2.5)]); ventana((11,8),(14.2,8),0,2.5,2); listones((0.07,3.4),(.07,7.93),0,2.9,M.oak,-1)
    vigas(.07,5.94,(.9,2,3.1,4.2,5.3,6.4,7.4),M.oakx,.16,.09)
    # cocina
    with en(4.75,.075,pi): cocina(4.0,'muebles',M.oak,M.stone,mc,alto=2.4)
    with en(.75,.075,pi): torre_alta(.68,M.oak)
    with en(2.8,2.15,pi): isla(2.6,.85,M.walnutz,M.stone,3,pend='barra',zp=1.8)
    # sala
    alfombra(2.7,5.75,3.4,2.8,M.rug2)
    with en(.95,5.75,pi/2): sofa_l(3.0,1.6,coj=(M.coralf,M.cream,M.sage,M.cream))
    with en(2.75,5.6,.2,.02): mesa_centro('organica',M.walnut,M.stone)
    with en(4.55,6.9,-.7): butaca(0,0,0,M.cream)
    with en(4.75,5.0,-2.2): butaca(0,0,0,M.cream)
    farol(2.75,5.6,2.15,.48); jarron(.45,3.75,0,0,M.ceramg,2.0); ramas(.45,3.75,.6,1.3,7); lampara_pie(.4,7.6,1.5); focos([(1.4,1.3),(3.8,1.3),(4.8,3.4)]); cort(.3,.85,7.8,2.65,M.sheer)
    # pasillo
    with en(9.2,.3,pi): consola(1.2,M.walnut)
    cuadro((6,.07),(10,.07),2.55,3.85,1.1,2.1,arte('a1',M.cu,1.1,des=6),1); focos([(6.8,.75),(8.2,.75),(9.6,.75),(11.5,2.2)])
    # patio
    box('grava',6.06,9.94,1.46,8,-.14,-.03,gr); w=muro((6,8),(10,8),(),.12,2.9,M.wall,(0,0)); listones((6.06,7.94),(9.94,7.94),0,2.9,M.walnutz,-1)
    for i,(x,y) in enumerate(((6.9,2.3),(7.45,3.0),(7.0,3.75),(7.5,4.5),(7.05,5.3),(7.6,6.05))): o=cyl('pas',.34,-.05,.03,0,0,pz,28,bev=.012); o.location=(x,y,0); o.scale=(1,.78,1)
    tube('tron',[(8.7,5.4,-.1),(8.75,5.3,.7),(8.5,5.1,1.5),(8.6,5.3,2.3)],.07,M.trunk); rj=leafmat('arce','B5482C','D9713A'); v,f=leaf_mesh(.11,.07,.1,.4,2); mh=D.meshes.new('harc'); mh.from_pydata(v,[],f); mh.materials.append(rj)
    for q in range(7): a=q*.9; tube('ramg',[(8.6,5.2,1.6+.1*q),(8.6+.8*math.cos(a),5.2+.8*math.sin(a),2.2+.12*q)],.018,M.trunk)
    for i in range(1500): a=R.random()*6.28; u=R.random()**.5; o=link(D.objects.new('harc',mh)); o.location=(8.6+1.15*u*math.cos(a),5.2+1.15*u*math.sin(a),2.45+.5*R.gauss(0,.6)*(1.1-u)+.25*math.sin(3*a)); o.rotation_euler=(R.uniform(-.7,.7),R.uniform(-.7,.7),R.random()*6.28); o['tag']='noexp'
    cyl('pil',.42,-.05,.42,8.9,2.5,M.stone,56,bev=.03); cyl('pila',.36,.4,.41,8.9,2.5,agua('agp','2B3B38','4A615B',3,.01),48); tube('cn',[(9.8,2.5,.75),(9.05,2.5,.62)],.025,M.cane)
    for x,y,s in ((9.3,6.9,.45),(6.6,7.2,.35),(9.45,3.9,.3)): o=bpy_s('roca',s,(x,y,0),M.stone); o.scale=(1.2,.9,.62)
    for x,y in ((9.4,7.5),(8.2,7.5),(6.45,6.6),(9.55,4.6),(6.4,4.5),(8.2,6.9)): mata(x,y,-.05,.55,10)
    box('ban',6.15,6.6,1.7,3.6 if False else 1.7001,.36,.42,M.oaky) if False else None
    # cuarto
    alfombra(12.8,5.5,3.0,3.2,M.rug2)
    with en(13.55,5.45,-pi/2): cama('tarima',1.8,manta=M.throw,coj=[M.cream,M.coralf])
    listones((14.93,2.97),(14.93,7.93),1.15,2.9,M.oak,1)
    for y in (4.0,6.9): cyl('mn',.2,0,.4,14.55,y,M.walnutz,48,bev=.02); farol(14.5,y,1.35,.17)
    with en(10.9,7.2,pi/2+.7) if False else en(11.0,7.25,.4+pi*0): butaca2(M.cream)
    jarron(10.5,3.4,0,1,M.ceramg,2.2); ramas(10.5,3.4,.6,1.2,6); cuadro((10,2.97),(15,2.97),1.2,2.6,1.05,2.15,arte('a2',M.cu,.9,'arcos',5),1); focos([(11.6,3.7),(13.2,3.7),(11.2,6.2)])
    # bano de piedra con tina
    lm=losa('piz2','827E75','77736B','57544E',.6,.3,.4); panel((11.4,.075),(15,.075),0,2.9,lm,1); panel((14.92,0),(14.92,2.83),0,2.9,lm,1)
    with en(12.2,.09,pi): lavabo(1.5,1,'redondo',M.oak,M.stone)
    with en(10.55,.075,pi): inodoro() if False else None
    with en(14.25,1.45,pi/2): banera(M.stone)
    with en(13.45,.09,pi): ducha()
    listones((10.07,2.83),(13.6,2.83),0,2.9,M.oak,-1) if False else None
    with en(11.0,.075,pi): inodoro()
    monstera(10.4,2.45,0,.9,9,M.leaf,M.ceramg,.16,.3); focos([(12,1.4),(14.2,1.4)])
    vista_jardin(n,-3,18,8.3,14,-.1,8); [palmera(x,y,-.1,h,2.2) for x,y,h in ((3,13,7),(12.5,12.5,8),(7.5,12,9),(3,-4,8),(12,-4,9))]
    luz_ext(n,(8.6,4.7,.05,.35,26,1),(9.5,7.2,.05,.25,12,1),(6.5,6.9,.05,.25,12,1),(8,1.9,2.6,1.0,16),(3,12.8,.1,.4,30,1),(12.5,12.8,.1,.4,30,1)); cielo(n,42,25); relleno([(0,6,3.2,8,1.25),(0,6,0,3.1,1.3),(6,10,0,1.4,1.6),(10,15,3,8,1.2),(10,15,0,2.8,4.2)],n)
    return dict(sala=(4.0,4.35,1.5,310),cocina=(4.75,2.75,1.55,235),ventana=(4.9,5.95,1.5,235),pasillo=(8.1,.85,1.55,15),patio=(7.6,4.0,1.55,35,'e'),cuarto=(11.35,4.6,1.5,60),bano=(12.6,1.85,1.5,135))

# ================================================================= 6. apartamento alto en la ciudad
@casa(3.0,(.8,.95,0,.9))
def nocturna(n):
    materiales(n,pared='D8D3CB',acento='1D2A3A',techo='E9E5DE',zocalo='22262B',sofa=('24364D','182639'),t1=('B4713F','98582B'),t2=('D9D0C2','C4B9A8'),t3=('5F7484','4A5E6E'),t4=('C99A4E','B2833A'),manta=('B4713F','C98A5A'),alfombra=('8E8B88','77736F'),roble=('6E4D35','47301F'),nogal=('3B2A20','1F1510'),metal=('C9A05A',.2),marco=('121417',.4),encimera=('1C1E21','C9B48A','4A4D52'),piedra=('1C1E21','C9B48A','4A4D52'),cer1='1D2A3A',cer2='B4713F',cer3='CFC7BA',maceta='2B2F34',cuadros=['E3DACC','1D2A3A','C99A4E','B4713F','5F7484']); globo(n); M.cane=wood('cane2','6E4D35','47301F','Z',2.2,.5)
    ta=azulejo('esp','6B4A33','55392A','2A1B12',.09,.52,.32,.5,.3,.0012,.05,pi/4,.5); ng=princ('grafito','23262A',.4); mb=marble('marn','24262A','CDB98F','55585E',1.1,.1,.03); mw=marble('marb','EDE9E2','8F887C','C9C1B4',1.0,.12)
    piso(-.1,13.1,-.1,6.9,ta); piso(.07,4.93,.07,2.63,mw,.005,.01); techo(-.2,13.2,-.2,8.7); muro((0,0),(13,0),[(5.6,6.6,0,2.4,'marco')]); puerta((0,0),(13,0),5.6,6.6,ng,2.4); muro((0,0),(0,6.8)); muro((13,0),(13,6.8)); muro((5,0),(5,6.8),[(3.1,4.1,0,2.5,'marco')]); muro((0,2.7),(5,2.7),[(3.6,4.5,0,2.4,'marco')])
    muro((0,6.8),(13,6.8),[(.1,4.9,0,2.8),(5.1,12.9,0,2.8)],t=.16,mat=ng); ventana((.1,6.8),(4.9,6.8),0,2.8,3); ventana((5.1,6.8),(12.9,6.8),0,2.8,4); cornisa_led(5.07,12.93,.07,6.7); cornisa_led(.07,4.93,2.77,6.7,.3)
    # cocina en el muro este, isla
    with en(12.93,5.05,-pi/2): cocina(3.9,'muebles',ng,mb,mb,alto=2.6)
    with en(12.93,1.13,-pi/2): torre_alta(.72,ng,True)
    with en(10.75,3.1,-pi/2): isla(2.7,.95,M.walnutz,mb,3,pend='barra',zp=1.75)
    # comedor y sala
    with en(10.7,5.75): mesa_redonda(.6,mb,M.brass)
    sillas(10.7,5.75,ronda(.85,4,.3),silla2,[M.sage,M.cream]); aros(10.7,5.75,2.0,(.42,.28),.2)
    alfombra(7.3,3.9,3.6,3.4,M.rug2,redonda=True)
    with en(7.0,2.1,pi): sofa_curvo(2.2,1.6,coj=(M.coralf,M.cream,M.mustard))
    with en(7.25,3.95,0,.02): mesa_centro('tambores',mb,M.brass)
    for x,r in ((5.85,.7),(8.75,-.6)):
        with en(x,5.55,r): butaca2(M.coralf if r>0 else M.cream)
    aros(7.2,3.9,2.25,(.75,.52,.3),.2); listones((5.07,.1),(5.07,2.95),0,3,M.walnutz,-1); cuadro((5.07,0),(5.07,6.8),4.45,6.0,.95,2.35,arte('a1',M.cu,.9,des=3),-1); panel((6.8,.07),(9.4,.07),0,3,mb,1); 
    with en(8.1,.35,pi): tv_mueble(2.2,M.walnut)
    monstera(5.5,6.3,0,1.4,14,M.leaf2,M.ceramg,.22,.4); palma(12.5,6.3,0,1.7,13,M.ceramg,.2,.38,L=.9); focos([(6.2,1.2),(9.6,1.2),(9.4,3.2),(12,2),(12,4)])
    # cuarto
    panel((.07,2.77),(.07,6.8),0,3,M.accent,-1); alfombra(2.2,4.75,2.8,3.0,M.rug2)
    with en(1.3,4.75,pi/2): cama('panel',1.85,manta=M.throw,coj=[M.sage,M.coralf])
    for y in (3.3,6.2):
        with en(.4,y,pi/2): mesita(M.walnut,M.ceramc)
    for y in (3.3,6.2): bpy_s('bol',.09,(.5,y,1.55),M.globo); tube('glc',[(.5,y,1.63),(.5,y,3)],.003,M.brass)
    with en(4.7,5.55,-pi/2): tv_mueble(1.7,M.walnut)
    aros(2.4,4.75,2.45,(.5,),.2); cort(.12,.7,6.62,2.9); cort(4.3,4.88,6.62,2.9); focos([(3.8,3.3),(3.8,6)])
    bano(.07,4.93,2.63,n,mb,'rect',1.6,2,frente=M.walnut,enc=mb,izq=True); focos([(1.9,1.3),(3.4,1.3),(.7,.8)]); monstera(4.6,2.25,0,.8,9,M.leaf2,M.ceramg,.14,.26)
    # balcon
    piso(-.2,13.2,6.9,8.7,losa('bal','8B8984','7D7B76','5C5A56',.6,.6,.6),-.02,.25); baranda((-.15,8.6),(13.15,8.6)); [box('lt',x,x+.15,6.8,8.7,-.27,3.12,ng) for x in (-.35,13.2)]
    with en(3.0,7.6,0): sofa(0,0,0,2.0,M.cream,False)
    with en(9.6,7.75,pi/2-.2): butaca(0,0,0,M.cream)
    with en(11.4,7.75,-pi/2+.2): butaca(0,0,0,M.cream)
    cyl('mt',.25,0,.45,10.5,7.95,mb,48,bev=.02); palma(12.7,8.1,-.02,1.6,13,M.ceramg,.2,.38,L=.8); palma(.3,8.1,-.02,1.6,13,M.ceramg,.2,.38,L=.8); [cyl('dlt',.03,2.994,2.998,x,7.7,M.down).__setitem__('tag','techo') for x in (1.5,4.5,7.5,10.5)]
    vista_ciudad(n,-128,3,75,900); cielo(n,26,42); relleno([(5,13,0,6.8,1.35),(0,5,2.8,6.8,1.4),(0,5,0,2.6,2.6)],n)
    return dict(sala=(8.9,4.4,1.55,235),entrada=(5.75,3.4,1.55,55),cocina=(9.2,2.6,1.55,95),comedor=(9.45,5.95,1.55,140),cuarto=(3.35,5.6,1.5,245),bano=(2.6,1.7,1.5,200),balcon=(6.6,7.8,1.6,15,'e'))

# ================================================================= 7. suite frente al mar
@casa(2.95,(.18,.65,-.15,1.1))
def marea(n):
    materiales(n,pared='F5F2EC',acento='9DBFC6',sofa=('E9E2D5','D6CCBB'),t1=('6FA3AE','588C98'),t2=('F5F0E6','E4DCCD'),t3=('B9D2D4','A0BDC0'),t4=('DCC49C','C9AE82'),manta=('6FA3AE','8DBAC3'),alfombra=('DCCFB8','CBBB9F'),roble=('DCC3A0','C2A47A'),nogal=('B7946B','8D6C48'),metal=('D3B98A',.22),marco=('F2EFE8',.4),encimera=('F4F1EB','B9C6C8','DCE2E1'),piedra=('DDE8E7','8FB0B5','B9D0D2'),cana=('E2C799','CBAA74'),cer1='3E7F8C',cer2='DCC49C',maceta='E3DCCF',cuadros=['F5F0E6','9DBFC6','DCC49C','3E7F8C','F2D9C2']); globo(n)
    pz=losa('por','DDD3C1','D3C8B4','B9AE9B',1.2,.6,.18); mb=marble('mb','F2F0EB','9FB2B5','D3DAD9',1.0,.1); ct=estuco('cal','F3EEE4','EAE3D5',.8)
    piso(-.1,10.4,-.1,6.7,pz); techo(-.2,10.5,-.2,9.0); muro((0,0),(10.3,0),[(8.9,9.9,0,2.3,'marco')]); puerta((0,0),(10.3,0),8.9,9.9,M.oak,2.3); muro((0,0),(0,6.6)); muro((10.3,0),(10.3,6.6)); muro((4.9,0),(4.9,2.9),[(1.6,2.55,0,2.35,'arco')]); muro((0,2.9),(4.9,2.9),(),mat=ct)
    muro((0,6.6),(10.3,6.6),[(.1,10.2,0,2.75)],t=.14); ventana((.1,6.6),(10.2,6.6),0,2.75,5); cornisa_led(.07,10.23,2.97,6.5,.34)
    # cama frente al mar
    alfombra(2.5,4.6,3.6,2.8,M.rug2)
    with en(2.5,4.1,pi): cama('tapizada',1.95,manta=M.throw,coj=[M.sage,M.coralf])
    for x in (1.0,4.0):
        with en(x,3.22,pi): mesita(mb,M.ceramg,True)
    for x in (1.0,4.0): bpy_s('bol',.1,(x,3.25,1.5),M.globo); tube('glc',[(x,3.25,1.6),(x,3.25,2.95)],.003,M.brass)
    o=panel((.6,2.97),(4.4,2.97),1.25,2.6,arte('olas',['F3EEE4','A9C9CE','5F97A3','F3EEE4','DFC49A'],.55,'manchas',7),1)
    # sala
    alfombra(7.7,4.4,3.2,3.2,M.rug2,redonda=True)
    with en(7.8,2.75,pi): sofa_curvo(2.0,1.4,coj=(M.coralf,M.cream,M.mustard))
    with en(7.7,4.5,0,.02): mesa_centro('organica',mb,M.oakx)
    with en(9.35,5.6,-.8): butaca2(M.sage)
    with en(5.85,5.65,.75): butaca2(M.cream)
    colgante(7.7,4.4,2.15,.42,M.cane); cuadro((10.23,0),(10.23,6.6),2.6,4.4,.95,2.15,arte('a1',M.cu,.9,'arcos',4),1); palma(9.8,6.05,0,1.8,14,M.ceram,.22,.4,L=1.0); lampara_pie(5.25,3.35,1.6)
    # cocineta
    with en(8.5,.075,pi): cocina(3.2,'repisas',ct if False else M.oak,mb,azulejo('sal','BCD5D8','A9C7CB','F2F0EA',.05,.2,.1))
    focos([(6.2,1.3),(8,1.3),(9.5,1.6),(5.4,4.6)]); cort(.15,.8,6.42,2.85); cort(9.5,10.15,6.42,2.85); cort(4.7,5.2,6.42,2.85)
    # bano con tina
    bano(.07,4.83,2.83,n,mb,'redondo',1.5,2,frente=M.oak,enc=mb,izq=True); 
    with en(2.75,2.25): banera()
    focos([(1.8,1.3),(3.6,1.3),(.7,.8)])
    # balcon
    piso(-.2,10.5,6.7,9.0,M.oakx if False else tarima('dk','D8C3A2','C6AD88',.14,2.0,.6),-.02,.25); baranda((-.15,8.9),(10.45,8.9)); [box('lt',x,x+.15,6.6,9.0,-.27,3.07,M.wall) for x in (-.35,10.5)]
    for x in (1.3,2.5): tumb(x,7.75,pi+.05)
    with en(6.4,7.75,pi/2-.25): butaca(0,0,0,M.cream)
    with en(8.6,7.75,-pi/2+.25): butaca(0,0,0,M.sage)
    cyl('mt',.32,0,.38,7.5,7.95,mb,56,bev=.02); jarron(7.5,7.95,.38,2,M.ceramg,.6); palma(9.9,8.3,-.02,1.7,14,M.ceram,.23,.42,L=.95); palma(.3,8.3,-.02,1.6,14,M.ceram,.22,.4,L=.85)
    luz_ext(n,(2,7.8,2.9,1.4,16),(7.6,7.8,2.9,1.4,16)); vista_oceano(n,-17,75); cielo(n,28,38); relleno([(0,10.3,3,6.6,1.3),(5,10.3,0,3,1.4),(0,4.8,0,2.8,2.2)],n)
    return dict(cama=(4.85,5.2,1.5,235),sala=(6.35,4.0,1.55,60),salon2=(8.9,3.55,1.55,300),cocina=(6.4,1.9,1.55,130),bano=(3.5,1.45,1.5,265),balcon=(4.4,7.8,1.6,5,'e'))

# ================================================================= 8. casa de playa
@casa(3.2,(.2,.7,-.25,1.15))
def duna(n):
    materiales(n,pared='F7F3EA',acento='4FA9A3',techo='F7F4EC',sofa=('F3EDE0','E0D7C5'),t1=('48A39D','358B86'),t2=('F6F0E4','E5DCCA'),t3=('F0B48C','E09D72'),t4=('F1CB6E','DFB552'),manta=('F0B48C','F5C8A8'),alfombra=('E3D2B2','CFBB96'),roble=('D9BE95','BF9E6E'),nogal=('A98258','7E5B38'),metal=('E8E4DA',.35),marco=('F7F4EC',.45),encimera=('F5F1E8','CDBFA6','E6DCCA'),piedra=('F5F1E8','CDBFA6','E6DCCA'),cana=('DDB67A','BF9250'),cer1='2F8F8A',cer2='F0B48C',maceta='D8B98E',cuadros=['F6F0E4','48A39D','F1CB6E','F0B48C','1F5E66']); globo(n)
    bl=azulejo('tbl','F8F5EE','F1EDE3','D9D3C6',30,.16,.6,0,.5,.004,.05); ta=tarima('tab','DCC6A4','CBB18A',.2,2.4,.5); dk=tarima('dk','C9B08A','B39770',.14,2.6,.7); tq=azulejo('sal','4FB3AD','3E9F99','F3EDE0',.065,.13,.1,.5)
    piso(-.1,13.1,-.1,6.6,ta); techo(-.5,13.5,-.5,8.4,bl,e=.2); vigas(-.4,13.4,(.8,1.9,3,4.1,5.2,6.2,7.4),M.oakx,.2,.12)
    muro((0,0),(13,0),[(6.2,7.2,0,2.35,'marco'),(8.6,10.6,1.2,2.4)],mat=bl); puerta((0,0),(13,0),6.2,7.2,M.accent,2.35); ventana((8.6,0),(10.6,0),1.2,2.4,3); muro((0,0),(0,6.5),[(3.9,5.6,.9,2.4)],mat=bl); ventana((0,3.9),(0,5.6),.9,2.4,2); muro((13,0),(13,6.5),[(3.2,5.4,.9,2.4)],mat=bl); ventana((13,3.2),(13,5.4),.9,2.4,3); muro((4.8,0),(4.8,6.5),[(3.1,4.05,0,2.35,'marco')],mat=bl); muro((0,2.6),(4.8,2.6),[(3.5,4.4,0,2.35,'marco')],mat=bl)
    muro((0,6.5),(13,6.5),[(.5,4.3,0,2.6),(5.3,12.6,0,2.6)],mat=bl,t=.16); ventana((.5,6.5),(4.3,6.5),0,2.6,3); ventana((5.3,6.5),(12.6,6.5),0,2.6,5)
    # cocina
    with en(12.3,.085,pi): cocina(4.2,'repisas',M.accent if False else princ('mar2','4FA9A3',.45),M.oakx,tq,horno=.8,freg=.42)
    with en(12.93,.085,pi): box('rl',0,.6,-.6,0,0,2.4,M.oak)
    with en(10.2,2.35,pi): isla(2.6,.9,M.cane,M.stone,3,pend='bolas',zp=1.95)
    with en(11.4,5.05): mesa_rect(1.9,.95,M.oakx)
    sillas(11.4,5.05,recta(1.8,.95,2),silla3,[M.rug2]); colgante(11.4,5.05,1.95,.38,M.cane)
    # sala
    alfombra(7.1,4.0,3.2,2.8,M.rug2)
    with en(7.1,2.2,pi): sofa(0,0,0,2.5,M.sofa)
    with en(7.1,4.0,0,.02): mesa_centro('tambores',M.oakx,M.cane)
    for x,r in ((5.65,.6+pi/4),(8.75,-.6-pi/4)):
        with en(x,5.2,r): butaca(0,0,0,M.cream if r>0 else M.sage)
    farol(7.1,4.0,2.3,.42); cuadro((4.88,0),(4.88,6.5),4.5,6.0,1.05,2.2,arte('a1',M.cu,1.0,des=9),-1); palma(9.4,5.95,0,1.8,14,M.cane,.23,.42,L=1.0)
    def tabla(x,y,rz,c1,c2,h=2.1):
        with en(x,y,rz):
            nn=40; v=[]; 
            for i in range(nn): t=2*pi*i/nn; u=math.sin(t); v.append((.27*math.cos(t)*(1-.35*max(0,u)**2),0,h/2+h/2*u))
            o=mesh('surf',v,[tuple(range(nn))],c1); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.05; o2=box('surf2',-.05,.05,-.03,-.0265,.12,h-.12,c2); [setattr(q,'rotation_euler',(-.11,0,0)) for q in (o,o2)]
    s1,s2,s3=[princ('sf%d'%i,c,.15,coat=.6) for i,c in enumerate(('F6F0E4','48A39D','F0B48C'))]; tabla(5.15,.38,pi,s1,s2); tabla(5.72,.38,pi,s2,s1,1.95); focos([(6,1.5),(8.6,1.4),(11,1.3),(8.8,3.6)])
    # cuarto
    alfombra(2.2,4.6,3.0,2.4,M.rug2)
    with en(1.95,3.85,pi): cama('cana',1.8,manta=M.throw,coj=[M.coralf,M.sage])
    for x in (.58,3.32):
        with en(x,2.95,pi): mesita(M.walnut,M.ceramg)
    colgante(1.95,4.4,2.35,.32,M.cane); cort(.15,.6,6.3,2.75); cort(4.2,4.65,6.3,2.75); monstera(4.35,5.9,0,1.2,12,M.leaf,M.cane,.19,.35); focos([(4,3.3)])
    bano(.09,4.71,2.51,n,tq,'redondo',1.5,1,frente=M.oak,enc=M.stone,izq=True); monstera(4.4,.45,0,.8,9,M.leaf,M.cane,.14,.26); focos([(1.9,1.3),(3.4,1.3),(.7,.8)])
    # terraza de madera hacia la arena
    deck(-.6,13.6,6.6,11.2,dk); [box('esc',5.6,8.4,11.2+i*.35,11.55+i*.35,-.2-.16*i,-.14-.16*i,dk) for i in range(3)]; [box('col',x-.09,x+.09,8.2,8.38,0,3.2,M.oak) for x in (-.3,4.3,8.9,13.3)]
    with en(2.0,9.4,pi): sofa(0,0,0,2.2,M.sofa,False)
    for x,r in ((.4,pi/2),(3.7,-pi/2)):
        with en(x,10.2,r): butaca(0,0,0,M.sage)
    cyl('mt',.4,0,.32,2.05,10.3,M.stone,56,bev=.02); hamaca((9.0,8.3,1.7),(13.2,8.3,1.7),rayas('hr','F6F0E4','48A39D',.09,1)); [tumb(x,9.95,pi) for x in (10.6,11.9)]; sombrilla(11.25,10.6,M.cream)
    ps=leafmat('pasto','A9B06A','7E8C4A'); v,f=leaf_mesh(.75,.022,.1,.9,4); mh=D.meshes.new('pas'); mh.from_pydata(v,[],f); mh.materials.append(ps)
    for cx,cy in [(-2+i*1.35,12.8+1.2*math.sin(i*2.3)) for i in range(14) if not 5<=-2+i*1.35<=9]+[(-1.6,8),(-1.8,10),(14.8,8.4),(15,10.5),(3.8,14.5),(10.5,15)]:
        for k in range(46): o=link(D.objects.new('pas',mh)); o.location=(cx+R.gauss(0,.35),cy+R.gauss(0,.3),-.75); o.rotation_euler=(R.uniform(.7,1.35),0,R.random()*6.28); o['tag']='noexp'
    [palmera(x,y,-.7,h,2.5) for x,y,h in ((-2.5,13,7),(15.5,13.5,8),(17,9,9),(-4,8,8.5),(-1,-3,9),(7,-4,9.5),(14,-3,8.5))]
    luz_ext(n,(2,7.4,3.0,1.6,34),(7,7.4,3.0,1.6,34),(11.6,7.4,3.0,1.6,34),(-1.5,12.6,-.5,.3,22,1),(14.6,12.6,-.5,.3,22,1)); vista_oceano(n,-.68,62); cielo(n,30,40); relleno([(4.9,13,0,6.5,1.3),(0,4.7,2.7,6.5,1.3),(0,4.7,0,2.5,2.4)],n)
    return dict(sala=(8.55,3.75,1.55,265),cocina=(8.55,2.2,1.55,115),comedor=(9.9,4.6,1.55,250),cuarto=(3.9,4.9,1.5,240),bano=(3.0,1.7,1.5,215),terraza=(6.6,7.6,1.6,20,'e'),arena=(7.0,10.6,1.6,190,'e'))

# ================================================================= 9. penthouse con terraza
@casa(3.4,(.45,.75,-.05,.8))
def ambar(n):
    materiales(n,pared='EFE6D8',acento='8C4A22',sofa=('C27A2C','A8641C'),t1=('8C3F2B','73301F'),t2=('F1E8D8','DFD3BF'),t3=('5E6B4E','4A563C'),t4=('E0A84A','CB9234'),manta=('8C3F2B','A65A42'),alfombra=('E4D5BC','D2BF9F'),roble=('9C6B40','6F4726'),nogal=('5C3821','361E10'),metal=('CDA052',.18),marco=('3A2C1E',.4),encimera=('E8D9C0','A97F4E','D1B68D'),piedra=('5B2A1C','D9A679','8C4A32'),cer1='5E6B4E',cer2='C27A2C',maceta='8C4A22',cuadros=['F1E8D8','C27A2C','8C3F2B','5E6B4E','E0A84A']); globo(n)
    tv=estuco('trav','E3D3B8','D3BF9F',.8,.28,.15,1); tl=losa('travl','D3BF9E','C7B08B','A08A66',1.2,.8,.2); te=losa('travt','CDBB9C','C0AC8A','9C8968',.8,.8,.55); mr=M.green
    piso(-.1,14.6,-.1,7.1,tl); techo(-.3,14.8,-.3,8.6,e=.3); muro((0,0),(14.5,0),[(7.6,8.7,0,2.6,'marco')]); puerta((0,0),(14.5,0),7.6,8.7,M.walnutz,2.6); muro((0,0),(0,7)); muro((14.5,0),(14.5,7)); muro((9,0),(9,7),[(3.3,4.5,0,2.75,'arco')],.24,mat=tv); muro((9,2.8),(14.5,2.8),[(.5,1.45,0,2.5,'arco')])
    muro((0,7),(14.5,7),[(.15,8.85,0,3.1),(9.2,14.35,0,3.1)],t=.2); ventana((.15,7),(8.85,7),0,3.1,4); ventana((9.2,7),(14.35,7),0,3.1,3); cornisa_led(.07,8.87,.07,6.9,.42)
    # hornacinas en arco
    listones((.07,.1),(.07,7-.1),0,3.4,M.walnutz,-1,.09,.07,.035,M.walnut)
    # cocina
    with en(4.6,.075,pi): cocina(3.6,'muebles',M.walnut,mr,mr,alto=2.7)
    with en(.98,.075,pi): torre_alta(.86,M.walnutz,True)
    with en(2.6,2.4,pi): isla(2.8,1.0,tv,mr,3,pend='bolas',zp=2.0)
    with en(2.4,5.4): mesa_rect(2.2,1.0,M.walnut,tv,tipo='tambor')
    sillas(2.4,5.4,recta(2.0,1.0,3),silla2,[M.sofa,M.cream]); aros(2.4,5.4,2.15,(.7,.48),.2); jarron(2.4,5.4,.755,0,M.ceramg,1.0); ramas(2.4,5.4,1.02,.55,9)
    # sala
    alfombra(6.7,4.0,3.6,3.6,M.rug2,redonda=True)
    with en(6.6,2.2,pi): sofa_curvo(2.3,1.6,coj=(M.coralf,M.cream,M.sage))
    with en(6.6,4.05,0,.02): mesa_centro('organica',mr,tv)
    for x,r in ((5.3,.65),(8.05,-.65)):
        with en(x,5.75,r): butaca2(M.sage if r>0 else M.cream)
    globos(6.6,4.0,2.5,9,.62); 
    with en(6.0,.3,pi): librero(2.4,2.7,3,5,M.accent,M.walnut)
    cuadro((8.87,0),(8.87,7),5.0,6.5,1.0,2.5,arte('a1',M.cu,.9,'arcos',2),1); lampara_pie(8.55,2.4,1.75); palma(.55,6.4,0,2.0,15,M.terra,.25,.46,L=1.15); monstera(8.5,6.45,0,1.3,13,M.leaf,M.ceramg,.2,.38); focos([(5.6,1.4),(3,3.7),(5,3),(8.1,1.2)])
    # cuarto
    listones((14.43,2.87),(14.43,6.9),0,3.4,M.walnutz,1,.09,.07,.035,M.walnut); alfombra(12.5,4.95,3.0,3.2,M.rug2)
    with en(13.25,4.95,-pi/2): cama('canales',1.95,manta=M.throw,coj=[M.mustard,M.sofa])
    for y in (3.5,6.4):
        with en(14.1,y,-pi/2): mesita(tv,M.ceramc,True)
    with en(9.4,5.8,pi/2): tv_mueble(1.8,M.walnut)
    aros(12,4.95,2.6,(.55,.36),.2); cort(9.25,9.9,6.8,3.15); cort(13.7,14.3,6.8,3.15); focos([(10.6,3.6),(12.6,3.5)])
    bano(9.12,14.43,2.73,n,mr,'arco',1.7,2,frente=M.walnut,enc=tv)
    with en(9.75,1.35,pi/2) if False else en(11.9,2.2): pass
    focos([(10.6,1.35),(12.2,1.35),(13.8,.8)]); monstera(9.5,2.35,0,.9,10,M.leaf,M.ceramg,.15,.28)
    # terraza con piscina y fuego
    deck(-.4,14.9,7.1,15.2,te,(1,5.4,10.8,13.4)); piscina(1,5.4,10.8,13.4,n,-.02,1.1,azulejo('vaso','4E9C94','3E8982','D9C9A8',.05,.05,.15),te); baranda((-.35,15.1),(14.85,15.1)); baranda((-.35,8.7),(-.35,15.1)); baranda((14.85,8.7),(14.85,15.1))
    fogata(10.3,11.4,-.02,n)
    with en(10.3,13.0): sofa_curvo(2.2,1.7,M.cream,(M.coralf,M.mustard,M.sage))
    for x,r in ((8.7,pi/2+.5),(11.95,-pi/2-.5)):
        with en(x,10.1,r): butaca2(M.cream)
    for x in (6.5,7.5): tumb(x,12.3,pi) if x<7 else None
    with en(3.0,8.35): mesa_rect(1.9,.9,M.walnut)
    sillas(3.0,8.35,recta(1.8,.9,2),silla3,[M.rug2]); [box('jar',x0,x1,14.35,14.95,-.02,.5,tv,.02,2) for x0,x1 in ((.0,5.6),(12.4,14.6))]; seto(.05,5.55,14.4,14.9,.45,.55,170); seto(12.45,14.55,14.4,14.9,.45,.55,170); [palmera(x,y,.0,h,1.5,13) for x,y,h in ((14.1,13.9,2.6),(.3,10.0,2.6),(14.2,9.4,2.8))]; [maceta(x,y,-.02,.3,.5,M.terra) for x,y in ((14.1,13.9),(.3,10.0),(14.2,9.4))]
    vista_ciudad(n,-105,9,110,480); cielo(n,27,42); relleno([(0,9,0,7,1.3),(9,14.5,2.9,7,1.25),(9,14.5,0,2.7,2.5)],n)
    return dict(sala=(4.75,4.0,1.55,65),salon2=(7.95,4.75,1.55,235),cocina=(4.45,3.05,1.55,225),cuarto=(11.0,6.0,1.5,115),bano=(11.3,1.75,1.5,175),terraza=(6.9,8.6,1.6,15,'e'),fuego=(9.2,14.2,1.6,205,'e'))

# ================================================================= Propiedad real: MLS-LC-74471, Isla Marina, Lecheria
# Reconstruida a partir de las doce fotos del aviso. Las medidas son aproximadas (76 m2 publicados); no se agregan muebles que no aparecen.
def _banqueta_blanca():
    lathe('bqb',[(0,.0),(.21,0),(.215,.012),(.05,.035),(.03,.06),(.03,.62),(0,.62)],M.brass,(0,0,0),48); tube('bqa',[(-.13,-.12,.24),(0,-.2,.24),(.13,-.12,.24)],.011,M.brass); tube('bqa',[(0,0,.24),(0,-.2,.24)],.011,M.brass)
    v=[];f=[];n=12
    for i in range(n+1):
        t=i/n; y=-.2+.36*t; z=.66+(.17*max(0,(t-.62)/.38)**1.6)-.02*math.sin(pi*t)
        for x in (-.21,.21):
            for e in (0,.045): v.append((x,y,z+e))
    for i in range(n): k=i*4; f+=[(k,k+4,k+6,k+2),(k+1,k+3,k+7,k+5),(k,k+1,k+5,k+4),(k+2,k+6,k+7,k+3)]
    f+=[(0,2,3,1),(n*4,n*4+1,n*4+3,n*4+2)]; bevel(mesh('bqs',v,f,M.blanco),.014,3)
def _silla_plegable():
    """Silla de playa plegable, tubo negro y lona oscura; frente hacia -y."""
    for a in (-.26,.26): tube('spl',[(a,.34,0),(a,-.22,.44),(a,-.26,.62)],.011,M.black); tube('spl',[(a,-.3,0),(a,.16,.42),(a,.4,1.02)],.011,M.black); box('spb',a-.022,a+.022,-.27,.24,.62,.64,M.black,.006,2)
    v=[(-.24,-.2,.44),(.24,-.2,.44),(.24,.17,.41),(-.24,.17,.41),(.24,.4,1.0),(-.24,.4,1.0)]; mesh('spt',v+[(x,y+.004,z+.01) for x,y,z in v],[(0,1,2,3),(3,2,4,5),(6,9,8,7),(9,11,10,8)],M.lona)
def _gabinetes(L,arriba=(),torre=0):
    """Linea blanca brillante: fondo en y=0, frente hacia -y, de x=0 a x=L."""
    n=max(1,round(L/.52)); s=L/n; box('kb',0,L,-.58,0,.1,.87,M.blanco); box('kz',0,L,-.52,0,0,.1,M.inox)
    for i in range(n):
        for a,b in (((.11,.6),(.61,.865)) if i%2 else ((.11,.865),)): box('kp',i*s+.003,(i+1)*s-.003,-.598,-.58,a,b-.012,M.blanco,.002,2); box('kt',i*s+.003,(i+1)*s-.003,-.594,-.58,b-.012,b,M.black)
    box('ke',0,L,-.62,0,.87,.91,M.stone,.003,3); box('ks',0,L,-.012,0,.91,1.5,M.pulido)
    for a,b in arriba:
        m=max(1,round((b-a)/.45)); w=(b-a)/m; box('kal',a,b,-.34,0,1.5,2.2,M.blanco)
        for i in range(m): box('kalp',a+i*w+.003,a+(i+1)*w-.003,-.358,-.34,1.505,2.195,M.blanco,.002,2)
def _lavamanos(L,madera):
    """Mueble flotante de madera con dos gavetas y tope de porcelana; fondo en y=0."""
    box('lv',-L/2,L/2,-.46,0,.4,.84,madera,.004,2)
    for z in (.41,.63): box('lvf',-L/2+.004,L/2-.004,-.478,-.46,z,z+.2,madera,.003,2); box('lvt',-L*.22,L*.22,-.505,-.493,z+.135,z+.147,M.brass,.003,2); [box('lvt',x-.006,x+.006,-.5,-.478,z+.135,z+.147,M.brass) for x in (-L*.2,L*.2)]
    box('lve',-L/2-.01,L/2+.01,-.485,0,.84,.875,M.porc,.008,3); lathe('lbo',[(0,.876),(.17,.877),(.2,.879)],princ('hondo','D9DCDC',.12),(0,-.25,0),48).scale=(1.15,.8,1); tube('lbg',[(0,-.06,.875),(0,-.06,1.0),(0,-.09,1.03),(0,-.2,1.02),(0,-.2,.99)],.013,M.brass)
    box('espm',-L*.36,L*.36,-.03,0,1.18,2.0,M.inox,.004,2); box('espb',-L*.36+.02,L*.36-.02,-.033,-.028,1.2,1.98,M.mirror); [box('led',x-.008,x+.008,-.036,-.031,1.24,1.94,M.led) for x in (-L*.36+.05,L*.36-.05)]
def vista_marina(noche,z):
    """Grama con cocoteros al pie del edificio, malecon de piedra, botes y la bahia de Pozuelos con cerros al fondo."""
    Q=random.Random(21); v=princ('verde','5C8A3C',.95,bump=(.6,1,1.0)); pd=princ('piedra','9A8F80',.95,bump=(.8,1,.6)); cam=princ('camino','C9B79C',.9); ce=princ('cerro','8C8A6E',1); bl=princ('casco','F6F5F0',.3); az=princ('casco2','2F5F9E',.4)
    with lejos():
        mesh('sue',[(-900,-500,z),(900,-500,z),(900,46,z),(-900,46,z)],[(0,1,2,3)],v); box('cam',-900,900,27,30.5,z,z+.06,cam); mesh('mar',[(-9000,44,z-1.1),(9000,44,z-1.1),(9000,12000,z-1.1),(-9000,12000,z-1.1)],[(0,1,2,3)],agua('mar','14647A' if not noche else '10283A','4BAFB4' if not noche else '2A5662',.35,.3,.08))
        def rocas(x0,x1,y0,y1,n):
            ms=[]
            for q in range(4):
                bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); [setattr(w,'co',w.co*Q.uniform(.7,1.2)) for w in bm.verts]; me=D.meshes.new('roc'); bm.to_mesh(me); bm.free(); me.materials.append(pd); ms.append(me)
            for i in range(n): o=link(D.objects.new('roc',Q.choice(ms))); t=Q.random(); o.location=(x0+(x1-x0)*t+Q.uniform(-1.6,1.6),y0+(y1-y0)*t+Q.uniform(-1.6,1.6),z-1+Q.uniform(-.2,.9)); o.scale=(Q.uniform(.7,1.5),)*3; o.rotation_euler=(Q.random()*6,Q.random()*6,Q.random()*6)
        rocas(-300,300,45.5,45.5,620); rocas(38,-34,100,112,260); rocas(70,150,92,84,200); box('mue',-26,-24,45,86,z-.2,z+.05,M.oaky); box('mue',-44,-24,84,86,z-.2,z+.05,M.oaky)
        for x,y,s,r,m in ((-20,70,1.0,.3,bl),(-14,76,1.2,.1,az),(-31,66,1.1,-.2,bl),(14,74,1.0,.5,bl),(22,82,1.3,.2,bl),(48,132,1.6,1.0,bl),(-70,150,1.8,.8,bl)):
            o=mesh('bo',[(-1.1*s,-3*s,0),(1.1*s,-3*s,0),(1.2*s,1.4*s,0),(0,4*s,.3),(-1.2*s,1.4*s,0),(-.8*s,-2.7*s,-1),(.8*s,-2.7*s,-1),(0,3.2*s,-1)],[(0,1,2,3,4),(0,5,6,1),(1,6,7,3,2),(0,4,3,7,5)],m); o.location=(x,y,z-.3); o.rotation_euler=(0,0,r); c=box('bo2',-.7*s,.7*s,-1.2*s,.6*s,0,1.1*s,bl,.1,3); c.location=(x,y,z+.25*s); c.rotation_euler=(0,0,r)
        for i,(x,y,h) in enumerate(((-7.5,21,11.6),(-2.6,24,12.6),(1.8,22,11.2),(6.2,23.5,13.0),(10.8,21,11.8),(15.5,25,12.4),(-13,24,12.2),(-20,22,11),(22,23,12),(30,24,11.5),(-29,25,12.5),(3.8,36,10.5),(-9,38,11),(13,38,10.4),(40,30,12),(-42,31,12))): palmera(x,y,z,h,3.1,19)
        T=torres(noche); ce2=princ('casae','E8D9B8',.85); tj=princ('teja2','A9654A',.8)
        for i in range(16): x=-150+i*20+Q.uniform(-4,4); y=-Q.uniform(42,90); h=Q.choice((7,7,10,24,38)); box('casa',x-8,x+8,y-7,y+7,z,z+h,ce2 if h<20 else Q.choice(T)); box('casat',x-8.6,x+8.6,y-7.6,y+7.6,z+h,z+h+.7,tj)
        for i in range(22): palmera(Q.uniform(-60,60),-Q.uniform(12,38),z,Q.uniform(8,12),2.9,15)
        # cerros al otro lado de la bahia
        vv=[];ff=[];n=70
        for i in range(n+1): x=-5200+i*150; h=40+130*abs(math.sin(i*.31+1))*(.4+.6*abs(math.sin(i*.09+.5)))+Q.uniform(0,26); vv+=[(x,5200,z-2),(x,5500+Q.uniform(0,200),z+h)]
        for i in range(n): k=i*2; ff.append((k,k+2,k+3,k+1))
        mesh('cer',vv,ff,ce)
@casa(2.55,(.18,.62,-.2,.85))
def islamarina(n):
    materiales(n,pared='F5F4F0',techo='F8F7F4',acento='ECEAE4',zocalo='EDE8DC',metal=('C9CCCE',.16),marco=('E9E8E4',.35),t1=('26314F','1C2540'),t2=('E6DCC6','D8CCB2'),t3=('8E8B93','77747D'),t4=('26314F','1C2540'),manta=('6E6874','5C5763'),sofa=('E6DCC6','D8CCB2'),encimera=('F4F3EF','A9A49C','DAD7D0'),cer1='F1F0EC',cer2='F1F0EC',cer3='F1F0EC',luz='FFF1DC',nogal=('8C4A2A','5E2C18')); globo(n)
    M.boucle=fabric('boucle','F3F1EC','E4E1DA',scale=120,bump=.7); M.blanco=princ('blanco','F5F6F6',.1,coat=.7); M.inox=princ('inox','AEB1B3',.27,metal=1); M.lona=fabric('lona','2C2E31','222427'); M.pulido=azulejo('pul','F7F7F5','F3F3F1','E4E3DF',.9,.6,.07,0,.15,.001,.02); teja=princ('teja','9E3A34',.85,bump=(30,.1,.004)); mad=wood('mad','B9743C','8E4F24','X',rough=.4); oscuro=princ('osc','15171A',.12)
    porc=losa('porcel','DDD5C3','D7CEBB','A89F8E',.8,.8,.06); gris=tarima('grisw','8F8A83','76716A',.2,1.1,.4); mar=marble('mar','F5F5F3','B9B7B3','E2E0DC',scale=.9,rough=.1,th=.03)
    piso(-.1,7.5,-.1,9.8,porc); piso(.92,3.53,3.17,4.63,gris,.004,.01); piso(.07,3.53,4.77,5.93,gris,.004,.01); techo(-.3,7.7,-.3,9.95)
    # muros
    muro((0,0),(7.4,0),[(.8,2.7,.95,2.1),(4.7,5.6,0,2.1)]); ventana((.8,0),(2.7,0),.95,2.1,2); puerta((0,0),(7.4,0),4.7,5.6,M.blanco,2.14,1); [box('mrc',x-.03,x+.03,-.09,.09,0,2.13,M.trim) for x in (4.7,5.6)]
    muro((0,0),(0,9.7)); muro((7.4,0),(7.4,9.7)); muro((3.6,0),(3.6,9.7),[(1.5,2.32,0,2.1),(3.85,4.6,0,2.1),(6.62,7.42,0,2.1)],.12)
    muro((0,3.1),(3.6,3.1)); muro((0,4.7),(3.6,4.7)); muro((0,6.0),(3.6,6.0),[(2.72,3.45,0,2.1)]); muro((.85,3.1),(.85,4.7),zoc=(1,0))
    muro((0,9.7),(7.4,9.7),[(.85,3.05,0,2.15),(4.25,6.85,0,2.15)],t=.2)
    for a,b in ((.85,3.05),(4.25,6.85)): ventana((a,9.7),(b,9.7),0,2.15,2); box('per',a-.05,b+.05,9.5,9.6,2.15,2.25,M.trim,.01,3)
    for d0,d1,s in ((1.5,2.32,-1),(3.85,4.6,-1),(6.62,7.42,-1)): box('hoja',3.6-(d1-d0),3.6-.02,d0-.0,d0+.04,.005,2.07,M.blanco,.003,2) if d0==6.62 else (box('hoja',3.6-(d1-d0),3.58,d1-.04,d1,.005,2.07,M.blanco,.003,2) if d0==1.5 else None)
    # sala: panel flotante con linea de luz y sofa en L
    box('plafon',4.3,6.7,5.75,8.7,A.H-.11,A.H-.04,M.ceil,.01,2,tag='techo'); [box('led',*q,A.H-.116,A.H-.108,M.led,tag='techo') for q in ((4.75,6.25,6.2,6.225),(4.75,6.25,8.225,8.25),(4.75,4.775,6.2,8.25),(6.225,6.25,6.2,8.25))]
    box('viga',3.66,7.33,4.75,5.05,A.H-.26,A.H,M.wall,tag='techo'); box('viga',6.95,7.33,5.05,9.6,A.H-.2,A.H,M.wall,tag='techo')
    with en(6.8,7.75,-pi/2): sofa_l(2.9,1.75,M.sofa,False,(M.coralf,M.cream,M.coralf,M.cream))
    focos([(7.12,6.0),(7.12,7.2),(7.12,8.4),(4.0,6.4),(4.0,8.4)])
    # meson con cascada y banquetas
    box('muro',6.72,7.33,4.72,4.95,0,A.H,M.wall); box('ie',5.35,7.33,4.95,5.5,1.0,1.045,M.stone,.003,3); box('ie',5.35,5.395,4.95,5.5,0,1.0,M.stone,.003,3); box('kb',6.3,7.33,4.96,5.2,.55,1.0,M.blanco,.003,2)
    for x,r in ((5.85,.15),(6.6,-.1)):
        with en(x,5.78,r,.1): _banqueta_blanca()
    jarron(6.85,5.2,1.045,0,M.rail,.9); hj,fj=leaf_mesh(.34,.09,.2,.5,6); mh=D.meshes.new('hjf'); mh.from_pydata(hj,[],fj); mh.materials.append(M.leaf); rojo=princ('flor','B3202C',.6)
    for k in range(6):
        a=k*1.05; p=(6.85+.13*math.cos(a),5.2+.1*math.sin(a),1.58+.09*(k%3)); tube('tallo',[(6.85,5.2,1.1),(6.85+.05*math.cos(a),5.2+.04*math.sin(a),1.36),p],.004,M.leaf)
        if k%2==0: lathe('flor',[(0,0),(.03,.03),(.034,.09),(.02,.17),(0,.21)],rojo,p,14)
        for j in range(2): o=link(D.objects.new('hojf',mh)); o.location=(6.85+.04*math.cos(a),5.2+.03*math.sin(a),1.3+.1*j); o.rotation_euler=(.2,-.7,a+j*.6)
    # cocina en L: nevera, fregadero, microondas, horno y campana
    box('nev',6.7,7.33,3.92,4.68,.03,1.82,M.inox,.012,3); box('nevr',6.695,6.705,3.92,4.68,1.24,1.25,M.black); [tube('nevt',[(6.66,4.6,a),(6.66,4.6,b)],.012,M.inox) for a,b in ((.75,1.2),(1.3,1.62))]; box('kal',6.72,7.33,3.9,4.7,1.86,2.42,M.blanco,.003,2); box('kalc',6.98,7.33,.07,4.7,2.2,A.H,M.wall); box('kalc',5.75,7.33,.07,.43,2.2,A.H,M.wall)
    with en(7.33,3.88,-pi/2): _gabinetes(3.81,((0,1.35),(1.9,3.45))); box('kal',1.35,1.9,-.34,0,1.86,2.2,M.blanco); box('kal',3.45,3.8,-.34,0,1.5,2.2,M.blanco); box('mic',1.36,1.89,-.36,0,1.52,1.85,M.inox,.006,2); box('micv',1.4,1.75,-.366,-.359,1.56,1.81,oscuro); box('fgh',1.7,2.3,-.48,-.13,.909,.912,M.inox); tube('gr',[(2.0,-.07,.91),(2.0,-.07,1.2),(2.0,-.12,1.26),(2.0,-.22,1.25),(2.0,-.24,1.17)],.013,M.black)
    with en(5.72,.075,pi): pass
    with en(6.72,.075,pi): _gabinetes(1.0); box('hor',.16,.76,-.612,-.597,.16,.78,oscuro,.004,2); tube('hort',[(.2,-.64,.72),(.72,-.64,.72)],.009,M.inox); box('pl',.17,.75,-.54,-.08,.909,.915,oscuro,.003,2); box('ksa',0,1.0,-.011,0,1.5,2.2,M.pulido)
    v=[(6.72-.12,.08,1.62),(6.72-.8,.08,1.62),(6.72-.8,.56,1.62),(6.72-.12,.56,1.62),(6.72-.32,.08,1.86),(6.72-.6,.08,1.86),(6.72-.6,.34,1.86),(6.72-.32,.34,1.86)]; mesh('cmp',v,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,7,6,5)],M.inox); box('cmp',6.12,6.4,.08,.34,1.86,2.2,M.inox); box('cmp',5.92,6.6,.08,.56,1.57,1.62,M.inox,.003,2)
    focos([(6.8,.9),(6.8,1.9),(6.8,2.9),(5.2,1.2),(5.2,3.2),(4.3,2.2)]); box('rej',3.665,3.675,3.0,3.5,2.2,2.36,M.trim); [box('rejl',3.675,3.68,3.02,3.48,2.215+i*.024,2.225+i*.024,M.inox) for i in range(6)]; box('ter',3.665,3.685,2.95,3.05,1.45,1.55,M.trim,.004,2)
    # habitacion principal
    for a,b in ((.07,2.6),): 
        k=4; w=(b-a)/k; box('clo',a,b,6.07,6.55,0,2.2,M.blanco)
        for i in range(k): box('clop',a+i*w+.003,a+(i+1)*w-.003,6.55,6.572,.05,2.19,M.blanco,.002,2); box('clot',a+(i+(.9 if i%2==0 else .1))*w-.006,a+(i+(.9 if i%2==0 else .1))*w+.006,6.572,6.6,1.0,1.2,M.brass,.003,2)
    box('clo',.07,3.53,6.07,6.55,2.2,A.H,M.wall); box('clo',2.6,2.7,6.07,6.55,0,2.2,M.blanco); [box('rej',x,x+.42,6.55,6.556,2.28,2.42,M.inox) for x in (.7,2.0)]
    lav=fabric('lav','CBC9D1','BDBBC4',scale=300,bump=.3)
    with en(1.18,8.1,pi/2): cama('tapizada',1.72,ropa=lav,manta=M.throw,coj=[M.sage,M.sage]); cushion('edr2',1.98,1.35,.1,(0,-.36,.63),M.throw,puff=.12,wrinkle=.02)
    box('tv',3.47,3.525,7.75,8.85,1.35,1.97,oscuro,.006,2); focos([(.35,7.0),(.35,9.2),(2.6,7.1),(2.6,9.1)])
    # bano principal
    panel((.075,4.77),(.075,5.93),0,A.H,tarima('griv','8F8A83','76716A',.2,1.1,.4),1); panel((.07,4.775),(3.53,4.775),0,A.H,M.pulido,1); panel((.07,5.925),(2.7,5.925),0,A.H,M.pulido,1)
    kit._seg((1.2,4.78),(1.2,5.35),0,.57,.02,2.1,.01,M.shower,0,'duv'); kit._seg((1.2,4.78),(1.2,5.92),0,1.14,2.08,2.11,.02,M.brass,0,'duf')
    with en(2.75,4.79,pi): _lavamanos(1.15,mad)
    with en(1.72,4.79,pi): inodoro()
    with en(.09,5.35,pi/2): ducha()
    focos([(2.75,5.35),(1.7,5.35),(.65,5.35)])
    # segunda habitacion
    k=4; w=2.9/k; box('clo',.07,2.97,2.52,3.03,0,2.3,M.blanco); box('clo',.07,2.97,2.52,3.03,2.3,A.H,M.wall)
    for i in range(k): box('clop',.07+i*w+.003,.07+(i+1)*w-.003,2.498,2.52,.05,2.29,M.blanco,.002,2); box('clot',.07+(i+(.9 if i%2==0 else .1))*w-.006,.07+(i+(.9 if i%2==0 else .1))*w+.006,2.47,2.498,1.0,1.2,M.brass,.003,2)
    ropa=fabric('ropa2','D5D9DB','C6CACD',scale=300,bump=.3); cg=fabric('cortg','8F9191','7E8080',scale=200)
    with en(1.55,1.2,pi): cama('simple',1.42,ropa=ropa,manta=ropa,coj=[ropa,ropa]); box('cab',-.82,.82,1.03,1.08,.2,.98,M.walnut,.02,4)
    cort(.45,1.25,.2,2.42,cg); cort(2.25,3.05,.2,2.42,cg); tube('barra2',[(.35,.2,2.44),(3.15,.2,2.44)],.012,M.brass); focos([(.5,2.1),(3.0,.6),(3.1,2.0)])
    # segundo bano
    for a,b in (((.92,3.175),(3.53,3.175)),((.925,3.17),(.925,4.63)),((.92,4.625),(3.53,4.625))): panel(a,b,0,A.H,mar,1)
    kit._seg((1.75,3.18),(1.75,4.62),0,.8,.02,2.1,.01,M.shower,0,'duv'); kit._seg((1.75,3.18),(1.75,4.62),0,1.44,2.08,2.11,.02,M.brass,0,'duf')
    with en(2.28,3.19,pi): _lavamanos(.8,mad)
    with en(3.05,3.19,pi): inodoro()
    with en(1.32,3.19,pi): ducha()
    focos([(2.3,3.9),(1.3,3.9),(3.1,4.1)])
    # balcon
    tb=tarima('balc','C7BAA8','B5A794',.2,1.2,.5); box('terr',-.05,7.45,9.8,11.25,-.14,-.02,tb); box('techo',-.05,7.45,9.95,11.3,A.H-.05,A.H+.1,princ('tch','E9D9C6',.9),tag='techo'); [box('muro',x-.12,x+.12,9.8,11.25,-.14,A.H,teja) for x in (-.05,7.45)]; box('muro',.07,7.33,11.13,11.25,-.14,.1,teja)
    for z in (.14,.86,1.02): box('bar',.07,7.33,11.17,11.2,z,z+.028,M.black)
    for i in range(61): box('barv',.07+i*.121-.006,.07+i*.121+.006,11.178,11.192,.15,1.02,M.black)
    for x,r in ((5.2,2.7),(6.5,-2.8)):
        with en(x,10.45,r+pi-pi,-.02): _silla_plegable()
    monstera(7.1,10.95,-.02,.55,8,M.leaf,M.black,.12,.22,big=.55); focos([])
    vista_marina(n,-13.5); luz_ext(n,(2,10.5,2.4,.4,12),(5.6,10.5,2.4,.4,12)); cielo(n,40,-28)
    relleno([(3.7,7.3,5.1,9.6,1.35),(3.7,7.3,.1,4.7,1.5),(.1,3.5,6.6,9.6,1.35),(.1,3.5,.1,2.5,1.5),(1.8,3.5,3.2,4.6,3.2),(1.25,3.5,4.8,5.9,3.2)],n)
    return dict(sala=(4.55,6.15,1.5,38),ventana=(4.75,8.75,1.5,150),cocina=(5.0,2.55,1.5,135),entrada=(4.45,1.0,1.5,22),cuarto=(2.85,7.25,1.5,312),bano=(3.1,5.5,1.5,262),cuarto2=(3.1,1.95,1.5,240),bano2=(2.75,4.25,1.5,205),balcon=(3.75,10.35,1.5,12,'e'))

# ================================================================= 0. Casa Maresol
@casa(2.85,(.62,.85,-.2,.85))
def maresol(n):
    A.make_mats(n); M.noche=n; M.cu=BASE['cuadros']; A.arch_shell(True); A.sala(); [D.objects.remove(o) for o in list(D.objects) if o.name.startswith('manta')]; A.cocina(); A.cuarto(); A.bano(); A.terraza(); A.exterior(n); [o.__setitem__('tag','lejos') for o in D.objects if o.name.split('.')[0] in LEJ]; cielo(n,27,38); A.relleno(n)
    return dict(sala=(5.0,3.35,1.52,30),comedor=(3.05,5.35,1.52,120),cocina=(4.45,2.75,1.52,235),entrada=(6.75,1.7,1.52,330),cuarto=(9.25,3.7,1.5,68),ventana=(9.55,5.75,1.5,130),bano=(10.05,1.42,1.5,200),terraza=(7.05,7.75,1.55,-6,'e'),salon=(4.75,8.45,1.55,205,'e'))

def construir(k,noche):
    c=C[k]; A.reset(); kit._fr.clear(); A.H=c['H']; semilla(sum(map(ord,k))); A.M.__dict__  # semilla propia
    return c['f'](noche)
