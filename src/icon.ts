// The app icon, photographed from the game's own models. Open icon.html on the dev server; tools/icons.sh saves the PNGs.
import * as T from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { loadTextures, initMaterials, U } from './render/clay';
import { loadPack, Actor } from './render/models';
const W = innerWidth, r = new T.WebGLRenderer({ canvas: document.getElementById('c') as HTMLCanvasElement, antialias: true, preserveDrawingBuffer: true });
r.setSize(W, W); r.setPixelRatio(devicePixelRatio); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.toneMapping = T.NeutralToneMapping; r.toneMappingExposure = 1.04;
loadTextures(); initMaterials(); await loadPack('player'); await loadPack('c1'); await loadPack('shore');
const s = new T.Scene(); s.background = new T.Color('#2b8f8a'); s.environment = new T.PMREMGenerator(r).fromScene(new RoomEnvironment(), .04).texture; s.environmentIntensity = .34;
const sun = new T.DirectionalLight('#ffd9b0', 3.1); sun.position.set(-4, 7, 6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 5; sun.shadow.normalBias = .02; const c = sun.shadow.camera; c.left = c.bottom = -5; c.right = c.top = 5; s.add(sun, sun.target, new T.HemisphereLight('#bfe8ea', '#d79a68', .9)); U.sunDir.value.set(-4, 7, 6).normalize();
const back = new T.Mesh(new T.CircleGeometry(30, 48), new T.MeshStandardMaterial({ color: '#F0B84A', roughness: .95 })); back.position.z = -4; s.add(back);
const k = new Actor('keeper'); k.show('eyes', 'open'); k.show('mouth', 'smile'); k.show('held', 'none'); k.scale.setScalar(1.5); k.rotation.y = -.14; s.add(k);
const crab = new Actor('shoreCrab'); crab.scale.setScalar(.86); const b = new T.Box3().setFromObject(k); crab.position.set(.05, b.max.y - .36, .1); crab.rotation.set(.18, .12, -.05); s.add(crab);
const cam = new T.PerspectiveCamera(20, 1, .1, 60); const cy = b.max.y - .74; cam.position.set(.04, cy + .55, 7.9); cam.lookAt(0, cy, 0); r.render(s, cam); r.render(s, cam); document.title = 'ready';
