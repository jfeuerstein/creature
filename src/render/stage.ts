// Renderer, film-set lighting that follows the visit from late morning to night, and the camera finish (soft focus, glow, vignette, grain).
import * as T from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { U } from './clay';

const C = (h: string) => new T.Color(h);
interface Key { t: number; sun: T.Color; si: number; dir: T.Vector3; sky: T.Color; gnd: T.Color; hi: number; env: number; bg: T.Color; bg2: T.Color; rim: T.Color; night: number; exp: number }
const K = (t: number, sun: string, si: number, dir: number[], sky: string, gnd: string, hi: number, env: number, bg: string, bg2: string, rim: string, night: number, exp: number): Key => ({ t, sun: C(sun), si, dir: new T.Vector3(...dir).normalize(), sky: C(sky), gnd: C(gnd), hi, env, bg: C(bg), bg2: C(bg2), rim: C(rim), night, exp });
const KEYS = [
  K(0, '#FFE3BE', 3.1, [-.62, .95, .42], '#CDE7EE', '#D9AE82', .95, .34, '#BFE0E0', '#F2E3C6', '#CFE6EA', 0, 1),
  K(.34, '#FFD39A', 3.2, [-.8, .72, .45], '#C6E0E8', '#DDA777', .85, .32, '#B9DBDD', '#F8DDB0', '#D9E3DC', 0, 1),
  K(.5, '#FFAE66', 3.3, [-.95, .46, .42], '#B9CBDD', '#D98F63', .75, .28, '#F0C49A', '#F6A978', '#FFD0A0', .15, 1),
  K(.66, '#F58A6A', 1.7, [-1, .36, .30], '#8FA3CF', '#8C5F70', .75, .22, '#8E86AE', '#E98F7C', '#D7A7C0', .65, 1.04),
  K(.82, '#86A0E6', .72, [-.5, .8, .5], '#4C68A6', '#2B3656', .52, .11, '#263A66', '#5E6298', '#8FB0E0', .95, 1.08),
  K(1, '#93B0F0', .68, [-.45, .85, .5], '#3A579A', '#1E2A48', .50, .10, '#142443', '#324A78', '#86A8DC', 1, 1.12),
];
/** what weather does to the light: sun, sky light, tint, how close the mist stands, how much color is left, how wet things are */
const WXM: Record<string, { si: number; hi: number; tint: string; near: number; far: number; sat: number; wet: number }> = {
  clear: { si: 1, hi: 1, tint: '#ffffff', near: 62, far: 160, sat: 1.04, wet: 0 }, cloud: { si: .7, hi: 1.2, tint: '#E3EBEF', near: 44, far: 130, sat: .97, wet: 0 }, wind: { si: .95, hi: 1.02, tint: '#EEF7F8', near: 54, far: 150, sat: 1.03, wet: 0 },
  rain: { si: .34, hi: 1.25, tint: '#A9BDC8', near: 25, far: 78, sat: .88, wet: 1 }, fog: { si: .30, hi: 1.45, tint: '#E2EAEA', near: 26.5, far: 46, sat: .84, wet: .35 }, storm: { si: .22, hi: 1.05, tint: '#7E929F', near: 22, far: 66, sat: .84, wet: 1 }, snow: { si: .62, hi: 1.3, tint: '#DCE8F2', near: 26, far: 80, sat: .95, wet: 0 } };

/** the light of each season, laid over the light of the hour: sun, sky, backdrop high and low, how strong, how low the sun stands, color left in things */
const YEAR = [
  { sun: C('#FFF1D8'), sky: C('#CFEFEA'), bg: C('#C2E8DC'), bg2: C('#F7EBCB'), k: .45, si: 1.02, low: 1, sat: 1.04 },
  { sun: C('#FFE6B4'), sky: C('#C2E9F6'), bg: C('#A9DDE6'), bg2: C('#FBEFC8'), k: .4, si: 1.08, low: 1.1, sat: 1.1 },
  { sun: C('#FFB873'), sky: C('#D9D3D6'), bg: C('#E9CDA4'), bg2: C('#F6CF9A'), k: .5, si: 1.0, low: .72, sat: 1.02 },
  { sun: C('#FFE3D6'), sky: C('#BFD6F2'), bg: C('#C9DBEA'), bg2: C('#F2DEDC'), k: .7, si: .9, low: .66, sat: .95 },
];
/** what the ground and the leaves are doing: grass, how much flowers, frost, and what lies about */
const GROW = [ // P1 P2 S1 S2 A1 A2 W1 W2
  { leaf: '#93AD55', leaf2: '#B4BC68', bloom: 1, frost: 0, speck: [.2, .12, 1.0, 0], a: '#FBF4E6', b: '#F4DE7A' },
  { leaf: '#83AC4E', leaf2: '#A4BC5A', bloom: 1, frost: 0, speck: [.28, .13, 1.0, 0], a: '#F7C9D2', b: '#FBF4E6' },
  { leaf: '#71974A', leaf2: '#93A850', bloom: 1, frost: 0, speck: [.15, .10, 1.0, 0], a: '#FBF6E8', b: '#F2D35A' },
  { leaf: '#A19A4A', leaf2: '#B7AC5C', bloom: .8, frost: 0, speck: [.12, .10, 1.0, 0], a: '#F2D35A', b: '#F6EBCF' },
  { leaf: '#A5984A', leaf2: '#7F9450', bloom: .6, frost: 0, speck: [.2, .2, 1.7, 1], a: '#E0B248', b: '#C98A34' },
  { leaf: '#B3853A', leaf2: '#8A8248', bloom: .4, frost: 0, speck: [.5, .24, 1.8, 1], a: '#C4562A', b: '#E0A238' },
  { leaf: '#93A07C', leaf2: '#8A8C66', bloom: .0, frost: .38, speck: [0, .1, 1, 0], a: '#ffffff', b: '#ffffff' },
  { leaf: '#9FAB96', leaf2: '#93947A', bloom: .0, frost: .6, speck: [0, .1, 1, 0], a: '#ffffff', b: '#ffffff' },
];
export class Stage {
  private yr = [0, 0, 1, 0, 0, 0, 0, 0];
  /** the year turns: called once a day with how much of each season there is, and how much snow is lying */
  year(mix: number[], snow = 0) {
    this.yr = mix; const c = new T.Color(), S = (f: (g: typeof GROW[0]) => number) => GROW.reduce((n, g, i) => n + f(g) * mix[i], 0), col = (o: T.Color, f: (g: typeof GROW[0]) => string) => { o.setRGB(0, 0, 0); GROW.forEach((g, i) => { c.set(f(g)); o.r += c.r * mix[i]; o.g += c.g * mix[i]; o.b += c.b * mix[i]; }); };
    col(U.leaf.value, (g) => g.leaf); col(U.leaf2.value, (g) => g.leaf2); U.bloom.value = S((g) => g.bloom); this.cold = Math.min(1, S((g) => g.frost) + snow); const top = mix.indexOf(Math.max(...mix)), g = GROW[top]; U.speck.value.set(g.speck[0] * Math.min(1, mix[top] * 1.3), g.speck[1], g.speck[2], g.speck[3]); U.speckA.value.set(g.a); U.speckB.value.set(g.b);
  }
  cold = 0;
  /** push the picture up when something covers the bottom of it: a share of the screen */
  lift = 0; liftT = 0;
  r: T.WebGLRenderer; cam = new T.PerspectiveCamera(30, .46, .5, 220); sun = new T.DirectionalLight(); hemi = new T.HemisphereLight(); env: T.Texture; bg = C('#BFE0E0'); bg2 = C('#F2E3C6'); near = 62; far = 160; sat = 1;
  W = 1; H = 1; dpr = 1; focus = .5; blur = 1; vign = 1; fade = 1; fadeCol = C('#1B2A33'); wx = 'clear'; stormFlash = 0;
  private rt!: T.WebGLRenderTarget; private a!: T.WebGLRenderTarget; private b!: T.WebGLRenderTarget; private q: T.Mesh; private qs = new T.Scene(); private qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private mBlur: T.ShaderMaterial; private mOut: T.ShaderMaterial; private shadowT = 0; frame = 0; ms = 16; private slow = 0; maxDpr = 2;
  constructor(canvas: HTMLCanvasElement) {
    this.r = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false }); const r = this.r; r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.shadowMap.autoUpdate = false; r.toneMapping = T.NeutralToneMapping; r.info.autoReset = false;
    this.env = new T.PMREMGenerator(r).fromScene(new RoomEnvironment(), .05).texture;
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -.0006; this.sun.shadow.normalBias = .05; this.sun.shadow.radius = 4;
    const vs = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }';
    this.mBlur = new T.ShaderMaterial({ vertexShader: vs, uniforms: { t: { value: null }, d: { value: new T.Vector2() } }, depthTest: false, depthWrite: false, toneMapped: false, fragmentShader: `varying vec2 v; uniform sampler2D t; uniform vec2 d; void main(){ vec3 c=texture2D(t,v).rgb*.196; c+=(texture2D(t,v+d*1.41).rgb+texture2D(t,v-d*1.41).rgb)*.296; c+=(texture2D(t,v+d*3.29).rgb+texture2D(t,v-d*3.29).rgb)*.094; c+=(texture2D(t,v+d*5.2).rgb+texture2D(t,v-d*5.2).rgb)*.012; gl_FragColor=vec4(min(c,vec3(8.)),1.); }` });
    this.mOut = new T.ShaderMaterial({ vertexShader: vs, uniforms: { t: { value: null }, b: { value: null }, f: { value: .5 }, k: { value: 1 }, vg: { value: 1 }, fd: { value: 1 }, fc: { value: this.fadeCol }, tm: { value: 0 }, fl: { value: 0 }, sa: { value: 1 } }, depthTest: false, depthWrite: false, fragmentShader: `varying vec2 v; uniform sampler2D t,b; uniform float f,k,vg,fd,tm,fl,sa; uniform vec3 fc;
float h(vec2 p){ return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5); }
void main(){ vec3 s=texture2D(t,v).rgb, u=texture2D(b,v).rgb; float m=smoothstep(.20,.52,abs(v.y-f))*k; vec3 c=mix(s,u,m); c+=max(u-vec3(.92),0.)*.42; vec2 q=v-.5; c*=1.-dot(q,q)*.62*vg; c*=1.+fl; c=max(mix(vec3(dot(c,vec3(.27,.62,.11))),c,sa),0.); gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
gl_FragColor.rgb+=(h(v*913.+tm)-.5)*.018; gl_FragColor.rgb=mix(fc,gl_FragColor.rgb,fd); }` });
    this.q = new T.Mesh(new T.PlaneGeometry(2, 2), this.mOut); this.q.frustumCulled = false; this.qs.add(this.q); this.resize();
  }
  resize() {
    this.W = innerWidth; this.H = innerHeight; this.dpr = Math.min(devicePixelRatio || 1, this.maxDpr); this.r.setPixelRatio(this.dpr); this.r.setSize(this.W, this.H); const w = Math.round(this.W * this.dpr), h = Math.round(this.H * this.dpr);
    this.rt?.dispose(); this.a?.dispose(); this.b?.dispose(); this.rt = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, samples: 4 }); const o = { type: T.HalfFloatType, depthBuffer: false }; const s = 4 / this.dpr * 2; this.a = new T.WebGLRenderTarget(Math.round(w * 2 / s / 2), Math.round(h * 2 / s / 2), o); this.b = this.a.clone(); this.cam.aspect = this.W / this.H; this.cam.updateProjectionMatrix();
  }
  /** L: 0 morning to 1 night */
  light(L: number, center: T.Vector3, span = 17) {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1].t < L) i++; const a = KEYS[i], b = KEYS[i + 1], t = Math.min(1, Math.max(0, (L - a.t) / (b.t - a.t))); const w = WXM[this.wx] ?? WXM.clear, m = (x: number, y: number) => x + (y - x) * t; const tint = C(w.tint);
    this.sun.color.lerpColors(a.sun, b.sun, t).lerp(tint, (1 - w.si) * .6); this.sun.intensity = m(a.si, b.si) * w.si; const d = U.sunDir.value.lerpVectors(a.dir, b.dir, t).normalize(); this.sun.position.copy(center).addScaledVector(d, 46); this.sun.target.position.copy(center); this.sun.target.updateMatrixWorld();
    const c = this.sun.shadow.camera; if (c.right !== span) { c.left = c.bottom = -span; c.right = c.top = span; c.near = 1; c.far = 110; c.updateProjectionMatrix(); }
    this.hemi.color.lerpColors(a.sky, b.sky, t).multiply(tint); this.hemi.groundColor.lerpColors(a.gnd, b.gnd, t).lerp(tint, (1 - w.si) * .45 * (1 - m(a.night, b.night))); this.hemi.intensity = m(a.hi, b.hi) * w.hi; this.bg.lerpColors(a.bg, b.bg, t).multiply(tint); this.bg2.lerpColors(a.bg2, b.bg2, t).multiply(tint); U.rimCol.value.lerpColors(a.rim, b.rim, t); U.sunCol.value.copy(this.sun.color).multiplyScalar(w.si * m(a.si, b.si) / 3); U.night.value = m(a.night, b.night); this.r.toneMappingExposure = m(a.exp, b.exp); this.near = w.near; this.far = w.far; this.sat = w.sat; U.rain.value = w.wet; const day = 1 - m(a.night, b.night); for (let j = 0; j < 4; j++) { const q = this.yr[j], y = YEAR[j], z = q * y.k * day; if (q < .01) continue; this.sun.color.lerp(y.sun, z); this.hemi.color.lerp(y.sky, z); this.bg.lerp(y.bg, z); this.bg2.lerp(y.bg2, z * .8); this.sun.intensity *= 1 + (y.si - 1) * q; d.y *= 1 + (y.low - 1) * q * day; this.sat *= 1 + (y.sat - 1) * q; } d.normalize(); this.sun.position.copy(center).addScaledVector(d, 46);
    return m(a.env, b.env);
  }
  addLights(s: T.Scene) { s.add(this.sun, this.sun.target, this.hemi); s.environment = this.env; }
  render(s: T.Scene, dt: number) {
    this.lift += (this.liftT - this.lift) * (1 - Math.exp(-dt * 7)); if (this.lift > .002) this.cam.setViewOffset(this.W, this.H, 0, this.lift * this.H, this.W, this.H); else if (this.cam.view?.enabled) this.cam.clearViewOffset();
    const r = this.r; r.info.reset(); this.shadowT += dt; if (this.shadowT > .08 || this.frame < 5) { r.shadowMap.needsUpdate = true; this.shadowT = 0; } this.frame++;
    r.setRenderTarget(this.rt); r.setClearColor(this.bg, 1); r.clear(); r.render(s, this.cam); this.q.material = this.mBlur; const u = this.mBlur.uniforms; let src: T.Texture = this.rt.texture; const px = 1 / this.a.width, py = 1 / this.a.height;
    for (let i = 0; i < 2; i++) { u.t.value = src; u.d.value.set(px * (1 + i), 0); r.setRenderTarget(this.b); r.render(this.qs, this.qc); u.t.value = this.b.texture; u.d.value.set(0, py * (1 + i)); r.setRenderTarget(this.a); r.render(this.qs, this.qc); src = this.a.texture; }
    this.q.material = this.mOut; const o = this.mOut.uniforms; o.t.value = this.rt.texture; o.b.value = this.a.texture; o.f.value = this.focus; o.k.value = this.blur; o.vg.value = this.vign; o.fd.value = this.fade; o.tm.value = Math.floor(performance.now() / 83) % 97; o.fl.value = this.stormFlash; o.sa.value = this.sat; r.setRenderTarget(null); r.render(this.qs, this.qc);
  }
  /** drop resolution when the phone is struggling */
  pace(ms: number) { this.ms += (ms - this.ms) * .05; if (this.ms > 21) this.slow += ms; else this.slow = Math.max(0, this.slow - ms * 2); if (this.slow > 3500 && this.maxDpr > 1.1) { this.maxDpr -= .35; this.slow = 0; this.ms = 16; this.resize(); } }
}
