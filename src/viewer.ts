// Turnaround sheet for checking models: viewer.html?pack=player&a=keeper  (or &all=1 for a contact sheet)
import * as T from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { loadTextures, initMaterials, U } from './render/clay';
import { loadPack, packAssets, Actor } from './render/models';
const q = new URLSearchParams(location.search); const W = innerWidth, H = innerHeight;
const r = new T.WebGLRenderer({ canvas: document.getElementById('c') as HTMLCanvasElement, antialias: true, preserveDrawingBuffer: true });
r.setSize(W, H); r.setPixelRatio(+(q.get('dpr') ?? 1)); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.toneMapping = T.NeutralToneMapping; r.toneMappingExposure = 1;
loadTextures(); initMaterials(); await loadPack(q.get('pack')!);
const night = q.get('night') === '1'; U.night.value = night ? 1 : 0;
const s = new T.Scene(); s.background = new T.Color(night ? '#22343f' : '#a9c3be');
s.environment = new T.PMREMGenerator(r).fromScene(new RoomEnvironment(), .04).texture; s.environmentIntensity = night ? .12 : .34;
const sun = new T.DirectionalLight('#ffd9b0', night ? .5 : 3.0); s.add(sun, sun.target); s.add(new T.HemisphereLight('#bfe0ea', '#c79a78', night ? .25 : .75)); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 5; sun.shadow.bias = -.0004; sun.shadow.normalBias = .02;
const names = q.get('a') ? q.get('a')!.split(',') : packAssets(q.get('pack')!);
const show = (q.get('show') ?? '').split(',').filter(Boolean);
const mk = (n: string) => { const a = new Actor(n); for (const x of show) { const [f, v] = x.split('_'); a.show(f, v); } return a; };
const sheet = names.length > 1; const acts: T.Object3D[] = [];
const ground = new T.Mesh(new T.PlaneGeometry(400, 400).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ color: '#cbb18c', roughness: .95 })); ground.receiveShadow = true; s.add(ground);
const cam = new T.PerspectiveCamera(24, W / H, .1, 500);
function size(o: T.Object3D) { const b = new T.Box3(); o.updateMatrixWorld(true); o.traverse((n) => { if ((n as T.Mesh).isMesh && n.visible) { let v = true; n.traverseAncestors((p) => { if (!p.visible) v = false; }); if (v) b.expandByObject(n); } }); return b; }
const angs = sheet ? [.35] : q.get("ang") ? q.get("ang")!.split(",").map(Number) : [0, .7, Math.PI / 2, Math.PI];
const list = sheet ? names.map((n) => [n, .35] as const) : angs.map((a) => [names[0], a] as const);
const cols = +(q.get('cols') ?? (sheet ? Math.ceil(Math.sqrt(list.length * W / H)) : (W > H * 1.6 ? 4 : 2))); const rows = Math.ceil(list.length / cols);
r.setScissorTest(true); r.shadowMap.autoUpdate = true; const cw = W / cols, ch = H / rows; cam.aspect = cw / ch; cam.updateProjectionMatrix();
const lab = document.createElement('div'); document.body.append(lab);
list.forEach(([n, ang], i) => {
  const a = mk(n); a.rotation.y = ang; s.add(a); const b = size(a); const c = b.getCenter(new T.Vector3()), d = b.getSize(new T.Vector3()).length() * .5;
  const pitch = +(q.get('pitch') ?? .42), dist = d / Math.sin(cam.fov * Math.PI / 360 * Math.min(1, cam.aspect)) * 1.02 / +(q.get('zoom') ?? 1); cam.position.set(c.x, c.y + Math.sin(pitch) * dist, c.z + Math.cos(pitch) * dist); cam.lookAt(c); cam.near = dist * .05; cam.far = dist * 6; cam.updateProjectionMatrix();
  ground.position.y = Math.min(b.min.y, 0) - .001; sun.position.set(c.x - d * 3, c.y + d * 4, c.z + d * 3); sun.target.position.copy(c); const sc = sun.shadow.camera; sc.left = sc.bottom = -d * 1.5; sc.right = sc.top = d * 1.5; sc.far = d * 12; sc.updateProjectionMatrix(); U.sunDir.value.set(-3, 4, 3).normalize();
  const x = (i % cols) * cw, y = H - (Math.floor(i / cols) + 1) * ch; r.setViewport(x, y, cw, ch); r.setScissor(x, y, cw, ch); r.render(s, cam); s.remove(a);
  if (sheet) { const e = document.createElement('div'); e.textContent = n; e.style.cssText = `position:absolute;left:${x + 4}px;top:${Math.floor(i / cols) * ch + 3}px;font:600 11px sans-serif;color:#fff;text-shadow:0 1px 2px #000`; document.body.append(e); }
});
document.title = 'ready';
