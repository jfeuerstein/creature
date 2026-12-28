import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import blkit as bk; bk.reset()
from pell import build; from assets import *
OUT='/tmp/claude-0/s/282809983060/scratchpad/clay/'
def go(name):
    q=sys.argv[-1]
    if q=='final': bk.setup_render('CYCLES',(624,1352),samples=64,quality='draft')
    else: bk.setup_render('CYCLES',(292,632),samples=28,quality='preview')
    bk.render(OUT+f'{name}_{q}.png')
def village(top,wz,wy=.60,lit=True,x0=-.95,x1=.95,rows=3):
    wall=clay('#7D8385',rough=.75,prints=.3); w2=clay('#8E8C82',rough=.75,prints=.3); R=random.Random(3)
    for r in range(rows):
        x=x0
        while x<x1:
            w=R.uniform(.09,.16); block(f'wall{r}{x:.2f}',(x+w/2,wy+.03+R.uniform(-.004,.004),wz-.02+r*.052),(w-.004,.08,.054),wall if R.random()<.6 else w2,sub=4,round_=.35,dents=4,dent=.002); x+=w
    block('quay',(0,1.00,top-.05),(2.1,.78,.05),clay('#A79C86',rough=.8,prints=.2),sub=5,dents=12,dent=.003)
    moved(lighthouse(),(-.26,.83,top),s=1.25); moved(house(seed=1),(-.05,.84,top),rz=.10,s=.95); moved(house(.12,.10,.15,'#D98F6B','#5E6E78',2),(.12,.83,top),rz=-.08,s=.98); moved(house(.13,.11,.12,'#A9BDB4','#8B5A46',3),(.30,.80,top),rz=-.20,s=1.0)
    moved(house(.12,.10,.13,'#E9C46A','#6C5B73',4),(.03,1.03,top+.06),s=1.1); moved(house(.12,.10,.13,'#E7D6B8','#7A8791',5),(.21,1.04,top+.09),s=1.15); moved(house(.12,.10,.13,'#C98C8C','#5E6E78',6),(-.12,1.10,top+.05),s=1.1)
    ell('hill',(.05,1.25,top-.02),(.75,.30,.17),clay('#6F7F55',prints=.3),dents=12,dent=.006,dr=.05,lump=.004)
