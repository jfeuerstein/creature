import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from claylib import *
import blkit as bk
RED='#BE4E31'; PALE='#EE9C72'; CREAM='#EFE3CB'; BLUE='#33659B'; NAVY='#23415F'; TAN='#8A5530'
def build():
    C=lambda h,**k: clay(h,**k); o=[]
    # shell: a chipped teapot carried on the back, tilted
    tilt=(math.radians(-16),0,0); sh=(0,.045,.062)
    o.append(lathe('shell_pot',[(0,-.052),(.030,-.052),(.050,-.040),(.068,-.012),(.070,.016),(.056,.042),(.036,.056),(.031,.059)],C(CREAM,rough=.42,gloss=.35),loc=sh,rot=tilt,lump=.0016,dents=9,dent=.0026,dr=.02))
    def on(p): 
        from mathutils import Euler
        return tuple(Euler(tilt).to_matrix()@Vector(p)+Vector(sh))
    for z,r,h in ((-.004,.0705,BLUE),(.020,.0690,BLUE)):
        o.append(sweep(f'band{z}',[on((r*math.cos(a),r*math.sin(a),z)) for a in [i*math.pi*2/24 for i in range(25)]],[.0032]*25,C(h),per=5,seg=16,cap=False,flat=1,lump=.0008,dents=0))
    o.append(lathe('lid',[(0,.020),(.012,.019),(.028,.010),(.034,.002),(.033,-.003),(0,-.004)],C(CREAM,rough=.42,gloss=.35),loc=on((0,0,.062)),rot=(math.radians(-22),math.radians(6),0),dents=4,dent=.0018))
    o.append(ell('knob',on((.002,.001,.090)),(.0105,.0105,.0095),C(BLUE),sub=4,dents=2,dent=.001,lump=.0006))
    o.append(sweep('spout',[on(p) for p in ((.058,.0,-.012),(.082,.0,-.002),(.092,.0,.022),(.104,.0,.040))],[.017,.0125,.0095,.0088],C(CREAM,rough=.42,gloss=.35),dents=3,dent=.0014))
    o.append(sweep('handle',[on(p) for p in ((-.058,.0,.030),(-.088,.0,.036),(-.100,.0,.008),(-.086,.0,-.020),(-.060,.0,-.024))],[.0075,.007,.0068,.007,.0078],C(CREAM,rough=.42,gloss=.35),dents=3,dent=.0012))
    # body
    o.append(ell('body',(0,-.036,.048),(.050,.040,.034),C(RED),power=.94,dents=8,dent=.0022))
    o.append(ell('belly',(0,-.058,.036),(.036,.024,.021),C(PALE),dents=4,dent=.0015))
    # eyes on stalks
    wh=plain('eye_white','#F6F1E6',.28,Coat_Weight=.5); bl=plain('eye_black','#0B0A0A',.08,Coat_Weight=1.0)
    for s in (-1,1):
        top=(s*.025,-.062,.107)
        o.append(sweep(f'stalk{s}',[(s*.019,-.046,.072),(s*.022,-.053,.088),top],[.0085,.0068,.0072],C(RED),dents=1,dent=.001,lump=.0007))
        o.append(ell(f'eye{s}',(s*.026,-.066,.112),(.0165,.0158,.0168),wh,sub=5,lump=.0003,dents=0))
        o.append(ell(f'pupil{s}',(s*.0235,-.0795,.1115),(.0072,.0040,.0080),bl,sub=4,lump=0,dents=0))
        o.append(sweep(f'lid{s}',[(s*.0425,-.070,.1165),(s*.034,-.0805,.1225),(s*.022,-.0815,.1235),(s*.0105,-.0725,.1195)],[.0030,.0044,.0044,.0030],C(RED),seg=16,dents=0,lump=.0005))
    # mouth: a small replaceable piece
    o.append(sweep('mouth',[(-.0125,-.0815,.0405),(-.005,-.0845,.0372),(.004,-.0845,.0370),(.0135,-.0812,.0420)],[.0017,.0021,.0021,.0017],C('#4A1610'),seg=12,dents=0,lump=.0002))
    for s in (-1,1): o.append(ell(f'cheek{s}',(s*.029,-.0755,.046),(.0085,.0040,.0062),C('#F08A74'),rot=(0,0,s*.5),sub=4,dents=0,lump=.0004))
    # claws: one big, one small
    def claw(s,k,base,el,hand):
        o.append(sweep(f'arm{s}',[base,el,hand],[.0095*k,.0108*k,.0098*k],C(RED),dents=2,dent=.0012))
        h=Vector(hand); 
        o.append(ell(f'palm{s}',h+Vector((s*.004*k,-.014*k,.004*k)),(.0195*k,.0225*k,.0165*k),C(RED),rot=(.2,0,-s*.35),dents=4,dent=.0018))
        a=h+Vector((s*.006*k,-.030*k,.010*k)); 
        o.append(sweep(f'thumb{s}',[a,a+Vector((s*.001*k,-.012*k,.017*k)),a+Vector((-s*.007*k,-.027*k,.022*k))],[.0105*k,.0088*k,.0034*k],C(RED),dents=1,dent=.001))
        b=h+Vector((s*.004*k,-.030*k,-.004*k))
        o.append(sweep(f'finger{s}',[b,b+Vector((s*.002*k,-.014*k,-.007*k)),b+Vector((-s*.006*k,-.029*k,-.004*k))],[.0095*k,.0075*k,.0032*k],C(PALE),dents=1,dent=.001))
    claw(-1,1.25,(-.040,-.050,.040),(-.066,-.060,.034),(-.074,-.080,.030))
    claw(1,.92,(.040,-.046,.050),(.070,-.052,.064),(.080,-.062,.086))
    # legs
    for s in (-1,1):
        for i,(ay,ln) in enumerate(((-.030,1.0),(-.006,1.05),(.018,.95))):
            x0=.036; o.append(sweep(f'leg{s}{i}',[(s*x0,ay-.008,.034),(s*(x0+.026*ln),ay-.012,.046),(s*(x0+.047*ln),ay-.016,.026),(s*(x0+.056*ln),ay-.018,.003)],[.0090,.0080,.0062,.0030],C(RED if i%2==0 else '#B83F27'),dents=2,dent=.001,lump=.0008))
    # satchel, strap, letter
    o.append(ell('bag',(.050,-.054,.018),(.0195,.0105,.0155),C(TAN,rough=.7),rot=(0,0,-.75),power=.62,dents=4,dent=.0012))
    o.append(ell('flap',(.0535,-.0595,.0245),(.0200,.0095,.0085),C('#A46A3E',rough=.7),rot=(.25,0,-.75),power=.66,dents=2,dent=.001))
    o.append(ell('button',(.0590,-.0685,.0205),(.0032,.0026,.0032),C('#E3B34A',rough=.35),sub=3,dents=0,lump=.0002))
    o.append(ell('letter',(.045,-.050,.0355),(.0125,.0016,.0095),C('#F7F2E4',prints=.5),rot=(.15,.22,-.75),power=.35,dents=1,dent=.0006,lump=.0003))
    # postmistress cap
    o.append(ell('cap',(0,-.043,.0855),(.0200,.0190,.0085),C(NAVY,rough=.75),rot=(-.10,.10,0),dents=3,dent=.0014))
    o.append(ell('peak',(.0010,-.0600,.0820),(.0145,.0085,.0024),C(NAVY,rough=.75),rot=(.28,.10,0),sub=4,dents=1,dent=.0006,lump=.0004))
    o.append(ell('badge',(.0008,-.0605,.0885),(.0036,.0020,.0036),C('#E3B34A',rough=.35),sub=3,dents=0,lump=.0002))
    return o
