#!/usr/bin/env python3
# tools/every.py PORT SAVE : on an open phone, a saved day; the bot finishes every close-up of that day, one line each
import sys,json,urllib.request,urllib.error,os
port,save=sys.argv[1:3]; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def c(*a,t=200):
    try: return urllib.request.urlopen(urllib.request.Request(f'http://localhost:{port}',data=json.dumps([str(x) for x in a]).encode()),timeout=t).read().decode()
    except urllib.error.HTTPError as e: return 'ERR '+e.read().decode()[:300]
    except Exception as e: return 'ERR '+str(e)[:120]
def quiet():
    q=0
    for k in range(60):
        r=c('js','(()=>{const b=[...document.querySelectorAll(".card button, .ask button, .page .btn, .foot button, .choice")].filter(x=>x.offsetParent);if(b.length){(b[0].classList.contains("choice")?b[0]:b.at(-1)).click();return 1}const q=document.querySelector(".quiet");if(q){q.dispatchEvent(new PointerEvent("pointerup",{bubbles:true}));return 1}return SW.busy?1:0})()')
        q=q+1 if r.strip().startswith('0') else 0
        if q>1: return True
        c('wait',400)
    return False
c('load',f'.shots/saves/{save}.json',60); c('wait',600)
for k in range(6):
    c('tap',195,700)
    if c('js','SW.started').startswith('true'): break
    c('wait',400)
quiet(); c('js','if(SW.mode!==SW.shore) void SW.go(SW.shore); 1'); c('wait',900)
ids=json.loads(json.loads(c('js','JSON.stringify(SW.shore.things.filter(t=>/^(s|q|w|p|x)?\\d|spot|^[a-z]+\\d+$|sight|crate|barrel|net|sand|gull/.test(t.id)&&!/npc|start|house/.test(t.id)).map(t=>[t.id,t.label,t.icon]))').strip()))
print(save,len(ids),ids if len(ids)<3 else '')
for i,l,ic in ids:
    if not c('js',f'(()=>{{const t=SW.shore.things.find(t=>t.id==="{i}");if(!t)return 0;SW.shore.pos.set(t.x,0,t.z+1.2);void t.act();return 1}})()').strip().startswith('1'): continue
    c('wait',1500); m=c('js','SW.mode===SW.shore?"shore":SW.mode.constructor.name+" "+(SW.mode.verb||SW.mode.q&&SW.mode.q.verb||"")').strip(); r=c('auto',1,40000) if 'shore' not in m else '-'
    c('wait',700); ok=quiet(); back=c('js','SW.mode===SW.shore').strip()
    print(i,l,ic,m,'|',r.strip()[:260],'|',ok,back,flush=True)
    if back!='true':
        c('js','SW.mode.quit?.();void SW.go(SW.shore);1'); c('wait',1500); quiet()
