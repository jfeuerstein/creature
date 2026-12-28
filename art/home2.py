"""Things to make the front room your own, second half: the corner, the beam and the window sill.  pack: home2

  tools/blender.sh art/home2.py                      builds everything into public/models/home2.glb
  tools/blender.sh art/home2.py cornClock hangFish   builds just those into a scratch pack, _home2.glb (delete it after)

corn*  stand on the floor.                Origin in the middle of the footprint.
hang*  hang from the roof beam.           Origin at the hook, everything below z 0. The hook is `body`, the rest is `swing`.
sill*  stand on a sill.                   Two or three big shapes each: they are 35 pixels wide on a phone.
Last come two small animals built again to be read from a distance (glassPrawnB from glassPrawn, brownShrimpB from brownShrimp).

Same workshop as art/house.py: Blender metres, one game unit is 0.1, facing -Y."""
from house import *
from house import _shrink
import clay as K

PLUM, SAGE, SLATE, AMBER, FOAM = '#6E4A64', '#8E9E6C', '#4F6478', '#CF7E34', '#CFE6DD'
TAU = 2 * PI


# ================================================================ helpers
def area2(P): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))


def round_off(pts, per):
    """a smooth closed outline through a few points"""
    n = len(pts); P = [V((*p, 0)) for p in pts]; return [tuple(K._cr(*[P[(i + k) % n] for k in (-1, 0, 1, 2)], j / per))[:2] for i in range(n) for j in range(per)]


def inset(P, d):
    n = len(P); o = []
    for i in range(n):
        a, b, c = V(P[i - 1]), V(P[i]), V(P[(i + 1) % n]); u, v = (b - a).normalized(), (c - b).normalized(); m = V((-u.y - v.y, u.x + v.x)); k = m.length
        m = m / k if k > 1e-6 else V((-u.y, u.x)); o.append(tuple(b + m * d * min(1.6, 1 / max(.35, k / 2))))
    return o


def cut(pts, t, mat, loc=(0, 0, 0), rot=(0, 0, 0), bev=None, puff=0, per=0, lump=.0004, face=None, back=True):
    """a shape cut from a slab of clay t thick: x to the right, y up, facing -Y. per smooths the outline, puff swells the front. face: a second clay for the front"""
    P = [tuple(p) for p in (round_off(pts, per) if per else pts)]
    if area2(P) < 0: P = P[::-1]
    w = max(p[0] for p in P) - min(p[0] for p in P); h = max(p[1] for p in P) - min(p[1] for p in P); b = min(t * .42, .16 * min(w, h)) if bev is None else bev
    rows = [(inset(P, b), t / 2), (P, t / 2 - b), (P, -t / 2 + b), (inset(P, b), -t / 2)]
    if puff: rows = rows + [(inset(P, b * 2.6), -t / 2 - puff)]
    if not back: rows = [(P, t / 2)] + rows[2:]                  # it lies on something: nobody will see behind it
    bm = bmesh.new(); R = Euler(rot).to_matrix(); q = random.Random(nm('cut')); off = V([q.random() * 40 for _ in range(3)]); L = V(loc)
    def at(p, y): c = V((p[0], y, p[1])); return bm.verts.new(R @ (c + noise.noise_vector(c * 40 + off) * lump) + L)
    g = [[at(p, y) for p in r] for r, y in rows]; n = len(P); fr = []
    for k, (A, B) in enumerate(zip(g, g[1:])):
        for i in range(n):
            f = bm.faces.new((A[i], B[i], B[(i + 1) % n], A[(i + 1) % n])); f.material_index = 1 if face and k >= len(g) - (3 if puff else 2) else 0
    a = bm.faces.new(g[-1]); a.material_index = 1 if face else 0
    bmesh.ops.triangulate(bm, faces=[a] + ([bm.faces.new(g[0][::-1])] if back else []), ngon_method='EAR_CLIP'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    if not back and sum((f.normal * f.calc_area() for f in bm.faces), V()).dot(R @ V((0, -1, 0))) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.normal_update()
    o = K._finish(nm('cut'), bm, mat, lump=0, dents=0)
    if face: o.data.materials.append(face)
    return lean(o)


def take(o, n):
    """give one piece exactly this many triangles, and no say in the sharing out"""
    for q in (o if isinstance(o, (list, tuple)) else [o]):
        if K._tris(q) > n * 1.04: bpy.context.view_layer.update(); _shrink(q, n)
        q['keep'] = 1
    return o


def bright(o, d=.72):
    """keep the shade in the corners from dulling a face that has to be read"""
    for q in (o if isinstance(o, (list, tuple)) else [o]): q['lit'] = d
    return o


def made(name, parts, tris, fit=1.0, **k):
    if fit != 1.0:                                                                                  # brought down to the size of its slot, pivots and all
        P = parts if isinstance(parts, dict) else {'body': (None, parts)}
        for _, L in P.values(): move(L, (0, 0, 0), (0, 0, 0), fit)
        parts = {n: (tuple(V(p) * fit) if p is not None else None, L) for n, (p, L) in P.items()}
    a = build(name, parts, tris, **k)
    for _, L in a.parts.values():
        for o in L:
            if o.get('lit'): o['dark'] = o['lit']
    return a


def star5(p, r, mat, turn=.3, dot=None, th=.30):
    """a starfish hugging a surface that looks along -Y"""
    p = V(p); o = []
    for i in range(5): a = i * TAU / 5 + turn; d = V((math.sin(a), 0, math.cos(a))); o.append(line([p, p + d * r * .5 + V((0, -.0004, 0)), p + d * r * (.92 + .1 * math.sin(i * 3)) + V((0, r * .06, 0))], [r * th, r * th * .92, r * .13], mat, seg=6, per=1, cap=True))
    o.append(knob(p + V((0, -r * .06, 0)), (r * .40, r * .32, r * .40), mat, seg=8, rows=4))
    if dot: o.append(studs([(p + V((r * k * math.sin(i * TAU / 5 + turn), -r * (.30 if k else .36), r * k * math.cos(i * TAU / 5 + turn))), (0, -1, 0)) for i in range(5) for k in ((.42,) if i else (.42, 0))], r * .085, dot, seg=4))
    return o


def dial(loc, r, h, mat, seg=22, b=.0012, rot=(PI / 2, 0, 0), hole=0):
    """a round plate looking along -Y. hole leaves only its rim"""
    return spun([(r, 0), (r, h - b), (r - b, h), (hole, h)] + ([(hole, h * .3)] if hole else []), mat, loc=loc, rot=rot, seg=seg, lump=.0002, dents=0)


def hoop(c, r, w, d, mat, rot=(PI / 2, 0, 0), n=24, wob=.03, back=True):
    """a flat closed ring: w wide, d deep, edges pressed round"""
    R = Euler(rot).to_matrix(); q = random.Random(nm('hoop')); bm = bmesh.new(); g = []; S = [(-.5, -.28), (-.5, .28), (-.26, .5), (.26, .5), (.5, .28), (.5, -.28)] + ([(0, -.5)] if back else [])
    for i in range(n): a = TAU * i / n; k = 1 + q.uniform(-wob, wob); g.append([bm.verts.new(R @ V(((r + x * w * k) * math.cos(a), (r + x * w * k) * math.sin(a), z * d)) + V(c)) for x, z in S])
    m = len(S)
    for i in range(n):
        for j in range(m if back else m - 1): bm.faces.new((g[i][j], g[(i + 1) % n][j], g[(i + 1) % n][(j + 1) % m], g[i][(j + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return lean(K._finish(nm('hoop'), bm, mat, lump=0, dents=0))


def spin(pts, c, a): s, k = math.sin(a), math.cos(a); return [(c[0] + (x * k - y * s), c[1] + (x * s + y * k)) for x, y in pts]


def smile(p, r, h, th=.0016, up=1, col='#2A211E'):
    """a shut eye or a mouth: one small curve on a face that looks along -Y"""
    p = V(p); return line([p + V((r * math.cos(a), 0, up * h * (1 - math.sin(a)) if up > 0 else h * math.sin(a))) for a in (PI, PI * .75, PI * .5, PI * .25, 0)], th, clay(col, .4), seg=5, per=1, cap=True)


def hook(r=.0052, col=IRON):
    """what goes in the beam: a screw eye with its ring just under z 0"""
    m = clay(col, .5); return [spun([(.0062, .0000), (.0058, -.0026), (0, -.0030)][::-1], m, seg=8), loop((0, 0, -.0066), r * .82, .0016, m, rot=(PI / 2, 0, 0), n=9, sides=3)]


def cord(a, b, sag=0, r=.0012, col='#C9A56C', rnd=None):
    a, b = V(a), V(b); m = (a + b) / 2 - V((0, 0, sag)); return line([a, m, b] if sag else [a, b], r, clay(col), seg=4, per=2 if sag else 1)


# ================================================================ the corner
def cornClock():
    P, L, B = clay(PLUM, .2), clay('#835A78', .22), clay(BRASS, .65); o = []
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(knob((sx * .040, sy * .028, .0075), (.0105, .0105, .0085), clay(DWOOD, .2), seg=7, rows=3))
    o += [take(box((0, 0, .012), (.098, .074, .044), P, dents=5, dent=.0016), 80), take(box((0, 0, .052), (.106, .082, .009), L, cuts=4, round_=.6), 52), take(box((0, -.034, .021), (.066, .010, .026), L, cuts=4, round_=.5), 30)]
    o.append(line([(x, -.0405, .034 + .0040 * math.sin(i * PI / 3)) for i, x in enumerate([-.0245 + .0049 * j for j in range(11)])], [.0016] + [.0030] * 9 + [.0016], B, seg=4, per=1, cap=True))                  # one brass wave on the foot
    # the trunk: two posts, an arch, and the night inside it
    z0, z1 = .060, .206
    o.append(take(box((0, .017, z0), (.070, .018, z1 - z0), clay('#25304E'), cuts=3, dents=0), 26))
    for s in (-1, 1): o.append(take(box((s * .0335, 0, z0), (.0150, .054, z1 - z0), P, dents=3, dent=.0012, cuts=5), 46))
    o.append(take(box((0, -.014, z0 - .002), (.060, .024, .020), P, cuts=3), 20)); H = .034
    o.append(cut([(-.030, H), (-.030, 0)] + [(.0262 * math.cos(a), .024 * math.sin(a) - .002) for a in [PI * (1 - i / 8) for i in range(9)]] + [(.030, 0), (.030, H)], .020, P, loc=(0, -.0165, z1 - H), bev=.003, back=False))
    o.append(line([(-.0262, -.0275, z0 + .017), (-.0262, -.0275, z1 - H - .002)] + [(.0262 * math.cos(a), -.0275, z1 - H - .002 + .024 * math.sin(a)) for a in [PI * (1 - i / 8) for i in range(1, 8)]] + [(.0262, -.0275, z1 - H - .002), (.0262, -.0275, z0 + .017), (-.0262, -.0275, z0 + .017)], .0024, B, seg=5, per=1))
    o.append(studs([((x, .0085, z), (0, -1, 0)) for x, z in ((-.016, .166), (.012, .176), (.019, .140), (-.019, .118), (.017, .100))], .0021, clay('#F4E3AE', .4), seg=5))
    # the hood and its dial
    o += [take(box((0, -.001, .203), (.104, .078, .010), L, cuts=4, round_=.6), 52), take(box((0, 0, .211), (.092, .066, .082), P, dents=5, dent=.0018, cuts=7), 90), take(box((0, -.001, .291), (.106, .080, .009), L, cuts=4, round_=.6), 52)]
    zc, y = .2525, -.0320; o += [dial((0, y, zc), .0405, .0066, B, seg=24, b=.0024, hole=.0335), bright(dial((0, y, zc), .0340, .0052, clay('#F8EED4', .5), seg=20))]; o[-2]['lit'] = .6; F = y - .0054
    sea = [(-.0315, .004), (-.021, -.001), (-.0105, .004), (0, -.001), (.0105, .004), (.021, -.001), (.0315, .004)]
    o.append(cut([(x, z - .010) for x, z in sea] + [(.0325 * math.cos(a), .0325 * math.sin(a)) for a in [-.30 - (PI - .60) * i / 7 for i in range(8)]], .0020, clay('#6FB4B4', .45), loc=(0, F, zc), bev=.0008, back=False))
    o.append(studs([((.0288 * math.sin(i * TAU / 12), F, zc + .0288 * math.cos(i * TAU / 12)), (0, -1, 0)) for i in range(12) if i % 3], .0024, clay(DWOOD, .3), seg=5)); o.append(studs([((.0288 * math.sin(i * PI / 2), F, zc + .0288 * math.cos(i * PI / 2)), (0, -1, 0)) for i in range(4)], .0036, clay(RUST, .4), seg=6))
    # its hands: the moon shows the hour, the wave shows the water
    a = -.72; d = V((math.sin(a), 0, math.cos(a))); c = V((0, F - .0036, zc)); o.append(line([c, c + d * .014], .0025, clay(DWOOD, .3), seg=5, per=1, cap=True))
    m = c + d * .0185; o.append(line([m + V((.0088 * math.cos(t), -.0004, .0088 * math.sin(t))) for t in [.75 + 1.25 + (TAU - 2.5) * (i / 8) - .45 for i in range(9)]], [.0006, .0022, .0036, .0044, .0047, .0044, .0036, .0022, .0006], clay('#F0B52E', .6), seg=6, per=1, cap=True))
    a = 1.95; d = V((math.sin(a), 0, math.cos(a))); e = c + d * .0135 + V((0, -.0010, 0)); o.append(line([c, c + d * .010], .0025, clay(DWOOD, .3), seg=5, per=1, cap=True))
    o.append(line([e + V(p) for p in ((-.007, 0, -.007), (.002, 0, -.0065), (.0100, 0, -.001), (.0098, 0, .0075), (.0025, 0, .0105), (-.0022, 0, .0055), (.0022, 0, .0024))], [.0030, .0046, .0054, .0050, .0040, .0028, .0018], clay('#1F5968', .6), seg=6, per=2, cap=True)); o.append(knob(c + V((0, -.0016, 0)), .0046, B, seg=7, rows=3))
    # two breaking waves and a pearl on top
    for s in (-1, 1): o.append(take(sweep(nm('crest'), [(s * .049, -.010, .298), (s * .041, -.012, .310), (s * .026, -.013, .3225), (s * .0115, -.013, .3215), (s * .0100, -.013, .3105), (s * .0185, -.013, .3075)], [.0080, .0112, .0100, .0080, .0062, .0040], L, seg=10, per=4), 120))
    o += [knob((0, -.014, .3040), (.0080, .0080, .0070), B, seg=8, rows=4), knob((0, -.014, .3190), .0094, clay('#F6EFE0', .85), seg=9, rows=5, lump=.02)]
    # the pendulum
    pv = (0, -.0085, .196); z = .104; f = clay('#EE9A34', .7)
    p = [line([pv, (0, pv[1], z + .008)], .0021, B, seg=5, per=1), knob((-.0015, pv[1], z), (.0130, .0064, .0092), f, seg=10, rows=6, lump=.02), cut([(.0085, 0), (.0165, .0090), (.0150, 0), (.0165, -.0090)], .0048, clay('#D9702A', .6), loc=(0, pv[1], z)), cut([(-.004, .006), (.001, .0130), (.005, .005)], .0040, clay('#D9702A', .6), loc=(0, pv[1], z))]
    p += [knob((-.0080, pv[1] - .0048, z + .0018), .0021, eye_black(), seg=6, rows=3)]
    crook(o, .0022, 8, 41); return made('cornClock', {'body': (None, o), 'pend': (pv, p)}, 2200, ao=.03)


def cornGlobe():
    W, W2, B = clay(HONEY, .2), clay('#A3683A', .2), clay(BRASS, .65); o = []; C = V((0, 0, .134)); R = .0535
    o.append(spun([(.0565, .0045), (.0600, .0062), (.0645, .0030), (.0645, -.0030), (.0600, -.0058)][::-1], W, loc=(0, 0, C.z - .006), seg=26, lump=.0008))
    for i in range(4):
        a = PI / 4 + i * PI / 2; c, s = math.cos(a), math.sin(a); f = lambda q, z: (q * c, q * s, z)
        o.append(line([f(.0595, C.z - .008), f(.0600, .100), f(.0490, .070), f(.0330, .046), f(.0360, .024), f(.0540, .008)], [.0070, .0088, .0092, .0078, .0078, .0088], W2, seg=6, per=2)); o.append(knob(f(.0550, .0070), (.0098, .0098, .0078), B, seg=7, rows=3))
        o.append(line([f(.012, .041), f(.036, .042)], .0052, W2, seg=5, per=1))
    o.append(spun([(0, .030), (.020, .033), (.026, .041), (.010, .053), (.008, .062), (.0135, .076), (0, .079)], W, seg=12))
    # the ball. Mostly water, drawn by somebody who had been to sea and nowhere else
    def on(lon, lat, h=0): return C + V((math.cos(lat) * math.sin(lon), -math.cos(lat) * math.cos(lon), math.sin(lat))) * (R + h)
    b = [take(ell(nm('sea'), C, R, clay('#2F87A3', .5), sub=4, dents=6, dent=.0010, dr=.02), 520)]
    for lo, la, L, k in ((-.35, .10, .85, 0), (.62, .28, .75, 1), (-.10, .92, .8, 2), (1.75, .22, .9, 1), (2.9, .15, .9, 2), (-1.75, .24, .9, 1), (.30, -.42, .9, 0), (-2.6, .72, .8, 1), (1.7, .85, .8, 0)):                # currents: long lazy strokes
        b.append(line([on(lo + L * (i / 6 - .5) / math.cos(la), la + .050 * math.sin(i * 1.35 + k) + .03 * (i / 6), .0004) for i in range(7)], [.0008, .0024, .0030, .0032, .0028, .0022, .0008], clay('#8FCFD6', .45), seg=4, per=1))
    # one island with a lighthouse, two crumbs, one serpent
    def isle(lo, la, s): n = (on(lo, la) - C).normalized(); return [knob(on(lo, la, -.0010), (.0130 * s, .0105 * s, .0038), clay('#E3C48A'), rot=aim(n), seg=8, rows=3, lump=.10), knob(on(lo, la, .0012), (.0092 * s, .0072 * s, .0036), clay('#7E9A48'), rot=aim(n), seg=7, rows=3, lump=.12)]
    b += isle(.44, .76, 1.25) + isle(-.62, -.20, .75) + isle(2.6, .8, 1.0)
    n = (on(.44, .76) - C).normalized(); k = on(.44, .76, .003); n = (n + V((0, 0, .9))).normalized()
    b += [spun([(.0056, 0), (.0051, .0045), (.0047, .0085), (.0043, .0125), (.0040, .0165)], clay('#F4EAD6', .3), loc=k, rot=aim(n), seg=7), spun([(.0059, .0045), (.0055, .0085)], clay(RUST, .3), loc=k, rot=aim(n), seg=7), spun([(.0054, .0160), (.0030, .0205), (0, .0220)], clay(RUST, .3), loc=k, rot=aim(n), seg=7)]
    s0, la = -.66, .46; G = clay('#E0592F', .4); pt = lambda i, h: on(s0 + i * .125 / math.cos(la), la - .018 * i, h)
    b.append(line([pt(-.7, -.003), pt(-.6, .008), pt(-.9, .0155), pt(-1.75, .0150)], [.0046, .0044, .0048, .0054], G, seg=6, per=2, cap=True))
    for i, h in ((1.0, .0120), (2.9, .0095)): b.append(line([pt(i - .8, -.003), pt(i - .55, h * .7), pt(i, h), pt(i + .55, h * .7), pt(i + .8, -.003)], [.0048, .0048, .0050, .0046, .0042], G, seg=6, per=1))
    b.append(line([pt(4.3, -.003), pt(4.5, .006), pt(5.1, .0110)], [.0038, .0036, .0012], G, seg=5, per=1)); b.append(knob(pt(-1.35, .0190) + V((0, -.0030, 0)), .0021, eye_black(), seg=5, rows=3))
    crook(o, .0016, 9, 43); return made('cornGlobe', {'body': (None, o), 'ball': (tuple(C), b)}, 2200, fit=.915, ao=.03)


def cornWheel():
    N, W, W2, B, CR = clay('#2F4F63', .25), clay('#B4743E', .25), clay('#8E5730', .25), clay(BRASS, .7), clay(CREAM, .2); o = []
    o += [spun([(.0480, 0), (.0520, .004), (.0500, .012), (.0400, .014)], clay(DWOOD, .2), seg=18, dents=4, dent=.0012), spun([(.0420, .012), (.0400, .022), (.0260, .030), (.0205, .042), (.0186, .066), (.0184, .100), (.0205, .124)], N, seg=13)]
    for z in (.062, .092): o.append(spun([(.0185, z - .001), (.0222, z + .001), (.0222, z + .015), (.0185, z + .017)], CR, seg=14))
    C = V((0, -.0340, .1500)); y = C.y
    o += [take(box((0, .002, .122), (.048, .046, .046), N, cuts=6, dents=3, dent=.0012, round_=.5), 80), spun([(.0230, .166), (.0245, .170), (.0205, .182), (.0120, .195), (0, .1995)], CR, loc=(0, .004, 0), seg=16, dents=2, dent=.0010), line([(0, .010, C.z), (0, y + .006, C.z)], .0080, B, seg=8, per=1)]
    o.append(loop((0, 0, .0165), .0430, .0046, clay('#D8BC84'), n=14, sides=3, wob=.14))                                                                                                                       # rope round the foot
    # the wheel, a hand's width in front of its post
    w = []; T = lambda a, q, dy=0: C + V((q * math.sin(a), dy, q * math.cos(a)))
    w += [hoop(C, .0435, .0118, .0115, W, n=21), loop(C + V((0, -.0052, 0)), .0435, .0019, B, rot=(PI / 2, 0, 0), n=22, sides=3)]
    for i in range(8):
        a = i * TAU / 8 + .06; h = clay('#C98B4C', .3) if i else clay('#C8402E', .4)
        w.append(line([T(a, .012), T(a, .022), T(a, .031), T(a, .039)], [.0036, .0048, .0036, .0046], W2, seg=5, per=1)); w.append(line([T(a, .0480), T(a, .0515), T(a, .0580), T(a, .0632)], [.0036, .0038, .0062, .0046], h, seg=6, per=1, cap=True))
    w.append(spun([(0, .0125), (.0070, .0115), (.0095, .0068), (.0150, .0060), (.0165, .0030), (.0165, -.0050)][::-1], B, loc=C, rot=(PI / 2, 0, 0), seg=13))
    # somebody small has been steering
    w += star5(T(2.25, .0435, -.0085), .0185, clay('#F08A34', .3), .3, clay('#FBE0AC', .3))
    move(o + w, (0, .010, 0)); C = C + V((0, .010, 0)); crook(o, .0014, 9, 45); return made('cornWheel', {'body': (None, o), 'wheel': (tuple(C), w)}, 2100, fit=.98, ao=.03)


def cornHorse():
    S, SD, CR, W, M, T, T2 = clay('#C2582F', .3), clay('#96401F', .3), clay('#F1DFB8', .3), clay('#B4743E', .2), clay('#EDB441', .3), clay('#2F7F7A', .35), clay('#1F5F5E', .35); o = []
    X = [(-.0330, .1790), (-.0150, .1800), (-.0040, .1660), (-.0060, .1440), (-.0080, .1230), (.0060, .1050), (.0260, .0950), (.0430, .0800), (.0480, .0600), (.0380, .0470), (.0255, .0520), (.0270, .0640), (.0350, .0640)]
    Q = [.0125, .0150, .0140, .0165, .0225, .0235, .0170, .0115, .0090, .0074, .0062, .0050, .0034]; n = len(X)
    P = [V((x, 0, z)) for x, z in X]; at = lambda t: K._cr(*[P[max(0, min(n - 1, int(t) + k))] for k in (-1, 0, 1, 2)], t - int(t)); rad = lambda t: K._cr(*[Q[max(0, min(n - 1, int(t) + k))] for k in (-1, 0, 1, 2)], t - int(t)); tan = lambda t: (at(min(n - 1.001, t + .05)) - at(max(0, t - .05))).normalized(); bel = lambda t: V((tan(t).z, 0, -tan(t).x))
    o.append(take(sweep(nm('horse'), P, Q, S, seg=14, per=5, lump=.0005, dents=2, dent=.0008), 430))
    def f(u, v, k=1.11): t = 1.75 + v * 5.6; a = (u - .5) * (1.7 + .5 * math.sin(PI * v)); return at(t) + (bel(t) * math.cos(a) + V((0, 1, 0)) * math.sin(a)) * rad(t) * k                                        # a cream belly, grooved like a real one
    q = skin(f, 5, 11, CR, fin=dict(lump=.0004)); face_away(q, at(4.4)); q['keep'] = 1; o.append(q)
    for j in (2, 4, 6, 8, 10): o.append(line([f(u, j / 11, 1.125) for u in (0, .2, .4, .6, .8, 1)], .0019, SD, seg=4, per=1))
    for t in (3.3, 4.2): o.append(loop(at(t) - bel(t) * rad(t) * .16, rad(t) * 1.02, .0026, SD, rot=aim(tan(t)), n=11, sides=3))                                                                       # ridges
    # head: long snout, cheek, crown, mane
    h = at(.35); o += [line([h + V((-.006, 0, -.001)), h + V((-.018, 0, -.010)), h + V((-.030, 0, -.0175))], [.0105, .0066, .0072], S, seg=8, per=1), knob(h + V((-.0325, 0, -.0190)), (.0050, .0090, .0092), SD, rot=(0, .55, 0), seg=8, rows=3), knob(h + V((.002, 0, -.004)), (.0150, .0140, .0135), S, seg=9, rows=4, lump=.02)]
    for s in (-1, 1):
        o += [knob(h + V((-.0040, s * .0118, .0020)), (.0074, .0040, .0074), CR, seg=8, rows=3, lump=.02), knob(h + V((-.0046, s * .0138, .0022)), .0052, eye_black(), seg=7, rows=4, lump=0), knob(h + V((-.0070, s * .0182, .0046)), .0015, eye_white(), seg=4, rows=3)]
        o.append(cut([(0, .005), (.012, .011), (.018, .001), (.012, -.008), (0, -.004)], .0046, M, loc=h + V((.0100, s * .0135, -.006)), rot=(0, 0, s * .5)))
    for i, (t, l) in enumerate(((.05, .013), (.5, .017), (.95, .016), (1.45, .015), (1.95, .014), (2.5, .013))): b = -bel(t); p = at(t) + b * rad(t) * .8; o.append(line([p, p + b * l * .6 + tan(t) * .001, p + b * l + tan(t) * l * .35], [.0060, .0048, .0014], M, seg=5, per=1, cap=True))
    # saddle, girth, bridle, a bar to hold
    t = 5.0; b = -bel(t); a = math.atan2(tan(t).z, tan(t).x); c = at(t) + b * rad(t)
    o += [take(ell(nm('sad'), c + b * -.0015, (.0200, .0225, .0070), T, rot=(0, -a, 0), sub=3, power=.85, dents=2), 90), line([at(t - .52) - bel(t - .52) * (rad(t) + .006) + V((0, y, 0)) for y in (-.0135, 0, .0135)], .0052, T2, seg=6, per=1, cap=True), knob(c + V((.0170, 0, .001)), (.0050, .0170, .0062), T2, seg=7, rows=3)]
    for s in (-1, 1): o += [slab(c + V((.002, s * .0205, -.0225)), (.022, .0058, .022), T, rot=(s * .16, -a, 0), bevel=.002), knob(c + V((.004, s * .0245, -.0245)), .0036, clay(BRASS, .7), seg=6, rows=3)]
    k = at(2.55); o += [line([k + V((0, -.030, 0)), k + V((0, .030, 0))], .0044, W, seg=6, per=1)] + [knob(k + V((0, s * .0310, 0)), .0070, CR, seg=7, rows=4) for s in (-1, 1)]
    for s in (-1, 1): o.append(line([h + V((-.0250, s * .0076, -.0135)), h + V((-.006, s * .0170, -.014)), k + V((-.002, s * .0170, .002))], .0019, T, seg=4, per=1))
    # the rockers
    fz = lambda x: .0072 + 4.4 * x * x
    for s in (-1, 1): o.append(line([(x, s * .0250, fz(x) + (.004 if abs(x) > .05 else 0)) for x in (-.0540, -.038, -.020, 0, .020, .038, .0540)], [.0058, .0074, .0076, .0076, .0076, .0074, .0058], clay('#E2A53A', .3), seg=7, per=1, cap=True))
    o.append(take(box((.004, 0, .0270), (.080, .032, .0100), W, cuts=4, dents=3), 50))
    for sx in (-1, 1):
        for s in (-1, 1): o.append(line([(sx * .034, s * .0240, fz(.034) + .002), (sx * .028 + .004, s * .0130, .032)], [.0060, .0054], CR, seg=6, per=1))
    o.append(line([(-.004, 0, .034), (-.003, 0, .092)], [.0078, .0064], CR, seg=7, per=1))
    move(o, (-.002, 0, 0), (0, 0, .55)); crook(o, .0012, 10, 47); return made('cornHorse', o, 2200, ao=.03)


def worn(objs, amt=.18, wood='#C79E6C', seed=0):
    """old paint: rubbed down to the wood here and there"""
    w = np.array(K.lin(wood)); off = V((seed * 3.7 + 2, seed * 1.3, seed * 2.9))
    def f(p, c): n = noise.noise(p * 34 + off) + .55 * noise.noise(p * 95 + off); return c if n < .46 - amt else c + (w - c) * min(.92, (n - .46 + amt) * 7)
    return paint(objs, f)


def cornFigure():
    RED, REDL, DR, CR, MU, PE = clay('#C5382B', .3), clay('#DB5A3A', .3), clay('#2E7C82', .25), clay('#F0E2C4', .2), clay('#E5AE3C', .4), clay('#F7EFDF', .8); o = []; pl = []; j = []
    # the plinth
    pl += [take(box((0, 0, 0), (.088, .076, .014), clay('#6B4730', .15), cuts=4, dents=4), 38), take(box((0, 0, .013), (.070, .060, .030), clay('#8C5F3A', .15), cuts=5, dents=4, dent=.0016), 50), take(box((0, 0, .042), (.082, .070, .010), clay('#6B4730', .15), cuts=4), 38)]
    pl.append(knob((0, -.031, .028), (.0085, .0040, .0085), clay(BRASS, .65), seg=8, rows=3))
    # a wave of carved wood, and out of it the skirt. She leans the way the ship was going
    for s in (-1, 1): o.append(take(sweep(nm('scroll'), [(s * .010, -.012, .056), (s * .026, -.014, .062), (s * .0385, -.012, .074), (s * .0370, -.012, .089), (s * .0260, -.013, .0905), (s * .0245, -.014, .081)], [.0100, .0110, .0100, .0082, .0064, .0042], CR, seg=10, per=4), 72))
    ax = lambda z: .008 - .020 * max(0, (z - .05) / .13) ** 1.2
    def tube(prof, mat, seg=16, sq=.84, **k): o.append(warp(spun(prof, mat, seg=seg, **k), lambda p: V((p.x, p.y * sq + ax(p.z), p.z)))); return o[-1]
    tube([(.0300, .050), (.0295, .070), (.0215, .098), (.0185, .118)], DR, 12, lump=.0010, dents=3, dent=.0014)
    for i in range(5): a = -PI / 2 + (i - 2) * .60; o.append(line([((.0302 - .0112 * t) * math.cos(a), (.0302 - .0112 * t) * math.sin(a) * .84 + ax(.056 + .052 * t), .056 + .052 * t) for t in (0, .45, 1)], [.0052, .0046, .0022], clay('#3F9296', .25), seg=4, per=1))   # folds
    tube([(.0185, .112), (.0222, .116), (.0222, .124), (.0185, .127)], MU, 12)
    tube([(.0185, .124), (.0270, .142), (.0285, .156), (.0250, .170), (.0110, .184)], DR, 12, lump=.0006)
    for i in range(9): a = i * TAU / 13 - 2.2 - .32; z = .1800; o.append(knob((.0195 * math.cos(a), .0165 * math.sin(a) + ax(z), z + .0012 * (i % 2)), (.0070, .0070, .0052), CR, seg=5, rows=3))                                                                                   # a lace collar, starched
    # the head: a lobster who has seen a great deal of weather
    hy = ax(.20) - .002; h = V((0, hy, .2060)); o += [take(ell(nm('head'), h, (.0205, .0205, .0220), RED, sub=4, power=.96, dents=2, dent=.0010), 140), knob(h + V((0, -.0125, -.0115)), (.0125, .0095, .0078), REDL, seg=8, rows=3)]
    o.append(line([h + V((0, -.0195, .0085)), h + V((0, -.0190, .0175)), h + V((0, -.0125, .0290)), h + V((0, -.0040, .0360))], [.0040, .0062, .0056, .0018], REDL, seg=6, per=1, cap=True))                                                         # rostrum, worn like a tiara
    for s in (-1, 1):
        o.append(line([h + V((s * .0085, -.0150, .0160)), h + V((s * .0125, -.0095, .0260)), h + V((s * .0140, -.0040, .0315))], [.0050, .0044, .0016], REDL, seg=5, per=1, cap=True))
        e = h + V((s * .0098, -.0186, .0026)); j += [knob(e, (.0068, .0050, .0064), eye_white(), seg=7, rows=3, lump=0), knob(e + V((-s * .0006, -.0040, -.0012)), (.0036, .0020, .0040), eye_black(), seg=7, rows=3, lump=0)]
        j.append(knob(e + V((0, -.0008, .0038)), (.0080, .0064, .0042), clay('#8E2A3C', .4), rot=(0, s * .26, 0), seg=8, rows=3)); j.append(line([e + V((-s * .0064, -.0042, .0070)), e + V((s * .0020, -.0040, .0098)), e + V((s * .0088, -.0020, .0106))], [.0026, .0024, .0012], clay('#4E1814', .3), seg=4, per=1, cap=True))      # painted lid, plucked brow
        j.append(line([e + V((s * .0052, -.0040, .0012)), e + V((s * .0112, -.0044, .0036))], [.0018, .0006], eye_black(), seg=3, per=1))                                                             # lashes
        j.append(knob(h + V((s * .0212, -.0060, -.0110)), (.0044, .0044, .0050), PE, seg=7, rows=4))                                                                                                                                                                  # pearls in ears she has not got
        q = [h + V((s * .0110, -.0080, .0160)), h + V((s * .0270, -.0060, .0330)), h + V((s * .0420, .0060, .0220)), h + V((s * .0450, .0140, -.0080)), h + V((s * .0370, .0170, -.0360)), h + V((s * .0420, .0150, -.0560))]; o.append(line(q, [.0044, .0042, .0038, .0034, .0030, .0020], RED, seg=4, per=2, cap=True))             # feelers, worn like braids
    for s in (-1, 1): j.append(knob(h + V((s * .0026, -.0220, -.0098)), (.0034, .0022, .0022), clay('#8E1F2E', .6), rot=(0, s * .35, 0), seg=6, rows=3))
    j += [knob(h + V((0, -.0218, -.0128)), (.0038, .0022, .0020), clay('#8E1F2E', .6), seg=6, rows=3), knob((0, ax(.172) - .0250, .1700), (.0056, .0034, .0064), PE, seg=8, rows=4)]
    # arms folded, claws at her shoulders
    for s in (1, -1):
        y = -.0330 if s > 0 else -.0270; sh, el, wr = V((s * .0270, ax(.165) + .002, .1640)), V((s * .0370, ax(.14) - .010, .1360)), V((-s * .0060, y - .004, .1390))
        o.append(line([sh, sh * .5 + el * .5 + V((s * .004, 0, 0)), el], [.0100, .0092, .0088], RED, seg=6, per=1, cap=True)); o.append(line([el, el * .5 + wr * .5 + V((0, -.004, -.001)), wr], [.0084, .0076, .0066], REDL, seg=5, per=1)); o.append(knob(el, .0096, REDL, seg=7, rows=3))
        d = V((-s * .52, 0, .85)).normalized(); sd = V((d.z, 0, -d.x)); c = wr + d * .0130 + V((0, -.0040, 0)); R = (0, math.atan2(d.x, d.z), 0)
        o.append(take(ell(nm('palm'), c, (.0125, .0088, .0160), RED, rot=R, sub=3, dents=1), 60))
        o.append(line([c + d * .009 + sd * .0052 * s, c + d * .0190 + sd * .0092 * s, c + d * .0280 + sd * .0040 * s], [.0074, .0070, .0022], RED, seg=6, per=1, cap=True)); o.append(line([c + d * .009 - sd * .0066 * s, c + d * .0175 - sd * .0092 * s, c + d * .0245 - sd * .0032 * s], [.0058, .0050, .0018], REDL, seg=6, per=1, cap=True))
    worn(o, .13, '#D9B27E', seed=11); worn(pl, .10, '#A98A62', 5)
    crook(o + pl + j, .0016, 10, 49); return made('cornFigure', o + pl + j, 2200, ao=.025)


def bout(k=1.0, d=0.0):
    """half a cello, from the middle of its foot to its neck"""
    H = [(0, 0), (.020, .0015), (.0385, .0120), (.0450, .0310), (.0400, .0490), (.0345, .0580), (.0270, .0680), (.0262, .0800), (.0320, .0905), (.0365, .1030), (.0345, .1190), (.0230, .1330), (.0090, .1385)]
    P = [(x * k - d * (x > .01), z) for x, z in H]; return P + [(-x, z) for x, z in P[:0:-1]]


def cornCello():
    BODY, RIB, INKY, IV, WD = clay('#D88434', .6), clay('#8E4A20', .45), clay('#33241F', .45), clay('#F2E3C0', .4), clay('#7A4A2A', .15); o = []; c = []
    c += [cut(bout(), .0260, RIB, bev=.0030), cut(inset(bout()[::1], .0002), .0070, BODY, loc=(0, -.0150, 0), bev=.0026, puff=.0042, back=False)]
    F = -.0225
    # neck, fingerboard, tailpiece, bridge, strings
    c += [beam((0, -.0070, .134), (0, -.0070, .222), .0135, .0120, RIB, cuts=2), cut([(-.0068, .078), (.0068, .078), (.0052, .222), (-.0052, .222)], .0070, INKY, loc=(0, -.0190 - .003, 0), bev=.0018, back=False)]
    c += [cut([(-.0035, .010), (.0035, .010), (.0080, .040), (-.0080, .040)], .0056, INKY, loc=(0, F - .0050, 0), bev=.0016, back=False), slab((0, F + .001, .0565), (.0270, .0140, .0042), IV, bevel=.0014, rot=(.05, 0, 0)), knob((0, F - .001, .0560), (.0135, .0035, .0060), IV, seg=8, rows=3)]
    for x in (-.0040, 0, .0040): c.append(line([(x * 1.1, F - .0090, .039), (x * 1.3, F - .0125, .0600), (x * .75, F - .0060, .220)], .0011, clay('#FBF0D6', .5), seg=3, per=1))
    # scroll and pegs
    c += [take(sweep(nm('scroll'), [(0, -.0060, .218), (0, -.0080, .236), (0, -.0010, .2500), (0, .0110, .2480), (0, .0110, .2370), (0, .0030, .2380)], [.0078, .0082, .0082, .0070, .0055, .0040], RIB, seg=9, per=3), 110)]
    for i, (s, z) in enumerate(((-1, .2265), (1, .2300), (-1, .2370), (1, .2410))): c.append(line([(0, -.0070, z), (s * .0120, -.0070, z + .001), (s * .0205, -.0070, z + .0015)], [.0024, .0026, .0058], INKY, seg=6, per=1, cap=True))
    # f holes: one is a hole, the other is a front door
    def fh(s): return line([(s * x, F + .0008 + .0012 * abs(x - .02) * 40, z) for x, z in ((.0150, .0860), (.0195, .0880), (.0205, .0800), (.0225, .0640), (.0235, .0530), (.0280, .0530), (.0290, .0570))], [.0030, .0022, .0022, .0024, .0022, .0022, .0030], INKY, seg=5, per=1, cap=True)
    c.append(fh(-1)); X, Z = .0235, .0690; c.append(knob((X, F + .0002, Z), (.0140, .0036, .0190), clay('#1D1413', .2), seg=10, rows=4, lump=.02))
    cr, cl = clay('#EE5A32', .45), clay('#FA8455', .45); k = V((X, F - .0050, Z - .0040)); c.append(knob(k, (.0128, .0076, .0092), cr, seg=9, rows=5))
    for s in (-1, 1): e = k + V((s * .0056, -.0036, .0122)); c += [line([k + V((s * .0046, -.002, .005)), e], .0020, cr, seg=4, per=1), knob(e, .0042, eye_black(), seg=7, rows=4, lump=0), knob(e + V((-.0012, -.0034, .0018)), .0014, eye_white(), seg=4, rows=3)]
    for s in (-1, 1):
        q = k + V((s * .0160, -.0040, -.0080 + (s > 0) * .0030)); c += [line([k + V((s * .0090, -.001, -.002)), q], .0032, cr, seg=5, per=1), knob(q + V((s * .0014, -.001, .0040)), (.0066, .0050, .0076), cl, rot=(0, s * .4, 0), seg=7, rows=4), knob(q + V((-s * .0030, -.0016, .0110)), (.0024, .0026, .0048), cl, rot=(0, -s * .5, 0), seg=5, rows=3)]
    c.append(smile(k + V((0, -.0076, -.0024)), .0034, .0020, .0011, up=-1))
    move(c, (.004, .004, .0290), (-.16, .13, 0))
    # the stand: a low tray with two arms and a tall back
    o += [spun([(.0440, 0), (.0475, .004), (.0450, .0110), (0, .0125)], WD, seg=16, dents=4, dent=.0012), take(box((0, .026, .008), (.022, .016, .130), WD, cuts=5, dents=3, tx=.7), 60)]
    for s in (-1, 1): o.append(line([(0, .034, .118), (s * .024, .032, .120), (s * .040, .012, .117 + s * .003), (s * .040, -.006, .118 + s * .003)], [.0062, .0060, .0056, .0062], WD, seg=6, per=2, cap=True)); o.append(line([(s * .022, .006, .008), (s * .047, -.004, .020), (s * .053, -.014, .044)], [.0070, .0068, .0064], WD, seg=6, per=2, cap=True)); o.append(knob((s * .053, -.0145, .0480), .0088, clay('#3E7E78', .4), seg=7, rows=4))
    o.append(knob((0, -.006, .020), (.018, .015, .0100), clay('#3E7E78', .1), seg=9, rows=4))                                                                                                             # a cushion under its foot
    crook(o + c, .0010, 10, 51); return made('cornCello', o + c, 2200, ao=.025)


def cornFern():
    r = random.Random('cornFern'); LE, LD, B, LEAD = clay('#94583A', .3), clay('#6E3D28', .3), clay(BRASS, .7), clay('#66707C', .35); o = []
    # the boot: lead sole, brass toe, two straps
    sole = [(0, -.0600), (.0170, -.0560), (.0245, -.040), (.0225, .010), (.0200, .036), (0, .0450), (-.0200, .036), (-.0225, .010), (-.0245, -.040), (-.0170, -.0560)]
    o.append(cut([(x, -y) for x, y in sole], .0190, LEAD, loc=(0, 0, .0095), rot=(-PI / 2, 0, 0), bev=.0034, per=2, back=False))
    o += [take(ell(nm('foot'), (0, -.024, .0330), (.0225, .0330, .0190), LE, sub=4, power=.86, dents=3, dent=.0014), 130), take(ell(nm('toe'), (0, -.0420, .0300), (.0222, .0185, .0168), B, sub=4, power=.88, dents=3, dent=.0014), 120)]
    o.append(spun([(.0235, .016), (.0250, .034), (.0235, .055), (.0245, .078), (.0275, .100)], LE, loc=(0, .016, 0), seg=14, dents=5, dent=.0016)); o.append(spun([(.0280, .098), (.0330, .101), (.0335, .108), (.0295, .1130), (.0225, .1060)], LD, loc=(0, .016, 0), seg=14, lump=.0010)); o.append(coin((0, .016, .1065), (0, 0, 1), .0246, clay('#4A3124'), seg=12))
    for z, R in ((.058, .0262), (.082, .0278)): o.append(spun([(R - .0015, z - .0058), (R + .0022, z - .0040), (R + .0022, z + .0040), (R - .0010, z + .0058)], LD, loc=(0, .016, 0), rot=(.06, 0, 0), seg=14)); o.append(take(box((.006, .013 - R - .0035, z - .0060), (.0150, .0060, .0140), B, cuts=3, dents=0), 24))
    o.append(line([(-.022, -.012, .044), (0, -.022, .0550), (.022, -.012, .044)], .0062, LD, seg=5, per=2)); o.append(take(box((.004, -.0265, .0490), (.0140, .0056, .0120), B, cuts=3, dents=0, rot=(-.5, 0, 0)), 24))
    # the fern
    gr = ['#6FA045', '#8DB852', '#57893F', '#A2C45E']; base = V((0, .012, .104))
    def frond(a, R, H, L, mat, n=8, seed=0):
        d = V((math.cos(a), math.sin(a), 0)); sd = V((-d.y, d.x, 0)); q = random.Random(seed); P = [base + d * R * .10, base + d * R * .30 + V((0, 0, H * .52)), base + d * R * .66 + V((0, 0, H * .92)), base + d * R * .98 + V((0, 0, H * .80)), base + d * R * 1.14 + V((0, 0, H * .46))]; sw = q.uniform(-.012, .012)
        C = lambda t: (lambda x, i: K._cr(*[P[max(0, min(4, i + k))] for k in (-1, 0, 1, 2)], x - i))(t * 4, min(3, int(t * 4))) + sd * sw * t * t
        T = lambda t: (C(min(1, t + .03)) - C(max(0, t - .03))).normalized(); bm = bmesh.new()
        for i in range(n):
            t = .17 + .80 * (i + .5) / n; w = L * math.sin(PI * min(1, .20 + .72 * (i + .5) / n)) ** .8
            for s in (-1, 1):
                M = C(t); up = T(t).cross(sd).normalized(); up = up if up.z > 0 or up.dot(d) < 0 else -up; ax = (sd * s + T(t) * .42 - V((0, 0, .24))).normalized(); wd = (T(t) - ax * T(t).dot(ax)).normalized() * w * .37; e = M + ax * w * 1.05; k = M + ax * w * .44
                v = [bm.verts.new(x) for x in (M - ax * .001, k + wd, e, k - wd, k + up * w * .13)]
                for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 2, 1), (0, 3, 2)): bm.faces.new([v[g] for g in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); lf = lean(K._finish(nm('frond'), bm, mat, lump=0, dents=0)); return [bright(lf, .55), line([C(i / 5) for i in range(6)], [.0036, .0034, .0030, .0024, .0017, .0010], clay('#62803A', .2), seg=3, per=1)]
    for k, (a, R, H, L) in enumerate(((-1.50, .054, .088, .0310), (-.55, .060, .126, .0310), (.35, .052, .150, .0290), (1.45, .040, .150, .0270), (2.55, .050, .146, .0290), (-2.55, .058, .120, .0310), (-2.10, .056, .056, .0270), (-.98, .058, .060, .0270), (1.9, .014, .192, .0290))):
        o += frond(a - .42, R, H, L, clay(gr[k % 4], .2), seed=k)
    for x, y, h, s in ((-.012, -.004, .052, 1), (.012, -.002, .070, -1)):                                                                                                               # two that have not opened yet
        p = base + V((x, y, 0)); o.append(line([p, p + V((s * -.002, -.002, h * .6)), p + V((s * .002, -.004, h)), p + V((s * .0110, -.005, h + .0050)), p + V((s * .0140, -.005, h - .0050)), p + V((s * .0070, -.005, h - .0065))], [.0036, .0038, .0042, .0044, .0038, .0028], clay('#BBD06A', .25), seg=4, per=2, cap=True))
    move(o, (0, .004, 0), (0, 0, .42)); crook(o, .0010, 10, 53); return made('cornFern', o, 2200, fit=0.98, ao=.03)


def cornGram():
    MU, MD, W, B, CR = clay('#DDA338', .3), clay('#B87A26', .3), clay('#7A4A2A', .2), clay(BRASS, .7), clay('#F3E4C6', .3); o = []; T = .1130
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(line([(sx * .038, sy * .030, .024), (sx * .041, sy * .033, .012), (sx * .044, sy * .036, 0)], [.0080, .0062, .0050], W, seg=6, per=1))
    o += [take(box((0, 0, .018), (.100, .084, .082), MU, cuts=6, dents=6, dent=.0016), 104), take(box((0, 0, .099), (.112, .096, .013), W, cuts=5, dents=3, round_=.6), 70), take(box((0, 0, .014), (.106, .090, .009), W, cuts=4, round_=.6), 50)]
    for s in (-1, 1):
        o.append(take(box((s * .0232, -.0405, .030), (.0400, .0080, .060), MD, cuts=4, dents=2, round_=.5), 40)); o.append(knob((s * .0060, -.0465, .060), .0042, B, seg=7, rows=3))
        o.append(cut([(0, .020), (.0085, .012), (.0125, 0), (.0085, -.012), (0, -.020), (-.0085, -.012), (-.0125, 0), (-.0085, .012)], .0040, CR, loc=(s * .0250, -.0455, .060), bev=.0014, back=False))
        for i in range(3): o.append(line([(s * .0250 - .0085 + i * .0010, -.0480, .052 + i * .008), (s * .0250, -.0482, .0495 + i * .008), (s * .0250 + .0085 - i * .0010, -.0480, .052 + i * .008)], .0015, MD, seg=3, per=1))
    # crank
    o += [line([(.050, -.010, .070), (.0600, -.010, .070), (.0610, -.010, .055)], .0030, B, seg=5, per=1, cap=True), knob((.0640, -.010, .0545), (.0060, .0045, .0045), clay(RUST, .4), seg=7, rows=3)]
    # turntable and record
    rx, ry = -.0060, -.0060; o.append(spun([(.0400, T - .002), (.0415, T + .0015), (.0400, T + .0040), (0, T + .0040)], clay('#8E3B28', .2), loc=(rx, ry, 0), seg=20, dents=0)); z = T + .0045
    d = [spun([(.0375, 0), (.0385, .0014), (.0375, .0030), (.0130, .0030)], clay('#2B2330', .75), loc=(rx, ry, z), seg=22, lump=0, dents=0), loop((rx, ry, z + .0028), .0260, .0013, clay('#6A5872', .7), n=15, sides=3), spun([(.0135, .0026), (.0130, .0042), (0, .0044)], clay('#E8604A', .4), loc=(rx, ry, z), seg=14, lump=0, dents=0), knob((rx, ry, z + .0055), .0026, B, seg=6, rows=3), knob((rx + .0085, ry, z + .0046), (.0024, .0024, .0010), CR, seg=6, rows=3)]
    # elbow of brass
    J = V((.0300, .0300, T)); o += [spun([(.0130, 0), (.0120, .006), (.0080, .010), (0, .010)], B, loc=J, seg=12), line([J + V((0, 0, .006)), J + V((0, .002, .032)), J + V((-.002, .000, .050)), J + V((-.012, -.010, .066))], [.0072, .0070, .0074, .0090], B, seg=7, per=1)]
    o.append(line([J + V((0, 0, .016)), J + V((-.004, -.030, .020)), J + V((-.020, -.044, .011))], [.0044, .0038, .0040], B, seg=6, per=2, cap=True)); o.append(knob(J + V((-.021, -.045, .0080)), (.0058, .0058, .0050), B, seg=7, rows=3))
    # the horn: a whelk that has been very loud all its life
    N, g0, R0, r0, H = 3.1, 1.62, .0185, .0245, .0980; SH, ST = clay('#F1DDBC', .35), clay('#C9743F', .35)
    def S(s, ph, k=1.0):
        th = TAU * N * min(s, 1); g = g0 ** (N * (min(s, 1) - 1)); er = V((math.cos(th), math.sin(th), 0)); C = er * R0 * g + V((0, 0, -H * g)); q = r0 * g * k
        if s > 1: x = (s - 1) / .25; C += V((-math.sin(th), math.cos(th), 0)) * .030 * x + er * .006 * x; q = r0 * k + .0085 * k * x ** 1.6
        return C + er * q * math.cos(ph) + V((0, 0, 1)) * q * math.sin(ph) * 1.22
    mid = lambda s: (S(s, 0) + S(s, PI)) / 2
    th = TAU * N; tn = V((-math.sin(th), math.cos(th), 0)); D = V((-.62, -.78, .16)).normalized(); A = V((.80, -.04, .56)); A = (A - D * A.dot(D)).normalized(); X1 = tn.cross(V((0, 0, 1))); M = Matrix((D.cross(A), D, A)).transposed() @ Matrix((X1, tn, V((0, 0, 1))))
    O = mid(1.25); at = V((-.0260, -.0230, .1930)); W_ = lambda p: at + M @ (p - O)
    sm = lambda v: .20 + 1.05 * v ** .80; sh = skin(lambda u, v: W_(S(sm(v), TAU * u)), 12, 25, SH, closed=True, pick=lambda u, v: 1 if int(u * 12) in (1, 2, 5, 6, 9, 10) and v < .95 else 0, mats=[SH, ST], fin=dict(lump=.0006)); face_away(sh, W_(mid(1.0))); sh['keep'] = 1; o.append(sh)
    inn = skin(lambda u, v: W_(S(1.25 - .15 * v, TAU * u, .92 - .06 * v)), 12, 3, clay('#F28F86', .75), closed=True, fin=dict(lump=.0004)); face_away(inn, W_(mid(1.17)), inward=True); inn['keep'] = 1; o.append(bright(inn, .6)); f = [W_(S(1.12, TAU * i / 12, .90)) for i in range(12)]; c = coin(W_(mid(1.12)), D, .021, clay('#8E3A44', .5), seg=12)
    for v, p in zip(c.data.vertices, f): v.co = p
    o.append(face_away(c, W_(mid(1.0)))); c['keep'] = 1
    o.append(line([W_(S(1.25, TAU * i / 13, .97)) for i in range(14)], .0042, clay('#FBEBD0', .5), seg=5, per=1))
    for i in range(6): s = .60 + i * .085; p = W_(S(s, .95)); n = (p - W_(mid(s))).normalized(); q = .0050 + .0014 * i; o.append(line([p - n * .003, p + n * q], [q * .85, .0012], clay('#FBEBD0', .4), seg=5, per=1, cap=True))
    crook(o + d, .0010, 10, 55); return made('cornGram', {'body': (None, o), 'disc': ((rx, ry, z), d)}, 2200, ao=.03)


# ================================================================ from the roof beam
def wfish(c, L, cols, mark, turn=0, tilt=0, seed=0):
    """a painted wooden fish, side on, looking left. L long. cols: body, fins, mark. mark: band, spots, stripes or scales"""
    A, F, M = (clay(h, .35) for h in cols); r = random.Random(seed); o = []; h = L * .30; t = L * .15
    B = [(-.50, .02), (-.38, .56), (-.12, .92), (.14, .80), (.32, .34), (.38, 0), (.32, -.34), (.12, -.80), (-.14, -.94), (-.38, -.60)]; pts = [(x * L, y * h) for x, y in B]
    o.append(cut(pts, t, A, per=2, bev=L * .030, puff=L * .020)); o.append(cut([(x * L, y * h) for x, y in ((.33, .22), (.50, 1.02), (.60, .92), (.52, 0), (.60, -.92), (.50, -1.02), (.33, -.22))], t * .72, F, bev=L * .016))
    o.append(cut([(x * L, y * h) for x, y in ((-.20, .74), (-.10, 1.46), (.10, 1.36), (.20, .62))], t * .66, F, bev=L * .014)); o.append(cut([(x * L, y * h) for x, y in ((-.02, -.70), (.10, -1.36), (.20, -1.24), (.20, -.52))], t * .62, F, bev=L * .012))
    y = -t / 2 - L * .032; E = V((-.315 * L, y, .16 * h)); o += [knob(E, (L * .075, L * .022, L * .075), clay('#FBF3E0', .5), seg=9, rows=3, lump=.02), knob(E + V((-L * .012, -L * .016, 0)), (L * .036, L * .016, L * .040), eye_black(), seg=7, rows=3)]
    o.append(line([V((-.455 * L, y + L * .02, -.20 * h)), V((-.40 * L, y + L * .004, -.30 * h)), V((-.33 * L, y, -.22 * h))], L * .012, clay('#2A211E', .3), seg=4, per=1))
    if mark == 'stripes':
        for x, k in ((-.13, .80), (.03, .80), (.18, .56)): o.append(line([V((x * L, y + L * .016, k * h)), V(((x - .025) * L, y, 0)), V((x * L, y + L * .016, -k * h))], [L * .016, L * .034, L * .016], M, seg=5, per=1, flat=1))
    if mark == 'spots': o.append(studs([((x * L, y + L * .008, z * h), (0, -1, 0)) for x, z in ((-.13, .34), (.02, -.02), (-.12, -.44), (.10, .46), (.20, .06), (.10, -.42))], L * .042, M, seg=6))
    if mark == 'band': o.append(cut([(x * L, z * h) for x, z in ((-.16, .86), (-.02, .88), (-.06, 0), (-.02, -.88), (-.16, -.88), (-.21, 0))], L * .03, M, loc=(0, y + L * .012, 0), bev=L * .008, back=False)); o.append(cut([(x * L, z * h) for x, z in ((.11, .74), (.19, .60), (.17, 0), (.19, -.56), (.11, -.76), (.07, 0))], L * .03, M, loc=(0, y + L * .012, 0), bev=L * .008, back=False))
    if mark == 'scales':
        for j, x in enumerate((-.12, .03, .17)):
            for z in ((.42, -.42) if j % 2 == 0 else (0,)): o.append(line([V(((x - .02) * L, y + L * .006, (z + .34) * h)), V(((x + .055) * L, y - L * .004, z * h)), V(((x - .02) * L, y + L * .006, (z - .34) * h))], [L * .012, L * .026, L * .012], M, seg=4, per=1))
    return move(o, c, (0, tilt, turn))


def hangFish():
    W = clay('#B98650', .15); st = hook(); o = [cord((0, 0, -.010), (0, 0, -.026)), line([(-.040, 0, -.0315), (0, 0, -.0265), (.041, 0, -.0330)], [.0038, .0046, .0038], W, seg=6, per=2, cap=True)]
    F = [((-.0300, -.004, -.0600), .0440, (RUST, MUST, CREAM), 'stripes', .10, .06), ((.0300, .004, -.0760), .0460, (TEAL, '#E8854A', '#BFE3D8'), 'spots', -.12, -.05), ((-.0270, .004, -.1080), .0470, ('#E9B542', '#4F7F9C', '#FBEFCF'), 'band', -.10, -.05), ((.0280, -.004, -.1290), .0420, ('#EFE0C2', '#B5486A', '#B5486A'), 'scales', .12, .08)]
    for i, (c, L, cols, m, tu, ti) in enumerate(F): o += wfish(c, L, cols, m, tu, ti, i)
    for x, x2, a, b in ((-.0385, -.0300, F[0], F[2]), (.0395, .0300, F[1], F[3])):
        o.append(cord((x, 0, -.032), V(a[0]) + V((.001, 0, a[1] * .30)))); o.append(cord(V(a[0]) - V((0, 0, a[1] * .26)), V(b[0]) + V((0, 0, b[1] * .32)))); o.append(knob((x, 0, -.0325), .0055, clay(RUST if x < 0 else TEAL, .4), seg=6, rows=3))
    o += [cord((0, 0, -.030), (0, 0, -.0420)), knob((0, 0, -.0465), .0068, clay('#F6EFE0', .8), seg=8, rows=5)]
    return made('hangFish', {'body': (None, st), 'swing': ((0, 0, 0), o)}, 1700, fit=0.985, ao=.014, ground=False)


def hangGlass():
    r = random.Random('hangGlass'); st = hook(); D = clay('#C9B795', .1); o = [cord((0, 0, -.010), (-.036, 0, -.0290)), cord((0, 0, -.010), (.038, 0, -.0290)), line([(-.0520, .002, -.0335), (-.030, 0, -.0295), (.002, -.001, -.0320), (.030, 0, -.0290), (.0520, 0, -.0325)], [.0048, .0062, .0068, .0060, .0042], D, seg=7, per=2, cap=True), line([(.016, 0, -.030), (.024, -.003, -.0205), (.031, -.002, -.0190)], [.0040, .0030, .0014], D, seg=5, per=1, cap=True)]
    G = ['#7FD0BE', '#3F9FC4', '#A9DB8C', '#F1B04C', '#4F7FD0', '#D6F0E4', '#57B48A', '#E98A7E']
    def bit(c, s, h, k):                                                                          # a thick crumb, tumbled round, glazed so that it catches the lamp
        q = random.Random(k); return knob(c, (s * q.uniform(.94, 1.12), s * .62, s * q.uniform(.98, 1.26)), clay(h, .7), rot=(q.uniform(-.2, .2), q.uniform(-.7, .7), q.uniform(-.3, .3)), seg=9, rows=5, lump=.075)
    k = 0
    for x, zs in ((-.0440, (-.058, -.082, -.106)), (-.0235, (-.070, -.098, -.127)), (.0235, (-.064, -.091, -.119)), (.0440, (-.055, -.078))):
        y = r.uniform(-.004, .004); o.append(cord((x, 0, -.032), (x, y, zs[-1] + .006), r=.0011, col='#E8D9B4'))
        for z in zs: o.append(bright(bit((x + r.uniform(-.0015, .0015), y, z), r.uniform(.0098, .0120), G[k % 8], k), .6)); k += 1
    # the hag stone in the middle: look through it and you see who is really there
    c = V((0, -.002, -.0830)); o.append(cord((.003, 0, -.032), (.004, -.002, -.0740), r=.0018))
    def f(u, v):                                                                                  # out from the hole and round the edge
        a, b = TAU * u, TAU * v; out = .0215 + .0022 * math.sin(a * 2 + .6) + .0012 * math.sin(a * 3); inn = .0052 + .0008 * math.sin(a * 2); m, q = (out + inn) / 2, (out - inn) / 2; x = m + q * math.cos(b); k = (out - x) / (out - inn); return c + V((x * math.cos(a) + .0040 * k, .0080 * math.sin(b), x * math.sin(a) * .94 + .0048 * k))
    h = skin(f, 16, 7, clay('#80858E', .25), closed=True, fin=dict(lump=.0008, dents=3, dent=.0010)); face_away_ring(h, c + V((.002, 0, .002)), .0130); h['keep'] = 1; o.append(h); o.append(line([V(f(u, .74)) + V((0, -.0012, 0)) for u in (.30, .36, .42, .48, .55)], [.0010, .0022, .0026, .0022, .0010], clay('#E8E4D8', .3), seg=4, per=1))
    o.append(cord((0, -.002, -.1040), (0, -.002, -.1330), r=.0011, col='#E8D9B4')); o.append(bright(bit((0, -.002, -.1180), .0090, '#D6F0E4', 21), .6)); o.append(knob((0, -.002, -.1370), (.0075, .0060, .0090), clay('#F1B04C', .7), seg=8, rows=5))
    return made('hangGlass', {'body': (None, st), 'swing': ((0, 0, 0), o)}, 1500, fit=.985, ao=.014, ground=False)


def face_away_ring(o, c, R):
    """a doughnut standing in the xz plane: make every face look out of its own tube"""
    s = 0; c = V(c)
    for f in o.data.polygons: d = f.center - c; m = V((d.x, 0, d.z)).normalized() * R; s += (d - m).dot(f.normal)
    if s < 0: o.data.flip_normals()


def hangHerb():
    r = random.Random('hangHerb'); st = hook(); W = clay('#9A6A3C', .15); T = clay('#D8BC84'); o = [cord((0, 0, -.010), (-.044, 0, -.0290), r=.0018), cord((0, 0, -.010), (.044, 0, -.0290), r=.0018), line([(-.0505, 0, -.0310), (0, 0, -.0290), (.0505, 0, -.0315)], [.0048, .0052, .0048], W, seg=6, per=2, cap=True)]
    def bunch(x, L, w, stem, tip, n, seed, top, rad=.0052, shape=(1, 1, 1.5)):                    # upside down: tied stalks above, heads below
        q = random.Random(seed); z0 = -.040; o.append(line([(x, 0, -.0300), (x, -.001, z0)], .0022, T, seg=4, per=1)); o.append(knob((x, 0, z0 - .004), (.0066, .0060, .0052), T, seg=7, rows=3)); o.append(knob((x, 0, z0 + .0030), (.0050, .0046, .0040), clay(stem, .1), seg=6, rows=3))
        o.append(spun([(.0050, z0 - .004), (w * .42, z0 - L * .40), (w * .74, z0 - L * .74), (0, z0 - L * .86)][::-1], clay(top, .1), loc=(x, 0, 0), seg=7, lump=.0012))
        for i in range(5): a = -PI / 2 + (i - 2) * .55; o.append(line([(x + .0052 * math.cos(a), .0050 * math.sin(a), z0 - .006), (x + w * .50 * math.cos(a), w * .50 * math.sin(a), z0 - L * .42), (x + w * .92 * math.cos(a), w * .92 * math.sin(a), z0 - L * .82)], .0017, clay(mix(top, '#C9D08A', .35 if i % 2 else .1), .1), seg=3, per=1))
        for i in range(n): a = i * 2.4; e = math.sqrt((i + .5) / n); d = V((math.cos(a) * e, math.sin(a) * e * .8, 0)); p = V((x, 0, z0 - L * (1 - .30 * e * e) + q.uniform(-.004, .004))) + d * w; o.append(knob(p, tuple(rad * k * q.uniform(.9, 1.15) for k in shape), clay(tint(tip, q, .12), .15), rot=aim(d * .7 + V((0, 0, -1))), seg=6, rows=3))
    bunch(-.0385, .066, .0135, '#6F7F4A', '#8E74B4', 15, 1, '#71834C', .0050, (1, 1, 1.9)); bunch(.0100, .058, .0135, '#7E8F4A', '#7FA24A', 13, 2, '#5F7A3A', .0072, (1, .7, 1.4))
    # a plait of onions
    x = -.0150; o.append(line([(x, 0, -.029), (x, -.002, -.060), (x + .001, -.002, -.112)], [.0034, .0044, .0026], clay('#D9C48E'), seg=5, per=1))
    for i, (dx, z, s) in enumerate(((-.0070, -.066, .0098), (.0066, -.077, .0102), (-.0066, -.0905, .0108), (.0066, -.1020, .0106), (-.0020, -.1160, .0112))):
        c = V((x + dx, -.0050 - .002 * (i % 2), z)); h = ['#D98F3A', '#C8772F', '#E0A04A'][i % 3]; o.append(spun([(0, -s), (s * .62, -s * .80), (s, -.05 * s), (s * .72, s * .62), (s * .22, s * 1.05), (0, s * 1.35)], clay(h, .5), loc=c, rot=(.1, -dx * 40, 0), seg=9, lump=.0004, dents=0)); o.append(knob(c + V((0, -.001, -s * .98)), (.0030, .0030, .0020), clay('#EBDCC0'), seg=5, rows=3))
    # and one dried pipefish, for the soup or for luck
    x = .0420; F, FD = clay('#C9964F', .3), clay('#8A5A2C', .25); P = [(x, -.002, -.0420), (x + .002, -.003, -.054), (x + .004, -.004, -.072), (x + .001, -.004, -.092), (x - .004, -.004, -.108), (x - .003, -.004, -.1235)]; Q = [.0018, .0028, .0046, .0064, .0066, .0056]
    o += [line([(x, 0, -.0300), (x, -.002, -.0420)], .0018, T, seg=4, per=1), knob((x, -.002, -.0425), .0042, T, seg=6, rows=3), line(P, Q, F, seg=7, per=2)]
    h = V((x - .0010, -.0046, -.1300)); o += [knob(h, (.0082, .0062, .0078), F, rot=(0, .5, 0), seg=9, rows=5, lump=.02), line([h + V((-.0050, 0, -.0030)), h + V((-.0135, 0, -.0075)), h + V((-.0225, 0, -.0110))], [.0042, .0026, .0024], F, seg=6, per=1), knob(h + V((-.0235, 0, -.0114)), (.0026, .0036, .0044), FD, rot=(0, .4, 0), seg=6, rows=3)]
    o += [knob(h + V((-.0016, -.0058, .0014)), .0034, clay('#F3E4BE', .4), seg=7, rows=3), knob(h + V((-.0020, -.0084, .0014)), .0021, eye_black(), seg=6, rows=3), cut([(0, .010), (.0085, .0060), (.0095, -.004), (0, -.010)], .0028, FD, loc=(x + .0055, -.004, -.0900)), cut([(-.0020, -.002), (.0020, -.002), (.0070, .0060), (0, .0090), (-.0070, .0060)], .0028, FD, loc=(x + .0010, -.003, -.0400))]
    for i in range(6): t = .9 + i * .72; j = int(t); q = K._cr(*[V(P[max(0, min(5, j + k))]) for k in (-1, 0, 1, 2)], t - j); w = Q[j] + (Q[min(5, j + 1)] - Q[j]) * (t - j) + .0004; o.append(line([q + V((-w, 0, .0004)), q + V((-w * .6, -w * .8, -.0004)), q + V((w * .6, -w * .8, -.0004)), q + V((w, 0, .0004))], .0012, FD, seg=3, per=1))
    crook(o, .0008, 14, 63); return made('hangHerb', {'body': (None, st), 'swing': ((0, 0, 0), o)}, 2000, fit=.975, ao=.016, ground=False)


def hangWhale():
    B1, B2, ST, CANE = clay('#4F7F9C', .1), clay('#7FB0C6', .1), clay('#C9A56C', .15), clay('#B9763A', .2); st = hook(); o = []
    X = [(-.0530, .0070), (-.0490, .0175), (-.0340, .0250), (-.0130, .0265), (.0080, .0215), (.0240, .0135), (.0350, .0080), (.0430, .0055)]; Z0 = -.0980                      # head to the left
    C = lambda x: Z0 + .011 * max(0, (x + .005) / .048) ** 2
    def R(x): i = max(0, min(len(X) - 2, sum(x > a for a, _ in X) - 1)); t = max(0, min(1, (x - X[i][0]) / (X[i + 1][0] - X[i][0]))); return K._cr(*[X[max(0, min(len(X) - 1, i + k))][1] for k in (-1, 0, 1, 2)], t)
    def hull(x, a, k=1.0): q = R(x) * k; return V((x, q * .86 * math.cos(a), C(x) + q * math.sin(a)))                                                                              # a: PI looks into the room, PI / 2 is up
    xs = lambda v: -.0530 + .0960 * v; lo = .10
    back = skin(lambda u, v: hull(xs(v), lo + (PI - 2 * lo) * u), 8, 12, B1, fin=dict(lump=.0007)); face_away(back, (0, 0, Z0)); back['keep'] = 1; o.append(back)
    bel = skin(lambda u, v: hull(xs(.01 + .96 * v), PI - lo + (PI + 2 * lo) * u, .97), 7, 11, glow('#FFCF7A', 1.7), fin=dict(lump=.0005)); face_away(bel, (0, 0, Z0)); bel['keep'] = 1; o.append(bel)
    for v in (.16, .34, .52, .70): o.append(line([hull(xs(v), PI - lo + .05 + (PI + 2 * lo - .1) * i / 5, 1.02) for i in range(6)], .0017, CANE, seg=3, per=1))                    # ribs of split cane
    for a in (lo, PI - lo): o.append(line([hull(xs(v), a, 1.03) for v in (0, .1, .28, .5, .75, 1)], .0026, ST, seg=4, per=1))
    o.append(knob((-.0525, 0, Z0 + .002), (.0040, .0062, .0072), B1, seg=8, rows=3))
    # flukes and flippers
    tl = V((.0400, 0, C(.043))); o.append(line([tl - V((.004, 0, .002)), tl + V((.0050, 0, .0050)), tl + V((.0085, 0, .0140))], [.0070, .0056, .0050], B1, seg=6, per=1))
    for s in (-1, 1): o.append(cut([(0, -.004), (.0060, .0050), (.0170, .0120), (.0215, .0100), (.0165, .0010), (.0060, -.0060)], .0050, B1, loc=tl + V((.0080, 0, .0150)), rot=(0, (.35 if s > 0 else -.15), 0 if s > 0 else PI)))
    for s in (-1, 1): p = hull(-.0190, PI - lo if s < 0 else lo, 1.0); o.append(line([p, p + V((.0070, s * .0070, -.0100)), p + V((.0180, s * .0100, -.0190))], [.0072, .0080, .0022], B2, seg=6, per=2, flat=.5, cap=True))
    # patches, glued on by somebody small
    def pat(x, a, w, h, col, seed=0):
        P = lambda u, v: hull(x + (u - .5) * w, a + (v - .5) * h, 1.04); g = skin(P, 2, 2, clay(col, .1), fin=dict(lump=.0005)); face_away(g, (x, 0, C(x))); g['keep'] = 1; o.append(g)
        o.append(studs([(P(u, v), hull(x, a) - V((x, 0, C(x)))) for u, v in ((.08, .10), (.92, .08), (.06, .92), (.94, .90))], .0014, clay('#5A3520'), seg=4))
    pat(.0060, PI - .62, .0180, .72, MUST); pat(-.0160, PI - 1.02, .0150, .52, CREAM); pat(.0245, PI - .75, .0130, .90, RUST)
    e = hull(-.0370, PI - .42, 1.0); o += [knob(e, (.0056, .0026, .0056), clay('#F6EFE0', .5), rot=(0, 0, -.35), seg=8, rows=3), knob(e + V((-.0004, -.0022, -.0004)), (.0036, .0020, .0038), eye_black(), rot=(0, 0, -.35), seg=7, rows=3), line([e + V((-.0060, -.0004, .0036)), e + V((0, -.0024, .0056)), e + V((.0060, -.0006, .0042))], .0018, clay('#355A72'), seg=4, per=1)]
    # a spout of curled paper
    b = V((-.0330, 0, C(-.033) + R(-.033) * .97)); SP = clay('#DCEFF0', .2)
    for s in (-1, 1): o.append(line([b, b + V((s * .0014, 0, .0110)), b + V((s * .0085, 0, .0180)), b + V((s * .0140, 0, .0130)), b + V((s * .0105, 0, .0085))], [.0034, .0032, .0032, .0028, .0016], SP, seg=5, per=2, cap=True))
    # the stick it hangs from, and a star under its chin
    o += [cord((0, 0, -.010), (0, 0, -.0260)), line([(-.0220, 0, -.0290), (0, 0, -.0265), (.0230, 0, -.0285)], [.0032, .0040, .0032], ST, seg=6, per=1, cap=True), cord((-.0170, 0, -.029), (-.0150, 0, C(-.015) + R(-.015))), cord((.0190, 0, -.029), (.0180, 0, C(.018) + R(.018)))]
    q = V((-.0120, 0, Z0 - .0255)); o.append(cord(q, q - V((0, 0, .0110)))); o += star5(q - V((0, -.001, .0190)), .0100, clay('#F0B93E', .3), .0, None, .34)
    move(o, (0, 0, -.0010), (0, 0, 0), .855); return made('hangWhale', {'body': (None, st), 'swing': ((0, 0, 0), o)}, 1700, ao=.016, ground=False)


def hangLantern():
    st = hook(); o, g = [], []; W = clay('#5A3520', .2)
    o += [cord((0, 0, -.010), (0, 0, -.0240), r=.0018), line([(-.0340, 0, -.0290), (-.010, 0, -.0250), (.012, 0, -.0255), (.0380, 0, -.0300)], [.0036, .0046, .0046, .0036], clay('#8A5A34', .15), seg=6, per=1, cap=True)]
    L = [((-.0255, .002, -.0640), .0290, .84, '#F0553A', '#7A2A20', 8), ((.0300, .000, -.0900), .0235, 1.02, '#FFC24A', '#A8622A', 7), ((-.0100, -.004, -.1240), .0195, .92, '#8FE0C4', '#2F6F68', 7)]
    for (c, q, sq, h, rib, n), x in zip(L, (-.0285, .0320, .0020)):
        c = V(c); H = q * sq; prof = [(q * .34, -H * .93), (q * .72, -H * .70), (q * .96, -H * .30), (q, H * .05), (q * .93, H * .40), (q * .68, H * .74), (q * .34, H * .93)]
        g.append(spun(prof, glow(h, 1.5), loc=c, seg=12, lump=.0008, dents=0))
        for k in (1, 2, 3, 4, 5): o.append(loop(c + V((0, 0, prof[k][1])), prof[k][0] * 1.012, .0014 if k != 3 else .0018, clay(rib, .2), n=11, sides=3))
        o.append(spun([(q * .30, H * .86), (q * .42, H * .90), (q * .40, H * 1.06), (q * .16, H * 1.12), (0, H * 1.12)], W, loc=c, seg=10)); o.append(spun([(0, -H * 1.08), (q * .30, -H * 1.06), (q * .40, -H * .98), (q * .32, -H * .86)], W, loc=c, seg=10))
        o.append(cord((x, 0, -.0290), c + V((0, 0, H * 1.10)))); b = c - V((0, 0, H * 1.06)); o.append(knob(b - V((0, 0, .0020)), .0036, clay(BRASS, .6), seg=6, rows=3)); o.append(spun([(.0050, -.0150), (.0044, -.0080), (.0018, -.0040)], clay(h, .2), loc=b, seg=7, lump=.0004)); o.append(coin(b - V((0, 0, .0150)), (0, 0, -1), .0050, clay(rib), seg=7))
    move(o + g, (0, 0, 0), (0, 0, 0), .98); crook(o + g, .0006, 14, 65); return made('hangLantern', {'body': (None, st), 'swing': ((0, 0, 0), o), 'glow': ((0, 0, 0), g)}, 1900, ao=.012, ground=False, parents={'glow': 'swing'})


def hangPans():
    st = hook(); I, CU, CD, EN = clay('#3C4148', .5), clay('#D8743A', .75), clay('#9C4A24', .6), clay('#EFE3C8', .6); o = []; ZB = -.0360
    for s in (-1, 1): o.append(line([(0, 0, -.0100), (s * .0420, 0, ZB)], .0019, I, seg=5, per=1))
    o.append(line([(-.0520, 0, ZB + .0030), (-.0470, 0, ZB), (0, 0, ZB - .0005), (.0470, 0, ZB), (.0520, 0, ZB + .0030)], .0036, I, seg=7, per=1, cap=True))
    def shook(x, z): o.append(line([(x, .0030, ZB + .001), (x, -.0002, ZB + .0044), (x, -.0036, ZB + .0010), (x, -.0036, ZB - .0050), (x, -.0010, ZB - .0095), (x, .0014, ZB - .0060)], .0015, I, seg=4, per=1))
    def pan(x, z, r, d, seg, tilt=0):                                                             # its shining inside looks at the room
        y = .006; o.append(spun([(r * .80, 0), (r * .98, d * .92), (r * 1.06, d), (r * 1.04, d + .0012), (r * .92, d * .94), (r * .76, .0032), (r * .30, .0026), (0, .0026)], CU, loc=(x, y, z), rot=(PI / 2, 0, 0), seg=seg)); o.append(spun([(0, -.0005), (r * .80, 0), (r * .98, d * .92)], CD, loc=(x, y + .0006, z), rot=(PI / 2, 0, 0), seg=max(10, seg - 6)))
        o.append(line([(x, y - d * .75, z + r * .96), (x, y - d * .9, z + r + .010), (x, y - d * .6, ZB - .0165)], [.0036, .0030, .0040], I, seg=6, per=1, flat=.8)); o.append(loop((x, y - d * .6, ZB - .0120), .0036, .0016, I, rot=(PI / 2, 0, 0), n=8, sides=4)); shook(x, z)
        for s in (-1, 1): o.append(knob((x + s * .0026, y - d - .0016, z + r * .97), .0015, clay(BRASS, .7), seg=5, rows=3))
    pan(-.0385, -.0860, .0150, .0100, 16); pan(.0100, -.1210, .0225, .0085, 20)
    # ladle
    x = -.0165; shook(x, 0); o.append(line([(x, -.0010, ZB - .0060), (x, .0010, ZB - .0110), (x, 0, -.0800), (x, 0, -.1260)], [.0020, .0028, .0026, .0030], clay('#8E979C', .6), seg=6, per=1, cap=True)); o.append(warp(spun([(0, -.0085), (.0070, -.0065), (.0105, 0), (.0112, .0010), (.0098, .0006), (.0060, -.0045), (0, -.0062)], clay('#8E979C', .6), loc=(0, 0, 0), seg=12), lambda p: V((p.x + x, p.y - .0080, p.z - .1300 + p.y * .35))))
    # colander: a dome full of holes, two ears
    x, z = .0385, -.0700; shook(x, z); o.append(spun([(.0170, 0), (.0182, .0012), (.0168, .0030), (.0150, .0070), (.0100, .0115), (0, .0135)], EN, loc=(x, .004, z), rot=(PI / 2, 0, 0), seg=16)); o.append(loop((x, .0036, z), .0174, .0024, clay(RUST, .4), rot=(PI / 2, 0, 0), n=16, sides=4))
    for s in (-1, 1): o.append(line([(x + s * .0060, .003, z + .0160), (x + s * .0050, .001, z + .0235), (x, .000, z + .0258)], .0021, clay(RUST, .4), seg=5, per=1)) ; o.append(line([(x + s * .0060, .003, z - .0160), (x + s * .0050, .002, z - .0225), (x, .002, z - .0240)], .0021, clay(RUST, .4), seg=5, per=1))
    hl = []; 
    for n, q in ((1, 0), (6, .0062), (10, .0118)):
        for i in range(n): a = i * TAU / n + q * 90; y = {0: .0135, .0062: .0127, .0118: .0098}[q]; hl.append(((x + q * math.cos(a), .004 - y - .0002, z + q * math.sin(a)), (q * math.cos(a) * 60, -1, q * math.sin(a) * 60)))
    o.append(studs(hl, .0015, clay('#4A4038'), seg=5, flat=.25))
    move(o, (0, 0, -.0002), (0, 0, 0), .975); crook(o, .0005, 14, 67); return made('hangPans', {'body': (None, st), 'swing': ((0, 0, 0), o)}, 2000, fit=0.985, ao=.014, ground=False)


def hangGulls():
    st = hook(); D, WH, GR, BK, YE = clay('#C9B795', .1), clay('#F6F0E2', .25), clay('#A3B4C2', .2), clay('#39424B', .2), clay('#EDAA2E', .4); o = []
    o += [cord((0, 0, -.010), (0, 0, -.0230), r=.0018), line([(-.0420, 0, -.0290), (-.012, 0, -.0245), (.014, .001, -.0265), (.0430, 0, -.0255)], [.0036, .0052, .0050, .0034], D, seg=7, per=2, cap=True), line([(0, -.0260, -.0285), (0, 0, -.0290), (0, .0260, -.0280)], [.0032, .0044, .0032], D, seg=6, per=1, cap=True)]
    def gull(c, k, beat, yaw, bank, fish=False):
        c = V(c); g = [knob((0, 0, 0), (.0100 * k, .0150 * k, .0098 * k), WH, rot=(.12, 0, 0), seg=10, rows=6, lump=.02), knob((0, -.0125 * k, .0060 * k), (.0078 * k, .0078 * k, .0074 * k), WH, seg=9, rows=5, lump=.02), line([(0, -.0185 * k, .0050 * k), (0, -.0240 * k, .0036 * k), (0, -.0278 * k, .0012 * k)], [.0036 * k, .0030 * k, .0012 * k], YE, seg=6, per=1, cap=True)]
        for s in (-1, 1): g.append(knob((s * .0052 * k, -.0176 * k, .0080 * k), .0019 * k, eye_black(), seg=6, rows=3, lump=0))
        g.append(cut([(-.0050 * k, 0), (.0050 * k, 0), (.0080 * k, -.0130 * k), (0, -.0150 * k), (-.0080 * k, -.0130 * k)], .0032, WH, loc=(0, .0120 * k, 0), rot=(1.25, 0, 0)))
        for s in (-1, 1):                                                                         # a wing is two boards: the arm lifts, the hand trails
            a, b = beat; P = [V((s * .0060 * k, 0, .0030 * k))]; P.append(P[0] + V((s * .0165 * k * math.cos(a), 0, .0165 * k * math.sin(a)))); P.append(P[1] + V((s * .0190 * k * math.cos(b), .0030 * k, .0190 * k * math.sin(b)))); wd = [.0088 * k, .0082 * k, .0024 * k]; bm = bmesh.new(); rows = []
            for i, (p, w) in enumerate(zip(P, wd)):
                n = V((-s * math.sin((a, (a + b) / 2, b)[i]), 0, math.cos((a, (a + b) / 2, b)[i]))); f = V((0, -.80, -.0)) + n * .60; f = f.normalized(); up = V((s, 0, 0)).cross(f).normalized(); q = .0018 * k * (1 - .35 * (i == 2)); up = n * .8 + V((0, .6, 0)) if up.z > 0 else n * .8 + V((0, .6, 0)); up = up.normalized() * q
                rows.append([p - f * -w * 1.0 + up * .2, p + up, p - f * w * 1.0 + up * .2, p - up])
            m = P[1] + (P[2] - P[1]) * .55; r_ = [rows[1][j] + (rows[2][j] - rows[1][j]) * .52 for j in range(4)]
            for A, B, mat in ((rows[0], rows[1], GR), (rows[1], r_, GR), (r_, rows[2], BK)):
                bm = bmesh.new(); va, vb = [bm.verts.new(x) for x in A], [bm.verts.new(x) for x in B]
                for j in range(4): bm.faces.new((va[j], va[(j + 1) % 4], vb[(j + 1) % 4], vb[j]))
                bm.faces.new(va[::-1]); bm.faces.new(vb); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); g.append(lean(K._finish(nm('wing'), bm, mat, lump=0, dents=0)))
        if fish: g += [knob((.0010, -.0265 * k, -.0045 * k), (.0036 * k, .0030 * k, .0086 * k), clay('#EE7A3A', .6), seg=7, rows=4), cut([(-.0010, .001), (.0010, .001), (.0052, -.0065), (0, -.0045), (-.0052, -.0065)], .0026, clay('#EE7A3A', .6), loc=(.0010, -.0265 * k, -.0120 * k))]
        move(g, c, (0, bank, yaw)); return g
    G = [((-.0235, -.006, -.0580), .98, (.75, .30), .45, .05, False), ((.0245, .004, -.0880), 1.04, (.30, -.38), -.40, -.10, False), ((-.0130, -.004, -.1330), 1.08, (-.05, -.62), .30, .08, True)]
    for (c, k, b, y, bk, f), (x, yy) in zip(G, ((-.0330, 0), (.0340, 0), (0, -.0220))): o += gull(c, k, b, y, bk, f); o.append(cord((x, yy, -.0275), V(c) + V((0, .001, .0085 * k))))
    move(o, (0, 0, -.0006), (0, 0, 0), .91); return made('hangGulls', {'body': (None, st), 'swing': ((0, 0, 0), o)}, 1700, fit=0.985, ao=.014, ground=False)


# ================================================================ on the window sill
def sillShip():
    W, GL, GR, SEA, CR = clay('#7A4A2A', .2), clay('#B9DCD6', .85), clay('#D3EBE4', .9), clay('#2F8390', .5), clay('#F8F0DC', .1); o = []; Z = .0315; R = .0205; X0, X1 = -.0270, .0130
    # the cradle
    for x in (-.0190, .0060): o.append(cut([(-.0150, 0), (-.0125, .0165), (-.0080, .0175), (-.0050, .0118), (.0050, .0118), (.0080, .0175), (.0125, .0165), (.0150, 0), (.0080, 0), (.0050, .0040), (-.0050, .0040), (-.0080, 0)], .0062, W, loc=(x, 0, 0), rot=(0, 0, PI / 2), bev=.0012))
    o.append(beam((-.0220, 0, .0058), (.0090, 0, .0058), .0090, .0052, W, cuts=2))
    # the bottle: only its back half is there, thick and pale, so you look straight in at the ship
    def shell(u, v, k=1.0):
        x = [(X0, .0), (X0 - .0006, .55), (X0 + .0010, .90), (X0 + .0055, 1.0), (X1 - .0060, 1.0), (X1, .93), (X1 + .0060, .62), (X1 + .0100, .40), (X1 + .0140, .36)]; t = v * 8; i = min(7, int(t)); a, b = x[i], x[i + 1]; px, q = a[0] + (b[0] - a[0]) * (t - i), (a[1] + (b[1] - a[1]) * (t - i)) * R * k
        w = -.62 + (PI + 1.10) * u; return V((px, q * math.sin(w), Z - q * math.cos(w)))
    sh = skin(lambda u, v: shell(u, v), 10, 8, GL, thick=.0022, fin=dict(lump=.0003)); sh['keep'] = 1; o.append(bright(sh, .6))
    for w in (-.62, PI + .48): o.append(line([V((p.x, p.y, p.z)) for p in [shell(0 if w < 0 else 1, v / 8, 1.0) for v in range(1, 9)]], .0019, GR, seg=5, per=1))
    o += [loop((X1 + .0140, 0, Z), .0086, .0026, GR, rot=(0, PI / 2, 0), n=12, sides=5), spun([(.0062, -.0040), (.0070, .0030), (.0064, .0080), (0, .0088)], clay('#C79A62', .1), loc=(X1 + .0140, 0, Z), rot=(0, PI / 2, 0), seg=10)]
    # a sea to sail on
    o.append(take(ell(nm('sea'), (-.0070, .0010, Z - .0125), (.0190, .0150, .0080), SEA, sub=3, power=.8), 90))
    for y, x0 in ((-.0100, -.0200), (-.0050, -.0190)): o.append(line([(x0 + i * .0050, y - .0016, Z - .0066 + (.0016 if i % 2 else -.0004)) for i in range(6)], [.0010, .0018, .0018, .0018, .0018, .0010], clay('#BFE6E2', .4), seg=4, per=1))
    # the ship, under all the sail she has
    B = V((-.0070, -.0040, Z - .0060)); H = clay('#C8402E', .4)
    o.append(cut([(-.0135, .0072), (-.0095, .0050), (.0070, .0046), (.0125, .0082), (.0105, -.0010), (.0060, -.0036), (-.0080, -.0036), (-.0120, .0010)], .0082, H, loc=B, bev=.0016)); o.append(line([B + V((-.0125, -.0042, .0036)), B + V((0, -.0046, .0018)), B + V((.0110, -.0042, .0040))], .0013, clay('#F2C04A', .4), seg=4, per=1))
    for x, h in ((-.0036, .0215), (.0050, .0185)): o.append(line([B + V((x, 0, .003)), B + V((x, 0, h))], .0014, W, seg=5, per=1, cap=True))
    o += [cut([(-.0062, 0), (.0040, .0004), (.0030, .0110), (-.0050, .0106)], .0034, CR, loc=B + V((-.0040, -.0024, .0070)), bev=.0010, puff=.0010), cut([(-.0036, 0), (.0040, .0004), (.0028, .0088), (-.0030, .0084)], .0034, CR, loc=B + V((.0056, -.0024, .0068)), bev=.0010, puff=.0010), cut([(0, 0), (.0070, .0014), (0, .0040)], .0020, clay('#F2C04A', .3), loc=B + V((-.0036, 0, .0188)), bev=.0006)]
    move(o, (.0010, 0, 0), (0, 0, 0), (.85, .90, .92)); crook(o, .0005, 16, 71); return made('sillShip', o, 1500, fit=0.965, ao=.010)


def sillCactus():
    r = random.Random('sillCactus'); G, G2, PK, PK2, SI = clay('#4F8F56', .2), clay('#7DB465', .2), clay('#F0648E', .3), clay('#F9A3B8', .3), clay('#C3C9CC', .75); o = []
    # a thimble, dents and all
    o += [spun([(.0118, 0), (.0135, .0010), (.0128, .0036), (.0132, .0130), (.0146, .0205), (.0160, .0215), (.0162, .0238), (.0140, .0246), (.0126, .0226)], SI, seg=16), coin((0, 0, .0228), (0, 0, 1), .0132, clay('#5B4030'), seg=12)]
    o.append(studs([((.0131 * math.cos(a) * (1 + .010 * j), .0131 * math.sin(a) * (1 + .010 * j), .0068 + .0046 * j), (math.cos(a), math.sin(a), 0)) for j in range(3) for a in [-PI + i * PI / 5 + .3 * j for i in range(6)]], .0014, clay('#7F898E', .6), seg=4, flat=.25))
    # round and ribbed and quite sure of itself
    C = V((0, 0, .0385)); N = 9
    def f(u, v): a = TAU * u; k = 1 + .10 * math.cos(N * a) * math.sin(PI * v) ** .6; q = PI * v; return C + V((.0205 * math.sin(q) * k * math.cos(a), .0205 * math.sin(q) * k * math.sin(a), -.0182 * math.cos(q)))
    b = skin(f, N * 2, 8, G, closed=True, fin=dict(lump=.0005)); face_away(b, C); b['keep'] = 1; o.append(b)
    st = []
    for i in range(N):
        for v in (.30, .46, .62, .78): p = f(i / N, v); st.append((p, (p - C).normalized()))
    o.append(studs(st, .0017, clay('#FBF3D8', .2), seg=4, flat=1.5))
    # the flower
    F = V((.0030, -.0040, .0580)); ax = V((.16, -.42, 1)).normalized(); R = V((0, 0, 1)).rotation_difference(ax).to_matrix(); o.append(line([C + V((.0010, -.001, .0150)), F], [.0048, .0040], G2, seg=6, per=1))
    for ring, n, L, tl, col, w in ((0, 7, .0190, .30, PK, .0076), (1, 5, .0125, .95, PK2, .0060)):
        for i in range(n):
            a = TAU * i / n + ring * .4; d = R @ V((math.cos(a) * math.cos(tl), math.sin(a) * math.cos(tl), math.sin(tl))); q = F + d * L * .52; X = R @ V((-math.sin(a), math.cos(a), 0)); up = d.cross(X); M = Matrix((d, X, up)).transposed(); o.append(knob(q, (L * .54, w, .0030), col, rot=tuple(M.to_euler()), seg=7, rows=4))
    o += [knob(F + ax * .0048, (.0052, .0052, .0044), clay('#F6C23E', .3), seg=7, rows=4)]
    move(o, (0, 0, 0), (0, 0, 0), (.96, .83, 1.0)); crook(o, .0006, 16, 73); return made('sillCactus', o, 1500, fit=0.975, ao=.010)


def sillGull():
    WH, GR, BK, YE, PK = clay('#F8F2E6', .25), clay('#93A8BA', .2), clay('#323A42', .25), clay('#F0AE30', .4), clay('#EE8A5C', .35); o = []; h = []
    o += [spun([(.0155, 0), (.0170, .0030), (.0150, .0085), (0, .0100)], clay('#8E9299', .15), seg=14, lump=.0010, dents=2, dent=.0010), knob((.0095, -.0095, .0088), (.0046, .0040, .0022), clay('#C9BFA8', .2), seg=6, rows=3)]                                                                             # its own stone
    o.append(line([(.0010, -.0010, .0090), (.0016, 0, .0180), (.0010, 0, .0270)], [.0022, .0020, .0026], PK, seg=6, per=1)); o.append(cut([(0, .0030), (.0056, -.0070), (.0024, -.0062), (0, -.0082), (-.0024, -.0062), (-.0056, -.0070)], .0024, PK, loc=(.0010, -.0010, .0106), rot=(PI / 2 - .1, 0, 0), bev=.0007))
    B = V((0, .0020, .0385)); o.append(take(ell(nm('gull'), B, (.0170, .0200, .0158), WH, sub=4, rot=(.18, 0, 0), dents=0), 240)); o.append(knob(B + V((-.0062, -.0110, -.0128)), (.0034, .0044, .0026), PK, seg=6, rows=3))                                                                      # and the other foot, put away for later
    for s in (-1, 1): o.append(take(ell(nm('wing'), B + V((s * .0142, .0050, .0010)), (.0056, .0180, .0105), GR, rot=(.30, s * .16, s * -.12), sub=3, dents=0), 90)); o.append(line([B + V((s * .0140, .0150, -.0030)), B + V((s * .0095, .0200, -.0050)), B + V((s * .0040, .0240, -.0055))], [.0060, .0046, .0018], BK, seg=6, per=1, cap=True, flat=.6))
    o.append(cut([(-.0060, 0), (.0060, 0), (.0080, -.0070), (0, -.0085), (-.0080, -.0070)], .0044, WH, loc=B + V((0, .0170, .0010)), rot=(1.35, 0, 0)))
    # the head, sunk between its shoulders and tipped a little
    P = V((0, -.0070, .0490)); H = P + V((0, -.0030, .0085)); h.append(take(ell(nm('head'), H, (.0132, .0128, .0122), WH, sub=4, dents=0), 200))
    h.append(line([H + V((0, -.0115, -.0010)), H + V((0, -.0175, -.0030)), H + V((0, -.0205, -.0070))], [.0044, .0038, .0016], YE, seg=7, per=2, cap=True)); h.append(knob(H + V((0, -.0186, -.0072)), (.0016, .0018, .0014), clay('#D9482F', .4), seg=5, rows=3))
    for s in (-1, 1):
        dr = lambda x, z: H + V((x, -.0129 * math.sqrt(max(.05, 1 - (x / .0136) ** 2 - (z / .0126) ** 2)), z)); h.append(line([dr(s * .0066 - .0040, -.0012), dr(s * .0066 - .0027, .0012), dr(s * .0066, .0024), dr(s * .0066 + .0027, .0012), dr(s * .0066 + .0040, -.0012)], .0010, clay('#2A211E', .3), seg=5, per=1, cap=True)); h.append(knob(H + V((s * .0100, -.0086, -.0030)), (.0026, .0016, .0020), clay('#F2A79A', .1), rot=(0, 0, s * .8), seg=6, rows=3))
    for i, a in enumerate((-.35, .1, .5)): h.append(line([H + V((a * .006, .001, .0110)), H + V((a * .014, .003, .0152 + .001 * (i == 1)))], [.0022, .0008], WH, seg=5, per=1, cap=True))                                                                                                    # hair, uncombed
    q = Euler((.10, .20, .12)).to_matrix(); warp(h, lambda p: P + q @ (p - P)); move(o + h, (0, 0, 0), (0, 0, 0), (.98, .74, 1.0)); P = V((P.x * .98, P.y * .74, P.z))
    crook(o, .0005, 16, 75); return made('sillGull', {'body': (None, o), 'head': (tuple(P), h)}, 1300, fit=.90, ao=.012)


def sillRadio():
    W, W2, CL, B, IN = clay('#9E4A30', .45), clay('#6B2E22', .4), clay('#E9CF94', .05), clay(BRASS, .75), clay('#2F2924', .3); o = []; D = .0250
    arch = lambda w, h, z0, n=11: [(-w, z0), (w, z0)] + [(w * math.cos(a), h - w * .72 + w * .72 * math.sin(a)) for a in [PI * i / n for i in range(n + 1)]]
    o.append(cut(arch(.0255, .0440, .0040), D, W, bev=.0040)); o.append(cut(arch(.0275, .0040, 0, 2)[:2] + [(.0275, .0056), (-.0275, .0056)], D + .0060, W2, bev=.0016))
    y = -D / 2; o.append(cut(arch(.0195, .0385, .0185), .0022, W2, loc=(0, y - .0008, 0), bev=.0006, back=False)); o.append(cut(arch(.0172, .0366, .0205), .0024, CL, loc=(0, y - .0022, 0), bev=.0007, puff=.0008, back=False)); F = y - .0046
    # cloth behind three wooden waves
    for i, (z, w) in enumerate(((.0238, .0150), (.0283, .0144), (.0328, .0104))): o.append(line([(-w + 2 * w * k / 6, F - .0004, z + .0013 * (1 if k % 2 else -1)) for k in range(7)], .0017, W2, seg=4, per=1))
    for s in (-1, 1): o.append(spun([(.0056, 0), (.0060, .0018), (.0046, .0050), (0, .0056)], B, loc=(s * .0165, y, .0118), rot=(PI / 2, 0, 0), seg=10)); o.append(line([(s * .0165, y - .0056, .0118), (s * .0165 + .0020 * s, y - .0056, .0156)], .0010, W2, seg=4, per=1))
    # a lit dial, and a hand that points at nothing you can get
    o.append(cut([(-.0078, 0), (.0078, 0), (.0078, .0064), (-.0078, .0064)], .0020, W2, loc=(0, y - .0008, .0086), bev=.0006, back=False)); g = [cut([(-.0062, 0), (.0062, 0), (.0062, .0042), (-.0062, .0042)], .0014, glow('#FFD98A', 1.2), loc=(0, y - .0022, .0097), bev=.0004, back=False)]; o.append(line([(.0018, y - .0036, .0096), (.0026, y - .0036, .0140)], .0008, clay('#C8402E', .3), seg=4, per=1))
    for s in (-1, 1): o.append(knob((s * .0195, -.0070, .0010), (.0040, .0040, .0026), B, seg=6, rows=3))
    # aerial: a bit of wire with a shell on it, because that helps
    p = V((.0150, .0050, .0390)); o.append(line([p, p + V((.0030, 0, .0130)), p + V((-.0010, 0, .0220)), p + V((.0020, 0, .0290))], .0011, clay('#8E979C', .6), seg=4, per=2)); o.append(spun([(0, -.0010), (.0040, 0), (.0034, .0034), (.0014, .0066), (0, .0076)], clay('#F4B8A6', .5), loc=p + V((.0020, 0, .0280)), rot=(0, .25, 0), seg=8))
    crook(o + g, .0006, 16, 77); return made('sillRadio', o + g, 1300, fit=0.975, ao=.010)


def sillClock():
    B, BD, CR, RE, REL = clay('#E3AC3E', .75), clay('#B07C24', .6), clay('#FBF2DC', .5), clay('#CF4A2E', .4), clay('#E8704A', .4); o = []; C = V((0, 0, .0350)); R = .0205; D = .0190; y = -D / 2
    o.append(spun([(0, D / 2 + .0020), (R * .62, D / 2 + .0014), (R * .95, D / 2 - .0030), (R, 0), (R, -D / 2 + .0024), (R * .97, -D / 2), (R * .84, -D / 2 - .0004), (R * .82, -D / 2 + .0020)][::-1], B, loc=C, rot=(-PI / 2, 0, 0), seg=20)); f = dial(C + V((0, y + .0030, 0)), R * .84, .0024, CR, seg=18, b=.0006); o.append(bright(f, .75)); F = C.y + y + .0004
    o.append(studs([(C + V((.0135 * math.sin(i * PI / 2), F, .0135 * math.cos(i * PI / 2))), (0, -1, 0)) for i in range(4)], .0019, clay(RUST, .3), seg=5))
    for a, L, w in ((-.95, .0085, .0021), (.80, .0118, .0017)): d = V((math.sin(a), 0, math.cos(a))); o.append(line([C + V((0, F - .0016, 0)) - d * .002, C + V((0, F - .0016, 0)) + d * L], [w, w * .6], clay('#2F2924', .4), seg=5, per=1, cap=True))
    o.append(knob(C + V((0, F - .0020, 0)), .0026, BD, seg=7, rows=3))
    # bells for eyes
    for s in (-1, 1):
        d = V((s * .62, 0, 1)).normalized(); p = C + d * (R - .001); o.append(line([p, p + d * .0060], .0020, BD, seg=5, per=1)); o.append(spun([(.0080, 0), (.0084, .0012), (.0072, .0050), (.0040, .0078), (0, .0086)], RE, loc=p + d * .0048, rot=aim(d), seg=12)); o.append(coin(p + d * .0050, -d, .0080, clay('#8E2F20', .3), seg=12)); o.append(knob(p + d * .0136, .0017, B, seg=6, rows=3))
    o += [line([C + V((0, 0, R)), C + V((0, 0, R + .0090))], .0014, BD, seg=5, per=1), knob(C + V((0, 0, R + .0100)), (.0034, .0024, .0030), B, seg=7, rows=3)]
    # six legs and two small fists
    for s in (-1, 1):
        for i, (x, y2, yy) in enumerate(((.0235, -.0120, -.0050), (.0255, .0010, .0010), (.0225, .0130, .0070))):
            a = C + V((s * .0140, yy, -.0125)); k = V((s * (x * .92), (yy + y2) / 2, .0250 - .0015 * i)); o.append(line([a, k, V((s * x, y2 * .95, .0110)), V((s * (x - .0010), y2, 0))], [.0032, .0034, .0028, .0011], RE, seg=6, per=1)); 
        a = C + V((s * .0120, y + .0030, -.0140)); q = V((s * .0110, -.0175, .0130)); o.append(line([a, V((s * .0165, -.0140, .0160)), q], [.0030, .0030, .0028], RE, seg=6, per=1)); o.append(knob(q + V((-s * .0010, -.0010, -.0030)), (.0046, .0040, .0056), REL, rot=(0, s * .3, 0), seg=7, rows=4)); o.append(knob(q + V((-s * .0040, -.0012, -.0070)), (.0020, .0020, .0036), REL, rot=(0, -s * .5, 0), seg=5, rows=3))
    crook(o, .0004, 16, 79); return made('sillClock', o, 1500, fit=.955, ao=.010)


def sillShells():
    r = random.Random('sillShells'); G = glass('#E4F4EC'); o = []; P = [(.0150, 0), (.0215, .0030), (.0245, .0140), (.0235, .0270), (.0190, .0350), (.0155, .0380), (.0150, .0405)]; Rz = lambda z: next((a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(P, P[1:]) if a[1] <= z <= b[1]), P[-1][0])
    o.append(spun([(0, .0010), (.0180, .0010), (.0220, .0060), (.0200, .0100), (0, .0120)], clay('#EBCF9C'), seg=12, lump=.0010))                                                                    # a little sand
    def fan(c, s, h, a, e, k):                                                                    # a cockle, seen from outside
        n = 6; O = [(0, -.62 * s)] + [(s * math.sin(t) * 1.02, s * math.cos(t) * .80) for t in [1.75 - 3.5 * i / n for i in range(n + 1)]]; q = [cut(O, s * .42, clay(h, .5), bev=s * .12, puff=s * .16, back=False)]
        for t in (-.75, 0, .75): q.append(line([(s * .10 * math.sin(t), -s * .40, -s * .42), (s * .52 * math.sin(t), -s * .42, s * .12), (s * .80 * math.sin(t), -s * .24, s * .60)], [s * .05, s * .11, s * .06], clay(mix(h, '#FFFFFF' if h != '#FFF6E2' else '#D98F6A', .5), .5), seg=3, per=1))
        return move(q, c, (e, a, k))
    def whorl(c, s, h, a, e): return move([spun([(0, -s), (s * .52, -s * .62), (s * .60, -s * .15), (s * .40, s * .18), (s * .42, s * .36), (s * .22, s * .66), (s * .20, s * .80), (0, s * 1.15)], clay(h, .5), seg=8, lump=.0002, dents=0)], c, (e, a, 0))
    A = [((-.0130, -.0125, .0125), .0088, '#EE6F55', .5, -.1, -.5), ((.0040, -.0165, .0120), .0092, '#FFF6E2', -.3, -.1, .1), ((.0165, -.0080, .0130), .0080, '#8E63B0', .9, 0, .8), ((-.0050, -.0150, .0260), .0090, '#F0A21E', .2, -.05, -.2), ((.0120, -.0110, .0265), .0084, '#F0807A', -.6, 0, .6), ((-.0165, -.0040, .0240), .0076, '#4FA3A0', -.4, 0, -1.2)]
    for c, s, h, a, e, k in A: o += fan(c, s, h, a, e, k)
    for c, s, h, a, e in (((.0030, -.0130, .0335), .0070, '#B4532F', 1.2, .2), ((-.0100, -.0060, .0330), .0068, '#3E8E8A', -1.0, .1), ((.0140, .0020, .0320), .0070, '#E9D2A6', .6, 0), ((.0170, .0070, .0180), .0080, '#B4532F', .3, 0), ((-.0140, .0080, .0170), .0084, '#E9D2A6', -.4, 0)): o += whorl(c, s, h, a, e)
    o.append(knob((0, .0040, .0200), (.0140, .0110, .0130), clay('#E4C9A0'), seg=8, rows=4))
    g = [spun(P, G, seg=18, per=1, lump=.0003, dents=0), spun([(.0142, .0392), (.0182, .0398), (.0184, .0426), (.0142, .0434)], G, seg=16, lump=0, dents=0)]
    o.append(spun([(.0142, .0380), (.0156, .0430), (.0152, .0480), (.0130, .0498), (0, .0496)], clay('#C79A62'), seg=14, dents=4, dent=.0010)); o += star5((0, 0, 0), .0085, clay('#E8704A', .3), .3, None, .34); s = o[-6:]; move(s, (.0010, -.0010, .0512), (-PI / 2, 0, 0))
    o.append(loop((0, 0, .0385), .0168, .0017, clay('#C9A56C'), n=14, sides=4)); move(o + g, (0, 0, 0), (0, 0, 0), (1.05, .82, 1.06)); crook(o + g, .0005, 16, 81); return made('sillShells', o + g, 1900, ao=.010)


def sillHour():
    P, P2, SA, G = clay('#3E7E78', .35), clay('#2C5F5B', .35), clay('#E89B3E', .05), glass('#E4F4EC'); o = []; H = .0720; m = H / 2
    for z, s in ((0, 1), (H, -1)): o.append(spun([(.0225, z), (.0245, z + s * .0016), (.0245, z + s * .0050), (.0205, z + s * .0076), (0, z + s * .0080)] if s > 0 else [(0, z - .0080), (.0205, z - .0076), (.0245, z - .0050), (.0245, z - .0016), (.0225, z), (0, z + .0004)], P, seg=16, dents=2, dent=.0008))
    for i in range(3):
        a = PI / 2 + i * TAU / 3 + .06; c, s = .0202 * math.cos(a), .0202 * math.sin(a); o.append(line([(c, s, .0060), (c, s, .0170), (c, s, m), (c, s, H - .0170), (c, s, H - .0060)], [.0026, .0038, .0024, .0038, .0026], clay(BRASS, .65), seg=6, per=2))
    b = [(.0075, .0078), (.0150, .0110), (.0168, .0190), (.0135, .0270), (.0060, .0325), (.0030, m)]; g = [spun(b + [(r, H - z) for r, z in b[-2::-1]], G, seg=16, per=2, lump=.0002, dents=0)]
    o.append(spun([(0, .0085), (.0142, .0095), (.0158, .0150), (.0128, .0205), (.0060, .0255), (0, .0275)], SA, seg=14, lump=.0006)); o.append(spun([(.0008, m - .0010), (.0045, H - .0325), (.0125, H - .0268), (.0140, H - .0225), (.0070, H - .0232), (0, H - .0246)], SA, seg=14, lump=.0004)); o.append(line([(0, 0, m), (.0003, 0, .0265)], .0014, SA, seg=4, per=1))
    # what the sand came with
    o += [spun([(0, -.0010), (.0040, .0000), (.0030, .0032), (.0010, .0058), (0, .0066)], clay('#F0957E', .5), loc=(-.0070, -.0112, .0185), rot=(.5, -.5, 0), seg=7)] + star5((.0060, -.0128, .0180), .0066, clay('#C8402E', .3), .2, None, .34)
    o.append(knob((0, 0, H + .0022), (.0060, .0060, .0038), clay(BRASS, .65), seg=8, rows=4)); move(o + g, (0, 0, 0), (0, 0, 0), (.90, .80, 1.0)); crook(o + g, .0006, 16, 83); return made('sillHour', o + g, 1300, ao=.010)


def sillGlass():
    B, L, W, D = clay('#E6B040', .8), clay('#8E3B28', .35), clay('#6B4027', .2), clay('#2F2924', .5); t = []; o = []; J = V((0, .0010, .0430))
    for a in (-PI / 2 + .35, PI / 6 + .35, 5 * PI / 6 + .35): c, s = math.cos(a), math.sin(a); o.append(line([(.0030 * c, .0030 * s, .0400), (.0110 * c, .0110 * s, .0230), (.0195 * c, .0175 * s, 0)], [.0036, .0034, .0026], W, seg=6, per=1)); o.append(knob((.0110 * c, .0110 * s, .0230), (.0050, .0050, .0036), B, seg=7, rows=3, lump=.02)); o.append(knob((.0195 * c, .0175 * s, .0022), (.0042, .0042, .0030), B, seg=7, rows=3, lump=.02))
    o += [spun([(0, .0360), (.0060, .0370), (.0068, .0400), (.0045, .0430), (.0040, .0470)], B, seg=10)]
    ln = -.0300; prof = [(.0052, ln), (.0074, ln + .0006), (.0078, ln + .0036), (.0060, ln + .0050), (.0062, ln + .0140)]
    t += [spun(prof, B, seg=14), spun([(.0062, ln + .0130), (.0086, ln + .0136), (.0086, ln + .0160), (.0078, ln + .0170), (.0080, .0090), (.0090, .0100)], L, seg=14), spun([(.0088, .0090), (.0108, .0096), (.0112, .0190), (.0124, .0200), (.0126, .0236), (.0100, .0240), (.0096, .0200)], B, seg=14), spun([(.0082, ln + .0130), (.0096, ln + .0134), (.0096, ln + .0164), (.0080, ln + .0168)], B, seg=14)]
    t += [coin((0, 0, ln + .0012), (0, 0, -1), .0052, D, seg=10), coin((0, 0, .0212), (0, 0, 1), .0098, clay('#A9DCE0', .9), seg=12)]
    d = V((.55, .48, .40)).normalized(); move(t, tuple(J + V((0, 0, .0120))), aim(d))
    o += t; move(o, (-.001, -.004, 0), (0, 0, 0), (1.0, .85, 1.0)); crook(o, .0004, 16, 85); return made('sillGlass', o, 1100, fit=0.975, ao=.010)


# ================================================================ two animals, built again to be read from a distance
def banded(name, piv, spine, tail, front, legs, claws, feel, fan, look, base, bands, rim, belly, extra, tris):
    """a fat shrimp. piv: the pivots of the old model. spine(y) -> centre. tail: [(y0, y1, half width, colour)]. front: [(y, half width, up, down)]"""
    o, tl, parts = [], [], {}; G = look
    def sec(y, a, w, u, d): c = spine(y); s = math.sin(a); return c + V((w * math.cos(a), 0, (u if s > 0 else d) * s))
    fr = lambda v, k: K._cr(*[front[max(0, min(len(front) - 1, int(v * (len(front) - 1) * .9999) + i))][k] for i in (-1, 0, 1, 2)], v * (len(front) - 1) * .9999 % 1)
    if 'shell' in extra: o, tl = extra['shell'](sec, fr, spine, tail)
    else:
        ca = skin(lambda u, v: sec(fr(v, 0), TAU * u, fr(v, 1), fr(v, 2), fr(v, 3)), 12, 8, clay(base, G), closed=True, fin=dict(lump=.0004)); face_away(ca, spine(front[2][0])); ca['keep'] = 1; o.append(ca); q = front[0]; o.append(knob(spine(q[0]) + V((0, .0002, 0)), (q[1] * 1.12, .0026, q[2] * 1.12), clay(base, G), seg=8, rows=3, lump=0))
        for y0, y1, c, w in bands:                                                                      # broad painted bands over the back
            def f(u, v, y0=y0, y1=y1): a = -.35 + (PI + .70) * u; y = y0 + (y1 - y0) * v + .0050 * abs(math.cos(a)); k = max(0, min(1, (y - front[0][0]) / (front[-1][0] - front[0][0]))); j = next((i for i in range(len(front) - 1) if front[i][0] <= y <= front[i + 1][0]), len(front) - 2); t = (y - front[j][0]) / (front[j + 1][0] - front[j][0]); q = [K._cr(*[front[max(0, min(len(front) - 1, j + i))][m] for i in (-1, 0, 1, 2)], t) for m in (1, 2, 3)]; return sec(y, a, *(x + w for x in q))
            b = skin(f, 10, 1, clay(c, G), fin=dict(lump=0)); face_away(b, spine((y0 + y1) / 2)); b['keep'] = 1; o.append(b)
        n = len(tail)
        for i, (y0, y1, w, c) in enumerate(tail):                                                       # each ring of the tail tucks under the one before it
            pr = [(y0 - .0010, .86), (y0 + (y1 - y0) * .30, 1.0), (y0 + (y1 - y0) * .85, 1.02), (y1 + .0022, .90)]
            g = skin(lambda u, v: (lambda j: sec(pr[j][0], TAU * u, w * pr[j][1], w * .92 * pr[j][1], w * .74 * pr[j][1]))(min(3, int(v * 3 + .5))), 11, 3, clay(c, G), closed=True, fin=dict(lump=.0003)); face_away(g, spine((y0 + y1) / 2)); g['keep'] = 1; tl.append(g)
            tl.append(line([sec(y1 - .0002, a, w * 1.03, w * .95, w * .76) for a in [-.45 + (PI + .9) * k / 6 for k in range(7)]], .0013, clay(rim, G), seg=3, per=1))
            if 0 < i < n - 1:                                                                            # paddles
                for s in (-1, 1): p = sec((y0 + y1) / 2, -PI / 2 + s * .75, w, w * .9, w * .74); p = p + V((s * .0006, .0012, -.0030)); p.z = max(p.z, .0060); tl.append(knob(p, (.0022, .0032, .0052), clay(belly, G), rot=(-.35, 0, 0), seg=5, rows=3))
    fa = []; F = V(piv['fan'])
    yaw = fan[5] if len(fan) > 5 else 0
    for a, L, w in ((0, .90, .0040), (-.52, 1.0, .0047), (.52, 1.0, .0047), (-1.06, .92, .0045), (1.06, .92, .0045)):      # the fan: a middle point and two broad blades a side
        q = [(0, .0008), (w * .62, L * fan[0] * .40), (w, L * fan[0] * .78), (w * .55, L * fan[0]), (-w * .55, L * fan[0]), (-w, L * fan[0] * .78), (-w * .62, L * fan[0] * .40)]; z = .0008 * (2 - abs(a) * 1.6); at = F + V((math.sin(a) * .0016, .0004, z)); R = (-PI / 2 + fan[4], 0, 0); k = cut(q, .0034, clay(fan[1], G), bev=.0009)
        T = [k]; tip = cut([(w * .93, L * fan[0] * .72), (w * 1.02, L * fan[0] * .80), (w * .57, L * fan[0] * 1.02), (-w * .57, L * fan[0] * 1.02), (-w * 1.02, L * fan[0] * .80), (-w * .93, L * fan[0] * .72)], .0046, clay(fan[2], G), bev=.0010, back=False); T.append(tip); T.append(line([(0, -.0018, .0010), (0, -.0022, L * fan[0] * .62)], [.0014, .0010], clay(fan[3], G), seg=4, per=1))
        M = Matrix.Translation(at) @ Matrix.Rotation(-a - yaw, 4, 'Z') @ Matrix.Rotation(R[0], 4, 'X')
        for x in T: x.data.transform(M)
        fa += T
    # three pairs of legs you can count
    for s, nmn in ((-1, 'legsL'), (1, 'legsR')):
        L = []; P = V(piv[nmn])
        for (y0, y1, kx, kz, fx) in legs: a = V((P.x + s * extra.get('hip', -.0030), y0, P.z + .0008 - .4 * max(0, extra.get('hip', 0)))); k = V((P.x + s * kx, (y0 * .45 + y1 * .55), kz)); e = V((P.x + s * fx, y1, .0006)); L += [line([a, a * .4 + k * .6 + V((0, 0, .0010)), k], [.0034, .0036, .0032], clay(extra['leg'], G), seg=5, per=1), knob(k, .0037, clay(extra['knee'], G), seg=6, rows=3), line([k, k * .45 + e * .55, e], [.0032, .0027, .0011], clay(extra['shin'], G), seg=5, per=1)]
        parts[nmn] = (tuple(P), L)
    for s, nmn, pts in ((-1, 'clawL', claws[0]), (1, 'clawR', claws[1])):
        P = V(piv[nmn]); e = V(pts[-1]); d = (e - V(pts[-2])).normalized(); sd = d.cross(V((0, 0, 1))).normalized()
        parts[nmn] = (tuple(P), [line([P + V((s * extra.get('hip', 0), 0, -.5 * extra.get('hip', 0)))] + pts, [.0036, .0036, .0034], clay(extra['leg'], G), seg=6, per=1), knob(e + d * .0040, (.0044, .0068, .0040), clay(extra['claw'], G), rot=(0, 0, math.atan2(-d.x, d.y)), seg=8, rows=4), line([e + d * .0080 + sd * .0024, e + d * .0128 + sd * .0032, e + d * .0168 + sd * .0010], [.0024, .0022, .0010], clay(extra['claw'], G), seg=5, per=1), line([e + d * .0080 - sd * .0022, e + d * .0122 - sd * .0030, e + d * .0150 - sd * .0006], [.0022, .0018, .0009], clay(extra['claw2'], G), seg=5, per=1)])
    for nmn, pts in zip(('feelL', 'feelR'), feel): P = V(piv[nmn]); parts[nmn] = (tuple(P), [line([P + V((0, .0030, 0))] + pts, [.0036] + [.0031, .0026, .0022, .0017, .0009][:len(pts)], clay(extra['feel'], G), seg=5, per=2, cap=True), knob(P + V((0, -.0010, 0)), (.0042, .0046, .0042), clay(extra['feel2'], G), seg=7, rows=3)])
    # eyes out on stalks
    E = V(piv['eyes_open']); op, sh = [], []; r = extra['eye']; dx, dy, dz = extra['eyeAt']
    for s in (-1, 1):
        e = E + V((s * dx, dy, dz)); d = V((s * .45, -.80, .30)).normalized(); o.append(line([spine(e.y + .0090) + V((s * .0040, 0, extra['stalk'])), e + V((0, .0015, -r * .5))], [.0036, .0040], clay(extra['leg'], G), seg=7, per=1)); o.append(loop(e + V((0, .0010, -r * .62)), r * .80, .0014, clay(extra['feel2'], G), n=7, sides=3))
        op += [knob(e, r, eye_black(), seg=9, rows=5, lump=0), knob(e + (d * .62 + V((-.25, -.1, .70))).normalized() * r * .92, r * .30, eye_white(), seg=6, rows=3, lump=0), knob(e + (d * .9 + V((s * .1, 0, -.35))).normalized() * r * .96, r * .14, eye_white(), seg=5, rows=3, lump=0)]
        sd = V((0, 0, 1)).cross(d).normalized(); sh += [knob(e, r * 1.02, clay(base, G), seg=9, rows=5, lump=.01), line([e + (d + sd * t * .85 - V((0, 0, .30 - .34 * t * t))).normalized() * r * 1.02 for t in (-1, -.5, 0, .5, 1)], [r * .10, r * .16, r * .18, r * .16, r * .10], clay('#33221C'), seg=4, per=1)]
    ex = extra['more'](sec, spine) if 'more' in extra else []; o += ex
    parts.update({'body': (None, o), 'tail': (piv['tail'], tl), 'fan': (piv['fan'], fa), 'eyes_open': (piv['eyes_open'], op), 'eyes_shut': (piv['eyes_open'], sh)})
    return made(name, parts, tris, ao=.012, ground=False, parents={'fan': 'tail'})


def path_y(P):
    """a smooth line through points sorted by y"""
    P = [V(p) for p in P]
    def f(y):
        j = next((i for i in range(len(P) - 1) if y <= P[i + 1].y), len(P) - 2); t = (y - P[j].y) / (P[j + 1].y - P[j].y); t = max(-.6, min(1.6, t)); q = K._cr(*[P[max(0, min(len(P) - 1, j + i))] for i in (-1, 0, 1, 2)], max(0, min(1, t))); return V((q.x, y, q.z))
    return f


def glassPrawnB():
    """for glassPrawn in pack c1: same parts, same pivots. A shell you look through, and what it has inside: heart, supper and all"""
    piv = dict(clawL=(-.0102, -.0237, .0197), clawR=(.0002, -.0237, .0197), eyes_open=(-.0050, -.0319, .0322), feelL=(-.0091, -.0361, .0249), feelR=(-.0009, -.0361, .0249), legsL=(-.0102, -.0071, .0187), legsR=(.0002, -.0071, .0187), tail=(-.0050, .0028, .0314), fan=(-.0050, .0545, .0197)); X = -.0050
    GL, ST, YE, BL, PA = glass('#E9FFFA'), '#8E3B26', '#F4C544', '#3F7FB8', '#EAF4E6'
    sp = path_y([(X, -.0480, .0262), (X, -.0300, .0272), (X, -.0100, .0290), (X, .0080, .0312), (X, .0240, .0292), (X, .0400, .0232), (X, .0560, .0196)])
    def shell(sec, fr, spine, tail):
        P = []                                                                                      # one shell for the whole tail, stepped where the rings overlap
        for y0, y1, w, _ in tail: P += [(y0, w * .88), (y1 - .0004, w * 1.03)]
        def wall(f, nu, nv): return [skin(lambda u, v: f(u, v, k), nu, nv, GL, closed=True, fin=dict(lump=.0002)) for k in (1, .90)]
        def both(L, c):                                                                             # the near wall, and the far one seen from within. Heart and supper hide the far wall only, so they stay bright
            for q, far in zip(L, (False, True)): face_away(q, c, inward=far); q['keep'] = 1
            return L
        ca = both(wall(lambda u, v, k: sec(fr(v, 0), TAU * u, fr(v, 1) * k, fr(v, 2) * k, fr(v, 3) * k), 13, 7), spine(-.0200))
        g = both(wall(lambda u, v, k: (lambda q: sec(q[0], TAU * u, q[1] * k, q[1] * .92 * k, q[1] * .76 * k))(P[round(v * (len(P) - 1))]), 11, len(P) - 1), spine(.0250))
        wide = lambda y: next((fr(k / 60, 1), fr(k / 60, 2), fr(k / 60, 3)) for k in range(61) if fr(k / 60, 0) >= y or k == 60)
        def stripe(y, w, u, d, rr, lean): return line([sec(y + lean * abs(math.cos(a)), a, w * 1.02, u * 1.02, d * 1.02) for a in [.10 + (PI - .20) * k / 6 for k in range(7)]], [rr * k for k in (.4, .8, 1.1, 1.2, 1.1, .8, .4)], clay(ST, .5), seg=3, per=1)
        front = [stripe(y, *wide(y), .0009, .0040) for y in (-.0335, -.0010)]; back = [stripe(tail[i][1] - .0004, tail[i][2] * 1.03, tail[i][2] * .95, tail[i][2] * .78, .0009, .0010) for i in (1, 3, 5)]
        # inside. The heart is the right way up when it looks at you
        def lobe(u, v): t = TAU * u; q = math.sin(PI * (.012 + .976 * v)); x, y = 16 * math.sin(t) ** 3 / 17, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17; return h + V((x * .0076 * q, (y * q + .12) * .0074, .0046 * math.cos(PI * (.012 + .976 * v))))
        h = spine(-.0108) + V((0, 0, .0050)); heart = [skin(lobe, 16, 5, clay('#F0301C', .6), closed=True, fin=dict(lump=0))]; face_away(heart[0], h); heart[0]['keep'] = 1
        beads = [knob(spine(y) + V((x, 0, z)), q, clay(c, .5), seg=8, rows=4, lump=.02) for x, y, z, q, c in ((-.0060, -.0222, .0050, .0036, '#FFE391'), (.0056, -.0212, .0050, .0032, '#FFF3CF'), (.0004, -.0262, .0060, .0030, '#FFD77A'))]
        GU = clay('#3E231D', .4); gut = [line([spine(y) + V((0, 0, z)) for y, z in ((-.0050, .0015), (.0020, .0040))], .0011, GU, seg=5, per=1)]; gut2 = [line([spine(y) + V((0, 0, z)) for y, z in ((.0010, .0040), (.0120, .0056), (.0240, .0050), (.0370, .0036), (.0540, .0010))], [.0011, .0013, .0012, .0011, .0008], GU, seg=5, per=2)]
        def shine(A, a, R): return line([sec(y, a, *(k * 1.012 for k in q)) for y, q in A], [R * .65, R, R * .65], clay('#FFFFFF', .9), seg=4, per=1, cap=False)                                                     # where the window lies on it: a dash to every pane
        gl = [shine([(y, wide(y)) for y in A], 2.22, .0009) for A in ((-.0285, -.0255, -.0225), (-.0170, -.0110, -.0045))]; gl2 = [shine([(y, (w * q, w * .92 * q, w * .76 * q)) for y, q in ((y0 + .0018, .92), ((y0 + y1) / 2, .96), (y1 - .0020, 1.01))], 2.22, .0007) for y0, y1, w, _ in tail[:4]]
        for q in heart + beads + gut + gut2 + gl + gl2: bright(q, .8)
        pad = [knob(sec((y0 + y1) / 2, -PI / 2 + k * .80, w, w * .9, w * .74) + V((k * .0010, .0012, -.0030)), (.0022, .0032, .0052), GL, rot=(-.35, 0, 0), seg=5, rows=3) for y0, y1, w, _ in tail[1:-1] for k in (-1, 1)]
        return ca + front + heart + beads + gut + gl, g + back + gut2 + gl2 + pad
    def more(sec, spine):                                                                           # the saw on its brow
        return [cut([(-.0150, .0010), (-.0060, .0040), (.0060, .0044), (.0170, .0092), (.0190, .0114), (.0130, .0118), (.0100, .0150), (.0060, .0106), (.0025, .0142), (-.0010, .0098), (-.0050, .0130), (-.0080, .0084), (-.0120, .0060)], .0026, clay('#E9A24E', .5), loc=(X, -.0440, .0345), rot=(0, 0, -PI / 2), bev=.0007)]
    return banded('glassPrawnB', piv, sp, [(.0010, .0110, .0134, 0), (.0110, .0205, .0128, 0), (.0205, .0295, .0116, 0), (.0295, .0385, .0100, 0), (.0385, .0470, .0082, 0), (.0470, .0560, .0062, 0)],
                  [(-.0500, .0014, .0014, .0014), (-.0450, .0085, .0080, .0070), (-.0330, .0122, .0112, .0098), (-.0180, .0140, .0130, .0110), (-.0040, .0140, .0132, .0108), (.0040, .0124, .0118, .0092)],
                  [(-.0190, -.0290, .0150, .0225, .0200), (-.0080, -.0060, .0180, .0230, .0235), (.0010, .0150, .0150, .0220, .0205)],
                  ([(-.0220, -.0330, .0215), (-.0230, -.0450, .0180)], [(.0125, -.0340, .0225), (.0140, -.0470, .0215)]),
                  ([(-.0150, -.0560, .0310), (-.0290, -.0660, .0370), (-.0440, -.0540, .0370), (-.0520, -.0280, .0300), (-.0540, .0040, .0220)], [(.0060, -.0600, .0350), (.0210, -.0730, .0490), (.0390, -.0690, .0600), (.0500, -.0500, .0640), (.0550, -.0220, .0600)]),
                  (.0205, PA, BL, YE, .06), .6, '#BFE3DA', [], ST, PA,
                  dict(leg=PA, knee=YE, shin=BL, claw='#EE8B3C', claw2='#D8702A', feel='#D9562F', feel2='#EE8B3C', eye=.0063, eyeAt=(.0120, -.0080, .0040), stalk=.0060, hip=.0050, shell=shell, more=more), 2200)


def brownShrimpB():
    """for brownShrimp in pack c1: same parts, same pivots"""
    piv = dict(clawL=(-.0152, -.0289, .0082), clawR=(.0038, -.0279, .0082), eyes_open=(-.0056, -.0295, .0188), feelL=(-.0121, -.0378, .0121), feelR=(.0018, -.0370, .0121), legsL=(-.0169, -.0117, .0087), legsR=(.0044, -.0117, .0087), tail=(-.0056, .0034, .0130), fan=(.00964, .05309, .01218)); X = -.0058
    SA, BR, DK, PA, OR = '#DDBE88', '#A87B4C', '#5E3F2A', '#F4E6C2', '#D9813A'
    sp = path_y([(X, -.0480, .0128), (X, -.0200, .0132), (X, .0040, .0134), (X + .0024, .0220, .0132), (X + .0085, .0400, .0126), (X + .0168, .0560, .0120)])
    def more(sec, spine):                                                                           # freckles, few and large, and two plates beside its nose
        F = [(-.0300, 1.05, .0026), (-.0250, 2.15, .0030), (-.0170, 1.45, .0032), (-.0110, 2.35, .0026), (-.0120, .75, .0028), (-.0050, 1.75, .0026)]; W = lambda y: (.0150, .0126, .0100) if y > -.026 else (.0136, .0112, .0094)
        L = [knob(sec(y, a, *W(y)), (r, r, .0011), clay(DK, .4), rot=aim(V((math.cos(a), -.05, math.sin(a)))), seg=7, rows=3) for y, a, r in F]
        for s in (-1, 1): L.append(knob(V((X + s * .0052, -.0545, .0118)), (.0044, .0096, .0022), clay(PA, .4), rot=(.05, 0, s * -.22), seg=8, rows=3))
        return L
    return banded('brownShrimpB', piv, sp, [(.0010, .0110, .0142, BR), (.0110, .0205, .0136, SA), (.0205, .0295, .0122, BR), (.0295, .0380, .0106, SA), (.0380, .0460, .0088, BR), (.0460, .0545, .0068, SA)],
                  [(-.0480, .0040, .0034, .0030), (-.0440, .0095, .0074, .0066), (-.0330, .0134, .0108, .0092), (-.0180, .0152, .0126, .0100), (-.0040, .0148, .0124, .0098), (.0040, .0126, .0106, .0084)],
                  [(-.0220, -.0330, .0150, .0125, .0215), (-.0120, -.0110, .0180, .0130, .0240), (-.0020, .0120, .0150, .0125, .0215)],
                  ([(-.0225, -.0350, .0098), (-.0215, -.0450, .0084)], [(.0120, -.0350, .0106), (.0105, -.0460, .0094)]),
                  ([(-.0220, -.0590, .0165), (-.0370, -.0660, .0200), (-.0520, -.0560, .0180), (-.0610, -.0300, .0120), (-.0620, .0040, .0070)], [(.0110, -.0620, .0190), (.0270, -.0745, .0260), (.0440, -.0700, .0280), (.0570, -.0480, .0240), (.0615, -.0180, .0160)]),
                  (.0215, PA, DK, SA, .02, .42), .4, SA, [], DK, PA,
                  dict(leg='#E6CB98', knee=BR, shin='#C79A62', claw=PA, claw2=BR, feel=OR, feel2='#B8642A', eye=.0062, eyeAt=(.0082, -.0050, .0050), stalk=.0050, more=more), 2200)


MAKERS = {f.__name__: f for f in (cornClock, cornGlobe, cornWheel, cornHorse, cornFigure, cornCello, cornFern, cornGram, hangFish, hangGlass, hangHerb, hangWhale, hangLantern, hangPans, hangGulls,
                                  sillShip, sillCactus, sillGull, sillRadio, sillClock, sillShells, sillHour, sillGlass, glassPrawnB, brownShrimpB)}
if __name__ == '__main__':
    run('home2', MAKERS)
