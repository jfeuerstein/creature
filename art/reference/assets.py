from claylib import *
import random, math
def explorer(coat='#3E7E78',hat='#B4532F',lantern=True):
    o=[]; C=clay; SK='#E8B48C'
    for s in (-1,1): 
        o.append(sweep(f'boot{s}',[(s*.017,.004,.030),(s*.018,.002,.012),(s*.019,-.014,.008)],[.0120,.0125,.0105],C('#4B3A33',rough=.5),dents=2,dent=.001,lump=.0007))
    o.append(lathe('coat',[(0,.022),(.040,.022),(.0425,.030),(.036,.055),(.028,.080),(.021,.094),(0,.098)],C(coat),dents=9,dent=.0024,dr=.016,lump=.0016))
    for z in (.044,.060,.076): o.append(ell(f'btn{z}',(0,-.0415+(z-.03)*.27,z),(.0030,.0022,.0030),C('#E3B34A',rough=.35),sub=3,dents=0,lump=.0002))
    o.append(sweep('scarf',[(.024*math.cos(a),.022*math.sin(a),.0945+.002*math.sin(3*a)) for a in [i*2*math.pi/14 for i in range(15)]],[.0082]*15,C('#EBDCC0'),per=6,cap=False,dents=3,dent=.001))
    o.append(sweep('scarf2',[(.012,-.024,.092),(.017,-.034,.078),(.016,-.037,.060)],[.0070,.0075,.0068],C('#EBDCC0'),flat=.5,dents=2,dent=.001))
    o.append(ell('head',(0,-.002,.124),(.0275,.0255,.0265),C(SK),dents=4,dent=.0010,lump=.0008))
    o.append(ell('nose',(0,-.0290,.1215),(.0044,.0048,.0040),C('#DD9672'),sub=4,dents=0,lump=.0003))
    bl=plain('bead','#0B0A0A',.08,Coat_Weight=1.0)
    for s in (-1,1):
        o.append(ell(f'eye{s}',(s*.0095,-.0262,.1275),(.0030,.0022,.0038),bl,sub=3,dents=0,lump=0)); o.append(ell(f'chk{s}',(s*.0155,-.0215,.1180),(.0050,.0026,.0036),C('#E58F75'),sub=3,dents=0,lump=.0002))
    o.append(sweep('mouth',[(-.0045,-.0263,.1145),(0,-.0275,.1130),(.0045,-.0263,.1145)],[.0009,.0012,.0009],C('#6B2A1C'),seg=10,dents=0,lump=.0001))
    o.append(ell('hat',(0,.0015,.1420),(.0290,.0275,.0195),C(hat,rough=.75),dents=6,dent=.0014)); 
    o.append(sweep('brim',[(.0285*math.cos(a),.0015+.0268*math.sin(a),.1365) for a in [i*2*math.pi/16 for i in range(17)]],[.0056]*17,C(hat,rough=.75),per=5,cap=False,dents=5,dent=.0009))
    o.append(ell('pom',(0,.002,.1635),(.0090,.0090,.0085),C('#EBDCC0'),sub=4,dents=5,dent=.0012,dr=.006))
    for i,x in enumerate((-.010,-.003,.005)): o.append(sweep(f'hair{i}',[(x,-.0225,.1375),(x+.002,-.0285,.1335),(x+.006,-.0285,.1300)],[.0032,.0030,.0012],C('#5A3520'),seg=12,dents=0,lump=.0004))
    hr=(.054,-.020,.060); hl=(-.050,-.018,.046)
    o.append(sweep('armR',[(.020,-.002,.084),(.040,-.008,.072),hr],[.0100,.0100,.0092],C(coat),dents=2,dent=.001)); o.append(sweep('armL',[(-.020,-.002,.084),(-.038,-.006,.066),hl],[.0100,.0100,.0092],C(coat),dents=2,dent=.001))
    o.append(ell('handR',(.057,-.022,.056),(.0082,.0080,.0080),C(SK),sub=4,dents=1,dent=.0006)); o.append(ell('handL',(-.052,-.020,.040),(.0082,.0080,.0080),C(SK),sub=4,dents=1,dent=.0006))
    if lantern:
        L=(.059,-.026,.022); met=C('#5B4A3A',rough=.4)
        o.append(ell('lglow',(L[0],L[1],L[2]+.006),(.0088,.0088,.0110),glow('lamp','#FFC36B',14),sub=4,dents=0,lump=.0004)); o.append(lathe('lbase',[(0,-.010),(.0115,-.010),(.0115,-.005),(0,-.004)],met,loc=L,seg=32,dents=0,lump=.0003)); o.append(lathe('ltop',[(0,.018),(.0118,.017),(.0060,.024),(0,.026)],met,loc=L,seg=32,dents=0,lump=.0003))
        for a in range(4): o.append(sweep(f'lbar{a}',[(L[0]+.0102*math.cos(a*1.57+.7),L[1]+.0102*math.sin(a*1.57+.7),L[2]-.006),(L[0]+.0102*math.cos(a*1.57+.7),L[1]+.0102*math.sin(a*1.57+.7),L[2]+.018)],[.0012]*2,met,seg=8,dents=0,lump=0))
        # bucket
        B=(-.054,-.021,.012); o.append(lathe('bucket',[(0,-.010),(.0120,-.010),(.0160,.012),(.0172,.013),(.0150,.012),(.0125,.002),(0,.001)],C('#6E95A6',rough=.45),loc=B,seg=40,dents=3,dent=.001))
        o.append(sweep('bhandle',[(B[0]-.0155,B[1],B[2]+.012),(B[0],B[1],B[2]+.031),(B[0]+.0155,B[1],B[2]+.012)],[.0013]*3,met,seg=8,dents=0,lump=0))
    return o
def star(c='#D9782F',r=.045,seed=0,n=5):
    o=[]; R=random.Random(seed); m=clay(c); d=clay('#F0B36A')
    o.append(ell(f'star{seed}c',(0,0,.008),(r*.36,r*.36,.010),m,dents=3,dent=.001))
    for i in range(n):
        a=i*2*math.pi/n+R.uniform(-.12,.12); L=r*R.uniform(.92,1.08); b=a+R.uniform(-.25,.25)
        o.append(sweep(f'star{seed}a{i}',[(0,0,.008),(L*.5*math.cos(a),L*.5*math.sin(a),.009),(L*.85*math.cos(a)+L*.12*math.cos(b),L*.85*math.sin(a)+L*.12*math.sin(b),.005)],[r*.26,r*.21,r*.085],m,flat=.62,dents=2,dent=.001))
        for j in range(4): t=.22+.2*j; o.append(ell(f'star{seed}d{i}{j}',(L*t*math.cos(a),L*t*math.sin(a),.0085+r*.155*(1-t*.75)),(.0022,.0022,.0018),d,sub=2,dents=0,lump=.0002))
    return o
def anemone(c='#C46A8E',tip='#F3C9C0',h=.034,r=.020,seed=0,n=26):
    R=random.Random(seed); o=[lathe(f'an{seed}',[(0,0),(r*1.15,0),(r*.9,h*.35),(r*.95,h*.85),(r*.7,h),(r*.3,h*.93),(0,h*.90)],clay(c),seg=48,dents=4,dent=.0014)]
    for i in range(n):
        ring=.86 if i%2 else .55; a=i*2*math.pi/n+R.uniform(-.1,.1); q=r*ring; L=r*(1.05 if i%2 else .85)*R.uniform(.85,1.15)
        o.append(sweep(f'an{seed}t{i}',[(q*math.cos(a),q*math.sin(a),h*.95),((q+L*.45)*math.cos(a),(q+L*.45)*math.sin(a),h+L*.50),((q+L*(.75 if i%2 else .35))*math.cos(a+.15),(q+L*(.75 if i%2 else .35))*math.sin(a+.15),h+L*.95)],[r*.125,r*.105,r*.075],clay(tip),seg=10,per=6,dents=0,lump=.0004))
    return o
def stone(c='#7C7F82',r=(.05,.04,.028),seed=0,barn=6):
    R=random.Random(seed); o=[ell(f'stone{seed}',(0,0,r[2]*.7),r,clay(c,rough=.7),lump=.0045,freq=22,dents=8,dent=.004,dr=.022,seed=seed)]
    for i in range(barn):
        a=R.uniform(0,6.28); e=R.uniform(.35,1.1); p=Vector((r[0]*math.cos(a)*math.cos(e),r[1]*math.sin(a)*math.cos(e),r[2]*math.sin(e)+r[2]*.7)); s=R.uniform(.6,1.2)
        b=lathe(f'barn{seed}{i}',[(0,0),(.0060*s,0),(.0040*s,.0050*s),(.0024*s,.0062*s),(.0018*s,.0045*s),(0,.0035*s)],clay('#E4DCC8',prints=0),seg=18,per=3,dents=0,lump=.0004)
        b.matrix_world=Matrix.Translation(p)@Vector((p.x/r[0]**2,p.y/r[1]**2,(p.z-r[2]*.7)/r[2]**2)).to_track_quat('Z','Y').to_matrix().to_4x4(); o.append(b)
    return o
def kelp(seed=0,L=.16,c='#5E6B2E'):
    R=random.Random(seed); o=[]
    for i in range(4):
        a=R.uniform(-.5,.5)+i*.35; pts=[(0,0,.004)]
        for j in range(1,5): a+=R.uniform(-.45,.45); q=pts[-1]; pts.append((q[0]+L/4*math.cos(a),q[1]+L/4*math.sin(a),.004+.004*(j%2)))
        o.append(sweep(f'kelp{seed}{i}',pts,[.004,.009,.011,.008,.003],clay(c,rough=.4,gloss=.3),flat=.28,seg=16,dents=3,dent=.001))
    return o
def fish(c='#4F8FA8',belly='#E9D9B4',L=.05,seed=0):
    m=clay(c); b=clay(belly); o=[ell(f'fish{seed}',(0,0,0),(L*.5,L*.20,L*.30),m,dents=4,dent=.001,sub=5),ell(f'fb{seed}',(-L*.06,-L*.02,-L*.07),(L*.38,L*.19,L*.22),b,dents=2,dent=.0008)]
    o.append(ell(f'ft{seed}',(L*.60,0,L*.02),(L*.10,L*.035,L*.26),m,rot=(0,.1,0),dents=2,dent=.0008)); o.append(ell(f'ff{seed}',(L*.02,0,L*.32),(L*.18,L*.03,L*.11),m,rot=(0,.3,0),sub=4,dents=1,dent=.0006)); o.append(ell(f'fp{seed}',(-L*.02,-L*.21,-L*.03),(L*.12,L*.03,L*.07),m,rot=(0,.5,.3),sub=4,dents=0))
    w=plain('fw','#F6F1E6',.28,Coat_Weight=.5); k=plain('fk','#0B0A0A',.08,Coat_Weight=1.)
    o.append(ell(f'fe{seed}',(-L*.30,-L*.155,L*.08),(L*.085,L*.05,L*.085),w,sub=4,dents=0,lump=0)); o.append(ell(f'fk{seed}',(-L*.315,-L*.20,L*.08),(L*.042,L*.022,L*.046),k,sub=3,dents=0,lump=0)); return o
def house(w=.13,d=.11,h=.12,wall='#E7D6B8',roof='#7A8791',seed=0):
    R=random.Random(seed); lit=glow('win','#FFC872',5); o=[block(f'h{seed}',(0,0,0),(w,d,h),clay(wall),tx=.94,ty=.94,dents=8,dent=.0028,dr=.022,lump=.0016)]
    o.append(block(f'r{seed}',(0,0,h*.96),(w*1.20,d*1.20,h*.62),clay(roof,rough=.7),tx=.12,ty=.80,dents=10,dent=.003,dr=.018,lump=.002)); o.append(block(f'c{seed}',(w*.28,0,h*1.18),(w*.17,w*.17,h*.55),clay('#A35B40'),sub=4,dents=3,dent=.0012))
    dm=clay('#4A6B63'); o.append(block(f'd{seed}',(-w*.20,-d*.49,0),(w*.24,.010,h*.52),dm,sub=4,round_=.5,dents=1,dent=.0008))
    for i,(x,z) in enumerate(((w*.20,h*.36),(w*.20,h*.70),(-w*.20,h*.70))):
        o.append(block(f'w{seed}{i}',(x,-d*.482,z-h*.07),(w*.17,.008,h*.17),lit,sub=3,round_=.4,dents=0,lump=.0003)); o.append(block(f's{seed}{i}',(x,-d*.50,z-h*.105),(w*.23,.012,h*.035),clay('#F3E9D2'),sub=3,dents=0,lump=.0004)); o.append(block(f'm{seed}{i}',(x,-d*.496,z-h*.07),(w*.02,.007,h*.17),clay('#F3E9D2'),sub=2,dents=0,lump=.0002))
    return o
def lighthouse():
    o=[lathe('lh',[(0,0),(.062,0),(.058,.03),(.047,.13),(.040,.21),(.0385,.225),(0,.228)],clay('#EFE6D2'),dents=9,dent=.003,dr=.024,lump=.0018)]
    for z,r in ((.075,.0535),(.150,.0462)): o.append(lathe(f'lhb{z}',[(r*.9,-.016),(r+.0012,-.015),(r-.001,.015),(r*.9,.016)],clay('#B4532F'),loc=(0,0,z),dents=3,dent=.0014))
    o.append(lathe('lhd',[(0,.225),(.052,.224),(.053,.234),(.034,.238),(0,.238)],clay('#5B6A70'),dents=3)); o.append(lathe('lhg',[(0,.238),(.026,.238),(.027,.262),(.024,.280),(0,.281)],glow('beam','#FFD58A',16),seg=40,dents=0)); o.append(lathe('lhr',[(.034,.279),(.036,.284),(.018,.304),(.004,.314),(0,.314)],clay('#B4532F'),seg=48,dents=3)); return o
def sand(w,y0,y1,pools,slope=.10,nx=260,ny=420,wetline=None,col='#CDA874'):
    """pools: (x,y,rx,ry,depth). Returns object and height(x,y)"""
    def H(x,y):
        z=slope*(y); n=noise.noise(Vector((x*5,y*5,3)))*.012; r=math.sin((y+noise.noise(Vector((x*6,y*3,9)))*.055)*2*math.pi/.040); fade=.55+.45*noise.noise(Vector((x*7,y*7,20)))
        q=0; damp=1
        for px,py,rx,ry,dp in pools:
            e=math.hypot((x-px)/rx,(y-py)/ry)+noise.noise(Vector((x*14,y*14,px*9)))*.10
            tt=min(1,max(0,(1.75-e)/.65)); tt=tt*tt*(3-2*tt); z=z*(1-tt)+slope*py*tt
            if e<1.45: damp*=min(1,max(0,(e-.9)/.5)); 
            if e<1: q=min(q,-dp*(1-e**3)); 
            elif e<1.45: q+=.006*math.sin((e-1)/.45*math.pi)
        return z*1.0+n*damp+r*.0030*fade*damp+q+noise.noise(Vector((x*45,y*45,1)))*.0012
    me=bpy.data.meshes.new('sand'); V=[];F=[];W=[]
    for j in range(ny):
        y=y0+(y1-y0)*j/(ny-1)
        for i in range(nx):
            x=-w/2+w*i/(nx-1); V.append((x,y,H(x,y))); wt=0
            for px,py,rx,ry,dp in pools: wt=max(wt,1-max(0,(math.hypot((x-px)/rx,(y-py)/ry)-.95)/.75))
            if wetline is not None: wt=max(wt,min(1,max(0,(wetline-y)/.22+.5+noise.noise(Vector((x*6,y*2,5)))*.7)))
            W.append(max(0,min(1,wt)))
    for j in range(ny-1):
        for i in range(nx-1): a=j*nx+i; F.append((a,a+1,a+nx+1,a+nx))
    me.from_pydata(V,[],F); at=me.attributes.new('wet','FLOAT','POINT'); at.data.foreach_set('value',W); PF=[max([min(1,max(0,(1.0-math.hypot((x-px)/rx,(y-py)/ry))/.45)) for px,py,rx,ry,dp in pools]+[0]) for x,y,z in V]; a2=me.attributes.new('floor','FLOAT','POINT'); a2.data.foreach_set('value',PF)
    for f in me.polygons: f.use_smooth=True
    ob=bpy.data.objects.new('sand',me); bpy.context.collection.objects.link(ob); base=clay(col,rough=.85,sss=.05,prints=.12); m=base.copy(); n=m.node_tree.nodes; l=m.node_tree.links; b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    a=n.new('ShaderNodeAttribute'); a.attribute_name='wet'; mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; src=b.inputs['Base Color'].links[0].from_socket; l.new(a.outputs['Fac'],mx.inputs[0]); l.new(src,mx.inputs[6]); mx.inputs[7].default_value=(.50,.46,.46,1); a3=n.new('ShaderNodeAttribute'); a3.attribute_name='floor'; mf=n.new('ShaderNodeMix'); mf.data_type='RGBA'; l.new(a3.outputs['Fac'],mf.inputs[0]); l.new(mx.outputs[2],mf.inputs[6]); mf.inputs[7].default_value=hexc('#4FA79C'); l.new(mf.outputs[2],b.inputs['Base Color'])
    mr=n.new('ShaderNodeMapRange'); l.new(a.outputs['Fac'],mr.inputs[0]); mr.inputs[3].default_value=.85; mr.inputs[4].default_value=.22; l.new(mr.outputs[0],b.inputs['Roughness']); l.new(a.outputs['Fac'],b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value=.10
    me.materials.append(m); return ob,H
def sheet(name,x0,x1,y0,y1,z,mat,amp=.004,freq=9,nx=140,ny=140,edge=None):
    V=[];F=[]
    for j in range(ny):
        for i in range(nx):
            x=x0+(x1-x0)*i/(nx-1); y=y0+(y1-y0)*j/(ny-1); zz=z(x,y) if callable(z) else z
            V.append((x,y,zz+amp*noise.noise(Vector((x*freq,y*freq*2.2,4)))+amp*.5*noise.noise(Vector((x*freq*2.5,y*freq*4,8)))))
    for j in range(ny-1):
        for i in range(nx-1): a=j*nx+i; F.append((a,a+1,a+nx+1,a+nx))
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); 
    for f in me.polygons: f.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(mat); return o
def backdrop(y,w,h,stops,z0=-.4):
    """painted sky on a board"""
    me=bpy.data.meshes.new('sky'); me.from_pydata([(-w/2,y,z0),(w/2,y,z0),(w/2,y,z0+h),(-w/2,y,z0+h)],[],[(0,1,2,3)]); o=bpy.data.objects.new('sky',me); bpy.context.collection.objects.link(o)
    m=bpy.data.materials.new('sky'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); out=n.new('ShaderNodeOutputMaterial'); em=n.new('ShaderNodeEmission'); l.new(em.outputs[0],out.inputs[0])
    tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sp.inputs[0]); nz=n.new('ShaderNodeTexNoise'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,1,9); l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],nz.inputs['Vector']); nz.inputs['Detail'].default_value=5
    ad=n.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; l.new(nz.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.16; l.new(sp.outputs[2],ad.inputs[2]); mr=n.new('ShaderNodeMapRange'); l.new(ad.outputs[0],mr.inputs[0]); mr.inputs[1].default_value=z0+.08; mr.inputs[2].default_value=z0+h
    cr=n.new('ShaderNodeValToRGB'); l.new(mr.outputs[0],cr.inputs[0]); e=cr.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for q,(p,c) in zip(e,stops): q.position=p; q.color=hexc(c)
    l.new(cr.outputs[0],em.inputs[0]); em.inputs[1].default_value=1.0; me.materials.append(m); return o
def area(loc,target,size,power,color):
    d=bpy.data.lights.new('a','AREA'); d.size=size; d.energy=power; d.color=hexc(color)[:3]; o=bpy.data.objects.new('a',d); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def spot(loc,energy,color,r=.02):
    d=bpy.data.lights.new('p','POINT'); d.energy=energy; d.color=hexc(color)[:3]; d.shadow_soft_size=r; o=bpy.data.objects.new('p',d); bpy.context.collection.objects.link(o); o.location=loc; return o
def cam(loc,target,lens,fstop=None,focus=None):
    c=bpy.data.cameras.new('cam'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_start=.01; o=bpy.data.objects.new('cam',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=(Vector(focus or target)-Vector(loc)).length
    return o

def pool(px,py,rx,ry,level,mat,nr=30,na=120):
    V=[(px,py,level)];F=[]
    for r in range(1,nr+1):
        for a in range(na):
            t=2*math.pi*a/na; k=1.10*r/nr; x=px+rx*k*math.cos(t); y=py+ry*k*math.sin(t); V.append((x,y,level+.0009*noise.noise(Vector((x*30,y*60,2)))))
    for a in range(na): F.append((0,1+a,1+(a+1)%na))
    for r in range(nr-1):
        for a in range(na): p=1+r*na; F.append((p+a,p+na+a,p+na+(a+1)%na,p+(a+1)%na))
    me=bpy.data.meshes.new('pool'); me.from_pydata(V,[],F)
    for f in me.polygons: f.use_smooth=True
    o=bpy.data.objects.new('pool',me); bpy.context.collection.objects.link(o); me.materials.append(mat); o.visible_shadow=False; return o
def crab(c='#5C7A4A',seed=0,s=1.0):
    m=clay(c); p=clay('#D9C79A'); o=[ell(f'cb{seed}',(0,0,.016),(.026,.019,.010),m,power=.92,dents=4,dent=.001)]
    bl=plain('cbk','#0B0A0A',.08,Coat_Weight=1.)
    for q in (-1,1):
        o.append(ell(f'ce{seed}{q}',(q*.008,-.018,.023),(.0036,.0034,.0040),bl,sub=3,dents=0,lump=0))
        o.append(sweep(f'ca{seed}{q}',[(q*.020,-.010,.015),(q*.032,-.020,.014),(q*.026,-.034,.013)],[.0050,.0062,.0070],m,dents=1,dent=.0006)); o.append(sweep(f'cc{seed}{q}',[(q*.026,-.034,.013),(q*.020,-.044,.017),(q*.012,-.048,.018)],[.0070,.0050,.0018],m,dents=0)); o.append(sweep(f'cd{seed}{q}',[(q*.026,-.034,.012),(q*.020,-.044,.008),(q*.012,-.049,.010)],[.0060,.0042,.0016],p,dents=0))
        for i in range(4): y=-.004+i*.007; o.append(sweep(f'cl{seed}{q}{i}',[(q*.020,y,.015),(q*.036,y+.003+(i-1)*.004,.021),(q*.048,y+.006+(i-1)*.008,.002)],[.0042,.0036,.0014],m,seg=14,dents=0,lump=.0004))
    return o
def vase(prof,c,loc,seed=0,gloss=.7,rot=0):
    return lathe(f'vase{seed}',prof,clay(c,rough=.32,gloss=gloss),loc=loc,seg=72,dents=4,dent=.0012,dr=.012,lump=.0009,seed=seed)
