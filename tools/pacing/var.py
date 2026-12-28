
from sim2 import *
import itertools
J=[];K=[];n=[];dist=[]
for s in range(60):
    rng=random.Random(s); prev='clear'; sets=[];st_=[]
    for d in range(365):
        date=START+D.timedelta(days=d); se=SEAS[date.month]; w=weather(rng,se); wd=rng.choice('NESW'); b=bands(d,21); a=frozenset(avail(b,se,w,prev,True,None)); sets.append(a); st_.append((b,w,se,wd,prev=='storm')); prev=w
    J+=[len(a&b)/len(a|b) for a,b in zip(sets,sets[1:])]; K+=[len(a&b)/len(a|b) for a,b in zip(sets,sets[7:])]; n+=[len(a) for a in sets]; dist.append(len(set(st_)))
print('overlap next day',round(st.mean(J),2),'a week later',round(st.mean(K),2),'out per day',min(n),round(st.mean(n)),max(n),'distinct setups',round(st.mean(dist)))
print('bands at 21',dict(sorted(collections.Counter(bands(d,21) for d in range(365)).items())))
print('best band in 07-23h', dict(sorted(collections.Counter(max(bands(d,h) for h in range(7,24)) for d in range(365)).items())))
print([bands(d,21) for d in range(0,31)])
