"""Hair and faces for the keeper, chosen at the mirror.  Pack `faces`.

  tools/blender.sh art/faces.py                       everything -> public/models/faces.glb
  tools/blender.sh art/faces.py hairBob faceBeard     just those -> public/models/xfaces.glb (scratch, delete after)

Game units, facing -Y, in the space of the keeper's `head` as the hats in wardrobe.py: 0,0,0 is the joint the head turns
about, the skull is an egg of .345 .315 .325 round (0, -.02, .30), eyes at z .30, mouth at z .155. Hang on `head` untouched.

Hair is rolled in sausages of clay, laid from the crown and pressed together (a distance field, see Clay in shore.py), then
cut level at z .40 into `top`, which a hat replaces, and `low`, which shows under it. Both halves keep the shading of the
uncut piece, so the cut cannot be seen; `low` has a lid for when it is worn alone. At the cut no hair may be further out
than .41 or it would come through the brim of the wool hat.
Hair, whiskers and brows are HAIR and nothing but HAIR, lighter or darker: the game dyes everything of that hue.
"""
import shore, year
from shore import *
from year import on, lift, disc, soft, press, bow, pinned
import wardrobe as W
from wardrobe import ball, dk, lt, seen

ONLY = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
REG = {}
def prop(fn): REG[fn.__name__] = fn; return fn

HAIR, CUT = '#5A3520', .40
BRASS, GOLD, TEAL, MUSTARD, BRICK, NAVY, CREAM = '#CFAE3E', '#EBC944', '#2F9C93', '#E3BF38', '#C6383A', '#2B3F63', '#F2E9CF'
TAU, PI = 2 * math.pi, math.pi
SK, SR = Vector((0, -.02, .30)), Vector((.345, .315, .325))


# ---------------------------------------------------------------- the wearer, standing in while shadows are baked
STAND = {}
def wearer():
    W.wearer(); fr = lambda o: o.name.startswith('hair') and o.name[4:5].isdigit(); L_ = W.STAND['head']; body = W.STAND['neck']
    crop = [o for o in L_ if o.name.startswith('hair') and not fr(o)]; extra = [body[-1]]; body = body[:-1]
    for o in crop + extra: bpy.data.objects.remove(o)
    L_ = [o for o in L_ if o not in crop]
    for o in body: o.data.transform(Matrix.Translation((0, 0, -.1)))
    STAND.update(head=[o for o in L_ if not fr(o)], fringe=[o for o in L_ if fr(o)], body=body); W.STAND.clear()
    for o in sum(STAND.values(), []): o.hide_render = True
def _ao(objs, dist):
    n = objs[0].name.strip('~'); st = STAND['head'] + (STAND['fringe'] if not n.startswith('hairBald') else []) + (STAND['body'] if n.startswith('hair') else [])
    for o in st: o.hide_render = False
    _ao1(objs, dist)
    for o in st: o.hide_render = True
_ao1, K._ao = K._ao, _ao


# ---------------------------------------------------------------- finding places on the head
def S(a, t, h=0.0):
    """a: degrees round the head, 0 the nose, 90 the ear at +x, 180 the back. t: degrees down from the top. h: out from the skin"""
    a, t = math.radians(a), math.radians(t); d = Vector((math.sin(t) * math.sin(a), -math.sin(t) * math.cos(a), math.cos(t))); p = Vector(x * y for x, y in zip(d, SR)); n = Vector(x / y for x, y in zip(d, SR)).normalized(); return SK + p + n * h
def D(a, z, h=0.0):
    """the same, but hanging: at height z, straight below the widest part of the head"""
    a = math.radians(a); d = Vector((math.sin(a), -math.cos(a), 0)); r = 1 / math.sqrt((d.x / SR.x) ** 2 + (d.y / SR.y) ** 2); return SK + d * (r + h) + Z * (z - SK.z)
def spread(P, R, per):
    q = pinned([Vector(p) for p in P], per); w = pinned([Vector((r, 0, 0)) for r in R], per); return q, [max(.004, v.x) for v in w]
def egg(P, r): q = (P - np.array(SK, np.float32)) / np.array(r, np.float32); a = np.sqrt((q * q).sum(1)) + 1e-6; b = np.sqrt(((q / np.array(r, np.float32)) ** 2).sum(1)) + 1e-6; return a * (a - 1) / b


# ---------------------------------------------------------------- hair
class Mop(Clay):
    def __init__(s, n, warp=.006, k=.011): super().__init__(n, warp=warp, wf=4, k=k)
    def cap(s, h, line, k=.03, over=None):
        """a layer h thick over the skull, down to the hairline [(degrees, z), ...]; signed degrees if any is negative. over: the same, the upper edge"""
        r = [x + h for x in SR]; sg = any(a < 0 for a, _ in line); A_, Z_ = zip(*line)
        def f(P):
            d = egg(P, r); az = np.degrees(np.arctan2(P[:, 0], -(P[:, 1] - SK.y))); az = az if sg else np.abs(az)
            for e in [np.interp(az, A_, Z_) - P[:, 2]] + ([P[:, 2] - np.interp(np.abs(az), *zip(*over))] if over else []): w = np.maximum(k - np.abs(d - e), 0) / k; d = np.maximum(d, e) + w * w * k * .25
            return d
        return s._op(f, [SK[i] - r[i] for i in range(3)], [SK[i] + r[i] for i in range(3)], None, HAIR)
    def roll(s, P, R, k=None, per=3): q, w = spread(P, R if isinstance(R, (list, tuple)) else [R] * len(P), per); return s.log(q, w, HAIR, k=k)
    def part(s, P, r=.030, deep=.020):
        """a line drawn with the end of the comb"""
        q, _ = spread(P, [r] * len(P), 4); q, n = s.land(q); return s.log((q + n * (r - deep)).astype(np.float32), r, None, k=.012, sub=True)
    def ears(s):
        """stuffing, where the ears would come through"""
        for x in (-1, 1): s.ball((x * .352, .018, .272), (.078, .088, .112), HAIR, k=.03)
    def chop(s, z): return s.plane(lambda P: P[:, 2] - z, (-2, -2, -2), (2, 2, z), k=.022)

    def mesh(s, tris, cut=CUT, cell=.0125, lump=.005, lf=5.0, fine=.002, ff=17.0, inside=.022, hide=None, lid=True):
        """[top, low], or [all of it] without a cut"""
        V, F = s.grid(cell, lump, lf, fine, ff); keep = ~(egg(V, [x - inside for x in SR]) < 0)[F].all(1)
        if hide: keep &= ~hide(V)[F].all(1)
        me = bpy.data.meshes.new('t'); me.from_pydata((V * U).tolist(), [], F[keep].tolist()); me.update(); o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o)
        for q in bpy.context.selected_objects: q.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o; t = K._tris(o)
        if t > tris: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris / t; bpy.ops.object.modifier_apply(modifier='d')
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        if cut: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, cut * U), plane_no=(0, 0, 1), dist=2e-5)
        bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update(); P = np.array([tuple(v.co / U) for v in bm.verts], np.float32); bm.normal_update(); fn = np.array([tuple(v.normal) for v in bm.verts], np.float32)
        N = s.grad(P, cell); e = .02; g = np.stack([pn(P + np.eye(3, dtype=np.float32)[i] * e, lf, s.off) - pn(P - np.eye(3, dtype=np.float32)[i] * e, lf, s.off) for i in range(3)], 1) / (2 * e) * lump; N = N + g; N /= np.linalg.norm(N, axis=1)[:, None]; bad = (N * fn).sum(1) < .2; N[bad] = fn[bad]
        kv = s.curve(P, N, .03); sh = 1 + .20 * ns(.04, .20, kv) - .50 * ns(-.01, -.26, kv); base = np.array(lin(HAIR), np.float32)[:3]; T_ = [[tuple(v.index for v in f.verts) for f in bm.faces if not cut or (f.calc_center_median().z > cut * U) == up] for up in ((True, False) if cut else (True,))]; bm.free(); bpy.data.objects.remove(o); out = []
        for i, tr in enumerate(T_):
            if not tr: out.append(None); continue
            ids = sorted({v for f in tr for v in f}); new = {v: j for j, v in enumerate(ids)}; vs = [Vector(P[v]) for v in ids]; nn = [Vector(N[v]) for v in ids]; col = [(tuple(float(x) for x in base * sh[v]), .1) for v in ids]; fs = [tuple(new[v] for v in f) for f in tr]
            if cut and i == 1 and lid:                  # close it inward where the top was
                E_ = {(f[j], f[(j + 1) % 3]) for f in tr for j in range(3)}; ed = [(a, b) for a, b in E_ if (b, a) not in E_ and abs(P[a][2] - cut) < 1e-3 and abs(P[b][2] - cut) < 1e-3]; at = {}
                for v in {v for q in ed for v in q}:
                    p = Vector(P[v]); c = Vector((SK.x, SK.y, p.z)); at[v] = len(vs); vs += [p, c + (p - c) * .80 + Z * .012]; nn += [(Vector(N[v]) + Z * 1.6).normalized(), Z.copy()]; col += [(tuple(float(x) for x in base * .8), .1)] * 2
                fs += [f for a, b in ed for f in ((at[b], at[a], at[a] + 1), (at[b], at[a] + 1, at[b] + 1))]
            out.append(mesh(f'{s.n}{"tl"[i] if cut else ""}', vs, fs, col, None, nn))
        return out


def hair(C, tris, extra_top=(), extra_low=(), check=True, **k):
    t, l = C.mesh(tris, **k); P = {'top': [o for o in [t, *extra_top] if o], 'low': [o for o in [l, *extra_low] if o]}; objs = P['top'] + P['low']
    if check: seen(C.n, objs)
    w = max((math.hypot(v.co.x * .97, v.co.y - .002) / U for o in P['low'] for v in o.data.vertices if v.co.z > .0395), default=0); print(f'NOTE {C.n} top {sum(map(K._tris, P["top"]))} low {sum(map(K._tris, P["low"]))} width at the cut {w:.3f}')
    return A(C.n, {k: (None, v) for k, v in P.items() if v})


def halves(n, T, L_, tt, tl, **k):
    """lumpy hair is not cut: `low` is its own round shapes, and the join is one more crease"""
    t, = T.mesh(tt, cut=None, **k); l, = L_.mesh(tl, cut=None, **k); seen(n, [t, l]); w = max((math.hypot(v.co.x * .97, v.co.y - .002) / U for v in l.data.vertices if v.co.z > .0365), default=0); print(f'NOTE {n} top {K._tris(t)} low {K._tris(l)} width under the brim {w:.3f}'); return A(n, {'top': (None, [t]), 'low': (None, [l])})


@prop
def hairCrop(n):
    """today's mop, and nobody has sat a hat on it"""
    C = Mop(n); C.cap(.040, [(0, .44), (45, .43), (70, .39), (90, .375), (120, .345), (180, .335)]); R = C.R
    for i in range(12):
        a = i * 30 + R.uniform(-5, 5) + 8; fr = max(0, math.cos(math.radians(a))); e = 82 - 20 * fr; w = R.uniform(.070, .086) - .006 * fr; C.roll([S(a - 40, 8, .042), S(a - 18, 32, .052), S(a, e - 22, .056 - .010 * fr), S(a + 13, e, .050 + .03 * (i % 3 == 0)), S(a + 19, e + 9, .030 + .06 * (i % 3 == 0))], [.050, w, w, .055, .016])
    for i in range(5): a = i * 72 + 20; C.roll([S(a - 60, 5, .07), S(a - 20, 22, .115), S(a + 8, 42, .110), S(a + 22, 54, .10)], [.045, .066, .056, .014])
    for a, t, h, l in ((-30, 9, .10, .13), (110, 11, .10, .11), (215, 12, .09, .12)): p = S(a, t, h); C.roll([p - Z * .05, p + Z * .04, p + Z * l + Vector((.35 * p.x + .02, .4 * (p.y + .02), 0))], [.048, .038, .012])
    return A(n, {'top': (None, C.mesh(1900, cut=None))})


@prop
def hairShort(n):
    """combed for an interview, and kept that way"""
    C = Mop(n); C.cap(.026, [(-180, .10), (-140, .12), (-112, .17), (-104, .33), (-90, .372), (-80, .36), (-76, .24), (-68, .24), (-62, .40), (-45, .435), (45, .435), (62, .40), (68, .24), (76, .24), (80, .36), (90, .372), (104, .33), (112, .17), (140, .12), (180, .10)])
    Q = [S(-40, 64, .02), S(-46, 42, .02), S(-64, 22, .02), S(-150, 14, .02)]
    for i, (a, t, b, u, w, h) in enumerate(((-38, 60, 48, 66, .056, .046), (-38, 50, 66, 66, .056, .038), (-40, 38, 82, 66, .054, .030), (-44, 27, 98, 64, .054, .026), (-60, 17, 118, 62, .052, .024))):        # over from the parting
        C.roll([S(a + 6, t, .010), S(a + (b - a) * .35, t * .80 + 2, h), S(a + (b - a) * .72, (t + u) * .46, h * .9), S(b, u, .012)], [.030, w, w, .026])
    for a, t, b, u in ((-50, 52, -66, 66), (-60, 38, -88, 66), (-78, 26, -112, 64), (-120, 18, -136, 62), (180, 18, -160, 62), (150, 20, 172, 62), (130, 24, 146, 62)): C.roll([S(a, t, .004), S((a + b) / 2 if abs(a - b) < 180 else 190, (t + u) / 2, .018), S(b, u, .006)], [.030, .052, .030])
    for a in range(112, 249, 17): C.roll([S(a, 62, .0), S(a, 84, .008), S(a, 104, .004), S(a, 118 + 4 * (a % 2), -.012)], [.034, .046, .044, .022])
    for s in (-1, 1): C.roll([S(s * 72, 74, .0), S(s * 72, 90, .004), S(s * 71, 101, -.004)], [.034, .034, .018])
    C.part(Q); return hair(C, 1650)


def mane(C, end, span, h=.045, w=.074, step=17, part=-34, back=None):
    """locks from a side parting, over the head and down to where end(a) says"""
    q = lambda s: S(part - s * 40, 60 - 50 * s, .018); L_ = []
    for side in (1, -1):
        a = span if side > 0 else -span; n = round((180 - span) / step) + (side > 0)
        for i in range(n): L_.append(((a + side * step * i), side))
    for a, side in L_:
        s = min(1, abs(a - part * .4) / 150); p0 = q(s); m = lambda f, t: S(part - s * 40 + ((a - (part - s * 40)) % 360 - (360 if side < 0 else 0)) * f, t, h)
        C.roll([p0, m(.42, 40 - 14 * s), m(.80, 60 - 8 * s), S(a, 72, .006), *end(a)], [.030, w * .96, w * 1.02, .048, *[w * k for k in (1.02, 1.0, .9)][:len(end(a))]])


@prop
def hairBob(n):
    """cut round a pudding basin by somebody with a steady hand"""
    C = Mop(n); C.cap(.040, [(0, .44), (40, .435), (54, .41), (60, .24), (66, .16), (180, .12)]); C.ears()
    mane(C, lambda a: [D(a, .20, .052), D(a, .09, .058), D(a, -.02, .030)], 66, h=.038, w=.068, step=19)
    for a, u in ((14, 62), (40, 64)): C.roll([S(-34, 58, .016), S(-8 + a * .3, 50, .044), S(a, u - 6, .046), S(a + 22, u + 6, .034), D(66, .33, .035)], [.034, .062, .062, .050, .040])
    C.roll([S(-36, 58, .014), S(-50, 58, .040), S(-62, 68, .040), D(-66, .33, .035)], [.030, .055, .055, .040]); C.chop(.035); C.part([S(-34, 63, .02), S(-40, 40, .02), S(-60, 20, .02), S(-120, 10, .02)], r=.028, deep=.022); return hair(C, 1880)


@prop
def hairLong(n):
    """three winters of it"""
    C = Mop(n); C.cap(.036, [(0, .44), (40, .435), (58, .41), (70, .36), (92, .365), (102, .30), (108, .10), (180, .06)])
    for a, u in ((16, 62), (44, 62)): C.roll([S(-34, 58, .016), S(-6 + a * .3, 50, .040), S(a, u - 6, .042), S(a + 24, u + 4, .036), S(92, 74, .022), S(108, 88, .030)], [.034, .060, .060, .054, .050, .034])
    C.roll([S(-36, 58, .014), S(-52, 58, .036), S(-72, 66, .040), S(-92, 74, .022), S(-108, 88, .030)], [.030, .054, .056, .050, .034]); q = lambda s: S(-34 - s * 60, 58 - 48 * s, .018)
    for i, a in enumerate((108, 126, 145, 164, 183, 202, 221, 240, 256)):                    # over the coat, in a fan
        f = (a - 182) / 74; wv = .020 * (-1) ** i; m = S(a, 68, .018); z1 = -.40 + .10 * f * f + .035 * (-1) ** i; w = .070
        C.roll([q(1 - .35 * abs(f)), S(a + (12 if f > 0 else -12) * 0, 40, .036), m, D(a, .24, .036), D(a, .07, .050 + .012 * (i % 2)), (-.335 * f + wv, .360 - .06 * f * f, -.12), (-.355 * f - wv, .420 - .05 * f * f, -.28), (-.33 * f + wv, .425 - .04 * f * f, z1)], [.034, w * .9, w * .80, w, w, w * .98, w * .8, .018])
    C.roll([S(88, 70, .022), D(98, .28, .046), D(90, .12, .058), (.375, -.150, -.03), (.330, -.300, -.16), (.285, -.375, -.30), (.225, -.415, -.40)], [.040, .054, .058, .060, .058, .046, .014])
    C.part([S(-34, 63, .02), S(-40, 40, .02), S(-60, 20, .02), S(-120, 10, .02)], r=.028, deep=.022); return hair(C, 1980)


def cork(C, pts, r, w, turns=2.0, a0=0.0, flip=1):
    """a ringlet along a path: r how wide it winds, w how fat it is"""
    P = pinned([Vector(p) for p in pts], 4); L_ = [0]; m = int(turns * 7); q = []
    for a, b in zip(P, P[1:]): L_.append(L_[-1] + (b - a).length)
    u, v, d = frame(P[1] - P[0])
    for i in range(m + 1):
        t = i / m; s = t * L_[-1]; j = max(0, min(len(P) - 2, next((j for j in range(1, len(P)) if L_[j] >= s), 1) - 1)); d2 = (P[j + 1] - P[j]).normalized(); u = (d.rotation_difference(d2) @ u).normalized(); d = d2; v = d.cross(u); a = a0 + flip * TAU * turns * t
        q.append(P[j].lerp(P[j + 1], (s - L_[j]) / max(1e-6, L_[j + 1] - L_[j])) + (u * math.cos(a) + v * math.sin(a)) * r * (1 - .3 * t ** 3))
    C.log(q, [w * (1 - .55 * max(0, i / m - .75) / .25) * (.7 + .3 * min(1, i / 2)) for i in range(m + 1)], HAIR, k=.008)


@prop
def hairCurls(n):
    """wet weather made these"""
    C, B = Mop(n), Mop(n + 'l'); C.cap(.050, [(0, .45), (45, .445), (62, .41), (72, .36), (180, .36)]); B.cap(.040, [(0, .5), (66, .5), (74, .33), (100, .18), (180, .12)], over=[(0, .40), (180, .40)]); B.ears(); R = C.R
    for i in range(11): a = i * 360 / 11 + 6; f = max(0, math.cos(math.radians(a))); t = 74 - 13 * f; cork(C, [S(a - 34, 20, .050), S(a - 14, 42, .066), S(a, t - 12, .064 - .012 * f), S(a + 5, t + 3, .050)], .029, .058, 2.7, a0=i * 2.1, flip=(-1) ** i)
    for i in range(4): a = i * 90 + 30; cork(C, [S(a - 80, 4, .085), S(a - 30, 20, .120), S(a, 42, .125)], .028, .056, 2.2, a0=i * 1.3, flip=(-1) ** i)
    for i, a in enumerate((72, 98, 123, 147, 170, 193, 216, 240, 264, 288)): e = .015 + .055 * (i % 2); cork(B, [D(a, .335, .040), D(a, .19, .062), D(a, e, .078)], .042, .050, 1.75, a0=i * 1.7, flip=(-1) ** (i > 4))
    return halves(n, C, B, 1300, 1150)


@prop
def hairAfro(n):
    """has its own weather"""
    C, B = Mop(n, k=.030), Mop(n + 'l', k=.030); c = Vector((0, .085, .50)); E_ = Vector((.43, .37, .37)); C.cap(.060, [(0, .45), (50, .44), (66, .40), (180, .34)]); C.ball(c, tuple(E_), HAIR, k=.05); N_ = 54; g = PI * (3 - math.sqrt(5)); R = C.R
    B.cap(.050, [(0, .5), (66, .5), (76, .30), (100, .18), (180, .11)], over=[(0, .39), (180, .39)]); B.ears()
    for i in range(N_):
        z = 1 - 2 * (i + .5) / N_; r = math.sqrt(1 - z * z); d = Vector((r * math.cos(g * i), r * math.sin(g * i), z)); p = c + Vector(x * y for x, y in zip(d, E_))
        if p.z < .345 or (p.y < -.05 and p.z < .47): continue
        C.ball(p, R.uniform(.092, .126), HAIR, k=.034)
    for i, a in enumerate((75, 97, 121, 146, 171, 196, 221, 246, 270, 286)):      # the puffs under a hat
        B.ball(D(a, .262 - .045 * (i % 2), .058), (.112, .112, .108), HAIR, k=.030)
        if 90 < a < 270: B.ball(D(a + 11, .120, .030), .094, HAIR, k=.030)
    for a in (-52, -34, -15, 5, 24, 43): C.ball(S(a, 58 + 3 * math.cos(a), .052), R.uniform(.070, .082), HAIR, k=.028)
    for s in (-1, 1): [C.ball(D(s * a, z, h), r, HAIR, k=.034) for a, z, h, r in ((68, .455, .075, .095), (84, .405, .095, .108), (112, .400, .105, .110))]
    return halves(n, C, B, 1450, 1000)


@prop
def hairBun(n):
    """out of the way, all of it, all day"""
    C = Mop(n); C.cap(.026, [(0, .44), (45, .43), (64, .40), (72, .30), (78, .36), (92, .37), (104, .32), (112, .17), (140, .11), (180, .10)]); B = S(180, 24, .02); ax = Vector((0, .42, .90)).normalized()
    for a, t in ((-6, 64), (18, 65), (-30, 65), (42, 65), (-54, 66), (66, 70), (-78, 70)): C.roll([S(a, t, .004), S(a, t * .72, .024), S(a * 1.25, t * .38, .026), B], [.028, .054, .048, .034])
    for a in (84, 104, 122, 140, 160, 180, 200, 220, 238, 256, 276): t = 74 if a in (84, 276) else 92 if a in (104, 256) else 116; C.roll([S(a, t, -.004), S(a, t * .74, .018), S(a + (180 - a) * .25, t * .46, .024), B], [.024, .052, .050, .034])
    o = B + ax * .015; u, v, _ = frame(ax)
    for r, h, w, a0 in ((.100, .055, .068, 0), (.062, .135, .060, 1.4)): C.log([o + ax * (h + .03 * i / 12) + (u * math.cos(a0 + TAU * i / 12) + v * math.sin(a0 + TAU * i / 12)) * r for i in range(13)], w, HAIR, k=.012)
    C.ball(o + ax * .185, (.050, .050, .042), HAIR, k=.012)
    for s in (-1, 1): C.roll([S(s * 70, 70, .012), D(s * 71, .28, .012), D(s * 69, .20, .022), D(s * 73, .145, .036)], [.026, .024, .020, .008])
    b = Bag(n + 'p'); BR = (BRASS, .7); p, q = o + ax * .105 + Vector((-.215, -.075, .055)), o + ax * .085 + Vector((.200, .070, -.055)); b.tube([p, q], [.016, .013], BR, seg=6, per=2, tip=1.6); ball(b, p + (p - q).normalized() * .02, .040, BR, S=8, K=5, rough=.02, top=lt(BR, .25)); return hair(C, 1780, [b.obj()])


def plait(C, P, w, n, s=1, k=.010):
    """fat pieces laid over each other, left and right in turn"""
    q = pinned([Vector(p) for p in P], 6); L_ = [0]
    for a, b in zip(q, q[1:]): L_.append(L_[-1] + (b - a).length)
    def at(t): t *= L_[-1]; i = max(0, min(len(q) - 2, next((j for j in range(1, len(q)) if L_[j] >= t), len(q) - 1) - 1)); return q[i].lerp(q[i + 1], (t - L_[i]) / max(1e-6, L_[i + 1] - L_[i]))
    for i in range(n):
        t = (i + .3) / n; p, d = at(t), (at(min(1, t + .05)) - at(max(0, t - .05))).normalized(); o = Vector((p.x * .5, p.y + .0, 0)).normalized(); o = (o - d * o.dot(d)).normalized(); x = d.cross(o); sd = s * (-1) ** i; r = w * (1 - .16 * t)
        C.log([p - d * r * .75 + x * sd * r * .95 + o * r * .05, p + x * sd * r * .55 + o * r * .32, p + d * r * .85 - x * sd * r * .45 + o * r * .10], [r * .56, r * .74, r * .50], HAIR, k=k)
    return at(1), (at(1) - at(.95)).normalized()


@prop
def hairPlaits(n):
    """done by herself, or himself, without a glass"""
    C = Mop(n); C.cap(.030, [(0, .44), (45, .43), (62, .40), (72, .34), (92, .365), (104, .30), (112, .14), (180, .08)]); b = Bag(n + 'r'); T1 = (TEAL, .15)
    for s in (-1, 1):
        for i, (a, t, e, u) in enumerate(((6, 60, 66, 70), (5, 44, 84, 74), (7, 27, 103, 80), (14, 12, 124, 84), (100, 10, 146, 90))): C.roll([S(s * a, t, .006), S(s * (a + (e - a) * .4), t + (u - t) * .30, .036), S(s * (a + (e - a) * .8), t + (u - t) * .72, .036), D(s * (104 + 3 * i), .27 - .010 * i, .026)], [.032, .060, .058, .036])
        for a in (140, 162): C.roll([S(s * (a + 14), 50, .006), S(s * a, 84, .022), S(s * (a - 14), 104, .022), D(s * 112, .17, .030)], [.030, .056, .054, .036])
        P = [D(s * 107, .235, .040), D(s * 100, .13, .075), (s * .385, -.12, .0), (s * .345, -.27, -.13), (s * .285, -.375, -.30)]; e, d = plait(C, P, .084, 9, s); C.roll([e - d * .02, e + d * .06, e + d * .135 + Vector((s * .02, -.01, 0))], [.040, .056, .016], k=.008)
        c = e + d * .015; u, v, d = frame(d); b.tube([c + (u * math.cos(TAU * j / 8) + v * math.sin(TAU * j / 8)) * .060 for j in range(9)], .024, T1, seg=5, per=1, caps=(0, 0)); f = on(c + Vector((0, -.080, .012)), (s * .25, -1, .45))
        for m in (-1, 1): b.tube([f(0, 0, 0), f(m * .060, .036, .012), f(m * .118, .018, .004), f(m * .062, -.022, .006), f(0, 0, .004)], [.018, .032, .036, .030, .016], T1, seg=6, per=1, flat=.62, up=(0, -1, .4), caps=(0, 0)); b.tube([f(0, 0, 0), f(m * .036, -.056, .004), f(m * .052, -.112, -.008)], [.018, .028, .032], dk(T1, .2), seg=5, per=1, flat=.45, up=(0, -1, .4), tip=.2)
        ball(b, f(0, 0, .012), (.026, .024, .026), lt(T1, .15), S=6, K=4, rough=.03)
    C.part([S(0, 66, .02), S(0, 40, .02), S(0, 12, .02), S(180, 14, .02), S(180, 36, .02)], r=.026, deep=.022); return hair(C, 1480, extra_low=[b.obj()])


@prop
def hairBald(n):
    """what is left, combed with care"""
    C = Mop(n); ov = [(0, .30), (70, .30), (80, .372), (180, .372)]; C.cap(.026, [(0, .5), (76, .5), (78, .34), (100, .34), (107, .20), (120, .13), (180, .11)], over=ov); R = C.R
    for s in (-1, 1):
        for a, z, l, dz, w, h in ((80, .365, 20, .012, .040, .022), (98, .345, 24, -.02, .052, .042), (122, .335, 24, -.03, .054, .036), (148, .33, 24, -.03, .054, .034), (108, .245, 22, -.05, .050, .034), (132, .225, 24, -.05, .054, .036), (158, .215, 24, -.05, .054, .034), (120, .145, 20, -.03, .040, .014), (146, .125, 22, -.03, .042, .010)):
            C.roll([D(s * (a - l * .55), z + .018, .002), D(s * (a - .1 * l), z + .010, h * (1 if z > .2 else .4) - .0), D(s * (a + l * .5), z + dz, h * (1 if z > .2 else 0)), D(s * (a + l), z + dz * 1.9, h * .5 - .02 * (z < .2))], [.020, w, w * .92, .016])
        C.roll([D(s * 92, .37, .020), D(s * 101, .395, .070), D(s * 108, .385, .115)], [.034, .032, .012])      # and one that is not combed
    o, = C.mesh(1500, cut=None); seen(n, [o]); return A(n, {'low': (None, [o])})


HAIRS = tuple(REG)


# ================================================================ faces
def face():
    """the bare face as a surface to press things onto"""
    return Skin(STAND['head'])
def whiskers(C, tris, cell=.0095, **k): o, = C.mesh(tris, cut=None, cell=cell, lump=.004, lf=7, fine=.0015, inside=.016, **k); return o
def done(n, *objs, check=True):
    objs = [o.obj() if isinstance(o, Bag) else o for o in objs]; check and seen(n, [o for o in objs if o.data.materials[0]['kind'] != 'glass']); return A(n, {'body': (None, objs)})


def rim(o, w, h, sq, N=16):
    """a point on the frame of a glass, round when sq is 1 and square when it is small"""
    return [o(w * math.copysign(abs(math.cos(a)) ** sq, math.cos(a)), h * math.copysign(abs(math.sin(a)) ** sq, math.sin(a))) for a in [TAU * (i + .5) / N for i in range(N + 1)]]
def arms(b, x, y, z, r, col, flat=1.0):
    for s in (-1, 1): b.tube([(s * x, y, z), (s * (x + .085), y + .085, z + .012), (s * .368, -.12, z + .022), (s * .378, .03, z + .024), (s * .372, .085, z - .01), (s * .362, .105, z - .07)], r, col, seg=5, per=1, flat=flat, up=(s, 0, 0))


@prop
def faceGlasses(n):
    """round, brass, mended once"""
    b = Bag(n); BR = (BRASS, .75)
    for s in (-1, 1):
        o = on((s * .134, -.366, .290), (s * .24, -1, .06)); b.tube(rim(o, .094, .094, 1, 16), .0175, BR, seg=6, per=1, caps=(0, 0))
    b.tube([(-.050, -.386, .316), (-.026, -.408, .338), (.026, -.408, .338), (.050, -.386, .316)], .0165, BR, seg=5, per=1); arms(b, .224, -.342, .306, .0145, BR); return done(n, b)


@prop
def faceSquare(n):
    """for reading tide tables, and people"""
    b = Bag(n); C_ = ('#23262F', .6)
    for s in (-1, 1):
        o = on((s * .134, -.368, .290), (s * .24, -1, .06)); N = 12; pr = lambda w, h, z: [q for q in [o(w * math.copysign(abs(math.cos(a)) ** .5, math.cos(a)), h * math.copysign(abs(math.sin(a)) ** .5, math.sin(a)) * (1.0 if math.sin(a) > 0 else .92), z) for a in [TAU * (i + .5) / N for i in range(N)]]]
        b.loft([pr(.072, .062, -.016), pr(.112, .104, -.016), pr(.116, .108, .004), pr(.108, .100, .020), pr(.076, .066, .020), pr(.070, .060, .002), pr(.072, .062, -.016)], [C_] * 7)
    b.tube([(-.036, -.388, .322), (0, -.408, .336), (.036, -.388, .322)], .023, C_, seg=6, per=2); arms(b, .240, -.338, .322, .021, C_, .7); return done(n, b)


@prop
def facePatch(n):
    """there is a perfectly good eye under it"""
    b = Bag(n); NV = (NAVY, .15); sk = Skin([o for o in STAND['head'] if o.name.startswith('skull')]); c = Vector((-.128, 0, .300)); dr = Vector((-.10, 1, 0)); P = []
    for k, h in ((1.0, .002), (1.0, .018), (.84, .029), (.45, .034)):
        row = []
        for i in range(14):
            a = TAU * i / 14; x, z = .098 * math.cos(a) * (1 + .10 * math.sin(a)), .092 * math.sin(a) + .014 * (math.sin(a) > .5); q = sk.cast((c.x + x * k, -1, c.z + z * k), (0, 1, 0)); row.append(q[0] + Vector((0, -1, .1)).normalized() * (h + .006 * (1 - k * k)))
        P.append(row)
    b.loft(P, [dk(NV, .3), NV, NV, lt(NV, .04)], None, sk.cast((c.x, -1, c.z), (0, 1, 0))[0] + Vector((0, -.041, 0)), cb=lt(NV, .06)); T_ = [(-86, .345), (-120, .35), (-150, .36), (180, .375), (150, .395), (120, .42), (90, .445), (60, .455), (35, .447), (12, .428), (-6, .402), (-14, .378)]
    q = [sk.cast((-.215, -1, .325), (0, 1, 0))[0] + Vector((-.006, -.008, 0)), sk.cast((-.275, -1, .336), (0, 1, 0))[0] + Vector((-.008, -.006, 0))]
    for a, z in T_: d = math.radians(a); r = Vector((math.sin(d), -math.cos(d), 0)); h = sk.cast(Vector((SK.x, SK.y, z)) + r * .8, -r); q.append(h[0] + h[1] * .010)
    b.tube(q, .0135, dk(NV, .25), seg=5, per=1); return done(n, b, check=False)


@prop
def faceMoustache(n):
    """waxed on Sundays"""
    C = Mop(n, k=.014)
    for s in (-1, 1): C.roll([(s * .004, -.338, .208), (s * .055, -.352, .200), (s * .112, -.338, .190), (s * .168, -.305, .206), (s * .200, -.284, .246), (s * .190, -.292, .278)], [.026, .035, .034, .026, .018, .007]); C.roll([(s * .010, -.352, .213), (s * .060, -.366, .212), (s * .112, -.350, .206), (s * .150, -.326, .212)], [.014, .022, .020, .008])
    return done(n, whiskers(C, 560))


@prop
def faceWalrus(n):
    """strains the soup"""
    C = Mop(n, k=.012)
    for s in (-1, 1):
        for x0, x1, x2, z2, w in ((.006, .018, .024, .182, .026), (.028, .056, .070, .168, .031), (.050, .096, .120, .124, .035), (.070, .134, .168, .078, .034)): C.roll([(s * x0, -.336, .212), (s * x1, -.368 + x1 * .25, .200 - .1 * x1), (s * x2, -.352 + x2 * .42, min(z2 + .035, .198)), (s * (x2 + .004), -.330 + x2 * .42, z2)], [.024, w, w * .92, .012])
    return done(n, whiskers(C, 640), check=False)


@prop
def faceBeard(n):
    """warm to the knees, very nearly"""
    C = Mop(n, k=.016); M = np.array((0, -.33, .143), np.float32)
    A_, Z_ = zip(*[(0, .11), (22, .125), (34, .15), (50, .165), (66, .205), (76, .27), (84, .27), (90, .10)])
    r = [x + .034 for x in SR]
    def f(P):
        d = egg(P, r); az = np.abs(np.degrees(np.arctan2(P[:, 0], -(P[:, 1] - SK.y)))); e = P[:, 2] - np.interp(az, A_, Z_); return np.maximum(d, e)
    C._op(f, (-.42, -.42, -.12), (.42, .15, .32), None, HAIR)
    for s in (-1, 1):
        for a, z0, a1, z1, h, w in ((8, .080, 5, -.115, .050, .054), (25, .092, 19, -.100, .048, .056), (41, .118, 34, -.070, .042, .056), (56, .145, 48, -.020, .034, .054), (69, .190, 61, .040, .024, .048), (77, .262, 73, .110, .012, .036)):
            C.roll([D(s * a, z0, .0 if z0 > .15 else -.022), D(s * (a * .6 + a1 * .4), z0 * .6 + z1 * .4, h * .8), D(s * a1, z0 * .25 + z1 * .75, h), D(s * a1 * .92, z1, h - .030)], [w * .5, w, w * .92, .016])
        C.roll([(s * .010, -.342, .211), (s * .062, -.350, .206), (s * .122, -.326, .184), (s * .152, -.300, .130), (s * .150, -.300, .085)], [.018, .026, .028, .030, .030])
    C.ball((0, -.300, .005), (.17, .085, .105), HAIR); C.ball((0, -.36, .143), (.112, .11, .056), None, k=.014, sub=True); return done(n, whiskers(C, 700, cell=.011))


@prop
def faceGoatee(n):
    """took all winter"""
    C = Mop(n, k=.010); C.roll([(0, -.308, .108), (0, -.316, .080)], [.018, .026]); C.roll([(-.080, -.296, .066), (-.044, -.310, .062), (0, -.316, .060), (.044, -.310, .062), (.080, -.296, .066)], [.022, .028, .030, .028, .022])
    for x, e, z, w in ((-.078, -.052, -.066, .030), (.078, .054, -.060, .030), (-.044, -.026, -.088, .034), (.044, .028, -.082, .034), (0, .004, -.122, .042)): C.roll([(x, -.306 + abs(x) * .18, .060 + abs(x) * .10), (x * 1.02, -.316 + abs(x) * .2, .015), (e, -.330 + abs(x) * .3, z * .55), (e * .7 + .004, -.340 + abs(x) * .4, z)], [w * .8, w, w * .84, .009])
    return done(n, whiskers(C, 420))


@prop
def faceFreckles(n):
    """counted once, never again"""
    b = Bag(n); sk = face(); R = random.Random(11); F_ = [(.076, .224), (.106, .200), (.136, .222), (.080, .186), (.196, .280), (.236, .268), (.266, .236), (.150, .162), (.222, .206), (-.072, .206), (-.100, .226), (-.128, .200), (-.108, .176), (-.206, .276), (-.244, .258), (-.268, .222), (-.164, .222), (-.020, .286), (.022, .272), (.002, .243)]
    for i, (x, z) in enumerate(F_):
        h = sk.cast((x, -1, z), (0, 1, 0)); u, v, m = frame(h[1], R.uniform(0, 6)); r = [.018, .013, .0155][i % 3]; w = [R.uniform(.94, 1.06) for _ in range(6)]; q = []
        for k, up in ((1.08, -.004), (.98, .0025), (.70, .0042)):          # a dab, thumbed flat: it follows the skin
            q.append([(lambda p, g: g[0] + g[1] * up if g else p)(p, sk.cast(p + m * .03, -m, .08)) for a in [TAU * j / 6 for j in range(6)] for p in (h[0] + (u * math.cos(a) * 1.1 + v * math.sin(a) * .92) * r * k * w[round(a / TAU * 6)],)])
        b.loft(q, [('#C9744F', .05)] * 3, None, h[0] + m * .0046)
    return done(n, b)


@prop
def facePlaster(n):
    """the cupboard door, since you ask"""
    b = Bag(n); sk = face(); C1, C2, C3 = (CREAM, .05), ('#D8CBA8', .05), ('#FFFDF2', .05); t = .22; c = Vector((0, 0, .264)); m = 13; out = Vector((0, -1, .08)).normalized()
    def line(v, lift, l=.104):                       # pulled tight over whatever is under it
        X_ = [l * (2 * i / (m - 1) - 1) for i in range(m)]; P = [(x * math.cos(t) - v * math.sin(t), c.z + x * math.sin(t) + v * math.cos(t)) for x in X_]; Y_ = [sk.cast((x, -1, z), (0, 1, 0))[0].y for x, z in P]; F0 = list(Y_)
        for _ in range(40): Y_ = [Y_[0]] + [min(F0[i], (Y_[i - 1] + Y_[i + 1]) / 2 * .5 + F0[i] * .5) for i in range(1, m - 1)] + [Y_[-1]]
        return [Vector((x, y, z)) + out * lift for (x, z), y in zip(P, Y_)]
    w = .030; V_ = [(-w, .0), (-w, .012), (-w * .8, .018), (0, .020), (w * .8, .018), (w, .012), (w, .0)]; L_ = [line(v * (1), h) for v, h in V_]; R_ = [[l[i] for l in L_] for i in range(m)]
    for i, k in ((0, .55), (m - 1, .55)): mid = R_[i][3].copy(); R_[i] = [mid + (p - mid) * k for p in R_[i]]
    b.loft(R_[::-1], [[C2, C1, C1, C1, C1, C1, C2]] * m, R_[-1][3] + Vector((.006, .008, 0)), R_[0][3] + Vector((-.006, .008, 0)), C2, C2, closed=False); pad = [line(v, h) for v, h in ((-.024, .016), (-.020, .032), (.020, .032), (.024, .016))]; a, z = m // 2 - 2, m // 2 + 3
    b.loft([[l[i] for l in pad] for i in range(a, z)][::-1], [[C2, C3, C3, C2]] * (z - a), closed=False); [b.add([l[i] for l in (pad if i == a else pad[::-1])], [(0, 1, 2, 3)], [C2, C2, C2, C2]) for i in (a, z - 1)]
    q = [line(v, .019) for v in (-.012, .012)]; [b.dome(l[i], out, .0062, .0035, ('#B9A06C', 0), seg=4, sink=.004, wob=0) for l in q for i in (1, 2, m - 3, m - 2)]
    return done(n, b)


@prop
def faceBrows(n):
    """they arrive slightly before the rest"""
    C = Mop(n, k=.012)
    for s in (-1, 1): C.roll([(s * .046, -.372, .368), (s * .086, -.378, .382), (s * .138, -.362, .388), (s * .198, -.322, .364)], [.019, .028, .028, .010]); C.roll([(s * .060, -.386, .384), (s * .104, -.388, .398), (s * .152, -.362, .403)], [.012, .019, .008])
    return done(n, whiskers(C, 320, cell=.008))


@prop
def faceEarrings(n):
    """gold, or as good as"""
    b = Bag(n); G = (GOLD, .85)
    for s in (-1, 1): c = Vector((s * .388, .000, .146)); u = Vector((s * .80, -.60, 0)); b.tube([c + (u * math.cos(TAU * i / 14) + Z * math.sin(TAU * i / 14)) * .062 for i in range(15)], .0165, G, seg=6, per=1, caps=(0, 0)); ball(b, c + Z * .064 + Vector((-s * .004, 0, 0)), .021, G, S=6, K=4, rough=0)
    return done(n, b)


@prop
def faceSpots(n):
    """it was the fence that got painted, mostly"""
    b = Bag(n); sk = face()
    for x, z, r, c, sp in ((.236, .262, .038, TEAL, .4), (.176, .196, .032, MUSTARD, 1.7), (.258, .176, .027, BRICK, 2.6)):
        h = sk.cast((x, -1, z), (0, 1, 0)); u, v, m = frame(h[1], sp); w = [1 + .12 * math.sin(3 * TAU * i / 11 + sp) for i in range(11)]; ring_ = lambda k, q: [h[0] + (u * math.cos(TAU * i / 11) + v * math.sin(TAU * i / 11)) * r * k * w[i] + m * q for i in range(11)]
        b.loft([ring_(1, -.012), ring_(1.02, .006), ring_(.78, .015)], [dk((c, .35), .15), (c, .35), (c, .35)], None, h[0] + m * .013, cb=(c, .35))
    return done(n, b)


if __name__ == '__main__':
    bad = [i for i in ONLY if not any(k.startswith(i) for k in REG)]; assert not bad, bad
    wearer(); export('xfaces' if ONLY else 'faces', [REG[i](i) for i in REG if not ONLY or any(i.startswith(q) for q in ONLY)])
