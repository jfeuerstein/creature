from common import *
bk.world('#0F2030',.55)
wz=.0; top=.135
village(top,wz)
sea=sheet('sea',-1.2,1.2,-1.1,.62,lambda x,y:.045,resin('sea','#4FA3AE',rough=.05,trans=.97,bump=.00045,scale=12),amp=.006,freq=7,nx=200,ny=220); sea.visible_shadow=False
block('bed',(0,-.2,-.42),(3,2.2,.05),clay('#2E5560',prints=.2),sub=4)
# jetty
wood=clay('#8A6A4A',rough=.7); wd=clay('#6F5238',rough=.7)
for i in range(9): block(f'pl{i}',(.02,.52-i*.062,.118),(.20,.056,.014),wood if i%2 else wd,sub=4,round_=.5,dents=3,dent=.0014)
for i in range(3):
    for s in (-1,1): lathe(f'post{i}{s}',[(0,-.4),(.012,-.4),(.012,.165),(.008,.172),(0,.172)],wd,loc=(.02+s*.105,.44-i*.20,0),seg=28,dents=3,dent=.001)
moved(explorer(lantern=False),(.02,.085,.132),rz=.0,s=1.12)
sweep('rod',[(.082,.060,.195),(.105,-.03,.285),(.118,-.10,.335)],[.0032,.0024,.0014],clay('#5A3520'),seg=10,dents=0,lump=.0002); sweep('line',[(.118,-.10,.335),(.105,-.16,.20),(.10,-.20,.055)],[.0006]*3,plain('ln','#F3EBD8',.5),seg=6,dents=0,lump=0,cap=False)
lathe('float',[(0,-.012),(.008,-.004),(.009,.004),(.004,.012),(.0015,.024),(0,.024)],clay('#C9472C',rough=.3,gloss=.6),loc=(.10,-.20,.050),seg=28,dents=0,lump=.0003)
lamp=glow('lampg','#FFC36B',30)
lathe('lpost',[(0,.12),(.008,.12),(.006,.34),(0,.34)],clay('#3E4A4E'),loc=(-.075,-.02,0),seg=24,dents=0); ell('lbulb',(-.075,-.02,.355),(.016,.016,.019),lamp,sub=4,dents=0,lump=.0004); lathe('lcap',[(.021,.372),(.020,.377),(.006,.390),(0,.391)],clay('#3E4A4E'),loc=(-.075,-.02,0),seg=28,dents=0)
spot((-.075,-.045,.35),3.2,'#FFB765',.02)
for i,(x,y,L,rz,c) in enumerate(((.03,-.30,.085,.3,'#7FA8B4'),(-.12,-.24,.070,2.7,'#7FA8B4'),(-.07,-.40,.095,.1,'#88B0A8'),(.17,-.42,.07,2.9,'#7FA8B4'),(.0,-.53,.09,.5,'#C98F6A'))): moved(fish(c,'#D8D3BC',L,i+10),(x,y,.018),rz=rz)
backdrop(2.2,5,2.2,[(0,'#5A6C86'),(.25,'#33496A'),(.6,'#1B2C48'),(1,'#0E1A2E')],z0=.05)
R=random.Random(8); stm=glow('star','#FFF3D0',6)
for i in range(26): ell(f'st{i}',(R.uniform(-1.0,1.0),2.1,R.uniform(.62,1.5)),(.006,)*3,stm,sub=2,dents=0,lump=0)
ell('moon',(.28,2.1,1.02),(.075,.02,.075),glow('moon','#FFF0CF',3.5),dents=5,dent=.006,dr=.03,lump=.002)
area((.9,.9,1.4),(0,.1,.05),.5,16,'#9DB9E8'); area((-.9,-.7,.9),(0,0,.05),.9,5,'#4F78A8'); fl=spot((.02,-.34,-.10),1.6,'#7FE0E0',.06); fl.data.use_shadow=False; fl.visible_camera=False; fl.visible_transmission=False; fl.visible_glossy=False
area((0,.3,.9),(0,.9,.15),.5,3,'#FFC08A')
cam((.02,-1.20,.86),(.0,.16,.155),44,fstop=3.6,focus=(.02,.0,.15)); go('s3')
