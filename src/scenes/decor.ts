// Changing the front room: the plaster and boards take any color or pattern, and the things in it can be swapped while you watch.
import * as T from 'three';
import { PANELS, PIECE, PIECES, PLAIN, SLOTS, SLOT_NAME, WALLS, type Pat, type Slot } from '../content/home'; import * as H from '../sim/home'; import { clayMaterial, MAT } from '../render/clay'; import { Actor, has } from '../render/models'; import { esc, h } from '../ui/ui'; import * as Store from '../store'; import { ICON } from '../ui/icons'; import type { Game } from '../game'; import type { House } from './house'; import * as Cal from '../sim/cal'; import { dayOfPaint, paintName, paintPhoto } from '../sim/far';
const PATS: Pat[] = ['plain', 'stripe', 'spot', 'check', 'wave', 'leaf', 'star', 'brick'];
const lin = (c: string) => { const k = new T.Color(c); return new T.Vector3(k.r, k.g, k.b); };
const PAINT = { uW1: { value: lin('#F0D3A2') }, uW2: { value: lin('#F0D3A2') }, uPat: { value: 0 }, uP1: { value: lin('#3F827B') }, uWk: { value: 1 } };
/** the room's own clay: anything that was pressed in the plaster's or the boards' color takes the new one, and keeps its thumbprints and its shade */
export function roomMaterial() {
  const m = clayMaterial({ boil: false }) as T.MeshStandardMaterial, was = m.onBeforeCompile;
  m.onBeforeCompile = (s, r) => { was.call(m, s, r); Object.assign(s.uniforms, PAINT); s.fragmentShader = s.fragmentShader.replace('uniform mat3 normalMatrix;', `uniform mat3 normalMatrix; uniform vec3 uW1,uW2,uP1; uniform float uPat,uWk;
float hs(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*4375.5); }
float edge(float d){ return smoothstep(.022,-.022,d); }
float petal(vec2 p,float a){ float c=cos(a),n=sin(a); p=mat2(c,-n,n,c)*p; p.y-=.115; return length(p*vec2(2.3,1.))-.10; }
float pattern(vec2 q){ q+=.018*vec2(sin(q.y*5.+q.x*2.),sin(q.x*4.3)); 
 if(uPat<1.5) return edge(abs(fract(q.x/.62)-.5)*.62-.155);
 if(uPat<2.5){ float r=floor(q.y/.52); vec2 c=vec2(fract(q.x/.60+r*.5)-.5,fract(q.y/.52)-.5)*vec2(.60,.52); return edge(length(c*vec2(1.,1.08))-(.095+.02*hs(vec2(r,floor(q.x/.60+r*.5))))); }
 if(uPat<3.5){ vec2 c=abs(fract(q/.56)-.5)*.56; float k=mod(floor(q.x/.56)+floor(q.y/.56),2.); return k*edge(max(c.x,c.y)-.245); }
 if(uPat<4.5){ float y=q.y+.085*sin(q.x*3.4)+.03*sin(q.x*7.9+1.); return edge(abs(fract(y/.46)-.5)*.46-.05-.02*sin(q.x*2.1)); }
 if(uPat<5.5){ float r=floor(q.y/.74); vec2 i=vec2(floor(q.x/.70+r*.5),r); vec2 c=vec2(fract(q.x/.70+r*.5)-.5,fract(q.y/.74)-.5)*vec2(.70,.74); float s=hs(i)>.5?1.:-1.; c.x*=s; c.y+=.1; float d=min(min(petal(c,.0),petal(c-vec2(0.,.02),.95)),petal(c-vec2(0.,-.03),-.95)); d=min(d,max(abs(c.x)-.013,abs(c.y+.08)-.12)); return edge(d); }
 if(uPat<6.5){ vec2 g=q/.66; vec2 i=floor(g); vec2 c=(fract(g)-.5+(vec2(hs(i),hs(i+3.))-.5)*.5)*.66; float a=atan(c.y,c.x)+hs(i+9.)*6.; float R=mix(.045,.095,hs(i+5.)); return edge(length(c)-R*(.72+.32*cos(a*5.))); }
 float r=floor(q.y/.27); vec2 c=abs(vec2(fract(q.x/.62+r*.5+.03*hs(vec2(r,1.)))-.5,fract(q.y/.27)-.5)*vec2(.62,.27)); return 1.-edge(max(c.x-.292,c.y-.115)); }`)
    .replace('#include <color_fragment>', `#include <color_fragment>
{ vec3 c0=diffuseColor.rgb; float L0=dot(c0,vec3(.3333)); vec3 dn=c0/max(1e-4,length(c0)); bool up=vWP.y>1.5; float back=step(vWP.z,-3.28)*step(-4.5,vWP.z), side=step(5.2,abs(vWP.x));
 if(back+side>.5){ float pl=smoothstep(.978,.990,dot(dn,normalize(vec3(.871,.651,.362)))); { vec2 bq=abs(vWP.xy-vec2(-.89,5.30))-vec2(.40,.33)+.035*vec2(sin(vWP.y*17.),sin(vWP.x*15.)); if(max(bq.x,bq.y)<0.&&back>.5){ pl=uPat>.5?1.:0.; L0=mix(L0,.6,pl*.93); } } 
  if(up&&pl>.01){ float k=L0/.628; vec3 a=uW1; if(uPat>.5){ vec2 q=back>.5?vec2(vWP.x,vWP.y):vec2(vWP.z,vWP.y); a=mix(uW1,uW2,pattern(q)); } diffuseColor.rgb=mix(c0,a*mix(1.,k,.92),pl*uWk); }
  float bd=smoothstep(.960,.978,dot(dn,normalize(vec3(.050,.223,.198)))); if(vWP.y<1.72&&bd>.01){ float k=L0/.157; vec3 a=uP1*min(k,1.5); diffuseColor.rgb=mix(c0,a,bd*uWk); } } }`); };
  const key = m.customProgramCacheKey; m.customProgramCacheKey = () => key.call(m) + 'room4'; return m;
}
export function paintRoom(wall = 'wallPlaster', panel = 'panelTeal') { const w = WALLS[wall] ?? WALLS.wallPlaster; PAINT.uW1.value.copy(lin(w[0])); PAINT.uW2.value.copy(lin(w[1])); PAINT.uPat.value = PATS.indexOf(w[2]); PAINT.uP1.value.copy(lin(PANELS[panel] ?? PANELS.panelTeal)); PAINT.uWk.value = wall === 'wallPlaster' && panel === 'panelTeal' ? 0 : 1; }

// ---------------------------------------------------------------- your own photographs
/** three places on the walls: x, y, z, how wide */
export const FRAMES: [number, number, number, number][] = [[-3.72, 5.06, -3.40, 1.04], [1.5, 2.02, -3.40, .72], [2.5, 2.02, -3.40, .72]];
const WOODS = ['#8A5A38', '#C08A3E', '#4F6478'];
export function frameMesh(i: number, url: string | null): T.Group {
  const g = new T.Group(), w = 1, ht = 1.16, b = .11, col = new T.Color(WOODS[i % 3]);
  for (const [x, y, sx, sy, r] of [[0, ht / 2, w + b * 2.2, b, .012], [0, -ht / 2, w + b * 2.2, b, -.01], [-w / 2 - b * .4, 0, b, ht, .008], [w / 2 + b * .4, 0, b, ht, -.012]] as const) { const q = new T.BoxGeometry(sx, sy, .12, Math.ceil(sx * 7), Math.ceil(sy * 7), 2), p = q.attributes.position, c = new Float32Array(p.count * 4); for (let k = 0; k < p.count; k++) { const n = Math.sin(p.getX(k) * 9 + i) * .006 + Math.sin(p.getY(k) * 11) * .006; p.setZ(k, p.getZ(k) * (1 - .25 * (Math.abs(p.getX(k)) / sx > .49 || Math.abs(p.getY(k)) / sy > .49 ? 1 : 0)) + n); const t = 1 + n * 14; c.set([col.r * t, col.g * t, col.b * t, .2], k * 4); } q.setAttribute('color', new T.BufferAttribute(c, 4)); q.computeVertexNormals(); const m = new T.Mesh(q, MAT.clay); m.position.set(x, y, 0); m.rotation.z = r; m.castShadow = m.receiveShadow = true; g.add(m); }
  const pm = new T.MeshStandardMaterial({ color: '#E9DDC2', roughness: .9 }), pic = new T.Mesh(new T.PlaneGeometry(w, ht), pm); pic.position.z = -.015; g.add(pic); if (url) new T.TextureLoader().load(url, (t) => { t.colorSpace = T.SRGBColorSpace; const a = t.image.width / t.image.height, want = w / ht; if (a > want) { t.repeat.set(want / a, 1); t.offset.x = (1 - want / a) / 2; } else { t.repeat.set(1, a / want); t.offset.y = (1 - a / want) * .55; } pm.map = t; pm.color.set('#ffffff'); pm.needsUpdate = true; });
  g.rotation.z = [.02, -.015, .03][i % 3]; return g;
}

// ---------------------------------------------------------------- changing it while you look at it
/** where each kind of thing goes: x, y, z, turn, size; and what the camera looks at while you choose */
export const SPOT: Partial<Record<Slot, number[]>> = { curtain: [.85, 4.25, -3.42, 0, 1], hang: [-1.06, 5.72, -2.35, 0, 1], sill: [.85, 2.86, -3.22, 0, 1] };
const EYE: Record<Slot | 'photo', number> = { wall: .2, panel: .2, rug: 0, chair: 1.2, lamp: 1.8, corner: 2.6, curtain: .8, hang: -.7, sill: .8, photo: -1.6 };
export const swatch = (id: string) => { if (PANELS[id]) return `<i class="sw" style="background:${PANELS[id]}"></i>`; const w = WALLS[id]; if (!w) return ''; const [a, b, p] = w, G: Record<Pat, string> = { plain: a, stripe: `repeating-linear-gradient(90deg,${a} 0 9px,${b} 9px 18px)`, spot: `radial-gradient(circle at 50% 50%,${b} 0 28%,transparent 30%) 0 0/16px 16px,${a}`, check: `repeating-conic-gradient(${a} 0 25%,${b} 0 50%) 0 0/22px 22px`, wave: `radial-gradient(ellipse at 50% 120%,transparent 56%,${b} 58% 70%,transparent 72%) 0 0/22px 12px,${a}`, leaf: `radial-gradient(ellipse 22% 42% at 34% 40%,${b} 98%,transparent) 0 0/20px 22px,radial-gradient(ellipse 22% 42% at 68% 56%,${b} 98%,transparent) 0 0/20px 22px,${a}`, star: `radial-gradient(circle at 30% 30%,${b} 0 2.4px,transparent 3px) 0 0/19px 19px,radial-gradient(circle at 70% 75%,${b} 0 1.6px,transparent 2.2px) 0 0/19px 19px,${a}`, brick: `linear-gradient(${b} 2px,transparent 2px) 0 0/100% 11px,linear-gradient(90deg,${b} 2px,transparent 2px) 0 0/22px 11px,${a}` }; return `<i class="sw" style="background:${G[p]}"></i>`; };
export const pieceArt = (g: Game, id: string) => swatch(id) || `<img src="${g.por.get(id, { obj: () => new Actor(id, true), yaw: PIECE[id]?.slot === 'curtain' || PIECE[id]?.slot === 'hang' ? 0 : .45, pitch: PIECE[id]?.slot === 'rug' ? .95 : .2 })}" alt="">`;
export const ready = (id: string) => !!swatch(id) || has(id);
/** a tray along the bottom, the room above it: tap a thing and it is there */
export function openRoom(g: Game, first: Slot | 'photo' = 'wall') {
  const s = g.save, hs = g.house as House, ui = g.ui; let tab: Slot | 'photo' = first, changed = 0; g.playing = true; ui.showHud(false); ui.play.innerHTML = ''; const box = h('div', 'tray clay'); const tabs = h('div', 'tray-t'), row = h('div', 'tray-r'), foot = h('div', 'tray-f'); box.append(tabs, row, foot); ui.play.append(box); hs.editing = true;
  const look = () => { hs.look(EYE[tab]); }; const T_ = [...SLOTS, 'photo' as const];
  const close = () => { box.remove(); hs.editing = false; g.playing = false; hs.look(0); ui.showHud(true); g.sfx('close'); g.touchSave(); void g.roomDone(changed); };
  const draw = () => {
    tabs.innerHTML = ''; for (const k of T_) { const n = k === 'photo' ? 0 : PIECES.filter((p) => p.slot === k && H.hasPiece(s, p.id) && ready(p.id)).length; const b = h('button', k === tab ? 'on' : '', esc(k === 'photo' ? 'Photographs' : SLOT_NAME[k]) + (n > 1 ? ` <em>${n}</em>` : ''), () => { tab = k; g.sfx('tap'); draw(); look(); }); tabs.append(b); if (k === tab) requestAnimationFrame(() => b.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' })); }
    row.innerHTML = ''; foot.innerHTML = '';
    if (tab === 'photo') { const cap = (d: number) => d >= 7e6 ? `“${paintName(s, dayOfPaint(d), Cal.dateText(dayOfPaint(d)).split(',')[0])}”` : g.dayName(d), pg: { day: number }[] = [...Object.keys(s.tew.got).map((d) => ({ day: paintPhoto(+d) })).reverse(), ...s.log.filter((p) => p.pic || p.best).slice(-60).reverse()]; s.home.photos.forEach((d, i) => { const c = h('button', 'cell', d === null ? '<span class="dim">Empty frame</span>' : `<span>${esc(cap(d))}</span>`, () => pick(i)); if (d !== null) void Store.getPhoto(d).then((u) => u && c.prepend(Object.assign(new Image(), { src: u, className: 'ph' }))); row.append(c); }); foot.append(h('small', '', pg.length ? 'Three frames for your own photographs.' : 'Sign a page or two first. Then there will be something to frame.'));
      const pick = (i: number) => { if (!pg.length) return; row.innerHTML = ''; if (s.home.photos[i] !== null) row.append(h('button', 'cell', '<span>Take it down</span>', () => { s.home.photos[i] = null; hs.refresh(); draw(); })); for (const p of pg) { const c = h('button', 'cell', `<span>${esc(cap(p.day))}</span>`, () => { s.home.photos[i] = p.day; changed++; g.sfx('fit'); hs.refresh(); hs.pop('photo' + i); draw(); }); void Store.getPhoto(p.day).then((u) => u && c.prepend(Object.assign(new Image(), { src: u, className: 'ph' }))); row.append(c); } }; }
    else { const k = tab, now = H.at(s, k); const l = PIECES.filter((p) => p.slot === k && H.hasPiece(s, p.id) && ready(p.id)); if (!PLAIN[k]) row.append(h('button', 'cell' + (now ? '' : ' on'), '<span class="dim">Nothing</span>', () => { H.put(s, k, ''); g.sfx('tap'); hs.refresh(); draw(); })); for (const p of l) row.append(h('button', 'cell' + (now === p.id ? ' on' : ''), pieceArt(g, p.id) + `<span>${esc(g.text.piece(p.id)[0])}</span>`, () => { if (now === p.id) return; H.put(s, k, p.id); changed++; g.sfx(swatch(p.id) ? 'silt' : 'fit'); hs.refresh(); hs.pop(k); draw(); })); const all = PIECES.filter((p) => p.slot === k).length; foot.append(h('small', '', now ? esc(g.text.piece(now)[1]) : l.length ? 'Nothing there at the moment.' : `Nothing for here yet. ${all} things could go here. The barge has some, and so does the sea.`)); }
    const ok = h('button', 'btn', 'That will do', close); foot.append(ok); void ICON;
  }; draw(); look(); g.sfx('open');
}
