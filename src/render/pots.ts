// Pots: the clay comes from the wheel, the glaze from two ingredients, and the kiln has the last word.
import * as T from 'three';
import { GLAZE_LOOK } from '../content/goods';
import { Rng } from '../sim/rng';
import { U } from './clay';
const cache = new Map<string, T.MeshStandardMaterial>(); const PAT = { drip: 0, speck: 1, crackle: 2, band: 3, bloom: 4, mist: 5 } as const;
export const RAW = ['#C08A62', '#A87350', 0.12, 'mist'] as const;
export function glazeMaterial(glaze: string, finish = 'plain', wet = 0) {
  const k = glaze + finish + wet; const c = cache.get(k); if (c) return c; const L = glaze === 'raw' ? RAW : GLAZE_LOOK[glaze] ?? GLAZE_LOOK['ash+copper'];
  const m = new T.MeshStandardMaterial({ color: '#fff', roughness: .5, side: T.DoubleSide }); const u = { gA: { value: new T.Color(L[0]) }, gB: { value: new T.Color(L[1]) }, gG: { value: L[2] as number }, gP: { value: PAT[L[3] as keyof typeof PAT] }, gF: { value: ['plain', 'run', 'ash', 'crackle', 'halo', 'gold', 'raw'].indexOf(finish) }, gRaw: { value: glaze === 'raw' ? 1 : 0 }, gWet: { value: wet } };
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u, { uClay: U.clayTex, uSun: U.sunDir, uSunCol: U.sunCol }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vP; varying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vP=uv; vO=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vP; varying vec3 vO; uniform vec3 gA,gB,uSun,uSunCol; uniform float gG,gP,gF,gRaw,gWet; uniform sampler2D uClay; float gg=0.;')
      .replace('#include <color_fragment>', `#include <color_fragment>
 float x=vP.x, y=vP.y; vec3 t1=texture2D(uClay,vec2(x*2.,y*.7)).xyz, t2=texture2D(uClay,vec2(x*5.,y*1.9)+.3).xyz; vec3 c=gA; float m=0.;
 float run=gF==1.?.26:.0; float drip=smoothstep(.0,.05,y-(.52-run)-.16*t1.z-.13*sin(x*31.4+t2.z*5.)*t2.z);
 if(gP<.5) m=1.-drip; else if(gP<1.5) m=smoothstep(.62,.70,t2.z)*.85; else if(gP<2.5) m=smoothstep(.045,.0,abs(t1.z-t2.z*.6-.18))*.75; else if(gP<3.5) m=smoothstep(.45,.55,.5+.5*sin(y*26.+t1.z*2.2)); else if(gP<4.5) m=smoothstep(.45,.75,t1.z*.8+t2.z*.35); else m=smoothstep(.75,.1,y+t1.z*.35-.2)*.8;
 c=mix(gA,gB,clamp(m,0.,1.)); if(gF==2.) c=mix(c,vec3(.86,.80,.62),smoothstep(.55,.95,y+t2.z*.35-.18)*.75); if(gF==3.) c=mix(c,gB*.45,smoothstep(.022,.0,abs(fract(t1.z*4.)-.5))*.9); if(gF==4.) c=mix(c,vec3(.93,.45,.22),smoothstep(.34,.0,abs(y-.34-.08*t1.z))*.55); gg=0.; if(gF==5.){ gg=smoothstep(.035,.012,abs(y-.45-.22*sin(x*6.28+1.)-.12*(t1.z-.5))); c=mix(c,vec3(.95,.68,.22),gg); }
 float foot=smoothstep(.085,.06,y+.03*(t2.z-.5)); c=mix(c,vec3(.55,.33,.20),foot*(1.-gRaw)); c*=.86+.26*t1.z; if(gRaw>.5) c*=mix(1.,.72,gWet); diffuseColor.rgb=c;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(mix(.88,.10,gG*(1.-smoothstep(.085,.06,vP.y))),.22,gg); if(gRaw>.5) roughnessFactor=mix(.9,.28,gWet);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=gg*.8;')
      .replace('#include <normal_fragment_maps>', '{ vec2 d=texture2D(uClay,vec2(vP.x*3.,vP.y*1.3)).xy*2.-1.; float ring=sin(vP.y*120.+d.x*2.)*.10; normal=normalize(normal+vec3(d.x*.32,ring*(gRaw>.5?1.4:.8)+d.y*.32,0.)*(1.-gG*.45)); }')
      .replace('#include <opaque_fragment>', '{ vec3 sv=normalize((viewMatrix*vec4(uSun,0.)).xyz); float nl=dot(normal,sv); float w=smoothstep(-.5,.15,nl)*(1.-smoothstep(.05,.6,nl)); outgoingLight+=pow(max(diffuseColor.rgb,vec3(1e-4)),vec3(.72))*vec3(1.,.5,.34)*uSunCol*w*.11; }\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => 'pot2'; cache.set(k, m); return m;
}
/** r: radii from foot to rim (0..1), hgt: height. Outer wall, rolled lip, inner wall. */
export function potGeometry(r: number[], hgt: number, seg = 44, seed = 0) {
  const n = r.length, per = seg < 24 ? 2 : 4, out: [number, number, number][] = []; const at = (t: number) => { const f = Math.min(n - 1.0001, Math.max(0, t * (n - 1))), i = f | 0, u = f - i; const p = (k: number) => r[Math.max(0, Math.min(n - 1, k))]; const a = p(i - 1), b = p(i), c = p(i + 1), d = p(i + 2); return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u * u * u); };
  const M = (n - 1) * per; out.push([0.001, 0, 0]); for (let i = 0; i <= M; i++) { const t = i / M; out.push([Math.max(.05, at(t)), t * hgt, t]); } const th = .055; const R = at(1); out.push([R - th * .5, hgt + th * .45, 1]); for (let i = M; i >= 2; i -= 2) { const t = i / M; out.push([Math.max(.03, at(t) - th), Math.max(.07, t * hgt), t]); } out.push([.001, .07, .12]);
  const rng = new Rng(seed + 7), w1 = rng.range(0, 6), w2 = rng.range(0, 6); const pos: number[] = [], uv: number[] = [], idx: number[] = []; for (const [rr, y, v] of out) for (let j = 0; j <= seg; j++) { const a = (j / seg) * Math.PI * 2; const k = rr * (1 + .012 * Math.sin(a * 2 + w1 + y * 2) + .008 * Math.sin(a * 3 + w2)); pos.push(Math.cos(a) * k, y + .006 * Math.sin(a * 2 + w2) * v, Math.sin(a) * k); uv.push(j / seg, v); } const W = seg + 1; for (let i = 0; i < out.length - 1; i++) for (let j = 0; j < seg; j++) { const a = i * W + j, b = a + W; idx.push(a, b, a + 1, b, b + 1, a + 1); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
export function potMesh(p: { r: number[]; h: number; glaze: string; finish: string; id?: number }, k = 1, seg = 36) { const m = new T.Mesh(potGeometry(p.r, p.h, seg, p.id ?? 0), glazeMaterial(p.finish === 'raw' ? 'raw' : p.glaze, p.finish === 'raw' ? 'raw' : p.finish)); m.scale.setScalar(k); m.castShadow = m.receiveShadow = true; return m; }
