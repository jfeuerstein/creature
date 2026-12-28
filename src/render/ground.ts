// Ground, sea and pools: shaders that share the height map, so foam and wet sand sit exactly on the tide line.
import * as T from 'three';
import map from '../content/map.json'; import hm from '../content/heights.json';
import { LEAFY, U, litOver } from './clay';
const raw = Uint8Array.from(atob(hm.h), (c) => c.charCodeAt(0)); const H = new Int16Array(raw.buffer); const { nx, nz } = hm; const { x0, z0, x1, z1, step } = map;
export function height(x: number, z: number) { const fx = Math.min(nx - 1.001, Math.max(0, (x - x0) / step)), fz = Math.min(nz - 1.001, Math.max(0, (z - z0) / step)); const i = fx | 0, j = fz | 0, u = fx - i, v = fz - j; const a = H[j * nx + i], b = H[j * nx + i + 1], c = H[(j + 1) * nx + i], d = H[(j + 1) * nx + i + 1]; return ((a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v) / 500; }
let tex: T.DataTexture;
function heightTex() { if (!tex) { const f = new Float32Array(H.length); for (let i = 0; i < f.length; i++) f[i] = H[i] / 500; const hf = new Uint16Array(f.length); for (let i = 0; i < f.length; i++) hf[i] = T.DataUtils.toHalfFloat(f[i]); tex = new T.DataTexture(hf, nx, nz, T.RedFormat, T.HalfFloatType); tex.minFilter = tex.magFilter = T.LinearFilter; tex.needsUpdate = true; } return tex; }
export const G = { wet: { value: -3 }, sand: { value: null as T.Texture | null }, foamT: { value: 0 }, storm: { value: 0 }, snow: { value: 0 } };

export function groundMaterial() {
  const m = new T.MeshStandardMaterial({ vertexColors: true, roughness: .9 });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uClay: U.clayTex, uSand: G.sand, uWaterY: U.waterY, uWet: G.wet, uSun: U.sunDir, uSunCol: U.sunCol, uTime: G.foamT, uSnow: G.snow, uRain: U.rain, uLeaf: U.leaf, uLeaf2: U.leaf2, uBloom: U.bloom, uFrost: U.frost, uSpeck: U.speck, uSpA: U.speckA, uSpB: U.speckB });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vWP=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vWP; uniform sampler2D uClay,uSand; uniform float uWaterY,uWet,uTime,uSnow, uRain; uniform vec3 uSun,uSunCol,uSpA,uSpB,uLeaf2; uniform vec4 uSpeck; uniform mat3 normalMatrix;
${LEAFY}
float h21(vec2 p){ p=fract(p*vec2(123.34,345.45)); p+=dot(p,p+34.345); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1.,0.)),f.x),mix(h21(i+vec2(0.,1.)),h21(i+vec2(1.,1.)),f.x),f.y); }
float drift(vec2 p){ p+=.5*vec2(vn(p*.6+7.),vn(p*.6+19.)); return vn(p*.36)*.6+vn(p*.95+4.)*.3+vn(p*2.3+9.)*.1; }`)
      .replace('#include <roughnessmap_fragment>', `float beach=smoothstep(-.8,.4,vWP.z); float wet=beach*(1.-smoothstep(uWaterY+.05,uWaterY+1.25,vWP.y))*.85+beach*.12; wet=max(wet,uRain*mix(.45,.72,beach)); float roughnessFactor=mix(.92,.30,wet);`)
      .replace('#include <normal_fragment_maps>', `
{ vec3 on=normalize(vec3(vWP.x,0.,0.)); vec3 gn=inverseTransformDirection(normal,viewMatrix); float flatn=smoothstep(.86,.97,gn.y);
  vec3 s1=texture2D(uSand,vWP.xz*vec2(.085,.12)).xyz, s2=texture2D(uSand,vWP.zx*.31+.3).xyz, c1=texture2D(uClay,vWP.xz*.23).xyz;
  float sat=max(diffuseColor.r-diffuseColor.b,0.); float isSand=beach*flatn*smoothstep(.10,.24,sat);
  vec2 d=(c1.xy*2.-1.)*.55 + isSand*((s1.xy*2.-1.)*1.05+(s2.xy*2.-1.)*.16); vec3 bn=normalize(gn+vec3(d.x,0.,d.y)*mix(1.,.55,wet));
  normal=normalize((viewMatrix*vec4(bn,0.)).xyz); float hh=mix(c1.z,s1.z,isSand); diffuseColor.rgb*=.84+.30*hh; diffuseColor.rgb*=mix(1.,.70,wet*.9);
  float land=smoothstep(-.7,-1.3,vWP.z); if(land>.01){ vec3 b0=diffuseColor.rgb; float gr=green(b0)*land; vec3 tn=turned(b0); tn*=mix(vec3(1.),uLeaf2/max(uLeaf,vec3(.02)),smoothstep(.40,.62,texture2D(uClay,vWP.xz*.019+.13).z*.7+texture2D(uClay,vWP.xz*.09+.4).z*.3)); diffuseColor.rgb=mix(b0,tn*(.86+.28*texture2D(uClay,vWP.xz*.047+.2).z*1.1),gr*.92);
   if(uSpeck.x>.001){ for(int k=0;k<2;k++){ float fk=float(k); vec2 g=vWP.xz*(1.35+fk*.55)+fk*3.7, id=floor(g); float h1=h21(id+fk*17.), patchy=smoothstep(.36,.66,texture2D(uClay,vWP.xz*.035+fk*.3).z); if(h1<uSpeck.x*(.35+1.1*patchy)){ vec2 o=fract(g)-.5-(vec2(h21(id+3.1),h21(id+7.7))-.5)*.5; float an=h1*77.; o=mat2(cos(an),-sin(an),sin(an),cos(an))*o; float d=length(o*vec2(1.,uSpeck.z)); float m=smoothstep(uSpeck.y,uSpeck.y*.72,d)*mix(gr,land,uSpeck.w); diffuseColor.rgb=mix(diffuseColor.rgb,mix(uSpA,uSpB,h21(id+1.3))*(.8+.4*smoothstep(uSpeck.y,0.,d)),m); } } }
   if(uFrost>.01){ // snow is one more slab of clay, pressed on: it keeps to the grass, the paths are trodden bare, and its edge is thick
    vec2 q=vWP.xz; float f=drift(q), th=mix(1.02,.44,uFrost), s=f*.62+gr*.42, e=s-th; float cover=smoothstep(-.012,.012,e)*land, inn=smoothstep(.0,.085,e), lip=1.-smoothstep(.0,.05,abs(e-.022));
    vec2 gd=vec2(drift(q+vec2(.1,0.))-f,drift(q+vec2(0.,.1))-f)*10.; vec3 sn=normalize(vec3(-gd.x*(lip*2.6+.35),1.,-gd.y*(lip*2.6+.35))); normal=normalize(mix(normal,(viewMatrix*vec4(sn,0.)).xyz,cover*.9));
    vec3 white=mix(vec3(.62,.72,.86),vec3(.90,.93,.97),inn)*(.95+.07*vn(q*1.7)); diffuseColor.rgb*=1.-.34*land*(1.-cover)*smoothstep(-.06,0.,e); diffuseColor.rgb=mix(diffuseColor.rgb,white,cover); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.86,.93),.12*uFrost*land*(1.-cover)); wet*=1.-cover; } }
  if(uSnow>.01&&beach>.01){ float e=drift(vWP.xz*1.2)-.50; float c=smoothstep(-.015,.015,e)*smoothstep(.5,.8,gn.y)*beach*uSnow*smoothstep(uWaterY+1.1,uWaterY+1.5,vWP.y); diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.62,.72,.86),vec3(.90,.93,.97),smoothstep(0.,.08,e)),c*.95); } }`)
      .replace('#include <opaque_fragment>', `
{ vec3 sunV=normalize((viewMatrix*vec4(uSun,0.)).xyz); float nl=dot(normal,sunV); float wr=smoothstep(-.5,.15,nl)*(1.-smoothstep(.05,.6,nl)); outgoingLight+=pow(max(diffuseColor.rgb,vec3(1e-4)),vec3(.72))*vec3(1.,.5,.34)*uSunCol*wr*.09;
  float dp=clamp((uWaterY-vWP.y)*.9,0.,1.); if(dp>0.){ vec2 q=vWP.xz*.42; float t=uTime*.35; float c=abs(texture2D(uClay,q*.55+vec2(t*.05,t*.03)).z-texture2D(uClay,q*.5-vec2(t*.04,-t*.05)).z); float ca=smoothstep(.10,.0,c)*(1.-dp)*.5; outgoingLight=mix(outgoingLight,outgoingLight*vec3(.34,.90,1.12),dp*.85)+ca*uSunCol*.35*dp*4.*(1.-dp); } }
#include <opaque_fragment>`);
    litOver(s as any, 'ov*(diffuseColor.rgb*1.7+.10)');
  };
  m.customProgramCacheKey = () => 'ground7'; return m;
}

/** The sea: poured resin with a foam lip that moves in steps, like replacement pieces. */
/** what the sea sees: the same ground with the rock pools filled level, or it would draw surf inside them */
function seaTex(pools: { x: number; z: number }[]) {
  const f = new Float32Array(H.length); for (let i = 0; i < f.length; i++) f[i] = H[i] / 500;
  for (const p of pools) { let rim = 0; for (let k = 0; k < 16; k++) rim += height(p.x + Math.cos(k * .3927) * 2.5, p.z + Math.sin(k * .3927) * 2.5) / 16; for (let j = Math.max(0, Math.floor((p.z - 2.5 - z0) / step)); j <= Math.min(nz - 1, (p.z + 2.5 - z0) / step); j++) for (let i = Math.max(0, Math.floor((p.x - 2.5 - x0) / step)); i <= Math.min(nx - 1, (p.x + 2.5 - x0) / step); i++) { const d = Math.hypot(x0 + i * step - p.x, z0 + j * step - p.z), k = j * nx + i; if (d < 2.5) f[k] = Math.max(f[k], rim - Math.max(0, d - 2.1) * .2); } }
  const hf = new Uint16Array(f.length); for (let i = 0; i < f.length; i++) hf[i] = T.DataUtils.toHalfFloat(f[i]); const t = new T.DataTexture(hf, nx, nz, T.RedFormat, T.HalfFloatType); t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true; return t;
}
export function seaMesh(pools: { x: number; z: number }[] = []) {
  const g = new T.PlaneGeometry(76, 130, 76, 130).rotateX(-Math.PI / 2);
  const m = new T.MeshPhysicalMaterial({ color: '#ffffff', roughness: .13, transparent: true, depthWrite: false, clearcoat: 0, polygonOffset: true, polygonOffsetFactor: 0, polygonOffsetUnits: -1400 }); // the edge is drawn from the height map, a little in front of the coarser sand, so it never breaks into facets
  const u = { uH: { value: pools.length ? seaTex(pools) : heightTex() }, uBox: { value: new T.Vector4(x0, z0, x1 - x0, z1 - z0) }, uT: G.foamT, uClay: U.clayTex, uStorm: G.storm, uNight: U.night, uSunCol: U.sunCol };
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; uniform float uT,uStorm;').replace('#include <begin_vertex>', `#include <begin_vertex>
 { vec3 w=(modelMatrix*vec4(position,1.)).xyz; float a=(.045+.10*uStorm); transformed.y+=a*sin(w.z*.55+uT*1.5+sin(w.x*.22)*1.6)+a*.6*sin(w.x*.6-w.z*.3+uT*1.1); vWP=vec3(w.x,w.y+transformed.y-position.y,w.z); }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vWP; uniform sampler2D uH,uClay; uniform vec4 uBox; uniform float uT,uStorm,uNight; uniform vec3 uSunCol; float foamA=0., dep=0.;
float bed0(vec2 p){ vec2 q=(p-uBox.xy)/uBox.zw; return texture2D(uH,clamp(q,.002,.998)).r; }
float bed(vec2 p){ return (bed0(p+vec2(.42,.2))+bed0(p+vec2(-.2,.42))+bed0(p+vec2(-.42,-.2))+bed0(p+vec2(.2,-.42))+bed0(p))*.2; }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
 dep=vWP.y-bed(vWP.xz); if(abs(vWP.x)>21.) dep=max(dep,.6); if(dep<-.12) discard; float st=floor(uT*7.)/7.;
 float n=texture2D(uClay,vWP.xz*.16+vec2(st*.02,-st*.015)).z, n2=texture2D(uClay,vWP.xz*.37-vec2(st*.03,st*.02)).z;
 vec2 P=vWP.xz; float slope=length(vec2(bed0(P+vec2(.7,0.))-bed0(P-vec2(.7,0.)),bed0(P+vec2(0.,.7))-bed0(P-vec2(0.,.7))))/1.4, sl=clamp(slope,.035,1.2);
 float s1=textureLod(uClay,P*.07+vec2(st*.006,-st*.004),4.5).z, s2=textureLod(uClay,P*.21-vec2(st*.01,0.),4.5).z; float lob=abs(sin(P.x*1.05+s1*9.+st*.12)), lob2=abs(sin(P.x*1.9-P.y*.7+s2*7.-st*.2)); 
 dep+=((s1-.5)*1.5+(lob-.6)*.44+(lob2-.6)*.16)*min(sl,.3); float far=max(dep,0.)/sl; float edge=smoothstep(-.004,.05,dep/sl); float lee=smoothstep(-.20,0.,dep/sl); if(lee<.01) discard;
 vec3 sh=mix(vec3(.36,.78,.74),vec3(.10,.24,.34),uNight), mdl=mix(vec3(.075,.42,.46),vec3(.03,.10,.19),uNight), dp=mix(vec3(.018,.20,.28),vec3(.012,.045,.10),uNight);
 vec3 col=mix(sh,mdl,smoothstep(.05,1.1,dep)); col=mix(col,dp,smoothstep(1.,4.2,dep)); 
 float wob=sin(P.x*1.3+st*.8)*.10+sin(P.x*2.9-P.y*1.7-st*.6)*.06; float wide=.40+wob*.6+.30*lob2; float lip=smoothstep(wide+.05,wide-.03,far); float roll=sin(3.1416*clamp(far/(wide+.04),0.,1.)); float ring=smoothstep(.16,.07,abs(far-1.25-.35*sin(st*.9)-wob*2.-.3*n))*smoothstep(.42,.50,n2)*.62; ring=max(ring,smoothstep(.15,.06,abs(far-2.5-.4*sin(st*.8+2.)-wob*3.))*smoothstep(.48,.56,n2)*.38);
 float cw=sin(vWP.z*.95+sin(vWP.x*.31+st*.5)*1.5+sin(vWP.x*.83-st*.3)*.5-st*1.3)*.5+.5; float n3=texture2D(uClay,vWP.xz*vec2(.10,.34)+vec2(st*.015,-st*.03)).z; float crest=smoothstep(.955,.988,cw-(n-.5)*.05)*smoothstep(.46,.60,n3+uStorm*.08)*smoothstep(.1,.5,uStorm)*smoothstep(.7,2.,dep)*.6; foamA=clamp(max(max(lip,ring),crest),0.,1.); col=mix(col,mix(vec3(.97,.955,.905),vec3(.30,.40,.54),uNight)*(1.-lip*.26*(1.-roll)),foamA);
 diffuseColor.rgb=col; diffuseColor.a=mix(mix(.38,.93,smoothstep(.02,1.3,dep)),.98,foamA)*edge; if(edge<1.){ float sh2=lee*.34*(1.-edge); diffuseColor.rgb=mix(vec3(.16,.10,.07),diffuseColor.rgb,edge/(edge+sh2+1e-4)); diffuseColor.a=max(diffuseColor.a,sh2); }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(mix(.16,.34,uNight),.85,foamA);')
      .replace('#include <normal_fragment_maps>', `{ vec2 a=texture2D(uClay,vWP.xz*.11+vec2(uT*.012,uT*.02)).xy*2.-1., b=texture2D(uClay,vWP.zx*.19-vec2(uT*.018,uT*.01)).xy*2.-1.; vec3 bn=normalize(vec3((a.x+b.y)*(.55+uStorm*.5),1.,(a.y+b.x)*(.55+uStorm*.5))+vec3(0.,foamA*1.2,0.)); normal=normalize((viewMatrix*vec4(bn,0.)).xyz); }`);
    litOver(s as any, 'ov*.42');
  };
  m.customProgramCacheKey = () => 'sea8'; const o = new T.Mesh(g, m); o.renderOrder = 3; o.receiveShadow = false; o.position.z = 24; o.frustumCulled = false; return o;
}

/** still water in a rock pool */
export function poolMaterial(depth = 1) {
  const m = new T.MeshStandardMaterial({ color: '#4FB3AC', roughness: .07, transparent: true, opacity: .55, depthWrite: false });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uT: G.foamT, uClay: U.clayTex, uNight: U.night });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; varying vec2 vU;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vWP=(modelMatrix*vec4(position,1.)).xyz; vU=uv;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; varying vec2 vU; uniform sampler2D uClay; uniform float uT,uNight;')
      .replace('#include <color_fragment>', `#include <color_fragment>
 float d=length(vU-.5)*2.; diffuseColor.rgb=mix(mix(vec3(.05,.34,.38),vec3(.30,.70,.66),smoothstep(.2,1.,d)),vec3(.03,.09,.17),uNight*.8); diffuseColor.a=mix(.74,.5,smoothstep(.3,1.,d)); float an=atan(vU.y-.5,vU.x-.5); float ed=d+.022*sin(an*3.+vWP.x+uT*.25)+.014*sin(an*7.-uT*.2+vWP.z); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.90,.80),smoothstep(.80,.885,ed)*(1.-smoothstep(.885,.92,ed))*.55*(1.-uNight*.7)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.22,.13),smoothstep(.90,.93,ed)); diffuseColor.a*=1.-smoothstep(.90,1.,ed)*.98; if(ed>.93) diffuseColor.a*=.55;`)
      .replace('#include <normal_fragment_maps>', `{ vec2 a=texture2D(uClay,vWP.xz*.2+vec2(uT*.01,uT*.016)).xy*2.-1.; vec3 bn=normalize(vec3(a.x*.30,1.,a.y*.30)); normal=normalize((viewMatrix*vec4(bn,0.)).xyz); }`);
  };
  m.customProgramCacheKey = () => 'pool4'; return m;
}
