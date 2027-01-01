"""Procedural fictional bolt-action sniper rifle. Muzzle +X, up +Z, 1 unit = 10 cm."""
import bpy, math
from mathutils import Vector
C=None
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,col,metal,rough,wear=0,bump=0,scale=60,wearcol=(.55,.53,.5),wood=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    tc=n.new('ShaderNodeTexCoord')
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.3; nz.inputs['Detail'].default_value=8; l.new(tc.outputs['Object'],nz.inputs['Vector'])
    mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=max(rough-.1,.03); mr.inputs['To Max'].default_value=min(rough+.14,1)
    l.new(nz.outputs['Fac'],mr.inputs['Value']); l.new(mr.outputs['Result'],b.inputs['Roughness'])
    if bump:
        n2=n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=scale; n2.inputs['Detail'].default_value=3; l.new(tc.outputs['Object'],n2.inputs['Vector'])
        bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01; l.new(n2.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal'])
    if wear:
        bv=n.new('ShaderNodeBevel'); bv.samples=6; bv.inputs['Radius'].default_value=.022
        g=n.new('ShaderNodeNewGeometry'); d=n.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'
        l.new(bv.outputs['Normal'],d.inputs[0]); l.new(g.outputs['Normal'],d.inputs[1])
        n3=n.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value=7; n3.inputs['Detail'].default_value=10; l.new(tc.outputs['Object'],n3.inputs['Vector'])
        a=n.new('ShaderNodeMapRange'); a.inputs['From Min'].default_value=.995; a.inputs['From Max'].default_value=.93; l.new(d.outputs['Value'],a.inputs['Value'])
        r=n.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.48; r.inputs['From Max'].default_value=.62; l.new(n3.outputs['Fac'],r.inputs['Value'])
        mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(a.outputs['Result'],mu.inputs[0]); l.new(r.outputs['Result'],mu.inputs[1])
        m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=wear; l.new(mu.outputs[0],m2.inputs[0])
        mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*col,1); mx.inputs[7].default_value=(*wearcol,1); l.new(m2.outputs[0],mx.inputs[0]); l.new(mx.outputs[2],b.inputs['Base Color'])
        mm=n.new('ShaderNodeMapRange'); mm.inputs['To Min'].default_value=metal; mm.inputs['To Max'].default_value=1; l.new(m2.outputs[0],mm.inputs['Value']); l.new(mm.outputs['Result'],b.inputs['Metallic'])
    return m
def add(me,name,m,smooth=True):
    o=bpy.data.objects.new(name,me); C.objects.link(o); o.data.materials.append(m)
    if smooth:
        for p in me.polygons:p.use_smooth=True
    return o
def bevel(o,w=.02,s=3):
    b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=s; b.limit_method='ANGLE'; b.angle_limit=math.radians(32); b.harden_normals=True; return o
def ext(name,pts,y0,y1,m,bw=.025,seg=3):
    k=len(pts); v=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts]
    f=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.validate()
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=add(me,name,m); 
    if bw: bevel(o,bw,seg)
    return o
def box(name,x0,x1,y0,y1,z0,z1,m,bw=.015): return ext(name,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,m,bw)
def lathe(name,prof,m,origin=(0,0,0),axis='X',n=72,knurl=None,bw=.008):
    """prof: (pos,radius) ; knurl: (from,to,depth,count)"""
    v=[];f=[]
    for p,r in prof:
        for i in range(n):
            a=2*math.pi*i/n; rr=r
            if knurl and knurl[0]<=p<=knurl[1] and i%2: rr=r-knurl[2]
            c,s=rr*math.cos(a),rr*math.sin(a)
            v.append({'X':(p,c,s),'Z':(c,s,p),'Y':(s,p,c)}[axis])
    for j in range(len(prof)-1):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    f.append(tuple(range(n))); f.append(tuple(range((len(prof)-1)*n,len(prof)*n)))
    me=bpy.data.meshes.new(name); me.from_pydata([Vector(x)+Vector(origin) for x in v],[],f)
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=add(me,name,m)
    if bw: bevel(o,bw,2)
    return o
def cut(o,cs):
    for c in cs:
        for md in list(c.modifiers): c.modifiers.remove(md)
        b=o.modifiers.new('c','BOOLEAN'); b.operation='DIFFERENCE'; b.object=c; b.solver='EXACT'; c.hide_render=True; c.hide_viewport=True; c['cutter']=1
        i=len(o.modifiers)-1; o.modifiers.move(i,0) if o.modifiers[0].type=='BEVEL' else None
    return o
def capsule(x0,x1,zc,h,k=8):
    r=h/2; P=[]
    for i in range(k+1): a=-math.pi/2+math.pi*i/k; P.append((x1-r+r*math.cos(a),zc+r*math.sin(a)))
    for i in range(k+1): a=math.pi/2+math.pi*i/k; P.append((x0+r+r*math.cos(a),zc+r*math.sin(a)))
    return P
def rot(o,p,ax,deg):
    from mathutils import Matrix
    M=Matrix.Translation(p)@Matrix.Rotation(math.radians(deg),4,ax)@Matrix.Translation(-Vector(p)); o.matrix_world=M@o.matrix_world; return o
def screw(x,y,z,s,m,mk,r=.05):
    lathe('screw',[(0,r),(s*.03,r),(s*.03,r*.55),(s*.012,r*.5)] if 1 else 0,m,(x,y,z),'Y',24,bw=.004)
    lathe('hex',[(s*.013,r*.5),(s*.0135,r*.5)],mk,(x,y,z),'Y',6,bw=0)
def mats():
    global tan,blk,kn,pol,rub,stl,drk,hole,wht,red,gls
    tan=mat('Cerakote',(.115,.10,.066),.15,.52,.75,.12,220)
    blk=mat('Anodized',(.012,.013,.014),.75,.38,.8,.05,260)
    kn=mat('Knurl',(.014,.015,.016),.75,.36,0,.05,260)
    pol=mat('Polymer',(.014,.0145,.015),0,.62,0,.55,75)
    rub=mat('Rubber',(.009,.009,.009),0,.85,0,.3,160)
    stl=mat('Steel',(.46,.45,.43),1,.24,0,.03,300)
    drk=mat('DarkSteel',(.045,.046,.05),1,.33,.6,.03,200)
    hole=mat('Hole',(.001,.001,.001),0,.9)
    wht=mat('Paint',(.7,.7,.68),0,.5); red=mat('RedPaint',(.5,.03,.015),0,.5)
    gls=bpy.data.materials.new('Lens'); gls.use_nodes=True
    b=next(x for x in gls.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(.012,.02,.035,1); b.inputs['Roughness'].default_value=.02; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Tint'].default_value=(.55,.4,1,1); b.inputs['Specular IOR Level'].default_value=1
def build():
    global C
    C=bpy.data.collections.new('Rifle'); bpy.context.scene.collection.children.link(C)
    mats()
    # barrel, fluted
    ba=lathe('barrel',[(1.9,.17),(2.6,.17),(3.2,.145),(7.7,.118)],drk,n=96,bw=0)
    cs=[]
    for i in range(6):
        a=math.pi/3*i+.52; cs.append(lathe('fl',[(5.45,.001),(5.6,.05),(7.05,.05),(7.2,.001)],drk,(0,.165*math.cos(a),.165*math.sin(a)),n=20,bw=0))
    cut(ba,cs)
    # suppressor
    P=[(7.45,.13),(7.45,.19),(7.62,.19),(7.62,.215),(7.95,.215)]
    x=7.95
    for i in range(7): P+=[(x,.215),(x+.02,.198),(x+.06,.198),(x+.08,.215),(x+.2,.215)]; x+=.2
    P+=[(9.75,.215),(9.82,.19),(9.82,.055),(9.5,.05)]
    lathe('suppressor',P,kn,n=80,knurl=(7.62,7.95,.012,0),bw=.006); lathe('bore',[(9.51,.05),(9.52,.05)],hole,bw=0)
    # receiver
    rc=lathe('receiver',[(-1.35,.2),(-1.3,.225),(2.15,.225),(2.2,.2)],drk,n=80,bw=.01)
    cut(rc,[ext('port',capsule(-.15,.85,.06,.24),-.5,-.05,drk,0)])
    lathe('bolt',[(-1.75,.1),(-1.7,.15),(-1.4,.15),(-1.38,.135),(1.0,.135)],stl,n=64,bw=.01)
    lathe('shroud',[(-1.98,.09),(-1.95,.13),(-1.62,.165),(-1.5,.165)],blk,n=48)
    h=lathe('boltarm',[(0,.055),(.42,.045),(.5,.05),(.56,.085),(.62,.105),(.78,.115),(.86,.1),(.9,.06)],drk,(0,0,0),'Z',48); h.matrix_world=__import__('mathutils').Matrix.Translation((-1.42,-.1,.0))@__import__('mathutils').Matrix.Rotation(math.radians(118),4,'X')@__import__('mathutils').Matrix.Rotation(math.radians(-10),4,'Y')
    # rail
    box('railbase',-1.3,5.05,-.105,.105,.2,.275,blk,.008)
    x=-1.28
    while x<5.0:
        ext('tooth',[(x,.27),(x+.052,.27),(x+.052,.335),(x,.335)],-.106,.106,blk,.008,2); x+=.1
    # chassis / handguard (hexagonal section, slotted)
    prof=[(-.2,-.33),(.2,-.33),(.29,-.12),(.29,.09),(.19,.215),(-.19,.215),(-.29,.09),(-.29,-.12)]
    v=[(x,y,z) for x in(2.0,5.15) for y,z in prof]; k=8
    f=[tuple(range(8)),tuple(range(15,7,-1))]+[(i,i+8,(i+1)%8+8,(i+1)%8) for i in range(8)]
    me=bpy.data.meshes.new('hg'); me.from_pydata(v,[],f)
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    hg=bevel(add(me,'handguard',tan),.02)
    cs=[lathe('hb',[(1.5,.19),(5.5,.19)],tan,bw=0,n=48)]
    for i in range(5): x=2.3+i*.56; cs.append(ext('s',capsule(x,x+.4,-.015,.1),-.6,.6,tan,0))
    for i in range(3): x=2.4+i*.6; c=ext('sb',[(x,-.05),(x+.4,-.05),(x+.4,.05),(x,.05)],-.6,-.1,tan,0); rot(c,(x,0,0),'X',90); cs.append(c)
    cut(hg,cs)
    body=ext('chassis',[(-1.5,.02),(2.05,.02),(2.05,-.33),(1.45,-.36),(1.35,-.62),(.05,-.62),(-.05,-.4),(-1.15,-.4),(-1.55,-.3)],-.27,.27,tan,.045,4)
    cut(body,[ext('p1',[(.2,-.2),(1.2,-.2),(1.15,-.3),(.25,-.3)],-.4,-.245,tan,0),ext('p2',[(.2,-.2),(1.2,-.2),(1.15,-.3),(.25,-.3)],.245,.4,tan,0),box('trench',-.2,.9,-.4,-.15,-.06,.1,tan,0)])
    for y,s in((-.27,-1),(.27,1)):
        for x,z in((-1.3,-.12),(-.45,-.27),(1.75,-.16),(.12,-.45),(1.28,-.45)): screw(x,y,z,s,stl if x>1.5 else drk,hole)
    # magazine
    mg=ext('mag',[(.15,-.55),(1.22,-.55),(1.28,-1.12),(.22,-1.2)],-.17,.17,pol,.035)
    for y in(-.176,.156):
        for i in range(4): ext('rib',[(.35+i*.21,-.7),(.43+i*.21,-.7),(.46+i*.21,-1.08),(.38+i*.21,-1.09)],y,y+.02,pol,.008,2)
    ext('magfoot',[(.17,-1.17),(1.33,-1.09),(1.34,-1.17),(.18,-1.26)],-.2,.2,pol,.02)
    ext('magcatch',[(-.02,-.6),(.1,-.6),(.1,-.82),(.03,-.84)],-.09,.09,drk,.015)
    # trigger guard + trigger
    def tube(name,pts,r,m,flat=1):
        cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6
        s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
        for p,q in zip(s.bezier_points,pts): p.co=q; p.handle_left_type=p.handle_right_type='AUTO'
        o=bpy.data.objects.new(name,cu); C.objects.link(o); cu.materials.append(m); o.scale=(1,flat,1); return o
    tube('guard',[(0,0,-.6),(-.12,0,-.8),(-.45,0,-.86),(-.8,0,-.8),(-.92,0,-.55)],.035,tan,2.6)
    tube('trigger',[(-.42,0,-.36),(-.45,0,-.5),(-.4,0,-.62),(-.33,0,-.72)],.028,stl,1.8)
    # grip
    gr=ext('grip',[(-.88,-.36),(-1.4,-.32),(-1.5,-.5),(-1.72,-1.3),(-1.68,-1.4),(-1.25,-1.45),(-1.2,-1.36),(-1.1,-1.05),(-1.13,-.95),(-1.0,-.72),(-1.03,-.62)],-.165,.165,pol,.075,6)
    for y in(-.172,.158):
        for i in range(9):
            z=-.62-i*.075; x=-1.13-.026*i*1.0; ext('gl',[(x-.02,z),(x-.02,z-.03),(x-.34,z+.03),(x-.34,z+.06)],y,y+.014,rub,.005,1)
    # stock
    st=ext('stock',[(-1.45,.0),(-1.45,-.3),(-2.0,-.36),(-3.3,-.95),(-3.95,-1.0),(-3.95,.12),(-3.4,.14),(-2.1,.02)],-.17,.17,tan,.05,4)
    cut(st,[ext('sk',[(-2.35,-.24),(-3.25,-.68),(-3.42,-.68),(-3.42,-.2),(-3.3,-.12),(-2.4,-.12)],-.5,.5,tan,0)])
    ext('cheek',[(-1.95,.17),(-2.02,.3),(-2.15,.36),(-3.25,.36),(-3.36,.3),(-3.4,.17)],-.2,.2,pol,.07,5)
    for x in(-2.35,-3.05): lathe('post',[(0,.045),(.25,.045)],stl,(x,0,.0),'Z',32)
    for x in(-2.35,-3.05): lathe('knob',[(0,.1),(-.07,.1),(-.075,.085)],kn,(x,-.17,-.03),'Y',40,knurl=(-.08,.0,.008,0))
    for x in(-3.98,-4.06): box('spacer',x-.05,x+.02,-.175,.175,-1.0,.13,blk,.012)
    pts=[(-4.1,.15),(-4.1,-1.02),(-4.3,-1.0)]+[(-4.27+.05*math.sin(i/11*math.pi),-.95+i*.1) for i in range(12)]
    ext('pad',pts,-.18,.18,rub,.04,4)
    for i in range(11): box('pr',-4.32,-4.24,-.15,.15,-.9+i*.095,-.87+i*.095,rub,.008)
    for y,s in((-.17,-1),(.17,1)):
        for x,z in((-3.7,-.1),(-3.7,-.8),(-1.75,-.14)): screw(x,y,z,s,drk,hole)
    lathe('qd',[(-.0,.09),(-.02,.09),(-.02,.055),(-.005,.05)],stl,(-3.7,-.17,-.45),'Y',40)
    scope(); bipod()
    return C
def cartridge(loc,rotz,brass,cop):
    from mathutils import Matrix
    a=lathe('case',[(0,.055),(.01,.06),(.025,.06),(.03,.052),(.045,.052),(.055,.06),(.5,.056),(.56,.043),(.66,.043)],brass,n=48,bw=.002)
    b=lathe('bullet',[(.64,.04),(.72,.039),(.8,.032),(.88,.018),(.93,.005)],cop,n=48,bw=0)
    for o in(a,b): o.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(rotz,4,'Z')

def moved(f):
    def g(dx=0,dz=0,**k):
        from mathutils import Matrix
        n=set(C.objects); f(**k); bpy.context.view_layer.update()
        for o in C.objects:
            if o not in n: o.matrix_world=Matrix.Translation((dx,0,dz))@o.matrix_world
    return g
@moved
def scope():
    # scope
    sz=.76
    P=[(-1.62,.14),(-1.62,.225),(-1.55,.235),(-1.2,.235),(-1.18,.22),(-1.14,.22),(-1.12,.235),(-.8,.225),(-.62,.17),(.05,.17),(.08,.2),(.62,.2),(.65,.17),(1.55,.17),(2.1,.285),(2.65,.3),(2.68,.285),(2.72,.285),(2.74,.305),(3.45,.305),(3.45,.275),(2.7,.27)]
    lathe('scope',P,blk,(0,0,sz),n=96,bw=.006)
    lathe('zoomring',[(-1.08,.232),(-1.06,.25),(-.88,.25),(-.86,.232)],kn,(0,0,sz),n=120,knurl=(-1.07,-.87,.012,0),bw=.003)
    lathe('lensF',[(2.98,.001),(2.95,.15),(2.88,.272)],gls,(0,0,sz),n=64,bw=0)
    lathe('lensR',[(-1.5,.001),(-1.53,.1),(-1.56,.2)],gls,(0,0,sz),n=64,bw=0); 
    def turret(o,ax,s=1):
        lathe('tur',[(s*.15,.15),(s*.23,.15),(s*.23,.165),(s*.27,.165),(s*.28,.15),(s*.34,.15),(s*.35,.165),(s*.52,.165),(s*.54,.15)],kn,o,ax,96,knurl=(min(s*.35,s*.52),max(s*.35,s*.52),.011,0),bw=.004)
    turret((.35,0,sz),'Z'); turret((.35,0,sz),'Y',-1); turret((.35,0,sz),'Y',1)
    for i in range(20):
        a=2*math.pi*i/20; L=.045 if i%5==0 else .022
        o=box('tick',-.0025,.0025,-.001,.001,.285,.285+L,wht,0); o.matrix_world=__import__('mathutils').Matrix.Translation((.35,0,sz))@__import__('mathutils').Matrix.Rotation(a,4,'Z')@__import__('mathutils').Matrix.Translation((0,-.151,0))
    lathe('band',[(3.3,.3062),(3.33,.3062)],red,(0,0,sz),n=96,bw=0)
    # mounts
    for x in(-.45,1.1):
        lathe('ring',[(x-.13,.17),(x-.13,.225),(x+.13,.225),(x+.13,.17)],blk,(0,0,sz),n=64,bw=.012)
        ext('mount',[(x-.15,.29),(x+.15,.29),(x+.11,.6),(x-.11,.6)],-.12,.12,blk,.02)
        box('clamp',x-.17,x+.17,-.16,.16,.27,.38,blk,.02)
        for s in(-1,1):
            box('lug',x-.12,x+.12,s*.25-.045,s*.25+.045,sz-.075,sz+.075,blk,.015)
            for d in(-.065,.065): lathe('ls',[(.07,.03),(.1,.03),(.1,.017),(.085,.015)],stl,(x+d,s*.25,sz),'Z',20,bw=.003)
        lathe('nut',[(-.16,.075),(-.23,.075),(-.235,.06)],drk,(x,0,.325),'Y',6)
@moved
def bipod():
    # bipod
    box('bpmount',4.35,4.85,-.16,.16,-.45,-.33,blk,.025); lathe('bppivot',[(-.27,.07),(.27,.07)],drk,(4.6,0,-.52),'Y',40)
    for s in(-1,1):
        q=(4.6,s*.22,-.52); L=[box('bphead',4.5,4.7,s*.22-.075,s*.22+.075,-.72,-.42,blk,.025),
        lathe('leg1',[(-.65,.062),(-1.5,.062),(-1.52,.075),(-1.64,.075),(-1.66,.06)],blk,(4.6,s*.22,0),'Z',40),
        lathe('leg2',[(-1.6,.042),(-2.25,.042)],stl,(4.6,s*.22,0),'Z',32),
        lathe('foot',[(-2.2,.055),(-2.25,.09),(-2.38,.095),(-2.42,.07)],rub,(4.6,s*.22,0),'Z',32)]
        for o in L: rot(o,q,'X',s*24); rot(o,q,'Y',-9)
