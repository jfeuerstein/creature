"""The shore and village ground as one sculpted sheet, plus the height map the game walks on. Layout lives in src/content/map.json."""
import json, base64
from clay import *
M = json.load(open(os.path.join(ROOT, 'src/content/map.json')))
X0, X1, Z0, Z1, S = M['x0'], M['x1'], M['z0'], M['z1'], M['step']
nx, nz = int((X1 - X0) / S) + 1, int((Z1 - Z0) / S) + 1
xs, zs = np.linspace(X0, X1, nx), np.linspace(Z0, Z1, nz)
def sm(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def N(x, z, f, o=0.0): return noise.noise(Vector((x * f + o, z * f - o, o * .37)))
bz, by = M['bands'], M['bandY']
H = np.zeros((nz, nx)); C = np.zeros((nz, nx, 4)); C[..., 3] = 0
def L(h): return np.array(lin(h))
SAND, SAND2, WET, ROCK, ROCK2, GRASS, GRASS2, PATH, MUD, WEED, DARK, STONE = map(L, ('#E8C592', '#DDB07A', '#C79E70', '#8A8880', '#6C716F', '#8FA152', '#74893F', '#DCC29A', '#B08E6A', '#6F7440', '#4E5B5C', '#B9A995'))
pools = [s for s in M['slots'] if s['t'] == 'pool']
for j, z in enumerate(zs):
    for i, x in enumerate(xs):
        n1, n2, n3 = N(x, z, .11, 3.1), N(x, z, .33, 7.7), N(x, z, .9, 1.3); edge = sm(11.5, 17, abs(x))
        if z < -1.0:  # village: flat street, then two gentle terraces
            t1 = sm(-11.5, -14.5, -(-z) if False else z) if False else float(sm(11.8, 15.2, -z + n1 * 1.6)); t2 = float(sm(20.5, 24.0, -z + n1 * 2)); t3 = float(sm(29, 44, -z))
            y = 1.5 * t1 + 1.6 * t2 + 4.5 * t3 + n2 * .10 * min(1, -z / 6) + edge * 1.1 * (1 + n2)
            y += .10 * n1
            g = float(np.clip(.55 + n2 * .9 + n3 * .3, 0, 1)); c = GRASS * (1 - g) + GRASS2 * g
            street = max(float(1 - sm(5.6, 7.0, -z + n2 * .8)), 0) if abs(x) < 13.5 else 0
            def lane(ax, az, bx, bz_, w):
                dx, dz = bx - ax, bz_ - az; t = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz))); return 1 - float(sm(w * .7, w, math.hypot(x - ax - dx * t, z - az - dz * t) + n3 * .25))
            p = max(street, lane(.6, -5, .9, -12.5, 1.25), lane(.9, -12.5, -6, -14.6, 1.1), lane(.9, -12.5, 8.6, -14.8, 1.1), lane(-6, -14.6, -5, -22.5, 1.0), lane(8.6, -14.8, 10, -16, 1.1), lane(-5, -22.5, 1, -23.4, .9))
            c = c * (1 - p) + (PATH * (1 + n3 * .12)) * p; y -= .07 * p
        else:
            zz = max(z, 0); k = min(len(bz) - 2, max(0, int(np.searchsorted(bz, zz, 'right')) - 1)); 
            y = float(np.interp(zz, bz + [90], by + [-10.2])); a = float(sm(-1.0, .25, z)); y = y * a + 0 * (1 - a)
            y += (n1 * .30 + n2 * .10) * sm(1, 5, z)
            reef = [0, 0, .55, .7, .35, .75, .25][k]; rn = N(x, z, .17, 20.) + .5 * N(x, z, .4, 9.); rock = float(sm(.10, .34, rn + reef * .42 - .12)) * (1 if k >= 2 else .0) * float(sm(18, 22, z)); rock = max(rock, edge * float(sm(1, 4, z)))
            y += rock * (.24 + .30 * max(0, n2) + .10 * n3) + edge * (1.5 + n2 * 1.4) * float(sm(1, 4, z))
            # a shallow run of water wandering down the beach
            cx = 6.6 + 2.6 * math.sin(z * .13) - z * .05; ch = math.exp(-((x - cx) / 1.25) ** 2) * float(sm(9, 13, z)) * float(1 - sm(20, 24, z)); y -= .26 * ch
            for s in pools:
                d = math.hypot(x - s['x'], z - s['z']); y = y * float(sm(1.0, 2.6, d)) + (by[s['zone'] - 1] + (by[s['zone']] - by[s['zone'] - 1]) * .5) * (1 - float(sm(1.0, 2.6, d))) ; y -= .55 * float(1 - sm(.7, 1.5, d))
            for s in M['slots']:
                if s['t'] != 'pool': d = math.hypot(x - s['x'], z - s['z']); q = 1 - float(sm(1.6, 3.2, d)); y -= rock * .3 * q; rock *= 1 - q
            depth = float(np.clip(z / 70, 0, 1)); g = float(np.clip(.5 + n2 + n3 * .3, 0, 1)); sand = (SAND * (1 - g) + SAND2 * g) * (1 - depth) + (WET * (1 - g) + MUD * g) * depth
            rk = (STONE * (1 - g) + ROCK * g) * (1 - depth) + (ROCK2 * (1 - g) + DARK * g) * depth
            if k in (4, 5): w = float(np.clip(.5 + 1.6 * N(x, z, .5, 33.), 0, 1)) * .7; rk = rk * (1 - w) + WEED * w
            if k == 3: w = float(sm(.1, .4, N(x, z, .45, 40.))) * .75; rk = rk * (1 - w) + L('#2F3B52') * w
            c = sand * (1 - rock) + rk * rock; C[j, i, 3] = .10 + .25 * depth
        H[j, i] = y; C[j, i, :3] = np.clip(c * (1 + .10 * n3), 0, 1)
# mesh
me = bpy.data.meshes.new('ground'); vx, vz = np.meshgrid(xs, zs); co = np.dstack([vx, -vz, H]).reshape(-1, 3) 
f = [(j * nx + i, (j + 1) * nx + i, (j + 1) * nx + i + 1, j * nx + i + 1) for j in range(nz - 1) for i in range(nx - 1)]
me.from_pydata(co.tolist(), [], f); me.update()
a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', C.reshape(-1).astype(np.float32))
o = bpy.data.objects.new('ground', me); bpy.context.collection.objects.link(o)
for p in me.polygons: p.use_smooth = True
d = o.modifiers.new('d', 'DECIMATE'); d.ratio = .62; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
mt = bpy.data.materials.new('ground'); me.materials.append(mt); r = bpy.data.objects.new('ground', None); bpy.context.collection.objects.link(r); o.name = 'ground.body'; r.name = 'ground'; o.parent = r; r.select_set(True)
out = os.path.join(ROOT, 'art/build/ground.glb'); os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_yup=True, export_vertex_color='NAME', export_vertex_color_name='Col', export_all_vertex_colors=False, export_texcoords=False, export_animations=False)
q = np.round(H * 500).astype('<i2'); json.dump({'nx': nx, 'nz': nz, 'h': base64.b64encode(q.tobytes()).decode()}, open(os.path.join(ROOT, 'src/content/heights.json'), 'w'))
print('WROTE', out, os.path.getsize(out) // 1024, 'KB', 'tris', sum(len(p.vertices) - 2 for p in me.polygons), 'height', round(H.min(), 2), round(H.max(), 2))
