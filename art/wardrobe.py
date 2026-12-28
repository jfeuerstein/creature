"""What the keeper wears: twenty-six hats, eight things for the neck, a peg rail and a mirror.  Pack `wardrobe`.
tools/blender.sh art/wardrobe.py                    builds everything into public/models/wardrobe.glb
tools/blender.sh art/wardrobe.py crabHat ruff       builds just those into the scratch pack public/models/xwardrobe.glb

Game units, facing -Y, as in shore.py. A hat is made in the space of the keeper's head: 0,0,0 is the joint the head turns
about, the skull is a ball of .33 round (0, -.02, .30), the eyes sit at z .30 and the hair ends at z .40. Hang it on the
part `head` with no transform and it fits. Things for the neck are made in the space of the part `body` in the same way.
The game looks down on the keeper from 45 degrees: a hat is mostly its top, and a brim in front must be short or turned up,
or it hides the eyes. `seen` checks that with rays and complains.
"""
import shore, year
from shore import *
from year import on, lift, disc, soft, press, bow, stick, pinned

REG = {}
def prop(*names):
    def deco(fn):
        for n in names: REG[n] = fn
        return fn
    return deco


SAND, CREAM, RUST, BRICK, TEAL, NAVY, MOSS, MUSTARD, PINK, LILAC, ROCK, DROCK, WOOD, DWOOD, INK = '#E2BE8C', '#EBDCC0', '#B4532F', '#C65D3C', '#3E7E78', '#2F4858', '#7E8F4A', '#E3B34A', '#E58F86', '#9A86B0', '#7C7F86', '#565E68', '#8A6A4A', '#5A3520', '#2F2924'
MILK, RED, BRASS, STRAW = '#F6F1E6', '#D23B2E', '#E0A83C', '#EBC468'
TAU = 2 * math.pi; HEAD = (0, .015, 0)       # the middle of the head, where hats are turned about
LID = .56                # every hat is closed inside at this height: within the skull when it is worn, and no hole to look through when it hangs on a peg


# ---------------------------------------------------------------- the wearer, standing in while shadows are baked
STAND = {}
def wearer():
    """the keeper made again: pieces of the head in head space, pieces of the body in body space"""
    import player
    P = player.keeper().parts; keep = {'head': [o for k in ('head', 'hair') for o in P[k][1]], 'neck': [o for k in ('body', 'armL', 'armR', 'legL', 'legR') for o in P[k][1]] + [P['head'][1][0].copy()]}
    keep['neck'][-1].data = keep['neck'][-1].data.copy(); bpy.context.collection.objects.link(keep['neck'][-1])
    for o in keep['head']: o.data.transform(Matrix.Translation((0, 0, -.1)))
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH' and o not in keep['head'] + keep['neck']]: bpy.data.objects.remove(o)
    STAND.update(keep)
def _ao(objs, dist):
    n = objs[0].name.strip('~'); st = STAND.get('head' if any(n.startswith(h) for h in HATS) else 'neck' if any(n.startswith(h) for h in NECK) else '', [])
    for o in st: o.hide_render = False
    _ao1(objs, dist)
    for o in st: o.hide_render = True


def seen(n, objs):
    """can you see both eyes and the mouth from in front and from the camera of the game?"""
    sk = Skin(objs); bad = []
    for yaw, pitch in ((0, .0), (.7, .2), (-.7, .2), (0, .8), (.45, .8), (-.45, .8)):
        d = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
        for w, p in (('eyeL', (-.125, -.35, .29)), ('eyeR', (.125, -.35, .29)), ('eyeL_top', (-.125, -.345, .325)), ('eyeR_top', (.125, -.345, .325)), ('mouth', (0, -.33, .15))):
            if w[:3] == 'eye' and p[0] * yaw < 0: continue        # the far eye goes behind the nose by itself
            if sk.cast(Vector(p), d): bad.append(f'{w}@{yaw}/{pitch}')
    if bad: print('NOTE', n, 'hides', *bad)


# ---------------------------------------------------------------- bench
def dk(c, k=.3): c = cg(c); return mix(c[0], '#2A1218', k), c[1]
def lt(c, k=.3): c = cg(c); return mix(c[0], '#FFF6E2', k), c[1]


def turn(b, prof, cols, S=18, c=HEAD, sq=(1, .95), mod=None, bot=None, top=None, ca=None, cb=None, a0=0.0):
    """a turned form. prof [(r, z)] from the bottom up (start inside to get a lining); cols one spec per ring, or fn(j, a, i);
    mod(a, j, i, r, z) -> (r, z) pushes it about"""
    c = Vector(c); R_, Q = [], []
    for i, (r, z) in enumerate(prof):
        row, cc = [], []; k = cols[i] if isinstance(cols, list) else cols
        for j in range(S):
            a = a0 + TAU * j / S; q, h = mod(a, j, i, r, z) if mod else (r, z); row.append(c + Vector((q * sq[0] * math.cos(a), q * sq[1] * math.sin(a), h))); cc.append(cg(k(j, a, i)) if callable(k) else cg(k))
        R_.append(row); Q.append(cc)
    b.loft(R_, Q, None if bot is None else c + Z * bot, None if top is None else c + Z * top, ca and cg(ca), cb and cg(cb))


def knit(b, prof, cols, N=11, deep=.05, zig=.011, dark=.30, shape=None, **k):
    """ribs up and down, and a zigzag where the wool changes colour. cols one spec per ring"""
    cs = [(lambda j, a, i, q=q: q if j % 2 else dk(q, dark)) for q in cols]
    def mod(a, j, i, r, z):
        if shape: r, z = shape(a, i, r, z)
        return r * (1 + deep * (.5 if j % 2 else -.5)), z + (zig if j % 2 else -zig) * (i > 0)
    turn(b, prof, cs, S=2 * N, mod=mod, **k)


def ball(b, p, r, col, S=8, K=4, rough=.06, top=None, axis=Z):
    """a rolled ball. r: one number or three"""
    r = Vector((r, r, r) if isinstance(r, (int, float)) else r); p = Vector(p); u, v, n = frame(axis); M = Matrix((u, v, n)).transposed() if axis is not Z else Matrix.Identity(3); c, t = cg(col), cg(top or col); R_, Q = [], []
    f = lambda x, y, z: p + M @ Vector((x * r.x, y * r.y, z * r.z)) * (1 + b.R.uniform(-rough, rough))
    for i in range(1, K):
        th = math.pi * i / K; R_.append([f(math.sin(th) * math.cos(TAU * (j + .5 * (i % 2)) / S), math.sin(th) * math.sin(TAU * (j + .5 * (i % 2)) / S), -math.cos(th)) for j in range(S)]); Q.append((mix(c[0], t[0], i / K), c[1]))
    b.loft(R_, Q, f(0, 0, -1), f(0, 0, 1), c, t)


def limb(b, st, col, S=10, X_=X, a=True, z=True):
    """a body along a path. st: [(point, half width, half height)], wide across X_; col spec or fn(i, a) with a = 90 degrees on top when it runs toward -Y"""
    P = [Vector(s[0]) for s in st]; R_, Q = [], []; m = len(P)
    for i, (p, w, h) in enumerate(zip(P, [s[1] for s in st], [s[2] for s in st])):
        T = (P[min(m - 1, i + 1)] - P[max(0, i - 1)]).normalized(); V = T.cross(X_).normalized(); U_ = V.cross(T)
        R_.append([p + U_ * w * math.cos(TAU * j / S) + V * h * math.sin(TAU * j / S) for j in range(S)]); Q.append([cg(col(i, TAU * j / S)) if callable(col) else cg(col) for j in range(S)])
    e = lambda i, k: P[i] + (P[i] - P[k]).normalized() * min(st[i][1], st[i][2]) * .6
    b.loft(R_, Q, e(0, 1) if a else None, e(-1, -2) if z else None, Q[0][0], Q[-1][0])


def hose(b, P, R, cols, S=14, sq=.95, ribs=0.0, dark=.25, per=5, end=True, start=None):
    """a knitted tube along a smooth path that begins flat on the head. cols: [(from t, spec), ...] in bands with crisp edges"""
    Q = pinned(P, per); W = [r.x for r in pinned([Vector((r, 0, 0)) for r in R], per)]; n = len(Q); L_ = [0]
    for i in range(1, n): L_.append(L_[-1] + (Q[i] - Q[i - 1]).length)
    def at(s):
        i = max(0, min(n - 2, next((k for k in range(1, n) if L_[k] >= s), n - 1) - 1)); f = (s - L_[i]) / max(1e-6, L_[i + 1] - L_[i]); return Q[i].lerp(Q[i + 1], f), W[i] + (W[i + 1] - W[i]) * f
    ss = sorted({(i / (len(P) * 2 - 1) if start is None else i / start, None) for i in range(len(P) * 2 if start is None else start + 1)} | set(), key=lambda q: q[0]); ts = [t for t, _ in ss]; edges = [t for t, _ in cols[1:]]
    ts = sorted([t for t in ts if all(abs(t - e) > .022 for e in edges)] + [e - .003 for e in edges] + [e + .003 for e in edges]); T = Z.copy(); U_ = X.copy(); rings, cc = [], []
    for t in ts:
        p, w = at(t * L_[-1]); q, _ = at(min(1, t + .02) * L_[-1]); o, _ = at(max(0, t - .02) * L_[-1]); T2 = (q - o).normalized() if t > .06 else Z; U_ = (T.rotation_difference(T2) @ U_).normalized(); T = T2; V = T.cross(U_); c = cg([c for e, c in cols if e <= t][-1])
        rings.append([p + (U_ * math.cos(TAU * j / S) + V * sq * math.sin(TAU * j / S)) * w * (1 + ribs * (.5 if j % 2 else -.5)) for j in range(S)]); cc.append([c if j % 2 or not ribs else dk(c, dark) for j in range(S)])
    b.loft(rings, cc, None, Q[-1] + T * W[-1] * .5 if end else None); return at, L_[-1]


def look(b, p, r, d=(0, -1, 0), white=None, lid=None, S=7, spark=(-.3, .45), pupil=.62):
    """an eye: a glazed bead with a light in it, on a white ball if you like, under a heavy lid if it is that sort of day"""
    p, d = Vector(p), Vector(d).normalized(); u, v, _ = frame(d)
    if white: ball(b, p, r, (white, .9), S=S, K=4, rough=0, axis=d); q = p + d * r * .55; k = r * pupil
    else: q, k = p, r
    ball(b, q, (k, k * 1.1, k * .75), (BLACK, 1), S=S, K=3, rough=0, axis=d); b.dome(q + d * k * .45 + u * k * spark[0] + v * k * spark[1], d + u * spark[0] + v * spark[1], k * .30, k * .16, ('#FFFFFF', .95), seg=4, sink=0)
    if lid: b.dome(p + v * r * .12 - d * r * .1, v * .86 + d * .5, r * 1.16, r * .92, lid, seg=S, mid=(.80, .72), wob=0, sink=0)


def turned_by(b, i0, rot, about=(0, .015, .42), j0=None):
    M = Euler(rot).to_matrix(); c = Vector(about)
    for i in range(i0, len(b.V) if j0 is None else j0): b.V[i] = c + M @ (b.V[i] - c)
def hand(*bags, amp=.022, f=2.4, s=0):
    """nothing made by hand is quite round"""
    for b in bags: b.V = [v + Vector((nz(v, f, s), nz(v, f, s + 3), nz(v, f, s + 6))) * amp for v in b.V]
def skin(*bags):
    s = Skin.__new__(Skin); V, F = [], []
    for b in bags: k = len(V); V += b.V; F += [tuple(k + i for i in f) for f in b.F]
    s.t = BVHTree.FromPolygons(V, F); return s
def star2(r0, r1, n=5, a0=math.pi / 2): return [((r0, r1)[i % 2] * math.cos(a0 + math.pi * i / n), (r0, r1)[i % 2] * math.sin(a0 + math.pi * i / n)) for i in range(2 * n)]
def stamp(b, at, P, col, h=.022, w=.004, mid=None):
    """a thin shape pressed on, one triangle for every corner"""
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])) < 0: P = P[::-1]
    c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); n = len(P); b.add([at(*p, w) for p in P] + [at(*c, h)], [(i, (i + 1) % n, n) for i in range(n)], [cg(col)] * n + [cg(mid or col)])
def lantern(n, power=1.8): g = Bag(n + 'g', glow('#FFB95C', power)); NOAO.add('~' + n + 'g'); return g
def warm(b, p, r, k=.5, col='#FFA64C'):
    p = Vector(p)
    for i, v in enumerate(b.V): t = max(0, 1 - (v - p).length / r); c = cg(b.C[i]); b.C[i] = (mix(c[0], mix(c[0], col, .7), k * t * 1.6), c[1])
def fly(b, p, r, h, lean=(0, 0)):
    """one small flame"""
    p = Vector(p); prof = ((0, .55), (.22, 1), (.55, .72), (.80, .30)); C_ = ['#FFF7CE', '#FFE890', '#FFC24A', '#FF9A30']; b.loft([[p + Vector((lean[0] * t * t + r * k * math.cos(TAU * j / 6), lean[1] * t * t + r * k * math.sin(TAU * j / 6), h * t)) for j in range(6)] for t, k in prof], [(c, 0) for c in C_], p - Z * r * .2, p + Vector((lean[0], lean[1], h)), (C_[0], 0), ('#FF8A2A', 0))


def done(n, *bags, s=0, amp=.022): hand(*bags, amp=amp, s=s); objs = [b.obj() for b in bags]; n in HATS and seen(n, [o for o in objs if o.data.materials[0]['kind'] != 'glass']); return A(n, {'body': (None, objs)})


# ================================================================ hats
@prop('souwester')
def souwester(n):
    """yellow oilskin: six seams, the front turned up, the back down to the collar"""
    b = Bag(n); Y1, Y2, IN = ('#FFDC2E', .5), ('#D99E18', .4), ('#8A5A1C', .1); S = 24; seam = lambda j, a, i: Y2 if j % 4 == 2 else Y1; dip = lambda a, j, i, r, z: (r * (.955 if j % 4 == 2 else 1), z)
    turn(b, [(.405, .455), (.425, .52), (.405, .61), (.345, .70), (.235, .765), (.10, .795)], seam, S=S, mod=dip, top=.80); b.dome((0, .015, .79), Z, .055, .045, Y2, seg=7)
    def edge(k, d=0.0):
        row = []
        for j in range(S):
            a = TAU * j / S; bk = sm(-.35, 1.0, math.sin(a)); fr = sm(.45, 1, -math.sin(a)); w = .125 + .345 * bk; z = .455 + (.115 * k * k * fr - .02 * k - (.10 + .20 * k) * k * bk); r = .40 + w * k; row.append(Vector((r * math.cos(a), .015 + r * .95 * math.sin(a), z + d + .012 * math.sin(a * 6 + 1) * k)))
        return row
    b.loft([edge(-.12, -.02), edge(.5, -.026), edge(.97, -.022), edge(1.03, .004), edge(.96, .022), edge(.5, .022), edge(-.02, .02)], [IN, IN, dk(Y1, .35), Y1, Y1, Y1, Y2], Vector((0, .015, LID)))
    turned_by(b, 0, (.02, .06, 0)); return done(n, b)


@prop('captainCap')
def captain_cap(n):
    """white and navy, a size too big and not straight"""
    b = Bag(n); W, N_, G, K_ = ('#FBF6EA', .1), ('#27405C', .1), ('#F0B93A', .7), ('#1B1C22', .85); S = 20
    turn(b, [(.34, .50), (.428, .425), (.440, .45), (.440, .552), (.470, .565), (.472, .568), (.575, .615), (.600, .665), (.575, .720), (.44, .762), (.22, .772)], [dk(N_), N_, N_, N_, N_, dk(W, .12), W, W, W, W, W], S=S, top=.76, bot=LID, mod=lambda a, j, i, r, z: (r * (1 + .022 * math.sin(a * 5 + 1) * (i > 6)) * (1 - .10 * (i > 5) * max(0, -math.sin(a)) ** 2), z + .062 * (i > 5) * -math.sin(a) + .010 * math.sin(a * 4) * (i > 7)))
    A_ = [-1.12 + 2.24 * i / 10 for i in range(11)]; R_ = lambda r, k, z: [Vector((r_ * math.sin(t), .015 - r_ * .95 * math.cos(t), z + .035 * k * (1 - (t / 1.12) ** 2))) for t in A_ for r_ in (r + .150 * k * max(0, 1 - (t / 1.14) ** 2) ** .6,)]
    b.loft([R_(.425, 0, .452), R_(.425, .9, .440), R_(.425, 1, .452), R_(.425, .9, .470), R_(.425, 0, .490)], [K_] * 5, closed=False)
    Q = [Vector((.462 * math.sin(t), .015 - .462 * .95 * math.cos(t), .505 - .010 * math.cos(t))) for t in [-1.2 + 2.4 * i / 8 for i in range(9)]]; b.tube(Q, .020, G, seg=4, per=1); [bead(b, q, q - Vector((0, 0, .5)), .032, G, seg=6, h=.8) for q in (Q[0], Q[-1])]
    o = on((0, -.490, .625), (0, -1, .30)); press(b, o, disc(.078, 9, 1.15), .016, ('#27405C', .3), puff=.012, back=False); b.tube([o(0, .062, .035), o(0, -.050, .035)], .013, G, seg=4, per=1); b.tube([o(-.036, .030, .034), o(.036, .030, .034)], .011, G, seg=4, per=1); b.tube([o(-.052, -.010, .032), o(-.034, -.046, .034), o(0, -.058, .036), o(.034, -.046, .034), o(.052, -.010, .032)], .012, G, seg=4, per=1)
    turned_by(b, 0, (-.10, .13, .10)); return done(n, b)


@prop('strawHat')
def straw_hat(n):
    """for hay and high summer, pushed back, coming apart at the edge"""
    b = Bag(n); C1, C2, C3 = ('#F3CF74', .05), ('#CF9A3E', .05), ('#A87428', .05); RB = ('#C8402F', .15); S = 22; R = b.R; wv = lambda j, a, i: (mix(C1[0], C2[0], .55 * ((i + j) % 2)), .05)
    turn(b, [(.405, .455), (.412, .458), (.412, .560), (.405, .563), (.400, .62), (.365, .70), (.27, .755), (.13, .785)], [RB, RB, RB, C2, wv, wv, wv, wv], S=S, top=.785)
    fr = [R.uniform(-.055, .035) + (.03 if j % 2 else -.02) for j in range(S)]; dr = lambda r, a: .03 * math.sin(a * 2 + .6) * (r - .4) / .3 - .16 * ((r - .4) / .34) ** 2 * abs(math.cos(a)) ** 2
    ed = lambda r, d, f=0: [Vector((q * math.cos(a), .015 + q * .95 * math.sin(a), .455 + d + dr(q, a))) for j in range(S) for a in (TAU * j / S,) for q in (r + fr[j] * f,)]
    b.loft([ed(.34, .02), ed(.42, -.022), ed(.66, -.018, .5), ed(.735, .0, 1), ed(.70, .02, .8), ed(.61, .024, .3), ed(.51, .022), ed(.41, .012)], [C3, C3, (mix(C3[0], C2[0], .4), .05), C2] + [[cg(wv(j, 0, i)) for j in range(S)] for i in range(4)], Vector((0, .015, LID)))
    for j in range(9): a = TAU * (j + R.uniform(-.3, .3)) / 9; p = pol(.68, a) + Vector((0, .015, .455 + dr(.68, a))); d = pol(1, a + R.uniform(-.5, .5)); b.tube([p, p + d * .09 + Z * R.uniform(-.01, .02), p + d * R.uniform(.13, .18) + Z * R.uniform(-.03, .05)], [.013, .011, .008], C1 if j % 2 else C2, seg=3, per=1, caps=(0, 1))
    at = on((.30, .315, .50), (.7, .75, .15)); [press(b, lift(at, r=q), [(-.035, 0), (.035, 0), (.055, -.27), (0, -.22), (-.055, -.28)], .014, RB, puff=.008, c=(0, -.12)) for q in (-.35, .30)]; b.dome(at(0, 0, .02), (.7, .75, .1), .055, .045, RB, seg=6)
    turned_by(b, 0, (-.36, .05, 0), (0, .10, .44)); return done(n, b)


@prop('teaCosy')
def tea_cosy(n):
    """a tea cosy: a hole for the spout, a slit for the handle, a frill, a bobble"""
    b = Bag(n); P, C_, T = (PINK, .0), ('#FBF0DC', .0), ('#2F8F86', .0); e = .006
    prof = [(.35, .47), (.455, .405), (.475, .43), (.478, .43 + e), (.515, .53), (.512, .53 + e), (.500, .63), (.495, .63 + e), (.430, .735), (.424, .735 + e), (.31, .825), (.300, .825 + e), (.13, .895)]
    knit(b, prof, [dk(P), T, T, P, P, C_, C_, P, P, C_, C_, P, P], N=12, deep=.075, zig=.013, bot=LID, shape=lambda a, i, r, z: (r * (1 + .05 * (i in (1, 2)) * math.sin(a * 12)), z))
    turn(b, [(.085, .87), (.13, .93), (.115, .955), (.05, .94)], [dk(T, .2), T, T, dk(T, .3)], S=12, mod=lambda a, j, i, r, z: (r * (1.18 if j % 2 else .88) if i else r, z)); ball(b, (0, .015, 1.03), .125, T, S=9, K=4, rough=.10)
    sk = skin(b)
    for a, w, h in ((-2.75, .075, .085), (-.40, .050, .115)):
        d = pol(1, a); q, m = sk.cast(Vector((0, .015, .555)) + d * 2, -d); o = on(q, d + Z * .1); stamp(b, o, [(w * math.cos(t), h * math.sin(t)) for t in [TAU * i / 8 for i in range(8)]], ('#5A2A2C', 0), h=.012, w=.012)
        b.tube([o(w * 1.18 * math.cos(t), h * 1.14 * math.sin(t), .016) for t in [TAU * i / 8 for i in range(9)]], .024, T, seg=4, per=1, caps=(0, 0))
    return done(n, b)


@prop('limpetHat')
def limpet_hat(n):
    """one enormous limpet, with a small one that lives on it"""
    b = Bag(n); A1, A2, A3 = ('#46554F', .25), ('#EFDDB4', .2), ('#E08A48', .3); N = 11; S = 3 * N
    prof = [(.36, .47), (.565, .415), (.590, .430), (.500, .565), (.375, .72), (.225, .875), (.090, .970)]
    def c_(j, a, i):
        if i == 0: return '#E9D3C0', .5
        c = A1[0] if j % 3 == 0 else mix(A2[0], '#B9A27C', .75 * (i == 3 or i == 1)); return (mix(c, A3[0], max(0, i - 4) * .42), .2)
    turn(b, prof, c_, S=S, top=.995, bot=LID, cb=A3, mod=lambda a, j, i, r, z: (r * (1 + (-.060 if j % 3 == 0 else .028) * (i > 0) * (i < 6) + .03 * math.sin(a * 3)), z + .020 * (j % 3 == 0) * (i in (1, 2))))
    for i in range(len(b.V)): v = b.V[i]; b.V[i] = v + Vector((0, -.10 * sm(.45, 1.0, v.z), 0))
    turned_by(b, 0, (-.20, .05, 0)); sk = skin(b); q, m = sk.cast((1.2, -.75, 1.35), (-1.2, .62, -.72)); u, v, m = frame(m)
    b.loft([[q + (u * math.cos(TAU * j / 10) + v * math.sin(TAU * j / 10)) * r * (1.08 if j % 2 else .9) + m * h for j in range(10)] for r, h in ((.120, -.02), (.080, .055), (.030, .100))], [[('#F2C38A', .2) if j % 2 else ('#A4583A', .2) for j in range(10)]] * 3, None, q + m * .11, cb=('#F6DFB8', .3))
    for d in ((-1.1, -.55, .62), (-.85, -.9, .52), (.35, .9, .55), (-.5, .8, .8)): h = sk.cast(Vector((0, 0, .5)) + Vector(d) * 1.6, -Vector(d)); h and b.barnacle(h[0], h[1], b.R.uniform(.055, .075), seg=6)
    return done(n, b)


@prop('whelkHat')
def whelk_hat(n):
    """a whelk the size of a head, worn pointing up and back. Each turn is a little over half the one below"""
    b = Bag(n); C1, C2, C3 = '#F5D9AC', '#C4703C', '#7E3F28'; g, R0, Z0, H, per, turns, A0 = .55, .455, .415, 1.02, 13, 3.7, -1.0; W = (0, .16, .42, .70, .90, 1)
    s_ = lambda t: (R0 * g ** t, Z0 + H * (1 - g ** t))
    def at(t, w, lo=None, puff=0.0):
        r0, z0 = lo or s_(t); r1, z1 = s_(t + (0 if lo else 1)); k = min(1, t * 1.1) ** .8 if lo else g ** t; q = math.sin(math.pi * min(1, w * .94 + .03)) ** .75; rib = 1 + .16 * math.cos(t * TAU * 4.5) * (w > .3)
        r = r0 + (r1 - r0) * w + (.150 * rib + puff) * k * q; z = z0 + (z1 - z0) * w + .055 * k * q; a = A0 + TAU * t; p = Vector((r * math.cos(a), .015 + r * .95 * math.sin(a), z)); u = sm(.5, 1.5, p.z); return p + Vector((.05 * u, .52 * (p.z - .5) * u, -.10 * u))
    col = lambda t, w: (mix(mix(C1, C2, .75 * (.35 < w < .95) * (math.sin(t * TAU * 4.5 + 2) > .1)), C3, .75 * (w in (0, 1)) + .25 * (w == .16)), .45)
    m = int(per * turns); b.loft([[at(i / per, w, puff=.10 * max(0, 1 - i * .5)) for w in W] for i in range(m + 1)][::-1], [[col(i / per, w) for w in W] for i in range(m + 1)][::-1], closed=False)
    b.loft([[at(i / per, w, (R0, Z0)) for w in W[:5]] + [at(i / per, 1, (R0, Z0))] for i in range(1, per + 1)][::-1], [[col(i / per, w) for w in W] for i in range(1, per + 1)][::-1], closed=False)
    L0 = [at(0, w, puff=.10) for w in W]; L1 = [at(1, w, (R0, Z0)) for w in W]; b.loft([L0, [p.lerp(q, .45) + Vector((-.02, .0, 0)) for p, q in zip(L0, L1)], L1], [('#FFD9C0', .6), ('#EE8E72', .6), ('#A84C3E', .4)], closed=False)      # the lip, and the way in
    b.loft([[p + (Vector((0, .015, .55)) - p) * k for p in [Vector((R0 * 1.03 * math.cos(TAU * j / 12), .015 + R0 * .97 * math.sin(TAU * j / 12), Z0 + .015)) for j in range(12)]][::-1] for k in (0, .25)], [('#7E3F28', .1)] * 2, None, Vector((0, .015, LID)))
    return done(n, b)


@prop('urchinHat')
def urchin_hat(n):
    """an urchin, spines and all. Nobody pats this head"""
    b = Bag(n); P1, P2, P3 = ('#6B3F86', .25), ('#8E5AA8', .3), ('#CDA3DE', .35); S = 14; turn(b, [(.35, .48), (.435, .415), (.480, .50), (.455, .62), (.350, .735), (.180, .800)], [dk(P1), dk(P1, .3), P1, P1, P1, P1], S=S, top=.815, bot=LID)
    c = Vector((0, .015, .50)); R = b.R
    for row, (th, k) in enumerate(((1.50, 11), (1.08, 9), (.66, 6), (.24, 3))):
        for i in range(k):
            a = TAU * (i + .5 * (row % 2) + R.uniform(-.10, .10)) / k - math.pi / 2; d = Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th))); fr = sm(.5, 1, -math.sin(a)) * (row == 0); d = (d + Z * (.55 * fr + .05)).normalized()
            e = c + Vector((d.x * .455, d.y * .435, d.z * .305)); L_ = R.uniform(.20, .27) * (1 - .38 * fr); w = d + Vector((R.uniform(-.13, .13), R.uniform(-.13, .13), R.uniform(-.05, .13))); w.normalize(); u, v, _ = frame(w, R.uniform(0, 1)); T = lambda r, h, c_: [e + w * h + (u * math.cos(TAU * j / 5) + v * math.sin(TAU * j / 5)) * r for j in range(5)]
            b.loft([T(.066, -.03, 0), T(.052, L_ * .62, 0), T(.036, L_, 0)], [P1, P2, P3], None, e + w * (L_ + .018), cb=lt(P3, .3))
    return done(n, b)


@prop('stocking')
def stocking(n):
    """a long knitted cap in brick and cream that has given up standing"""
    b = Bag(n); R1, C_ = ('#C8402F', 0), ('#F8EBD2', 0); k = 7
    at, L_ = hose(b, [(0, .015, .46), (.0, .02, .64), (.07, .03, .83), (.27, .04, .945), (.50, .02, .88), (.645, -.02, .68), (.685, -.05, .44)], [.415, .405, .345, .255, .190, .140, .085], [(i / k, R1 if i % 2 == 0 else C_) for i in range(k)], S=14, ribs=.05, start=9)
    knit(b, [(.35, .47), (.415, .405), (.465, .425), (.475, .485), (.440, .535), (.39, .54)], [dk(C_), C_, C_, C_, C_, dk(C_)], N=10, deep=.07, zig=0, bot=LID)
    ball(b, (.69, -.06, .335), .125, C_, S=9, K=5, rough=.10); return done(n, b)


@prop('earFlaps')
def ear_flaps(n):
    """for the wind off the water. The flaps have opinions"""
    b = Bag(n); L1, F1, F2 = ('#8A4B2E', .15), ('#F0DFC0', 0), ('#C9A97C', 0); R = b.R; S = 20; seam = lambda j, a, i: dk(L1, .35) if j % 5 == 0 else L1
    turn(b, [(.40, .50), (.425, .58), (.395, .68), (.30, .765), (.15, .81)], seam, S=S, top=.82, mod=lambda a, j, i, r, z: (r * (.95 if j % 5 == 0 else 1), z)); b.dome((0, .015, .805), Z, .06, .05, dk(L1, .2), seg=7)
    fur = lambda j, a, i: (mix(F1[0], F2[0], .75 * ((j * 2 + i) % 3 == 0)), 0)
    turn(b, [(.35, .47), (.435, .405), (.505, .450), (.515, .555), (.470, .615), (.40, .60)], fur, S=22, bot=LID, mod=lambda a, j, i, r, z: (r * (1 + (.045 if (j + i) % 2 else -.035)), z + .10 * sm(.45, 1, -math.sin(a)) * (i > 0) * (.5 + .5 * (i > 2)) + .012 * ((j * 7) % 3 - 1)))
    for s in (-1, 1):
        st = [(Vector((s * .425, .03, .50)), .16, .080), (Vector((s * .480, .015, .33)), .215, .095), (Vector((s * .555, -.01, .15)), .215, .092), (Vector((s * .660, -.03, .0)), .135, .072)]
        limb(b, st, lambda i, a, s=s: (mix(F1[0], F2[0], .7 * ((i * 2 + round(a * 3)) % 3 == 0)), 0) if (math.sin(a) > -.3) == (s < 0) or abs(math.cos(a)) > .9 else L1, S=9, X_=Y)
        b.tube([(s * .68, -.03, -.03), (s * .705, -.04, -.12), (s * .69, -.05, -.18)], [.020, .018, .030], L1, seg=4, per=1)
    return done(n, b)


@prop('crabHat')
def crab_hat(n):
    """a knitted crab, claws up"""
    b = Bag(n); C1, C2, D = ('#E0432C', 0), ('#F2745A', 0), ('#A82A20', 0)
    knit(b, [(.35, .48), (.425, .415), (.475, .45), (.470, .515), (.440, .54), (.445, .61), (.375, .72), (.19, .80)], [dk(D), D, C2, C2, D, C1, C1, C1], N=10, deep=.06, top=.815, zig=.008, bot=LID)
    for s in (-1, 1):
        for i, (a, h) in enumerate(((.45, 0), (.0, .03), (-.45, .02))):       # legs, a little stuffed, from the brim
            a = math.pi / 2 - s * (math.pi / 2 + a - .15); d = pol(1, a); b.tube([d * .44 + Vector((0, .015, .50)), d * .62 + Z * (.56 + h), d * .74 + Z * (.40 + h), d * .73 + Z * (.27 + h)], [.055, .058, .050, .030], C1 if i != 1 else C2, seg=4, per=1)
        E = Vector((s * .50, -.16, .87)); b.tube([(s * .34, -.10, .62), (s * .50, -.13, .67), E - Z * .06], [.075, .070, .075], D, seg=6, per=1, caps=(0, 0))
        ball(b, E + Z * .02, (.135, .105, .125), C1, S=7, K=4, rough=.03)
        for q, r, l in ((s * .085, .072, .22), (-s * .080, .052, .16)): b.tube([E + Vector((q * .7, 0, .07)), E + Vector((q * 1.35, -.01, .07 + l * .60)), E + Vector((q * .35 + s * .012, -.02, .07 + l))], [r, r * .85, r * .35], C1 if q * s > 0 else C2, seg=5, per=1, caps=(0, 1))
        p = Vector((s * .135, -.385, .735)); b.tube([(s * .12, -.30, .64), p], [.050, .045], D, seg=5, per=1, caps=(0, 0)); o = on(p + Vector((0, -.03, .02)), (s * .10, -1, .55), 0); press(b, o, disc(.110, 8), .030, ('#FFF4DC', .5), puff=.0, k=.72, back=False); [b.dome(o(q, .0, .030), o(0, 0, 1) - o(0, 0, 0), .026, .010, (INK, .6), seg=4, sink=0) for q in (-.034, .034)]
    return done(n, b)


@prop('jellyHat')
def jelly_hat(n):
    """a moon jelly, set down gently"""
    g, b = Bag(n + 'x', glass('#F3C6E2')), Bag(n); R = b.R; NOAO.add('~' + n + 'x'); S = 18; G1, G2, G3 = '#F06CB0', '#C06AE0', '#7F8CF0'
    turn(g, [(.545, .425), (.585, .48), (.575, .61), (.505, .76), (.37, .885), (.19, .955)], [(G3, .9), (G2, .9), (G2, .9), (G1, .9), (G1, .9), (G1, .9)], S=S, top=.975)
    PK, WH, LV = ('#F0579A', .5), ('#FFE3F0', .5), ('#B583EA', .5)
    for i in range(4):                      # four rings on top, as on every moon jelly
        a = TAU * i / 4 + .5; c = Vector((0, .015, 0)) + pol(.225, a); Q = [c + pol(.125, a + t) for t in [-2.35 + 4.7 * q / 6 for q in range(7)]]; b.tube([p + Z * (.935 - 1.05 * ((p.x) ** 2 + (p.y) ** 2)) for p in Q], .046, PK, seg=4, per=1)
    N = 28; up = lambda a: .11 * sm(.35, .9, -math.sin(a)); fr = lambda r, z, k: [Vector((q * math.cos(a), .015 + q * .95 * math.sin(a), z + (up(a) if z < .40 else .02 * (up(a) > .05)) + .012 * math.sin(a * 4))) for j in range(N) for a in (TAU * j / N,) for q in (r * (1 + k * (-1) ** (j // 2 + j)),)]
    b.loft([fr(.590, .330, .055), fr(.560, .405, .02), fr(.590, .450, .0), fr(.560, .462, 0)], [WH, PK, WH, LV]); b.loft([fr(.545, .450, 0), fr(.545, .405, .02), fr(.578, .332, .055)], [LV, LV, PK])      # the skirt
    for i in range(8):                     # long frills behind the ears and down the back
        a = -.12 + (math.pi + .24) * i / 7; ph = R.uniform(0, 6); l = R.uniform(.34, .50); Q = [Vector((0, .015, .40 - l * t)) + pol(.50 + .045 * math.sin(t * 8 + ph) + .05 * t, a + .10 * math.sin(t * 6 + ph)) for t in (0, .3, .65, 1)]; b.tube(Q, [.045, .062, .050, .020], (PK, WH, LV)[i % 3], seg=3, per=1, flat=.6, caps=(0, 1))
    for q in (b, g): q.V = [Vector((v.x, v.y * (.86 if v.y < 0 else 1), v.z)) for v in q.V]      # flatter in front, over the eyes
    turned_by(b, 0, (-.13, 0, 0)); turned_by(g, 0, (-.13, 0, 0))
    return done(n, b, g)


@prop('gullHat')
def gull_hat(n):
    """a gull who has found a post. It has not asked"""
    b = Bag(n); W, G, K_, YL = ('#FDFAF2', .1), ('#9FB0BC', .15), ('#26262C', .2), ('#F4B52C', .5)
    limb(b, [((0, .60, .84), .11, .03), ((0, .42, .81), .16, .085), ((0, .20, .80), .255, .175), ((0, -.03, .80), .285, .205), ((0, -.24, .86), .245, .205), ((0, -.345, .98), .165, .165), ((0, -.375, 1.11), .150, .160), ((0, -.375, 1.23), .150, .150), ((0, -.355, 1.32), .095, .095)], lambda i, a: (mix(W[0], '#B9C4CC', .55 * (math.sin(a) < -.4)), .1) if i else K_, S=10)
    for s in (-1, 1):
        b.tube([(s * .20, -.24, .92), (s * .275, -.02, .90), (s * .235, .26, .885), (s * .125, .52, .895), (s * .03, .80, .935)], [.09, .175, .160, .095, .030], lambda t: G if t < .66 else K_, seg=6, per=1, flat=.36, up=(s * .75, 0, .7))
        look(b, (s * .118, -.462, 1.225), .050, (s * .62, -1, .1), white='#F9E27A', lid=('#C7CED2', .1), S=7, spark=(-.2, .2)); b.tube([(s * .055, -.525, 1.268), (s * .145, -.468, 1.300)], [.016, .014], ('#8E9AA4', .1), seg=4, per=1)
        for k in (-1, 0, 1): b.tube([(s * .13, -.22, .665), (s * (.135 + .062 * k), -.345, .615), (s * (.14 + .078 * k), -.402, .535)], [.030, .028, .020], ('#EE9A62', .3), seg=4, per=1, caps=(0, 1))
    limb(b, [((0, -.50, 1.18), .068, .062), ((0, -.62, 1.175), .055, .055), ((0, -.72, 1.150), .042, .048), ((0, -.765, 1.095), .022, .024)], lambda i, a: ('#D8432E', .5) if i == 2 and math.sin(a) < -.2 else YL, S=6, a=False)
    return done(n, b, amp=.014)


@prop('potHat')
def pot_hat(n):
    """a flower pot, the right way up, and something doing well in it"""
    b = Bag(n); T1, T2, D = ('#CC6A40', .05), ('#E38A5C', .05), ('#4A3226', 0); GR = ('#7FAF3E', .3); S = 20
    turn(b, [(.34, .48), (.405, .415), (.420, .425), (.500, .715), (.500, .72), (.560, .715), (.580, .74), (.585, .865), (.560, .890), (.510, .885), (.500, .83)], [dk(T1), dk(T1), T1, T1, dk(T1, .4), T1, T2, T2, T2, T2, dk(T1, .3)], S=S, bot=LID)
    turn(b, [(.530, .822), (.33, .868), (.15, .905)], [D, ('#5E4232', 0), ('#6B4C38', 0)], S=S, top=.915, mod=lambda a, j, i, r, z: (r, z + .018 * math.sin(j * 2.4 + i)))
    b.tube([(.03, .02, .88), (.015, .0, 1.05), (-.03, -.02, 1.20), (-.055, -.03, 1.32)], [.040, .034, .030, .026], GR, seg=6, per=2)
    def leaf(p, d, l, w, up, c1, c2, sag=.25):
        p, d = Vector(p), Vector(d).normalized(); s = d.cross(Vector(up)).normalized(); u = s.cross(d); q = lambda t, x, z=0: p + d * l * t + s * w * x * math.sin(math.pi * min(1, t * .93 + .05)) ** .7 + u * (z + .10 * l * abs(x) - sag * l * t * t); T = (.0, .22, .48, .74, .94)
        b.loft([[q(t, 1), q(t, 0, -.014), q(t, -1)] for t in T], [[c1, c2, c1]] * 5, None, q(1.06, 0), closed=False); b.loft([[q(t, -1, -.012), q(t, 0, -.035), q(t, 1, -.012)] for t in T], [dk(c1, .25)] * 5, None, q(1.06, 0, -.012), closed=False)
    leaf((-.05, -.03, 1.29), (.85, -.38, .42), .42, .150, Z, GR, ('#B9D96A', .3), sag=.40); b.tube([(-.055, -.03, 1.30), (-.10, -.045, 1.37), (-.155, -.055, 1.38), (-.165, -.055, 1.335)], [.026, .026, .030, .034], ('#A6CF58', .3), seg=5, per=1)
    turned_by(b, 0, (-.05, -.07, 0)); return done(n, b)


@prop('bucketHat')
def bucket_hat(n):
    """a tin bucket that has been sat on. The handle goes under the chin"""
    b = Bag(n); T1, T2, H_ = ('#9DB4BF', .55), ('#C6D6DB', .6), ('#6E858F', .5); S = 20
    turn(b, [(.39, .47), (.455, .405), (.495, .410), (.500, .440), (.465, .455), (.452, .56), (.470, .580), (.468, .605), (.440, .625), (.408, .80), (.424, .820), (.418, .845), (.395, .86), (.388, .94), (.372, .965), (.345, .966), (.325, .950), (.18, .957)], [H_, H_, T2, T2, H_, T1, T2, T2, H_, T1, T2, T2, H_, T1, T2, T2, H_, T2], S=S, top=.960, bot=LID, cb=T2)
    for i, v in enumerate(b.V):               # where somebody sat
        for c, r, k in (((.42, -.26, .74), .30, .17), ((-.36, -.34, .56), .17, .07), ((-.10, .10, .97), .26, .07)):
            d = (v - Vector(c)).length / r
            if d < 1: b.V[i] = b.V[i] + (Vector((0, .015, .62)) - Vector(c)).normalized() * k * (1 - d * d) ** 2
    for s in (-1, 1): b.dome((s * .465, .0, .50), (s, 0, 0), .062, .045, H_, seg=6)
    W_ = [Vector((.515 * math.cos(a), -.02 - .30 * math.sin(a), .50 - .475 * math.sin(a) ** .8)) for a in [math.pi * i / 10 for i in range(11)]]; b.tube(W_, .020, ('#5B6A72', .5), seg=4, per=1); b.tube([(-.13, -.315, .030), (0, -.325, .022), (.13, -.315, .030)], [.042, .050, .042], (WOOD, .2), seg=6, per=1, tip=.4)
    turned_by(b, 0, (-.06, .10, 0), j0=20 * 18 + 2); return done(n, b)


@prop('divingHelmet')
def diving_helmet(n):
    """copper, brass and rivets. The window has been left open, for conversation"""
    b = Bag(n); CU, CD, BR, GN = ('#D07A42', .6), ('#7E3E26', .3), ('#EDB948', .7), ('#7FA894', .3); c = Vector((0, .02, .33)); R_ = .575; t = .20; d = Vector((0, -math.cos(t), math.sin(t))); v = Vector((0, math.sin(t), math.cos(t))); S = 17
    def ring_(th, r, k=S): out = [c + (d * math.cos(th) + (X * math.cos(TAU * j / k) + v * math.sin(TAU * j / k)) * math.sin(th)) * r for j in range(k)]; return [Vector((p.x, p.y, max(p.z, -.045))) for p in out]
    T = [2.98, 2.55, 2.10, 1.65, 1.22, .74]; seam = lambda th, j: (mix(CU[0], GN[0], .7 * sm(.10, .4, nz((th * 2, j * .5, 3), 1.1, 4))), .55)
    b.loft([ring_(th, R_ * (1 + .010 * math.sin(i * 2))) for i, th in enumerate(T)], [[seam(th, j) for j in range(S)] for th in T], c - d * R_, None)
    b.loft([ring_(th, R_ - .035, 11) for th in (.70, 1.5, 2.5)], [CD, dk(CD, .3), dk(CD, .5)], None, c - d * (R_ - .035))
    w = c + d * R_ * math.cos(.72); r = R_ * math.sin(.72) + .012; o = lambda a, q=0, z=0: w + (X * math.cos(a) + v * math.sin(a)) * (r + q) + d * z
    b.tube([o(TAU * i / 15) for i in range(16)], .058, BR, seg=5, per=1, up=d, caps=(0, 0))
    for i in range(7): b.dome(o(TAU * (i + .25) / 7, .006, .045), d, .036, .026, dk(BR, .18), seg=5, sink=0)
    for s in (-1, 1):                 # side ports, looking a little forward
        q = Vector((s, -.30, .10)).normalized(); p = c + q * (R_ - .01); e, f, _ = frame(q); b.tube([p + (e * math.cos(TAU * i / 9) + f * math.sin(TAU * i / 9)) * .125 + q * .012 for i in range(10)], .040, BR, seg=4, per=1, up=q, caps=(0, 0)); b.dome(p, q, .11, .035, ('#24485A', .9), seg=8, top=('#5F97A8', .9), wob=0)
    b.tube([c + pol(.43, TAU * i / 13) + Z * -.365 for i in range(14)], .055, BR, seg=5, per=1, caps=(0, 0)); e = Vector((0, .27, .84)); b.tube([e - Vector((0, .04, .08)), e + Vector((0, .03, .07)), e + Vector((0, .16, .12)), e + Vector((0, .27, .02))], [.085, .080, .072, .070], ('#A8392C', .2), seg=6, per=1); b.dome((0, -.06, .895), (0, -.12, 1), .11, .055, BR, seg=8, wob=0)
    return done(n, b, amp=.012)


@prop('paperBoat')
def paper_boat(n):
    """yesterday's paper. Nothing in it either"""
    b = Bag(n); P1, P2, P3, I1, I2 = ('#F3ECD8', .0), ('#D9CFB6', .0), ('#FBF6E8', .0), ('#4A4A50', .0), ('#8C8A86', .0); f = lambda u: abs(u)
    B = lambda u, s: Vector((.55 * u, .015 + s * .405 * (1 - f(u) ** 2.4), .415 + .20 * u * u)); T = lambda u, s: Vector((.86 * u, .015 + s * .475 * (1 - f(u) ** 1.35), .645 + .235 * f(u) ** 1.5)); I_ = lambda u, s: Vector((.80 * u, .015 + s * .40 * (1 - f(u) ** 1.35), .60 + .235 * f(u) ** 1.5)); K_ = lambda u, s: Vector((.60 * u, .015 + s * .012, .66 + .52 * (1 - f(u)) ** 1.05))
    U_ = [0, .33, .66, 1]
    for s in (-1, 1):
        for q in (-1, 1):
            us = [q * u for u in U_]; us = us if q * s < 0 else us[::-1]
            for lo, hi, c in ((B, T, P1), (T, I_, P2), (I_, K_, P3)): b.loft([[lo(u, s) for u in us], [hi(u, s) for u in us]], [(mix(c[0], '#C9BDA2', .25 * (q * s > 0)), 0)] * 2, closed=False)
    b.loft([[B(u, s) for u, s in L_] for L_ in ([(-1 + i / 4, -1) for i in range(9)] + [(1 - i / 4, 1) for i in range(1, 8)],)] + [[Vector((p.x * .7, .015 + (p.y - .015) * .7, .50)) for p in [B(-1 + i / 4, -1) for i in range(9)] + [B(1 - i / 4, 1) for i in range(1, 8)]]][::-1], [P2, P2], Vector((0, .015, LID)))
    def ink(lo, hi, s, u0, u1, w0, w1, c):
        q = [lo(u, s).lerp(hi(u, s), w) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))]; m = (q[1] - q[0]).cross(q[3] - q[0]).normalized(); m = m if m.y * s > 0 or (abs(m.y) < .1 and m.z > 0) else -m; q = [p + m * .007 for p in q]; b.add(q, [(0, 1, 2, 3) if (q[1] - q[0]).cross(q[3] - q[0]).dot(m) > 0 else (3, 2, 1, 0)], [c] * 4)
    R = b.R
    for s in (-1, 1):                     # headline, columns, a picture of the weather
        for u0, u1 in ((-.30, -.04), (.02, .14), (.18, .34)): ink(I_, K_, s, u0, u1, .56, .66, I1)
        ink(I_, K_, s, -.40, -.10, .12, .44, I2); ink(I_, K_, s, -.33, -.17, .20, .33, P3)
        for c0 in (-.04, .24):
            for k in range(4): ink(I_, K_, s, c0, c0 + .22 - R.uniform(0, .07), .12 + .09 * k, .16 + .09 * k, I2)
        for c0 in (-.62, -.30, .04, .36):
            for k in range(4): ink(B, T, s, c0, c0 + .25 - (R.uniform(.02, .12) if k == 0 else 0), .20 + .17 * k, .28 + .17 * k, I1 if k == 3 and c0 in (-.30, .04) else I2)
    turned_by(b, 0, (-.05, .06, .08)); return done(n, b, amp=.012)


@prop('kelpWig')
def kelp_wig(n):
    """glossy and heavy, with a fringe, and still faintly damp. It is tied up on top by its own root"""
    b = Bag(n); K1, K2, K3 = '#8A5A1A', '#C8922E', '#4E3110'; R = b.R; G = .72; turn(b, [(.36, .44), (.415, .40), (.425, .52), (.385, .65), (.26, .745), (.12, .785)], (K3, .4), S=11, top=.79, bot=LID)
    env = lambda a, z, l=0.0: Vector((0, .015, z)) + pol(1, a) * (float(np.interp(z, (-.4, .1, .42, .55, .66, .74, .80), (.66, .56, .475, .465, .42, .32, .08))) + l)
    k = 13
    for i in range(k):
        a = TAU * (i + .5) / k - math.pi / 2 + R.uniform(-.06, .06); fr = -math.sin(a) > .72; c = grad([K1, K2, K1, K2, K1] if i % 2 else [K1, K1, K2, K1, K2], G)
        if fr: continue
        l = -.02 - R.uniform(0, .12) - .12 * max(0, math.sin(a)); sw = R.uniform(-.10, .10); zs = (.79, .68, .50, .30, .12, l); q = [env(a + sw * t / 4 + .05 * math.sin(t * 2.2 + i), z, .016 * (i % 2)) for t, z in enumerate(zs)]; q[-1] += pol(.06, a)
        strap(b, q, [.05, .125, .150, .125, .135, .085], c, up=pol(1, a, .5), ruff=.030, rf=2.4, flat=.22, caps=(0, 1), tip=.5)
    for i, (x, zc, w) in enumerate(((-.40, .30, .085), (-.24, .41, .085), (-.06, .425, .095), (.13, .415, .090), (.29, .40, .080), (.42, .27, .085))):      # the fringe, combed across
        a = math.asin(max(-1, min(1, x / .46))) - math.pi / 2; q = [env(a * .4 - math.pi / 2 * .6 + .15, .79, .01), env(a + .10, .69, .012), env(a + .05, .56, .008), env(a - .05, zc + .02, -.040)]; strap(b, q, [.05, w * 1.1, w * 1.2, w * .75], grad([K1, K2, K1, K2], G), up=(0, -1, .8), flat=.24, caps=(0, 1), tip=.45)
    ball(b, (0, .02, .83), (.125, .12, .085), (K1, G), S=7, K=4, rough=.10, top=(K2, G))
    for i in range(6): a = TAU * i / 6 + .3; d = pol(1, a); l = R.uniform(.8, 1.15); b.tube([Vector((0, .02, .86)) + d * .05, Vector((0, .02, .96)) + d * .11 * l, Vector((0, .02, .90)) + d * .22 * l], [.046, .042, .026], (K2 if i % 2 else K1, G), seg=5, per=1, caps=(0, 1))
    return done(n, b)


@prop('saucepan')
def saucepan(n):
    """enamel, chipped, worn upside down with the handle out to one side"""
    b = Bag(n); E1, E2, IR = ('#3F86B8', .7), ('#7DB6D6', .7), ('#23303E', .5); S = 20
    turn(b, [(.41, .48), (.440, .42), (.478, .405), (.498, .430), (.470, .465), (.474, .60), (.474, .775), (.450, .825), (.395, .850), (.330, .857), (.320, .853), (.20, .862)], [IR, IR, IR, IR, E1, E1, E1, E2, E2, E2, dk(E1, .15), E2], S=S, top=.866, bot=LID, cb=E2)
    h = Vector((1, -.34, 0)).normalized(); w = h.cross(Z); p = Vector((0, .015, .60)); st = [(.44, .60, .060, .085), (.56, .635, .052, .045), (.72, .675, .062, .034), (.95, .725, .078, .036), (1.08, .750, .070, .034)]; limb(b, [(h * x + Vector((0, .015, z)), wd, ht) for x, z, wd, ht in st], lambda i, a: E1 if i < 4 else IR, S=7, X_=-w, a=False)
    q = h * 1.02 + Vector((0, .015, .772)); b.dome(q, Z, .034, .006, ('#1C2A36', .3), seg=6, sink=0); [b.dome(h * .47 + w * s * .055 + Vector((0, .015, .66)), h + Z * .4, .024, .02, ('#D6DEE2', .7), seg=5) for s in (-1, 1)]
    sk = skin(b); R = b.R
    for i in range(9):                       # white flecks thrown on by the maker
        a, z = R.uniform(0, TAU), R.uniform(.50, .76); d = pol(1, a); t = sk.cast(Vector((0, .015, z)) + d * 2, -d); t and b.dome(t[0], t[1], R.uniform(.018, .030), .005, ('#EAF3F4', .6), seg=5, sink=.0)
    for i in range(6): a, r = R.uniform(0, TAU), R.uniform(.08, .28); b.dome(Vector((0, .015, .860)) + pol(r, a), Z, R.uniform(.018, .030), .005, ('#EAF3F4', .6), seg=5, sink=0)
    for a, z, r in ((-1.9, .52, .055), (-.9, .79, .045)): d = pol(1, a); t = sk.cast(Vector((0, .015, z)) + d * 2, -d); b.pad(sk, t[0], t[1], r, IR, h=.006, seg=7)
    turned_by(b, 0, (-.08, -.07, 0)); return done(n, b)


@prop('nightcap')
def nightcap(n):
    """pale blue, with stars. The tip comes round to see what is going on"""
    b = Bag(n); B1, B2, W, ST = ('#A9CCE8', .0), ('#7FA8CF', .0), ('#FBF6EA', 0), ('#F6C63E', .4)
    P = [(0, .015, .46), (0, .03, .66), (-.05, .06, .87), (-.23, .05, 1.02), (-.46, -.05, .96), (-.60, -.22, .72), (-.60, -.36, .40), (-.565, -.415, .12)]; R_ = [.415, .400, .330, .250, .195, .150, .108, .055]
    hose(b, P, R_, [(0, B1)], S=14, start=13); sk = skin(b)
    turn(b, [(.35, .47), (.42, .40), (.485, .430), (.492, .50), (.44, .545), (.39, .54)], [dk(W), W, W, W, W, dk(W)], S=16, bot=LID, mod=lambda a, j, i, r, z: (r * (1 + .035 * (-1) ** j), z))
    for c, d, r in (((-.02, -.40, .72), (-.15, -1, .45), .095), ((.27, -.20, .80), (.9, -.7, .7), .085), ((-.10, .0, 1.2), (.1, -.35, 1), .090), ((-.36, -.12, 1.12), (.1, -.6, 1), .080), ((-.62, -.36, .72), (-.2, -1, .4), .075), ((-.60, -.55, .40), (0, -1, .1), .058), ((.22, .40, .78), (.5, 1, .5), .09), ((-.30, .36, .92), (-.4, 1, .5), .09), ((-.78, -.02, .82), (-1, .1, .4), .07)):
        d = Vector(d).normalized(); t = sk.cast(Vector(c) + d * .6, -d)
        if t: stamp(b, on(t[0], t[1], b.R.uniform(-.3, .3)), star2(r, r * .46), ST, h=.030, w=.010)
    q = Vector((-.555, -.43, .03)); ball(b, q, .095, W, S=8, K=4, rough=.10); return done(n, b)


@prop('thriftCrown')
def thrift_crown(n):
    """sea thrift, picked with leave, on a ring of its own leaves"""
    b = Bag(n); R = b.R; PK = ['#EE6FA0', '#F59DBE', '#D9548A', '#F28C98', '#C76BB4']; GR = ['#6F9A3E', '#8FB554', '#4F7A36']
    c = lambda a, r=.405, h=0: Vector((r * math.cos(a), .015 + r * .95 * math.sin(a), .505 - .06 * math.sin(a) + h)); b.tube([c(TAU * i / 13) for i in range(14)], .055, (GR[2], .1), seg=4, per=1, caps=(0, 0)); N = 10
    for i in range(N):
        a = TAU * (i + R.uniform(-.10, .10)) / N - math.pi / 2 + .31; q = (.165, .125, .145)[i % 3] * R.uniform(.95, 1.05); d = (pol(.80, a) + Z * R.uniform(.60, .95)).normalized(); p = c(a, .405, .040); C_ = PK[i % 5]; u, v, _ = frame(d, R.uniform(0, 6)); S = 10
        rg = lambda r, h, w, o=0: [p + (u * math.cos(TAU * (j + o) / S) + v * math.sin(TAU * (j + o) / S)) * r * q * (1 + w * (-1) ** j) + d * h * q for j in range(S)]; two = lambda c1, c2: [((c1 if j % 2 else c2), .1) for j in range(S)]
        b.loft([rg(.55, -.05, 0), rg(1.0, .35, .10), rg(.80, .82, -.13, .3), rg(.36, 1.08, .20, .6)], [dk((C_, .1), .45), two(mix(C_, '#7A1E50', .25), C_), two(C_, mix(C_, '#FFF0F2', .45)), two(mix(C_, '#FFF0F2', .55), C_)], None, p + d * q * 1.12, cb=lt((C_, .1), .7))
        for k in (-1, 1):
            e = a + k * TAU / N * .5; t = c(e, .42 if k > 0 else .37, .02); o = (pol(k, e + .3) + Z * R.uniform(.2, .9)).normalized(); s = o.cross(Z).normalized() * .050; l = R.uniform(.15, .20); g = (GR[(i + k) % 3], .2); b.add([t - s, t + s, t + o * l + Z * .02, t + o * l * .5 + Z * .045 + pol(.012, e)], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)], [g, g, lt(g, .2), g])
    return done(n, b)


@prop('lampHat')
def lamp_hat(n):
    """a leather band and a brass lamp, for going down to look at things"""
    b = Bag(n); g = lantern(n, 2.0); L1, L2, BR, BD = ('#7A4426', .25), ('#B06E40', .2), ('#F5C24E', .75), ('#A8742A', .6); e = .006
    turn(b, [(.36, .47), (.385, .402), (.408, .415), (.402, .462), (.396, .462 + e), (.378, .520), (.350, .530), (.28, .505)], [dk(L1), dk(L1), L2, L2, L1, L1, L2, dk(L2, .2)], S=20)
    A_ = [math.pi * i / 8 for i in range(9)]; b.tube([Vector((.04 * math.sin(a), .015 - .352 * math.cos(a), .485 + .215 * math.sin(a) ** .8)) for a in A_], .090, L1, seg=6, per=1, flat=.30, caps=(0, 0)); b.dome((.04, .03, .725), Z, .042, .024, BR, seg=6)
    d = Vector((0, -1, .30)).normalized(); o = Vector((0, -.310, .690)); u, v, _ = frame(d); C_ = lambda r, h, S=14: [o + (u * math.cos(TAU * j / S) + v * math.sin(TAU * j / S)) * r + d * h for j in range(S)]
    b.loft([C_(.100, -.03), C_(.135, .0), C_(.140, .085), C_(.205, .150), C_(.228, .162), C_(.216, .195), C_(.172, .172)], [BD, BD, BR, BR, BR, lt(BR, .3), BD], o - d * .06, None); g.loft([C_(.180, .170), C_(.100, .190)], [('#FFC65A', 0), ('#FFE9A8', 0)], None, o + d * .198, cb=('#FFF8DC', 0))
    b.tube([o + Vector((0, .02, .10)), o + Vector((0, .01, .200)), o + Vector((0, .01, .245))], [.070, .062, .036], BD, seg=7, per=1, tip=.5); b.tube([o + Vector((.12, 0, -.02)), o + Vector((.19, .02, -.01)), o + Vector((.21, .02, .06))], [.026, .026, .034], BD, seg=5, per=1)      # the filler cap and the tap
    return done(n, b, g)


@prop('turnipHat')
def turnip_hat(n):
    """a turnip, hollowed and carved and lit, as turnips should be"""
    b = Bag(n); g = lantern(n, 1.7); T0, T1, T2, GR = ('#F3E6C0', .3), ('#C878A4', .3), ('#8B3F7E', .3), ('#6F9A3C', .2); S = 18
    turn(b, [(.35, .48), (.42, .41), (.515, .47), (.595, .60), (.605, .75), (.545, .89), (.39, .985), (.18, 1.02)], [dk(T0, .4), dk(T0, .15), T0, T0, lambda j, a, i: (mix(T0[0], T1[0], .55 + .35 * math.sin(j * 2.1)), .3), T1, T2, T2], S=S, top=1.02, bot=LID, mod=lambda a, j, i, r, z: (r * (1 + .025 * math.sin(a * 5 + 1)), z))
    for i, (a, l, k) in enumerate(((.3, .22, .5), (1.6, .27, .4), (2.9, .20, .6), (4.2, .30, .35), (5.4, .18, .7))): p = Vector((0, .015, 1.0)); q = pol(.05, a); b.tube([p + q, p + q * 1.8 + Z * l * .6, p + q * (2.2 + 2.2 * k) + Z * l], [.050, .038, .034], lambda t: (mix(T1[0], GR[0], t * 1.8), .2), seg=5, per=1, tip=.25)
    p = Vector((-.03, -.03, 1.27)); s = Vector((.3, -.1, 0)); b.add([p, p + Vector((-.10, -.10, .10)), p + Vector((-.24, -.16, .06)), p + Vector((-.12, -.20, .0)), p + Vector((-.13, -.12, .06)), p + Vector((-.13, -.14, .0))], [(0, 3, 4), (3, 2, 4), (2, 1, 4), (1, 0, 4), (0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 0, 5)], [GR] * 6)
    sk = skin(b); d = Vector((0, -1, .22)).normalized(); up = Vector((0, d.z, -d.y)); o = Vector((0, .0, .70))
    def carve(P, F, k0):
        """F: triangles and quads of P, each cut finer so the light lies on the curve"""
        m = sum((Vector((x, y, 0)) for x, y in P), Vector()) / len(P); V, G_ = [], []
        for f in F:
            q = [Vector((*P[i], 0)) for i in f]; q = q if len(q) == 4 else [q[0], q[1], q[2], q[2]]; k = len(V); V += [q[0].lerp(q[1], u / 2).lerp(q[3].lerp(q[2], u / 2), v / 2) for v in range(3) for u in range(3)]; G_ += [(k + v * 3 + u, k + v * 3 + u + 1, k + v * 3 + u + 4, k + v * 3 + u + 3) for v in range(2) for u in range(2)]
        for bag, e, w, c in ((b, k0, .010, 0), (g, 0, .021, 1)):
            W = [];
            for p in V: t = (p - m); t = p + (t.normalized() * e if t.length > .001 else t); h = sk.cast(o + X * t.x + up * t.y + d * 3, -d); W.append(h[0] + h[1] * w)
            bag.add(W, G_, [('#5E2A2E', 0) if not c else (mix('#FFE58E', '#FF9428', max(0, min(1, .5 + 3 * (p.y - m.y)))), 0) for p in V])
    for s in (-1, 1): carve([(s * .070, .045), (s * .285, .100), (s * .175, .270)], [(0, 1, 2) if s > 0 else (1, 0, 2)], .024)
    N = 6; xs = [-.31 + .62 * i / N for i in range(N + 1)]; lo = lambda x: -.175 + 1.25 * x * x; carve([(x, lo(x) + (.155 if i % 2 else .085) * (1 - (x / .32) ** 2) ** .5) for i, x in enumerate(xs)] + [(x, lo(x) - .012 * (i % 2)) for i, x in enumerate(xs)], [(N + 1 + i, N + 2 + i, i + 1, i) for i in range(N)], .022)
    warm(b, o + d * .60 + up * .03, .36, .30); turned_by(b, 0, (-.06, .05, 0)); turned_by(g, 0, (-.06, .05, 0)); return done(n, b, g)


@prop('starBeret')
def star_beret(n):
    """moss green, and something orange has made itself at home"""
    b = Bag(n); M1, M2, O1, O2 = ('#7F9440', 0), ('#A3B659', 0), ('#F0803A', .2), ('#FFC48A', .2); S = 18
    turn(b, [(.35, .49), (.415, .415), (.435, .43), (.435, .475), (.550, .515), (.635, .575), (.655, .64), (.615, .705), (.47, .755), (.22, .775)], [dk(M1), dk(M1), M2, dk(M1), dk(M1, .15), M1, M1, M1, M1, M1], S=S, top=.775, bot=LID, mod=lambda a, j, i, r, z: (r * (1 + .022 * math.sin(a * 7) * (i > 4)), z))
    for i in range(len(b.V)): v = b.V[i]; k = sm(.47, .62, v.z); b.V[i] = v + Vector((.10 * k, .03 * k, -.07 * k * (v.x + .1) - .03 * k * v.y))
    sk = skin(b); c = Vector((.07, -.03, 0)); R = b.R
    for i in range(5):
        a = TAU * i / 5 - math.pi / 2 + .22 + R.uniform(-.08, .08); P = []
        for r in (.0, .16, .31, .44): h, m = sk.down(c.x + r * math.cos(a), c.y + r * math.sin(a)); P.append(h + m * (.055 if r < .4 else .075))
        b.tube(P, [.125, .118, .092, .050], O1, seg=6, per=1, flat=.66, tip=.8, caps=(0, 1))
        for r, q in ((.13, .024), (.25, .022), (.36, .018)): h, m = sk.down(c.x + r * math.cos(a), c.y + r * math.sin(a)); b.dome(h + m * (.055 + .072 - .05 * (r > .3)), m, q, .018, O2, seg=5, sink=.01)
    h, m = sk.down(c.x, c.y); b.dome(h + m * .10, m, .135, .055, O1, seg=8); b.dome(h + m * .15, m, .03, .018, O2, seg=5)
    return done(n, b)


@prop('lighthouseHat')
def lighthouse_hat(n):
    """a lighthouse, knitted cap by way of a rock"""
    b = Bag(n); g = lantern(n, 2.2); N1, N2, W, R1 = ('#2F5F74', 0), ('#F1E6CC', 0), ('#FBF5E6', .2), ('#D8382C', .2); e = .005
    knit(b, [(.35, .48), (.42, .41), (.475, .43), (.480, .505), (.440, .545), (.435, .55), (.405, .635), (.32, .705), (.19, .735)], [dk(N2), N2, N2, N2, dk(N2), N1, N1, N1, N1], N=10, deep=.055, zig=.006, top=.74, bot=LID)
    R = b.R; [b.dome(Vector((0, .015, .705 - .02 * (i % 2))) + pol(.20 + .02 * (i % 2), TAU * i / 6), pol(.6, TAU * i / 6, 1), R.uniform(.075, .10), .075, (['#8C9094', '#6E767C', '#A7A496'][i % 3], .1), seg=5) for i in range(6)]
    r = lambda z: .185 - .085 * (z - .72) / .52; zs = [.72, .85, .85 + e, .98, .98 + e, 1.11, 1.11 + e, 1.22]; cs = [W, W, R1, R1, W, W, R1, R1]; turn(b, [(r(z), z) for z in zs] + [(.150, 1.225), (.155, 1.262), (.085, 1.268)], cs + [('#3C4A54', .3)] * 3, S=12, sq=(1, 1))
    turn(g, [(.082, 1.262), (.088, 1.33), (.080, 1.392)], [('#FFC85C', 0), ('#FFF2B8', 0), ('#FFC85C', 0)], S=10, sq=(1, 1)); turn(b, [(.060, 1.385), (.125, 1.385), (.115, 1.405), (.045, 1.485)], [dk(R1), dk(R1, .2), R1, R1], S=10, sq=(1, 1), top=1.495); ball(b, (0, .015, 1.515), .030, ('#3C4A54', .4), S=6, K=3)
    b.tube([(-.03, -.168, .735), (-.03, -.162, .80)], [.040, .038], ('#2F4858', .2), seg=5, per=1, tip=.5); b.dome((.05, -.118, 1.045), (.2, -1, .1), .026, .012, ('#2F4858', .5), seg=5)
    turned_by(b, 0, (-.03, -.05, 0)); turned_by(g, 0, (-.03, -.05, 0)); return done(n, b, g)


@prop('hollyHat')
def holly_hat(n):
    """green wool with a slump in it, and holly for the month"""
    b = Bag(n); G1, W = ('#5FA846', 0), ('#FBF3E2', 0)
    hose(b, [(0, .015, .46), (0, .02, .66), (.02, .06, .86), (.10, .13, 1.03), (.25, .17, 1.10)], [.415, .385, .285, .175, .085], [(0, G1)], S=16, ribs=.06, dark=.22, start=9); ball(b, (.32, .18, 1.09), .10, W, S=8, K=4, rough=.12)
    knit(b, [(.35, .47), (.42, .40), (.480, .425), (.490, .50), (.445, .555), (.39, .55)], [dk(W), W, W, W, W, dk(W)], N=11, deep=.075, zig=0, bot=LID)
    def leaf(p, d, up, l, w):
        p, d = Vector(p), Vector(d).normalized(); s = d.cross(Vector(up)).normalized(); u = s.cross(d); C_, V_ = ('#12502C', .65), ('#4C9A58', .5); q = lambda t, x, h=0: p + d * l * t + s * w * x + u * (h - .18 * l * (t - .45) ** 2 * 2)
        T = [(0, .12), (.13, .72), (.25, .42), (.42, 1.0), (.55, .52), (.72, .86), (.84, .36)]; b.loft([[q(t, -x, .030), q(t, 0, -.006), q(t, x, .030)] for t, x in T], [[C_, V_, C_]] * len(T), None, q(1.06, 0, .02), closed=False); b.loft([[q(t, x, .018), q(t, 0, -.018), q(t, -x, .018)] for t, x in T], [('#6DB077', .4)] * len(T), None, q(1.06, 0, .01), closed=False)
    o = Vector((-.12, -.430, .685)); leaf(o, (-.95, .20, .30), (-.35, -1, .7), .34, .125); leaf(o + Vector((.02, 0, .02)), (.92, .06, .42), (.1, -1, .7), .36, .130); leaf(o + Vector((0, .03, .02)), (-.08, .32, .95), (0, -1, .45), .30, .115)
    ball(b, o + Vector((-.045, -.055, .015)), .072, ('#E0261E', .8), S=7, K=4, rough=.02); ball(b, o + Vector((.065, -.050, -.015)), .068, ('#C81E1C', .8), S=7, K=4, rough=.02); [b.dome(o + Vector((x, -.115, z_)), (-.2, -1, .6), .012, .006, ('#FFFFFF', .9), seg=4, sink=0) for x, z_ in ((-.055, .045), (.055, .012))]
    return done(n, b)


@prop('cakeHat')
def cake_hat(n):
    """a sponge cake. It is somebody's birthday, or it soon will be"""
    b = Bag(n); g = lantern(n, 1.8); SP, JM, CR_, IC = ('#E9B565', 0), ('#D42A44', .5), ('#FFF6E4', .2), ('#F7A9BE', .45); e = .004; S = 18; R = b.R
    b.loft([[Vector((r * k * math.cos(TAU * j / S), .015 + r * .95 * k * math.sin(TAU * j / S), z + .018 * (j % 2))) for j in range(S) for k in (1.05 if j % 2 else 1,)] for r, z in ((.38, .43), (.520, .418), (.530, .438), (.44, .455))], [dk(CR_), CR_, ('#FFFFFF', .1), CR_], Vector((0, .015, LID)))      # a paper doily
    dr = [R.uniform(.02, .05) if j % 2 else R.uniform(.10, .17) for j in range(S)]
    turn(b, [(.452, .44), (.470, .47), (.468, .575), (.462, .585), (.482, .60), (.480, .622), (.460, .635), (.468, .645), (.468, .80)], [dk(SP, .2), SP, SP, CR_, CR_, JM, JM, SP, SP], S=S)
    turn(b, [(.476, .80), (.500, .80), (.496, .845), (.440, .885), (.24, .895)], [dk(IC, .2), IC, IC, IC, lt(IC, .2)], S=S, top=.895, mod=lambda a, j, i, r, z: (r, z - dr[j] * (i < 2) - .4 * dr[j] * (i == 2)))
    for i in range(6): a = TAU * i / 6 + .3; p = Vector((0, .015, .885)) + pol(.335, a); ball(b, p + Z * .03, (.072, .072, .060), CR_ if i % 2 else JM, S=6, K=3, rough=.04, top=lt(CR_ if i % 2 else JM, .3))
    e_ = .004; cs = ['#FFFFFF', '#6FB7D6']; zs = []; [zs.extend([(.88 + .055 * k, cs[k % 2]), (.88 + .055 * (k + 1) - e_, cs[k % 2])]) for k in range(4)]; turn(b, [(.042, z) for z, _ in zs], [(c, .4) for _, c in zs], S=7, sq=(1, 1), top=1.115, cb=('#FFFFFF', .4))
    b.tube([(0, .015, 1.10), (.004, .015, 1.145)], .010, (INK, 0), seg=3, per=1); fly(g, (0, .015, 1.150), .055, .19, lean=(.02, 0)); turned_by(b, 0, (-.18, .05, 0)); turned_by(g, 0, (-.18, .05, 0)); return done(n, b, g)


HATS = tuple(REG)


# ================================================================ round the neck
def coat():
    """the front of the keeper: at(x, z, lift) -> a point that far off the coat"""
    sk = Skin(STAND['neck'][:-1]) if STAND else None
    def at(x, z, l=0.0):
        h = sk.cast((x, -2, z), (0, 1, 0)); return h[0] + (h[1] * .6 + Vector((0, -.4, 0))) * l if h else Vector((x, -.3 - l, z))
    return at
def collar(b, th, col, z=.945, r=(.24, .22), n=14, seg=6, wob=.02, flat=1.0, y=0.0): b.tube([Vector((r[0] * math.sin(TAU * i / n), y - r[1] * math.cos(TAU * i / n), z + wob * math.sin(i * TAU / n * 3))) for i in range(n + 1)], th, col, seg=seg, per=1, caps=(0, 0), flat=flat, up=Z)


def tail(b, P, w, th, bands, fringe=None, side=X):
    """a flat knitted length hanging down the front. bands: [(from t, spec)]"""
    Q = pinned(P, 4); n = len(Q); cs = lambda t: cg([c for e, c in bands if e <= t + 1e-6][-1]); ts = sorted({0, 1} | {e - .004 for e, _ in bands[1:]} | {e + .004 for e, _ in bands[1:]}); R_, C_ = [], []
    for t in ts:
        f = t * (n - 1); i = min(n - 2, int(f)); p = Q[i].lerp(Q[i + 1], f - i); T = (Q[i + 1] - Q[i]).normalized(); s = (side - T * side.dot(T)).normalized(); m = T.cross(s).normalized(); m = m if m.y < 0 else -m; k = w * (.80 + .20 * sm(0, .3, t)); R_.append([p - s * k, p - s * k * .6 + m * th, p + s * k * .6 + m * th, p + s * k, p - m * th * .6]); C_.append([cs(t)] * 4 + [dk(cs(t))])
    b.loft([r[::-1] for r in R_], [c[::-1] for c in C_], R_[0][0].lerp(R_[0][3], .5), R_[-1][0].lerp(R_[-1][3], .5))
    if fringe:
        for k in range(4): p = R_[-1][0].lerp(R_[-1][3], .1 + .27 * k); d = (Q[-1] - Q[-2]).normalized(); b.tube([p - d * .01, p + d * .075 + s * .012 * (k - 1.5)], [.028, .022], fringe, seg=3, per=1, caps=(0, 1))


@prop('scarfStripe')
def scarf_stripe(n):
    """long enough for two people, and worn by one"""
    b = Bag(n); C1, C2, C3 = ('#E7A92F', 0), ('#33567A', 0), ('#F6EBD2', 0); at = coat(); cyc = [C1, C2, C1, C3]
    P = lambda t: Vector((.245 * math.sin(TAU * t), -.225 * math.cos(TAU * t), .945 + .02 * math.sin(TAU * t * 3))); rings, cc = [], []; K_ = 8
    for k in range(K_):
        for t in ((k + .02) / K_, (k + .98) / K_): d = pol(1, TAU * t - math.pi / 2); p = P(t); rings.append([p + (d * math.cos(TAU * j / 5 + .6) + Z * math.sin(TAU * j / 5 + .6)) * .098 for j in range(5)]); cc.append(cyc[k % 4])
    rings.append(rings[0]); cc.append(cyc[3]); b.loft([r[::-1] for r in rings], cc)
    bands = lambda k: [(i / k, cyc[(i + 1) % 4]) for i in range(k)]; tail(b, [at(.075, .90, .10), at(.12, .76, .055), at(.135, .56, .050), at(.125, .32, .060)], .098, .042, bands(5), C2); tail(b, [at(-.03, .90, .11), at(-.07, .78, .060), at(-.10, .64, .050), at(-.115, .52, .055)], .095, .042, bands(3), C1)
    ball(b, at(.03, .905, .115), (.105, .085, .095), C1, S=7, K=3); return done(n, b, amp=.012)


@prop('bowTie')
def bow_tie(n):
    """for occasions, and for making them"""
    b = Bag(n); C1, C2, D = ('#D8382F', .15), ('#A3241F', .15), ('#FFF3DA', .1); at = coat(); collar(b, .040, ('#F6EFE0', .1), z=.935, r=(.215, .205), n=12, seg=5, wob=.006); p = at(0, .885, .10); o = on(p, (0, -1, .28))
    for s in (-1, 1):
        prof = [(.02, .050, .05), (.10, .095, .085), (.22, .150, .10), (.315, .165, .070), (.335, .150, .030)]; R_ = [[o(s * x, h * math.sin(TAU * j / 8) + .02 * x * s, d * math.cos(TAU * j / 8) * (.8 if math.cos(TAU * j / 8) > 0 else .35)) for j in range(8)] for x, h, d in prof]; b.loft(R_ if s < 0 else [r[::-1] for r in R_], [[C2 if j in (0,) and i < 3 else C1 for j in range(8)] for i in range(5)], None, o(s * .325, .008 * s, 0), cb=C2)
    sk = skin(b)
    for x, y, r in ((.13, .035, .026), (.23, .085, .030), (.24, -.050, .030), (.30, .025, .026), (.15, -.060, .022)):
        for s in (-1, 1): h = sk.cast(o(s * x, y * (1 if s > 0 else -.9), 1), o(0, 0, 0) - o(0, 0, 1)); h and b.dome(h[0], h[1], r, .008, D, seg=6, sink=0)
    ball(b, o(0, 0, .055), (.062, .058, .075), C2, S=7, K=4, rough=.05); return done(n, b, amp=.012)


@prop('beads')
def beads(n):
    """whelks and bottle glass, strung in the order they were found"""
    b = Bag(n); at = coat(); GL = ['#2FA08A', '#F2B233', '#3F86C4', '#DC4F38', '#7CC9A0', '#A97BCB']
    fr = [at(x, z, .055) for x, z in ((-.225, .885), (-.205, .77), (-.135, .67), (0, .62), (.135, .67), (.205, .77), (.225, .885))]; bk = [Vector((.255 * math.sin(t), -.235 * math.cos(t), .955)) for t in (2.0, 3.14, 4.28)]; L_ = fr + bk + [fr[0]]; b.tube(L_, .016, ('#6B4A34', .1), seg=3, per=1, caps=(0, 0))
    seg = [0]; [seg.append(seg[-1] + (q - p).length) for p, q in zip(L_, L_[1:])]; T = sum((q - p).length for p, q in zip(fr, fr[1:])) * 1.02; k = 11
    for i in range(k + 1):
        s = T * i / k; j = max(j for j in range(len(seg) - 1) if seg[j] <= s); p = L_[j].lerp(L_[j + 1], (s - seg[j]) / (seg[j + 1] - seg[j]))
        if abs(p.x) > .11: r = .066 if i % 2 else .055; ball(b, p, r, (GL[i % 6], .8), S=6, K=3, rough=.02, top=lt((GL[i % 6], .8), .3))
    for x, z, s in ((-.082, .605, -1), (.088, .605, 1), (0, .565, 1)):       # three small whelks in front
        p = at(x, z, .07); a = Vector((s * .25 * (x != 0), -.12, -1)).normalized(); u, v, _ = frame(a); l = .19 if x == 0 else .155; pr = [(.030, -.15), (.066, .10), (.050, .26), (.056, .38), (.032, .60), (.034, .70)]; b.loft([[p + a * l * h + (u * math.cos(TAU * j / 6) + v * math.sin(TAU * j / 6)) * r * l / .15 for j in range(6)] for r, h in pr], [('#F4DDB4', .4), ('#F4DDB4', .4), ('#A8623A', .4), ('#F4DDB4', .4), ('#A8623A', .4), ('#F4DDB4', .4)], None, p + a * l)
    return done(n, b, amp=.008)


@prop('kerchief')
def kerchief(n):
    """red with white spots, knotted behind"""
    b = Bag(n); C1, C2, W = ('#D5362D', .05), ('#9C1F1E', .05), ('#FFF4E0', .05); at = coat(); collar(b, [.075, .070, .066, .060, .056, .052, .050, .050, .052, .056, .060, .066, .070, .075, .075], C1, z=.935, r=(.235, .215), wob=.012, seg=5)
    V = (0, .16, .34, .54, .76, 1); U_ = [-1, -.6, -.2, .2, .6, 1]; f = lambda u, v: at(u * .205 * (1 - v) ** .80, .915 - .385 * v, .080 - .040 * v + .018 * math.cos(u * 6) * (1 - v)); b.loft([[f(u, v) for u in U_] for v in V[::-1]], [C1] * 6, closed=False); b.loft([[f(u, v) + Vector((0, .028, -.012)) for u in U_[::-1]] for v in V[::-1]], [C2] * 6, closed=False)
    for u, v in ((0, .30), (-.55, .16), (.55, .16), (-.30, .46), (.33, .48), (0, .66)): p = f(u, v); m = (f(u + .05, v) - f(u - .05, v)).cross(f(u, v - .03) - f(u, v + .03)).normalized(); b.dome(p, m, .036 - .008 * v, .012, W, seg=6, sink=.0, wob=.05)
    for t in (1.35, -1.4, -2.1): d = pol(1, t - math.pi / 2); b.dome(Vector((.235 * d.x, .215 * d.y, .945)) + d * .055 + Z * .022, d + Z * .7, .026, .010, W, seg=6, sink=0)
    k = Vector((0, .285, .935)); ball(b, k, (.068, .058, .062), C2, S=6, K=3)
    for s in (-1, 1): press(b, on(k + Vector((s * .02, .02, 0)), (s * .25, 1, .15), 0), [(-s * .0, .03), (-s * .19, .045), (-s * .24, -.09), (-s * .10, -.10), (0, -.03)], .022, C1, puff=.012)
    return done(n, b, amp=.012)


@prop('kelpBoa')
def kelp_boa(n):
    """glossy, frilled, and nobody dares say anything"""
    b = Bag(n); K1, K2, K3 = '#7A5418', '#B98A2A', '#4E3512'; G = .65; at = coat(); R = b.R
    P = [at(-.15, .30, .06), at(-.215, .50, .07), at(-.20, .72, .08), Vector((-.235, -.17, .93)), Vector((-.275, .05, .99)), Vector((-.13, .24, 1.0)), Vector((.13, .24, 1.0)), Vector((.275, .05, .99)), Vector((.235, -.17, .93)), at(.18, .74, .08), at(.185, .58, .07), at(.13, .42, .06)]
    Q = pinned(P, 2); m = len(Q); rings, cc, bk, bc = [], [], [], []
    for i, p in enumerate(Q):
        T = (Q[min(m - 1, i + 1)] - Q[max(0, i - 1)]).normalized(); t = min(i, m - 1 - i) / 6; o = Vector((0, -1, .2)).lerp((Vector((p.x, p.y, 0)).normalized() + Z * .9), sm(.7, 1.3, t)); o = (o - T * o.dot(T)).normalized(); s = o.cross(T); w = .135 * (1 - .40 * (i in (0, m - 1))); z = .055 * (-1) ** i
        rings.append([p - s * w * 1.1 + o * (.045 + z), p - s * w * .45 + o * .055, p + o * .090, p + s * w * .45 + o * .055, p + s * w * 1.1 + o * (.045 - z)]); cc.append([(K2, G), (K1, G), (mix(K1, K2, .55), G), (K1, G), (K2, G)]); bk.append([p + s * w * 1.1 + o * (.040 - z), p - o * .035, p - s * w * 1.1 + o * (.040 + z)]); bc.append([(K3, .4)] * 3)
    e0, e1 = Q[0] + (Q[0] - Q[1]).normalized() * .11, Q[-1] + (Q[-1] - Q[-2]).normalized() * .11; b.loft([r[::-1] for r in rings], [c[::-1] for c in cc], e0, e1, (K2, G), (K2, G), closed=False); b.loft([r[::-1] for r in bk], bc, e0, e1, closed=False)
    for i, k in ((2, 1), (4, -1), (m - 4, 1), (m - 6, -1)): ball(b, Q[i] + Vector((.045 * k, -.095, .02)), (.040, .040, .050), ('#E8B548', .8), S=6, K=3)
    return done(n, b, amp=.012)


@prop('whistle')
def whistle(n):
    """brass, on a red cord. It has only been blown once"""
    b = Bag(n); BR, BD, C_ = ('#F2BE45', .8), ('#8E5E1C', .4), ('#C93A2E', .1); at = coat(); fr = [at(x, z, .040) for x, z in ((-.225, .885), (-.17, .79), (-.085, .70), (0, .655), (.085, .70), (.17, .79), (.225, .885))]; bk = [Vector((.250 * math.sin(t), -.230 * math.cos(t), .950)) for t in (1.75, 2.45, 3.14, 3.84, 4.54)]; b.tube(fr + bk + [fr[0]], .026, lambda t: (mix(C_[0], '#F3D9B0', .55 * (int(t * 34 + .5) % 2)), .1), seg=5, per=2, caps=(0, 0))
    o = on(at(0, .535, .095), (0, -1, .12), -.12); S = 10; dr = lambda r, w: [o(-.055 + r * math.cos(TAU * j / S), r * math.sin(TAU * j / S), w) for j in range(S)]; b.loft([dr(.082, -.052), dr(.098, -.040), dr(.098, .040), dr(.082, .056)], [BD, BR, BR, BR], None, o(-.055, 0, .058), cb=lt(BR, .3)); b.dome(o(-.055, 0, .056), o(0, 0, 1) - o(0, 0, 0), .040, .012, BD, seg=7, sink=0, wob=0)
    bx = lambda x, y0, y1, w: [o(x, y0, -w), o(x, y0, w), o(x, y1, w), o(x, y1, -w)]; b.loft([bx(-.06, .018, .098, .044), bx(.06, .022, .096, .042), bx(.165, .030, .088, .038), bx(.172, .036, .082, .030)], [BR, BR, BR, BD], None, o(.174, .059, 0), cb=BD); b.add([o(.0, .099, -.034), o(.045, .098, -.034), o(.045, .098, .034), o(.0, .099, .034)], [(3, 2, 1, 0)], [('#3A2412', 0)] * 4)
    b.tube([o(-.10, .070, 0), o(-.115, .115, 0), o(-.06, .150, 0), o(-.01, .120, 0), o(-.02, .085, 0)], .014, BD, seg=4, per=1, caps=(0, 0)); return done(n, b, amp=.008)


@prop('ruff')
def ruff(n):
    """white, pleated, starched. Soup is out of the question"""
    b = Bag(n); W, W2, D = ('#FFFDF6', .05), ('#E8E4DE', .05), ('#B8B6BE', .05); K_ = 17; S = 4 * K_; c = Vector((0, .0, .965)); w = lambda r: .058 * sm(.18, .34, r)
    ring_ = lambda r, dz, e=0: [c + Vector((q * math.cos(a), q * .95 * math.sin(a), dz + w(r) * math.sin(a * K_) * 1.25 + .035 * math.sin(a) + .03 * (r - .3))) for j in range(S) for a in (TAU * j / S,) for q in (r * (1 + e * math.cos(a * K_ * 2)),)]
    col = lambda up: [(W if math.sin(TAU * j / S * K_) * up > .5 else W2 if abs(math.sin(TAU * j / S * K_)) < .5 else D) for j in range(S)]
    b.loft([ring_(.20, -.012), ring_(.475, -.014)], [D, col(-1)]) if False else None
    b.loft([ring_(.455, .020), ring_(.19, .012)], [col(1), W2]); b.loft([ring_(.19, -.012), ring_(.455, -.020)], [D, col(-1)]); 
    b.loft([ring_(.455, -.020), ring_(.455, .020)], [col(-1), [W] * S])
    collar(b, .045, W, z=.945, r=(.19, .175), n=10, seg=4, wob=0); return done(n, b, amp=.012)


@prop('medal')
def medal(n):
    """the lid of a tin of herring, awarded for something"""
    b = Bag(n); T1, T2, TD, B1, B2, W = ('#F0C355', .8), ('#FFE59A', .8), ('#A5752A', .6), ('#3A78B0', .1), ('#D5382E', .1), ('#FFF3DC', .1); at = coat(); zc = .505
    def rib(P, w):
        Q = pinned(P, 2); R_ = []
        for i, p in enumerate(Q): T = (Q[min(len(Q) - 1, i + 1)] - Q[max(0, i - 1)]).normalized(); m = Vector((p.x * .9, -.35 if p.y < 0 else p.y * 2, .35)); s = T.cross(m).normalized(); m = s.cross(T).normalized(); R_.append([p + s * w * x + m * .016 for x in (-1, -.32, -.30, .30, .32, 1)] + [p + s * w - m * .01, p - s * w - m * .01])
        b.loft(R_, [[B1, B1, W, W, B2, B2, dk(B2), dk(B1)]] * len(R_))
    p = at(0, .655, .045); rib([p + Vector((-.015, 0, -.01)), at(-.11, .80, .045), Vector((-.235, -.13, .945)), Vector((-.235, .06, .975)), Vector((0, .235, .985)), Vector((.235, .06, .975)), Vector((.235, -.13, .945)), at(.11, .80, .045), p + Vector((.015, 0, -.01))], .062)
    o = on(at(0, zc, .055), (0, -1, .18), .10); N = 18; rg = lambda r, h, k=0: [o(r * (1 + k * (-1) ** j) * math.cos(TAU * j / N), r * (1 + k * (-1) ** j) * math.sin(TAU * j / N), h) for j in range(N)]; b.loft([rg(.150, -.012), rg(.172, .014, .035), rg(.155, .046, .02), rg(.128, .030), rg(.085, .028), rg(.070, .040)], [TD, T1, T2, TD, T1, T2], None, o(0, 0, .042), cb=T1)
    stamp(b, lift(o, r=.1), star2(.075, .034), ('#C8382C', .5), h=.062, w=.043); b.tube([o(-.03, .150, .02), o(-.045, .205, .03), o(0, .235, .035), o(.045, .205, .03), o(.03, .150, .02)], .016, TD, seg=4, per=1, caps=(0, 0)); return done(n, b, amp=.008)


NECK = tuple(k for k in REG if k not in HATS)


# ================================================================ outside the tailor's
DR1, DR2, DR3 = '#D3B98F', '#B4936A', '#8E7250'
def wood(c1=DR1, c2=DR2, f=15): return lambda t: (mix(c1, c2, .5 + .5 * math.sin(t * f)), .12)
def board(b, p, q, w, th, col, R, up=Z):
    """a sawn board from p to q, a little cupped, its ends not square"""
    p, q = Vector(p), Vector(q); d = (q - p).normalized(); s = d.cross(Vector(up)).normalized(); u = s.cross(d); R_, C_ = [], []; ph = R.uniform(0, 6)
    for i in range(6):
        t = i / 5; o = p.lerp(q, t) + u * .014 * math.sin(t * 4 + ph); e = R.uniform(-.05, .05) * (i in (0, 5)); k = 1 + .05 * math.sin(t * 7 + ph); g_ = [mix(col, DR3, R.uniform(.0, .35)) for _ in range(3)]
        R_.append([o + s * w * -.5 * k + d * e, o + s * w * -.46 * k + u * th + d * e, o + u * (th * .82), o + s * w * .46 * k + u * th - d * e, o + s * w * .5 * k - d * e, o - u * th * .2]); C_.append([(mix(col, DR3, .5), .1), (g_[0], .1), (g_[1], .1), (g_[2], .1), (mix(col, DR3, .5), .1), (mix(col, INK, .45), .1)])
    b.loft(R_, C_, p, q, (mix(col, INK, .3), .1), (mix(col, INK, .3), .1))
def lash(b, c, d, r, k=4, w=.032, col='#E9D9B4', n=8):
    """rope wound round a post"""
    u, v, d = frame(d)
    for i in range(k): b.tube([Vector(c) + d * w * 1.7 * (i - (k - 1) / 2) + (u * math.cos(TAU * j / n) + v * math.sin(TAU * j / n)) * r + d * w * .5 * math.sin(TAU * j / n) for j in range(n + 1)], w, (mix(col, '#A98A5C', .3 * (i % 2)), .05), seg=4, per=1, caps=(0, 0))


PEGS = [(-.92, -.60, 1.62), (0, -.61, 1.64), (.91, -.60, 1.61)]; DROP = .66       # tips of the pegs; the inside of a hat is this far above the joint of the head
@prop('pegRail')
def peg_rail(n):
    """three pegs under a bit of roof, and a tin for whatever you think is fair. Hang a hat on `peg1`..`peg3` with no transform: each turns about the place where the head would be"""
    b = Bag(n); R = random.Random(8); PL = '#7FB0A6'
    for s, h in ((-1, 2.52), (1, 2.50)):
        x = 1.36 * s; b.tube([(x + s * .08, .14, .06), (x + s * .01, .12, .55), (x - s * .035, .13, 1.2), (x + s * .02, .12, 1.8), (x, .12, h)], [.125, .100, .095, .090, .085], wood(), seg=7, per=2, grain=.09); b.dome((x - s * .10, .06, .95), (-s, -.6, .2), .045, .03, (DR3, .1), seg=6)
        b.tube([(x - s * .02, .10, 2.02), (x - s * .20, .02, 2.24), (x - s * .40, -.06, 2.46)], [.055, .050, .050], wood(DR2, DR3), seg=5, per=1)      # a crooked brace under the roof
        for k in range(3): a = R.uniform(0, 6) + k * 2.1; bead(b, (x + s * .08 + .17 * math.cos(a), .12 + .15 * math.sin(a), .035), Z, R.uniform(.075, .115), (['#8D9196', '#A79F92', '#6F767C'][k], .15), h=.7, seg=7)
    board(b, (-1.55, .02, 1.56), (1.55, .02, 1.57), .34, .075, PL, R, up=(0, -1, 0)); [lash(b, (s * 1.35, .10, 1.57), Z, .135, k=3, n=7) for s in (-1, 1)]; b.tube([(-1.32, .12, .42), (-.4, .10, .45), (.5, .13, .41), (1.32, .12, .44)], [.050, .058, .052, .050], wood(DR2, DR1, 11), seg=6, per=2, grain=.08)
    [b.dome((x, -.065, z), (0, -1, 0), .024, .014, ('#4E4742', .5), seg=5) for x in (-1.16, -.46, .45, 1.13) for z in (1.64, 1.49)]
    for x, y, z in PEGS: b.dome((x, -.055, z - .055), (0, -1, .1), .105, .045, (DR1, .15), seg=8); b.tube([(x, -.04, z - .060), (x + .01, y * .5, z - .050), (x, y + .05, z - .015)], [.062, .054, .050], wood(DR1, DR2, 9), seg=7, per=1, caps=(0, 0))
    for i, (y, z, w, c) in enumerate(((.33, 2.62, .30, '#C9694A'), (.11, 2.555, .30, '#D98562'), (-.12, 2.48, .30, '#B95A3E'))): board(b, (-1.66 + R.uniform(-.06, .06), y, z + R.uniform(-.015, .015)), (1.66 + R.uniform(-.06, .06), y, z + R.uniform(-.015, .015)), w, .05, c, R, up=(0, -.30, 1))
    b.tube([(-1.50, .46, 2.55), (1.50, .46, 2.56)], .04, wood(DR2, DR3), seg=5, per=1)
    # a tape measure over one end, and the tin on its shelf at the other
    for P in ([(-1.44, .06, 1.755), (-1.45, -.085, 1.735), (-1.42, -.095, 1.50), (-1.40, -.085, 1.12)], [(-1.46, .06, 1.755), (-1.48, -.085, 1.735), (-1.53, -.10, 1.40), (-1.55, -.10, .92)]): tail(b, [Vector(p) for p in P], .052, .014, [(i / 6, ('#FFDD55', .3) if i % 2 else ('#EDB526', .3)) for i in range(6)])
    board(b, (1.40, -.12, .80), (2.02, -.12, .80), .44, .055, DR1, R); b.tube([(1.40, .10, .46), (1.78, -.06, .79)], .045, wood(DR2, DR3), seg=5, per=1); TR, TC, TK = ('#D6402F', .55), ('#FBEBCB', .55), ('#8E2219', .5); o = Vector((1.73, -.13, .855))
    box = lambda x, y, z: [o + Vector((x * math.copysign(abs(math.cos(a)) ** .42, math.cos(a)), y * math.copysign(abs(math.sin(a)) ** .42, math.sin(a)), z)) for a in [TAU * (j + .5) / 12 for j in range(12)]]
    b.loft([box(.215, .145, 0), box(.228, .158, .015), box(.228, .158, .085), box(.228, .158, .090), box(.228, .158, .200), box(.228, .158, .205), box(.228, .158, .275), box(.245, .175, .280), box(.245, .175, .330), box(.225, .155, .350), box(.12, .08, .356)], [TK, TR, TR, TC, TC, TR, TR, ('#F3C04A', .65), ('#F3C04A', .65), ('#FFD975', .65), ('#FFD975', .65)], None, o + Z * .357)
    b.add([o + Vector(v) for v in ((-.105, -.022, .361), (.105, -.022, .361), (.105, .022, .361), (-.105, .022, .361))], [(0, 1, 2, 3)], [('#2A1712', 0)] * 4); b.tube([o + Vector(v) for v in ((-.115, -.034, .356), (.115, -.034, .356), (.115, .034, .356), (-.115, .034, .356), (-.115, -.034, .356))], .013, ('#B98526', .6), seg=4, per=1, caps=(0, 0))
    f = on(o + Vector((0, -.160, .145)), (0, -1, 0)); stamp(b, f, [(-.115, .0), (-.06, .038), (.02, .042), (.075, .010), (.120, .042), (.112, .0), (.120, -.042), (.075, -.010), (.02, -.042), (-.06, -.038)], ('#33708E', .5), h=.020); b.dome(f(-.070, .010, .014), (0, -1, 0), .010, .006, ('#FBEBCB', .6), seg=5, sink=0)
    kn = []
    for i, (x, y, z) in enumerate(PEGS): k = Bag(f'{n}k{i}'); ball(k, (x, y, z - .02), (.088, .080, .088), (DR1, .3), S=9, K=5, rough=.03, axis=(0, -1, .1), top=(mix(DR1, '#FFF3DC', .4), .3)); kn.append(k)
    hand(b, *kn, amp=.030, f=1.3); return A(n, {'body': (None, [b.obj()]), **{f'peg{i + 1}': (Vector((x, y, z - DROP)) * U, [k.obj()]) for i, ((x, y, z), k) in enumerate(zip(PEGS, kn))}})


@prop('mirror')
def mirror(n):
    """to see what you have done to yourself. Driftwood, shells, and the good glass from somebody's wardrobe"""
    b = Bag(n); R = random.Random(5); t0 = .13; c = Vector((0, 0, 1.46)); o = on(c, (0, -1, t0)); RX, RZ = .47, .76; E = lambda a, k=1.0, w=0.0: o(RX * k * math.cos(a), RZ * k * math.sin(a), w)
    N = 24; gl = lambda u, v: (mix(mix('#A9CBD2', '#E6F3F2', sm(-.7, .8, v / RZ)), '#FFFFFF', .75 * (sm(.10, .03, abs(u * .9 + v * .55 - .10)) + .6 * sm(.045, .01, abs(u * .9 + v * .55 + .10)))), .92)
    rows = [k for k in (1.0, .8, .6, .4, .2)]; b.loft([[E(TAU * j / N, k, .015) for j in range(N)] for k in rows], [[gl(RX * k * math.cos(TAU * j / N), RZ * k * math.sin(TAU * j / N)) for j in range(N)] for k in rows], None, o(0, 0, .015), cb=gl(0, 0)); b.loft([[E(-TAU * j / 16, k, -.05) for j in range(16)] for k in (1.02, .4)], [(DR3, .1)] * 2, None, o(0, 0, -.05))
    b.tube([E(TAU * i / N, 1.05) for i in range(N + 1)], .085, lambda t: (mix(DR2, DR3, .5 + .5 * math.sin(t * 40)), .1), seg=6, per=1, up=o(0, 0, 1) - o(0, 0, 0), caps=(0, 0), grain=.08)
    for i in range(15):                       # sticks laid round it, each picked up on a different day
        a = TAU * (i + R.uniform(-.2, .2)) / 15; da = R.uniform(.24, .34); q = [E(a + da * k, 1.10 + R.uniform(-.03, .05) + .03 * (k != 0), .055 + .025 * (i % 2)) for k in (-1, 0, 1)]; b.tube(q, [R.uniform(.030, .040), R.uniform(.044, .056), R.uniform(.026, .038)], wood(*[(DR1, DR2), (DR2, DR3), ('#E3CFA8', DR1)][i % 3], f=8), seg=5, per=1, grain=.08, tip=.4)
    for s in (-1, 1): b.tube([(s * .30, -.02, 1.02), (s * .44, -.10, .55), (s * .56, -.22, .0)], [.070, .072, .080], wood(), seg=7, per=2, grain=.08, tip=.3)
    b.tube([(.02, .12, 1.72), (.0, .42, .9), (-.02, .70, .0)], [.060, .062, .070], wood(DR2, DR3), seg=6, per=2, grain=.08, tip=.3); b.tube([(-.50, -.12, .42), (0, -.13, .47), (.50, -.12, .40)], [.048, .055, .048], wood(DR1, DR3, 9), seg=6, per=2, grain=.08); [lash(b, (s * .455, -.115, .43), (s * .2, -.15, -1), .092, k=2, w=.030, n=7) for s in (-1, 1)]
    def fan(p, r, spin, c1, c2, k=7):         # a scallop
        f = lift(on(p, (0, -1, t0 + .15)), r=spin); A_ = [-1.15 + 2.3 * i / (2 * k) for i in range(2 * k + 1)]; q = lambda a, l, w: f(-l * r * math.sin(a), l * r * math.cos(a), w); b.loft([[q(a, l * (1 + .05 * (i % 2) * (l > .9)), h * r * (1 if i % 2 else .72) * (.55 + .45 * math.cos(a))) for i, a in enumerate(A_)] for l, h in ((1.0, .10), (.72, .38), (.35, .36), (.08, .16))], [[(c1 if i % 2 else c2, .35) for i in range(2 * k + 1)]] * 3 + [[(c2, .3)] * (2 * k + 1)], closed=False); b.loft([[f(-.20 * r, -.06 * r, .05), f(.20 * r, -.06 * r, .05)], [f(-.26 * r, .16 * r, .10), f(.26 * r, .16 * r, .10)]], [(c2, .3)] * 2, closed=False); b.loft([[q(a, 1, 0) for a in A_[::2]]], [(c2, .3)], f(0, .3 * r, -.02), closed=False)
    fan(E(math.pi / 2, 1.06, .12), .30, 0, '#F4A28C', '#D9684E'); fan(E(math.pi / 2 + .42, 1.10, .11), .19, .55, '#F7E2BC', '#D6A468', 6); fan(E(math.pi / 2 - .46, 1.12, .11), .20, -.6, '#C9B4DC', '#8E72B0', 6); fan(E(-2.35, 1.12, .12), .19, 2.2, '#F7E2BC', '#C98250', 6)
    p = E(-.95, 1.12, .13); Q = on(p, (0, -1, t0)); [b.tube([Q(0, 0, .02), Q(.09 * math.cos(a), .09 * math.sin(a), .035), Q(.185 * math.cos(a + .1), .185 * math.sin(a + .1), .010)], [.060, .050, .024], ('#EE7B38', .2), seg=6, per=1, flat=.7, up=(0, -1, 0)) for a in [TAU * i / 5 + .5 for i in range(5)]]; b.dome(Q(0, 0, .055), (0, -1, 0), .035, .02, ('#FFC48A', .2), seg=6)
    for a, r, c1 in ((.35, .055, '#46A893'), (.10, .070, '#F2E6CC'), (-.18, .050, '#5C97C8'), (-1.55, .062, '#F2B844'), (-1.25, .048, '#F2E6CC'), (2.75, .066, '#F2E6CC'), (3.02, .052, '#D9564A'), (3.30, .060, '#46A893'), (-1.95, .055, '#5C97C8'), (.72, .055, '#F2B844')): bead(b, E(a, 1.09, .115), (0, -1, t0), r, (c1, .75 if c1 != '#F2E6CC' else .3), top=lt((c1, .75), .35), h=.8, seg=7)
    hand(b, amp=.020, f=1.6); return A(n, [b.obj()])


_ao1 = K._ao
K._ao = _ao
if __name__ == '__main__':
    ids = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bad = [i for i in ids if i not in REG]; assert not bad, bad
    wearer(); L_ = [REG[i](i) for i in (ids or REG)]
    for o in [o for L in STAND.values() for o in L]: o.hide_render = True
    export('xwardrobe' if ids else 'wardrobe', L_)
