from sim import *
import sys
OPEN={'1':0,'2':0,'3':0,'Q':0,'4':6,'5':21,'B':45,'6':75,'7':130}
ING=[0,0,9,28,65,115,180,260]
ARR=[0,0,3,9,16,30,48,75,110,150]; NSC=12
EV={'2027-03-20','2027-04-20','2027-05-20','2027-06-21','2027-07-05','2027-08-03','2027-09-01','2027-09-23','2027-10-30','2027-11-14','2027-12-22','2027-12-31','2028-01-26','2028-02-14','2028-02-25'}
def run2(seed,p=1.0,days=365,hour=21,tunedoff=0,enc=4,l2=.24,l3=.075,fr=.075,pr=.20,gl=.12):
    rng=random.Random(seed); L=[0]*N; finds=0; parts=0; glz=set(); doors=0; dd=set(); out=[]; prev='clear'; v=0; prog=0.0; bun=1; firing=None; sc=[0]*10; last=[-99]*10; dry=0; owed=None
    for d in range(days):
        date=START+D.timedelta(days=d); se=SEAS[date.month]; w=weather(rng,se); b=bands(d,hour); got=[]; bun=min(12,bun+3.5)
        play=d==0 or rng.random()<p; prog+=1 if play else .5
        month=d//28
        if play:
            v+=1
            if firing is not None and firing not in glz: glz.add(firing); got.append('glaze')
            av=[i for i in avail(b,se,w,prev,True,None) if OPEN[C[i]['zone']]<=prog]
            pool=list(av)
            for e in range(enc):
                if not pool: break
                wt=[RAR[C[i]['rarity']]*(1.5 if L[i]==0 else 1.1 if L[i]<3 else .5) for i in pool]; i=rng.choices(pool,wt)[0]; pool.remove(i)
                if L[i]==0: L[i]=1; got.append('meet')
                elif L[i]==1 and rng.random()<l2: L[i]=2; got.append('habit')
                elif L[i]==2 and rng.random()<l3*(1.6 if i in av else 1): L[i]=3; got.append('secret')
            nb=int(min(bun,6)); bun-=nb
            if finds<36 and rng.random()<1-(1-fr*(2 if prev=='storm' else 1)*(1.25-finds/60))**(nb/3): finds+=1; got.append('find')
            # one big piece at a time; a new one starts each 28 days, late ones carry over
            cap=5*min(12,month+1)
            if parts<cap and rng.random()<pr*(2 if prev=='storm' else 1)*(1.6 if cap-parts>5 else 1): parts+=1; got.append('part')
            have=[i for i in range(8) if ING[i]<=prog]; combos=[(x,y) for x in have for y in have if x<y]; new=[c for c in combos if c not in glz]
            firing=(rng.choice(new) if new and rng.random()<gl else rng.choice(combos)) if rng.random()<.75 else None
            near=min(M,key=lambda x:abs((x-date).days))
            if b==7 and near not in dd and doors<24: dd.add(near); doors+=1; got.append('door')
            # at most one written scene a visit; each friend waits about 3.5 weeks between scenes
            if date.isoformat() in EV: got.append('event')
            for n in sorted(range(10),key=lambda n:last[n]):
                if d>=ARR[n] and sc[n]<NSC and d-last[n]>=(5 if sc[n]==0 else 9 if sc[n]<2 else 24) and rng.random()<.5: sc[n]+=1; last[n]=d; got.append('scene'); break
            dry=0 if got else dry+1
            if dry==3:   # mercy rule: the fourth quiet visit in a row is never quiet
                known=[i for i in av if 0<L[i]<3]; un=[i for i in av if L[i]==0]; dry=-1
                nxt='meet' if un else 'line' if known else 'find' if finds<36 else None
                owed=nxt
            elif owed:
                if owed=='meet' and [i for i in av if L[i]==0]: L[rng.choice([i for i in av if L[i]==0])]=1; got.append('meet')
                elif [i for i in av if 0<L[i]<3]: i=rng.choice([i for i in av if 0<L[i]<3]); L[i]+=1; got.append('habit' if L[i]==2 else 'secret')
                elif finds<36: finds+=1; got.append('find')
                owed=None; dry=0 if got else dry
        out.append(got if play else None); prev=w
    return dict(disc=out,v=v,L=L,finds=finds,parts=parts,glz=len(glz),doors=doors,sc=sum(sc))
if __name__=='__main__':
    q=sys.argv[1:]; res={}
    for p,name in ((1.0,'every day'),(5/7,'5 a week'),(3/7,'3 a week')):
        R=[run2(s,p) for s in range(200)]; f=lambda g:round(st.mean(g(r) for r in R),1)
        coll=lambda r:sum(sum(1 for y in x if y not in('scene','event')) for x in r['disc'] if x is not None)
        print(name,'visits',f(lambda r:r['v']),'collection',f(coll),'/364  met',f(lambda r:sum(l>0 for l in r['L'])),'habits',f(lambda r:sum(l>1 for l in r['L'])),'secrets',f(lambda r:sum(l>2 for l in r['L'])),'finds',f(lambda r:r['finds']),'parts',f(lambda r:r['parts']),'glz',f(lambda r:r['glz']),'doors',f(lambda r:r['doors']),'scenes',f(lambda r:r['sc']))
        rows=[]
        for i in range(13):
            c=collections.Counter(y for r in R for x in r['disc'][i*28:(i+1)*28] if x for y in x); rows.append({k:round(c[k]/200,1) for k in('meet','habit','secret','find','part','glaze','door','scene','event')})
        print('  per 4 weeks',[round(sum(r.values())) for r in rows]); 
        if p==1: 
            for r in rows: print('   ',r)
        res[name]=rows
        for a,b in ((0,91),(91,182),(182,273),(273,365)):
            z=[x for r in R for x in r['disc'][a:b] if x is not None]; print('   days',a,b,'visits with something new',round(st.mean(1 if x else 0 for x in z),2),end=';')
        # longest dry run
        dr=[]
        for r in R:
            m=c=0
            for x in r['disc']:
                if x is None: continue
                c=0 if x else c+1; m=max(m,c)
            dr.append(m)
        print('\n   longest run of visits with nothing new: median',st.median(dr),'worst',max(dr)); print('   first week per visit',[round(st.mean(len(r['disc'][i]) for r in R if r['disc'][i] is not None),1) for i in range(7)])
    json.dump(res,open('pace.json','w'))
