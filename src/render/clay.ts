// The clay surface: thumbprints from one shared tile, gloss from vertex alpha, warm light bleeding into shadow edges.
import * as T from 'three';

export const U = {
  clayTex: { value: null as T.Texture | null },
  boil: { value: new T.Vector3() },             // the surface shifts a little every few frames, as if just handled
  sunDir: { value: new T.Vector3(-.5, .7, .5) },
  sunCol: { value: new T.Color('#ffd2a8') },
  rimCol: { value: new T.Color('#9fc6d2') },
  night: { value: 0 },                           // 0 day, 1 night: lamps and windows
  time: { value: 0 },
  see: { value: new T.Vector4(0, 0, 0, 0) },               // where the keeper's chest is; w > 0 opens a soft window in what hides them
  rain: { value: 0 },                            // how wet the weather has made everything
  leaf: { value: new T.Color('#7E9A42') },        // what color growing things are this week
  leaf2: { value: new T.Color('#93A04C') },       // and the other green it is mixed with, in patches
  bloom: { value: 1 },                           // how much is in flower
  frost: { value: 0 },                           // white on everything that faces up, in the village only
  speck: { value: new T.Vector4() },             // what lies about on the grass: how much, how big, everywhere or only on grass
  speckA: { value: new T.Color() }, speckB: { value: new T.Color() },
  waterY: { value: -99 },                        // things under the water line are tinted
};

export function loadTextures(base = './tex/') {
  const l = new T.TextureLoader();
  const t = (n: string) => { const x = l.load(base + n + '.webp'); x.wrapS = x.wrapT = T.RepeatWrapping; x.anisotropy = 4; return x; };
  U.clayTex.value = t('clay');
  return { clay: U.clayTex.value, sand: t('sand') };
}

/** growing things and cold ones: shared by plants, roofs and the ground */
export const LEAFY = `uniform vec3 uLeaf; uniform float uBloom,uFrost;
float green(vec3 c){ float m=max(c.r,c.b)+1e-4; return smoothstep(1.02,1.24,c.g/m)*smoothstep(.80,.55,c.b/(c.g+1e-4)); }
vec3 turned(vec3 c){ return uLeaf*clamp(dot(c,vec3(.27,.62,.11))/.30,.16,1.9); }`;
export interface ClayOpts { /** animals and stones: water tints them less than the ground they lie on */ clear?: boolean;  leaf?: 0 | 1 | 2; frost?: boolean; see?: boolean; scale?: number; print?: number; boil?: boolean; side?: T.Side; under?: boolean }

/** the pane that is passing overhead: its picture, where it falls (x, z, 1 / size, strength) and how it leans */
export const OVER = { tex: { value: null as T.Texture | null }, m: { value: new T.Vector4(0, 0, 1, 0) }, r: { value: new T.Vector2(1, 0) } };
const OVER_HEAD = `uniform sampler2D uOverT; uniform vec4 uOverM; uniform vec2 uOverR; vec3 overhead(vec3 w){ if(uOverM.w<.01) return vec3(0.); vec2 q=(w.xz-uOverM.xy)*uOverM.z; q=vec2(q.x*uOverR.x-q.y*uOverR.y,q.x*uOverR.y+q.y*uOverR.x); if(abs(q.x)>.5||abs(q.y)>.5) return vec3(0.); return textureGrad(uOverT,vec2(q.x+.5,.5-q.y),dFdx(w.xz)*uOverM.z,dFdy(w.xz)*uOverM.z).rgb*uOverM.w; }`;
/** lets a material (one that has vWP) be lit by it */
export function litOver(s: { uniforms: Record<string, unknown>; fragmentShader: string }, k: string) { Object.assign(s.uniforms, { uOverT: OVER.tex, uOverM: OVER.m, uOverR: OVER.r }); s.fragmentShader = s.fragmentShader.replace('void main() {', OVER_HEAD + '\nvoid main() {').replace('#include <opaque_fragment>', `{ vec3 ov=overhead(vWP); outgoingLight+=${k}; }\n#include <opaque_fragment>`); }
export function clayMaterial(o: ClayOpts = {}) {
  const m = new T.MeshStandardMaterial({ vertexColors: true, roughness: .8, metalness: 0, side: o.side ?? T.FrontSide });
  const loc = { uScale: { value: o.scale ?? .5 }, uPrint: { value: o.print ?? 1 }, uBoil: o.boil === false ? { value: new T.Vector3() } : U.boil, uFade: { value: 1 }, uSee: o.see === false ? { value: new T.Vector4(0, 0, 0, 0) } : U.see };
  (m as any).loc = loc;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, loc, { uClay: U.clayTex, uSun: U.sunDir, uSunCol: U.sunCol, uRim: U.rimCol, uWaterY: U.waterY, uTime: U.time, uRain: U.rain, uLeaf: U.leaf, uBloom: U.bloom, uFrost: o.frost ? U.frost : { value: 0 } });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vOP; varying vec3 vON; varying vec3 vWP;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n vOP = position; vON = normal; { vec4 q = vec4(position,1.);\n#ifdef USE_INSTANCING\n q = instanceMatrix*q;\n#endif\n vWP = (modelMatrix*q).xyz; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vOP; varying vec3 vON; varying vec3 vWP;
uniform sampler2D uClay; uniform vec4 uSee; ${LEAFY}
uniform float uFade, uRain, uScale, uPrint, uWaterY, uTime;
// light bent by the surface, sliding over everything below it
float caustic(vec2 q){ vec2 p = mod(q*6.2832,6.2832)-250., i = p; float c = 1., t = uTime*.55+23.; for(int n=0;n<3;n++){ float a = t*(1.-(3.5/float(n+1))); i = p+vec2(cos(a-i.x)+sin(a+i.y),sin(a-i.y)+cos(a+i.x)); c += 1./length(vec2(p.x/(sin(i.x+a)/.005),p.y/(cos(i.y+a)/.005))); } c = 1.17-pow(c/3.,1.4); return pow(abs(c),8.); } uniform vec3 uBoil, uSun, uSunCol, uRim;
uniform mat3 normalMatrix;`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
if (uFade < .999 && fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))) > uFade) discard;
if (uSee.w > .01) { vec3 a = uSee.xyz-cameraPosition; float L = length(a); a /= L; vec3 b = vWP-cameraPosition; float al = dot(b,a); if (al < L-.8 && vWP.y > uSee.y-.5) { float d = length(b-a*al)/(1.7*uSee.w); if (fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))) > smoothstep(.62,1.,d)) discard; } }`)
      .replace('#include <roughnessmap_fragment>', `
float gloss = vColor.a; float bead = smoothstep(.82,.95,gloss);
float roughnessFactor = mix(.86,.20,max(gloss,uRain*.52*clamp(vWP.y+3.5,0.,1.)));`)
      .replace('#include <normal_fragment_maps>', `
{ vec3 p = (vOP+uBoil)*uScale; vec3 on = normalize(vON); vec3 w = pow(abs(on),vec3(5.)); w /= w.x+w.y+w.z;
  vec3 tx = texture2D(uClay,p.zy).xyz, ty = texture2D(uClay,p.xz+.37).xyz, tz = texture2D(uClay,p.xy+.71).xyz;
  vec2 nx=tx.xy*2.-1., ny=ty.xy*2.-1., nz=tz.xy*2.-1.;
  vec3 d = vec3(0.,nx.y,nx.x)*w.x + vec3(ny.x,0.,ny.y)*w.y + vec3(nz.x,nz.y,0.)*w.z;
  float hgt = tx.z*w.x+ty.z*w.y+tz.z*w.z;
${o.leaf ? `  { float gr=green(diffuseColor.rgb); vec3 b0=diffuseColor.rgb; diffuseColor.rgb=mix(b0,turned(b0),gr*${o.leaf === 1 ? '.92' : '.30'}); ${o.leaf === 1 ? 'float sat=max(max(b0.r,b0.g),b0.b)-min(min(b0.r,b0.g),b0.b); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.20,.11)*(.6+.8*b0.g),(1.-gr)*smoothstep(.12,.3,sat)*(1.-uBloom)*.85);' : ''} }` : ''}
${o.frost ? `  if(uFrost>.01){ vec3 wn=normalize(inverseTransformDirection(normal,viewMatrix)); float up=smoothstep(.62-uFrost*.28,.95-uFrost*.2,wn.y+(hgt-.5)*.5)*smoothstep(-.6,-1.2,vWP.z); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.86,.93),up*min(1.,uFrost*1.25)); }` : ''}
  float k = uPrint*(1.-bead)*mix(1.,.55,gloss);
  vec3 bn = normalize(on + d*.8*k);
  float fl = gl_FrontFacing ? 1. : -1.;
  normal = normalize(normal + (normalMatrix*(bn-on))*fl);
  diffuseColor.rgb *= mix(1., .9+.2*hgt, k);
}`)
      .replace('#include <opaque_fragment>', `
{ vec3 sunV = normalize((viewMatrix*vec4(uSun,0.)).xyz); float nl = dot(normal,sunV); float wrap = smoothstep(-.55,.15,nl)*(1.-smoothstep(.05,.6,nl));
  vec3 warm = pow(max(diffuseColor.rgb,vec3(1e-4)),vec3(.72))*vec3(1.,.50,.34);
  outgoingLight += warm*uSunCol*wrap*.115*(1.-bead);
  float fr = pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.); outgoingLight += uRim*fr*.16*(1.-bead)*(diffuseColor.rgb*.7+.3);
  float dp = clamp((uWaterY-vWP.y)*1.1,0.,1.);
  if (dp > .01) { vec3 up = normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz); float face = clamp(dot(normal,up)*1.2,0.,1.); float ca = min(caustic(vWP.xz*.17+vWP.y*.05),1.3); outgoingLight = mix(outgoingLight, outgoingLight*${o.clear ? 'vec3(.80,1.02,1.16)' : 'vec3(.40,1.03,1.68)'}, dp*${o.clear ? '.35' : '.78'}); outgoingLight += diffuseColor.rgb*(uSunCol*.75+vec3(.05,.12,.14))*ca*face*dp*${o.clear ? '1.3' : '1.5'};
 ${o.clear ? 'outgoingLight = mix(vec3(dot(outgoingLight,vec3(.3,.55,.15))), outgoingLight, 1.+.22*dp)*(1.+.12*dp); outgoingLight += uRim*fr*dp*.35;' : 'outgoingLight = mix(vec3(dot(outgoingLight,vec3(.3,.55,.15))), outgoingLight, 1.+.16*dp)*(1.+.24*dp);'} }
}
#include <opaque_fragment>`); if (!o.clear) litOver(s as any, 'ov*(diffuseColor.rgb*1.5+.10)');
  };
  m.customProgramCacheKey = () => 'clay13' + (o.clear ? 'c' : '') + (o.leaf ?? 0) + (o.frost ? 'f' : '');
  return m;
}

export function glowMaterial(hexFromVertex = true) {
  const m = new T.MeshBasicMaterial({ vertexColors: hexFromVertex, toneMapped: true });
  m.onBeforeCompile = (s) => {
    s.uniforms.uNight = U.night; s.uniforms.uSee = U.see;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <begin_vertex>', `#include <begin_vertex>
 { vec4 w = vec4(position, 1.);
#ifdef USE_INSTANCING
  w = instanceMatrix * w;
#endif
  vWP = (modelMatrix * w).xyz; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uNight; uniform vec4 uSee; varying vec3 vWP;')
      .replace('#include <color_fragment>', `#include <color_fragment>
 if (uSee.w > .01) { vec3 a = uSee.xyz-cameraPosition; float L = length(a); a /= L; vec3 b = vWP-cameraPosition; float al = dot(b,a); if (al < L-.8 && vWP.y > uSee.y-.5) { float d = length(b-a*al)/(1.7*uSee.w); if (fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))) > smoothstep(.62,1.,d)) discard; } }`)
      .replace('#include <opaque_fragment>', 'outgoingLight *= mix(.95, 2.1, uNight);\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => 'glow2';
  return m;
}

export function glassMaterial() {
  const m = new T.MeshStandardMaterial({ vertexColors: true, transparent: true, opacity: .38, roughness: .06, metalness: 0, depthWrite: false });
  m.onBeforeCompile = (s) => {
    s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `float fr = pow(1.-abs(dot(normal,normalize(vViewPosition))),2.); diffuseColor.a = mix(.20,.85,fr);\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'glass1';
  return m;
}

export const MAT: { clay: T.Material; still: T.Material; glow: T.Material; glass: T.Material; folk: T.Material; fade: T.Material; leaf: T.Material; ever: T.Material } = {} as any;
export function initMaterials() {
  MAT.clay = clayMaterial({ clear: true }); MAT.still = clayMaterial({ boil: false, frost: true }); MAT.leaf = clayMaterial({ boil: false, leaf: 1, frost: true }); MAT.ever = clayMaterial({ boil: false, leaf: 2, frost: true }); MAT.glow = glowMaterial(); MAT.glass = glassMaterial(); MAT.folk = clayMaterial({ see: false }); MAT.fade = clayMaterial({ see: false });
}
