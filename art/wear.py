"""Five things the story promised.  Pack `wear`.
tools/blender.sh art/wear.py                       builds everything into public/models/wear.glb
tools/blender.sh art/wear.py wickCoat hookRow      builds just those into the scratch pack public/models/xwear.glb

wickCoat     hang body, armL, armR on Wick's nodes of the same name (same pivots, same rest)
seppleApron  hang body on Sepple's body; hide his coat, sleeveL, sleeveR, frill and tape
letterTeapot, bannerTwenty (pots is a part of its own), hookRow (scarf is a part of its own)

Game units, facing -Y, as in shore.py. Clothes are cut on the wearer: the sculpts in people_a.py and people_b.py are
made again here, measured all the way round, and the cloth is laid a finger's breadth outside whatever stands furthest out.
"""
import shore, year
from shore import *
from year import on, lift, disc, rect, press, cloth, bow, pinned, TAU

REG = {}
def prop(fn_name):
    def deco(fn): REG[fn_name] = fn; return fn
    return deco

CREAM, INK, BRASS, GOLD, GOLDD = '#EFE3CB', '#2F2924', '#D9A441', '#F2BE45', '#9A6A24'
STAGE = {}                  # asset name -> pieces of the wearer that throw soft shadow on it while it is baked
_ao1 = K._ao
def _ao(objs, dist):
    st = [o for k, v in STAGE.items() if any(q.name.startswith('~' + k) for q in objs) for o in v]
    for o in st: o.hide_render = False
    _ao1(objs, dist)
    for o in st: o.hide_render = True
K._ao = _ao


# ---------------------------------------------------------------- the wearer, measured
def dress(maker, name, stage=('head',)):
    """a neighbor made again: name -> pieces. Only the `stage` parts are left standing, to throw shadow"""
    P = {k: list(objs) for k, (_, objs) in maker().parts.items()}; STAGE[name] = [o for k in stage for o in P[k]]; return P
def undress(P, name):
    for objs in P.values():
        for o in objs:
            if o not in STAGE[name]: bpy.data.objects.remove(o)


class Girth:
    """how far out the wearer reaches at every height and angle. cy(z) is the middle of the body"""
    def __init__(s, objs, cy, z0, z1, nz=56, na=72, soft=2):
        s.cy, s.z0, s.z1, s.nz, s.na = cy, z0, z1, nz, na; sk = Skin(objs); G = np.zeros((nz, na))
        for i in range(nz):
            z = z0 + (z1 - z0) * i / (nz - 1); c = Vector((0, cy(z), z))
            for j in range(na): h = sk.cast(c + pol(3, TAU * j / na), -pol(1, TAU * j / na)); G[i, j] = (h[0] - c).length if h else 0
        s.raw = G; M = G.copy()
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1): M = np.maximum(M, np.roll(np.pad(G, ((1, 1), (0, 0)), 'edge')[1 + di:1 + di + nz], dj, 1))
        S = M.copy()
        for _ in range(soft): q = np.pad(S, ((1, 1), (0, 0)), 'edge'); S = (q[:-2] + q[2:] + 2 * S + np.roll(S, 1, 1) + np.roll(S, -1, 1)) / 6
        s.S = np.maximum(S, M)
        for _ in range(2): q = np.pad(s.S, ((1, 1), (0, 0)), 'edge'); s.S = np.maximum(M, (q[:-2] + q[2:] + 2 * s.S + np.roll(s.S, 1, 1) + np.roll(s.S, -1, 1)) / 6)
    def at(s, a, z, G=None):
        G = s.S if G is None else G; y = min(s.nz - 1.001, max(0, (z - s.z0) / (s.z1 - s.z0) * (s.nz - 1))); x = (a / TAU * s.na) % s.na; i, j = int(y), int(x); f, g = y - i, x - j; k = (j + 1) % s.na
        return (G[i, j % s.na] * (1 - g) + G[i, k] * g) * (1 - f) + (G[i + 1, j % s.na] * (1 - g) + G[i + 1, k] * g) * f
    def p(s, t, z, lift=0.0):
        """t = 0 is the front, + is the wearer's own armR side"""
        a = -math.pi / 2 + t; return Vector((0, s.cy(z), z)) + pol(s.at(a, z) + lift, a)
    def n(s, t, z): e = .03; return (s.p(t + e, z) - s.p(t - e, z)).cross(s.p(t, z + e) - s.p(t, z - e)).normalized()
    def on(s, t, z, lift=0.0): return s.p(t, z) + s.n(t, z) * lift


def place(b, src, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """stamp one bag into another, turned and moved"""
    M = Euler(rot).to_matrix(); b.add([Vector(loc) + M @ (v * s) for v in src.V], src.F, src.C); return b
def drape(b, f, us, vs, col, back=None, gap=.03, nb=(2, 3)):
    """cloth with a finely painted face and a plain, coarse back. f(u, v), v upward; the face looks the way u x v points"""
    us = [i / us for i in range(us + 1)] if isinstance(us, int) else us; vs = [i / vs for i in range(vs + 1)] if isinstance(vs, int) else vs; b.loft([[f(u, v) for u in us] for v in vs], [[cg(col(u, v)) for u in us] for v in vs], closed=False)
    e = .02; m, n = nb; nr = lambda u, v: (f(u + e, v) - f(u - e, v)).cross(f(u, v + e) - f(u, v - e)).normalized(); B = lambda u, v: f(u, v) - nr(u, v) * gap * (0 < u < 1 or gap > .05) * (0 < v < 1); bk = cg(back or dark(col(.5, .5), .2)); b.loft([[B(1 - i / m, j / n) for i in range(m + 1)] for j in range(n + 1)], [bk] * (n + 1), closed=False)
def dark(c, k=.3): c = cg(c); return mix(c[0], '#1E1418', k), c[1]
def pale(c, k=.3): c = cg(c); return mix(c[0], '#FFF4DE', k), c[1]


# ---------------------------------------------------------------- a small alphabet, drawn in strokes. Units: cap height 1
GLYPH = {
    'L': (.58, [[(0, 1), (0, 0), (.58, .0)]]), 'E': (.56, [[(.56, 1), (0, 1), (0, 0), (.56, 0)], [(0, .52), (.44, .52)]]), 'T': (.70, [[(0, 1), (.70, 1)], [(.35, 1), (.35, 0)]]),
    'R': (.62, [[(0, 0), (0, 1), (.40, 1), (.60, .78), (.40, .50), (0, .48)], [(.24, .48), (.64, 0)]]), 'S': (.58, [[(.56, .84), (.30, 1), (.04, .80), (.14, .57), (.46, .43), (.58, .20), (.30, 0), (.00, .15)]]),
    '2': (.58, [[(.02, .78), (.10, .94), (.32, 1), (.54, .86), (.52, .60), (.02, 0), (.62, 0)]]), '0': (.60, [[(.30, 1), (.07, .80), (.0, .5), (.07, .20), (.30, 0), (.53, .20), (.60, .5), (.53, .80), (.30, 1)]]),
    'Y': (.66, [[(0, 1), (.33, .50), (.66, 1)], [(.33, .50), (.33, 0)]]), 'A': (.68, [[(0, 0), (.34, 1), (.68, 0)], [(.14, .34), (.54, .34)]]), 'W': (.94, [[(0, 1), (.22, 0), (.47, .74), (.72, 0), (.94, 1)]]),
    'I': (.10, [[(.05, 1), (.05, 0)]]), 'C': (.60, [[(.58, .82), (.32, 1), (.07, .80), (.0, .5), (.07, .20), (.32, 0), (.58, .18)]]), 'K': (.60, [[(0, 1), (0, 0)], [(.56, 1), (.04, .44)], [(.18, .60), (.62, 0)]]),
}


# ================================================================ 1. the red and gold coat
FRESH, FRESHD, FADED, FADEDD, OIL, OILD = '#C81E2C', '#8A1220', '#F6BDB0', '#DC9A90', '#EDB62C', '#C98A1A'

@prop('wickCoat')
def wick_coat(n):
    """worn over Wick, under his open oilskin. Twelve years ago only the right sleeve was finished, and it has faded on its own"""
    import people_a
    P = dress(people_a.wick, n); cy = lambda z: .10 - .30 * max(0, z / 1.3) ** 2.2
    torso = [o for o in P['body'] if not o.name.startswith('collar')]; g = Girth(torso, cy, .20, 1.24, soft=3); raw = Girth([o for o in torso if o.name.startswith('coat')], cy, .20, 1.24, soft=0); undress(P, n)
    b = Bag(n); T = lambda z: float(np.interp(z, (.25, .60, .95, 1.2), (1.02, .92, .90, .80))); C1, C2 = (FRESH, .15), (FRESHD, .15); GB = (GOLD, .55)
    out = lambda z: .035 + .030 * sm(.45, .27, z); F = lambda t, z, l=0.0: g.on(t, z, out(z) + l + .010 * math.sin(t * 5.0 + .6) * sm(.75, .3, z))
    # the front: red down to the knees, a gold hem and a gold edge to button along
    zs = [.285, .287, .335, .339, .44, .56, .68, .80, .92, 1.04, 1.15]; N = 12; rings = [[F(T(.29) * (-1 + 2 * i / N), .30, -.07) for i in range(N + 1)]]; cols = [C2]
    for z in zs:
        rings.append([F(T(z) * (-1 + 2 * i / N), z) for i in range(N + 1)]); fold = [mix(FRESH, FRESHD, .5 * sm(.1, 1, math.sin(i * 2.1 + .5)) * sm(.8, .3, z) + .55 * sm(.95, 1.15, z)) for i in range(N + 1)]; cols.append([(GOLDD, .5)] * (N + 1) if z == zs[0] else [GB] * (N + 1) if z < .336 else [(q, .15) for q in fold])
    b.loft(rings, cols, closed=False)
    b.tube([F(.0, z, .016) for z in (.34, .44, .56, .68, .80, .92, 1.04, 1.12)], .021, (GOLDD, .5), seg=3, per=1, up=(0, -1, 0), caps=(0, 0))
    # frogging: braid swung from a big button to a big button, a knot over the join
    for i, z in enumerate((.47, .635, .80, .965)):
        w = (.60, .60, .62, .64)[i]; up = .030 + .006 * i
        for s in (-1, 1):
            q = [(.03, 0), (.20, -.012), (.42, up * .4), (w, up)]; b.tube([F(s * t, z + d + b.R.uniform(-.004, .004), .018) for t, d in q], [.028, .024, .024, .028], lambda t: (mix(GOLD, GOLDD, .35 * (.5 + .5 * math.sin(t * 19))), .5), seg=4, per=1, flat=.62, caps=(0, 0), up=F(s * .3, z, 1) - F(s * .3, z), tip=.3)
            p = F(s * w, z + up, .020); bead(b, p, g.n(s * w, z), .060, ('#A8701E', .75), top=('#F6C24A', .8), h=.72, seg=7)
        bead(b, F(0, z, .030), g.n(0, z), .040, ('#B47A22', .6), top=('#F6C24A', .7), h=.75, seg=6)
    # his oilskin, unbuttoned and pushed back: two thick yellow edges with the pale lining turned out
    Y1, Y2 = (OIL, .35), ('#F7D98A', .2)
    for s in (-1, 1):
        R_, Cc = [], []
        for k, z in enumerate((.175, .34, .52, .70, .88, 1.05, 1.19)):
            t = T(z); w = .012 * math.sin(k * 2.3 + s); f = lambda dt, l: g.p(s * (t + dt), max(.21, z), l) + Z * (z - max(.21, z)); r0 = raw.at(-math.pi / 2 + s * (t + .34), max(.21, z)) - g.at(-math.pi / 2 + s * (t + .34), max(.21, z)) - .012
            row = [f(.34, r0), f(.17, .035 + w), f(.02, .098 + w), f(-.08, .105 + w), f(-.15, .080), f(-.10, .030)]; R_.append(row if s > 0 else row[::-1]); c = [Y1, Y1, pale(Y1, .12), Y2, (OILD, .3), (OILD, .3)]; Cc.append(c if s > 0 else c[::-1])
        b.loft([r[::-1] for r in R_], [c[::-1] for c in Cc], closed=False)
    # stand collar, cut like a sunrise: red where it leaves the coat, gold at the rim. Open under the chin
    N = 16; A0 = .62; rows, cc = [], []; tz = lambda a: 1.235 + .085 * sm(.55, 1.15, a) + .035 * sm(1.5, 3.0, a)
    for k, (r, h) in enumerate(((.375, 0), (.392, .35), (.408, .72), (.420, .76), (.432, 1.0), (.405, 1.02), (.375, .55))):
        row = []
        for i in range(N + 1): t = (A0 + (TAU - 2 * A0) * i / N); a = min(t, TAU - t); z0 = 1.10 - .02 * math.cos(t); z = z0 + (tz(a) - z0) * h; row.append(Vector((0, cy(1.2) + .01, z)) + pol(r * (1 if a > .9 else .97), -math.pi / 2 + t) * (1 - .05 * (math.cos(t) < 0)))
        rows.append(row); cc.append([(FRESH, .15), (mix(FRESH, '#EE6A2C', .5), .2), (mix('#EE6A2C', GOLD, .35), .25), (GOLD, .55), ('#FFD877', .6), (GOLDD, .4), (FRESHD, .1)][k])
    b.loft(rows, cc, closed=False)
    # sleeves. They hang from his shoulders and end in a turned gold cuff, just above the claw
    def sleeve(m, s, sh, el, wr, yaw, pitch, roll, c, cd, gold, golde):
        b = Bag(m); M = Euler((pitch, 0, yaw)).to_matrix() @ Euler((0, roll, 0)).to_matrix(); h = Vector(wr) * 10; sh, el = Vector(sh) * 10, Vector(el) * 10; ax = M @ Vector((0, -1, 0)); d = (h - el).normalized()
        path = [sh + (sh - el).normalized() * -.03, sh.lerp(el, .5) + Vector((s * .012, .0, .012)), el + Vector((s * .012, 0, 0)), h - (h - el) * .42, h + ax * .035]
        if s < 0: cr = lambda t: (mix(c, cd, .55 * sm(.3, 1, math.sin(t * 17 + 1))), .15)
        else: cr = lambda t: (mix(c, cd, .30 * sm(.3, 1, math.sin(t * 17 + 1))), .05)
        b.tube(path, [.206, .208, .206, .212, .217], cr, seg=10, per=2, grain=.035, caps=(1, 0), tip=.55)
        if s > 0:           # let out twice as the claw grew back: two lines where the old hem was, still red
            for f in (.60, .80): q = el.lerp(h, f); u, v, _ = frame(d); b.loft([[q + d * w + (u * math.cos(TAU * j / 11) + v * math.sin(TAU * j / 11)) * r for j in range(11)] for w, r in ((-.018, .206), (-.010, .221), (.010, .222), (.018, .208))], [('#B23A40', .1)] * 4)
        u, v, a = frame(ax); R_ = lambda r, w: [h + a * w + (u * math.cos(TAU * j / 12) + v * math.sin(TAU * j / 12)) * r for j in range(12)]
        b.loft([R_(.20, -.10), R_(.238, -.088), R_(.246, -.050), R_(.244, -.046), R_(.249, .066), R_(.247, .070), R_(.246, .118), R_(.222, .150), R_(.12, .140)], [dark((gold, .5), .3), (gold, .55), (gold, .55), (c, .15), (c, .15), (gold, .55), (gold, .55), (golde, .4), (cd, .1)])
        bead(b, h + v * .0 + (M @ Vector((0, 0, 1))) * .246 - a * .008, M @ Vector((0, 0, 1)), .042, (gold, .7), top=(mix(gold, '#FFFFFF', .45), .7), h=.7, seg=7); return b
    aL = sleeve(n + 'L', -1, (-.027, -.008, .112), (-.050, -.018, .092), (-.0610, -.034, .0800), .20, .66, 1.05, FRESH, FRESHD, GOLD, GOLDD)
    aR = sleeve(n + 'R', 1, (.027, -.008, .112), (.050, -.020, .092), (.0590, -.040, .0800), -.25, .50, -.95, FADED, FADEDD, '#EAD6A4', '#B59C70')
    return A(n, {'body': (None, [b.obj()]), 'armL': ((-.027, -.008, .112), [aL.obj()]), 'armR': ((.027, -.008, .112), [aR.obj()])})


# ================================================================ 2. an apron with a collar
OAT, OATD, OATL = '#D9C49A', '#A98F62', '#EBDDBC'

@prop('seppleApron')
def sepple_apron(n):
    """oatmeal linen, a third of him, and a stand collar he did not notice until he had cut it"""
    import people_b
    P = dress(people_b.sepple, n); cy = lambda z: .04 + .10 * math.sin(max(0, z) / 1.05 * math.pi * .9) - .04 * z / 1.05
    g = Girth([o for o in P['body'] if not o.name.startswith('ft')], cy, .19, 1.02, nz=50, soft=2); undress(P, n); b = Bag(n); lin_ = lambda c, k=0.0: (mix(c, OATD, k), .05)
    F = lambda t, z, l=0.0: g.on(t, z, .024 + l + .012 * math.sin(t * 4 + 1) * sm(.55, .2, z))
    half = lambda z: float(np.interp(z, (.20, .58, .62, .72, .95), (1.18, 1.22, 1.18, .82, .70))); N = 12; rings, cols = [[F(half(.2) * (-1 + 2 * i / N), .205, -.055) for i in range(N + 1)]], [lin_(OATD, .3)]
    for z in (.200, .240, .246, .34, .46, .58, .64, .72, .84, .915, .920, .950):
        rings.append([F(half(z) * (-1 + 2 * i / N), z, .010 * (i in (0, N))) for i in range(N + 1)]); hem = z < .243 or z > .918; cols.append([lin_(OATL if hem or i in (0, N) else OAT, .18 * (.5 + .5 * math.sin(i * 1.7 + z * 21)) * (not hem)) for i in range(N + 1)])
    rings.append([F(half(.95) * (-1 + 2 * i / N), .945, -.05) for i in range(N + 1)]); cols.append(lin_(OATD)); b.loft(rings, cols, closed=False)
    for s in (-1, 1):       # side edges, so the cloth has a thickness
        e = [F(s * half(z), z, .010) for z in (.20, .34, .58, .72, .95)]; i_ = [F(s * (half(z) + .03), z, -.055) for z in (.20, .34, .58, .72, .95)]; r = [[p, q] if s > 0 else [q, p] for p, q in zip(e, i_)]; b.loft(r, [lin_(OATD)] * 5, closed=False)
    # tied behind with a bow
    TA = (OATL, .05); m = 12; z = .625
    band = lambda w, l: [g.on(half(z) - .10 + (TAU - 2 * half(z) + .20) * i / m, z + w - .02 * math.sin(math.pi * i / m), l) for i in range(m + 1)]
    b.loft([band(-.030, -.004), band(-.022, .028), band(.022, .028), band(.030, -.004)], [dark(TA, .3), TA, TA, dark(TA, .2)], closed=False)
    bow(b, on(g.on(math.pi, z - .02, .028), (0, 1, 0)), .30, OATL)
    for s in (-1, 1): q = g.on(math.pi, z - .03, .035); b.tube([q, q + Vector((s * .05, .035, -.12)), q + Vector((s * .07, .03, -.24))], [.022, .026, .030], TA, seg=4, per=1, flat=.4, up=(0, 1, 0), tip=.2)
    # the collar: a proper one, starched, on two straps
    N = 14; A0 = .80; rows = []; ln = lambda a: 1.0 - .30 * sm(1.2, 2.8, a)
    for k, (r, h) in enumerate(((.205, 0), (.226, .30), (.272, .80), (.296, 1.0), (.276, 1.0), (.208, .35))):
        row = []
        for i in range(N + 1): t = A0 + (TAU - 2 * A0) * i / N; a = min(t, TAU - t); tip = .035 * sm(1.35, A0, a) * h; row.append(Vector((0, cy(1.0) + .010, 1.045 + .200 * h * ln(a) + tip)) + pol(r + tip * .9, -math.pi / 2 + t))
        rows.append(row)
    b.loft(rows, [lin_(OATD), lin_(OAT), lin_(OATL), lin_('#F6ECD2'), lin_('#F6ECD2'), lin_(OAT, .4)], closed=False)
    for s in (-1, 1):       # collar points have an edge too
        i = 0 if s > 0 else N; e = [rows[k][i] for k in range(6)]; c = sum(e, Vector()) / 6; b.add(e + [c], [(j, (j + 1) % 6, 6) if s < 0 else ((j + 1) % 6, j, 6) for j in range(6)], [lin_(OATL)] * 7)
        b.tube([F(s * .60, .90, .012), F(s * .80, .99, .02) + Vector((s * .01, 0, .01)), Vector((0, cy(1.0) + .01, 1.075)) + pol(.222, -math.pi / 2 + s * .98)], [.036, .034, .030], TA, seg=4, per=1, flat=.4, up=(s * .5, -1, .2), tip=.2)
    # pocket, with what he always has in it
    pc, zp = .02, .43; w, h = .135, .115; G = lambda u, v, l=0.0: F(pc + u / .27, zp + v, l); pu = [-1, -.96, -.5, 0, .5, .96, 1]
    PK = [[G(w * u * (1 - .10 * (v < 0) * v * v), h * v, .004 + .036 * (1 - .35 * u * u) * (.72 + .28 * v) * (abs(u) < .99)) for u in pu] for v in (-1, -.94, -.2, .62, .66, 1.0)]; PK = [[G(w * u * .97, -h * 1.03, .0) for u in pu]] + PK + [[G(w * u, h, .004) for u in pu]]
    pk = lambda c, k=0.0: [lin_(OATL, k) if u in (0, 6) else lin_(c, k) for u in range(7)]; b.loft(PK, [lin_(OATD, .5), lin_(OATD, .1), pk('#CDB483'), pk('#CDB483'), pk('#CDB483'), lin_(OATL), lin_(OATL), lin_(INK)], closed=False)
    top = lambda u, l=.022: G(w * u, h * .8, l); IR, HD = ('#B9C4CA', .7), ('#C2402C', .5)      # scissors, handles up
    c = top(-.52); nn = g.n(0, .6)
    for s in (-1, 1): o = c + Vector((s * .043 + .010, -.004 * s, .142)); b.tube([o + Vector((.031 * math.cos(TAU * j / 7 + 1.2), -.004, .047 * math.sin(TAU * j / 7 + 1.2))) for j in range(8)], .0145, HD, seg=4, per=1, caps=(0, 0)); b.tube([o + Vector((-s * .008, 0, -.044)), c + Vector((.004, -.004 * s, .045)), c + Vector((-s * .022, 0, -.03))], [.015, .018, .017], IR, seg=4, per=1)
    for u, l, tl, cc in ((.10, .085, -.012, '#FBF8F0'), (.33, .060, .020, '#7FB4D6')): p = top(u); b.tube([p - Z * .05, p + Vector((tl, -.002, l))], .0195, (cc, .0), seg=6, per=1, tip=.25)       # chalk
    # his tape, let out over the lip of the pocket and down past it, face out so that it can be read
    TY = ('#F4D23A', .3); tw = .031 / .27; q = [(.86, h * .55, .030), (.86, h * 1.02, .058), (.88, h * .55, .062), (.92, -h * .10, .060), (.90, -h * .80, .040), (.96, -h * 1.35, .026), (1.02, -h * 1.78, .024)]
    tr = lambda i, d, l=0.0: F(pc + w * q[i][0] / .27 + d * tw, zp + q[i][1], q[i][2] + l); b.loft([[tr(i, -1, -.014), tr(i, -1), tr(i, 1), tr(i, 1, -.014)] for i in range(6, 0, -1)] + [[tr(0, -1, -.02), tr(0, -1, -.018), tr(0, 1, -.018), tr(0, 1, -.02)]], [TY] * 7, closed=False)
    for i in range(1, 6):
        for f_ in (.25, .75):
            pt = lambda d, e: tr(i, d, .005).lerp(tr(i + 1, d, .005), f_ + e); x1 = .25 if f_ < .5 else -.25; b.add([pt(-.96, .09), pt(x1, .09), pt(x1, -.09), pt(-.96, -.09)], [(0, 1, 2, 3), (3, 2, 1, 0)], [(INK, .2)] * 4)
    # chalk, already: the cross that says where a button should go, twice
    for u, v, r in ((-.42, .345, .038), (.40, .375, .034)):
        for sg in (-1, 1): e = [(-r - .007, -sg * r + .007 * sg), (-r + .007, -sg * r - .007 * sg), (0 + .007, -.007 * sg), (r + .007, sg * r - .007 * sg), (r - .007, sg * r + .007 * sg), (-.007, .007 * sg)]; b.add([F(u + x / .27, zp + v + y, .014) for x, y in e], [q_[::sg] for q_ in ((0, 1, 2, 5), (5, 2, 3, 4))], [('#FFFDF6', .3)] * 6)
    return A(n, [b.obj()])


# ================================================================ 3. the letterbox
@prop('letterTeapot')
def letter_teapot(n):
    """Pell's old teapot, mended, standing by itself on a flat stone. Spout for postcards, lid for parcels"""
    b = Bag(n); BL, CR = ('#2C5F98', .45), (CREAM, .45); k = 8.6; z0 = .60; c0 = Vector((0, 0, z0)); R = random.Random(4)
    st = rock(n + 'st', (1.60, 1.10, .17), 7, 150, weathered('#7E858C', .17, 3, alt='#949A9C', cap='#B9BCB6', foot='#3E444C', gloss=.1), planes=9, cut=.16, flat=.55, lump=.02, dents=2, dent=.04)
    prof = [(0, -.050), (.030, -.050), (.050, -.041), (.0665, -.014), (.0690, .012), (.057, .037), (.0405, .049), (.0385, .0545), (.0325, .054), (.031, .046), (.020, .038), (0, .036)]
    pot = kit(lathe('~' + n + 'pot', [(r * k * .1, (z * k + z0) * .1) for r, z in prof], clay(CREAM, .45), lump=.0011, dents=9, dent=.0017, dr=.016), lambda p, nn: (mix(mix(CREAM, '#D8C4A0', sm(.32, .14, p[2]) * .8), '#6E5A48', sm(.02, -.3, nn[2]) * sm(.30, .1, math.hypot(p[0], p[1])) * (p[2] > .9)), .45), 420); sk = Skin(pot)
    def hit(a, z, l=0.0): d = pol(1, a); h = sk.cast(Vector((0, 0, z)) + d * 2, -d); return h[0] + h[1] * l, h[1]
    ring_ = lambda z, l, m=20: [hit(TAU * j / m, z + .006 * math.sin(j * 2.3 + z * 9), l)[0] for j in range(m)]
    for z in (.415, .795): b.loft([ring_(z - .032, -.004), ring_(z - .020, .024), ring_(z + .020, .024), ring_(z + .032, -.004)], [dark(BL, .3), BL, BL, dark(BL, .15)])
    for a in (.0, .42, .84, 1.26, 1.70, 2.12, 2.54, 2.96): p, q = hit(a, .605); b.dome(p, q, .036, .016, BL, seg=6)                  # her dots, all round the back
    # LETTERS, in rolled clay
    H = .230; r = .0225; word = 'LETTERS'; gap = .047; W = sum(GLYPH[c][0] * H for c in word) + gap * 6; x = -W / 2; NV = ('#B02A24', .4); rad = .595
    for i, c in enumerate(word):
        w, S = GLYPH[c]; dz, tw = R.uniform(-.008, .008), R.uniform(-.05, .05)
        for q in S:
            P = []
            for u, v in q: u1 = (u - w / 2) * H; v1 = (v - .5) * H; a = -math.pi / 2 + (x + w * H / 2 + u1 * math.cos(tw) - v1 * math.sin(tw)) / rad; P.append(hit(a, .605 + dz + v1 * math.cos(tw) + u1 * math.sin(tw), r * .55)[0])
            b.tube(P, r, NV, seg=5, per=1, tip=.45, up=(0, 0, 1) if abs(P[1].z - P[0].z) < .05 else pol(1, -math.pi / 2 + x / rad))
        x += w * H + gap
    # the crack, filled with gold, and four brass staples to be sure
    def cr(u, v): a = -math.pi / 2 + u; return hit(a, v, .004)
    ck = [(.42, 1.04), (.50, .985), (.56, .930), (.66, .880), (.72, .825)]; b.tube([cr(*q)[0] for q in ck], [.013, .012, .014, .012, .006], ('#7A5232', .2), seg=3, per=1)
    for i in range(4):
        u, v = (ck[i][0] + ck[i + 1][0]) / 2, (ck[i][1] + ck[i + 1][1]) / 2; tl = (.05, -.03, .06, .0)[i]; q = []
        for s_ in (-1, 1): p_, n_ = cr(u + s_ * .125, v + s_ * (.034 + tl * .3)); q += [p_ - n_ * .012, p_ + n_ * .028][::s_ * -1]
        b.tube(q, .0185, ('#E2A233', .75), seg=4, per=1)
    # her window, dark now
    p, q = hit(-math.pi / 2 - .70, .925); w_ = on(p, q); press(b, lift(w_, 0, 0, -.004), disc(.062, 10), .010, ('#3A3F4E', .6), back=False, puff=.004); b.tube([w_(*d_, .008) for d_ in disc(.066, 10) + disc(.066, 10)[:1]], .018, BL, seg=4, per=1, caps=(0, 0)); [b.tube([w_(*a_, .014), w_(*b_, .014)], .009, BL, seg=3, per=1) for a_, b_ in (((-.06, 0), (.06, .004)), ((.002, -.06), (0, .06)))]
    # spout and handle
    sp = [c0 + Vector((x, 0, z)) * k for x, z in ((.052, -.016), (.080, -.008), (.092, .017), (.106, .041))]; b.tube(sp, [.150, .112, .086, .092], CR, seg=9, per=2, caps=(0, 0)); e = sp[-1]; dr = (sp[-1] - sp[-2]).normalized(); u, v, a = frame(dr)
    Q = lambda r_, d_: [e + a * d_ + (u * math.cos(TAU * j / 9) + v * math.sin(TAU * j / 9)) * r_ for j in range(9)]; b.loft([Q(.086, -.03), Q(.112, -.012), Q(.112, .012), Q(.076, .020), Q(.066, -.03)], [CR, CR, pale(CR, .3), CR, ('#4A3226', .1)], None, e - a * .04, cb=('#2E201A', .1))
    b.tube([c0 + Vector((x, 0, z)) * k for x, z in ((-.054, .030), (-.082, .037), (-.098, .012), (-.087, -.017), (-.058, -.024))], [.076, .064, .062, .064, .078], CR, seg=6, per=2, caps=(0, 0))
    # a letter waiting in the spout
    lt = on(e + a * .115 + Vector((-.005, -.02, .0)), Vector((-.10, -1, .16)), .42); PA = ('#FBF3DE', .05); press(b, lift(lt, 0, 0, -.012), [(-.175, -.115), (.175, -.115), (.178, .115), (-.172, .118)], .022, PA, edge=('#B79E72', .05), back=True, puff=.004, k=.94)
    b.tube([lt(-.165, .108, .016), lt(0, -.012, .018), lt(.168, .106, .016)], .0085, ('#A98A5C', .05), seg=3, per=1); bead(b, lt(.0, -.012, .014), lt(0, 0, 1) - lt(0, 0, 0), .040, ('#C2302A', .5), h=.5, seg=7)
    # lid, propped up by a parcel
    LT = Matrix.Translation((.020, .045, 1.215)) @ Euler((-.33, .13, 0)).to_matrix().to_4x4(); ld = Bag('l'); S = 16; lp = lambda r_, z_: [Vector((r_ * k * math.cos(TAU * j / S) * (1 + .012 * math.sin(j * 1.9)), r_ * k * math.sin(TAU * j / S), z_ * k)) for j in range(S)]
    ld.loft([lp(.030, -.007), lp(.0365, -.003), lp(.0415, .0005), lp(.0405, .0040), lp(.0325, .0115), lp(.0318, .0122), lp(.0270, .0148), lp(.0262, .0156), lp(.013, .0220)], [dark(CR, .35), dark(CR, .2), CR, CR, CR, BL, BL, CR, CR], Vector((0, 0, -.06)), Vector((0, 0, .0235 * k)), ca=dark(CR, .45)); bead(ld, Vector((0, 0, .026 * k)), Z, .088, BL, h=.95, seg=9, sink=.4)
    b.add([LT @ v_ for v_ in ld.V], ld.F, ld.C)
    px = Bag('p'); cube(px, (0, 0, 0), (.40, .34, .25), '#BE8A4A', jit=.015, tone=.02, cut=.07); SR = ('#F6EEDA', .1); px.tube([(.02, -.176, -.12), (.02, -.178, .0), (.02, -.170, .131), (.02, .12, .134)], .0165, SR, seg=4, per=1); px.tube([(-.206, -.01, -.1), (-.208, -.01, .0), (-.196, -.01, .131), (.14, -.01, .134)], .0165, SR, seg=4, per=1)
    place(b, px, (-.085, -.150, 1.115), (-.20, .16, .70))
    lo = min(v.co.z for v in st.data.vertices) / U; b.V = [(v - Z * lo) * .96 for v in b.V]; move([st, pot], (0, 0, -lo * .096), s=.96)
    return A(n, [st, pot, b.obj()])


# ================================================================ 4. the banner nobody unrolled
@prop('bannerTwenty')
def banner_twenty(n):
    """twelve years in a roll. At least three people painted it. Somebody was proud of the comma"""
    b = Bag(n); R = random.Random(20); CL, RD, BU, YL, GR = '#EFE4CA', '#C5301F', '#174A86', '#E9A62E', '#3F8050'; HH = 1.10; x0, x1, xr = -1.27, .86, 1.10
    top = lambda X: 2.43 - .045 * abs(math.sin((X - x0) / (x1 - x0) * math.pi * 3)) - max(0, X - x1 + .06) ** 1.5 * 6.6
    def f(X, y):
        """X across the wall, y up from the bottom hem"""
        d = HH - y; s = max(0, X - x1 + .06); return Vector((X + .012 * math.sin(d * 5 + X * 4), -.150 - .022 * math.sin(X * 8.5 + d * 1.5) - .018 * math.sin(d * 3) * (1 - s), top(X) - d * (1 - .02 * math.sin(X * 7))))
    # tide lines: the water came up twice while it hung there
    wet = lambda X, y: max(sm(.05, -.05, y - .30 - .10 * math.sin(X * 2.7 + 1) - .05 * math.sin(X * 7)), .7 * sm(.03, -.05, math.hypot((X + .95) * .8, y - 1.06) - .28))
    stain = lambda c, X, y, k=1.0: (mix(mix(mix(c[0], '#E9DDC0', .10), '#B2945E', .46 * k * wet(X, y)), '#8E9C7C', .24 * sm(.14, 0, y)), c[1])
    XX = lambda u: x0 + (xr - x0) * u; drape(b, lambda u, v: f(XX(u), v * HH), 24, 8, lambda u, v: stain((CL, .06), XX(u), v * HH + .04 * math.sin(u * 23)), back=('#CDBE9C', .05), gap=.030, nb=(11, 3))
    def nrm(X, y): e = .02; return (f(X + e, y) - f(X - e, y)).cross(f(X, y + e) - f(X, y - e)).normalized()
    lay = [0]
    def dab_(P, c, h=.016): V = [f(*p) + nrm(*p) * h for p in P]; b.add(V, [(0, 1, 2, 3)], [stain(cg(c), *p, .8) for p in P])
    def paint(P, c, h=.016, fan=None):
        """a flat shape painted on the cloth"""
        c = cg(c); P = P if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])) > 0 else P[::-1]; q = fan or (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); V = [f(*p) + nrm(*p) * h for p in P] + [f(*q) + nrm(*q) * h]; m = len(P); b.add(V, [(i, (i + 1) % m, m) for i in range(m)], [stain(c, *p, .8) for p in P + [q]])
    def stroke(P, w, c, h=.018, seg=.13):
        """one pull of a wide brush: heavy where it starts, dry where it stops"""
        c = cg(c); Q = [P[0]]
        for p, q in zip(P, P[1:]): L_ = math.hypot(q[0] - p[0], q[1] - p[1]); m = max(1, round(L_ / seg)); Q += [(p[0] + (q[0] - p[0]) * i / m, p[1] + (q[1] - p[1]) * i / m) for i in range(1, m + 1)]
        V, C = [], []; m = len(Q)
        for i, q in enumerate(Q):
            a = Vector((*Q[max(0, i - 1)], 0)); d = Vector((*Q[min(m - 1, i + 1)], 0)); o = Vector((*q, 0)); t0 = (o - a).normalized() if i else (d - o).normalized(); t1 = (d - o).normalized() if i < m - 1 else t0; t = (t0 + t1).normalized(); mi = 1 / max(.55, t.dot(t1)); s = Vector((-t.y, t.x, 0)) * w * .5 * mi * R.uniform(.92, 1.10); e = t * w * .42 * ((i == m - 1) - (i == 0))
            for q2 in (o + e + s, o + e - s): V.append(f(q2.x, q2.y) + nrm(q2.x, q2.y) * h); C.append(stain((mix(c[0], '#FFF6E0', .16 * i / m), c[1]), q2.x, q2.y, .8))
        b.add(V, [(2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i) for i in range(m - 1)], C)
    def word(s, x, y, h, w, col, gap, hs=1.0):
        for c in s:
            if c == ' ': x += gap * 1.5; continue
            gw, S = GLYPH[c]; dy, tl, k = R.uniform(-.014, .014), R.uniform(-.05, .05), h * R.uniform(.95, 1.04); cc = col() if callable(col) else col
            for j, q in enumerate(S): stroke([(x + u * k * hs + v * k * tl, y + dy + v * k) for u, v in q], w, cc, .017 + .003 * j)
            x += gw * h * hs + gap
        return x
    for i in range(12):                 # a border of dabs
        X = x0 + .05 + i * .175; W_ = .085; dab_([(X, HH - .078), (X + W_, HH - .075), (X + W_ + .005, HH - .012), (X - .004, HH - .010)], (RD if i % 2 else YL, .2)); X += .08
        if i < 11: dab_([(X, .012), (X + W_, .014), (X + W_ - .004, .075), (X + .004, .072)], (BU if i % 2 else GR, .2))
    for h_, X0, X1, c in ((.300, x0 + .02, .84, '#C9AE7C'), (.235, x0 + .02, .50, '#CDB586')): q = [(X0 + (X1 - X0) * i / 13, h_ + .10 * math.sin((X0 + (X1 - X0) * i / 13) * 2.7 + 1) + .05 * math.sin((X0 + (X1 - X0) * i / 13) * 7)) for i in range(14)]; b.loft([[f(*p) + nrm(*p) * .008 for p in q], [f(p[0], p[1] + .013) + nrm(*p) * .008 for p in q]], [(c, .05), ('#DCC79E', .05)], closed=False)
    # the first of them could paint a sun
    sx, sy = -.985, .325; ray = [(sx + (.215 if i % 2 == 0 else .150) * math.cos(TAU * i / 20), sy + (.215 if i % 2 == 0 else .150) * math.sin(TAU * i / 20)) for i in range(20)]; paint(ray, ('#EDA93A', .25), fan=(sx, sy)); paint([(sx + p[0], sy + p[1]) for p in disc(.122, 11)], ('#F7D778', .25), .021)
    for s in (-1, 1): paint([(sx + s * .042 + p[0], sy + .030 + p[1]) for p in disc(.015, 5, 1.3)], (INK, .4), .026)
    stroke([(sx - .058, sy - .022), (sx - .02, sy - .056), (sx + .025, sy - .056), (sx + .062, sy - .018)], .018, (INK, .4), .026, .2)
    word('20 YEARS', -1.190, .630, .330, .066, (BU, .25), .072, .86); word('WICK', -.690, .130, .365, .086, (RD, .25), .108, .92)
    # Fen did the comma
    cx, cz = .720, .690; O = [(-.050, .075), (-.012, .100), (.036, .082), (.056, .034), (.040, -.040), (-.010, -.105), (-.062, -.138), (-.030, -.078), (-.016, -.030), (-.046, -.012), (-.066, .030)]; paint([(cx + x * 1.42, cz + z * 1.36) for x, z in O], ('#F3C64E', .3), .018, (cx - .004, cz + .04)); paint([(cx + x, cz + z) for x, z in O], (RD, .35), .024, (cx, cz + .030))
    # the second, a lighthouse
    lx, ly = .590, .100; q_ = .90; P_ = lambda P: [(lx + (x - lx) * q_, ly + (y - ly) * q_) for x, y in P]; paint(P_([(lx - .080, ly), (lx + .080, ly), (lx + .052, ly + .27), (lx - .052, ly + .27)]), ('#FBF5E4', .15), .016)
    for z, h_, w0 in ((.030, .062, .078), (.150, .058, .065)): paint(P_([(lx - w0, ly + z), (lx + w0, ly + z), (lx + w0 - .007, ly + z + h_), (lx - w0 + .007, ly + z + h_)]), (RD, .25), .021)
    paint(P_([(lx - .046, ly + .27), (lx + .046, ly + .27), (lx + .046, ly + .335), (lx - .046, ly + .335)]), ('#F4C84A', .3), .018); paint(P_([(lx - .070, ly + .335), (lx + .070, ly + .335), (lx, ly + .405)]), (BU, .25), .020)
    paint(P_([(lx + .055, ly + .29), (lx + .34, ly + .225), (lx + .35, ly + .385), (lx + .055, ly + .325)]), ('#F6DC96', .15), .015)
    # the third used her hands
    for hx, hy, a, s, c in ((.935, 1.72, .25, .90, GR), (.900, 1.44, -.20, .78, '#E07A70'), (.985, 1.20, .15, .90, '#E0732A'), (.990, .93, -.25, .80, BU)):
        q = [(.058 * math.cos(t), .058 * math.sin(t) - .016) for t in (3.3, 4.0, 4.71, 5.4, 6.1)]
        for k in range(4): t = .35 + k * .80; q += [(r_ * math.cos(t + d_), r_ * math.sin(t + d_)) for r_, d_ in ((.056, -.21), (.112, -.13), (.112, .13), (.056, .21))]
        ca, sa = math.cos(a), math.sin(a); w_ = [(hx + (x * ca - y * sa) * s, hy + (x * sa + y * ca) * s) for x, y in q + [(0, 0)]]; w_ = [(x, z - top(x) + HH) for x, z in w_]; paint(w_[:-1], (c, .2), .022, w_[-1])      # square to the wall, however the cloth hangs
    # the rest of it, still in its roll, standing in the corner
    e = f(xr, HH * .5); rz = f(xr, 0).z; rx = xr + .085; S = 9; lean = lambda z: Vector((rx + .03 * z, -.165, 0)); RL = [(.118, 0), (.128, .02), (.130, .40), (.126, .80), (.131, rz + HH - .10), (.131, rz + HH - .09), (.128, rz + HH + .015), (.098, rz + HH + .025), (.088, rz + HH + .010), (.060, rz + HH + .028)]; cr = [('#8E8A6C', .05), ('#A89A74', .05), ('#CDBB90', .05), (CL, .05), (CL, .05), (RD, .2), (RD, .2), ('#F3EAD2', .05), ('#A8966C', .05), ('#EADFC2', .05)]
    b.loft([[lean(z) + Vector((r_ * math.cos(TAU * j / S), r_ * math.sin(TAU * j / S), z)) for j in range(S)] for r_, z in RL], cr, None, lean(rz + HH) + Z * (rz + HH + .015), cb=('#A8966C', .05))
    # beam and nails
    plank(b, (-1.36, -.030, 2.440), (1.12, -.030, 2.410), .16, .14, '#7A5C40', up=(0, -1, 0), segs=4, wob=.02)
    for X in (-1.24, -.56, .15, .80): p = f(X, HH - .030); bead(b, p - Y * .010, (0, -1, .1), .036, ('#A2602F', .4), h=.6, seg=6, sink=.5)
    # what was on the floor under it: a part of its own, for walls without a floor
    pt = Bag(n + 'P')
    for i, (x, y, c, hs) in enumerate(((-.88, -.26, RD, 1), (-.60, -.33, BU, 1), (-.33, -.25, YL, 0))):
        P_ = Bag('q'); turned(P_, [(.096, 0), (.100, .150), (.112, .165), (.090, .165)], [('#7E847E', .4), ('#B4BAB0', .4), (c, .5), (c, .5)], S=8, z=.135)
        if hs: P_.tube([(.02, .0, .11), (.10, -.02, .34)], .016, ('#C49A62', .1), seg=4, per=1); P_.tube([(.095, -.019, .325), (.115, -.023, .385), (.135, -.028, .45)], [.024, .032, .012], (c, .4), seg=4, per=1)
        place(pt, P_, (x, y, 0) if hs else (x, y, .10), (0, 0, 0) if hs else (0, 1.45, .5))
    press(pt, on((-.20, -.29, .004), (0, 0, 1)), [(-.06, .05), (.06, .07), (.20, .03), (.24, -.05), (.10, -.10), (-.03, -.05)], .008, (YL, .5), back=False, puff=.003)
    return A(n, {'body': (None, [b.obj()]), 'pots': (None, [pt.obj()])})


# ================================================================ 5. ten hooks, and one more
@prop('hookRow')
def hook_row(n):
    """the hooks for the new terrace. Ten of them have always been there. So has the eleventh, if you ask Ines"""
    b = Bag(n, seed=2); s = Bag(n + 'S'); DW, DW2 = '#BDAA8C', '#8C7A64'; wood = lambda a, c=DW2: (lambda t: (mix(a, c, .30 + .30 * math.sin(t * 9 + len(b.V))), .1))
    # driftwood: two posts on feet, a bleached board, a low rail
    for x, h, r in ((-1.40, 1.30, .078), (1.36, 1.70, .086)):
        b.tube([(x, .02, .05), (x + .03, .03, h * .45), (x - .02, .02, h * .8), (x + .01, .02, h - .04)], [r * 1.15, r, r * 1.04, r * .86], wood(DW), seg=7, per=1, grain=.12, tip=.5); b.tube([(x - .02, -.34, .055), (x, 0, .075), (x + .03, .34, .055)], [.050, .070, .052], wood(DW2, '#6E5844'), seg=6, per=1, grain=.12)
    pl = lambda t: (mix('#DDD0B6', DW, .35 + .35 * math.sin(t * 13)), .08); plank(b, (-1.60, -.055, 1.055), (1.26, -.055, 1.075), .27, .075, pl, up=(0, -1, 0), segs=7, wob=.03); plank(b, (-1.52, -.045, .40), (1.52, -.045, .37), .13, .06, lambda t: (mix(DW, DW2, .4 + .3 * math.sin(t * 11)), .08), up=(0, -1, 0), segs=5, wob=.04)
    for x in (-1.40, 1.34):
        for z in (1.06,): bead(b, (x - .03 + .06 * (z > 1.05), -.10, z), (0, -1, 0), .022, ('#6A5648', .3), h=.5, seg=5)
    hx = [-1.45 + .276 * i for i in range(10)]; hz = lambda i: 1.095 + .012 * math.sin(i * 2.4); yb = -.095; tip = lambda i: Vector((hx[i], yb - .115, hz(i) - .055)); OB = lambda i: (mix('#A8803A', '#6E5A34', .25 + .25 * math.sin(i * 1.9)), .45)
    for i in range(10):
        p = Vector((hx[i], yb, hz(i))); c = OB(i); b.dome(p + Y * .005, (0, -1, 0), .042, .022, dark(c, .15), seg=6, sink=.01, wob=.05); b.tube([p + Vector((0, .0, .012)), p + Vector((0, -.050, -.015)), p + Vector((0, -.085, -.068)), p + Vector((0, -.130, -.058)), p + Vector((0, -.150, .005))], [.020, .021, .020, .020, .023], c, seg=3, per=1, caps=(0, 1))
    # ---- what hangs there
    def cap(col, band, peak, badge, r=.150, tall=.10):
        q = Bag('cap'); turned(q, [(r * .82, -.015), (r * .84, .060), (r * .85, .064), (r * 1.14, tall), (r * 1.02, tall + .045)], [band, band, col, pale(col, .08), col], S=11, z=tall + .055, sq=.96)
        q.loft([[Vector((r * k_ * math.sin(t), -r * k_ * math.cos(t) * e_, z_)) for t in (-1.05, -.6, -.2, .2, .6, 1.05)] for k_, e_, z_ in ((.80, 1, -.004), (1.18, 1.10, -.030), (1.14, 1.05, -.044), (.80, 1, -.022))], [dark(peak, .1), pale(peak, .15), dark(peak, .3), dark(peak, .3)], closed=False); bead(q, (0, -r * .90, .055), (0, -1, .2), .034, badge, h=.6, seg=5); return q
    # Wick's other sou'wester
    q = Bag('sw'); S = 12; YW = (OIL, .35); br = lambda r_, z_: [Vector((r_ * math.cos(TAU * j / S), r_ * math.sin(TAU * j / S) * (1 + .38 * max(0, -math.sin(TAU * j / S)) * (r_ > .13)), z_ - .05 * max(0, -math.sin(TAU * j / S)) * (r_ > .15) + .008 * math.sin(j * 2.2) * (r_ > .15))) for j in range(S)]
    q.loft([br(.11, -.012), br(.192, -.034), br(.196, -.020), br(.124, .004), br(.118, .050), br(.094, .118)], [(OILD, .3), (OILD, .3), YW, dark(OILD, .1), YW, YW], None, Vector((0, 0, .152)), cb=pale(YW, .15))
    for a_ in (.2, 1.25, 2.3, 3.35, 4.4, 5.45): q.tube([Vector((r_ * math.cos(a_), r_ * math.sin(a_), z_)) for r_, z_ in ((.124, .012), (.120, .050), (.097, .116), (.004, .154))], .0085, (OILD, .3), seg=3, per=1, caps=(0, 0))     # six panels, sewn: that is what makes it a sou'wester
    place(b, q, tip(0) + Vector((-.02, .0, -.02)), (.72, .10, .12), 1.06)
    # Bram's second-best, with the white top. Pell's, for wet days
    place(b, cap(('#F1ECDD', .2), ('#1F3E68', .2), ('#1C1B22', .6), (GOLD, .7), .150, .095), tip(2) + Vector((.0, -.01, -.02)), (.48, -.10, -.12)); place(b, cap(('#27466E', .1), ('#3C77B4', .15), ('#1D2F4A', .5), (GOLD, .7), .130, .080), tip(6) + Vector((0, -.01, -.02)), (.50, .10, .14))
    # Ines's tray cloth, hung by the loop in the middle of its edge, so that both corners hang down
    def gingham(u, v): w = .018 + .128 * sm(-.05, .42, v); a = (u - .5) * 2; return Vector((hx[8] + a * w + .01 * math.sin(v * 5), yb - .125 - .026 * math.cos(a * 6.5) * min(1, v * 3) - .012 * a * a, hz(8) - .030 - v * (.33 + .11 * abs(a) ** 1.4)))
    U_, V_ = 7, 7; GI = lambda i, j: (('#2F8F78', '#F5F0E0', '#8CC2AE')[2 if (i + j) % 2 else (0 if i % 2 else 1)], .05)
    for j in range(V_):
        for i in range(U_): p = [gingham(x / U_, y / V_) for x, y in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]; b.add(p, [(0, 1, 2, 3)], [GI(i, j)] * 4)
    b.loft([[gingham(1 - i / 4, j / 4) + Y * .012 for i in range(5)] for j in (4, 3, 2, 1, 0)], [('#CFE0D2', .05)] * 5, closed=False)
    # three very small scarves
    def scarf(b, p, l1, l2, w, c1, c2, stripes, sw=0.0, twist=.0, cols=None, seg=(1, 5)):
        for side, l in ((-1, l1), (1, l2)):
            vs = sorted({0, 1, *[max(0, min(1, (k + d) / stripes)) for k in range(1, stripes) for d in (-.03, .03)]}); f = lambda u, v, side=side, l=l: p + Vector((side * w * (.22 + .30 * min(1, v * 2.5)) + (u - .5) * w * (.72 + .28 * min(1, v * 4)) + sw * side * v * v, -.004 - .024 * (side > 0) - .012 * math.sin(v * 6 + side) + .008 * math.cos((u - .5) * 5), .018 * (1 - abs(u - .5)) * (v < .01) - l * v)); f0 = lambda u, v, f=f: f(u, 1 - v)
            col = lambda u, v: ((c1, .05) if int(min(.999, 1 - v) * stripes + 1e-6) % 2 == 0 else (c2, .05)); drape(b, f0, 2 if stripes < 5 else 1, vs, col, gap=.06, nb=(1, 1))
            for k in range(3): q_ = f(.16 + .34 * k, 1); b.tube([q_ + Z * .01, q_ + Vector((.004 * (k - 1), 0, -.040))], [.013, .010], (c2, .05), seg=3, per=1, caps=(0, 0))
        b.dome(p + Vector((0, -.008, .004)), (0, -.5, 1), w * .52, .020, (c1, .05), seg=6)
    for i, (l1, l2, c1, c2, k) in ((3, (.34, .26, '#D2402F', '#F6EBD6', 6)), (4, (.24, .32, '#2F8D86', '#F2C04A', 4)), (5, (.30, .29, '#8E6FB4', '#F3CBD4', 5))): scarf(b, tip(i) + Vector((0, -.005, .030)), l1, l2, .088, c1, c2, k)
    # Sepple's tape: over the hook and down again, further on one side
    for side, l in ((-1, .36), (1, .52)):
        p = tip(7) + Vector((side * .034, -.012 - .016 * (side > 0), .034)); Q = [p + Vector((-side * .034, 0, .006)), p + Vector((side * .010, -.004, -.05)), p + Vector((side * .020, -.012, -l * .5)), p + Vector((side * .012, -.002, -l * .86)), p + Vector((side * .030, -.030, -l))]; t_ = b.tube(Q, .031, ('#F5D437', .3), seg=4, per=2, flat=.24, up=(0, -1, 0), tip=.1)
        for k in range(1, len(t_) - 1): o = (t_[k] + t_[k + 1]) / 2 - Y * .0095; w_ = .036 if k % 2 else .022; b.add([o + Vector((-.030, 0, -.005)), o + Vector((-.030 + w_, 0, -.005)), o + Vector((-.030 + w_, 0, .006)), o + Vector((-.030, 0, .006))], [(0, 1, 2, 3)], [(INK, .2)] * 4)
    # Quill's shawl. It is a net. It came with a crab, and a shell to hold it shut
    TL, TD = '#2FA08E', '#1D6A62'
    def shawl(u, v): v = max(0, v); a = (u - .5) * 2; w = .030 + .115 * v ** .7; return Vector((hx[1] + a * w - .012 * math.sin(v * 4), yb - .128 - (.026 * math.cos(a * 9 + .6) + .02) * min(1, v * 2.5), hz(1) - .025 - v * (.50 - .10 * abs(a) + .03 * math.cos(a * 9))))
    drape(b, lambda u, v: shawl(u, 1 - v), 8, [0, .06, .10, .45, .78, 1], lambda u, v: (mix(TL, TD, .75 * (round(u * 8) % 2)), .1) if v > .08 else ('#7FD0BE', .1), gap=.05, nb=(4, 2))
    for k in range(5): q_ = shawl(.1 + .2 * k, 1); b.tube([q_ + Z * .01, q_ + Vector((.006 * (k - 2), -.004, -.055))], [.013, .010], ('#7FD0BE', .1), seg=3, per=1, caps=(0, 0))
    for a_, b_ in (((.06, .55), (.62, .97)), ((.10, .22), (.94, .80)), ((.94, .55), (.38, .97)), ((.90, .22), (.06, .80))): b.tube([shawl(a_[0] + (b_[0] - a_[0]) * t, a_[1] + (b_[1] - a_[1]) * t) - Y * .020 for t in (0, .33, .67, 1)], .010, ('#8FDCCB', .1), seg=3, per=1, caps=(0, 0))
    o = on(shawl(.5, .16) - Y * .016, (0, -1, .1)); press(b, o, [(-.014, .040), (.014, .040)] + [(.056 * math.sin(t), -.012 - .044 * math.cos(t)) for t in (1.25, .75, .25, -.25, -.75, -1.25)], .016, ('#F2A07C', .4), back=False, puff=.012, c=(0, -.01))
    # Otto's mallet by its loop, and June's lantern by its strap. One hook between two: there were eleven things
    LE = ('#6A3F26', .2); p = tip(9) + Z * .025
    b.tube([p + Vector((-.012, 0, -.13)), p + Vector((-.045, .004, -.06)), p + Vector((0, 0, .006)), p + Vector((.012, .004, -.06)), p + Vector((-.012, 0, -.13))], .010, LE, seg=4, per=1, caps=(0, 0)); m = Bag('m'); m.tube([(0, 0, 0), (0, 0, -.18)], [.022, .026], ('#C79A62', .1), seg=6, per=1); m.loft([[Vector((x_, r_ * math.cos(TAU * j / 8), -.22 + r_ * math.sin(TAU * j / 8))) for j in range(8)] for x_, r_ in ((-.108, .058), (-.095, .070), (-.052, .073), (-.046, .073), (.046, .073), (.052, .073), (.095, .070), (.108, .058))], [('#E0BE8A', .1), ('#A06A3C', .1), ('#A06A3C', .1), ('#C98F54', .1), ('#C98F54', .1), ('#A06A3C', .1), ('#A06A3C', .1), ('#E0BE8A', .1)], Vector((-.112, 0, -.22)), Vector((.112, 0, -.22))); place(b, m, p + Vector((-.014, -.006, -.115)), (.05, .16, .25))
    q = p + Vector((.045, .034, -.43)); b.tube([p + Vector((.0, -.0, .012)), p + Vector((.060, .012, -.16)), q + Vector((.045, 0, .12)), q + Vector((.030, 0, .035))], .012, ('#8E2F3E', .2), seg=4, per=1); LB = ('#8E6FB4', .4); turned(b, [(.070, -.185), (.074, -.150), (.056, -.146), (.058, -.045), (.076, -.034), (.026, .018)], [LB, LB, ('#FFE9A6', .7), ('#FFD36A', .7), LB, pale(LB, .2)], S=8, p=q + Vector((.028, 0, 0)), a=-.185, z=.035)
    # the eleventh: this week's brass, and a good deal higher
    c = ('#FFC93C', .82); p = Vector((1.36, -.078, 1.560)); press(b, on(p, (0, -1, 0)), disc(.074, 12, 1.40), .024, c, puff=.010, back=False); [bead(b, p + Vector((.0, -.026, z_)), (0, -1, 0), .016, ('#C8962E', .7), h=.5, seg=5) for z_ in (.066, )]
    H = [p + Vector((0, -.012, .006)), p + Vector((0, -.080, -.020)), p + Vector((0, -.118, -.090)), p + Vector((0, -.180, -.090)), p + Vector((0, -.215, .000))]; b.tube(H, [.026, .025, .024, .024, .025], c, seg=6, per=2, caps=(1, 0)); bead(b, H[-1] + Z * .012, (0, -.2, 1), .042, c, top=('#FFF3C0', .85), h=1.0, seg=8, sink=.6)
    # and her best scarf, which is an old scarf
    o = p + Vector((0, -.146, -.050)); RS, RD_ = '#C4202E', '#E9B23E'
    for side, l in ((-1, .72), (1, 1.06)):
        f = lambda u, v, side=side, l=l: o + Vector((side * (.030 + .052 * min(1, v * 3)) + (u - .5) * (.105 + .055 * min(1, v * 4)) + .014 * math.sin(v * 7 + side), -.012 - .040 * (side > 0) - .018 * math.sin(v * 5 + side * 2) + .012 * math.cos((u - .5) * 9), .030 * (1 - 2 * abs(u - .5)) * (v < .01) - l * v)); vs = [0, .035, .042, .075, .082, .28, .52, .76, 1]
        drape(s, lambda u, v, f=f: f(u, 1 - v), 4, vs, lambda u, v: ((RD_, .1) if .040 < v < .078 else (mix(RS, '#7E1220', .55 * (round(u * 4) % 2)), .1)), gap=.06, nb=(2, 3))
        for k in range(5): q_ = f(.08 + .21 * k, 1); s.tube([q_ + Z * .012, q_ + Vector((.006 * (k - 2), -.002, -.070 - .012 * (k % 2)))], [.015, .011], (RS, .1), seg=3, per=1, caps=(0, 0))
    s.loft([[o + Vector((x_, y_, z_)) for x_ in (-.080, -.040, 0, .040, .080)] for y_, z_ in ((.030, -.045), (.030, .012), (0, .034), (-.050, .022), (-.062, -.045))], [(RS, .1)] * 5, closed=False)
    return A(n, {'body': (None, [b.obj()]), 'scarf': (o * U, [s.obj()])})


if __name__ == '__main__':
    ids = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bad = [i for i in ids if i.split(':')[0] not in REG]; assert not bad, bad
    export('xwear' if ids else 'wear', [REG[i](i) for i in (ids or REG)])
