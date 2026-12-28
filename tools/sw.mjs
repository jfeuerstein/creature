// After a build: writes dist/sw.js with the list of files to keep, so the game opens with no signal.
import fs from 'node:fs'; import path from 'node:path'; import { createHash } from 'node:crypto';
const D = 'dist', files = []; (function walk(d) { for (const f of fs.readdirSync(d)) { const p = path.join(d, f); if (fs.statSync(p).isDirectory()) walk(p); else files.push(path.relative(D, p)); } })(D);
const keep = files.filter((f) => !/^(sw\.js|viewer|audio-test|assets\/viewer|models\/_|models\/.*(_wip|_tmp)|models\/x)/.test(f) && !f.endsWith('.map')).sort(); const h = createHash('sha1'); for (const f of keep) h.update(f).update(fs.readFileSync(path.join(D, f)));
const v = h.digest('hex').slice(0, 10); const sums = Object.fromEntries(keep.map((f) => [f, createHash('sha1').update(fs.readFileSync(path.join(D, f))).digest('hex').slice(0, 8)]));
fs.writeFileSync(path.join(D, 'sw.js'), `const V='slack-${v}',S=${JSON.stringify(sums)};
const U=(f)=>new URL(f,self.registration.scope).href;
self.addEventListener('install',(e)=>e.waitUntil((async()=>{const c=await caches.open(V);const old=(await caches.keys()).filter((k)=>k.startsWith('slack-')&&k!==V);const was={};for(const k of old){const o=await caches.open(k);const r=await o.match(U('__sums'));if(r)was[k]=await r.json();}
await Promise.all(Object.keys(S).map(async(f)=>{for(const k of old)if(was[k]&&was[k][f]===S[f]){const r=await(await caches.open(k)).match(U(f));if(r)return c.put(U(f),r);}const r=await fetch(U(f),{cache:'no-cache'});if(!r.ok)throw new Error(f);await c.put(U(f),r);}));await c.put(U('__sums'),new Response(JSON.stringify(S)));await self.skipWaiting();})()));
self.addEventListener('activate',(e)=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k!==V&&k.startsWith('slack-'))await caches.delete(k);await self.clients.claim();})()));
self.addEventListener('fetch',(e)=>{if(e.request.method!=='GET'||!e.request.url.startsWith(self.registration.scope))return;const u=e.request.mode==='navigate'?U('index.html'):e.request.url.split('?')[0].split('#')[0];e.respondWith(caches.open(V).then((c)=>c.match(u)).then((r)=>r||fetch(e.request)));});
`); console.log(`sw.js ${v}: ${keep.length} files, ${(keep.reduce((a, f) => a + fs.statSync(path.join(D, f)).size, 0) / 1048576).toFixed(1)} MB`);
