"""Newcomers: eight more animals of the shore and two helpers, pack newcomers.

  tools/blender.sh art/newcomers.py                        builds all ten into public/models/newcomers.glb
  tools/blender.sh art/newcomers.py hermitCrab codling     builds just those into the scratch pack xnewcomers

The bench (painted meshes, fins, dabs, posing) is the one in creatures1.py. Added here: blend() melts balls of clay into one
skin, locks() combs soft fur, and shadows are baked with the lid off for whatever a shell or a crown hides.
Sides: L is -x and R is +x, as in every other pack. An animal that faces the camera has its own right hand at -x.
"""
import sys
from creatures1 import *
from creatures1 import _raw


# ================================================================ bench
def bare(*L):
    """these are seen with the lid off: bake them so"""
    for o in flat(L): o['bare'] = 1
    return L[0] if len(L) == 1 else L


def lid(*L):
    for o in flat(L): o['lid'] = 1
    return L[0] if len(L) == 1 else L


def flat(L): return [o for x in L for o in (flat(x) if isinstance(x, (list, tuple)) else [x])]


def _ao(objs, dist):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.use_denoising = False
    if not s.world: s.world = bpy.data.worlds.new('w')
    s.world.light_settings.distance = dist; s.render.bake.target = 'VERTEX_COLORS'; lids = [o for o in objs if o.get('lid')]
    for group, off in (([o for o in objs if o.get('bare')], lids), ([o for o in objs if not o.get('bare')], [])):
        if not group: continue
        for o in off: o.hide_render = True
        for o in group: o.data.color_attributes.active_color = o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT')
        for q in bpy.context.selected_objects: q.select_set(False)
        for o in group: o.select_set(True)
        bpy.context.view_layer.objects.active = group[0]; bpy.ops.object.bake(type='AO')
        for o in off: o.hide_render = False
        for o in group:
            n = len(o.data.vertices); a = np.empty(n * 4, np.float32); c = np.empty(n * 4, np.float32); o.data.color_attributes['AO'].data.foreach_get('color', a); C = o.data.color_attributes['Col']; C.data.foreach_get('color', c)
            a = a.reshape(-1, 4)[:, :1]; c = c.reshape(-1, 4); f = o.get('floor', .34); k = f + (1 - f) * np.clip(a, 0, 1) ** 1.15; warm = np.array([[1.0, .93, .88]]); c[:, :3] *= np.where(k < .98, k * (warm ** (1 - k)), k)
            C.data.foreach_set('color', c.ravel().astype(np.float32)); o.data.color_attributes.remove(o.data.color_attributes['AO'])


K._ao = _ao


def blend(name, obs, mat, vox=.0016, it=8, fac=.5, **k):
    """melt several balls of clay into one skin"""
    for q in bpy.context.selected_objects: q.select_set(False)
    for o in obs: o.select_set(True)
    o = obs[0]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; s = o.modifiers.new('s', 'SMOOTH'); s.factor = fac; s.iterations = it
    bm = bmesh.new(); bm.from_object(o, bpy.context.evaluated_depsgraph_get()); bpy.data.objects.remove(o); bmesh.ops.triangulate(bm, faces=bm.faces)
    k.setdefault('lump', .0006); k.setdefault('dents', 2); k.setdefault('dent', .0008); k.setdefault('dr', .012); return K._finish(name, bm, mat, **k)


def slim(o, n):
    """thin a finished piece to n triangles"""
    if 'keep' in o: del o['keep']
    o['tri'] = n; return o


def B(c, r, rot=(0, 0, 0)): return ell('ball', c, r, clay('#888888'), rot=rot, sub=3, dents=0, lump=0)


def barnacle(name, l, n, R, h):
    """a little white volcano"""
    n = V3(n).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); q = 7
    rows = [[l + n * z * h + (u * math.cos(2 * PI * j / q + k) + w * math.sin(2 * PI * j / q + k)) * R * f * (1 + .10 * (j % 2)) for j in range(q)] for f, z, k in ((1.0, -.35, 0), (.56, 1.0, .1), (.34, .55, .1))]
    return keep(grid(name, rows, clay('#F4EDDA', .3), [['#DDD0B4'] * q, ['#F8F2E2'] * q, ['#5E4A3E'] * q], cap=(False, True), sz=R, lump=.0002, dents=0, ref=l - n * R))


def side(sf, s, y, z, off=0): l, n = sf.ray((s * .3, y, z), (-s, 0, 0)); return l + n * off


def turned(objs, M):
    for o in objs: o.data.transform(M)
    return objs


def about(p, rot): p = V3(p); return Matrix.Translation(p) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Translation(-p)


# ================================================================ 1 hermit crab
def whelk(name, prof, W, turns, end, mat, col, S, n=9, amp=.05, start=.5, chip=()):
    """right-handed whelk, apex up at the origin, with folds running down every turn. Gives (piece, lip points)."""
    P = [V3((r, 0, z)) for r, z in prof]; m = len(P); th = turns * 2 * PI; st = PI / n; N_ = int((th - start * 2 * PI) / st); ts = [th - st * i for i in range(N_, -1, -1)]; ts = [t for i, t in enumerate(ts) if t > 1.7 * 2 * PI or i % 2 == 0]; rows, cols = [], []
    for t in ts:
        s = W ** ((t - th) / (2 * PI)) * S; row, cc = [], []; i = round((th - t) / st)
        for k, p in enumerate(P):
            w = math.sin(PI * min(1, (k + .6) / (m * .62))) if k < m * .62 else 0; f = 1 + amp * w * (1 if i % 2 else -1) * ss(1.2, 2.2, t / (2 * PI)) * ss(-1, 2.5, i) + .014 * (1 if k % 2 else -1); a = end - (t - th) - .10 * k / m * (1 if t < th else 0)
            row.append(V3((p.x * f * s * math.cos(a), p.x * f * s * math.sin(a), p.z * s))); cc.append(col(t / (2 * PI), k, i))
        rows.append(row); cols.append(cc)
    for k, q in chip: rows[-1][k] = rows[-1][k].lerp(rows[-2][k], q)
    o = grid(name, rows, mat, cols, closed=False, sz=S * .6, ref=(0, 0, prof[-1][1] * S * .55), dents=3, lump=.0006, dent=.0010); return keep(o), rows[-1], rows[0]


def hermitCrab():
    O, D, P, Y = '#DD7A35', '#9C3F1B', '#F3CFA0', '#F2BA74'; m = clay(O, .4); r = random.Random(101); body = []
    # the shell first: somebody else's, and not lately
    pr = [(.58, -.80), (.76, -.84), (.90, -.95), (.985, -1.12), (1.0, -1.32), (.95, -1.56), (.74, -1.93), (.40, -2.36)]; C, T_, U, S_, TU, EN, W_ = '#E9DAB6', '#A9713F', '#7E6248', .0480, 5.0, .9, 1.54
    def col(t, k, i):
        on = k in (2, 4, 6) if t > 2 else k == 3; c = mix(C, T_, (.55 + .45 * ss(-.25, .15, nz((t * 7.5, k * 1.7, 0), 1.0, 5))) if on else .06); c = mix(c, '#FBF2DC', .45 if i % 2 and not on else 0); c = mix(c, U, .20 if i % 2 == 0 and not on else 0); c = mix(c, '#8A9656', ss(.14, .42, nz((t * 3.6, k * .35, 3), 1.0, 9)) * .42); c = mix(c, '#D98A9C', ss(.34, .46, nz((t * 5, k * .9, 7), 1.0, 2)) * .5); return mix(c, '#F2E8CE', ss(1.6, .7, t) * .8)
    sh, row, top = whelk('hcW', pr, W_, TU, EN, clay(C, .35), col, S_, n=6, amp=.046, start=.55, chip=((3, .30), (4, .70), (5, .25)))
    c0 = sum(row, V3()) / len(row); dn = V3((math.sin(EN), -math.cos(EN), 0)); rim = [p.lerp(c0, .03) for p in row]
    out = [sh, keep(tube('hcLp', rim, [.0016] + [.0026] * (len(row) - 2) + [.0016], clay('#EBDAB4', .5), seg=5, per=1)), keep(mesh('hcIn', [p.lerp(c0, .05) - dn * .0030 for p in row] + [c0 - dn * .0120], [(i, (i + 1) % len(row), len(row)) for i in range(len(row))], clay('#5A3A2C', .3), ref=c0 - dn * .03, lump=0, dents=0))]
    tc = sum(top, V3()) / len(top); out += [slim(ell('hcTp', tc + V3((0, 0, .0004)), (.0078, .0078, .0040), clay('#B9925F', .2), sub=2, dents=0), 44), keep(ell('hcTh', tc + V3((.0010, -.0010, .0042)), (.0030, .0028, .0010), clay('#4A3226', .2), sub=1, dents=0))]     # the tip broke off long ago
    ss_ = Surf(sh)
    for i, (l, n) in enumerate(ss_.scatter(2, lambda p, n: -.095 < p.z < -.045 and n.x * .5 - n.y > .5, .012, 14)): out.append(barnacle(f'hcbn{i}', l, n, .0062 - i * .0014, .0042 - i * .0008))
    a = V3((-.50, .72, .48)).normalized(); n_ = V3((-.06, .02, -1)); n_ = (n_ - a * n_.dot(a)).normalized(); r_ = a.cross(n_); r0 = V3((0, 0, 1)).cross(dn)
    M = (Matrix((a, n_, r_)).transposed() @ Matrix((V3((0, 0, 1)), dn, r0))).to_4x4(); M = Matrix.Translation(V3((-.0050, .0070, .0282)) - M @ c0) @ M; turned(out, M); lid(out)
    # the crab: a short shield, a pale mouth plate, the rest is soft
    cl = lambda y, a, p: mix(mix(P, '#DDA06C', ss(-.7, .1, math.sin(a))), '#B4633A', ss(.02, .32, nz(p, 120, 3)) * ss(-.1, .5, math.sin(a)) * .8)
    th = slim(loft('hcT', [(-.0400, .0265, .0050, .0040, .0050), (-.0375, .0265, .0120, .0082, .0092), (-.0290, .0265, .0158, .0112, .0120), (-.0160, .0262, .0168, .0118, .0125), (-.0040, .0255, .0150, .0110, .0118), (.0060, .0245, .0120, .0098, .0104)], clay('#DDA06C', .4), seg=14, per=2, col=cl), 156); body = [th]; sf = Surf(th)
    body.append(keep(tube('hcGr', [sf.near(p)[0] for p in ((-.0120, -.0250, .040), (-.0060, -.0205, .040), (0, -.0190, .040), (.0060, -.0205, .040), (.0120, -.0250, .040))], [.0006, .0011, .0012, .0011, .0006], clay('#8E4526', .3), seg=4, per=1)))
    for s in (-1, 1): body.append(keep(tube(f'hcMx{s}', [(s * .0060, -.0350, .0185), (s * .0052, -.0425, .0165), (s * .0030, -.0445, .0215)], [.0030, .0032, .0018], clay(Y, .4), seg=5, per=1)))      # folded mouth legs
    body.append(keep(tube('hcMo', [(-.0046, -.0408, .0258), (-.0024, -.0424, .0274), (.0004, -.0428, .0266), (.0026, -.0424, .0276), (.0048, -.0406, .0262)], [.0007, .0011, .0012, .0011, .0007], clay('#6B2F1C'), seg=4, per=1)))
    # the part nobody is meant to see: a soft pink tail, wound to fit the shell, with a little hook to hold on by
    q = [V3((0, -.0020, .0245)), V3((-.0020, .0050, .0275))]; rr = [.0108, .0122]
    for j in range(7): t = -(.045 + j * .125) * 2 * PI; k = W_ ** (t / (2 * PI)) * S_; an = EN - t; q.append(M @ V3((.56 * k * math.cos(an), .56 * k * math.sin(an), -1.46 * k))); rr.append((.0138, .0140, .0128, .0110, .0090, .0068, .0044)[j])
    tl = tube('hcTail', q, rr, clay('#F2A996', .5), seg=10, per=3, col=lambda t: mix(mix('#EE9F8E', '#F9CDB9', .5 + .5 * math.sin(t * 52)), '#E58A7C', ss(.55, 1, t) * .5), root=True, dents=0); ts = Surf(tl); slim(tl, 212); P_ = Surf(sh)
    print('hermit tail outside shell', sum(1 for v in tl.data.vertices if v.co.y > .012 and (v.co - P_.near(v.co)[0]).dot(P_.near(v.co)[1]) > .0004), 'of', len(tl.data.vertices), 'shell low', round(min(v.co.z for v in sh.data.vertices), 4), 'tail low', round(min(v.co.z for v in tl.data.vertices), 4))
    fz = [(l - n * .0006, l + n * .0032 + V3((0, .0010, .0008)), .0011, '#FCE8DA') for l, n in ts.scatter(12, lambda p, n: p.y > .016, .0070, 4)]; e = q[-1]; g = (q[-1] - q[-2]).normalized(); sd = g.cross(V3((0, 0, 1))).normalized()
    hook = [keep(ell('hcHk', e + g * .0030, (.0050, .0044, .0044), clay('#D9743F', .4), sub=1, dents=0))] + [keep(tube(f'hcH{s}', [e + g * .003 + sd * s * .002, e + g * .0078 + sd * s * .0050, e + g * .0098 + sd * s * .0092], [.0024, .0022, .0011], clay(O, .4), seg=5, per=1)) for s in (-1, 1)]
    sm = [keep(tube(f'hcB{s}', [(s * .0095, .0040, .0270), (s * .0170, .0060, .0310), (s * .0195, .0010, .0360)], [.0025, .0022, .0013], clay(Y, .4), seg=5, per=1)) for s in (-1, 1)]         # toy legs that brace the shell
    body += [tl, cones('hcFz', fz, clay('#FCE8DA', .4), sides=3, low=True)] + hook + sm; bare(body); parts = {'body': (None, body)}
    for s, nm in ((-1, 'legsL'), (1, 'legsR')):
        L = []
        for i, (an, ln, ry) in enumerate(((-.40, .062, -.0245), (.06, .066, -.0140))):
            an += r.uniform(-.06, .06); a = V3((s * .0135, ry, .0235)); d = V3((s * math.cos(an), math.sin(an), 0)); f = V3((0, -.004, 0)); b = a + d * ln * .42 + V3((0, 0, .0140 + r.uniform(-.002, .002))); c = a + d * ln * .74 + V3((0, 0, -.0010)) + f; t = a + d * ln * .97 + f * 2.2; t.z = .0008
            cs = [O, '#E88B48', Y, D, Y, '#C9602E', '#5E2A18']; L.append(keep(tube(f'hcl{s}{i}', [a, a.lerp(b, .5) + V3((0, 0, .003)), b, b.lerp(c, .5) + V3((0, 0, .001)), c, c.lerp(t, .5) + d * .002, t], [.0044, .0056, .0045, .0050, .0039, .0033, .0009], m, seg=6, per=1, flat=.85, col=lambda t: cs[round(t * 6)])))
        parts[nm] = ((s * .0135, -.018, .0235), L)
    gran = lambda sf, n, g, sd, c: cones(f'hcg{sd}', [(l - k * .0006, l + k * .0019, .0015, c if j % 3 else '#F8DCAE') for j, (l, k) in enumerate(sf.scatter(n, lambda p, k: k.z > .1, g, sd))], clay(c, .4), sides=3, low=True)
    arm = lambda nm, q, w: keep(tube(nm, q, w, m, seg=6, per=1, col=lambda t: mix(O, Y, ss(.36, .5, t) * ss(.72, .58, t))))
    # its own right claw is the front door
    big = claw('hcB', .0310, .0175, m, O, '#F6D2A0', gape=.30, inner=1, fl=.72, thick=.70); big.append(gran(Surf(*big[:3]), 27, .0066, 7, '#F2B06A')); aim(big, (-.0330, -.0390, .0225), (.30, -.93, -.10), .30)
    parts['clawL'] = ((-.0130, -.0300, .0240), [arm('hcBa', [(-.0120, -.0290, .0240), (-.0215, -.0325, .0270), (-.0320, -.0335, .0265), (-.0335, -.0410, .0225)], [.0062, .0074, .0084, .0080])] + big)
    sml = claw('hcS', .0195, .0090, m, O, '#F6D2A0', gape=.35, inner=-1, fl=.85, thick=.80, teeth=False); sml.append(gran(Surf(*sml[:3]), 12, .0050, 8, '#F2B06A')); aim(sml, (.0290, -.0420, .0150), (-.42, -.90, -.02), -.35); slim(sml[1], 46); slim(sml[2], 46)
    parts['clawR'] = ((.0130, -.0300, .0235), [arm('hcSa', [(.0120, -.0290, .0235), (.0220, -.0315, .0240), (.0305, -.0350, .0195), (.0295, -.0430, .0152)], [.0050, .0054, .0056, .0044])] + sml)
    # stalked eyes that look up and doubt it
    E = [(-.0090, -.0450, .0480), (.0098, -.0450, .0500)]
    for s, e in zip((-1, 1), E): body.append(bare(keep(tube(f'hcSt{s}', [(s * .0052, -.0345, .0330), (s * .0062, -.0400, .0400), e], [.0036, .0031, .0037], clay('#F0BE88', .4), seg=6, per=1, col=lambda t: '#D98A50' if .3 < t < .6 else '#F0BE88'))))
    op, sh_ = eyes2('hcE', E, .0066, [(-.12, -.90, .42), (.12, -.90, .42)], iris='#F6EAB4', lid='#E39A5C', crease='#5E2A18', pr=.56, brow=-.26)
    for s, e in zip((-1, 1), E): e = V3(e); op.append(keep(tube(f'hcBr{s}', [e + V3((-s * .0056, -.0024, .0098)), e + V3((0, -.0036, .0082)), e + V3((s * .0066, -.0024, .0034))], [.0011, .0018, .0012], clay(D, .4), seg=4, per=1)))
    eyeparts(parts, op, sh_, (0, -.036, .034)); fe = []
    for s, q in ((-1, [(-.0085, -.0390, .0290), (-.0125, -.0520, .0400), (-.0200, -.0680, .0580), (-.0350, -.0760, .0690), (-.0520, -.0740, .0680), (-.0650, -.0650, .0580)]), (1, [(.0085, -.0390, .0290), (.0130, -.0520, .0370), (.0230, -.0680, .0480), (.0380, -.0800, .0500), (.0540, -.0880, .0400), (.0660, -.0900, .0260)])):
        fe.append(keep(tube(f'hcF{s}', q, [.0030, .0021, .0016, .0014, .0012, .0009], clay('#DC3A20', .5), seg=4, per=2, col=lambda t: mix(O, '#DC3A20', ss(.02, .15, t)))))
        fe.append(keep(tube(f'hcf{s}', [(s * .0024, -.0385, .0325), (s * .0040, -.0450, .0385), (s * .0066, -.0510, .0370)], [.0014, .0012, .0009], clay(Y, .5), seg=4, per=1)))
    parts['feel'] = ((0, -.0380, .0290), fe); parts['shell'] = ((0, .0060, .0240), out)
    return make('hermitCrab', parts, 3500, size=.155)


# ================================================================ 2 beadlet anemone
def beadletAnemone():
    R_, D, L_, H = '#961722', '#4E0B17', '#C62E3A', '#2C86EE'; m = clay(R_, .80); r = random.Random(102); n = 26
    pf = [(.0455, .0002), (.0470, .0022), (.0448, .0052), (.0412, .0105), (.0398, .0180), (.0402, .0260), (.0388, .0335), (.0340, .0400), (.0268, .0440), (.0190, .0452), (.0122, .0436), (.0074, .0398), (.0036, .0350)]; rows, cols = [], []
    for i, (q, z) in enumerate(pf):
        k = ss(6, 9, i); row, cc = [], []
        for j in range(n): a = 2 * PI * j / n; w = 1 + .020 * math.sin(3 * a + 1) + .014 * math.sin(5 * a); f = (1 if j % 2 else -1) * k; row.append(V3((q * w * (1 + .10 * f * (i > 8)) * math.cos(a), q * w * (1 + .10 * f * (i > 8)) * math.sin(a), z + .0011 * f))); cc.append(H if i == 1 else mix(mix(R_, D, ss(-.05, .35, nz(row[-1], 70, 2)) * .55), D, (.55 if j % 2 == 0 else 0) * k + ss(10, 12, i) * .6))
        rows.append(row); cols.append(cc)
    co = keep(grid('baC', rows, m, cols, sz=.04, cap=(True, True), lump=.0010, dents=4, dent=.0016, dr=.014)); bare(co); cr_ = []
    # a soft plate with a mouth, forty fingers in three rings, and blue beads under the hem
    dp = [(.0010, .0500), (.0050, .0512), (.0085, .0500), (.0170, .0492), (.0260, .0476), (.0330, .0445), (.0350, .0405), (.0310, .0375)]; rows, cols = [], []
    for i, (q, z) in enumerate(dp): rows.append([V3((q * (1.35 if i < 3 else 1) * math.cos(a), q * math.sin(a), z)) for a in [2 * PI * j / 12 for j in range(12)]]); cols.append([['#3A0610', '#F0868A', '#C22F3A', L_, R_, R_, R_, D][i]] * 12)
    cr_.append(keep(grid('baD', rows, clay(L_, .78), cols, sz=.02, ref=(0, 0, .036), dents=0, lump=.0005)))
    for ring, (cn, q, z, el, ln, rd) in enumerate(((9, .0172, .0478, 1.00, .0270, .0045), (14, .0222, .0468, .74, .0330, .0046), (17, .0300, .0440, .34, .0345, .0046))):
        for j in range(cn):
            a = 2 * PI * (j + .5 * (ring % 2)) / cn + r.uniform(-.07, .07); e = el + r.uniform(-.13, .13); l = ln * r.uniform(.86, 1.10); d = V3((math.cos(a), math.sin(a), 0)); tw = V3((-d.y, d.x, 0)) * r.uniform(-.0050, .0050); b = d * q + V3((0, 0, z)); u = d * math.cos(e) + V3((0, 0, math.sin(e)))
            p1 = b + u * l * .50 + V3((0, 0, .0030)) + tw * .3; p2 = b + u * l + V3((0, 0, (-.0030, -.0050, -.0060)[ring])) + tw + d * .002; cr_.append(keep(tube(f'baT{ring}{j}', [b - u * .003, p1, p2], [rd, rd * .92, rd * .58], clay(L_, .78), seg=5, per=2, col=lambda t: mix(mix(R_, L_, ss(0, .5, t)), '#F0868A', ss(.70, 1, t)))))
    for j in range(21): a = 2 * PI * j / 21 + .06; cr_.append(keep(ell(f'baB{j}', (.0392 * math.cos(a), .0392 * math.sin(a), .0385 + r.uniform(-.0006, .0006)), .0037 * r.uniform(.88, 1.1), clay(H, .9), sub=1, dents=0, lump=0)))
    lid(cr_); return make('beadletAnemone', {'column': ((0, 0, 0), [co]), 'crown': ((0, 0, .0410), cr_)}, 3500, size=.135)


# ================================================================ 3 common limpet
def commonLimpet():
    G, L_, D, W = '#A99C78', '#DCCDA4', '#69644A', '#F0E4C6'; m = clay(G, .25); r = random.Random(103); n = 54; ap = V3((.0015, -.0100, 0)); H = .0490
    rb = [r.uniform(.45, 1.35) for _ in range(n // 2)]; wb = lambda a: 1 + .022 * math.sin(2 * a + .7) + .020 * math.sin(5 * a + 2) + .012 * math.sin(9 * a); rz = lambda a: .0022 + .0018 * math.sin(3 * a + 1) + .0010 * math.sin(7 * a)
    plan = lambda a: V3((.0500 * math.sin(a) * (1 - .07 * math.cos(a)), -(.0580 if math.cos(a) > 0 else .0600) * math.cos(a) + .002, 0)) * wb(a)
    def P(j, s, dz=0, inn=1.0, nn=n):
        a = 2 * PI * (j + (.42 * math.sin(j // 2 * 2.7) if nn == n else 0)) / nn; rd = (j % 2 == 0) if nn == n else True; q = ap.lerp(plan(a), s * inn); k = (.036 * rb[j // 2 % len(rb)] if rd else -.012) * ss(.10, .55, s) if nn == n else 0; q = ap + (q - ap) * (1 + k); z = H * (1 - s ** 1.12) * (1 + .06 * math.sin(s * 30) * (.5 if nn == n else 0)) + rz(a) * s; return V3((q.x, q.y, z + dz - (.0012 if not rd else 0) * s))
    SS = (.05, .15, .28, .42, .57, .71, .84, .94, 1.0); rows = [[P(j, s) for j in range(n)] for s in SS]; cols = []
    for s in SS:
        cc = []
        for j in range(n):
            p = P(j, s); rd = j % 2 == 0; c = mix(mix(G, L_, .75) if rd else D, G, .25 + .3 * nz((j * .4, s * 6, 0), 1.0, 3)); c = mix(c, '#8A5F3A', .55 * ss(.45, 1, math.sin(s * 25 + .5 * math.sin(j))) * (.6 if rd else 1)); c = mix(c, '#7C9440', ss(.02, .22, nz(p, 34, 4) + .05) * ss(.2, .45, s) * (.55 if rd else .95)); c = mix(c, '#C98A4E', ss(.40, .20, s) * .8); cc.append(mix(c, '#F6EDD6', ss(.30, .14, s)))
        cols.append(cc)
    rows.append([P(j, .93, -.0022) for j in range(n)]); cols.append(['#C9BE9C'] * n)
    top = keep(grid('clS', rows, m, cols, cap=(True, False), sz=.03, ref=(0, 0, .004), lump=.0008, dents=4, dent=.0014, dr=.014)); ni = 27
    ins = [[P(j, s, -.0040 if s < .9 else .0002, .955, ni) for j in range(ni)] for s in (.98, .80, .55, .28)]; inc = [['#C9BE9C'] * ni, ['#9FB0B4'] * ni, ['#D9DCCB'] * ni, ['#B98F63'] * ni]
    inn = keep(grid('clI', ins, clay('#B9C2BC', .7), inc, cap=(False, True), sz=.03, ref=(0, 0, .3), lump=.0004, dents=0)); sf = Surf(top); S_ = [top, inn]
    S_.append(dabs('clW', sf, [T(.0026, -.0092, .0040, .0034, .8, '#C98A4E')], clay(W, .5), th=.0005, seg=9, wob=.07))
    up = lambda x, y: (sf.ray((x, y, .3), (0, 0, -1))[0], (V3((x * 14, y * 12, 1))).normalized())
    for i, (x, y, k) in enumerate(((.0225, -.0270, 1.0), (.0290, -.0170, .75), (-.0300, .0150, .85))): l, nn = up(x, y); S_.append(barnacle(f'clB{i}', l, nn, .0066 * k, .0044 * k))
    for i in range(8):                                                           # a tuft of gutweed, combed over
        x, y = -.0125 - .0020 * (i % 3), -.0015 + .0030 * (i - 3.5) * .55; l, nn = up(x, y); d = V3((-1, (i - 3.5) * .22 + r.uniform(-.1, .1), 0)).normalized(); L = r.uniform(.014, .028); w = V3((0, 1, 0)) * r.uniform(-.0022, .0022); S_.append(keep(tube(f'clA{i}', [l - nn * .001, l + nn * .0046 + d * L * .20, l + nn * .0044 + d * L * .52 - V3((0, 0, L * .24)) + w, l + nn * .0030 + d * L * .80 - V3((0, 0, L * .52)) - w, l + nn * .0040 + d * L - V3((0, 0, L * .66)) + w], [.0015, .0021, .0021, .0018, .0010], clay('#6E9C34', .55), seg=3, per=2, col=lambda t: mix('#557F2A', '#94BE48', t))))
    lid(S_)
    # under it: a broad gray-orange foot and somebody who would rather not
    F, A = '#D9A27C', '#A89A8C'; f = blend('clF', [B((0, .0015, .0060), (.0370, .0425, .0068)), B((0, .0030, .0110), (.0260, .0270, .0125)), B((0, -.0230, .0125), (.0140, .0140, .0100)), B((0, -.0315, .0100), (.0110, .0085, .0082))], clay(F, .55), vox=.0018, it=8)
    for v in f.data.vertices: v.co.z = max(v.co.z, 0)
    paint(f, lambda p, k: mix(mix(A, F, ss(-.008, -.022, p.y) * .9 + .25), '#E8B690', ss(.006, .001, p.z)) if nz(p, 90, 4) < .18 else mix(A, '#8E8076', .5)); tri(f, 520); fs = Surf(f); ft = [f]; fr = []
    for i in range(40): a = 2 * PI * i / 40; p = V3((.0375 * math.sin(a), .0015 - .0425 * math.cos(a), .0045)); d = V3((math.sin(a), -math.cos(a), 0)); fr.append((p - d * .004, p + d * .0036 + V3((0, 0, .0008 * (-1) ** i)), .0014, '#F0CDB0'))
    ft.append(cones('clFr', [x for x in fr if abs(x[0].x) > .010 or x[0].y > 0], clay('#F0CDB0', .5), sides=3))
    ft.append(keep(tube('clMo', [fs.near(p)[0] for p in ((-.0036, -.0450, .0092), (0, -.0450, .0074), (.0038, -.0450, .0096))], [.0006, .0011, .0006], clay('#8A4636'), seg=5, per=2))); ft.append(dabs('clCk', fs, [(V3((s * .0078, -.08, .0098)), V3((0, 1, 0)), .0026, .0018, 0, '#EE8A72') for s in (-1, 1)], clay('#EE8A72', .5), th=.0004, seg=8))
    for s, q in ((-1, [(-.0058, -.0290, .0165), (-.0112, -.0345, .0150), (-.0160, -.0372, .0110), (-.0190, -.0372, .0060)]), (1, [(.0058, -.0290, .0165), (.0110, -.0345, .0140), (.0150, -.0380, .0092), (.0172, -.0395, .0040)])): ft.append(keep(tube(f'clT{s}', q, [.0028, .0024, .0019, .0012], clay('#E3AE88', .5), seg=6, per=3)))
    bare(ft); op, sh = eyes2('clE', [(-.0050, -.0342, .0152), (.0050, -.0342, .0152)], .0039, [(-.15, -.85, .50), (.20, -.85, .50)], lid='#C98E6C'); bare(op, sh); parts = {'foot': ((0, 0, 0), ft), 'shell': ((0, .0560, .0030), S_)}; eyeparts(parts, op, sh, (0, -.026, .0130))
    return make('commonLimpet', parts, 3500, size=.135, parents={'eyes_open': 'foot', 'eyes_shut': 'foot'})


# ================================================================ 4 lugworm
def lugworm():
    D, M_, R_, Y, S_ = '#41332F', '#7E4034', '#E0342A', '#D79A58', '#A98F68'; r = random.Random(104)
    P = [V3(p) for p in ((-.0340, -.0800, .0150), (-.0280, -.0640, .0140), (-.0140, -.0460, .0140), (.0010, -.0270, .0134), (.0040, -.0060, .0120), (-.0090, .0120, .0102), (-.0290, .0210, .0084), (-.0450, .0330, .0066), (-.0440, .0500, .0050), (-.0260, .0570, .0044), (-.0080, .0540, .0040), (.0060, .0590, .0034), (.0180, .0690, .0026))]
    Q = [.0052, .0112, .0142, .0136, .0118, .0100, .0084, .0066, .0051, .0045, .0040, .0034, .0018]; at = lambda t: (cr(P, t), cr(Q, t), (cr(P, min(1, t + .01)) - cr(P, max(0, t - .01))).normalized()); ROSE = '#C97460'
    def col(t, a):
        c = mix(mix(D, M_, ss(.16, .45, t)), Y, ss(.52, .74, t)); c = mix(c, '#5F5A3C', ss(.0, .35, nz((t * 22, a, 0), 1.0, 2)) * .45 * ss(.6, .3, t)); c = mix(c, '#B4604A', ss(-.2, -.9, math.sin(a)) * .5); return mix(c, '#8E5244', ss(.060, .0, t) * .9)
    cut = [0, .27, .45, .62, 1.0]; parts = {}
    for i in range(4):
        t0, t1 = cut[i], cut[i + 1]; n = (18, 12, 12, 15)[i]; rows, cols = [], []; ts = [t0 + (t1 - t0) * k / n for k in range(n + 1)]
        ex = [(t0 - .022, .55), (t0 - .012, .88)] if i else []; en = [(t1 + .010, .90), (t1 + .022, .58)] if i < 3 else []
        for t, s in ex + [(t, 1) for t in ts] + en:
            c, q, g = at(max(0, min(1, t))); W = g.cross(V3((0, 0, 1))).normalized(); U_ = W.cross(g); k = round(t * 66.7); q *= s * (1 + (.060 if k % 2 else -.045) * (1 if t < .62 else .4)); sg = 10; rows.append([c + (W * math.cos(2 * PI * j / sg) + U_ * math.sin(2 * PI * j / sg)) * q for j in range(sg)]); cols.append([mix(col(t, 2 * PI * j / sg), '#251A1A' if k % 2 == 0 else '#A9705A', (.42 if k % 2 == 0 else .16) if t < .62 else 0) for j in range(sg)])
        o = keep(grid(f'lw{i}', rows, clay(D, .6), cols, sz=.012, lump=.0004, dents=1, dent=.0006)); parts[f'seg{i + 1}'] = (tuple(at(t0)[0]) if i else tuple(at(.06)[0]), [o])
    bits = {}
    def add(t, kind, it): bits.setdefault((1 + sum(t >= c for c in cut[1:4]), kind), []).extend(it)
    for i in range(7):                                                           # golden bristles down the fat end
        t = .085 + i * .034; c, q, g = at(t); W = g.cross(V3((0, 0, 1))).normalized()
        for s in (-1, 1):
            for k in (-1, 0, 1): d = (W * s + g * .30 * k + V3((0, 0, .50))).normalized(); add(t, 'h', [(c + d * q * .88, c + d * (q + .0050) + g * .0012 * k, .0014, '#F0BC5C')])
    for i in range(12):                                                          # thirteen pairs in life: bright red gills like small trees
        t = .315 + i * .0275; c, q, g = at(t); W = g.cross(V3((0, 0, 1))).normalized(); big = .72 + .28 * math.sin(PI * (i + 1) / 13)
        for s in (-1, 1):
            d = (W * s * r.uniform(.60, .85) + V3((0, 0, 1)) + g * r.uniform(-.15, .25)).normalized(); b = c + d * q * .86; L = .0130 * big * r.uniform(.88, 1.12); w_ = d.cross(g).normalized(); add(t, 'g', [(b, b + d * L, .0030, '#C9241F')])
            for k, (h, an) in enumerate(((.18, -.95), (.22, .95), (.42, -.75), (.46, .75), (.68, -.5), (.70, .5))): e = (d * math.cos(an) + g * math.sin(an) + w_ * r.uniform(-.55, .55)).normalized(); f = b + d * L * h; add(t, 'g', [(f - e * .0010, f + e * L * (.56 - .26 * h), .0025, R_ if k % 2 else '#F2604E')])
    for (i, kd), it in bits.items(): parts[f'seg{i}'][1].append(cones(f'lw{kd}{i}', it, clay(R_ if kd == 'g' else '#F0BC5C', .55), sides=3, low=True))
    # a blunt, kind snout, no eyes, in a collar of soft bumps
    c, q, g = at(0); f = -g; sd = f.cross(V3((0, 0, 1))).normalized(); up = sd.cross(f); hd = blend('lwH', [B(c - f * .0010, .0055), B(c + f * .0032, (.0056, .0056, .0050))], clay(ROSE, .6), vox=.0011, it=4, dents=0, lump=.0002); paint(hd, lambda p, k: mix('#A65E4E', '#E59A84', ss(.001, .009, (p - c).dot(f)))); tri(hd, 170); hs = Surf(hd); sn = c + f * .0125
    H = [hd, keep(tube('lwM', [hs.near(sn + sd * x + up * z)[0] + f * .0002 for x, z in ((-.0034, .0014), (-.0018, -.0006), (0, -.0013), (.0018, -.0006), (.0034, .0014))], [.0005, .0009, .0010, .0009, .0005], clay('#7A2A28'), seg=4, per=1)), dabs('lwC', hs, [(sn + sd * s * .0047 + up * .0002 + f * .01, -f - sd * s * .6, .0016, .0012, 0, '#F2685C') for s in (-1, 1)], clay('#F2685C', .6), th=.0004, seg=7, one=True)]
    H.append(cones('lwP', [(c - f * .0016 + (sd * math.cos(a) + up * math.sin(a)) * .0046, c + f * .0012 + (sd * math.cos(a) + up * math.sin(a)) * .0082, .0020, '#D9A04E' if j % 2 else '#C97A44') for j, a in enumerate([2 * PI * j / 11 for j in range(11)])], clay('#C9705E', .6), sides=5, blunt=.85, at=.75)); parts['seg1'][1].extend(H)
    # what it left behind: a string of wet sand, squeezed out and piled up anyhow
    q = []; cx, cy = .0420, -.0020; a = .4; n = 84
    for i in range(n): t = i / (n - 1); a += r.uniform(.52, .80); R = (.0190 * (1 - t) ** .55 + .0040) * (.74 + .26 * math.sin(i * .47 + 1)); q.append((cx + R * math.cos(a) * 1.1 + .0050 * math.sin(i * .19) * (1 - t), cy + R * math.sin(a) + .0050 * math.cos(i * .16) * (1 - t), .0032 + .0165 * t ** .8 + .0016 * math.sin(i * 1.1)))
    q = [(cx - .0130, cy + .0350, .0030), (cx - .0020, cy + .0330, .0032), (cx + .0060, cy + .0280, .0034)] + q; ca = keep(tube('lwCa', q, [.0028] + [.0034] * (len(q) - 3) + [.0030, .0022], clay(S_, .3), seg=5, per=1, col=lambda t: mix(mix(S_, '#7E6848', .5 + .5 * math.sin(t * 130)), '#CDB48A', ss(.0, .35, nz((t * 70, 0, 0), 1, 3))), lump=.0004, root=True)); parts['cast'] = ((cx, cy, 0), [ca])
    return make('lugworm', parts, 3500, size=.150, parents={'seg2': 'seg1', 'seg3': 'seg2', 'seg4': 'seg3'})


# ================================================================ 5 sand mason
def sandMason():
    S_, D, W, P = '#D2AE78', '#8C6A44', '#F6EAD0', '#F29A92'; r = random.Random(105); C = [V3(p) for p in ((0, .0040, -.0020), (-.0018, .0030, .0220), (.0016, .0010, .0480), (.0012, -.0030, .0720), (-.0010, -.0080, .0920))]
    tb = keep(tube('smT', C, [.0098, .0088, .0084, .0086, .0092], clay(S_, .1), seg=8, per=3, col=lambda t: mix(S_, D, .5 + .5 * nz((t * 30, 0, 0), 1, 4)), lump=.0009)); sf = Surf(tb); pal = [S_, '#E3C48E', '#B98E58', D, '#6E6A62', W, '#E9B79C', '#C9773F', '#EBD6AA']; T_ = [tb]
    pts = sf.scatter(100, lambda p, n: p.z > .003 and p.z < .092, .0040, 5); T_.append(dabs('smG', sf, [N(q, r.uniform(.0021, .0032), r.uniform(.0017, .0026), r.random() * 3, r.choice(pal)) for q in pts], clay(S_, .15), th=.0017, seg=5, one=True, wob=.28, small=.0010))
    V, F, Cc = [], [], []                                                        # broken shell set on edge, like slates
    for l, n in sf.scatter(22, lambda p, n: .006 < p.z < .090, .0095, 11):
        u = (V3((0, 0, 1)) - n * n.z).normalized(); w = u.cross(n); a = r.uniform(-1.5, 1.5); u, w = u * math.cos(a) + w * math.sin(a), w * math.cos(a) - u * math.sin(a); k = r.uniform(.8, 1.25); o = len(V); lean = n * r.uniform(.0008, .0042); c = r.choice((W, W, '#F0C9B0', '#D9A06A', '#C9D0C6'))
        for e in (-.0007, .0007): V += [l - n * .0008 + (w * -.0040 + u * -.0020) * k + u * e, l - n * .0008 + (w * .0036 + u * -.0024) * k + u * e, l + lean + n * .0008 + (w * .0030 + u * .0044) * k + u * e, l + lean + n * .0014 + (w * -.0024 + u * .0050) * k + u * e]; Cc += [c, c, mix(c, W, .5), W]
        F += [(o + 3, o + 2, o + 1, o), (o + 4, o + 5, o + 6, o + 7)] + [(o + i, o + (i + 1) % 4, o + 4 + (i + 1) % 4, o + 4 + i) for i in range(4)]
    bm = _raw('smS', V, F, clay(W, .45), Cc); b2 = bmesh.new(); b2.from_mesh(bm.data); bmesh.ops.recalc_face_normals(b2, faces=b2.faces); b2.to_mesh(bm.data); b2.free(); T_.append(bm)
    top = C[-1]; bk = V3((-.10, -.30, 1)).normalized()                            # the fringe: sand again, glued into twigs
    for i in range(9):
        a = 2 * PI * i / 9 + r.uniform(-.12, .12); d = V3((math.cos(a), math.sin(a), 0)); b = top + d * .0062 + bk * -.003; L = r.uniform(.029, .038); u = (d * .78 + bk * .90).normalized(); m1 = b + u * L * .5 + d * .0015; e1 = b + u * L + bk * .003; sd = d.cross(bk).normalized()
        sp = lambda t: mix('#E6C68E', r.choice(pal[:6] + [W]), .6); T_.append(keep(tube(f'smF{i}', [b, m1, e1], [.0032, .0027, .0017], clay(S_, .1), seg=5, per=2, col=sp, lump=.0006)))
        for k, s in enumerate((-1, 1, -1)): e = (u + sd * s * r.uniform(.65, .95) + bk * .15).normalized(); f = b.lerp(e1, (.36, .52, .72)[k]) + d * .0008; g = f + e * L * (.52, .44, .30)[k] * r.uniform(.9, 1.1); T_.append(keep(tube(f'smf{i}{k}', [f, f.lerp(g, .55) + bk * .001, g + bk * .002], [.0024, .0021, .0014], clay(S_, .1), seg=4, per=1, col=sp, lump=.0005)))
    cr_ = []                                                                     # and its owner: pink threads, feeling about for supper
    for i in range(11):
        a = 2 * PI * (i + .5) / 11 + r.uniform(-.18, .18); d = V3((math.cos(a), math.sin(a), 0)); sd = V3((-d.y, d.x, 0)); w = r.choice((-1, 1)) * r.uniform(.004, .009); b = top + d * .0034 + bk * .001; f = r.uniform(.85, 1.15); k = i % 4
        q = [b, b + d * .012 * f + bk * .011, b + d * .028 * f + bk * .008 + sd * w * .6] + ([b + d * .040 * f + V3((0, 0, -.014)) - sd * w * .4, b + d * .044 * f + V3((0, 0, -.036 * f)) + sd * w, b + d * .040 * f + V3((0, 0, -.058 * f)) - sd * w * .3] if k == 0 else [b + d * .042 * f + V3((0, 0, -.006)) - sd * w, b + d * .049 * f + V3((0, 0, -.024 * f)) + sd * w * .5, b + d * .057 * f + V3((0, 0, -.030 * f)) + sd * w * 1.4] if k == 1 else [b + d * .043 * f + V3((0, 0, .001)) - sd * w, b + d * .055 * f + V3((0, 0, -.007)) + sd * w * .2, b + d * .062 * f + V3((0, 0, .004)) + sd * w * 1.3] if k == 2 else [b + d * .037 * f + V3((0, 0, -.018)) - sd * w * .5, b + d * .034 * f + V3((0, 0, -.038 * f)) + sd * w])
        cr_.append(keep(tube(f'smC{i}', q, [.0027, .0024, .0021, .0019, .0015, .0011][:len(q)], clay(P, .6), seg=4, per=2, col=lambda t: mix(mix('#F7BCB0', P, ss(0, .3, t)), '#E0607A', ss(.6, 1, t)))))
    cr_.append(keep(ell('smHd', top + bk * .0035, (.0066, .0066, .0056), clay('#F2A08E', .6), sub=1, dents=0))); gl = []
    for i in range(6):
        a = 2 * PI * i / 6 + .4; d = V3((math.cos(a), math.sin(a), 0)); b = top + d * .003 + bk * .006; gl.append((b, b + d * .004 + bk * .010, .0020, '#C9282A'))
        for k in (-1, 1): gl.append((b + bk * .004 + d * .001, b + d * .006 + bk * .009 + d.cross(bk) * k * .0045, .0016, '#E2413A'))
    cr_.append(cones('smGl', gl, clay('#C9282A', .6), sides=3, low=True)); hp = ell('smB', (0, .002, .0010), (.0290, .0270, .0085), clay(S_, .1), sub=4, dents=4, dent=.0016, dr=.012, lump=.0012)
    for v in hp.data.vertices: v.co.z = max(v.co.z, -.0004 + .0004 * r.random())
    paint(hp, lambda p, n: mix(S_, '#E8CB98' if nz(p, 160, 2) > 0 else '#B08A58', abs(nz(p, 160, 2)) * 1.6)); tri(hp, 170); hs = Surf(hp); hg = dabs('smBg', hs, [N(q, r.uniform(.0014, .0024), None, r.random(), r.choice(pal)) for q in hs.scatter(22, lambda p, n: n.z > .2 and p.xy.length > .010, .0055, 7)], clay(S_, .1), th=.0011, seg=5, one=True, small=.001)
    return make('sandMason', {'body': (None, [hp, hg]), 'tube': ((0, .0040, 0), T_), 'crown': (tuple(top), cr_)}, 3500, size=.155, parents={'crown': 'tube'})


# ================================================================ 6 five-bearded rockling
def fiveBeardedRockling():
    Bk, D, L_, P = '#5C3826', '#2F1C18', '#A0683E', '#D9AE86'; m = clay(Bk, .6); r = random.Random(106)
    st = [(-.0900, .0125, .0030, .0022, .0022), (-.0870, .0125, .0088, .0056, .0055), (-.0800, .0128, .0122, .0086, .0088), (-.0690, .0130, .0138, .0112, .0112), (-.0540, .0132, .0138, .0122, .0122), (-.0340, .0130, .0126, .0120, .0122), (-.0080, .0125, .0108, .0112, .0116), (.0200, .0118, .0086, .0100, .0102), (.0480, .0108, .0062, .0084, .0084), (.0700, .0098, .0042, .0066, .0066), (.0800, .0094, .0030, .0054, .0054)]
    def col(y, a, p):
        z = math.sin(a); c = mix(mix(P, L_, ss(-.95, -.45, z)), Bk, ss(-.60, .05, z)); c = mix(c, D, ss(.05, .75, z) * .60); c = mix(c, L_, ss(.12, .42, nz(V3((p.x, p.y * .6, p.z)), 90, 6)) * ss(-.4, .1, z) * .45); return mix(c, '#C98A5C', ss(-.076, -.090, y) * .65)
    bd = keep(loft('rkB', st, m, seg=12, per=3, col=col)); sf = Surf(bd); body = [bd]
    for s in (-1, 1): body.append(keep(tube(f'rkG{s}', [side(sf, s, y, z, .0002) for y, z in ((-.0560, .0215), (-.0535, .0150), (-.0565, .0060))], [.0006, .0013, .0007], clay(D, .5), seg=5, per=2)))
    body.append(dabs('rkL', sf, [S(s, -.0480 + i * .0082, .0168 - .00018 * i, .0024, .0009, .1, '#C98F5A') for s in (-1, 1) for i in range(13)], clay('#C98F5A', .6), th=.0004, one=True, seg=6))
    body.append(keep(tube('rkU', [(-.0112, -.0790, .0100), (-.0080, -.0862, .0106), (0, -.0912, .0108), (.0080, -.0862, .0106), (.0112, -.0790, .0100)], [.0016, .0025, .0029, .0025, .0016], clay('#D08C62', .6), seg=5, per=2)))
    body.append(keep(tube('rkM', [(-.0114, -.0785, .0078), (-.0076, -.0862, .0080), (0, -.0903, .0082), (.0076, -.0862, .0080), (.0114, -.0785, .0078)], [.0007, .0012, .0012, .0012, .0007], clay('#2A1512'), seg=4, per=2))); body.append(keep(tube('rkJ', [(-.0104, -.0775, .0058), (-.0070, -.0845, .0056), (0, -.0884, .0056), (.0070, -.0845, .0056), (.0104, -.0775, .0058)], [.0018, .0025, .0028, .0025, .0018], clay('#E0B08A', .6), seg=5, per=2)))
    wk = clay('#F0B070', .55)                                                     # two whiskers at the nose, two on the lip, one on the chin
    for i, q in enumerate(([(-.0040, -.0880, .0150), (-.0062, -.0960, .0225), (-.0110, -.1040, .0240), (-.0150, -.1090, .0195)], [(.0040, -.0880, .0150), (.0066, -.0960, .0235), (.0112, -.1030, .0265), (.0162, -.1080, .0240)], [(-.0075, -.0880, .0112), (-.0130, -.0960, .0135), (-.0200, -.1010, .0110), (-.0250, -.1020, .0050)], [(.0075, -.0880, .0112), (.0135, -.0955, .0140), (.0205, -.1000, .0125), (.0262, -.1005, .0065)], [(0, -.0860, .0045), (.0006, -.0930, .0010), (.0002, -.1010, .0022), (-.0012, -.1060, .0060)])): body.append(keep(tube(f'rkW{i}', q, [.0019, .0015, .0012, .0008], wk, seg=5, per=2)))
    g = .0238; tn = [(V3((0, -.0520 + i * .0032, g + .0004)), V3((r.uniform(-.0008, .0008), -.0495 + i * .0032, g + (.0110 if i == 0 else .0044 + .0008 * (i % 3)))), .0012 if i else .0017, '#C98A5C') for i in range(11)]; body.append(cones('rkH', tn, clay('#C98A5C', .5), sides=4, blunt=.8))         # a comb of hairs before the real fin
    edge = lambda u, v: mix(mix(D, Bk, .5 + .5 * math.sin(u * 60)), '#C98A5C', ss(.62, 1, v)); ys = [-.0120, .0100, .0320, .0540, .0720]; zt = [cr([s[1] + s[3] for s in st], np.interp(y, [s[0] for s in st], np.linspace(0, 1, len(st)))) for y in ys]; zb = [cr([s[1] - s[4] for s in st], np.interp(y, [s[0] for s in st], np.linspace(0, 1, len(st)))) for y in ys]
    parts = {'body': (None, body)}
    body.append(keep(fin('rkD', [(0, y, z - .001) for y, z in zip(ys, zt)], [(.0008 * (-1) ** i, y + .004, z + h) for i, (y, z, h) in enumerate(zip(ys, zt, (.0070, .0092, .0090, .0084, .0050)))], clay(Bk, .5), edge, rays=17, nv=2, scallop=.10)))
    body.append(keep(fin('rkA', [(0, y, z + .001) for y, z in zip(ys[1:], zb[1:])], [(-.0008 * (-1) ** i, y + .004, z - h) for i, (y, z, h) in enumerate(zip(ys[1:], zb[1:], (.0042, .0062, .0062, .0040)))], clay(Bk, .5), edge, rays=12, nv=1, scallop=.10)))
    parts['tail'] = ((0, .0740, .0096), [keep(fin('rkT', [(0, .0760, .0146), (0, .0790, .0096), (0, .0760, .0046)], [(.0012, .0880, .0190), (.0030, .1000, .0100), (.0012, .0880, .0010)], clay(Bk, .5), lambda u, v: mix(mix(Bk, D, .5 + .5 * math.cos(v * 9)), '#D9985E', ss(.75, 1, v)), rays=6, nv=2))])
    for s, nm in ((-1, 'finL'), (1, 'finR')):
        parts[nm] = ((s * .0125, -.0500, .0120), [keep(fin(f'rkP{s}', [(s * .0125, -.0510, .0165), (s * .0135, -.0495, .0120), (s * .0120, -.0495, .0080)], [(s * .0230, -.0400, .0200), (s * .0290, -.0365, .0095), (s * .0220, -.0385, .0015)], clay(Bk, .5), lambda u, v: mix(mix(Bk, L_, v), '#E0A066', ss(.75, 1, v)), rays=6, nv=2))])
        body.append(keep(tube(f'rkV{s}', [(s * .0060, -.0600, .0040), (s * .0125, -.0640, .0018), (s * .0190, -.0620, .0010)], [.0022, .0018, .0009], clay('#D9A06C', .5), seg=5, per=2)))
    E = [(-.0086, -.0785, .0205), (.0086, -.0785, .0208)]; op, sh = eyes2('rkE', E, .0052, [(-.60, -.72, .40), (.60, -.72, .40)], iris='#D9A24A', lid='#7A4A32', crease='#1E1210', pr=.66, brow=.12); eyeparts(parts, op, sh, (0, -.0740, .0170))
    bendall(parts, Along([(-.030, -.076, .0060), (-.022, -.058, .0010), (-.004, -.040, 0), (.018, -.026, 0), (.030, -.006, 0), (.020, .014, 0), (-.004, .024, 0), (-.026, .034, 0), (-.040, .050, .0008), (-.036, .072, .0030)], -.094))
    return make('fiveBeardedRockling', parts, 3500, size=.150)


# ================================================================ 7 codling
def codling():
    O, D, G, W = '#8E8038', '#544E26', '#D9B24C', '#FBF3DD'; m = clay(O, .5); r = random.Random(107)
    st = [(-.0725, .0212, .0026, .0024, .0020), (-.0700, .0214, .0072, .0056, .0042), (-.0620, .0222, .0122, .0098, .0080), (-.0490, .0225, .0162, .0146, .0130), (-.0350, .0225, .0180, .0176, .0190), (-.0160, .0225, .0180, .0184, .0216), (.0040, .0228, .0150, .0166, .0190), (.0220, .0234, .0104, .0126, .0126), (.0400, .0238, .0062, .0086, .0080), (.0520, .0240, .0038, .0072, .0068), (.0580, .0240, .0026, .0080, .0076)]
    def col(y, a, p):
        z = math.sin(a); c = mix(W, O, ss(-.42, .12, z)); c = mix(c, '#6E6A30', ss(.45, 1, z) * .7); mr = nz(V3((p.x, p.y * .8, p.z)), 78, 5) + .6 * nz(p, 150, 2); return mix(mix(c, D, ss(.05, .36, mr) * ss(-.30, .15, z) * .85), G, ss(-.02, -.34, mr) * ss(-.35, .1, z) * .85)
    bd = keep(loft('cdB', st, m, seg=14, per=3, col=col)); sf = Surf(bd); body = [bd]; it = []
    for s in (-1, 1):
        for i in range(15): it.append(S(s, r.uniform(-.050, .046), r.uniform(.0225, .0400), r.uniform(.0014, .0027), r.uniform(.0012, .0022), r.random() * 3, r.choice((D, '#6B5426', G, '#B98A34', '#6B5426'))))
    for i in range(14): it.append(T(r.uniform(-.008, .008), r.uniform(-.055, .045), r.uniform(.0014, .0025), None, 0, r.choice((D, '#6B5426', G))))
    body.append(dabs('cdS', sf, [x for x in it if (sf.ray(x[0], x[1])[0] - V3(x[0])).length < .31], clay(D, .5), th=.0004, one=True, seg=7))
    for s in (-1, 1):
        ll = [side(sf, s, y, z, .0003) for y, z in ((-.0390, .0325), (-.0280, .0338), (-.0160, .0335), (-.0020, .0300), (.0120, .0262), (.0260, .0248), (.0400, .0244), (.0560, .0242))]; body.append(keep(tube(f'cdL{s}', ll, [.0005, .0008, .0009, .0009, .0009, .0008, .0007, .0005], clay('#FBF0CE', .5), seg=4, per=1)))
        body.append(keep(tube(f'cdG{s}', [side(sf, s, y, z, .0002) for y, z in ((-.0440, .0340), (-.0405, .0280), (-.0390, .0215), (-.0405, .0150), (-.0450, .0095))], [.0005, .0010, .0012, .0010, .0005], clay('#6B6432', .4), seg=4, per=2)))
        body.append(keep(fin(f'cdV{s}', [(s * .0075, -.0400, .0065), (s * .0040, -.0340, .0050)], [(s * .0170, -.0395, .0004), (s * .0090, -.0215, .0004)], clay('#D9C48A', .4), lambda u, v: mix('#B39A54', '#F0E3BC', v), rays=4, nv=1)))
    lp = [(-.0122, -.0540, .0146), (-.0102, -.0650, .0160), (0, -.0722, .0170), (.0102, -.0650, .0160), (.0122, -.0540, .0146)]; body.append(keep(tube('cdU', lp, [.0010, .0018, .0023, .0018, .0010], clay('#D9BC7A', .5), seg=5, per=2))); body.append(keep(ell('cdIn', (0, -.0570, .0150), (.0105, .0110, .0035), clay('#7E3A34', .4), sub=1, dents=0)))
    jw = keep(loft('cdJ', [(-.0692, .0128, .0025, .0018, .0018), (-.0670, .0126, .0076, .0032, .0034), (-.0590, .0118, .0112, .0040, .0052), (-.0480, .0110, .0132, .0046, .0072), (-.0380, .0105, .0130, .0050, .0078)], clay(W, .5), seg=10, per=1, col=lambda y, a, p: mix('#E8D3A0', W, ss(.4, -.3, math.sin(a))) if math.sin(a) < .75 else '#C9786A'))
    jaw = [jw, keep(tube('cdW', [(0, -.0650, .0098), (.0005, -.0685, .0062), (.0003, -.0715, .0036), (-.0004, -.0750, .0030)], [.0017, .0014, .0012, .0008], clay('#E3B868', .5), seg=5, per=2))]
    fc = lambda u, v: mix(mix('#6E6430', '#A99248', .5 + .5 * math.sin(v * 9 + u * 20)), '#EBD79A', ss(.80, 1, v)); F = fishfins('cd', clay(O, .4), {
        '1': ([(0, -.0290, .0395), (0, -.0200, .0400), (0, -.0110, .0392)], [(0, -.0270, .0480), (.0014, -.0165, .0600), (.0012, -.0020, .0440)], fc, 5, 2), '2': ([(0, -.0050, .0385), (0, .0060, .0365), (0, .0170, .0345)], [(0, -.0035, .0480), (-.0014, .0085, .0530), (-.0010, .0235, .0385)], fc, 6, 2),
        '3': ([(0, .0220, .0336), (0, .0310, .0322), (0, .0400, .0312)], [(0, .0240, .0420), (.0012, .0350, .0450), (.0010, .0470, .0350)], fc, 5, 2), 'A1': ([(0, .0030, .0070), (0, .0110, .0088), (0, .0190, .0112)], [(0, .0080, .0010), (0, .0170, .0014), (0, .0250, .0070)], lambda u, v: mix('#C9B36A', '#F0E3BC', v), 5, 1), 'A2': ([(0, .0240, .0126), (0, .0310, .0142), (0, .0390, .0158)], [(0, .0280, .0050), (0, .0360, .0060), (0, .0450, .0125)], lambda u, v: mix('#C9B36A', '#F0E3BC', v), 5, 1),
        'T': ([(0, .0555, .0318), (0, .0580, .0240), (0, .0555, .0164)], [(.0030, .0755, .0400), (.0034, .0735, .0240), (.0030, .0755, .0082)], fc, 7, 2)})
    parts = {'body': (None, body + [F['A1'], F['A2']]), 'jaw': ((0, -.0400, .0130), jaw), 'finD': ((0, .0040, .0370), [F['1'], F['2'], F['3']]), 'tail': ((0, .0530, .0240), [F['T']])}
    for s, nm in ((-1, 'finL'), (1, 'finR')): parts[nm] = ((s * .0172, -.0340, .0220), [keep(fin(f'cdP{s}', [(s * .0172, -.0350, .0265), (s * .0182, -.0335, .0220), (s * .0172, -.0340, .0180)], [(s * .0290, -.0190, .0290), (s * .0345, -.0150, .0190), (s * .0280, -.0190, .0100)], clay(O, .4), lambda u, v: mix('#8E7E3A', '#EBD79A', ss(.2, 1, v)), rays=5, nv=2))])
    E = [(-.0112, -.0560, .0290), (.0112, -.0560, .0293)]; op, sh = eyes2('cdE', E, .0070, [(-.66, -.70, .26), (.66, -.70, .26)], iris='#E9C766', lid='#8A7A3C', crease='#2E2A18', pr=.68, brow=.02); eyeparts(parts, op, sh, (0, -.0500, .0260))
    bendall(parts, Along([(-.007, -.074, .0050), (-.003, -.052, .0010), (0, -.026, 0), (.001, .000, 0), (.006, .024, .0004), (.018, .046, .0020), (.036, .062, .0050)], -.078))
    return make('codling', parts, 3500, size=.150)


# ================================================================ 8 dab
def dab():
    Bk, D, O, W = '#C2965A', '#86632F', '#EF7E22', '#F4E8C8'; m = clay(Bk, .35); r = random.Random(108)
    half = [(0, -.0580), (.0055, -.0572), (.0110, -.0530), (.0180, -.0450), (.0265, -.0330), (.0330, -.0180), (.0350, -.0020), (.0325, .0130), (.0262, .0260), (.0175, .0355), (.0100, .0420), (.0066, .0465), (.0058, .0510), (0, .0520)]
    def col(x, y, s, top):
        if top == -1: return W
        k = nz((x, y, 0), 62, 5) + .5 * nz((x, y, 0), 130, 2); c = mix(Bk, D, ss(.02, .40, k) * .80); c = mix(c, '#E8CB92', ss(-.05, -.38, k) * .85); return mix(c, '#B58C50', ss(.86, 1, s) * .6)
    bd = keep(carapace('dbB', half, .0135, .0035, .0050, m, col, rings=7, p=2.0, q=.75, bl=1.2, cy=-.006, dents=2)); sf = Surf(bd); body = [bd]
    body.append(dabs('dbO', sf, [N(q, r.uniform(.0014, .0023), None, r.random(), O if i % 5 else '#F6B04A') for i, q in enumerate(sf.scatter(30, lambda p, n: n.z > .5 and p.y > -.028, .0080, 6))], clay(O, .5), th=.0006, seg=8, one=True)); body.append(dabs('dbD', sf, [N(q, r.uniform(.0008, .0016), None, 0, r.choice((D, '#6E5230', W))) for q in sf.scatter(44, lambda p, n: n.z > .5 and p.y > -.040, .0048, 9)], clay(D, .35), th=.0004, one=True))
    # the line along its side jumps over the fin in a neat half circle: that is how you know a dab
    body.append(keep(tube('dbL', sf_drop(sf, [(.0010, -.0225), (.0075, -.0205), (.0118, -.0140), (.0105, -.0065), (.0040, -.0025), (.0004, .0040), (0, .0180), (0, .0320), (0, .0470)], .0003), [.0005, .0009, .0010, .0010, .0009, .0009, .0008, .0007, .0005], clay('#7A5A30', .4), seg=4, per=2)))
    body.append(keep(tube('dbG', sf_drop(sf, [(.0190, -.0340), (.0120, -.0255), (.0010, -.0225), (-.0110, -.0245), (-.0200, -.0330)], .0002), [.0007, .0014, .0015, .0013, .0007], clay('#7E5E34', .3), seg=5, per=2)))
    ck = blend('dbH', [B((-.0060, -.0440, .0078), (.0125, .0125, .0072)), B((.0065, -.0400, .0100), (.0110, .0125, .0070)), B((-.0050, -.0540, .0066), (.0082, .0060, .0050))], m, vox=.0014, it=8, dents=0, lump=.0003); paint(ck, lambda p, n: col(p.x, p.y, .5, 1)); body.append(tri(ck, 190)); hs = Surf(ck, bd)
    body.append(keep(tube('dbLp', [hs.near(p)[0] for p in ((-.0175, -.0480, .0050), (-.0135, -.0570, .0060), (-.0060, -.0610, .0068), (.0010, -.0600, .0050))], [.0017, .0027, .0028, .0016], clay('#E2B377', .4), seg=6, per=2)))
    body.append(keep(tube('dbM', [hs.near(p)[0] + V3((0, -.0004, .0003)) for p in ((-.0178, -.0450, .0066), (-.0135, -.0535, .0108), (-.0070, -.0580, .0112), (-.0010, -.0585, .0074))], [.0009, .0017, .0017, .0009], clay('#5E3320'), seg=5, per=2)))    # mouth on the wrong side, and not pleased about it
    rim = [(x, y) for x, y in half if -.047 < y < .044]; parts = {'body': (None, body)}
    for s, nm in ((-1, 'finL'), (1, 'finR')):
        ba = [(s * (x - .0014), y, .0050) for x, y in rim]; tp = []
        for i, (x, y) in enumerate(rim): n = V3((x, (y + .006) * .75, 0)).normalized(); k = .0050 + .0115 * math.sin(PI * min(1, (i + .6) / len(rim))) ** .75; tp.append((s * (x + n.x * k), y + n.y * k + .0040, .0026 + .0032 * math.sin(i * 1.9 + (s > 0) * 1.4)))
        parts[nm] = ((s * .026, -.004, .0050), [keep(fin(f'dbF{s}', ba, tp, clay(Bk, .35), lambda u, v: mix(mix('#B98F52', '#E3C086', .5 + .5 * math.sin(u * 82)), '#EFA050', .8 * ss(.8, 1, v)), rays=17, nv=2, scallop=.13, th=.0013))])
    parts['tail'] = ((0, .0475, .0055), [keep(fin('dbT', [(-.0056, .0490, .0055), (0, .0505, .0062), (.0056, .0490, .0055)], [(-.0140, .0690, .0060), (.0005, .0745, .0095), (.0145, .0685, .0110)], clay(Bk, .35), lambda u, v: mix(mix('#B98F52', '#E3C086', .5 + .5 * math.cos(u * 44)), '#EFA050', .8 * ss(.8, 1, v)), rays=7, nv=2))])
    body.append(keep(fin('dbP', [(-.0035, -.0195, .0175), (.0020, -.0185, .0180)], [(-.0085, -.0035, .0225), (-.0010, .0005, .0245), (.0050, -.0030, .0215)], clay(Bk, .35), lambda u, v: mix('#E3C086', D, .5 + .5 * math.cos(v * 9)), rays=4, nv=2)))
    E = [(-.0035, -.0455, .0185), (.0105, -.0400, .0200)]; R = [.0062, .0068]
    for i, e in enumerate(E): h = ell(f'dbK{i}', V3(e) + V3((0, .0014, -.0026)), (R[i] * 1.20, R[i] * 1.20, R[i] * 1.0), m, sub=3, dents=0); paint(h, lambda p, n: mix(Bk, D, ss(-.1, .35, nz(p, 110)))); body.append(tri(h, 60))
    op, sh = eyes2('dbE', E, R, [(-.35, -.78, .50), (.25, -.82, .50)], iris='#EDBE4E', lid='#B08848', crease='#3A2A18', pr=.60, brow=.30)
    for i, (e, tl) in enumerate(zip(E, (1, -1))): e = V3(e); k = R[i]; op.append(keep(tube(f'dbb{i}', [e + V3((-tl * k * 1.0, -k * .58, k * .78)), e + V3((0, -k * .74, k * .72)), e + V3((tl * k * .95, -k * .70, k * .28))], [k * .20, k * .34, k * .24], clay('#8E6A3A', .3), seg=5, per=2)))
    eyeparts(parts, op, sh, (.0035, -.0400, .0165))
    bendall(parts, Along([(-.004, -.070, .0095), (-.002, -.046, .0045), (0, -.018, .0006), (0, .012, 0), (.002, .038, .0010), (.009, .074, .0045)], -.068))
    return make('dab', parts, 3500, size=.150)


# ================================================================ 9 moon jelly
def moonJelly():
    W, Bl, V_, Pk = '#F1F2F4', '#CFDCEB', '#9A6CC4', '#F6E3E6'; r = random.Random(109); n = 48; zc = .0330
    lobe = lambda a: 1 - .050 * abs(math.cos(4 * a)) ** 6                         # eight shallow notches in the hem
    pt = lambda q, z, a, k: V3((q * (1 + (lobe(a) - 1) * k) * math.cos(a), q * (1 + (lobe(a) - 1) * k) * math.sin(a), zc + z + .0016 * k * math.sin(3 * a + 1)))
    pf = [(.0070, .0270, 0), (.0190, .0264, 0), (.0320, .0242, 0), (.0450, .0196, .1), (.0560, .0134, .4), (.0640, .0066, .8), (.0690, -.0008, 1), (.0686, -.0045, 1)]
    def col(i, j, q): c = mix(W, Bl, ss(.030, .069, q) * .8); return mix(c, '#FFFFFF', .8) if (j % 6 in (0, 3) and 1 < i < 7) else c
    rows = [[pt(q, z, 2 * PI * j / n, k) for j in range(n)] for q, z, k in pf]; bell = [keep(grid('mjB', rows, clay(W, .75), [[col(i, j, pf[i][0]) for j in range(n)] for i in range(len(pf))], cap=(True, False), sz=.03, ref=(0, 0, zc - .01), lump=.0006, dents=2, dent=.0010, dr=.016))]
    un = [(.0676, -.0045, 1), (.0560, .0058, .5), (.0360, .0135, 0), (.0140, .0160, 0)]; bell.append(keep(grid('mjU', [[pt(q, z, 2 * PI * j / 24, k) for j in range(24)] for q, z, k in un], clay(Bl, .7), [[c] * 24 for c in ('#DCE6F2', Bl, '#D9D6EC', '#E6DCEE')], cap=(False, True), sz=.03, ref=(0, 0, .3), lump=.0004, dents=0)))
    sf = Surf(bell[0])
    for i in range(4):                                                           # the four horseshoes, open towards the hem
        a = PI / 4 + i * PI / 2 + r.uniform(-.05, .05); c = V3((math.cos(a), math.sin(a), 0)) * .0205; w = r.uniform(.94, 1.06); q = []
        for k in range(9): b = a + PI + (k - 4) / 4 * 2.25; q.append(sf.ray(c + V3((math.cos(b), math.sin(b), 0)) * .0108 * w + V3((0, 0, .3)), (0, 0, -1))[0] + V3((0, 0, .0004)))
        bell.append(keep(tube(f'mjH{i}', q, [.0020, .0030, .0034, .0036, .0036, .0036, .0034, .0030, .0020], clay(V_, .6), seg=6, per=2, flat=.62, col=lambda t: mix('#B98AD9', V_, ss(0, .25, t) * ss(1, .75, t))))); bell.append(keep(ell(f'mjh{i}', sf.ray(c + V3((0, 0, .3)), (0, 0, -1))[0] - V3((0, 0, .0010)), (.0060, .0060, .0020), clay('#D9C2EA', .6), sub=2, dents=0)))
    fr = []
    for j in range(80): a = 2 * PI * (j + r.uniform(-.2, .2)) / 80; b = pt(.0682, -.0035, a, 1); fr.append((b, b + V3((math.cos(a) * r.uniform(-.0010, .0016), math.sin(a) * r.uniform(-.0010, .0016), -r.uniform(.0060, .0095))), .0011, '#FBFBFF'))
    bell.append(cones('mjF', fr, clay('#FBFBFF', .6), sides=3, low=True)); arms = [keep(ell('mjC', (0, 0, zc + .0120), (.0085, .0085, .0050), clay(Pk, .6), sub=2, dents=0))]
    for i in range(4):                                                           # four frilled lips
        a = i * PI / 2 + r.uniform(-.1, .1); d = V3((math.cos(a), math.sin(a), 0)); sd = V3((-d.y, d.x, 0)); sw = r.uniform(-.006, .006); L = r.uniform(.92, 1.05); ax = [V3((0, 0, zc + .0110)) + d * .0040, V3((0, 0, zc + .0000)) + d * .0140, V3((0, 0, zc - .0110 * L)) + d * .0225 + sd * sw * .5, V3((0, 0, zc - .0220 * L)) + d * .0270 + sd * sw, V3((0, 0, .0002)) + d * .0340 + sd * sw * 1.6]; rows, cols = [], []; nn = 13
        for k in range(nn): t = k / (nn - 1); c = cr(ax, t); w = cr([.0040, .0085, .0092, .0070, .0022], t); f = math.sin(k * PI / 2 + i) * .0036 * ss(0, .25, t); o_ = d * .0011 + V3((0, 0, .0004)); rows.append([c - sd * w + d * f, c - sd * w * .4 - o_, c + sd * w * .4 - o_, c + sd * w - d * f, c + sd * w * .4 + o_, c - sd * w * .4 + o_]); cols.append(['#FFFFFF', Pk, Pk, '#FFFFFF', '#EBCFDC', '#EBCFDC'])
        arms.append(keep(grid(f'mjA{i}', rows, clay(Pk, .6), cols, sz=.006, lump=.0004, dents=0)))
    for o in bell + arms: o['floor'] = .62
    return make('moonJelly', {'bell': ((0, 0, zc + .0100), bell), 'arms': ((0, 0, zc + .0150), arms)}, 3000, size=.140, parents={'arms': 'bell'})


# ================================================================ 10 seal pup
def locks(name, items, mat, k=.40):
    """combed fur: (root, direction, length, width, normal, colour). Each lock is a flat pointed lick of clay that takes its
    light from the skin below, so the coat stays soft and only the outline is tufted."""
    V, F, C, NN = [], [], [], []
    for p, d, L, w, n, c in items:
        n = V3(n).normalized(); d = (V3(d) - n * V3(d).dot(n)).normalized(); s = d.cross(n); o = len(V); lt = mix(c, '#FFFFFF', .30)
        for q, h, ww, t in ((-.08, -.07, .60, .0), (.34, .070, 1.0, .35), (.72, .115, .62, .75)):
            for a in (-1, 1): V.append(p + d * L * q + n * L * h + s * w * ww * a); C.append(mix(c, lt, t)); NN.append((n + s * a * k * ww + d * .25 * t).normalized())
        V.append(p + d * L + n * L * .10); C.append(lt); NN.append((n + d * .35).normalized())
        for i in (0, 2): F += [(o + i, o + i + 1, o + i + 3), (o + i, o + i + 3, o + i + 2)]
        F.append((o + 4, o + 5, o + 6))
    f = F[0]
    if (V[f[1]] - V[f[0]]).cross(V[f[2]] - V[f[0]]).dot(NN[f[0]]) < 0: F = [g[::-1] for g in F]
    o = _raw(name, V, F, mat, C); o.data.normals_split_custom_set_from_vertices([tuple(v) for v in NN]); return o


def sealPup():
    C, Sh, G, Dk = '#FAF3E2', '#E6D8BC', '#8F8886', '#3A3134'; m = clay(C, .12); r = random.Random(110)
    smud = [(V3((-.030, .020, .085)), .030), (V3((.034, .062, .070)), .026), (V3((.012, -.030, .100)), .020), (V3((-.012, .098, .055)), .024), (V3((.052, -.010, .060)), .016)]
    def coat(p, n):
        c = mix(C, Sh, ss(.2, -.7, n.z) * .75 + max(0, nz(p, 34, 2)) * .35)
        for q, w in smud: c = mix(c, G, ss(1.15, .45, (p - q).length / w + .55 * nz(p, 60, 4)) * .86)
        return c
    st = [(-.0980, .0660, .0270, .0230, .0280), (-.0800, .0620, .0400, .0330, .0400), (-.0560, .0560, .0510, .0400, .0480), (-.0250, .0510, .0610, .0460, .0500), (.0150, .0470, .0650, .0450, .0465), (.0550, .0405, .0570, .0375, .0400), (.0880, .0310, .0415, .0275, .0305), (.1120, .0220, .0260, .0180, .0215), (.1270, .0170, .0140, .0110, .0150)]
    bd = keep(loft('spB', st, m, seg=18, per=2, e=.94, lump=.0016, dents=4, dent=.0022, dr=.030)); paint(bd, coat); sf = Surf(bd); body = [bd]
    def comb(sf, pts, L, w, seed, f=None):
        it = []
        for l, n in pts: k = r.uniform(.78, 1.25); d = V3((l.x * 3 + r.uniform(-.35, .35), 1, -.35)) if f is None else f(l); it.append((l, d, L * k, w * k, n, coat(l, n)))
        return it
    body.append(locks('spL', comb(sf, sf.scatter(236, lambda p, n: n.z > -.30 and p.y > -.086 and p.y < .112, .0095, 3, 14000), .0280, .0056, 1), m))
    # chest ruff: hides the joint when it lifts its head
    parts = {'body': (None, body)}; pv = V3((0, -.0800, .0700))
    hd = blend('spH', [B((0, -.1090, .0860), (.0485, .0450, .0420)), B((0, -.1140, .1020), (.0350, .0330, .0250)), B((-.0270, -.1210, .0720), (.0265, .0250, .0235)), B((.0270, -.1210, .0720), (.0265, .0250, .0235)), B((0, -.1440, .0800), (.0165, .0170, .0130)), B((-.0125, -.1545, .0700), (.0158, .0125, .0118)), B((.0125, -.1545, .0700), (.0158, .0125, .0118)), B((0, -.1470, .0590), (.0140, .0120, .0090)), B((0, -.0920, .0760), (.0400, .0320, .0380))], m, vox=.0028, it=5, lump=.0008, dents=1)
    E = [V3((-.0262, -.1440, .0905)), V3((.0262, -.1440, .0905))]
    def face(p, n):
        c = mix(C, Sh, ss(.1, -.8, n.z) * .7 + max(0, nz(p, 40, 2)) * .3); c = mix(c, G, ss(1.1, .4, (p - V3((.010, -.105, .128))).length / .026 + .5 * nz(p, 60, 4)) * .55); e = min((p - q).length for q in E); c = mix(c, '#8E7F76', ss(.0230, .0130, e) * .75)
        for s in (-1, 1): c = mix(c, '#B9A898', ss(.0080, .0020, math.hypot(p.x - s * (.0260 + (.0880 - p.z) * .25), 0)) * ss(.0880, .0800, p.z) * ss(.0600, .0720, p.z) * ss(-.120, -.135, p.y) * .7)                                    # a wet track below each eye
        return mix(c, '#CFC2B2', ss(.026, .012, (p - V3((0, -.166, .072))).length) * .7)
    paint(hd, face); tri(hd, 860); hs = Surf(hd); H = [hd]
    ct = lambda l: V3((l.x * 1.2, l.y + .165, (l.z - .078) * 1.1 + .004)); H.append(locks('spHl', comb(hs, hs.scatter(78, lambda p, n: p.y > -.130 and p.y < -.080 and n.y > -.66 and p.z > .050, .0092, 5, 14000), .0195, .0044, 2, ct), m)); H.append(locks('spTk', [(l, V3((x * 26, -.55, .5)), .0230, .0042, n, mix(C, G, .22)) for x in (-.0075, -.0040, 0, .0035, .0070) for l, n in [hs.ray((x, -.122, .3), (0, 0, -1))]], m))      # a cowlick
    ns = blend('spN', [B((0, -.1690, .0785), (.0092, .0050, .0052)), B((-.0045, -.1685, .0765), (.0052, .0048, .0048)), B((.0045, -.1685, .0765), (.0052, .0048, .0048)), B((0, -.1685, .0735), (.0040, .0040, .0042))], clay(Dk, .8), vox=.0010, it=4, dents=0, lump=.0002); H.append(tri(ns, 150))
    for s in (-1, 1): H.append(keep(ell(f'spNo{s}', (s * .0042, -.1732, .0772), (.0020, .0010, .0027), clay('#0F0B0D', .3), rot=(0, s * .55, 0), sub=1, dents=0)))
    mo = lambda L: [hs.near(p)[0] + V3((0, -.0003, 0)) for p in L]; ln = clay('#6B5650', .3); H.append(keep(tube('spP', mo([(0, -.172, .0715), (0, -.172, .0680), (0, -.170, .0635)]), [.0011, .0011, .0013], ln, seg=5, per=1)))
    for s in (-1, 1): H.append(keep(tube(f'spM{s}', mo([(0, -.170, .0632), (s * .0050, -.170, .0606), (s * .0110, -.168, .0618), (s * .0158, -.164, .0664)]), [.0013, .0014, .0013, .0007], ln, seg=5, per=2)))
    wh, dt = [], []
    for s in (-1, 1):
        for i, (x, z, an, el, L) in enumerate(((.0150, .0755, .35, .30, .040), (.0195, .0715, .15, .05, .046), (.0205, .0665, .05, -.20, .044), (.0170, .0625, .20, -.45, .036), (.0120, .0700, .60, -.10, .034))):
            l = hs.ray((s * x, -.3, z), (0, 1, 0))[0]; d = V3((s * math.cos(an), -math.sin(an), el)).normalized(); wh.append(keep(tube(f'spW{s}{i}', [l - d * .001, l + d * L * .5 + V3((0, -.002, .002)), l + d * L + V3((0, .006, -.007))], [.0012, .0010, .0006], clay('#8C7D74', .5), seg=3, per=2)))
        for x, z in ((.0085, .0745), (.0100, .0680), (.0155, .0690)): dt.append((V3((s * x, -.3, z)), V3((0, 1, 0)), .0013, .0011, 0, '#6B5650'))
        for x, z in ((.0190, .1090), (.0235, .1105)): dt.append((V3((s * x, -.3, z)), V3((0, 1, 0)), .0019, .0015, 0, '#7A6C64'))
        dt.append((V3((s * .3, -.1010, .0860)), V3((-s, 0, 0)), .0022, .0032, 0, '#7A6C64'))
    H += wh; H.append(dabs('spD', hs, dt, clay('#6B5650', .4), th=.0004, seg=6, one=True))
    op, sh = [], []; R = .0142
    for i, (e, s) in enumerate(zip(E, (-1, 1))):
        d = V3((s * .42, -.88, .22)).normalized(); l, n = hs.near(e); c = l - d * R * .42; sd = d.cross(V3((0, 0, 1))).normalized(); u = sd.cross(d)
        op.append(tri(ell(f'spE{i}', c, (R, R, R * 1.06), clay('#140C10', 1.0), sub=3, dents=0, lump=0), 130)); op.append(keep(tube(f'spR{i}', [c + (d * .36 + (sd * math.cos(a) + u * math.sin(a)) * .97) * R for a in [2 * PI * j / 14 for j in range(15)]], R * .12, clay('#4A3D3C', .7), seg=4, per=1)))
        g = lambda x, y, k, nm: keep(ell(nm, c + (d + sd * x + u * y).normalized() * R * .955, R * k, eye_white(), sub=2, dents=0, lump=0)); op += [g(-.36, .50, .24, f'spg{i}'), g(.40, -.36, .12, f'sph{i}')]
        q = [hs.near(c + d * R * .6 + sd * R * x + u * R * y)[0] + d * .0004 for x, y in ((-1.02, -.34), (-.58, .20), (0, .42), (.58, .20), (1.02, -.34))]; sh.append(keep(tube(f'spS{i}', q, [.0010, .0021, .0025, .0021, .0010], clay('#3A2C2C', .5), seg=6, per=3)))
    M = about(pv, (-.30, .05, .05)); turned(H + op + sh, M); parts['head'] = (tuple(pv), H); eyeparts(parts, op, sh, tuple(pv))
    # paws of flippers
    for s, nm in ((-1, 'flipL'), (1, 'flipR')):
        k = V3((s * .0500, -.0420, .0260)); an = s * (.55 + (s > 0) * .10); d = V3((math.sin(an), -math.cos(an), 0)); w = V3((-d.y, d.x, 0)) ; pc = k + d * .030 + V3((s * .008, 0, -.0165)); tz = [pc + d * (.0175 - .0016 * (j - 2) ** 2) + w * (j - 2) * .0085 for j in range(5)]
        fl = blend(nm, [B(k, (.0180, .0190, .0150)), B(k.lerp(pc, .5) + V3((0, 0, .001)), (.0175, .0175, .0110)), B(pc, (.0235, .0205, .0088))] + [B(t - V3((0, 0, .0010)), (.0060, .0085, .0068), rot=(0, 0, an)) for t in tz], m, vox=.0024, it=4, dents=1, lump=.0006)
        for v in fl.data.vertices: v.co.z = max(v.co.z, .0002)
        paint(fl, lambda p, n: mix(coat(p, n), '#C9BBA8', ss(.030, .050, (p - k).length) * .75)); tri(fl, 210); L = [fl]
        L.append(cones(nm + 'c', [(t + d * .0050 + V3((0, 0, .0022)), t + d * .0138 - V3((0, 0, .0010)), .0020, '#6B5D58') for t in tz], clay('#6B5D58', .6), sides=5, blunt=.75)); fs = Surf(fl); L.append(locks(nm + 'l', [(l, d, .0190 * r.uniform(.8, 1.2), .0045, n, coat(l, n)) for l, n in fs.scatter(9, lambda p, n: n.z > .1 and (p - k).length < .030, .0075, 4)], m)); parts[nm] = (tuple(k), L)
    b = V3((0, .1180, .0170)); T_ = []
    for s in (-1, 1):
        an = s * .30; d = V3((math.sin(an), math.cos(an), .10)).normalized(); w = V3((math.cos(an), -math.sin(an), s * -.35)).normalized(); c = b + V3((s * .0080, 0, -.0020)); tp = [c + d * (.040 + .0065 * abs(j - 1.5)) + w * (j - 1.5) * .0115 for j in range(4)]
        fl = blend(f'spT{s}', [B(c, (.0120, .0140, .0095)), B(c + d * .018, (.0150, .0160, .0072))] + [B(c.lerp(t, .72), (.0060, .0145, .0052), rot=(.1, 0, -an - (j - 1.5) * .16)) for j, t in enumerate(tp)], m, vox=.0022, it=3, dents=0, lump=.0005)
        for v in fl.data.vertices: v.co.z = max(v.co.z, .0002)
        paint(fl, lambda p, n: mix(coat(p, n), '#BFB1A0', ss(.128, .150, p.y) * .8)); T_.append(tri(fl, 170))
    T_.append(tri(ell('spTl', b + V3((0, .0110, .0085)), (.0075, .0125, .0055), m, rot=(.15, 0, 0), sub=3, dents=0), 60)); parts['tail'] = (tuple(b), T_)
    for o in body + H + T_: o['floor'] = .46
    return make('sealPup', parts, 6000, size=.320, ao=.05, parents={'eyes_open': 'head', 'eyes_shut': 'head'})


ALL = [hermitCrab, beadletAnemone, commonLimpet, lugworm, sandMason, fiveBeardedRockling, codling, dab, moonJelly, sealPup]
if __name__ == '__main__':
    want = [w for w in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if w not in ('--count', '--draft')]
    export('xnewcomers' if want or '--draft' in sys.argv else 'newcomers', [f() for f in ALL if not want or f.__name__ in want])
