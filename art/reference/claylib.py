import bpy, bmesh, math, random
from mathutils import Vector, noise, Matrix, Quaternion
def hexc(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
MATS={}
def clay(hexv,rough=.62,sss=.12,prints=1.0,gloss=0,paint=None):
    k=(hexv,rough,sss,prints,gloss)
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new('clay_'+hexv.strip('#')); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    tc=n.new('ShaderNodeTexCoord'); co=tc.outputs['Object']
    def math_(op,a,bv=None):
        q=n.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,bv)):
            if v is None: continue
            if hasattr(v,'is_output'): l.new(v,q.inputs[i])
            else: q.inputs[i].default_value=v
        return q.outputs[0]
    def nz(scale,detail=3):
        q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=scale; q.inputs['Detail'].default_value=detail; l.new(co,q.inputs['Vector']); return q.outputs[0]
    big=nz(28,3); fine=nz(900,2); mid=nz(160,4)
    # colour: slight unevenness, like hand mixed clay
    ramp=n.new('ShaderNodeMix'); ramp.data_type='RGBA'; c=hexc(hexv)
    ramp.inputs[6].default_value=tuple(min(1,x*.80) for x in c[:3])+(1,); ramp.inputs[7].default_value=tuple(min(1,x*1.14) for x in c[:3])+(1,)
    l.new(math_('ADD',math_('MULTIPLY',big,.75),math_('MULTIPLY',mid,.25)),ramp.inputs[0]); l.new(ramp.outputs[2],b.inputs['Base Color'])
    # fingerprint whorls inside random patches
    v=n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=42; l.new(co,v.inputs['Vector'])
    d=v.outputs['Distance']; warp=nz(60,1)
    ridge=math_('SINE',math_('ADD',math_('MULTIPLY',d,105.0),math_('MULTIPLY',warp,14.0)))
    sep=n.new('ShaderNodeSeparateColor'); l.new(v.outputs['Color'],sep.inputs[0])
    pick=math_('GREATER_THAN',sep.outputs[0],.42)
    mr=n.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; l.new(d,mr.inputs[0]); mr.inputs[1].default_value=.62; mr.inputs[2].default_value=.25; mr.inputs[3].default_value=0; mr.inputs[4].default_value=1
    fp=math_('MULTIPLY',math_('MULTIPLY',ridge,mr.outputs[0]),pick)
    h=math_('ADD',math_('MULTIPLY',fp,1.5*prints),math_('ADD',math_('MULTIPLY',fine,.35),math_('MULTIPLY',mid,3.0)))
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.00060; l.new(h,bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough
    b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.012,.006,.004); b.inputs['Subsurface Scale'].default_value=.5
    b.inputs['Specular IOR Level'].default_value=.38
    if gloss: b.inputs['Coat Weight'].default_value=gloss; b.inputs['Coat Roughness'].default_value=.12
    MATS[k]=m; return m
def plain(name,hexv,rough=.3,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=hexc(hexv); b.inputs['Roughness'].default_value=rough
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    return m
def finish(name,bm,mat,lump=.0012,freq=38,dents=5,dent=.0022,dr=.014,seed=0,parent=None):
    """hand-worked surface: low lumps plus a few thumb presses"""
    r=random.Random(name+str(seed)); bm.normal_update(); off=Vector((r.random()*50,r.random()*50,r.random()*50))
    vs=list(bm.verts); N=[v.normal.copy() for v in vs]; P=[v.co.copy() for v in vs]
    ds=[(P[r.randrange(len(P))].copy(),dr*r.uniform(.7,1.4),dent*r.uniform(.5,1.2)) for _ in range(dents)]
    for v,p,nn in zip(vs,P,N):
        a=noise.noise(p*freq+off)*lump+noise.noise(p*freq*2.7+off)*lump*.45
        for c,rad,am in ds:
            q=(p-c).length/rad
            if q<1.35:
                a+= -am*(1-q*q)**2 if q<1 else am*.28*math.sin((q-1)/.35*math.pi)
        v.co=p+nn*a
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(mat)
    if parent: o.parent=parent
    return o
def ell(name,loc,rad,mat,rot=(0,0,0),sub=5,power=1.0,**k):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    from mathutils import Euler
    R=Euler(rot).to_matrix(); s=Vector(rad)
    for v in bm.verts:
        c=v.co
        if power!=1: c=Vector([math.copysign(abs(x)**power,x) for x in c])
        v.co=R@Vector((c.x*s.x,c.y*s.y,c.z*s.z))+Vector(loc)
    return finish(name,bm,mat,**k)
def sweep(name,pts,rads,mat,seg=28,per=14,flat=1.0,cap=True,**k):
    """sausage of clay along a smooth path"""
    pts=[Vector(p) for p in pts]
    def cr(a,b,c,d,t): return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)
    P=[];Rr=[]; n=len(pts)
    for i in range(n-1):
        a,b,c,d=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,n-1)]; ra,rb,rc,rd=rads[max(i-1,0)],rads[i],rads[i+1],rads[min(i+2,n-1)]
        for j in range(per): t=j/per; P.append(cr(a,b,c,d,t)); Rr.append(cr(ra,rb,rc,rd,t))
    P.append(pts[-1]); Rr.append(rads[-1])
    if cap: # round ends
        t0=(P[0]-P[1]).normalized(); t1=(P[-1]-P[-2]).normalized(); r0,r1=Rr[0],Rr[-1]; e=6
        P=[P[0]+t0*r0*math.sin(a) for a in [math.pi/2*(1-i/e)*.98 for i in range(e)]]+P+[P[-1]+t1*r1*math.sin(a) for a in [math.pi/2*(i/e)*.98 for i in range(1,e+1)]]
        Rr=[r0*math.cos(math.pi/2*(1-i/e)*.98) for i in range(e)]+Rr+[r1*math.cos(math.pi/2*(i/e)*.98) for i in range(1,e+1)]
    bm=bmesh.new(); rings=[]; up=Vector((0,0,1)); T=(P[1]-P[0]).normalized()
    if abs(T.dot(up))>.9: up=Vector((0,1,0))
    U=(up-T*up.dot(T)).normalized()
    for i,p in enumerate(P):
        T2=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); q=T.rotation_difference(T2); U=(q@U).normalized(); T=T2; V=T.cross(U)
        rings.append([bm.verts.new(p+(U*math.cos(2*math.pi*s/seg)*flat+V*math.sin(2*math.pi*s/seg))*Rr[i]) for s in range(seg)])
    for a,b in zip(rings,rings[1:]):
        for s in range(seg): bm.faces.new((a[s],a[(s+1)%seg],b[(s+1)%seg],b[s]))
    if cap: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    return finish(name,bm,mat,**k)
def lathe(name,prof,mat,loc=(0,0,0),rot=(0,0,0),seg=96,per=8,colors=None,**k):
    from mathutils import Euler
    def cr(a,b,c,d,t): return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)
    pr=[]; n=len(prof)
    for i in range(n-1):
        a,b,c,d=[Vector(prof[max(0,min(n-1,i+q))]) for q in (-1,0,1,2)]
        for j in range(per): pr.append(cr(a,b,c,d,j/per))
    pr.append(Vector(prof[-1])); R=Euler(rot).to_matrix(); bm=bmesh.new(); rings=[]
    for r,z in pr: rings.append([bm.verts.new(R@Vector((max(r,1e-5)*math.cos(2*math.pi*s/seg),max(r,1e-5)*math.sin(2*math.pi*s/seg),z))+Vector(loc)) for s in range(seg)])
    for a,b in zip(rings,rings[1:]):
        for s in range(seg): bm.faces.new((a[s],a[(s+1)%seg],b[(s+1)%seg],b[s]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    return finish(name,bm,mat,**k)

def block(name,loc,size,mat,tx=1.0,ty=1.0,rot=0,round_=.18,sub=5,**k):
    """rounded block; tx,ty<1 pinch the top, so 0.05 gives a roof"""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=2**(sub-1)-1,use_grid_fill=True)
    R=Matrix.Rotation(rot,3,'Z'); s=Vector(size)*.5; rr=round_*min(s)
    for v in bm.verts:
        c=v.co; h=(c.z+1)/2; q=Vector((c.x*s.x,c.y*s.y,c.z*s.z)); inn=Vector([max(-a+rr,min(a-rr,b)) for a,b in zip(s,q)]); d=q-inn
        if d.length>0: q=inn+d.normalized()*rr
        q.x*=1+(tx-1)*h; q.y*=1+(ty-1)*h; v.co=R@q+Vector(loc)+Vector((0,0,s.z))
    return finish(name,bm,mat,**k)
def glow(name,hexv,strength):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=hexc(hexv); b.inputs['Emission Color'].default_value=hexc(hexv); b.inputs['Emission Strength'].default_value=strength; return m
def moved(objs,loc=(0,0,0),rz=0,s=1.0,rx=0):
    M=Matrix.Translation(loc)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Scale(s,4)
    for o in objs: o.matrix_world=M@o.matrix_world
    return objs
def resin(name,hexv,rough=.06,bump=.0006,scale=22,trans=.92):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=hexc(hexv); b.inputs['Roughness'].default_value=rough; b.inputs['Transmission Weight'].default_value=trans; b.inputs['IOR'].default_value=1.33
    tc=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=2; l.new(tc.outputs['Object'],t.inputs['Vector'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=bump*6; bp.inputs['Strength'].default_value=.5; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
