// Loads model packs and hands out actors with named parts.
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { MAT } from './clay';

const packs = new Map<string, Promise<void>>();
const assets = new Map<string, T.Object3D>();
export const assetNames = () => [...assets.keys()];

/** sculpted a second time: the new one answers to the old name, whichever pack arrives first */
const AGAIN: Record<string, string> = { brownShrimpB: 'brownShrimp', glassPrawnB: 'glassPrawn' }, redone = new Set<string>();
export function loadPack(file: string, base = './models/') {
  if (!packs.has(file)) packs.set(file, (async () => {
    const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder);
    const g = await l.loadAsync(base + file + '.glb');
    for (const c of [...g.scene.children]) { prepare(c); (c as any).pack = file; const old = AGAIN[c.name]; if (old) { assets.set(old, c); redone.add(old); } else if (!redone.has(c.name)) assets.set(c.name, c); }
  })());
  return packs.get(file)!;
}
export const packAssets = (file: string) => [...assets.values()].filter((a) => (a as any).pack === file).map((a) => a.name);

/** Packing stores each mesh in its own 0..1 box. Put real sizes back, so thumbprints are the same size on every part. */
function unpack(m: T.Mesh) {
  m.updateMatrix(); const g = m.geometry; if (!g.userData.real) { const p = g.attributes.position, f = new Float32Array(p.count * 3), v = new T.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p as T.BufferAttribute, i).applyMatrix4(m.matrix); v.toArray(f, i * 3); } g.setAttribute('position', new T.BufferAttribute(f, 3)); g.userData.real = true; g.computeBoundingSphere(); g.computeBoundingBox(); }
  m.position.set(0, 0, 0); m.quaternion.identity(); m.scale.set(1, 1, 1); m.updateMatrix();
}

/** what grows: turns with the year. The second list keeps its leaves */
const LEAF = new Set(['grassA', 'grassB', 'thrift', 'bushB', 'flowerBox', 'gardenBed', 'flowerPot', 'hillA', 'hillB', 'hillC', 'roseArch', 'vegPatch']), EVER = new Set(['pineA', 'pineB', 'gorse', 'bushA']);
const solid = (n: string, still: boolean) => LEAF.has(n) ? MAT.leaf : EVER.has(n) ? MAT.ever : still ? MAT.still : MAT.clay;
function prepare(o: T.Object3D) {
  o.traverse((n) => {
    const m = n as T.Mesh; if (!m.isMesh) return; unpack(m);
    const k = (m.material as T.Material).name.split('.')[0]; m.userData.kind = k;
    m.material = k === 'glow' ? MAT.glow : k === 'glass' ? MAT.glass : solid(o.name, false);
    m.castShadow = k === 'clay'; m.receiveShadow = k === 'clay';
    if (k === 'glass') m.renderOrder = 5;
  });
}

/** A placed model. part('head') is a node you can turn; show('mouth','o') swaps a replacement piece. */
export class Actor extends T.Group {
  parts = new Map<string, T.Object3D>(); fam = new Map<string, Map<string, T.Object3D>>(); rest = new Map<string, { p: T.Vector3; q: T.Quaternion }>();
  constructor(public asset: string, still = false) {
    super(); this.name = asset;
    const src = assets.get(asset); if (!src) throw new Error('no model called ' + asset);
    const c = src.clone(true); c.position.set(0, 0, 0); this.add(c);
    c.traverse((n) => {
      if (still && (n as T.Mesh).isMesh && n.userData.kind === 'clay') (n as T.Mesh).material = solid(asset, true);
      const m = /^[^.]+\.?([A-Za-z0-9]+(?:_[A-Za-z0-9]+)?)$/.exec(n.name); if (!m || (n as T.Mesh).isMesh) return;
      const raw = (n.userData.name as string) ?? n.name; const p = raw.includes('.') ? raw.split('.')[1] : raw.slice(asset.length); if (!p) return;
      this.parts.set(p, n); this.rest.set(p, { p: n.position.clone(), q: n.quaternion.clone() });
      if (p.includes('_')) { const [f, v] = p.split('_'); if (!this.fam.has(f)) this.fam.set(f, new Map()); this.fam.get(f)!.set(v, n); n.visible = this.fam.get(f)!.size === 1 && f !== 'held'; }
    });
  }
  /** people are never cut open to see past them */
  folk() { this.traverse((n) => { const m = n as T.Mesh; if (m.isMesh && m.material === MAT.clay) m.material = MAT.folk; }); return this; }
  part(n: string) { return this.parts.get(n); }
  show(f: string, v: string | null) { const m = this.fam.get(f); if (m) for (const [k, n] of m) n.visible = k === v; }
  reset() { for (const [k, r] of this.rest) { const n = this.parts.get(k)!; n.position.copy(r.p); n.quaternion.copy(r.q); n.scale.set(1, 1, 1); } }
}
export const has = (a: string) => assets.has(a);
/** give back the memory of everything made on the spot in here (pots, sand, strings). Model shapes are shared and stay; anything still in use is simply sent to the screen again. */
export function sweep(o: T.Object3D) { o.traverse((n) => { const m = n as T.Mesh; if (m.geometry && !m.geometry.userData.real) m.geometry.dispose(); if ((n as T.InstancedMesh).isInstancedMesh) (n as T.InstancedMesh).dispose(); }); }

/** Merge many still copies of one model into instanced draws, a strip of beach at a time so that only what is near gets drawn. */
const STRIP = 13;
export function scatter(asset: string, mats: T.Matrix4[], still = true) {
  const g = new T.Group(); { const cut = new Map<number, T.Matrix4[]>(); for (const m of mats) { const k = Math.floor(m.elements[14] / STRIP); let l = cut.get(k); if (!l) cut.set(k, (l = [])); l.push(m); } if (cut.size > 1) { for (const l of cut.values()) g.add(...scatter(asset, l, still).children); return g; } } const src = assets.get(asset); if (!src || !mats.length) return g; src.updateMatrixWorld(true); const inv = new T.Matrix4().copy(src.matrixWorld).invert();
  src.traverse((n) => {
    const m = n as T.Mesh; if (!m.isMesh) return; const local = new T.Matrix4().multiplyMatrices(inv, m.matrixWorld);
    const im = new T.InstancedMesh(m.geometry, still && m.userData.kind === 'clay' ? solid(asset, true) : (m.material as T.Material), mats.length);
    mats.forEach((x, i) => im.setMatrixAt(i, new T.Matrix4().multiplyMatrices(x, local))); im.castShadow = m.castShadow; im.receiveShadow = m.receiveShadow; im.computeBoundingSphere(); g.add(im);
  });
  return g;
}
