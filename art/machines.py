"""Twelve big machines, found broken on the shore and mended over a year.  pack: machines

  tools/blender.sh art/machines.py               builds everything into public/models/machines.glb
  tools/blender.sh art/machines.py rowBoat       builds just that one into a scratch pack, _machines.glb

Each machine is a `body` (the wreck, always there), five parts `p1`..`p5` in the order they are fitted, and `mov`, the piece
that turns or swings, which hangs inside the part that brings it. The wreck is grey, rusty and salted; the parts are bright,
and where they can they cover it."""
from house import *
import clay as K

DRIFT, DRIFT2, RUSTY, VERD, OLD = '#A3937C', '#8A7B68', '#8F553A', '#6E9E8B', '#6B6258'
WEED, WEED2 = '#6B6A35', '#7F8A45'


# ---------------------------------------------------------------- wreckage
def drift(r, amt=.14): return clay(tint(r.choice([DRIFT, DRIFT2, '#94866F']), r, amt))
def rusty(r): return clay(tint(r.choice([RUSTY, '#7C4A35', '#A0623F']), r, .12), .05)


def snapped(a, b, w, t, mat, r, up=(0, 0, 1), n=3, spike=.35, **k):
    """a beam that broke: a ragged end of splinters at b"""
    a, b = V(a), V(b); d = b - a; L = d.length; d.normalize(); M = _ax(d, up); o = [beam(a, b, w, t, mat, up=up, **k)]
    for i in range(n):
        q = b - d * w * .3 + M @ V(((i - (n - 1) / 2) * w / n * .9, r.uniform(-.15, .15) * t, 0)); o.append(line([q, q + d * w * spike * r.uniform(.9, 2.4) + M @ V((r.uniform(-.08, .08) * w, 0, 0))], [min(w / n, t) * .52, .0008], mat, seg=5, per=1))
    return o


def _bumps(pts, r, rings, tip, seg, mat, name):
    bm = bmesh.new(); q = random.Random(nm(name))
    for p, d in pts:
        M = V((0, 0, 1)).rotation_difference(V(d).normalized()).to_matrix(); s = r * q.uniform(.85, 1.15) if name == 'stud' else r * q.uniform(.65, 1.35); t = q.random() * 6
        at = lambda a, z, i: bm.verts.new(M @ V((s * a * math.cos(2 * PI * i / seg + t), s * a * math.sin(2 * PI * i / seg + t), s * z)) + V(p)); g = [[at(a, z, i) for i in range(seg)] for a, z in rings]; c = at(0, tip, 0)
        for A, B in zip(g, g[1:]):
            for i in range(seg): bm.faces.new((A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i]))
        for i in range(seg): bm.faces.new((g[-1][i], g[-1][(i + 1) % seg], c))
    bm.normal_update(); o = K._finish(nm(name), bm, mat, lump=0, dents=0); o['keep'] = 1; return o


def studs(pts, r, mat, seg=6, flat=.6): return _bumps(pts, r, ((1, -.2), (.80, flat * .75)), flat * 1.05, 5, mat, 'stud')
def barnacles(pts, r, seed=0, mat=None): return _bumps(pts, r, ((1.05, -.2), (.55, .85)), .35, 5, mat or clay('#D9CDB4'), 'barn')          # little open cones


def collar(r0, r1, h, mat, loc=(0, 0, 0), rot=None, seg=14):
    """a ring with an inside as well as an outside, so it is still whole when it is held in the hand"""
    e = min((r1 - r0) * .4, h * .25); k = {} if rot is None else dict(rot=rot)
    return spun([(r0, -h / 2), (r1 - e, -h / 2), (r1, -h / 2 + e), (r1, h / 2 - e), (r1 - e, h / 2), (r0, h / 2), (r0, -h / 2)], mat, loc=loc, seg=seg, lump=0, dents=0, **k)


def _ax(d, up):
    from house import _axes
    return _axes(d, up)


def weeds(pts, r, L=.05, w=.0040, down=(0, 0, -1)):
    """bladder wrack hanging off an edge"""
    o = []
    for p in pts:
        p = V(p); d = V(down); s = V((r.uniform(-.3, .3), r.uniform(-.3, .3), 0)); q = L * r.uniform(.6, 1.2); c = clay(r.choice([WEED, WEED2, '#5C5A2E']), .35)
        o.append(line([p, p + d * q * .45 + s * q * .4, p + d * q + s * q * .3], [w * .8, w * 1.2, w * .5], c, seg=5, per=2, flat=.4, cap=True))
        if r.random() < .6: o.append(knob(p + d * q * .55 + s * q * .45, w * .95, c, seg=6, rows=3))
    return o


def sand_heap(loc, rx, ry, h, r):
    def f(u, v): a = 2 * PI * u; q = v; return (loc[0] + rx * q * math.cos(a) * (1 + .10 * math.sin(3 * a + 1)), loc[1] + ry * q * math.sin(a) * (1 + .12 * math.sin(2 * a)), loc[2] + h * (1 - q * q) ** 1.2 * (1 + .1 * noise.noise(V((a, q * 3, 2)))))
    o = skin(f, 18, 4, clay('#DDBB86'), closed=True, fin=dict(lump=.0010)); face_away(o, (loc[0], loc[1], loc[2] - .3)); o['keep'] = 1; return o


def cog(loc, d, r, h, teeth, mat, depth=.17, dish=.55, hub=.22, back=True):
    """a light, chunky gear: about 26 triangles a tooth. d is the way it faces."""
    bm = bmesh.new(); R = V((0, 0, 1)).rotation_difference(V(d).normalized()).to_matrix(); q = random.Random(nm('cg')); n = teeth * 4; b = h * .22; rg = []
    ex = [1 + q.uniform(-.03, .03) for _ in range(teeth)]
    def rad(s): return r * ((1 - depth) if s % 4 in (0, 3) else ex[s // 4])
    ang = lambda s: 2 * PI * (s // 4 + (.10, .30, .62, .82)[s % 4]) / teeth
    for f, z in ((lambda s: rad(s), 0), (lambda s: rad(s), h - b), (lambda s: rad(s) - b, h), (lambda s: r * (1 - depth) * .80, h), (lambda s: r * (1 - depth) * .72, h * dish), (lambda s: r * hub * 1.25, h * dish), (lambda s: r * hub, h * 1.12)):
        rg.append([bm.verts.new(R @ V((f(s) * math.cos(ang(s)), f(s) * math.sin(ang(s)), z)) + V(loc)) for s in range(n)])
    for i, (A, B) in enumerate(zip(rg, rg[1:])):
        for s in range(0, n): bm.faces.new((A[s], A[(s + 1) % n], B[(s + 1) % n], B[s]))
    bm.faces.new(rg[-1])
    if back: bm.faces.new(rg[0][::-1])
    # inner rings do not need every corner of the teeth
    inner = [v for g in rg[3:] for i, v in enumerate(g) if i % 2]
    bmesh.ops.dissolve_verts(bm, verts=inner); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update(); return lean(K._finish(nm('cog'), bm, mat, lump=.0003, dents=0))


def star(loc, d, R0, h, points, mat, inner=.45, spin=0):
    """a puffy star facing along d"""
    bm = bmesh.new(); M = V((0, 0, 1)).rotation_difference(V(d).normalized()).to_matrix(); n = points * 2; L = [[], []]
    for i in range(n):
        q = R0 * (1 if i % 2 == 0 else inner); a = 2 * PI * i / n + spin
        for j, (s, z) in enumerate(((1, 0), (.90, h * .55))): L[j].append(bm.verts.new(M @ V((q * s * math.cos(a), q * s * math.sin(a), z)) + V(loc)))
    c = bm.verts.new(M @ V((0, 0, h)) + V(loc)); e = bm.verts.new(V(loc))
    for i in range(n): k = (i + 1) % n; bm.faces.new((L[0][i], L[0][k], L[1][k], L[1][i])); bm.faces.new((L[1][i], L[1][k], c)); bm.faces.new((L[0][k], L[0][i], e))
    bm.normal_update(); o = K._finish(nm('star'), bm, mat, lump=h * .04, dents=0); o['keep'] = 1; return o


def bell(loc, r, h, mat, seg=20, rot=(0, 0, 0)):
    """a bell cup hanging down from loc, open underneath, with a dark inside"""
    a = spun([(r * .94, -h), (r * 1.06, -h * .985), (r * 1.02, -h * .90), (r * .80, -h * .72), (r * .64, -h * .45), (r * .56, -h * .20), (r * .38, -h * .05), (0, -h * .01)], mat, loc=loc, rot=rot, seg=seg, lump=.0004, dents=2, dent=.0006)
    b = spun([(r * .94, -h), (r * .72, -h * .72), (r * .54, -h * .40), (r * .40, -h * .16), (0, -h * .12)], clay('#6B4423', .2), loc=loc, rot=rot, seg=max(8, seg // 2), lump=0, dents=0); face_away(b, V(loc) + V((0, 0, -h * .7)), inward=True); return [a, b]


def bands(x, y, z0, z1, r0, r1, cols, n, seg=12, wob=.0006, gloss=.25):
    """a painted post: n fat rings of clay, each a little proud of the last"""
    o = []
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n; q0, q1 = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n; e = (b - a) * .14
        o.append(spun([(q0 * .93, a), (q0 * 1.02, a + e), (q1 * 1.02, b - e), (q1 * .93, b)], clay(cols[i % len(cols)], gloss), loc=(x, y, 0), seg=seg, lump=wob, dents=2, dent=.0008))
    return o


def machine(name, parts, tris=4400, ao=.03, **k):
    par = {'mov': next((q for q in parts if q.endswith('+mov')), None)}
    P = {}; parents = {}
    for q, v in parts.items():
        if q.endswith('+mov'): parents['mov'] = q[:-4]; q = q[:-4]
        P[q] = v
    return build(name, P, tris, ao=ao, parents=parents, split=True, dark=.36, **k)


# ================================================================ 1. the rowing boat
def rowBoat():
    r = random.Random('rowBoat'); LEN = .176
    def hull(s, t, off=0, side=1):                                            # s -1 bow .. 1 stern, t 0 keel .. 1 gunwale
        B = .070 * (max(0, 1 - max(0, -s) ** 2.4)) ** .72 * (1 - .30 * max(0, s) ** 2.2); H = .050 + (.030 * s * s if s < 0 else .012 * s * s); zk = .016 + .030 * max(0, -s - .55) ** 1.5
        x = B * t ** .60 * (1 - .06 * t * t); n = V((side * (.35 + t), -.8 * max(0, -s) ** 3, -.9 * (1 - t))).normalized(); return V((side * x, s * LEN, zk + H * t ** 1.30)) + n * off
    def strake(side, i, n, s0, s1, mat, off, lap=.0042, th=.0034, nu=9, sag=0, jag=0):
        t0, t1 = i / n + .015, (i + 1) / n + .02
        def f(u, v): s = s0 + (s1 - s0) * u; q = (r.uniform(-1, 1) * jag if u in (0, 1) else 0); return hull(s + q, t0 + (t1 - t0) * v, off + lap * (1 - v) - sag * math.sin(PI * u), side)
        o = skin(f, nu, 1, mat, thick=th, fin=dict(lump=.0006)); return lean(o)
    o = []
    # the wreck: a grey shell with a hole you could walk through
    for side in (-1, 1):
        for i in range(5):
            runs = {(-1, 3): [(-.90, .15), (.55, .97)], (-1, 4): [(-.20, .62)], (1, 2): [(-.92, -.42), (.30, .98)], (1, 3): [(-.88, -.55), (.44, .97)], (1, 4): [(-.86, -.30)]}.get((side, i), [(-.93, .98)])
            for a, b in runs: o.append(strake(side, i, 5, a, b, drift(r), 0, nu=max(3, round((b - a) * 4.5)), jag=.05))
        for s in (-.55, -.12, .30, .70):
            top = r.uniform(.78, 1.05); o.append(line([hull(s, t, -.004, side) for t in (.05, .35, .7, top)], [.0046, .0044, .0040, .0030], clay(tint(OLD, r, .1)), seg=5, per=1, cap=True))
    o.append(skin(lambda u, v: ((u * 2 - 1) * hull(1, max(.02, v))[0] * .99, LEN - .003, hull(1, v)[2]), 4, 3, drift(r), thick=.006, keep=lambda u, v: not (u > .7 and v > .6), fin=dict(lump=.0008))); o[-1]['keep'] = 1
    o.append(sand_heap((0, .030, .018), .046, .090, .017, r)); 
    for q, side, t1, w in ((-.30, 1, .30, .0060), (-.40, 1, .48, .0052), (.10, -1, .22, .0060), (.22, -1, .40, .0050), (-.62, -1, .42, .0054)): o.append(line([hull(q + .03 * math.sin(i * 2), 1 - (1 - t1) * i / 4, .0022, side) for i in range(5)], [w * .7, w, w, w * .8, w * .3], clay(r.choice([WEED, WEED2, '#5C5A2E']), .35), seg=6, per=1, flat=.4, cap=True))
    o.append(barnacles([(hull(r.uniform(-.7, .9), r.uniform(.15, .55), .005, s), hull(0, .4, 1, s) - hull(0, .4, 0, s)) for s in (-1, 1) for _ in range(7)], .0048, 3))
    for y in (-.085, .100):                                                   # driftwood chocks that hold it upright
        for s in (-1, 1): o.append(beam((s * .066, y + r.uniform(-.006, .006), 0), (s * .036, y, .026), .022, .015, clay(tint(OLD, r, .1)), cuts=3, up=(0, 1, 0)))
        o.append(beam((-.072, y, .006), (.074, y + .004, .006), .020, .012, drift(r), cuts=3))
    # p1 keel, stem and stern post
    red = clay(RUST, .25); k = [line([(0, .176, .006), (0, .10, .005), (0, -.02, .005), (0, -.10, .007), (0, -.150, .018), (0, -.176, .044), (0, -.186, .078), (0, -.190, .112)], [.0090, .0090, .0092, .0092, .0095, .0098, .0092, .0080], red, seg=7, per=2, cap=True), line([(0, .183, .002), (0, .186, .040), (0, .187, .086)], [.0088, .0084, .0076], red, seg=8, per=2, cap=True)]
    k.append(knob((0, -.190, .121), (.0110, .0110, .0100), clay(BRASS, .7), seg=10, rows=5)); k.append(loop((0, -.193, .070), .0075, .0020, clay(BRASS, .7), rot=(PI / 2, 0, .3), n=10, sides=5)); k.append(beam((0, -.120, .014), (0, .150, .014), .012, .006, clay('#C9683F', .2), cuts=4))
    # p2 thwarts
    hon = lambda: clay(tint('#D39A58', r, .06), .2); T = []
    for s, w in ((-.32, .034), (.16, .038), (.66, .034)):
        y = s * LEN; b = hull(s, .82, -.004)[0]; z = hull(s, .62)[2] + .004; T.append(slab((0, y, z), (2 * b, w, .010), hon(), nx=4, rot=(0, 0, r.uniform(-.02, .02)), bevel=.003, under=True))
        for q in (-1, 1): T.append(line([(q * (b - .016), y, z), (q * (b - .004), y, z + .006), (q * (b + .001), y, z + .022)], [.0050, .0056, .0036], clay('#A86A38', .2), seg=6, per=2, cap=True))
    T.append(line([(0, .16 * LEN, .016), (0, .16 * LEN, hull(.16, .62)[2] + .004)], .0062, clay('#A86A38', .2), seg=7, per=1)); T.append(slab((0, .66 * LEN, hull(.66, .62)[2] + .0135), (.050, .026, .008), clay(TEAL), nx=2, bevel=.004))
    # p3 oars, resting in their rowlocks
    O = []
    for s in (-1, 1):
        y = -.004 * s; lock = hull(y / LEN, 1.0, .002, s); c = lock + V((0, 0, .013)); d = V((s * .90, .40 + .06 * s, -.20)).normalized(); a, e = c - d * .062, c + d * .125; oar = clay('#E3B577', .2)
        O.append(line([a, c, e - d * .040], [.0044, .0054, .0044], oar, seg=8, per=2, cap=True)); O.append(line([a - d * .003, a + d * .020], .0062, clay(RUST, .2), seg=8, per=1, cap=True)); O.append(line([c - d * .010, c + d * .010], .0070, clay('#6B3A22', .2), seg=8, per=1, cap=True))
        n = d.cross(V((0, 0, 1))).normalized(); q = lambda t, h, w1, w2: slab(e - d * t, (w1, w2, .0052), clay(h, .3), rot=tuple(Matrix((n, d, n.cross(d))).transposed().to_euler()), bevel=.0022, nx=2, under=True)
        O += [q(.034, CREAM, .021, .020), q(.013, RUST, .026, .0225), q(-.0085, CREAM, .026, .0205)]
        O.append(line([lock + V((0, -.010, .017)), lock + V((0, -.0085, .006)), lock + V((0, 0, .000)), lock + V((0, .0085, .006)), lock + V((0, .010, .017))], .0026, clay(BRASS, .7), seg=6, per=2, cap=True))
    # p4 rudder and tiller
    y0 = .194; rud = [skin(lambda u, v: (0.0045, y0 + .004 + u * (.034 - .012 * v + .010 * math.sin(v * PI)), .004 + v * .082), 4, 5, clay(TEAL, .3), thick=.0090, fin=dict(lump=.0006))]; lean(rud[0]); rud.append(line([(0, y0 + .004, .002), (0, y0 + .003, .050), (0, y0, .100)], [.0070, .0068, .0072], clay('#356B66', .3), seg=8, per=2, cap=True))
    rud.append(line([(0, y0 + .006, .098), (0, y0 - .020, .101), (0, y0 - .062, .096)], [.0062, .0056, .0060], clay('#D39A58', .3), seg=8, per=2, cap=True)); rud.append(knob((0, y0 - .068, .0955), .0085, clay(RUST, .4), seg=9, rows=5))
    for z in (.024, .070): rud.append(slab((0, y0 + .013, z - .0045), (.0130, .032, .009), clay(BRASS, .7), bevel=.002)); rud.append(knob((0, y0 - .001, z), (.0062, .0062, .0070), clay(BRASS, .7), seg=7, rows=4))
    rud.append(star((.0066, y0 + .022, .046), (1, 0, 0), .0095, .0034, 5, clay(MUST, .4), spin=.3)); rud.append(star((-.0066, y0 + .022, .046), (-1, 0, 0), .0095, .0034, 5, clay(MUST, .4), spin=.3))
    # p5 the coat of paint: every plank new and bright, inside and out
    P = []; cols = ['#2F6F78', '#3A8088', '#46949A', '#F3E6CB', '#E2AE42']
    for side in (-1, 1):
        for i, h in enumerate(cols): P.append(strake(side, i, 5, -.975, 1.0, clay(h, .35), .0058, lap=.0046, th=.0030, nu=9))
        P.append(line([hull(s, 1.03, .0060, side) for s in (-.985, -.86, -.6, -.3, 0, .35, .7, 1.0)], .0056, clay('#C65D3C', .35), seg=6, per=2, cap=True))
        q = face_away(skin(lambda u, v: hull(-.95 + 1.93 * u, .10 + .88 * v, -.0052, side), 10, 2, clay('#F0DDB6', .1), fin=dict(lump=.0006)), (0, 0, .3), inward=True); q['keep'] = 1; P.append(q); c = hull(-.70, .80, .0092, side); P.append(star(c, (side, -.62, -.25), .0125, .0036, 5, clay(MUST, .5), spin=.5))
    P.append(skin(lambda u, v: ((u * 2 - 1) * (hull(1, max(.02, v))[0] + .006), LEN + .0095, hull(1, v)[2] - .002), 4, 3, clay('#3A8088', .35), thick=.0165, fin=dict(lump=.0008))); lean(P[-1]); P.append(skin(lambda u, v: ((u * 2 - 1) * (hull(1, .12 + .86 * v)[0] - .0050), LEN - .0085, hull(1, .12 + .86 * v)[2]), 4, 2, clay('#F0DDB6', .1), thick=.0030, fin=dict(lump=.0004))); lean(P[-1]); P.append(beam((-.053, LEN + .002, hull(1, 1)[2] + .001), (.053, LEN + .002, hull(1, 1)[2] + .001), .020, .009, clay('#C65D3C', .35), cuts=4))
    for x in (-.026, 0, .026): P.append(slab((x, .012, .030), (.023, .240 - abs(x) * 2.6, .005), clay(tint('#D9A868', r, .05), .1), ny=3, bevel=.0016))
    crook(o + k + T + O + rud + P, .0014, 8, 1)
    return machine('rowBoat', {'body': (None, o), 'p1': ((0, 0, .006), k), 'p2': ((0, 0, .045), T), 'p3': ((0, 0, .085), O), 'p4': ((0, y0, .050), rud), 'p5': ((0, 0, .040), P)}, 5000)


# ================================================================ 2. the handcart
def handCart():
    r = random.Random('handCart'); o = []; WZ, AY = .056, .022
    # wreck: a grey frame propped on two stones, one side of the bed still clinging on
    for s in (-1, 1): o.append(beam((s * .046, -.070, .078), (s * .046, .104, .078), .016, .018, drift(r), cuts=5, dents=4))
    o += snapped((.052, .092, .080), (-.012, .096, .080), .016, .014, drift(r), r); o.append(beam((-.050, -.048, .080), (.050, -.044, .080), .014, .014, drift(r), cuts=3)); o.append(beam((-.050, .030, .080), (.050, .032, .080), .014, .014, drift(r), cuts=3))
    for x, L in ((-.034, .150), (-.012, .078), (.030, .110)): o += snapped((x, .096, .092), (x + r.uniform(-.004, .004), .096 - L, .092), .019, .007, drift(r), r, cuts=3)
    o += snapped((-.0485, .096, .103), (-.049, .014, .103), .016, .008, drift(r), r, up=(1, 0, 0), cuts=3)
    for s in (-1, 1): o.append(beam((s * .044, -.052, 0), (s * .046, -.056, .072), .014, .013, clay(tint(OLD, r, .1)), cuts=3))
    o.append(ell('st1', (-.030, .066, .034), (.036, .030, .036), clay('#8C8A86'), dents=6, dent=.004, power=.8)); o.append(ell('st2', (.034, .058, .030), (.030, .028, .040), clay('#7B7C80'), dents=6, dent=.004, power=.8)); o.append(ell('st3', (.012, .084, .012), (.018, .014, .013), clay('#9A958C'), sub=3))
    # what is left of a wheel, half in the sand
    c = V((.010, -.046, .006)); o += [line([c + V((.046 * math.cos(a), .046 * math.sin(a), .004 + .012 * math.sin(a))) for a in [.2 + i * .33 for i in range(9)]], .0070, drift(r), seg=6, per=1, cap=True)]
    for a in (.7, 1.5, 2.5): o.append(line([c, c + V((.040 * math.cos(a), .040 * math.sin(a), .004 + .010 * math.sin(a)))], [.0048, .0036], drift(r), seg=5, per=1, cap=True))
    o.append(knob(c + V((0, 0, .002)), (.013, .013, .009), rusty(r), rows=4)); o += weeds([(-.030, -.0555, .080), (-.018, -.0555, .078), (.026, .0235, .078), (.034, -.0530, .080)], r, .042); o.append(barnacles([((s * .0535, r.uniform(-.06, .1), .074), (s, 0, .2)) for s in (-1, 1) for _ in range(5)], .0044, 5))
    # p1 wheels
    W = []
    for s in (-1, 1): W += _wheel((s * .088, AY, WZ), .054, .017, 8, MUST, RUST, s)
    # p2 axle, on two leaf springs
    A = [line([(-.106, AY, WZ), (-.05, AY, WZ + .0006), (.05, AY, WZ - .0006), (.106, AY, WZ)], [.0062, .0078, .0078, .0062], clay('#55606A', .5), seg=9, per=2, cap=True)]
    for s in (-1, 1):
        A.append(knob((s * .110, AY, WZ), (.0085, .0110, .0110), clay(BRASS, .75), seg=10, rows=5)); A.append(spun([(.0078, -.006), (.0120, -.004), (.0120, .004), (.0078, .006)], clay(BRASS, .75), loc=(s * .062, AY, WZ), rot=(0, PI / 2, 0), seg=12))
        for i, (L, z) in enumerate(((.050, .0100), (.036, .0050), (.022, .0005))): A.append(line([(s * .046, AY - L, WZ + z + .0075), (s * .046, AY, WZ + z), (s * .046, AY + L, WZ + z + .0075)], .0056, clay(['#3E7E78', '#4B9088', '#3E7E78'][i], .4), seg=6, per=2, flat=.45, cap=True))
        A.append(slab((s * .046, AY, WZ - .0055), (.016, .013, .024), clay(RUST, .4), bevel=.003))
    # p3 the bed
    B = []; teal, z0 = ['#3F8C84', '#378078', '#49988F'], .096
    for i in range(5): x = -.048 + i * .024; B.append(slab((x, .018, z0 - .003), (.0228, .176, .0085), clay(tint('#C99355', r, .06), .15), ny=3, bevel=.002, under=True))
    def side(a, b, h, lean_, m, j):
        a, b = V(a), V(b); d = (b - a).normalized(); n = V((d.y, -d.x, 0)); q = []
        for i in range(2): z = i * h / 2; q.append(skin(lambda u, v, z=z: a + (b - a) * u + n * (lean_ * (z + v * (h / 2 - .0015)) / h) + V((0, 0, z + v * (h / 2 - .0015) + (.004 * math.sin(PI * u) if False else 0))), 3, 1, clay(teal[(i + j) % 3], .3), thick=.0075, fin=dict(lump=.0008))); lean(q[-1])
        q.append(line([a + n * (lean_ + .0036) + V((0, 0, h + .002)), (a + b) / 2 + n * (lean_ + .0036) + V((0, 0, h + .0005)), b + n * (lean_ + .0036) + V((0, 0, h + .002))], .0052, clay('#F0DDB4', .2), seg=6, per=2, cap=True)); return q
    B += side((-.062, .108, z0), (-.062, -.072, z0), .044, -.010, 0, 0); B += side((.062, -.072, z0), (.062, .108, z0), .044, -.010, 0, 1); B += side((.062, .108, z0), (-.062, .108, z0), .044, -.010, 0, 2); B += side((-.062, -.072, z0), (.062, -.072, z0), .030, -.006, 0, 1)
    for x in (-1, 1):
        for y, h in ((.110, .056), (-.074, .046)): B.append(line([(x * .064, y, z0 - .004), (x * .073, y * 1.05, z0 + h)], [.0068, .0062], clay(RUST, .3), seg=7, per=1, cap=True)); B.append(knob((x * .074, y * 1.055, z0 + h + .005), .0078, clay(MUST, .4), seg=9, rows=4))
        B.append(star((x * .0780, .020, z0 + .022), (x, 0, .22), .0150, .0050, 5, clay(MUST, .45), spin=PI / 2 + .1))
    # p4 handles
    H = []
    for s in (-1, 1):
        H.append(line([(s * .046, .000, .083), (s * .047, -.070, .084), (s * .050, -.118, .094), (s * .045, -.166, .101)], [.0070, .0078, .0074, .0066], clay('#D39A58', .3), seg=8, per=3, cap=True)); H.append(line([(s * .0492, -.128, .096), (s * .0452, -.160, .1003)], .0092, clay('#A8452A', .3), seg=8, per=1, cap=True))
        for y in (-.026, -.060): H.append(spun([(.0076, -.0035), (.0098, -.0025), (.0098, .0025), (.0076, .0035)], clay(BRASS, .7), loc=(s * .0466, y, .0838), rot=(PI / 2, 0, 0), seg=10))
    H.append(line([(-.047, -.144, .098), (0, -.150, .101), (.047, -.144, .098)], [.0056, .0066, .0056], clay('#D39A58', .3), seg=8, per=2, cap=True))
    # p5 the bell, on a curl of brass
    bx, by = 0, -.080; E = [line([(bx, by - .002, .120), (bx, by - .002, .160), (bx, by - .014, .186), (bx, by - .038, .190), (bx, by - .047, .176)], [.0056, .0048, .0044, .0042, .0036], clay('#3E7E78', .5), seg=7, per=3, cap=True), slab((bx, by - .005, .102), (.030, .008, .030), clay(BRASS, .7), rot=0, bevel=.003), line([(bx, by - .002, .162), (bx, by + .010, .174), (bx, by + .004, .184), (bx, by - .003, .178)], [.0036, .0036, .0032, .0026], clay('#3E7E78', .5), seg=6, per=2, cap=True)]
    E.append(knob((bx, by - .047, .1735), (.0048, .0048, .0042), clay(BRASS, .7), seg=8, rows=4)); pv = (bx, by - .047, .172); M = bell((bx, by - .047, .171), .0215, .030, clay(BRASS, .8), seg=16) + [knob((bx, by - .047, .139), .0056, clay('#A8452A', .5), seg=8, rows=4), line([(bx, by - .047, .160), (bx, by - .047, .142)], .0020, clay(IRON, .4), seg=5, per=1)]
    crook(o + W + A + B + H + E + M, .0013, 9, 2)
    return machine('handCart', {'body': (None, o), 'p1': ((0, AY, WZ), W), 'p2': ((0, AY, WZ), A), 'p3': ((0, .018, z0), B), 'p4': ((0, -.026, .084), H), 'p5+mov': ((bx, by, .118), E), 'mov': (pv, M)}, 5000)


def _wheel(c, R0, w, n, rim, spoke, s=1, hub='#3E7E78'):
    q = [spun([(R0 * .80, -w * .42), (R0 * .97, -w * .46), (R0 * .97, w * .46), (R0 * .80, w * .42), (R0 * .80, -w * .42)], clay(rim, .35), loc=c, rot=(0, PI / 2, 0), seg=20, lump=.0005), spun([(R0 * .96, -w * .40), (R0 * 1.03, -w * .34), (R0 * 1.03, w * .34), (R0 * .96, w * .40)], clay('#4A5058', .4), loc=c, rot=(0, PI / 2, 0), seg=20, lump=.0005)]
    for i in range(n): a = 2 * PI * i / n + .15; d = V((0, math.cos(a), math.sin(a))); q.append(line([V(c) + d * R0 * .14, V(c) + d * R0 * .5, V(c) + d * R0 * .84], [w * .28, w * .22, w * .30], clay(spoke, .3), seg=6, per=1))
    q.append(spun([(0, -w * .85), (R0 * .15, -w * .8), (R0 * .23, 0), (R0 * .15, w * .8), (0, w * .85)], clay(hub, .4), loc=c, rot=(0, PI / 2, 0), seg=12)); return q


# ================================================================ 3. the ship's lantern
def shipLantern():
    r = random.Random('shipLantern'); o = []; B = .036
    # wreck: a dented pan gone green, a crooked stub of cage, a crust of salt
    o.append(spun([(.050, 0), (.063, .004), (.066, .014), (.058, .022), (.052, .030), (.054, .036), (.047, .034), (.034, .026), (0, .024)], clay('#7C8F7C', .2), seg=22, dents=16, dent=.0036, dr=.011, lump=.0018))
    o.append(paint(spun([(.0560, .0235), (.0585, .0265), (.0555, .0300)], clay(RUSTY), seg=20, dents=8, dent=.002), lambda p, c: c))
    for a, L, b in ((.39, .050, .4), (2.75, .026, -.5), (4.32, .030, .3)): p = V((.0475 * math.cos(a), .0475 * math.sin(a), .030)); o.append(line([p, p + V((.004 * b, .003 * b, L * .6)), p + V((.018 * b, .014 * b, L))], [.0042, .0036, .0016], rusty(r), seg=6, per=2, cap=True))
    o.append(line([(.0475 * math.cos(a), .0475 * math.sin(a), .040 + .006 * math.sin(a * 2)) for a in (2.2, 2.6, 3.0, 3.4)], .0030, rusty(r), seg=6, per=2, cap=True)); o.append(sand_heap((.004, .006, .024), .032, .030, .010, r))
    for x, y, q in ((.020, -.012, .008), (-.014, .010, .006)): o.append(knob((x, y, .034), (q, q * .8, q * .5), clay('#8E949B', .3), seg=7, rows=3))
    o += weeds([(-.060, -.018, .020), (-.054, -.030, .020), (.052, .034, .024)], r, .030, .0036); o.append(barnacles([((.064 * math.cos(a), .064 * math.sin(a), .010 + .004 * math.sin(a * 5)), (math.cos(a), math.sin(a), .2)) for a in (-1.9, -1.6, -.4, -.2, .9, 2.4, 3.4, 3.7)], .0050, 7))
    # p1 the lens: a fat barrel of ribbed glass between two brass hoops
    G = glass('#DDF3E4'); ribs = []; n = 6; h_ = .0665 / n
    for i in range(n): z0, z1 = .050 + i * h_, .050 + (i + 1) * h_; q = .0385 + .0040 * math.sin(PI * (i + .5) / n); ribs += [(q - .0034, z0), (q, z0 + h_ * .5)]
    ribs.append((.0355, .1165)); L = [spun(ribs, G, seg=20, lump=0, dents=0)]; bz = .1165
    L += [spun([(.030, .040), (.044, .0405), (.0450, .0475), (.0395, .0515), (.034, .0510)], clay(BRASS, .75), seg=22, lump=.0004, dents=0), spun([(.034, bz - .001), (.0400, bz - .001), (.0440, bz + .0035), (.0425, bz + .0095), (.030, bz + .0095)], clay(BRASS, .75), seg=22, lump=.0004, dents=0)]
    # p2 the burner: a copper pot, a brass gallery, a wick and its key
    U = [spun([(.018, .0265), (.0275, .0275), (.0290, .0340), (.0215, .0410), (.0130, .0440)], clay(COPPER, .75), seg=20, dents=2, dent=.0006), spun([(.0125, .043), (.0165, .046), (.0150, .053), (.0175, .056), (.0110, .062), (.0070, .060)], clay(BRASS, .75), seg=16, lump=.0003, dents=0)]
    U.append(slab((0, 0, .058), (.0125, .0050, .0095), clay('#F2E6CC'), bevel=.0014)); U.append(slab((0, 0, .0655), (.0125, .0050, .0030), clay('#4A3A32'), bevel=.0012)); U.append(line([(0, -.014, .049), (0, -.034, .0480)], .0026, clay(BRASS, .7), seg=6, per=1)); U.append(cog((0, -.034, .0480), (0, -1, 0), .0095, .0050, 9, clay('#A8452A', .5)))
    for a in range(6): U.append(knob((.0163 * math.cos(a * PI / 3), .0163 * math.sin(a * PI / 3), .0530), .0024, clay(COPPER, .7), seg=6, rows=3))
    # p3 the cage: red hoops, brass bars, and the chimney cap
    red = clay('#C4492E', .45); C = [spun([(.046, .0315), (.0625, .0315), (.0645, .0375), (.0605, .0425), (.0475, .0415), (.046, .0315)], red, seg=22, lump=.0005, dents=2, dent=.0008), spun([(.044, .1235), (.0600, .1240), (.0625, .1290), (.0560, .1360), (.0400, .1500), (.0300, .1560), (.0300, .1630), (.0230, .1660)], red, seg=22, lump=.0005, dents=3, dent=.0010)]
    C.append(spun([(.0215, .158), (.0360, .1625), (.0345, .1685), (.0180, .1770), (.0100, .1800), (0, .1802)], clay('#D9573A', .45), seg=20, lump=.0005, dents=0))
    for i in range(8):
        a = 2 * PI * i / 8 + PI / 8; c, q = math.cos(a), math.sin(a); C.append(line([(c * .0565, q * .0565, .038), (c * .0600, q * .0600, .083), (c * .0560, q * .0560, .128)], .0030, clay(BRASS, .7), seg=6, per=2)); C.append(knob((c * .0600, q * .0600, .0415), .0044, clay(BRASS, .7), seg=7, rows=3)); C.append(knob((c * .0330, q * .0330, .1600), .0034, clay('#5A2418'), seg=6, rows=3))
    for z in (.067, .102): C.append(loop((0, 0, z), .0598, .0026, clay(BRASS, .7), n=22, sides=5))
    # p4 the hook
    H = [spun([(.0110, .1770), (.0130, .1800), (.0085, .1850), (.0060, .1900), (0, .1910)], clay(BRASS, .75), seg=12, lump=.0003, dents=0), loop((0, 0, .1965), (.0105, .0105), .0034, clay('#55606A', .6), rot=(PI / 2, 0, .2), n=14, sides=6)]
    H.append(line([(0, 0, .2010), (.0005, 0, .2120), (.012, 0, .2210), (.0155, 0, .2340), (.004, 0, .2445), (-.0110, 0, .2380), (-.0125, 0, .2280)], [.0046, .0050, .0052, .0052, .0050, .0040, .0020], clay('#3E7E78', .55), seg=8, per=3, cap=True)); H.append(knob((-.0128, 0, .2265), .0042, clay(BRASS, .75), seg=8, rows=4))
    # p5 the light itself
    F = [candle((0, 0, .0655), .046, .0165, .10, 2.4, .6, 14), candle((-.0095, .004, .0655), .026, .0085, -.18, 2.2, 1.5, 9), candle((.0100, .003, .0655), .022, .0075, .22, 2.2, 2.5, 9)]
    for x, y, z in ((-.016, -.006, .101), (.015, .004, .107), (.004, -.008, .1165)): F.append(knob((x, y, z), (.0022, .0022, .0032), glow('#FFB347', 2.4), seg=6, rows=4))
    crook(o + L + U + C + H + F, .0010, 10, 3)
    return machine('shipLantern', {'body': (None, o), 'p1': ((0, 0, .083), L), 'p2': ((0, 0, .044), U), 'p3': ((0, 0, .100), C), 'p4': ((0, 0, .1965), H), 'p5': ((0, 0, .066), F)}, 4600)


# ================================================================ 4. the weather vane
def _skirt(H):
    """new copper leaf over the broken top of the roof, cut in scallops along the bottom"""
    def f(u, v):
        k = u * 4; i = int(k) % 4; t = k - int(k); nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[i]; dip = abs(math.sin(PI * t * 3)) ** .7; w = 1 - v * (.60 + .10 * dip); half = .060 * (1 - w) + .012 * w + .0066; x = (t - .5) * 2 * half; return (nx * half - ny * x, ny * half * .95 + nx * x, .0125 + H * w)
    cs = [clay(h, .6) for h in ('#C9553A', '#D9694A', '#B94A31')]; o = skin(f, 40, 1, cs[0], closed=True, mats=cs, pick=lambda u, v: int(u * 12) % 3, thick=.0044, fin=dict(lump=.0004)); face_away(o, (0, 0, 0)); o['keep'] = 1; return o


def weatherVane():
    r = random.Random('weatherVane'); o = []; H = .062
    # wreck: the peak of a roof with half its slates gone, and a snapped stump of pole
    o.append(slab((0, 0, 0), (.128, .118, .008), drift(r), bevel=.003, nx=2, ny=2)); half = lambda v: .060 * (1 - v) + .012 * v
    for i, (nx, ny) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        def f(u, v, nx=nx, ny=ny): q = half(v); t = (u - .5) * 2 * q; return (nx * q - ny * t, ny * q * .94 + nx * t, .008 + H * v)
        o.append(cells(f, 4, 4, [clay(h, .15) for h in ('#5D6B78', '#6C7883', '#4F5B68', '#77717F')], clay('#7A6148'), lift=.0040, gap=.05, vgap=.08, stagger=.5, closed=False, seed=40 + i, skip=lambda u, v, i=i: (i, round(v * 4 + .5)) in ((0, 3), (3, 2)) and u > .35 or (i == 1 and v > .7 and u < .6)))
        o.append(line([(f(0, 0)), f(0, .5), f(0, 1)], [.0056, .0052, .0048], clay('#8C8A86'), seg=6, per=1, cap=True))
    o += snapped((-.020, -.0575, .021), (.018, -.0545, .026), .010, .004, clay('#7A6148'), r, cuts=3); o.append(slab((.040, -.064, .004), (.022, .017, .0045), clay('#5D6B78', .15), rot=(.2, .3, .5), bevel=.0014)); o.append(slab((-.058, -.066, .004), (.020, .016, .0045), clay('#6C7883', .15), rot=(.1, -.2, -.4), bevel=.0014))
    o.append(spun([(.0165, H + .004), (.0172, H + .010), (.0155, H + .017), (.0115, H + .018), (0, H + .016)], clay('#8A8D84', .1), seg=12, dents=5, dent=.002)); o.append(line([(0, 0, H + .012), (.001, 0, H + .030), (.007, .001, H + .040)], [.0062, .0058, .0046], rusty(r), seg=7, per=2, cap=True)); o.append(line([(.007, .001, H + .040), (.011, .002, H + .046)], [.0030, .0006], rusty(r), seg=5, per=1))
    for a, b, q in ((-.044, -.030, .010), (.030, -.052, .008), (.050, .016, .009)): o.append(knob((a, b, .010 + .040 * (1 - max(abs(a), abs(b)) / .062) + .006), (q, q, q * .55), clay('#7E9A4C'), seg=8, rows=4, lump=.12))
    o += weeds([(-.036, -.044, .030), (.012, -.058, .020)], r, .026, .0034)
    # p1 the pole: painted like a barber's, brass at the joints
    P = [_skirt(H)] + bands(0, 0, H + .008, .172, .0088, .0064, [CREAM, '#C4492E'], 8, seg=10); P.append(spun([(.0085, H + .006), (.0225, H + .010), (.0235, H + .017), (.0120, H + .025), (.0085, H + .023)], clay(BRASS, .75), seg=14, lump=.0003, dents=0)); P += [knob((0, 0, .1780), (.0125, .0125, .0110), clay(BRASS, .75), seg=12, rows=6), line([(0, 0, .174), (0, 0, .262)], [.0050, .0040], clay(BRASS, .7), seg=8, per=1)]
    P.append(line([(0, 0, .262), (0, 0, .274)], .0038, clay(BRASS, .7), seg=8, per=1, cap=True))
    # p4 which way is which: star for north, sun for east, wave for south, moon for west
    zL = .150; L = [collar(.0078, .0130, .0130, clay('#3E7E78', .5), loc=(0, 0, zL), seg=12)]
    for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)): L.append(line([(dx * .010, dy * .010, zL), (dx * .040, dy * .040, zL - .003), (dx * .0665, dy * .0665, zL + .003)], [.0038, .0032, .0034], clay('#3E7E78', .5), seg=6, per=2, cap=True))
    fw = V((0, -1, 0)); c = lambda dx, dy: V((dx * .068, dy * .068, zL + .010)); m = clay(BRASS, .7)
    L.append(star(c(0, 1) + V((0, .002, .004)), fw, .0170, .0052, 5, m, spin=PI / 2)); L.append(star(c(0, 1) + V((0, .002, .004)), -fw, .0170, .0052, 5, m, spin=PI / 2))
    p = c(1, 0) + V((.005, 0, 0)); L.append(disc(p + V((0, .003, 0)), fw, .0088, .0066, m, seg=14)); L += [knob(p + V((.0145 * math.cos(a), 0, .0145 * math.sin(a))), (.0024, .0026, .0046), m, rot=(0, PI / 2 - a, 0), seg=6, rows=3) for a in [i * PI / 4 for i in range(8)]]
    p = c(0, -1); L.append(line([p + V((-.0200, 0, -.0060)), p + V((-.0105, 0, -.0030)), p + V((-.0035, 0, .0070)), p + V((.0060, 0, .0115)), p + V((.0130, 0, .0070)), p + V((.0115, 0, .0005)), p + V((.0055, 0, .0015))], [.0030, .0052, .0058, .0050, .0040, .0032, .0016], m, seg=7, per=2, cap=True)); L.append(line([p + V((-.0190, 0, -.0070)), p + V((0, 0, -.0082)), p + V((.0180, 0, -.0070))], [.0030, .0038, .0024], m, seg=7, per=2, cap=True))
    p = c(-1, 0) + V((-.004, 0, .001)); L.append(line([p + V((.0125 * math.cos(a), 0, .0125 * math.sin(a))) for a in [.9 + i * .75 for i in range(6)]], [.0012, .0036, .0050, .0052, .0038, .0012], m, seg=7, per=2, cap=True))
    # p2 the arrow
    zA = .200; A = [line([(-.074, 0, zA), (0, 0, zA + .001), (.070, 0, zA)], [.0046, .0052, .0044], clay('#C4492E', .4), seg=8, per=2, cap=True), knob((0, 0, zA), (.0125, .0125, .0100), clay(BRASS, .75), seg=12, rows=6)]
    A.append(lean(skin(lambda u, v: (.062 + u * .036, .0040, zA + (v - .5) * .040 * (1 - u) ** .9), 3, 2, clay(MUST, .5), thick=.0080, fin=dict(lump=.0004))))
    for s in (-1, 1): A.append(lean(skin(lambda u, v, s=s: (-.104 + u * .044 + .013 * v, .0036, zA + s * (.001 + v * .021)), 3, 2, clay([MUST, '#E9C063'][s > 0], .5), thick=.0056, fin=dict(lump=.0004)))); 
    for i in range(3): A.append(line([(-.093 + i * .013, 0, zA + .0205), (-.099 + i * .013, 0, zA + .002), (-.093 + i * .013, 0, zA - .0205)], .0050, clay('#C4492E', .4), seg=6, per=1, cap=True))
    # p3 the fish that rides on it
    zF = .238; te, li = clay('#3E8C86', .5), clay('#E8D9B0', .4)
    def fish(u, v): a = 2 * PI * u; t = v; q = (math.sin(PI * min(1, t * 1.06 + .05)) ** .62) * (1 - .62 * t ** 2.2); return (.056 - t * .098, .0165 * q * math.cos(a), zF + .0245 * q * math.sin(a) + .004 * math.sin(t * PI))
    b = skin(fish, 12, 10, te, closed=True, mats=[te, li, clay('#4FA39A', .5)], pick=lambda u, v: 1 if .56 < u < .94 else (2 if (int(v * 10) + int(u * 12)) % 2 else 0), fin=dict(lump=.0005)); face_away(b, (0, 0, zF)); b['keep'] = 1; F = [b, coin((.0572, 0, zF), (1, 0, 0), .003, te, seg=6)]
    co = clay('#E07A4E', .4)
    for s in (-1, 1): F.append(lean(skin(lambda u, v, s=s: (-.034 - u * .030 - .004 * v, .0030, zF + .002 + s * v * (.006 + .020 * u)), 3, 2, co, thick=.0060, fin=dict(lump=.0004)))); F.append(knob((.036, s * .0128, zF + .007), .0062, clay('#F6F1E6', .9), seg=9, rows=5)); F.append(knob((.0385, s * .0178, zF + .0075), (.0032, .0024, .0036), clay('#120F10', 1), seg=7, rows=4)); F.append(line([(.014, s * .015, zF - .004), (.002, s * .024, zF - .010), (-.004, s * .023, zF - .006)], [.0046, .0060, .0024], co, seg=6, per=2, flat=.45, cap=True))
    F.append(lean(skin(lambda u, v: (.024 - u * .044 - v * .010, .0028, zF + .021 + .003 * math.sin(PI * u) + v * .016 * math.sin(PI * min(1, .15 + u * .9)) ** .6), 5, 2, co, thick=.0056, fin=dict(lump=.0004)))); F.append(line([(.0535, -.008, zF - .005), (.0590, 0, zF - .0035), (.0535, .008, zF - .005)], .0022, clay('#C4492E', .4), seg=5, per=2, cap=True)); F.append(spun([(.0062, zF - .0290), (.0082, zF - .0270), (.0068, zF - .0180)], clay(BRASS, .7), seg=10, lump=0, dents=0))
    # p5 the cups on top, catching the wind
    zC = .288; E = [spun([(.0042, .268), (.0085, .270), (.0092, .276), (.0050, .280)], clay(BRASS, .75), seg=12, lump=.0003, dents=0), line([(0, 0, .276), (0, 0, .300)], .0030, clay(BRASS, .7), seg=7, per=1), knob((0, 0, .304), (.0062, .0062, .0080), clay('#C4492E', .6), seg=10, rows=5)]
    M = [spun([(.0036, zC - .005), (.0088, zC - .004), (.0088, zC + .004), (.0036, zC + .005)], clay('#3E7E78', .5), seg=12, lump=.0003, dents=0)]
    for i in range(4):
        a = i * PI / 2 + .35; d = V((math.cos(a), math.sin(a), 0)); t = V((-math.sin(a), math.cos(a), 0)); e = d * .044 + V((0, 0, zC)); M.append(line([d * .006 + V((0, 0, zC)), e], .0026, clay(BRASS, .7), seg=6, per=1)); h = clay([ '#C4492E', CREAM][i % 2], .45)
        out = [(0, -.0105), (.0078, -.0085), (.0118, -.0020), (.0126, .0035)]; M.append(spun(out[::-1], h, loc=e + d * .006, rot=aim(t), seg=11, lump=0, dents=0)); face_away(M[-1], e + d * .006 + t * .004); M.append(spun([(.0112, .0035), (.0096, -.0030), (0, -.0070)], clay(mix(['#C4492E', CREAM][i % 2], '#3A2016', .35), .3), loc=e + d * .006, rot=aim(t), seg=9, lump=0, dents=0)); face_away(M[-1], e + d * .006 + t * .002, inward=True); M.append(loop(e + d * .006 + t * .0035, .0119, .0017, h, rot=aim(t), n=12, sides=4))
    crook(o + P + L + A + F + E + M, .0009, 10, 4)
    return machine('weatherVane', {'body': (None, o), 'p1': ((0, 0, H + .008), P), 'p2': ((0, 0, zA), A), 'p3': ((0, 0, zF), F), 'p4': ((0, 0, zL), L), 'p5+mov': ((0, 0, .272), E), 'mov': ((0, 0, zC), M)}, 5000)


# ================================================================ 5. the diving bell
def divingBell():
    r = random.Random('divingBell'); o = []; F = -PI / 2; GA = .62                          # the way in: half angle of the opening at the front
    arch = lambda da, z, z1: abs(da) < GA * (1 if z < z1 - .034 else math.sqrt(max(0, 1 - ((z - z1 + .034) / .034) ** 2)))
    turn = lambda u: 2 * PI * u + PI / 2                                                    # u = .5 looks at us
    away = lambda u: ((turn(u) - F + PI) % (2 * PI)) - PI
    # wreck: a rust-eaten skirt with a torn rim, bent ribs, sand and weed inside
    prof = lambda z: .0800 - .006 * max(0, z - .08) / .06
    def shell(u, v): top = .105 + .030 * noise.noise(V((math.cos(turn(u)) * 2.4, math.sin(turn(u)) * 2.4, 3))) + .010 * noise.noise(V((u * 40, 1, 1))); z = .018 + (top - .018) * v; q = prof(z); a = turn(u); return (q * math.cos(a), q * math.sin(a), z)
    q = skin(shell, 34, 4, clay('#8A5A40', .1), thick=.0050, closed=True, keep=lambda u, v: not arch(away(u), shell(u, v)[2], .100) and not (.10 < u < .17 and .35 < v < .8), fin=dict(lump=.0014, dents=9, dent=.003)); face_away(q, (0, 0, .06)); q['keep'] = 1; o.append(q)
    o.append(spun([(.076, 0), (.0915, .002), (.0925, .014), (.0860, .021), (.0750, .020), (.076, 0)], clay('#6A5B50', .1), seg=26, dents=12, dent=.0026)); o.append(coin((0, 0, .004), (0, 0, 1), .080, clay('#5A4636'), seg=20))
    for a, L, b in ((.9, .075, .3), (2.4, .060, -.5), (3.9, .040, .7)): p = V((.074 * math.cos(a), .074 * math.sin(a), .10)); o.append(line([p, p * .92 + V((.004 * b, 0, .10 + L * .55 - .092)), V((p.x * (.55 + .3 * b), p.y * .6, .10 + L))], [.0056, .0050, .0030], rusty(r), seg=6, per=2, cap=True))
    o.append(studs([((.0835 * math.cos(turn(u)), .0835 * math.sin(turn(u)), z), (math.cos(turn(u)), math.sin(turn(u)), 0)) for u in [.02 + i / 15 for i in range(15)] for z in (.034,) if abs(away(u)) > GA + .1], .0042, clay('#7A4A35')))
    o.append(sand_heap((.004, .006, .006), .066, .060, .022, r)); o += weeds([(.083 * math.cos(a), .083 * math.sin(a), z) for a, z in ((-2.35, .095), (-2.6, .088), (-.55, .10), (.4, .11), (2.9, .10))], r, .055, .0046); o.append(barnacles([((.086 * math.cos(a), .086 * math.sin(a), z), (math.cos(a), math.sin(a), .1)) for a, z in ((-2.45, .045), (-2.6, .055), (-2.5, .062), (-.6, .04), (-.45, .05), (-.5, .062), (.6, .05), (.7, .06), (2.6, .05))], .0056, 9))
    # p1 the dome: one great shining bell that swallows the wreck, with a doorway at the front
    br, bd = clay('#DE9A3C', .7), clay('#C9822C', .7); D = []; Pz = [(.0890, .020), (.0880, .060), (.0885, .110), (.0870, .150), (.0790, .188), (.0600, .216), (.0330, .231), (.0120, .235)]
    def dome(u, v): i = min(len(Pz) - 2, int(v * (len(Pz) - 1))); t = v * (len(Pz) - 1) - i; q = Pz[i][0] + (Pz[i + 1][0] - Pz[i][0]) * t; z = Pz[i][1] + (Pz[i + 1][1] - Pz[i][1]) * t; a = turn(u); return (q * math.cos(a), q * math.sin(a), z)
    q = skin(dome, 30, 9, br, closed=True, keep=lambda u, v: not arch(away(u), dome(u, v)[2], .108), fin=dict(lump=.0008, dents=5, dent=.0016, dr=.014)); face_away(q, (0, 0, .1)); q['keep'] = 1; D.append(q)
    q = skin(lambda u, v: V(dome(u, v * .62)) * .955, 20, 3, clay('#7A4E2C', .2), closed=True, keep=lambda u, v: not arch(away(u), dome(u, v * .62)[2], .120), fin=dict(lump=0)); face_away(q, (0, 0, .1), inward=True); q['keep'] = 1; D.append(q); D.append(coin((0, 0, .124), (0, 0, -1), .083, clay('#5A3A24'), seg=20)); D.append(spun([(.0885, -.001), (.0955, .001), (.0965, .0150), (.0890, .0235)], clay('#3E7E78', .5), seg=26, lump=.0004, dents=0))
    def lintel(u, v): a = (u - .5) * 2 * GA * 1.02; z0 = .076 + .034 * math.sqrt(max(0, 1 - ((u - .5) * 2) ** 2)); q = .0893 + .0012 * v; return (q * math.cos(F + a), q * math.sin(F + a), z0 + (.130 - z0) * v)
    q = skin(lintel, 12, 2, br, fin=dict(lump=.0004)); face_away(q, (0, 0, .11)); q['keep'] = 1; D.append(q)
    door = [V((.0905 * math.cos(F + a), .0905 * math.sin(F + a), z)) for a, z in [(-GA, .018), (-GA, .048), (-GA, .076)] + [(-GA * math.cos(b), .076 + .034 * math.sin(b)) for b in (.45, .9, 1.35, 1.79, 2.24, 2.69)] + [(GA, .076), (GA, .048), (GA, .018)]]; D.append(line(door, .0066, clay('#C4492E', .5), seg=7, per=1, cap=True))
    D.append(spun([(.0860, .126), (.0945, .1275), (.0945, .1385), (.0855, .1400)], clay('#3E7E78', .5), seg=30, lump=.0004, dents=0)); D.append(studs([((.0945 * math.cos(a), .0945 * math.sin(a), .133), (math.cos(a), math.sin(a), 0)) for a in [i * 2 * PI / 16 + .1 for i in range(16)]], .0046, clay('#F0DDB4', .5), seg=7))
    D.append(spun([(.0345, .2290), (.0370, .2330), (.0300, .2370), (.0140, .2400), (.0100, .2400)], bd, seg=18, lump=.0003, dents=0)); D.append(line([(-.016, 0, .236), (-.017, 0, .254), (0, 0, .268), (.017, 0, .254), (.016, 0, .236)], .0064, clay('#C4492E', .5), seg=8, per=3, cap=True))
    # p2 the window
    wz = .172; wy = -.083; n = V((0, -1, .22)).normalized(); c = V((0, wy, wz)); W = [coin(c - n * .004, n, .028, clay('#2C3A44'), seg=16), spun([(.0225, -.008), (.0330, -.006), (.0360, .003), (.0320, .0095), (.0240, .0080), (.0225, .0010)], clay('#F0DDB4', .5), loc=c, rot=aim(n), seg=22, lump=.0004, dents=0), coin(c + n * .001, n, .0240, glow('#FFD991', 1.6), seg=18)]
    dg = spun([(.0235, .0030), (.0200, .0085), (.0110, .0120), (0, .0130)], glass('#CDECE8'), loc=c, rot=aim(n), seg=18, lump=0, dents=0); W.append(dg); M3 = V((0, 0, 1)).rotation_difference(n).to_matrix()
    W.append(studs([(c + M3 @ V((.0310 * math.cos(a), .0310 * math.sin(a), .0085)), n) for a in [i * PI / 4 + .2 for i in range(8)]], .0040, clay(BRASS, .75), seg=7)); 
    for a in (PI / 4, -PI / 4): d = M3 @ V((math.cos(a), math.sin(a), 0)); W.append(line([c - d * .0245 + n * .0100, c + n * .0150, c + d * .0245 + n * .0100], .0030, clay(BRASS, .75), seg=6, per=2))
    # p3 the air hose, its brass union, and the valve wheel that opens it
    a0 = -.45; hx = V((.066 * math.cos(a0), .066 * math.sin(a0), .206)); hz = [hx, hx + V((.022, -.010, .020)), hx + V((.050, -.018, .006)), V((.128, -.030, .150)), V((.130, -.026, .080)), V((.122, -.040, .024)), V((.096, -.092, .0105)), V((.040, -.122, .0095)), V((-.014, -.124, .0095)), V((-.036, -.112, .012))]
    Q = [line(hz, [.0098] * len(hz), clay('#C4492E', .35), seg=8, per=2)]; 
    for i, (p, q_) in enumerate(zip(hz[1:-1], hz[2:])): d = (V(q_) - V(hz[i])).normalized(); Q.append(loop(p, .0098, .0030, clay('#E3B34A', .5), rot=aim(d), n=10, sides=4))
    Q.append(spun([(.0095, -.004), (.0150, -.002), (.0150, .006), (.0110, .012), (.0095, .012)], clay(BRASS, .75), loc=hx, rot=aim(hx.normalized() + V((.2, 0, .5))), seg=12, lump=0, dents=0)); Q.append(spun([(.0085, -.004), (.0145, -.002), (.0145, .008), (.0100, .010), (.006, .006)], clay(BRASS, .75), loc=hz[-1], rot=aim(V((-.9, .5, .1))), seg=12, lump=0, dents=0))
    vp = V((.1395, -.032, .118)); Q.append(line([V((.130, -.029, .118)), vp], .0060, clay(BRASS, .75), seg=8, per=1)); vd = V((1, -.35, .1)).normalized(); MV = V((0, 0, 1)).rotation_difference(vd).to_matrix(); vc = vp + vd * .006; X = [loop(vc, .0170, .0036, clay('#3E7E78', .5), rot=aim(vd), n=16, sides=6), knob(vc, (.0050, .0050, .0050), clay(BRASS, .75), seg=8, rows=4)]
    for a in range(3): d = MV @ V((math.cos(a * PI / 3), math.sin(a * PI / 3), 0)); X.append(line([vc - d * .016, vc + d * .016], .0026, clay('#3E7E78', .5), seg=6, per=1))
    # p4 the weights, each on its own strap
    N = []
    for i, a in enumerate((-2.55, -3.25, -4.0, -4.75, -5.45, -6.15 + .30)):
        d = V((math.cos(a), math.sin(a), 0)); p = d * .0985; h = clay(['#3E6E8C', '#4B7F9D'][i % 2], .45); z = .058 + .004 * (i % 2)
        N.append(block(nm('wt'), p + V((0, 0, z - .026)), (.030, .017, .042), h, tx=.62, ty=.75, rot=a + PI / 2, round_=.35, cuts=3)); N[-1]['w'] = 3; N.append(loop(p + V((0, 0, z + .021)), (.0070, .0070), .0030, clay(BRASS, .7), rot=(PI / 2, 0, a + PI / 2), n=10, sides=5)); N.append(line([p + V((0, 0, z + .024)), p * 1.015 + V((0, 0, .112)), d * .0960 + V((0, 0, .1345))], .0036, clay('#D8B87E'), seg=6, per=2, cap=True)); N.append(slab(p + d * .0075 + V((0, 0, z - .014)), (.016, .004, .008), clay('#F0DDB4', .3), rot=a + PI / 2, bevel=.0015))
    N.append(loop((0, 0, .1430), .0915, .0040, clay('#D8B87E'), n=26, sides=5))
    # p5 the seat, striped like a deckchair, seen through the door
    S = [slab((0, .010, .044), (.112, .052, .010), clay('#D39A58', .2), nx=3, bevel=.003, under=True)]
    for i in range(5): S.append(knob((-.042 + i * .021, .008, .0580), (.0122, .0265, .0090), clay(['#C4492E', '#F4E6C8'][i % 2]), seg=9, rows=5))
    for x in (-.044, .044): S.append(line([(x, -.008, .010), (x * .96, .000, .044)], [.0062, .0070], clay('#A86A38', .2), seg=7, per=1, cap=True)); S.append(line([(x, .028, .010), (x * .96, .022, .044)], [.0062, .0070], clay('#A86A38', .2), seg=7, per=1, cap=True))
    S.append(slab((0, -.020, .012), (.112, .074, .006), clay('#C99355', .15), nx=3, ny=2, bevel=.002)); S.append(slab((0, .040, .066), (.088, .015, .040), clay('#3E7E78'), nx=3, ny=1, bevel=.006, lump=.0008)); S.append(studs([((x, .0320, .086), (0, -1, 0)) for x in (-.024, 0, .024)], .0044, clay(BRASS, .7))); S += [line([(x, .036, .046), (x, .0400, .074)], .0050, clay('#A86A38', .2), seg=6, per=1) for x in (-.034, .034)]
    crook(o + D + W + Q + X + N + S, .0011, 9, 5)
    return machine('divingBell', {'body': (None, o), 'p1': ((0, 0, .110), D), 'p2': (tuple(c), W), 'p3+mov': (tuple(hx), Q), 'p4': ((0, 0, .080), N), 'p5': ((0, .010, .044), S), 'mov': (tuple(vc), X)}, 5400)


# ================================================================ 6. the harmonium
def harmonium():
    r = random.Random('harmonium'); o = []; W, D0, D1 = .100, -.045, .050
    # wreck: a warped back, one good side, one that has given up
    for i in range(6):
        x = -W + .017 + i * .0332; h = [.150, .128, .156, .090, .060, .118][i]; o += snapped((x, D1 - .004, .010), (x + r.uniform(-.003, .003), D1 - .003, h), .0318, .008, drift(r), r, up=(0, 1, 0), cuts=3)
    o.append(box((-W + .006, .002, .008), (.013, .090, .108), drift(r), dents=6, cuts=5, rot=(0, .03, 0))); o += snapped((W - .006, .030, .008), (W + .006, .026, .082), .030, .012, drift(r), r, up=(1, 0, 0), cuts=3)
    o.append(slab((0, .002, .004), (.204, .100, .012), drift(r), nx=4, bevel=.003)); o.append(beam((-W + .010, -.034, .060), (W - .020, -.030, .046), .014, .013, drift(r), cuts=3)); o.append(beam((-W + .010, .030, .092), (W - .040, .030, .078), .016, .010, drift(r), cuts=3))
    for i, x in enumerate((-.074, -.060, -.034, .006)): o.append(slab((x, -.028 + .004 * (i % 2), .070 - .012 * (x + .07) / .1), (.0105, .034, .006), clay('#CFC3A6'), rot=(r.uniform(-.2, .1), r.uniform(-.15, .15), r.uniform(-.25, .25)), bevel=.0018))          # its last four teeth
    for a, b in ((-.046, .5), (.020, -.4)): o.append(line([(a, .030, .018), (a + .012 * b, .020, .040), (a + .040 * b, .012, .046), (a + .046 * b, .010, .034)], .0022, rusty(r), seg=5, per=2, cap=True))
    o.append(sand_heap((.040, -.006, .014), .050, .036, .018, r)); o += weeds([(-W - .002, -.030, .112), (-W - .002, .010, .112), (W - .020, D1 - .012, .085), (-.030, -.040, .056)], r, .050, .0046); o.append(barnacles([((-W - .003, y, z), (-1, 0, .1)) for y, z in ((-.030, .040), (-.018, .034), (-.026, .054), (.020, .050), (.028, .060))] + [((x, D1 + .002, z), (0, 1, 0)) for x, z in ((-.06, .05), (0, .07))], .0052, 11))
    # p1 the case: red cheeks, a teal chest, a music desk and two scrolls
    red, tl, cr, gd = clay('#B8472C', .4), clay('#3A7D77', .35), clay('#F1DFB9', .25), clay(BRASS, .7); C = []
    for s in (-1, 1):
        def cheek(u, v, s=s): y = -.062 + .122 * u; top = .122 + .044 * (1 / (1 + math.exp(-(u - .45) * 14))); return (s * (W + .012), y, .004 + (top - .004) * v)
        q = lean(skin(cheek, 8, 3, red, thick=.0140 * s, fin=dict(lump=.0008))); C.append(q); C.append(line([V(cheek(u / 6, 1)) + V((-s * .006, 0, .002)) for u in range(7)], .0070, gd, seg=6, per=1, cap=True)); C.append(knob((s * (W + .006), -.064, .124), (.0110, .0085, .0110), gd, seg=10, rows=5)); C.append(star((s * (W + .0135), .010, .070), (s, 0, 0), .0170, .0050, 5, gd, spin=PI / 2)); C.append(box((s * (W + .006), -.004, -.001), (.026, .134, .012), clay('#8E3722', .3), cuts=2))
    C.append(slab((0, .018, .164), (.214, .070, .010), red, nx=4, bevel=.004, under=True)); C.append(slab((0, .0385, .100), (.204, .005, .066), clay('#4E9A92', .35), nx=2, bevel=.002)); C.append(slab((0, -.026, .115), (.212, .006, .010), gd, nx=2, bevel=.002)); 
    C.append(slab((0, -.0195, .117), (.208, .044, .010), tl, rot=(PI / 2 - .12, 0, 0), nx=4, bevel=.003)); C.append(slab((0, .058, .010), (.210, .008, .156), tl, nx=2, ny=1, bevel=.002)); C.append(slab((0, -.0335, .1285), (.120, .024, .004), gd, rot=(PI / 2 - .28, 0, 0), nx=3, bevel=.002)); C.append(slab((0, -.0385, .1145), (.124, .012, .005), gd, bevel=.002, nx=3))
    pg = clay('#F6EBCF'); C.append(slab((-.0205, -.0368, .1400), (.038, .034, .0024), pg, rot=(PI / 2 - .28, 0, .05), bevel=.001)); C.append(slab((.0200, -.0368, .1400), (.038, .034, .0024), pg, rot=(PI / 2 - .28, 0, -.05), bevel=.001))
    for i, (x, z) in enumerate(((-.032, .142), (-.022, .147), (-.012, .139), (.009, .145), (.019, .138), (.030, .148))): C.append(knob((x, -.0398 + (z - .1400) * .287, z), (.0032, .0016, .0026), clay('#3A3234'), seg=6, rows=3))
    C.append(slab((0, -.050, .044), (.200, .008, .040), tl, rot=0, nx=4, bevel=.003)); 
    for s in (-1, 1): C.append(slab((s * .080, -.046, .004), (.044, .010, .052), tl, bevel=.003))
    # p2 the keys
    Y = -.052; Kp = [slab((0, Y + .004, .084), (.196, .044, .012), clay('#5A2F22', .4), nx=4, bevel=.003), slab((0, Y - .0215, .083), (.198, .006, .0135), clay('#C4492E', .5), nx=4, bevel=.002)]; n = 14; w = .186 / n
    for i in range(n):
        x = -.093 + w * (i + .5); Kp.append(slab((x, Y - .0005 + r.uniform(-.0008, .0008), .0955 + r.uniform(-.0008, .0006)), (w - .0014, .037, .0068), clay(['#FBF3DF', '#F4E8CD'][i % 2], .55), bevel=.0018))
        if i % 7 not in (2, 6) and i < n - 1: Kp.append(slab((x + w / 2, Y + .0075, .1010), (.0072, .021, .0082), clay('#2E2A2E', .6), bevel=.0018))
    for s in (-1, 1): Kp.append(slab((s * .0965, Y, .092), (.007, .043, .014), clay('#5A2F22', .4), bevel=.002))
    # p3 the bellows, in red leather folds, and the pedal that feeds them
    P = []; m = 6; zf = lambda i: .016 + i * .0098
    for i in range(m):
        w0 = .054; P.append(spun_rect((0, -.034, zf(i)), (.106, .052), .0098, clay('#C65B3C' if i % 2 else '#B24A30', .2))); 
        if i: P.append(spun_rect((0, -.034, zf(i) - .0012), (.0935, .0395), .0024, clay('#EFD9AE')))
    P.append(slab((0, -.034, zf(m) - .001), (.112, .056, .007), clay('#A86A38', .3), nx=2, bevel=.0025)); P.append(slab((0, -.034, .008), (.112, .056, .009), clay('#A86A38', .3), nx=2, bevel=.0025)); P.append(knob((0, -.0625, zf(m) + .002), .0052, gd, seg=8, rows=4))
    pv = V((0, -.062, .012)); PD = [slab((0, -.084, .006), (.052, .046, .007), clay(BRASS, .7), rot=(-.24, 0, 0), nx=2, bevel=.003, under=True)] + [slab((0, -.073 - i * .011, .0135 - (i) * .0026), (.040, .0050, .0026), clay('#7A4E20', .4), rot=(-.24, 0, 0), bevel=.001) for i in range(3)] + [line([(-.028, -.063, .012), (.028, -.063, .012)], .0042, clay('#55606A', .5), seg=7, per=1, cap=True)]
    # p4 the reeds, singing through a rank of brass pipes
    G = [slab((0, .026, .174), (.180, .034, .010), clay('#8E3722', .4), nx=3, bevel=.003)]
    for i in range(9):
        t = (i - 4) / 4; h = .094 - .058 * abs(t) ** 1.3 + (.003 if i % 2 else 0); x = t * .076; q = .0086; z = .183; G.append(spun([(q * .45, z), (q, z + .014), (q, z + h * .6), (q, z + h), (q * .70, z + h + .0005), (q * .62, z + h - .006)], clay(['#E5AE42', '#EDBE5C'][i % 2], .75), loc=(x, .026, 0), seg=10, lump=.0002, dents=0)); G.append(slab((x, .026 - q - .0002, z + .022), (.0070, .0060, .0034), clay('#5A3518', .3), rot=(PI / 2, 0, 0), bevel=.001)); G.append(knob((x, .026 - q * .92, z + .0185), (.0056, .0026, .0026), clay('#C98A2C', .7), seg=6, rows=3))
    G.append(beam((-.082, .015, .206), (.082, .015, .206), .005, .009, clay('#C4492E', .5), up=(0, 1, 0), roll=PI / 2, cuts=4))
    # p5 the stool, with tassels
    sx, sy = .068, -.150; T = [spun([(.020, .048), (.0330, .050), (.0370, .058), (.0330, .067), (.0180, .071), (0, .0705)], clay('#3E7E78'), loc=(sx, sy, 0), seg=18, dents=5, dent=.0014), knob((sx, sy, .0705), (.0060, .0060, .0030), gd, seg=8, rows=3), spun([(.0325, .0450), (.0350, .0470), (.0345, .0530), (.0300, .0550)], clay('#C4492E', .4), loc=(sx, sy, 0), seg=18, lump=.0003, dents=0), spun([(.0070, .012), (.0100, .020), (.0065, .030), (.0090, .046)], gd, loc=(sx, sy, 0), seg=10, lump=0, dents=0)]
    for i in range(9): a = 2 * PI * i / 9; p = V((sx + .0345 * math.cos(a), sy + .0345 * math.sin(a), .046)); T.append(line([p, p + V((0, 0, -.012))], [.0024, .0036], clay('#F1DFB9'), seg=5, per=1, cap=True))
    for i in range(3): a = 2 * PI * i / 3 - .5; T.append(line([(sx, sy, .018), (sx + .018 * math.cos(a), sy + .018 * math.sin(a), .015), (sx + .032 * math.cos(a), sy + .032 * math.sin(a), .004)], [.0068, .0058, .0066], clay('#A86A38', .3), seg=7, per=2, cap=True))
    crook(o + C + Kp + P + PD + G + T, .0011, 9, 6)
    return machine('harmonium', {'body': (None, o), 'p1': ((0, 0, .084), C), 'p2': ((0, Y, .090), Kp), 'p3+mov': ((0, -.034, .014), P), 'p4': ((0, .026, .176), G), 'p5': ((sx, sy, .036), T), 'mov': (tuple(pv), PD)}, 5600)


# ================================================================ 7. the cafe stove
def cafeStove():
    r = random.Random('cafeStove'); o = []; W, D, Z0, Z1 = .082, .052, .024, .124; F = -D
    # wreck: a rusted box with its mouth open, one leg gone and stones in its place
    rs = lambda: clay(tint(r.choice(['#7F4F3A', '#6E4638', '#91604A']), r, .1), .1)
    o.append(slab((0, 0, Z0), (2 * W, 2 * D, .008), rs(), nx=3, bevel=.003, under=True)); o.append(slab((0, D - .004, Z0), (2 * W, .008, Z1 - Z0), rs(), nx=3, bevel=.003))
    for s in (-1, 1): o.append(slab((s * (W - .004), 0, Z0), (.008, 2 * D, Z1 - Z0 - .002 * (s > 0)), rs(), ny=3, bevel=.003))
    o.append(slab((.047, F + .004, Z0), (.070, .008, Z1 - Z0), rs(), bevel=.003, nx=2)); o.append(slab((-.040, F + .004, Z1 - .022), (.094, .008, .022), rs(), bevel=.003, nx=2)); o.append(slab((-.076, F + .004, Z0), (.012, .008, .080), rs(), bevel=.002)); o.append(slab((-.034, F + .004, Z0), (.090, .008, .016), rs(), bevel=.003, nx=2))
    o.append(slab((0, D - .012, Z0 + .008), (2 * W - .016, .003, Z1 - Z0 - .012), clay('#2E211D'), bevel=.001)); o.append(slab((-.034, -.004, Z0 + .008), (.086, .080, .003), clay('#3A2A24'), bevel=.001))
    top = slab((0, 0, Z1 - .004), (2 * W, 2 * D, .006), rs(), nx=3, ny=2, bevel=.002); o.append(top); o.append(coin((-.036, -.004, Z1 + .0024), (0, 0, 1), .025, clay('#241A18'), seg=14)); o.append(loop((-.036, -.004, Z1 + .0022), .0260, .0030, rs(), n=14, sides=4)); o.append(spun([(.0215, Z1), (.0230, Z1 + .010), (.0200, Z1 + .017), (.0185, Z1 + .008)], rs(), loc=(.046, .022, 0), seg=12, dents=6, dent=.0030))
    for x, y in ((-W + .012, F + .012), (-W + .012, D - .012), (W - .012, D - .012)): o.append(spun([(.0060, 0), (.0080, .004), (.0060, .012), (.0100, .025)], rs(), loc=(x, y, 0), seg=9))
    for z, q in ((.0065, .015), (.0180, .012)): o.append(knob((W - .014 + .002 * (z > .01), F + .014, z), (q, q * .9, .0072), clay(['#8C8A86', '#A09A8E'][z > .01]), seg=9, rows=4, lump=.1))
    for i in range(3): o.append(line([(-.066 + i * .006, F + .002, Z0 + .070 - i * .010), (-.070 + i * .004, F - .004, Z0 + .064 - i * .010), (-.069 + i * .004, F - .003, Z0 + .058 - i * .010)], [.0032, .0030, .0008], clay('#A5603F'), seg=5, per=1, cap=True))
    o.append(sand_heap((-.034, -.012, Z0 + .010), .036, .028, .016, r)); o += weeds([(-.074, F - .001, Z1), (.010, F - .001, Z1 - .001), (W + .001, .004, Z1), (.066, F - .001, .100)], r, .045, .0044); o.append(barnacles([((W + .001, y, z), (1, 0, 0)) for y, z in ((-.03, .05), (-.022, .062), (-.034, .070), (.01, .044))] + [((x, F, z), (0, -1, 0)) for x, z in ((.034, .050), (.044, .060), (.032, .066), (.060, .044))], .0050, 13))
    # p1 the front: enamel panel, a big oven door with a barred window, and a warming door
    tl, tl2, cr, br = clay('#3F8D86', .65), clay('#357A74', .65), clay('#F3E6C8', .6), clay(BRASS, .75); Fy = F - .004; A = []
    fr = [(-.081, .028), (-.081, .119), (.081, .119), (.081, .028), (-.081, .028)]
    for (x0, z0), (x1, z1) in zip(fr, fr[1:]): A.append(beam((x0, Fy, z0), (x1, Fy, z1), .011, .013, cr, up=(0, 1, 0), roll=PI / 2, cuts=2))
    A.append(beam((.020, Fy, .030), (.020, Fy, .117), .011, .012, cr, up=(0, 1, 0), roll=PI / 2, cuts=2)); dy = F - .009
    for x0, x1, z0, z1 in ((-.072, -.058, .034, .112), (-.008, .012, .034, .112), (-.060, -.006, .034, .056), (-.060, -.006, .094, .112)): A.append(slab(((x0 + x1) / 2, dy + .006, z0), (x1 - x0, .010, z1 - z0), tl, bevel=.003))
    A.append(line([(-.059, dy - .001, .055), (-.059, dy - .001, .095), (-.007, dy - .001, .095), (-.007, dy - .001, .055), (-.059, dy - .001, .055)], .0036, br, seg=6, per=1, cap=True))
    for x in (-.046, -.033, -.020): A.append(line([(x, dy - .001, .056), (x, dy - .001, .094)], .0026, br, seg=6, per=1))
    A.append(slab((.048, dy + .006, .034), (.048, .010, .052), tl2, bevel=.003)); A.append(slab((.048, dy + .006, .091), (.048, .010, .021), tl, bevel=.003)); A.append(line([(.034, dy, .083), (.034, dy - .010, .083), (.062, dy - .010, .083), (.062, dy, .083)], .0032, br, seg=7, per=2, cap=True)); A.append(line([(.000, dy, .062), (.000, dy - .011, .064), (.000, dy - .011, .086), (.000, dy, .088)], .0036, br, seg=7, per=2, cap=True))
    A.append(star((.048, dy + .001, .0595), (0, -1, 0), .0125, .0042, 5, br, spin=PI / 2)); 
    for z in (.044, .104): A.append(slab((-.0755, dy - .001, z - .004), (.012, .008, .009), br, bevel=.002))
    A.append(knob((.048, dy - .001, .1015), .0046, br, seg=8, rows=4))
    for s in (-1, 1): A.append(slab((s * (W + .0035), .001, .028), (.007, 2 * D + .004, .0955), tl2, ny=2, bevel=.003)); A.append(slab((s * (W - .001), .000, 0), (.010, 2 * D - .006, .030), clay('#2A4F55', .4), bevel=.003)); A.append(knob((s * (W - .004), Fy - .001, .011), (.0125, .0125, .0115), br, seg=9, rows=5)); A.append(slab((s * (W + .0065), 0, .052), (.004, .060, .040), cr, bevel=.0018))
    A.append(slab((0, F + .004, 0), (2 * W, .010, .030), clay('#2A4F55', .4), nx=2, bevel=.003))
    # p2 the flue: painted iron, brass collars, and a cowl that spins
    px, py = .046, .022; ir = clay('#46525C', .5); P = [line([(px, py, Z1), (px, py, .168), (px + .001, py, .206)], [.0150, .0142, .0142], ir, seg=12, per=2)]
    P += [spun([(.0150, z - .005), (.0205, z - .0035), (.0205, z + .0035), (.0150, z + .005)], br, loc=(px, py, 0), seg=14, lump=.0002, dents=0) for z in (.172,)]; P.append(spun([(.0262, Z1 + .001), (.0270, Z1 + .005), (.0262, Z1 + .0185), (.0225, Z1 + .0225), (.0140, Z1 + .0235)], br, loc=(px, py, 0), seg=16, lump=.0002, dents=0)); P.append(spun([(.0140, .200), (.0190, .202), (.0190, .208), (.0110, .211)], br, loc=(px, py, 0), seg=14, lump=.0002, dents=0)); P.append(line([(px, py, .208), (px, py, .220)], .0040, ir, seg=6, per=1))
    M = [spun([(.0100, .2125), (.0215, .2140), (.0225, .2170), (.0190, .2190), (.0190, .2290), (.0230, .2310), (.0130, .2410), (.0050, .2440), (0, .2445)], clay('#C4492E', .55), loc=(px, py, 0), seg=16, lump=.0002, dents=0), knob((px, py, .2475), (.0050, .0050, .0056), br, seg=8, rows=4)]
    for i in range(6): a = i * PI / 3; M.append(slab((px + .0192 * math.cos(a), py + .0192 * math.sin(a), .2185), (.0030, .0120, .0110), clay('#F3E6C8', .4), rot=a + .5, bevel=.001))
    # p3 the hob: cream enamel, hot rings, a towel rail and a rack for cups
    H = [slab((0, -.004, Z1 + .0015), (2 * W + .020, 2 * D + .018, .0085), cr, nx=4, ny=2, bevel=.003, under=True)]; tz = Z1 + .0100
    H += [spun([(.0265, tz - .002), (.0275, tz + .0012), (.0215, tz + .0022), (.0205, tz + .0006), (.0125, tz + .0006), (.0115, tz + .0020), (0, tz + .0016)], ir, loc=(-.036, -.006, 0), seg=18, lump=.0002, dents=0), spun([(.0165, tz - .002), (.0172, tz + .0014), (.0090, tz + .0020), (0, tz + .0012)], ir, loc=(.022, -.030, 0), seg=14, lump=.0002, dents=0), collar(.0255, .0305, .005, ir, loc=(px, py, tz + .0005), seg=18)]
    ry = F - .024; H.append(line([(-.086, ry, Z1 + .004), (0, ry - .001, Z1 + .003), (.086, ry, Z1 + .004)], .0042, br, seg=7, per=2, cap=True)); 
    for x in (-.074, .074): H.append(line([(x, F - .008, Z1 + .005), (x, ry, Z1 + .004)], .0038, br, seg=6, per=1))
    def towel(u, v): a = (v - .5) * 2; return (.020 + u * .036 + .002 * math.sin(v * 5), ry - .0052 * math.cos(min(1, abs(a) * 3) * PI / 2) * (1 if a < 0 else 1) - (.0052 if a < 0 else -.0052) * min(1, abs(a) * 3) + .0014 * math.sin(u * 9), Z1 + .0090 - max(0, abs(a) - .15) * (.050 if a < 0 else .034))
    q = lean(skin(towel, 5, 10, clay('#F6EBD0'), thick=.0030, mats=[clay('#F6EBD0'), clay('#C4492E')], pick=lambda u, v: 1 if .12 < v < .20 else 0, fin=dict(lump=.0004))); H.append(q)
    H.append(slab((-.034, .050, tz - .002), (.100, .006, .050), tl, nx=2, bevel=.002)); H.append(slab((-.034, .036, tz + .040), (.108, .034, .0055), cr, nx=2, bevel=.002, under=True))
    for i, (x, h) in enumerate(((-.070, '#C4492E'), (-.050, '#E3B34A'), (-.030, '#3E6E8C'))): H.append(spun([(.0050, 0), (.0074, .004), (.0078, .0125), (.0064, .0120), (0, .0060)], clay(h, .7), loc=(x, .034, tz + .0452), seg=10, lump=.0002, dents=0)); H.append(loop((x + .0088, .034, tz + .0520), .0034, .0012, clay(h, .7), rot=(PI / 2, 0, 0), n=8, sides=4))
    # p4 the kettle
    kx, ky, kz = -.036, -.006, tz + .0022; cu = clay('#D9743C', .8); K_ = [spun([(.0190, 0), (.0290, .0030), (.0320, .0130), (.0275, .0260), (.0165, .0345), (.0120, .0365)], cu, loc=(kx, ky, kz), seg=22, lump=.0003, dents=3, dent=.0008), spun([(.0140, .0350), (.0140, .0385), (.0070, .0420), (0, .0425)], br, loc=(kx, ky, kz), seg=14, lump=.0002, dents=0), knob((kx, ky, kz + .0455), .0048, clay('#5A2F22', .5), seg=8, rows=4)]
    K_.append(line([(kx - .026, ky - .004, kz + .012), (kx - .040, ky - .007, kz + .020), (kx - .046, ky - .008, kz + .034), (kx - .052, ky - .009, kz + .038)], [.0085, .0062, .0044, .0050], cu, seg=8, per=2, cap=True)); K_.append(line([(kx - .021, ky, kz + .030), (kx - .018, ky, kz + .054), (kx, ky, kz + .062), (kx + .018, ky, kz + .054), (kx + .021, ky, kz + .030)], .0034, br, seg=7, per=2)); K_.append(line([(kx - .013, ky, kz + .0600), (kx, ky, kz + .0625), (kx + .013, ky, kz + .0600)], .0056, clay('#5A2F22', .5), seg=8, per=1, cap=True))
    # p5 the fire, in its basket
    fx, fy, fz = -.033, -.020, Z0 + .012; B = [line([(fx - .026, fy - .012, fz + .004), (fx + .026, fy - .012, fz + .004)], .0026, ir, seg=6, per=1, cap=True), line([(fx - .026, fy + .014, fz + .004), (fx + .026, fy + .014, fz + .004)], .0026, ir, seg=6, per=1, cap=True)]
    for i in range(5): x = fx - .022 + i * .011; B.append(line([(x, fy + .015, fz + .005), (x, fy - .012, fz + .004), (x, fy - .015, fz + .013)], .0022, ir, seg=5, per=1, cap=True))
    for i, (x, y, z, a, h) in enumerate(((-.004, .002, .0095, .15, '#7A4A2A'), (.004, -.004, .0150, -.3, '#8A5A36'), (-.002, .006, .0165, .5, '#6A3E24'))): d = V((math.cos(a), math.sin(a), 0)) * .021; c = V((fx + x, fy + y, fz + z)); B.append(line([c - d, c + d], .0056, clay(h), seg=7, per=1, cap=True))
    B += [candle((fx + x, fy + y, fz + .010), h, w, t, 2.3, i, 9) for i, (x, y, h, w, t) in enumerate(((-.0145, .002, .044, .0105, .12), (.001, .003, .060, .0135, -.08), (.0150, .001, .042, .0100, .14), (-.007, -.007, .030, .0072, -.2), (.008, -.007, .026, .0066, .2)))] + [knob((fx + x, fy - .006, fz + .008), (.0070, .0060, .0046), glow('#FF5A1E', 1.8), seg=6, rows=3, lump=.15) for x in (-.017, -.005, .007, .018)]
    crook(o + A + P + M + H + K_ + B, .0010, 9, 7)
    return machine('cafeStove', {'body': (None, o), 'p1': ((-.075, Fy, .073), A), 'p2+mov': ((px, py, Z1), P), 'p3': ((0, 0, Z1), H), 'p4': ((kx, ky, kz), K_), 'p5': ((fx, fy, fz), B), 'mov': ((px, py, .2125), M)}, 5400)


# ================================================================ 8. the printing press
def printPress():
    r = random.Random('printPress'); o = []; X = .066
    # wreck: the great sledge feet, two stumps, and a table that lost its middle
    for s in (-1, 1): o.append(box((s * X, .004, 0), (.034, .150, .022), drift(r), ty=.90, dents=8, dent=.003, cuts=6)); o += snapped((s * X, .010, .020), (s * X + s * .003, .012, .066 if s > 0 else .098), .026, .024, drift(r), r, cuts=3, n=4)
    o.append(beam((-X, .040, .030), (X, .044, .030), .020, .020, drift(r), cuts=4)); o += snapped((-X, -.016, .046), (.018, -.015, .044), .020, .012, drift(r), r, cuts=3); o += snapped((-X + .010, .020, .062), (.006, .024, .056), .050, .008, drift(r), r, cuts=3, n=5, spike=.18)
    for s in (-1, 1): o.append(studs([((s * X + s * .018, y, .012), (s, 0, 0)) for y in (-.045, .010, .055)], .0052, clay(RUSTY)))
    o.append(line([(.020, -.052, .006), (.036, -.044, .010), (.050, -.050, .007), (.043, -.062, .006), (.028, -.066, .006)], .0044, rusty(r), seg=6, per=2, cap=True)); o.append(cog((-.030, -.056, .004), (.2, -.1, 1), .0190, .0070, 9, clay('#8A5438')))
    o.append(sand_heap((.018, -.030, 0), .058, .040, .013, r)); o += weeds([(-X - .008, .002, .098), (-X + .008, .001, .092), (X - .006, .001, .064), (-.020, -.025, .042), (.000, .034, .040)], r, .040, .0044); o.append(barnacles([((s * X + s * .017, y, z), (s, 0, .2)) for s, y, z in ((-1, -.060, .012), (-1, -.05, .018), (-1, -.03, .010), (1, -.02, .016), (1, .03, .012), (1, .035, .019))] + [((X - .002, -.074, .010), (0, -1, .2)), ((-X + .006, -.074, .012), (0, -1, .2))], .0054, 15))
    # p1 the frame: tall teal cheeks, a carved crown with a shell on top
    tl, tl2, br, red = clay('#2F6F78', .5), clay('#3B8590', .5), clay(BRASS, .75), clay('#B8472C', .45); G = []
    for s in (-1, 1):
        G.append(spun_box(s * X, .010, .018, .206, .017, .0155, tl)); G.append(slab((s * X, -.0070, .060), (.014, .004, .110), tl2, bevel=.0015)); G.append(spun_box(s * X, .010, .022, .040, .0215, .0200, br)); G.append(spun_box(s * X, .010, .192, .206, .0205, .0190, br)); G.append(line([(s * (X - .015), .004, .176), (s * (X - .026), .004, .186), (s * (X - .042), .004, .198)], [.0066, .0060, .0040], br, seg=7, per=2, cap=True))
        G.append(studs([((s * X, -.0110, z), (0, -1, 0)) for z in (.072, .115, .158)], .0044, br, seg=7)); G.append(slab((s * X, .006, .0), (.044, .162, .0265), tl, ny=3, bevel=.005)); G.append(knob((s * X, -.0775, .0160), (.0170, .0075, .0110), br, seg=9, rows=4))
    G.append(slab((0, .010, .204), (.176, .044, .020), tl, nx=4, bevel=.005, under=True)); G.append(slab((0, .010, .2235), (.188, .052, .0070), br, nx=4, bevel=.0025, under=True))
    G.append(lean(skin(lambda u, v: ((u - .5) * .150, -.004, .230 + v * .030 * math.sin(PI * u) ** .7), 10, 2, red, thick=.0220, fin=dict(lump=.0005)))); 
    for i in range(7): a = PI * (.10 + .80 * i / 6); G.append(line([(0, -.0085, .2335), (.017 * math.cos(a), -.0110, .2335 + .017 * math.sin(a)), (.027 * math.cos(a), -.0090, .2335 + .024 * math.sin(a))], [.0020, .0042, .0046], clay(['#F3E3BE', '#EBC878'][i % 2], .5), seg=6, per=1, cap=True))
    for s in (-1, 1): G.append(spun([(.0060, .230), (.0090, .233), (.0050, .239), (.0092, .246), (.0050, .254), (0, .256)], br, loc=(s * .078, .010, 0), seg=10, lump=.0002, dents=0))
    # p2 the screw and platen, with a long bar to swing on
    N = [slab((0, .010, .186), (.052, .034, .018), br, bevel=.004, under=True), slab((0, .010, .0960), (.092, .064, .0125), clay('#46525C', .55), nx=2, ny=2, bevel=.004, under=True), slab((0, .010, .1085), (.050, .036, .0085), red, bevel=.003)]
    for s in (-1, 1): N.append(line([(s * .036, .010, .106), (s * .036, .010, .150), (s * .022, .010, .158)], .0038, br, seg=6, per=2, cap=True))
    N.append(slab((0, .010, .1500), (.060, .022, .0080), red, bevel=.003, under=True)); th = []
    for i in range(6): z = .159 + i * .0075; th += [(.0098, z), (.0134, z + .0036)]
    M = [spun([(.0125, .1160), (.0135, .1220), (.0095, .1270), (.0095, .1450)], br, loc=(0, .010, 0), seg=12, lump=0, dents=0), spun(th, clay('#D8A23A', .75), loc=(0, .010, 0), seg=12, lump=0, dents=0), spun([(.0100, .1270), (.0170, .1290), (.0170, .1390), (.0100, .1410)], clay('#46525C', .55), loc=(0, .010, 0), seg=12, lump=0, dents=0)]
    bd = V((.80, -.60, .0)); c = V((0, .010, .134)); M.append(line([c - bd * .030, c + bd * .040, c + bd * .092], [.0046, .0056, .0050], clay('#46525C', .55), seg=8, per=2, cap=True)); M.append(line([c + bd * .088, c + bd * .112, c + bd * .128], [.0070, .0088, .0066], clay('#D39A58', .35), seg=8, per=2, cap=True)); M.append(knob(c - bd * .034, .0092, clay('#C4492E', .5), seg=9, rows=5))
    # p3 the bed on its rails, with a fresh sheet
    Bz = .072; Q = []
    for s in (-1, 1): Q.append(line([(s * .034, -.112, Bz - .010), (s * .034, .000, Bz - .010), (s * .034, .080, Bz - .010)], .0050, br, seg=7, per=1, cap=True)); Q.append(line([(s * .034, -.106, 0), (s * .034, -.104, Bz - .012)], [.0068, .0056], clay('#A86A38', .3), seg=7, per=1, cap=True))
    Q.append(line([(-.036, -.105, .026), (.036, -.105, .027)], .0048, clay('#A86A38', .3), seg=6, per=1)); Q.append(slab((0, -.026, Bz - .005), (.092, .150, .0120), clay('#D39A58', .3), nx=2, ny=4, bevel=.003, under=True)); Q.append(slab((0, -.050, Bz + .0070), (.074, .084, .0040), clay('#5B6570', .5), nx=2, ny=2, bevel=.0014)); Q.append(slab((.001, -.052, Bz + .0108), (.064, .072, .0016), clay('#F8EFD8'), nx=2, ny=2, rot=.02, bevel=.0006))
    zz = Bz + .0128; Q.append(knob((-.004, -.040, zz), (.0170, .0098, .0018), clay('#3E7E78', .3), seg=12, rows=3)); Q.append(slab((.0165, -.040, zz - .001), (.0125, .0150, .0018), clay('#3E7E78', .3), rot=PI / 4, bevel=.0006)); Q.append(knob((-.0130, -.0380, zz + .0016), (.0022, .0022, .0010), clay('#F8EFD8'), seg=6, rows=3))          # tonight's front page: a fish
    for y, w in ((-.060, .048), (-.067, .044), (-.074, .048), (-.081, .028)): Q.append(slab((-.025 + w / 2, y, zz - .0012), (w, .0024, .0012), clay('#4A4A52'), bevel=.0004))
    # p4 the ink roller, waiting on its plate
    rx, ry, rz = 0, -.107, Bz + .0230; R_ = [line([(-.034, ry, rz), (0, ry, rz + .0002), (.034, ry, rz)], [.0140, .0146, .0140], clay('#C4492E', .75), seg=12, per=1, cap=True)]
    for s in (-1, 1): R_.append(spun([(.0060, -.004), (.0125, -.002), (.0125, .003), (.0050, .005)], br, loc=(s * .0405, ry, rz), rot=(0, PI / 2, 0), seg=12, lump=0, dents=0)); R_.append(line([(s * .044, ry, rz), (s * .050, ry - .004, rz + .012), (s * .040, ry - .012, rz + .030), (s * .010, ry - .018, rz + .036)], .0038, br, seg=7, per=2, cap=True))
    R_.append(line([(-.022, ry - .019, rz + .0375), (0, ry - .020, rz + .0385), (.022, ry - .019, rz + .0375)], [.0070, .0082, .0070], clay('#D39A58', .35), seg=8, per=2, cap=True)); R_.append(line([(-.026, -.107, rz - .0195), (.026, -.107, rz - .0195)], .0060, clay('#A86A38', .3), seg=6, per=1, cap=True))
    # p5 a sloping tray of type: little blocks, every one a different shape on top
    tx, ty = .128, -.030; T = []; ti = .32; Rm = Euler((ti, 0, -.35)).to_matrix(); O_ = V((tx, ty, .060)); at = lambda x, y, z: O_ + Rm @ V((x, y, z)); e = (ti, 0, -.35)
    T.append(slab(at(0, 0, -.006), (.082, .070, .0070), clay('#A86A38', .3), rot=e, nx=2, bevel=.002, under=True))
    for x, y, w, h in ((0, -.034, .084, .006), (0, .034, .084, .006), (-.040, 0, .006, .070), (.040, 0, .006, .070), (-.0135, 0, .003, .066), (.0135, 0, .003, .066), (0, .0115, .078, .003), (0, -.0115, .078, .003)): T.append(slab(at(x, y, .000), (w, h, .0125 if max(w, h) > .0785 or w == .006 else .0095), clay('#D39A58' if min(w, h) > .004 else '#C08848', .3), rot=e, bevel=.0014))
    cols = ['#C4492E', '#E3B34A', '#3E7E78', '#F1DFB9', '#3E6E8C', '#E58F86', '#7E8F4A', '#9A86B0', '#F1DFB9']
    for i in range(9):
        for j in range(3): x = -.027 + .027 * (i % 3) + (j - 1) * .0070; y = -.023 + .023 * (i // 3) + r.uniform(-.004, .004); T.append(slab(at(x, y, .001), (.0058, .0058, .0095 + r.uniform(0, .0030)), clay(tint(cols[i], r, .08), .3), rot=(ti, 0, -.35 + r.uniform(-.2, .2)), bevel=.0014))
    for x, y in ((-.034, -.028), (.034, -.028), (-.034, .030), (.034, .030)): p = at(x, y, -.005); T.append(line([(p.x + x * .12, p.y + y * .1, 0), (p.x, p.y, p.z)], [.0060, .0052], clay('#7A4A2A', .3), seg=7, per=1, cap=True))
    T.append(line([tuple(at(-.034, -.028, -.005) * .5 + V((tx - .036, ty - .02, 0)) * .5), tuple(at(.034, .030, -.005) * .5 + V((tx + .036, ty + .02, 0)) * .5)], .0040, clay('#7A4A2A', .3), seg=6, per=1))
    crook(o + G + N + M + Q + R_ + T, .0010, 9, 8)
    return machine('printPress', {'body': (None, o), 'p1': ((0, .010, .020), G), 'p2+mov': ((0, .010, .150), N), 'p3': ((0, -.026, Bz), Q), 'p4': ((rx, ry, rz), R_), 'p5': (tuple(O_), T), 'mov': ((0, .010, .134), M)}, 6000)


def spun_box(x, y, z0, z1, hx, hy, mat):
    """an upright post with soft corners"""
    return slab((x, y, z0), (2 * hx, 2 * hy, z1 - z0), mat, bevel=.004)


# ================================================================ 9. the copper bath
def copperBath():
    r = random.Random('copperBath'); o = []; Z = .026
    AX, BY = .104, .056
    def tub(u, v, k=1.0, h=1.0):                                              # u round, v 0 bottom .. 1 rim; high at the left end
        a = 2 * PI * u; c, q = math.cos(a), math.sin(a); f = (.64 + .36 * v ** .7) * k; rise = .062 + .034 * max(0, -c) ** 2.0 + .006 * max(0, c) ** 2; return (AX * c * f * (1.04 if c < 0 else 1) - .010 * max(0, -c) * v, BY * q * f, Z + .010 + rise * v * h)
    # wreck: a split green shell on a tiled step, half its tiles gone
    o.append(slab((0, .004, 0), (.246, .140, .011), clay('#8E8678'), nx=4, ny=2, bevel=.004)); tc = ['#8FB0AE', '#B9C2B4', '#6F9696']
    for i in range(9):
        for j in range(5):
            if (i * 7 + j * 5) % 11 in (0, 4) or (i > 5 and j == 0): continue
            o.append(slab((-.106 + i * .0265, -.049 + j * .0265, .0100 + r.uniform(-.001, .0006)), (.0245, .0245, .0045), clay(tint(r.choice(tc), r, .08), .35), rot=(r.uniform(-.04, .04), r.uniform(-.04, .04), r.uniform(-.04, .04)), bevel=.0016))
    tear = lambda u: .50 + .30 * noise.noise(V((math.cos(2 * PI * u) * 1.6, math.sin(2 * PI * u) * 1.6, 8))) + .10 * noise.noise(V((u * 36, 2, 2)))
    q = skin(lambda u, v: tub(u, v * min(.68, tear(u)), .935), 28, 3, clay('#79A08C', .15), closed=True, thick=.0032, keep=lambda u, v: not (.66 < u < .84 and v > .3) and not (.05 < u < .14), fin=dict(lump=.0009, dents=5, dent=.0016)); face_away(q, (0, 0, .06)); q['keep'] = 1; o.append(q)
    o.append(sand_heap((-.010, 0, Z - .012), .076, .040, .026, r)); o.append(line([(.112, .046, .012), (.112, .046, .048), (.116, .043, .058)], [.0066, .0062, .0058], clay('#79A08C', .2), seg=8, per=2, cap=True)); o.append(line([(.112, .046, .030), (.098, .050, .028), (.090, .046, .020)], .0050, clay('#79A08C', .2), seg=7, per=2, cap=True))
    for x, y in ((-.060, .028), (.060, .028), (-.060, -.026), (.058, -.028)): o.append(box((x, y, .010), (.030, .024, .017), drift(r), cuts=3, rot=r.uniform(-.2, .2)))
    o += weeds([(-.072, -.040, .056), (-.082, -.028, .060), (.054, -.042, .046), (.030, .046, .060)], r, .036, .0044); o.append(barnacles([((-.06 + i * .018, -.050 - .003 * (i % 2), .017), (0, -.3, 1)) for i in (0, 1, 3, 6, 7)] + [((.113, .039, .034), (0, -1, 0)), ((.114, .040, .042), (0, -1, 0))], .0050, 17))
    # p1 the tub: beaten copper outside, cream enamel inside, a fat rolled rim
    cu, cr, br = clay('#DB7540', .75), clay('#F6EAD0', .6), clay(BRASS, .8); T = []
    q = skin(lambda u, v: tub(u, v), 28, 5, cu, closed=True, fin=dict(lump=.0006, dents=26, dent=.0010, dr=.008)); face_away(q, (0, 0, .06)); q['keep'] = 1; T.append(q); q = skin(lambda u, v: tub(u, .12 + .88 * v, .955 - .13 * math.sqrt(max(0, .88 * (1 - v)))), 24, 3, cr, closed=True, fin=dict(lump=.0003)); face_away(q, (0, 0, .08), inward=True); q['keep'] = 1; T.append(q)
    q = skin(lambda u, v: V(tub(u, .12, .955 - .13 * math.sqrt(.88))) * v + V((-.004, 0, Z + .0190)) * (1 - v), 20, 1, cr, closed=True, fin=dict(lump=0)); face_away(q, (0, 0, -1)); q['keep'] = 1; T.append(q); T.append(line([V(tub(i / 24, 1.0, .985)) + V((0, 0, .001)) for i in range(25)], .0058, br, seg=6, per=1)); T.append(line([V(tub(i / 24, .30, 1.012)) for i in range(25)], .0032, br, seg=4, per=1)); T.append(coin((-.004, 0, Z + .0022), (0, 0, -1), .055, cu, seg=14))
    # p2 the taps
    tx, ty = .088, .046; tz = tub(.09, 1)[2]; bl, rd = clay('#3E6E8C', .6), clay('#C4492E', .6); P = [line([(tx - .018, ty + .012, tz + .012), (tx + .010, ty - .004, tz + .012), (tx + .026, ty - .034, tz + .012)], .0052, br, seg=8, per=2, cap=True)]
    P.append(line([(tx + .010, ty - .004, tz - .030), (tx + .010, ty - .004, tz + .024), (tx + .004, ty - .008, tz + .040), (tx - .014, ty - .018, tz + .042), (tx - .026, ty - .024, tz + .032), (tx - .028, ty - .026, tz + .024)], [.0064, .0060, .0058, .0056, .0056, .0064], br, seg=9, per=2, cap=True)); mv = []
    for i, (p, c) in enumerate((((tx - .018, ty + .012, tz + .012), bl), ((tx + .026, ty - .034, tz + .012), rd))):
        p = V(p); L = P if i else mv; P.append(spun([(.0060, -.004), (.0088, .000), (.0062, .008), (.0050, .013)], br, loc=p, seg=10, lump=0, dents=0)); h = p + V((0, 0, .0165))
        for a in (.4, .4 + PI / 2): d = V((math.cos(a), math.sin(a), 0)) * .0135; L.append(line([h - d, h + d], [.0036, .0036], br, seg=6, per=1, cap=True)); L += [knob(h + d * s, .0046, br, seg=7, rows=4) for s in (-1, 1)]
        L.append(knob(h + V((0, 0, .003)), (.0062, .0062, .0040), c, seg=9, rows=4))
        if not i: MP = tuple(h)
    # p3 the pipework: a tall riser, a shower rose like a sunflower, a rail for the curtain
    px, py = .120, .048; te = clay('#3E7E78', .55); R_ = [line([(px, py, .010), (px, py, .090), (px, py, .200), (px - .006, py - .004, .234), (px - .030, py - .016, .248), (px - .052, py - .028, .240), (px - .056, py - .030, .226)], .0056, te, seg=9, per=2, cap=True)]
    R_.append(spun([(.0066, .016), (.0120, .012), (.0210, .004), (.0225, .000), (.0195, -.003), (0, -.0035)], br, loc=(px - .056, py - .030, .212), seg=18, lump=.0002, dents=0)); R_.append(studs([((px - .056 + .0125 * math.cos(a) * k, py - .030 + .0125 * math.sin(a) * k, .2088), (0, 0, -1)) for k, m in ((1, 7), (.45, 4)) for a in [i * 2 * PI / m for i in range(m)]], .0024, clay('#46525C', .5), seg=5))
    for z in (.050, .110, .180): R_.append(spun([(.0056, -.005), (.0096, -.0035), (.0096, .0035), (.0056, .005)], br, loc=(px, py, z), seg=10, lump=0, dents=0))
    R_.append(spun([(.0170, 0), (.0170, .003), (.0085, .007), (.0056, .012)], br, loc=(px, py, .0120), seg=12, lump=0, dents=0)); R_.append(line([(px, py, .050), (px - .010, py - .002, .052), (px - .020, py + .000, .060), (px - .022, py - .004, .078)], .0046, te, seg=8, per=2, cap=True)); R_.append(line([(px, py, .150), (px + .001, py - .016, .150)], .0036, br, seg=6, per=1)); wv = V((px + .001, py - .018, .150)); R_.append(loop(wv, .0110, .0028, clay('#C4492E', .6), rot=(PI / 2, 0, 0), n=12, sides=5)); R_.append(line([wv - V((.010, 0, 0)), wv + V((.010, 0, 0))], .0020, clay('#C4492E', .6), seg=5, per=1)); R_.append(line([wv - V((0, 0, .010)), wv + V((0, 0, .010))], .0020, clay('#C4492E', .6), seg=5, per=1))
    # p4 four feet: crab claws in brass
    Ft = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = V((sx * .068, sy * .040, .034)); d = V((sx * .55, sy * .83, 0)).normalized(); Ft.append(line([c, c + d * .013 + V((0, 0, -.008)), c + d * .017 + V((0, 0, -.017)), c + d * .021 + V((0, 0, -.0235 + .0005))], [.0125, .0105, .0070, .0072], br, seg=8, per=2, cap=True)); t = V((-d.y, d.x, 0)); b = c + d * .021 + V((0, 0, -.0145))
            for s in (-1, 1): Ft.append(line([b + t * s * .003, b + t * s * .0085 + d * .006 + V((0, 0, -.001)), b + t * s * .0040 + d * .0155 + V((0, 0, -.0030))], [.0062, .0062 if s > 0 else .0048, .0016], br, seg=7, per=2, cap=True))
    for sx in (-1, 1): Ft.append(line([(sx * .068, -.038, .033), (sx * .066, -.020, .0300), (sx * .066, .020, .0300), (sx * .068, .038, .033)], .0050, br, seg=6, per=1))
    Ft.append(line([(-.066, 0, .0300), (0, .001, .0290), (.066, 0, .0300)], .0050, br, seg=6, per=1)); Ft.append(knob((0, 0, .0290), (.0095, .0095, .0060), clay('#C4492E', .55), seg=9, rows=4))
    # p5 the plug on its chain, looped over the rim
    e = V(tub(.735, 1.0)); fy = e.y - .008; C = [line([e + V((-.006, .012, -.004)), e + V((-.004, .004, .0085)), e + V((0, -.0075, .0070)), e + V((.002, -.0100, -.004))], .0032, br, seg=7, per=2, cap=True)]; n = 11
    for i in range(n): t = i / (n - 1); C.append(knob((e.x + .002 + .034 * t, fy - .003 - .004 * math.sin(PI * t), e.z - .006 - .044 * math.sin(PI * t * .62) / math.sin(PI * .5)), (.0036, .0036, .0036), clay(['#E5AE42', '#F0C868'][i % 2], .8), seg=7, rows=4))
    pc = V((e.x + .038, fy - .004, e.z - .050)); C += [spun([(.0105, -.0095), (.0125, .0005), (.0140, .0030), (.0120, .0050), (.0050, .0060), (0, .0060)], clay('#C4492E', .5), loc=pc, rot=(.25, .2, 0), seg=16, lump=.0002, dents=0), coin(pc + V((.0018, .0025, -.0093)), (-.2, .25, -1), .0104, clay('#A83C24', .5), seg=12), loop(pc + V((.001, -.001, .0095)), .0042, .0016, br, rot=(PI / 2, 0, .4), n=9, sides=5)]
    crook(o + T + P + mv + R_ + Ft + C, .0010, 9, 9)
    return machine('copperBath', {'body': (None, o), 'p1': ((0, 0, .050), T), 'p2+mov': ((tx, ty, tz), P), 'p3': ((px, py, .012), R_), 'p4': ((0, 0, .026), Ft), 'p5': (tuple(e), C), 'mov': (MP, mv)}, 6000)


# ================================================================ 10. the harbour clock
def harborClock():
    r = random.Random('harborClock'); o = []; X, FY = .050, -.040; Zc = .2300
    # wreck: a stone foot, a cracked trunk with the front off, the works hanging out
    for i, (w, d, h, z) in enumerate(((.150, .112, .016, 0), (.128, .094, .013, .015))): o.append(slab((0, .004, z), (w, d, h), clay(['#8C8A84', '#9A968C'][i]), nx=3, ny=2, bevel=.004, lump=.0014))
    for i in range(4): x = -.036 + i * .024; h = [.276, .262, .284, .200][i]; o += snapped((x, .034, .026), (x + r.uniform(-.002, .002), .034, h), .0232, .008, drift(r), r, up=(0, 1, 0), cuts=3)
    o.append(beam((-X + .005, .010, .026), (-X + .003, .010, .160), .010, .046, drift(r), cuts=4, dents=5)); o += snapped((X - .005, .012, .026), (X + .001, .014, .098), .010, .044, drift(r), r, cuts=3); o.append(beam((-X, .012, .176), (X - .010, .012, .170), .030, .009, drift(r), cuts=3)); o.append(slab((0, .004, .027), (.096, .070, .008), drift(r), bevel=.002, nx=2))
    o.append(cog((.012, .026, .186), (0, -1, .1), .0165, .0050, 9, clay('#8A5438'))); o.append(line([(-.016, .0272, .170), (-.022, .0268, .150), (-.012, .0272, .136), (-.018, .0268, .122), (-.010, .0272, .112)], .0022, rusty(r), seg=5, per=2, cap=True)); o.append(line([(.010, .029, .268), (.013, .016, .260), (.004, .012, .250)], .0024, rusty(r), seg=5, per=2, cap=True))
    o.append(sand_heap((.006, -.012, .030), .040, .024, .016, r)); o += weeds([(-X + .005, -.0145, .158), (-X + .006, .000, .160), (X - .009, .000, .096), (.020, .028, .196)], r, .046, .0044); o.append(barnacles([((x, -.052 + .009 * (z > .016), z), (0, -1, .1)) for x, z in ((-.060, .008), (-.050, .010), (-.054, .004), (.052, .008), (.044, .022), (.036, .021))] + [((-X + .0008, y, z), (-1, 0, 0)) for y, z in ((0, .06), (.012, .068), (.004, .078))], .0046, 19))
    # p1 the face: cream enamel, a blue ring for the tide, twelve gold dots. No numbers: everyone here knows
    c = V((0, FY - .006, Zc)); fw = (0, -1, 0); br = clay(BRASS, .75); A = [spun([(.0460, -.020), (.0500, -.016), (.0520, -.004), (.0500, .0040), (.0455, .0050), (.0440, .0020)], br, loc=c, rot=aim(fw), seg=30, lump=.0003, dents=0), spun([(.0450, .0010), (.0360, .0018)], clay('#3E6E8C', .6), loc=c, rot=aim(fw), seg=28, lump=0, dents=0), spun([(.0362, .0018), (.0350, .0030), (0, .0034)], clay('#FBF2DC', .5), loc=c, rot=aim(fw), seg=26, lump=0, dents=0), coin(c + V((0, .019, 0)), (0, 1, 0), .046, clay('#8A5A2C', .3), seg=16)]
    for i in range(12): a = i * PI / 6; q = .0038 if i % 3 == 0 else .0024; A.append(knob(c + V((.0295 * math.sin(a), -.0038, .0295 * math.cos(a))), (q, .0014, q), br, seg=8, rows=3))
    for i in range(16): a = i * PI / 8 + .1; A.append(knob(c + V((.0405 * math.sin(a), -.0022, .0405 * math.cos(a))), (.0030, .0012, .0018 + .0014 * abs(math.sin(a / 2))), clay('#CFE6E4', .5), rot=(0, a, 0), seg=6, rows=3))
    # p2 the hands: an anchor for the hour, a slim fish for the minute
    hz = c.y - .0068; dk = clay('#2F4858', .5); re = clay('#C4492E', .55); P = lambda a, q, y=0: V((c.x + q * math.sin(a), hz - y, c.z + q * math.cos(a))); ha, ma = -.95, .62; B = [disc((c.x, hz + .0024, c.z), fw, .0066, .0062, br, seg=12)]
    B.append(line([P(ha + PI, .006), P(ha, .010), P(ha, .0215)], [.0020, .0026, .0022], dk, seg=6, per=1, cap=True)); 
    for s in (-1, 1): B.append(line([P(ha, .0240), P(ha + s * .28, .0205), P(ha + s * .42, .0160)], [.0024, .0024, .0010], dk, seg=6, per=2, cap=True))
    B.append(line([P(ha, .014), P(ha, .0255)], .0021, dk, seg=6, per=1, cap=True)); B.append(line([P(ma + PI, .009, .003), P(ma, .010, .003), P(ma, .0200, .003)], [.0018, .0024, .0018], re, seg=6, per=1, cap=True)); B.append(line([P(ma, .0190, .003), P(ma, .0250, .003), P(ma, .0320, .003), P(ma, .0355, .003)], [.0014, .0044, .0032, .0008], re, seg=7, per=2, flat=.5, cap=True)); t = P(ma + PI, .0115, .003)
    for s in (-1, 1): B.append(line([P(ma + PI, .007, .003), P(ma + PI + s * .40, .0135, .003)], [.0016, .0030], re, seg=6, per=1, flat=.6, cap=True))
    # p3 the pendulum on its brass cock, with a wheel behind
    pz = .176; py = -.016; D = [cog((0, py + .016, pz + .002), fw, .0225, .0055, 12, br), slab((0, py + .008, pz - .006), (.040, .008, .013), clay('#46525C', .5), bevel=.003), knob((0, py - .001, pz), (.0060, .0050, .0060), br, seg=9, rows=5)]; pv = (0, py - .001, pz)
    M = [line([(0, py - .004, pz), (0, py - .004, .120), (0, py - .004, .072)], .0030, br, seg=7, per=1), spun([(.0110, -.0040), (.0195, -.0015), (.0195, .0025), (.0150, .0052), (0, .0060)], br, loc=(0, py - .004, .064), rot=aim(fw), seg=20, lump=.0002, dents=0), coin((0, py + .0005, .064), (0, 1, 0), .0180, br, seg=12), star((0, py - .0098, .064), fw, .0120, .0036, 8, clay('#C4492E', .55), inner=.55, spin=.2), line([(0, py - .004, .046), (0, py - .004, .038)], [.0036, .0014], br, seg=6, per=1, cap=True)]
    # p4 the case: a painted tower with a wave roof and an open waist
    tl, cr, re2 = clay('#2F6F78', .45), clay('#F1DFB9', .3), clay('#B8472C', .45); C = [slab((0, .000, .027), (.122, .094, .020), re2, nx=2, bevel=.004), slab((0, .000, .0465), (.112, .086, .006), br, nx=2, bevel=.002)]
    for s in (-1, 1):
        C.append(slab((s * .0525, .000, .050), (.0100, .078, .140), tl, bevel=.003)); C.append(slab((s * .0470, FY - .001, .050), (.0150, .0080, .140), cr, bevel=.0025)); C.append(line([(s * .0470, FY - .008, .056), (s * .0470, FY - .008, .120), (s * .0470, FY - .008, .184)], [.0062, .0054, .0062], re2, seg=8, per=1, cap=True)); C += [knob((s * .0470, FY - .008, z), (.0085, .0085, .0050), br, seg=9, rows=4) for z in (.0555, .1850)]
        C.append(slab((s * .0580, .000, .196), (.0100, .084, .084), tl, bevel=.003)); C.append(coin((s * .0632, -.002, Zc), (s, 0, 0), .0200, cr, seg=14)); C.append(star((s * .0634, -.002, Zc), (s, 0, 0), .0150, .0044, 5, br, spin=PI / 2))
    C.append(slab((0, .000, .189), (.128, .094, .008), br, nx=2, bevel=.0025, under=True)); C.append(slab((0, .0405, .050), (.106, .006, .230), tl, bevel=.002)); li = clay('#24475A', .3); C.append(slab((0, .0225, .052), (.080, .004, .136), li, nx=2, bevel=.001))
    for q in (-1, 1): C.append(slab((q * .0385, -.004, .052), (.0045, .054, .136), li, bevel=.001))
    arc = lambda u: PI * u
    bx0, bx1, bz0, bz1 = -.0600, .0600, .1955 - Zc, .2820 - Zc; ang = sorted([math.atan2(z, x) for x in (bx0, bx1) for z in (bz0, bz1)] + [-PI + 2 * PI * i / 24 + .01 for i in range(24)])
    def plate(u, v):
        a = ang[round(u * len(ang)) % len(ang)]; c_, s_ = math.cos(a), math.sin(a); L = min((bx1 if c_ > 0 else bx0) / c_ if abs(c_) > 1e-6 else 9, (bz1 if s_ > 0 else bz0) / s_ if abs(s_) > 1e-6 else 9); q = max(.0480, L) if v else .0480; return (c_ * q, FY + .0030, Zc + s_ * q)
    q = skin(plate, len(ang), 1, cr, closed=True, fin=dict(lump=.0003)); face_away(q, (0, 5, Zc)); q['keep'] = 1; C.append(q)
    for x in (-.0520, .0520): C.append(knob((x, FY + .0020, .2735), (.0052, .0030, .0052), br, seg=8, rows=4))
    C.append(slab((0, -.001, .280), (.140, .100, .0080), re2, nx=3, bevel=.003, under=True)); C.append(slab((0, -.001, .2875), (.128, .090, .0055), br, nx=2, bevel=.002))
    for s in (-1, 1): C.append(knob((s * .062, FY - .002, .2965), (.0072, .0072, .0085), br, seg=9, rows=5))
    # p5 the chime: three bells in a little belfry, and the hammer that finds them
    E = [slab((0, .000, .293), (.086, .046, .0060), clay('#A86A38', .3), nx=2, bevel=.002)]; zt = .334
    for s in (-1, 1): E.append(line([(s * .038, 0, .297), (s * .038, 0, zt)], [.0050, .0044], cr, seg=7, per=1, cap=True)); E.append(knob((s * .038, 0, zt + .0050), .0056, br, seg=8, rows=4))
    E.append(line([(-.040, 0, zt - .003), (0, 0, zt - .001), (.040, 0, zt - .003)], .0040, clay('#46525C', .5), seg=7, per=1, cap=True))
    for x, q, h in ((-.023, .0105, .0190), (.0010, .0135, .0240), (.0250, .0090, .0165)): E += bell((x, 0, zt - .005), q, h, clay(['#E5AE42', '#D9973A', '#EDBE5C'][int(x > 0) + int(x > .01)], .8), seg=12); E.append(line([(x, 0, zt - .001), (x, 0, zt - .007)], .0018, clay('#46525C', .5), seg=5, per=1))
    E.append(lean(skin(lambda u, v: ((u - .5) * .100, (v - .5) * .056, zt + .0060 + .0150 * (1 - abs(2 * u - 1)) ** .8 + .001 * math.sin(v * 20)), 8, 3, re2, thick=.0040, fin=dict(lump=.0004)))); E.append(line([(0, 0, zt + .021), (0, 0, zt + .029)], .0026, br, seg=6, per=1, cap=True)); E.append(knob((0, 0, zt + .0335), (.0054, .0054, .0060), br, seg=9, rows=5)); E.append(line([(.013, -.012, .299), (.014, -.018, .312), (.010, -.017, .322)], .0018, clay('#46525C', .5), seg=5, per=1)); E.append(line([(.004, -.017, .3225), (.0145, -.017, .3225)], .0042, clay('#5A2F22', .4), seg=7, per=1, cap=True))
    crook(o + A + B + D + M + C + E, .0009, 9, 10)
    return machine('harborClock', {'body': (None, o), 'p1': (tuple(c), A), 'p2': ((c.x, hz, c.z), B), 'p3+mov': (pv, D), 'p4': ((0, 0, .030), C), 'p5': ((0, 0, .293), E), 'mov': (pv, M)}, 6000)


# ================================================================ 11. the orrery
def orrery():
    r = random.Random('orrery'); o = []; TZ = .084
    # wreck: a cracked round table on three legs, a corroded ring, one bent arm pointing nowhere
    def top(u, v): a = 2 * PI * (.06 + .86 * u) - 1.0; q = .074 * v * (1 + .02 * math.sin(a * 5)); return (q * math.cos(a), q * math.sin(a), TZ - .006)
    q = lean(skin(top, 22, 2, drift(r), thick=.0120, fin=dict(lump=.0008))); o.append(q); o.append(spun([(.020, TZ - .034), (.026, TZ - .024), (.022, TZ - .010)], drift(r), seg=12)); o.append(spun([(.0120, .030), (.0175, .040), (.0130, TZ - .034)], drift(r), seg=10, dents=3))
    for a in (-1.2, .9, 3.0): c, s = math.cos(a), math.sin(a); o.append(line([(c * .010, s * .010, .044), (c * .036, s * .036, .034), (c * .060, s * .060, .008), (c * .068, s * .068, .005)], [.0110, .0092, .0082, .0092], drift(r), seg=8, per=2, cap=True))
    for i in range(3): a = -1.15 + i * .1; o.append(slab((.045 * math.cos(a), .045 * math.sin(a), TZ + .0002), (.050, .0014, .001), clay('#5A4A3A'), rot=a + .1 * i, bevel=.0003))
    o.append(line([(.052 * math.cos(a), .052 * math.sin(a), TZ + .0022 + .0016 * max(0, math.sin(a * 1.5))) for a in [.6 + i * .42 for i in range(10)]], .0030, clay('#7BA08E', .2), seg=6, per=1, cap=True)); o.append(line([(0, 0, TZ - .002), (.001, 0, TZ + .016), (.003, .001, TZ + .030), (.007, .001, TZ + .039)], [.0068, .0060, .0048, .0010], rusty(r), seg=7, per=2, cap=True))
    d = V((.050, -.050, 0)); o.append(line([d, d + V((.004, -.014, .010)), d + V((.014, -.028, .008)), d + V((.019, -.034, .0045))], [.0036, .0040, .0040, .0036], rusty(r), seg=6, per=2, cap=True)); o.append(knob(d + V((.021, -.038, .0075)), (.0088, .0088, .0080), clay('#8A7B68'), seg=8, rows=4, lump=.12))
    o.append(cog((-.030, -.026, TZ - .0005), (.05, -.03, 1), .0160, .0045, 8, clay('#8A5438'))); o.append(knob((-.050, -.066, .0090), (.0120, .0115, .0095), clay('#A8A08C'), seg=9, rows=5, lump=.08)); o.append(sand_heap((-.040, -.050, 0), .038, .030, .010, r)); o += weeds([(-.070, -.018, TZ - .002), (-.062, -.036, TZ - .002), (.068, -.026, TZ - .002)], r, .046, .0042); o.append(barnacles([((.074 * math.cos(a), .074 * math.sin(a), TZ - .006 + .004 * math.sin(a * 9)), (math.cos(a), math.sin(a), .3)) for a in (-2.1, -1.95, -1.8, .2, .35, 2.6)] + [((.012, -.030, TZ + .001), (0, 0, 1)), ((.022, -.036, TZ + .001), (0, 0, 1))], .0050, 21))
    br, co, te = clay(BRASS, .8), clay('#D9743C', .75), clay('#2F6F78', .5)
    # p1 the sun: a lamp of gold with a face of rays
    SZ = .198; S = [line([(0, 0, TZ + .030), (0, 0, SZ - .030)], .0052, br, seg=9, per=1), spun([(.0070, SZ - .036), (.0120, SZ - .033), (.0070, SZ - .028)], br, seg=12, lump=0, dents=0), knob((0, 0, SZ), .0290, glow('#FFC247', 1.8), seg=16, rows=8, lump=.01)]
    for i in range(12):
        a = i * PI / 6; d = V((math.cos(a), 0, math.sin(a))); d2 = V((math.cos(a), .0, math.sin(a))); L = .0165 if i % 2 == 0 else .0105; S.append(line([V((0, 0, SZ)) + d * .0265, V((0, 0, SZ)) + d * (.0265 + L * .5), V((0, 0, SZ)) + d * (.0270 + L)], [.0064, .0046, .0010], clay(['#F0A93A', '#E2872E'][i % 2], .6), seg=7, per=1, cap=True))
    S.append(loop((0, 0, SZ), .0290, .0030, br, rot=(PI / 2, 0, 0), n=20, sides=4))
    # p2 the earth, on its long arm
    EA = -.25; ez = .150; e = V((.100 * math.cos(EA), .100 * math.sin(EA), ez)); az = TZ + .034; B = [collar(.0060, .0118, .0085, te, loc=(0, 0, az), seg=12), line([(e.x * .09, e.y * .09, az), (e.x * .5, e.y * .5, az - .001), (e.x * .92, e.y * .92, az + .002), (e.x, e.y, az + .014), (e.x, e.y, ez - .019)], [.0050, .0044, .0042, .0040, .0040], te, seg=7, per=2, cap=True), knob((-e.x * .30, -e.y * .30, az), (.0095, .0095, .0095), br, seg=9, rows=5), line([(-e.x * .09, -e.y * .09, az), (-e.x * .30, -e.y * .30, az)], .0042, te, seg=6, per=1)]
    ball_ = ell('earth', e, .0200, clay('#3F86A8', .65), sub=3, lump=.0002, dents=0); land = lambda p: noise.noise((p - e) * 62 + V((3, 9, 4))) > .10; ln, ic = np.array(K.lin('#7FA04A')), np.array(K.lin('#F6F0E0')); ball_['keep'] = 1
    B.append(paint(ball_, lambda p, c: ic if abs(p.z - e.z) > .0172 else (ln if land(p) else c))); B.append(loop(e, .0245, .0022, br, rot=(.45, .2, 0), n=18, sides=4)); B.append(knob(e + V((0, 0, .0215)), .0036, br, seg=7, rows=4))
    # p3 the moon, on a little arm of its own
    MA = PI + .55; mz = .172; m = V((.124 * math.cos(MA), .124 * math.sin(MA), mz)); bz = TZ + .046; C = [collar(.0060, .0104, .0075, clay('#9A86B0', .5), loc=(0, 0, bz), seg=12), line([(m.x * .07, m.y * .07, bz), (m.x * .5, m.y * .5, bz + .002), (m.x * .93, m.y * .93, bz + .003), (m.x, m.y, bz + .012), (m.x, m.y, mz - .010)], [.0044, .0038, .0036, .0034, .0032], clay('#9A86B0', .5), seg=7, per=2, cap=True), line([(-m.x * .07, -m.y * .07, bz), (-m.x * .24, -m.y * .24, bz)], .0036, clay('#9A86B0', .5), seg=6, per=1), star((-m.x * .27, -m.y * .27, bz - .002), (0, 0, 1), .0120, .0050, 5, br)]
    mo = knob(m, .0120, clay('#EFE8D6', .35), seg=12, rows=8, lump=.03); dk = np.array(K.lin('#B9B0A4')); C.append(paint(mo, lambda p, c: dk if noise.noise((p - m) * 130 + V((1, 4, 2))) > .22 else c))
    # p4 the gears: a new brass table top, and a nest of wheels
    G = [spun([(.0700, TZ - .0145), (.0800, TZ - .0130), (.0825, TZ - .0060), (.0805, TZ + .0040), (.0750, TZ + .0072), (0, TZ + .0072)], te, seg=26, lump=.0004, dents=0), spun([(.0745, TZ + .0066), (.0735, TZ + .0098), (.0690, TZ + .0100), (.0680, TZ + .0070)], br, seg=26, lump=.0002, dents=0)]
    for i in range(12): a = i * PI / 6 + .1; G.append(knob((.0812 * math.cos(a), .0812 * math.sin(a), TZ - .0060), (.0044, .0044, .0044), br, seg=7, rows=4))
    G.append(cog((.040, .034, TZ + .0068), (0, 0, 1), .0230, .0060, 11, co)); G.append(cog((-.046, .020, TZ + .0068), (0, 0, 1), .0185, .0070, 9, clay('#E9C063', .8))); G.append(cog((-.046, .020, TZ + .0138), (0, 0, 1), .0100, .0060, 7, co)); gz = TZ + .0080; W = [cog((0, 0, gz), (0, 0, 1), .0360, .0070, 16, br), cog((0, 0, gz + .0075), (0, 0, 1), .0235, .0070, 11, co), cog((0, 0, gz + .0150), (0, 0, 1), .0140, .0065, 8, clay('#E9C063', .8))]
    for a in (-1.2, .9, 3.0): c, q = math.cos(a), math.sin(a); G.append(line([(c * .010, q * .010, .046), (c * .036, q * .036, .036), (c * .060, q * .060, .010), (c * .068, q * .068, .0065)], [.0140, .0120, .0108, .0118], te, seg=8, per=2, cap=True)); G.append(knob((c * .070, q * .070, .0085), (.0130, .0130, .0095), br, seg=9, rows=5))
    G.append(spun([(0, .024), (.0120, .026), (.0215, .038), (.0165, TZ - .036), (.0240, TZ - .033), (.0300, TZ - .022), (.0260, TZ - .008)], te, seg=14, lump=.0003, dents=0)); G.append(collar(.0150, .0225, .0060, br, loc=(0, 0, TZ - .0365), seg=14))
    # p5 the crank
    cx = V((.062, -.058, TZ - .003)); d = V((.72, -.69, 0)); R_ = [spun([(.0125, -.006), (.0125, .004), (.0085, .010), (.0060, .012)], br, loc=cx, rot=aim(d), seg=14, lump=0, dents=0), line([cx, cx + d * .024], .0044, br, seg=8, per=1, cap=True)]; t = V((.69, .72, 0)); a = cx + d * .024; k = (t * .55 + V((0, 0, .84))).normalized() * .030
    R_ += [line([a - k * .22, a, a + k], [.0056, .0060, .0048], clay('#C4492E', .55), seg=8, per=1, flat=.7, cap=True), line([a + k, a + k + d * .008], .0040, br, seg=7, per=1), line([a + k + d * .006, a + k + d * .016, a + k + d * .027], [.0062, .0088, .0066], clay('#D39A58', .4), seg=9, per=2, cap=True), knob(a - k * .30, .0064, br, seg=8, rows=4)]
    crook(o + S + B + C + G + W + R_, .0008, 9, 11)
    return machine('orrery', {'body': (None, o), 'p1': ((0, 0, SZ), S), 'p2': ((0, 0, az), B), 'p3': ((0, 0, bz), C), 'p4+mov': ((0, 0, TZ), G), 'p5': (tuple(cx), R_), 'mov': ((0, 0, gz), W)}, 5600)


# ================================================================ 12. the tide bell
def tideBell():
    r = random.Random('tideBell'); o = []; PX = -.052; HZ = .292; BX = .030                    # post, headstock, where the bell hangs
    # wreck: three worn steps and the stump the sea left
    for i, (w, d, h, z) in enumerate(((.176, .140, .018, 0), (.138, .108, .017, .017))): o.append(slab((-.006 - i * .012, .006, z), (w, d, h), clay(['#85827C', '#96928A'][i]), nx=4, ny=3, bevel=.005, lump=.0018, rot=[.02, -.03][i]))
    o.append(slab((PX + .002, .006, .033), (.068, .064, .015), clay('#A29D92'), nx=2, ny=2, bevel=.005, lump=.0016)); o += snapped((PX, .004, .046), (PX + .003, .004, .098), .027, .026, drift(r), r, cuts=4, n=5, spike=.55, dents=5, dent=.0028); o.append(spun([(.0190, .056), (.0225, .058), (.0225, .066), (.0190, .068)], rusty(r), loc=(PX + .001, .004, 0), seg=12, dents=4, dent=.0016))
    o.append(line([(.034, -.042, .036), (.052, -.030, .040), (.062, -.044, .037), (.050, -.058, .021), (.030, -.062, .020)], .0046, rusty(r), seg=6, per=2, cap=True)); o.append(line([(-.010, -.040, .038), (.006, -.046, .038), (.010, -.036, .038), (-.002, -.032, .039), (-.008, -.042, .040), (.014, -.052, .034), (.022, -.070, .020), (.012, -.078, .019)], .0042, clay('#A8997C'), seg=6, per=2, cap=True))
    for x, y, z, q in ((.056, .020, .038, .013), (.070, .010, .022, .010), (-.070, -.056, .021, .012)): o.append(knob((x, y, z), (q, q * .85, q * .6), clay(r.choice(['#8C8A86', '#7B7C80', '#A09A8E'])), seg=9, rows=4, lump=.1))
    o += weeds([(PX - .007, -.0095, .094), (PX + .007, -.0100, .092), (.050, -.050, .032), (-.080, -.050, .032), (.030, -.060, .016)], r, .040, .0046); o.append(barnacles([((x, y, z), (0, -.7, .7)) for x, y, z in ((-.070, -.064, .014), (-.058, -.066, .010), (-.064, -.062, .017), (.010, -.050, .030), (.060, -.066, .010), (.072, -.064, .013))] + [((PX - .0125, y, z), (-1, 0, .1)) for y, z in ((0, .054), (.008, .074), (-.004, .080))], .0056, 23))
    br, nv, cr, re = clay(BRASS, .8), clay('#2F5F78', .45), clay('#F3E4C2', .35), clay('#C4492E', .5)
    # p1 the post: turned, striped, with a carved collar and a gull-white cap
    P = [spun([(.0300, .046), (.0330, .050), (.0330, .060), (.0270, .070), (.0235, .076)], re, loc=(PX, .004, 0), seg=16, lump=.0004, dents=0)] + bands(PX, .004, .074, .262, .0220, .0165, ['#2F5F78', '#F3E4C2'], 8, seg=14, gloss=.4)
    P += [spun([(.0165, .260), (.0230, .263), (.0235, .270), (.0170, .276), (.0170, .306), (.0225, .311), (.0225, .318), (.0150, .324)], re, loc=(PX, .004, 0), seg=16, lump=.0003, dents=0), spun([(.0150, .322), (.0205, .328), (.0215, .338), (.0150, .350), (.0050, .356), (0, .3565)], br, loc=(PX, .004, 0), seg=16, lump=.0002, dents=0)]; P.append(studs([((PX + .0325 * math.cos(a), .004 + .0325 * math.sin(a), .055), (math.cos(a), math.sin(a), 0)) for a in [i * PI / 4 for i in range(8)]], .0046, br, seg=7))
    # p2 the bracket: forged iron, all curls
    ir = clay('#3E7E78', .55); y = .004; A = [line([(PX + .0200, y, HZ), (PX + .040, y, HZ + .003), (BX + .008, y, HZ + .002), (BX + .030, y, HZ + .006), (BX + .040, y, HZ + .018), (BX + .030, y, HZ + .027), (BX + .020, y, HZ + .021), (BX + .023, y, HZ + .013)], [.0076, .0072, .0068, .0060, .0054, .0048, .0042, .0032], ir, seg=8, per=3, cap=True)]
    A.append(line([(PX + .010, y, .206), (PX + .024, y, .222), (PX + .032, y, .250), (PX + .052, y, .272), (BX - .006, y, HZ - .006)], [.0056, .0060, .0058, .0054, .0044], ir, seg=8, per=3, cap=True)); A.append(line([(PX + .034, y, .252), (PX + .020, y, .262), (PX + .018, y, .276), (PX + .030, y, .280), (PX + .034, y, .270)], [.0044, .0042, .0040, .0036, .0026], ir, seg=7, per=2, cap=True))
    for z in (.210, HZ): A.append(collar([.0205, .0165][z > .25], [.0238, .0222][z > .25], .0165, ir, loc=(PX, .004, z), seg=14)); A.append(knob((PX, -.0195, z), (.0056, .0044, .0056), br, seg=8, rows=4))
    A.append(star((BX + .0305, y - .006, HZ + .0195), (0, -1, 0), .0075, .0030, 5, br, spin=.2)); A.append(loop((BX, y, HZ - .0065), (.0070, .0070), .0030, br, rot=(PI / 2, 0, PI / 2), n=12, sides=5))
    # p3 the bell: a yoke, and the great bronze cup with a wave running round it
    hz = HZ - .013; pv = (BX, y, hz); B = [slab((BX, y, hz - .0135), (.050, .017, .0140), clay('#A8452A', .4), nx=2, bevel=.004, under=True), line([(BX - .030, y, hz - .006), (BX + .030, y, hz - .006)], .0048, br, seg=8, per=1, cap=True)] + [spun([(.0050, -.004), (.0095, -.0025), (.0095, .0025), (.0050, .004)], br, loc=(BX + s * .024, y, hz - .006), rot=(0, PI / 2, 0), seg=10, lump=0, dents=0) for s in (-1, 1)]; B += [loop((BX, y, hz - .0060), (.0062, .0085), .0030, br, rot=(PI / 2, 0, 0), n=12, sides=5)]
    bt = hz - .0150; Hh = .098; Rr = .0520; bz = clay('#DB9A3E', .8); pr = [(.94, 1.0), (1.05, .985), (1.06, .945), (.98, .900), (.82, .74), (.70, .52), (.635, .30), (.60, .165), (.50, .070), (.28, .015), (0, .005)]; M = [spun([(q * Rr, -z * Hh) for q, z in pr], bz, loc=(BX, y, bt), seg=22, lump=.0004, dents=3, dent=.0009)]
    q = spun([(.94 * Rr, -Hh), (.80 * Rr, -.80 * Hh), (.62 * Rr, -.45 * Hh), (.50 * Rr, -.15 * Hh), (0, -.10 * Hh)], clay('#7A4E22', .3), loc=(BX, y, bt), seg=18, lump=0, dents=0); face_away(q, (BX, y, bt - .06), inward=True); M.append(q); rad = lambda z: next(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(pr[::-1], pr[::-1][1:]) if a[1] <= z <= b[1]) * Rr
    wv = lambda i: .600 + .030 * math.sin(i * 2 * PI / 6 + .5)
    M.append(line([(BX + (rad(wv(i)) + .0012) * math.cos(2 * PI * i / 36), y + (rad(wv(i)) + .0012) * math.sin(2 * PI * i / 36), bt - wv(i) * Hh) for i in range(37)], .0027, clay('#3E7E78', .6), seg=4, per=1))
    for z, t in ((.80, .0024), (.235, .0024), (.445, .0018)): M.append(loop((BX, y, bt - z * Hh), rad(z) + .0006, t, clay('#B9762A', .75), n=22, sides=4))
    for i in range(6): a = -PI / 2 + i * PI / 3; d = V((math.cos(a), math.sin(a), .12)); M.append(star((BX + rad(.34) * math.cos(a), y + rad(.34) * math.sin(a), bt - .345 * Hh), d, .0076, .0028, 5, clay('#F0C868', .8), spin=PI / 2))
    M.append(slab((BX, y, bt - .004), (.018, .012, .0100), br, bevel=.003))
    # p4 the clapper
    C = [loop((BX, y, bt - .018), .0050, .0022, clay('#55606A', .6), rot=(PI / 2, 0, 0), n=9, sides=5), line([(BX, y, bt - .022), (BX, y, bt - .060), (BX, y, bt - .092)], [.0040, .0044, .0058], clay('#55606A', .6), seg=8, per=1, cap=True), knob((BX, y, bt - .104), (.0145, .0145, .0135), clay('#C4492E', .6), seg=12, rows=7), line([(BX, y, bt - .114), (BX, y, bt - .123)], [.0060, .0050], clay('#55606A', .6), seg=8, per=1, cap=True), loop((BX, y, bt - .104), .0142, .0022, br, n=14, sides=5)]
    # p5 the bell rope, whipped and knotted and long enough for anyone to reach
    zt = bt - .124; R_ = [loop((BX, y, zt - .003), .0046, .0024, clay('#EFD9A8'), rot=(PI / 2, 0, .5), n=9, sides=5), line([(BX, y, zt - .005), (BX + .001, y - .001, zt - .020)], .0042, clay('#EFD9A8'), seg=7, per=1)]; z = zt - .018; cs = ['#C4492E', '#F3E4C2', '#2F5F78', '#F3E4C2']
    R_.append(knob((BX, y, z), (.0098, .0098, .0078), clay('#E3B34A', .3), seg=10, rows=5)); z -= .006
    for i in range(5): h = .0088; q = .0062 + .0008 * (i % 2); R_.append(spun([(q * .8, z - h), (q * 1.08, z - h * .8), (q * 1.08, z - h * .2), (q * .8, z)], clay(cs[i % 4], .2), loc=(BX + .0004 * i, y, 0), seg=10, lump=.0002, dents=0)); z -= h
    R_.append(knob((BX + .002, y, z - .004), (.0125, .0125, .0100), clay('#E3B34A', .3), seg=11, rows=6)); z -= .011
    for i in range(7): a = i * 2 * PI / 7; R_.append(line([(BX + .002 + .003 * math.cos(a), y + .003 * math.sin(a), z), (BX + .002 + .0066 * math.cos(a), y + .0066 * math.sin(a), z - .011), (BX + .002 + .0076 * math.cos(a), y + .0076 * math.sin(a), z - .021)], [.0036, .0036, .0026], clay(cs[i % 2 * 1], .1), seg=5, per=1, cap=True))
    crook(o + P + A + B + M + C + R_, .0010, 8, 12)
    return machine('tideBell', {'body': (None, o), 'p1': ((PX, .004, .048), P), 'p2': ((PX, .004, HZ), A), 'p3+mov': (pv, B), 'p4': (pv, C), 'p5': (pv, R_), 'mov': (pv, M)}, 5600)


def spun_rect(loc, size, h, mat, bulge=.86):
    """one fold of a bellows: a square ring that is widest in the middle"""
    bm = bmesh.new(); g = []; r = random.Random(nm('sr'))
    for k, z in ((bulge, 0), (1, h * .5), (bulge, h)):
        x, y = size[0] / 2 * k, size[1] / 2 * k; L = []
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            for t in ((-.0, 0),): L.append(bm.verts.new((loc[0] + sx * x + r.uniform(-.0008, .0008), loc[1] + sy * y, loc[2] + z)))
        g.append(L)
    for A, B in zip(g, g[1:]):
        for i in range(4): bm.faces.new((A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]))
    bm.normal_update(); return lean(K._finish(nm('fold'), bm, mat, lump=0, dents=0))


MAKERS = {f.__name__: f for f in (rowBoat, handCart, shipLantern, weatherVane, divingBell, harmonium, cafeStove, printPress, copperBath, harborClock, orrery, tideBell)}
if __name__ == '__main__':
    run('machines', MAKERS)
