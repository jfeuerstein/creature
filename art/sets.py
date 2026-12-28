"""Close sets: small film sets the camera leans into (from -Y, 50 degrees down, portrait).  Pack `sets`.
tools/blender.sh art/sets.py             builds everything into public/models/sets.glb
tools/blender.sh art/sets.py basinA      builds just that one into the scratch pack public/models/xsets.glb

Every set is built the same way: a displaced floor mesh that swells into a rim, rocks sunk into the rim in overlapping
tiers, then crusts, sponge, weed, anemones, shells and pebbles pressed onto whatever surface they land on.
The middle stays quiet: that is where the player works. Units are game units, as in shore.py.
"""
import shore
from shore import *

REG = {}
def scene(*names):
    def deco(fn):
        for n in names: REG[n] = fn
        return fn
    return deco


# ---------------------------------------------------------------- helpers
def steps(a, b, d): n = max(1, round((b - a) / d)); return [a + (b - a) * i / n for i in range(n)]
def terrain(name, xs, ys, h, paint, shade_=None, k=1.0):
    """a clay floor: heights h(x, y) on a grid of columns xs and rows ys (space them closer where there are ripples).
    The shading comes from the full height function, so few triangles still show soft ridges. k exaggerates it."""
    hh = shade_ or h; e = .04; nx, ny = len(xs), len(ys); V, N, C = [], [], []
    for y in ys:
        for x in xs:
            z = h(x, y); n = Vector((-(hh(x + e, y) - hh(x - e, y)) / (2 * e) * k, -(hh(x, y + e) - hh(x, y - e)) / (2 * e) * k, 1)).normalized(); V.append(Vector((x, y, z))); N.append(n); C.append(paint(V[-1], n))
    F = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i; b, c, d = a + 1, a + nx + 1, a + nx; F += [(a, b, c), (a, c, d)] if abs(V[a].z - V[c].z) < abs(V[b].z - V[d].z) else [(a, b, d), (b, c, d)]
    return mesh(name, V, F, C, normals=N)


def ripple(x, y, wl=.75, seed=0, bend=.35):
    """0 to 1 wind and wave ridges running across the view, forking a little"""
    s = math.sin(2 * math.pi * (y + bend * nz((x, y * .8, 0), .42, seed) * 2 + .10 * math.sin(x * .9 + seed)) / wl + 1.1 * nz((x, y, 0), .9, seed + 3)); return (.5 + .5 * s) ** 1.4


def terrace(z, st=.42, hard=.75):
    """turn a slope into ledges"""
    q = z / st; i = math.floor(q); f = q - i; return st * (i + f * (1 - hard) + hard * sm(.55, 1, f))


def seabed(base, alt, crust=None, crust2=None, dry=None, top=2.0, dark='#2E3138', gloss=.35, moss=None, low_=.55, seed=0, bed=None, stain=None):
    """rock colours for a set, by world height: dark wet cracks, crusts at the waterline, paler dry tops"""
    def f(p, n):
        c = mix(base, alt, .5 + 1.2 * nz(p, .9, seed)); g = gloss
        if bed: c = mix(c, bed, sm(.35, .8, math.sin((p[2] + .12 * p[0] + .30 * nz(p, .6, seed + 7)) * 8.5)) * .55 * (1 - .6 * sm(.5, .9, n[2])))
        c = mix(c, stain, sm(.12, .38, nz(p, .7, seed + 11)) * .45) if stain else c
        if dry: c = mix(c, dry, sm(.2, .8, n[2]) * sm(top * .3, top * .85, p[2] + .5 * nz(p, .8, seed + 1)) * .85)
        if moss: c = mix(c, moss, sm(.15, .7, n[2]) * sm(-.25, .15, nz(p, .8, seed + 2)) * .9)
        z = p[2] + .35 * nz(p, 1.0, seed + 4); t = sm(.0, .2, z) * (1 - sm(low_, low_ + .35, z))
        if crust: c = mix(c, crust, t * sm(-.12, .10, nz(p, .75, seed + 5)) * .45)
        if crust2: c = mix(c, crust2, t * sm(.02, .2, nz(p, .9, seed + 9)) * .45)
        k = 1 - sm(-.55, .35, n[2]); return mix(c, dark, k * .55), g
    return f


VIEW = Vector((0, -.64, .77))
def boulder(name, at, size, ro, paint, tris=90, skin=None, tilt=(0, 0), sink=.12, **k):
    """a rock of the rim: placed, painted by its place in the set, and trimmed where it is buried or faces away"""
    o = rock(name, size, k.pop('seed', 0), tris, paint, settle=False, **k); g = skin.down(at[0], at[1])[0].z if skin and len(at) == 2 else (at[2] if len(at) > 2 else 0); put(o, (at[0], at[1], g - sink), (tilt[0], tilt[1], ro)); fix(o)
    return strip(o, {f.index for f in o.data.polygons if f.normal.dot(VIEW) < -.3}) if at[1] > 4.4 else o


def pebbles(b, skin, R, pts, cols, r=(.06, .17), gloss=.45, seg=6):
    for x, y in pts: h = skin.down(x, y); q = R.uniform(*r); b.dome(h[0], h[1] + Vector((0, 0, .6)), q, q * R.uniform(.5, .8), (R.choice(cols), gloss), seg=seg if q > .1 else 5, sq=(1, R.uniform(.65, 1)))
def around(R, n, rx, ry, a0=0, a1=2 * math.pi, spread=.35):
    """points scattered along an ellipse: the foot of the walls"""
    return [((rx + R.gauss(0, spread)) * math.cos(a), (ry + R.gauss(0, spread)) * math.sin(a)) for a in [R.uniform(a0, a1) for _ in range(n)]]


def bloom(b, p, n, r, c1, c2, tip, k=10, seg=3, style='open'):
    """a low-poly open anemone on any surface"""
    u, v, n = frame((Vector(n) + Vector((0, -.35, .5))).normalized()); p = Vector(p); at = lambda q, a, z: p + (u * math.cos(a) + v * math.sin(a)) * q * r + n * z * r
    S = 7; b.loft([[at(q, 2 * math.pi * j / S, z) for j in range(S)] for q, z in ((1.0, -.12), (.78, .35), (.86, .68), (.5, .74))], [(mix(c1, '#1E1014', .3), .5), (c1, .5), (mix(c1, '#FFFFFF', .1), .55), (c2, .5)], None, at(0, 0, .66), cb=(mix(c1, '#1E1014', .35), .5))
    for i in range(k):
        o = i % 2; a = i * 2 * math.pi / k + b.R.uniform(-.12, .12); l = b.R.uniform(.88, 1.12); w = b.R.uniform(-.35, .35)
        pts = [at(.62 - .2 * o, a, .66), at((1.05 - .3 * o) * l, a + w * .4, .98 + .32 * o), at((1.5 - .5 * o) * l, a + w, .95 + .6 * o)] if style == 'open' else [at(.55 - .2 * o, a, .6), at((1.1 - .35 * o) * l, a + w, 1.0 + .3 * o), at((1.9 - .5 * o) * l, a + w * 2.2, .75 + .7 * o)]
        b.tube(pts, [.15 * r, .15 * r, .09 * r], grad([c2, mix(c2, tip, .5), tip], .55), seg=seg, per=1, caps=(0, 1))


def sponge(b, skin, p, n, r, c, R, holes=3, h=.10):
    """a swollen crust with little chimneys"""
    b.pad(skin, p, n, r, (c, .3), h=h, seg=10, wob=.35, top=(mix(c, '#FFE9C0', .18), .3), bump=.02, sq=(1, R.uniform(.65, .95)))
    u, v, m = frame(n)
    for i in range(holes): q = p + pol(1, 0).x * u * R.uniform(-.55, .55) * r + v * R.uniform(-.5, .5) * r; k = skin.near(q); b.barnacle(k[0] + k[1] * h * .75, k[1], r * R.uniform(.16, .26), col=mix(c, '#FFE9C0', .25), seg=6, dark=mix(c, '#2A1210', .7))


def crusts(b, skin, R, spots, cols, n, r=(.3, .55), h=.05):
    """press n patches where the rock is even enough, some with a small neighbour in another colour"""
    k = 0
    for p, q in spots:
        w = fit(skin, p, q, R.uniform(*r))
        if not w: continue
        c = R.choice(cols); b.pad(skin, p, q, w, (c, .3), h=h, seg=10, wob=.24, sq=(1, R.uniform(.7, 1))); k += 1
        if k % 3 == 0: u, v, _ = frame(q, R.uniform(0, 6)); g = skin.near(p + u * w * 1.1); w2 = fit(skin, g[0], g[1], w * .5, .1); w2 and b.pad(skin, g[0], g[1], w2, (R.choice(cols), .3), h=h * .8, seg=8, wob=.2)
        if k >= n: return


def hang(b, skin, R, starts, d, l, cs, w=.115, k=5, lift=.045, fan=.22, gloss=.5, crest=.8):
    """clumps of weed draped over the rocks. Each strand starts on the nearest shoulder, runs along d over the
    surface, and hangs straight down where the rock drops away"""
    d = Vector((d[0], d[1], 0)).normalized(); side = Vector((-d.y, d.x, 0))
    for i, (x, y) in enumerate(starts):
        o = max((Vector((x, y, 0)) + d * crest * f / 5 for f in range(6)), key=lambda q: skin.down(q.x, q.y)[0].z)
        for q in range(k):
            e = (q - (k - 1) / 2); a = math.atan2(d.y, d.x) + e * fan + R.uniform(-.12, .12); L_ = l * R.uniform(.62, 1.12); at = o + side * e * w * 1.35 + d * R.uniform(-.12, .12); z = skin.down(at.x, at.y)[0].z; ph = R.uniform(0, 6); P = [Vector((at.x, at.y, z + lift + .02))]; ds = L_ / 16; run = 0
            for t in range(16):
                aa = a + .55 * math.sin(t * .33 + ph); st = pol(ds, aa); n_ = at + st; g = skin.down(n_.x, n_.y)[0].z
                if g < z - ds * 1.1: at = at + st * .22; z -= ds; g2 = skin.down(at.x, at.y)[0].z; z = max(z, g2)
                elif g > z + ds * 1.6: break
                else: at = n_; z = g
                P.append(Vector((at.x, at.y, z + lift + .035 * ((q * 2 + i) % 3))))
            if len(P) < 7: continue
            n = len(P) - 1; pts = [P[round(n * f)] for f in (0, .25, .5, .75, 1)]; strap(b, pts, [w * .55, w, w * 1.05, w * .9, w * .5], grad(cs[(i + (q > 1)) % len(cs)], gloss), per=1, flat=.2)


def level(skin, p, n, r):
    """is the surface round here even enough to press a patch on?"""
    u, v, n = frame(n)
    for j in range(8):
        h = skin.cast(p + (u * math.cos(j * .785) + v * math.sin(j * .785)) * r * .95 + n * r * .7, -n, r * 1.4)
        if not h or h[1].dot(n) < .5 or abs((h[0] - p).dot(n)) > r * .5: return False
    return True
def fit(skin, p, n, r, least=.16):
    while r > least:
        if level(skin, p, n, r): return r
        r *= .8
    return 0


def bed(b, skin, x, y, m, R, r=.085):
    """a tight clump of mussels, round ends up"""
    for i in range(m): a = i * 2.4 + R.uniform(-.2, .2); q = skin.down(x + r * i ** .62 * math.cos(a), y + r * i ** .62 * math.sin(a)); mussel(b, q[0] - q[1] * .05, (q[1] + pol(.10 + .22 * i ** .5, a) + pol(.3, i * 1.7)).normalized(), pol(1, a + 1.2 * i, .4), R.uniform(.34, .46), R)


def tidy(objs, more=(), dirs=18):
    """remove rock faces that are walled in by other rocks: nobody will ever see them"""
    S_ = Skin(list(objs) + list(more)); D = []
    for i in range(dirs): z = .02 + .96 * (i + .5) / dirs; a = i * 2.4; q = math.sqrt(1 - z * z); D.append(Vector((q * math.cos(a), q * math.sin(a), z)))
    out = []
    for o in objs:
        me = o.data; C = PAINT[o.name]; gone = set()
        for f in me.polygons:
            c = f.center / U; n = f.normal; pts = [c + n * .03] + [c.lerp(me.vertices[i].co / U, .8) + n * .03 for i in f.vertices]
            if all(S_.cast(p, d, 6) for p in pts for d in D): gone.add(f.index)
        if len(gone) == len(me.polygons): bpy.data.objects.remove(o); continue
        out.append(strip(o, gone))
    return out
def strip(o, gone):
    """drop faces but keep colours and custom normals of the vertices that stay"""
    if not gone: return o
    me = o.data; C = PAINT[o.name]; nn = [Vector(l.vector) for l in me.corner_normals]; vn = {}; live = [q for q in me.polygons if q.index not in gone]
    for q in live:
        for li in q.loop_indices: vn.setdefault(me.loops[li].vertex_index, nn[li])
    order = sorted(vn); idx = {v: i for i, v in enumerate(order)}; new = mesh(o.name.strip('~') + 'k', [me.vertices[i].co / U for i in order], [tuple(idx[v] for v in q.vertices) for q in live], [C[i] for i in order], normals=[vn[i] for i in order]); bpy.data.objects.remove(o); return new


OLIVE = [['#4A4420', '#7C7430', '#AFA048'], ['#5A3E1C', '#8E682C', '#C79C46'], ['#46501F', '#73822F', '#A9B048']]
GREEN = [['#2F5E26', '#5C9A34', '#A9D65A'], ['#3E6E2A', '#74AC3C', '#C4E070'], ['#2A5230', '#4E8A40', '#8CC458']]
REDS = [['#4E1626', '#96283E', '#D2596C'], ['#5E1A20', '#A83A3C', '#DE7A6A']]


# ---------------------------------------------------------------- the three rock pools
BASIN = {
    'basinA': dict(sand=('#EBCFA2', '#C39A6A'), rock=('#DDD2BF', '#B9A994'), dry='#F3EADA', bed='#A8957F', stain='#D9B489', crust='#DE7D94', crust2='#B28CC0', k=13, strata=.17, sf=3.0, seed=1,
                   pads=['#E58799', '#D9647F', '#F0A7A8', '#B99ACB'], sponge=['#EFA25A', '#E8827E'], limp=('#EADFC8', '#B79A84'), peb=['#F4EBDA', '#DDA59C', '#A9A7A8', '#E9DCC2', '#8E8F96', '#C97F6E'], wl=.78, amp=.075),
    'basinB': dict(sand=('#B79876', '#735E4E'), rock=('#46526A', '#5F6C7E'), dry='#8B96A2', bed='#2E3746', stain='#7A5A48', crust='#9A5A48', crust2='#7A4A6A', k=18, strata=.17, sf=3.4, seed=2,
                   pads=['#E9812F', '#F0A03C', '#D65F2E', '#C44B4B'], sponge=['#F08A2E', '#EDA63A'], limp=('#A3ABB4', '#626C7A'), peb=['#4E5A6C', '#6C7886', '#39424F', '#A9765A', '#D8CDB8', '#8A94A0'], wl=.70, amp=.065),
    'basinC': dict(sand=('#D3B983', '#8A8350'), rock=('#6E6C58', '#575F48'), dry='#A8A488', bed='#45483A', stain='#8E7A4A', crust='#C98A96', crust2='#4E7E4A', k=11, strata=.13, sf=2.6, seed=3, moss='#667F3E',
                   pads=['#D98A9C', '#86A848', '#C9A646'], sponge=['#E3B34A', '#7FA84A'], limp=('#B5B287', '#767A54'), peb=['#6E7060', '#8C8A72', '#B5A684', '#D9CDB0', '#55604A', '#B5705A'], wl=.85, amp=.07),
}
def bowl(x, y, d):
    """height of the pool floor and its rim. Clear for |x| < 3, |y| < 3.5"""
    s = d['seed']; w = .45 * nz((x, y, 0), .55, s); fl = .10 + .06 * nz((x, y, 0), .5, s + 1) + .05 * sm(1, 3, abs(x)); q = (max(0, abs(x) + w - 3.0) / 1.6) ** 2; b = max(0, y + w - 3.4 - .03 * x * x) / 2.4; e = min(1, math.sqrt(q + b * b))
    side = .75 * (.25 + .75 * sm(-5.2, -2.2, y)); H = side + (1.7 - side) * sm(2.2, 5.0, y); return fl, sm(0, 1, e) * H


def rim(n, sk, paint, R, seed, back=(1.9, 2.4, 2.0), sides=True, tris=1.0, jit=.12, **kw):
    """overlapping tiers round a pool: low slabs at the water's edge, shoulders on them, big rocks behind"""
    T = [(-2.55, 4.15, (3.0, 1.6, .56), .10, .08, .42), (.05, 4.3, (2.9, 1.5, .44), -.04, .08, .42), (2.6, 4.1, (2.9, 1.6, .60), -.12, .08, .42)]
    T += [(-3.9, 4.9, (2.9, 2.0, 1.20), .2, .15, .55), (-1.35, 4.95, (2.9, 1.7, 1.0), .02, .12, .5), (1.35, 5.0, (2.8, 1.6, .9), -.05, .12, .5), (3.95, 4.8, (2.8, 2.1, 1.3), -.22, .15, .55)]
    T += [(-3.2, 6.2, (3.9, 2.3, back[0]), .1, .3, .7), (.35, 6.35, (4.2, 2.2, back[1]), -.05, .3, .7), (3.7, 6.1, (3.9, 2.4, back[2]), -.1, .3, .7)]
    if sides:
        for s, ys in ((-1, (2.95, 1.05, -.95, -2.9, -4.9)), (1, (2.75, .75, -1.25, -3.2, -5.1))): T += [(s * (3.85 + .12 * (i % 2)), y, (1.9, 2.65, (.62, .46, .56, .40, .34)[i] * (1 if s < 0 else (.8, 1.2, .8, 1.15, .9)[i])), s * (-.06 + .1 * (i % 2)), .06, .42) for i, y in enumerate(ys)]
        T += [(-4.75, 2.2, (1.9, 2.6, 1.15), .1, .15, .6), (-4.8, -.4, (1.8, 2.5, .95), -.1, .15, .55), (-4.75, -3.0, (1.7, 2.6, .7), .1, .15, .55), (4.8, 1.8, (1.9, 2.8, 1.05), -.1, .15, .6), (4.75, -1.0, (1.8, 2.5, .9), .1, .15, .55), (4.75, -3.7, (1.7, 2.5, .65), -.1, .15, .55)]
    out = []
    for i, (x, y, sz, ro, sink, flat) in enumerate(T):
        sz = tuple(v * R.uniform(.92, 1.10) for v in sz); out.append(boulder(f'{n}r{i}', (x + R.uniform(-jit, jit), y + R.uniform(-jit, jit) * .7), sz, ro + R.uniform(-.12, .12), paint, tris=int((40 + 9.5 * sz[0] * sz[1]) * tris), skin=sk, sink=sink, flat=flat, seed=seed * 40 + i, planes=7 + i % 3, zr=(-.2, .5), tilt=(R.uniform(-.03, .09), R.uniform(-.05, .05)), **kw))
    return out


def foot(R, rs, k=1, lo=.05, hi=1.3, gap=.45, wx=4.2):
    """spots on the faces that look at the camera or the pool, near the water"""
    sp = []
    for o in rs: sp += pick(o, R, k, lambda p, q: lo < p.z < hi and abs(p.x) < wx and q.z < .92 and (q.y < .1 or q.x * p.x < 0), gap)
    R.shuffle(sp); return sp


@scene(*BASIN)
def basin(n):
    d = BASIN[n]; R = random.Random(n); seed = d['seed']; A_, B_, C_ = (n[-1] == c for c in 'ABC')
    def h(x, y): fl, r = bowl(x, y, d); calm = (.35 + .65 * sm(.8, 3.2, math.hypot(x, y * .75))) * (.65 + 1.1 * abs(nz((x, y, 0), .5, seed + 8))); return fl + d['amp'] * ripple(x, y, d['wl'], seed) * calm * (1 - sm(.02, .25, r)) + terrace(r, .40, .7) + .08 * nz((x, y, 0), 1.3, seed + 6) * sm(.05, .4, r)
    rk = seabed(*d['rock'], crust=d['crust'], crust2=d['crust2'], dry=d['dry'], moss=d.get('moss'), seed=seed, bed=d['bed'], stain=d['stain'])
    def paint(p, nn):
        fl, r = bowl(p.x, p.y, d); t = ripple(p.x, p.y, d['wl'], seed) * (.45 + .55 * sm(.8, 3.2, math.hypot(p.x, p.y * .75))) + .25 * (1 - sm(.8, 3.2, math.hypot(p.x, p.y * .75))); c = mix(d['sand'][1], d['sand'][0], .25 + .75 * t + .35 * nz(p, 1.1, seed)); g = .42 - .2 * t
        c = mix(c, mix(d['sand'][1], '#3E3A34', .35), sm(.0, .12, r) * .6); k = sm(.08, .22, r); rc, rg = rk(p, nn); return mix(c, rc, k), g + (rg - g) * k
    xs = steps(-5.6, -3.4, .73) + steps(-3.4, 3.4, .68) + steps(3.4, 5.6, .73) + [5.6]; ys = steps(-8.6, -5.0, .6) + steps(-5.0, 3.7, .27) + steps(3.7, 7.4, .6) + [7.4]
    fl = terrain(n + 'f', xs, ys, h, paint, k=1.3); sk = Skin(fl); rs = rim(n, sk, rk, R, seed, k=d['k'], strata=d['strata'], sf=d['sf'], dent=.07); S_ = Skin(rs + [fl]); b = Bag(n + 'b'); sp = foot(R, rs[:7] + rs[10:20], 3); sg = [(p, q, fit(S_, p, q, .42, .22)) for p, q in sp[:14]]; sg = [g for g in sg if g[2]][:4]; [sponge(b, S_, p, q, w, d['sponge'][i % 2], R) for i, (p, q, w) in enumerate(sg)]; crusts(b, S_, R, [g for g in sp if all((g[0] - h[0]).length > .6 for h in sg)], d['pads'], 8 if C_ else 13, (.36, .62))
    for o in rs[3:7] + rs[10:14] + rs[15:18]: barnacles_on(b, o, R, 2, (.07, .14), lambda p, q: q.z > .4 and p.z > .45 and abs(p.x) < 4.3, .18, seg=5)
    for o in (rs[1], rs[11], rs[16]): [limpet(b, p, q, R.uniform(.14, .2), R, cols=d['limp']) for p, q in ([] if C_ else pick(o, R, 1, lambda p, q: q.z > .5 and abs(p.x) < 4, .3))]
    # pebbles gathered at the foot of the walls, a few strays in the corners
    pts = [q for q in around(R, 80, 3.0, 3.4, -.5, math.pi + .5, .12) if (abs(q[0]) > 2.7 or q[1] > 3.1) and S_.down(*q)[0].z < .35][:16 if C_ else 20] + [(R.choice((-1, 1)) * R.uniform(2.55, 3.1), R.uniform(-5.2, -1)) for _ in range(9)]
    pebbles(b, S_, R, pts, d['peb'])
    an = lambda x, y: S_.down(x, y)
    if A_:
        for o in rs[3:10]:       # flint nodules in the chalk
            for p, q in pick(o, R, 2, lambda p, q: q.y < -.1 and q.z < .85 and abs(p.x) < 4.2, .5): r = R.uniform(.09, .16); b.pad(S_, p, q, r * 1.7, ('#F7F0E2', .2), h=.03, seg=7); b.dome(p, q, r, r * .7, ('#454C58', .65), seg=6)
        for x, y, r in ((-2.95, 3.0, .30), (-2.45, 3.55, .22), (3.1, 2.35, .27)): bloom(b, *an(x, y), r, '#C4567E', '#F2A7B4', '#FBE3DC')
        bloom(b, *an(2.65, 3.45), .24, '#7E9A54', '#A9D07A', '#C487D0', style='long'); bloom(b, *an(-3.35, -1.6), .22, '#7E9A54', '#A9D07A', '#C487D0', style='long')
        for x, y, r in ((-.55, 3.85, .34), (.0, 4.0, .26), (3.25, -2.6, .3)): b.ruffle(an(x, y)[0] + Z * .06, (0, -.5, 1), r, grad(GREEN[1], .5), seg=11, wave=.22, lift=.35)
        for i in range(9): a = i * 2.4; q = an(-3.2 + .035 * i * math.cos(a), 1.35 + .05 * i * math.sin(a)); b.tube([q[0], q[0] + pol(.12, a, .16), q[0] + pol(.2, a, .3)], [.04, .05, .035], grad(['#B65A7C', '#E58FA6', '#FBE0DE'], .2), seg=3, per=1)
        for x, y, r in ((-1.7, 3.55, .34), (-1.35, 3.75, .26), (1.55, 3.6, .30), (-3.3, .1, .28)): b.ruffle(an(x, y)[0] + Z * .06, (0, -.6, 1), r, grad(REDS[0], .5), seg=11, wave=.26, lift=.45)
    if B_:
        for x, y, r in ((-2.8, 3.25, .30), (3.15, 2.0, .28), (3.05, -1.7, .24)): bloom(b, *an(x, y), r, '#9E2A26', '#D2473A', '#F2978A')
        bed(b, S_, 1.75, 3.85, 7, R); bed(b, S_, -3.35, -.6, 6, R); bed(b, S_, -3.5, 2.1, 5, R)
        for i, (x, y) in enumerate(((-2.7, -2.9), (2.9, -3.3), (2.75, 2.9), (-2.75, 1.6), (-1.0, 3.6), (3.1, .6))): rs.append(boulder(f'{n}s{i}', (x, y), (R.uniform(.5, .95), R.uniform(.35, .6), .13), R.uniform(0, 3), seabed('#56637A', '#6E7C8E'), tris=40, skin=S_, sink=.03, planes=5, k=18, flat=.4, seed=i, tilt=(R.uniform(-.15, .15), R.uniform(-.2, .2)), lump=.02, dents=0))
        hang(b, S_, R, [(-2.2, 5.2), (.7, 5.2), (2.9, 5.0)], (0, -1), 1.5, OLIVE, k=6); hang(b, S_, R, [(4.4, -.9)], (-1, -.3), 1.0, OLIVE, k=4); hang(b, S_, R, [(-4.3, -1.9)], (1, -.2), .9, REDS, k=5, fan=.4)
    if C_:
        hang(b, S_, R, [(-2.7, 5.4), (-1.0, 5.3), (.9, 5.4), (2.6, 5.3)], (0, -1), 1.7, GREEN[:2] + OLIVE[:1], k=5)
        for sx in (-1, 1): hang(b, S_, R, [(sx * 4.4, y) for y in ((1.9, -1.5, -3.9) if sx < 0 else (.4, -2.6))], (-sx, -.35), 1.3, OLIVE[:2] + GREEN[1:], k=4)
        for x, y, r in ((-2.9, 2.9, .28), (3.0, 2.7, .30)): bloom(b, *an(x, y), r, '#8A8F4A', '#A5CE6A', '#C487D0', style='long')
        bloom(b, *an(-3.2, -.9), .26, '#B8402E', '#E2664A', '#F6B39A'); bloom(b, *an(2.35, 3.65), .22, '#B8402E', '#E2664A', '#F6B39A')
        for x, y, r in ((-1.6, 3.75, .36), (-2.05, 3.65, .26), (3.3, .9, .32), (-3.4, 1.2, .3)): b.ruffle(an(x, y)[0] + Z * .06, (0, -.4, 1), r, grad(GREEN[R.randrange(3)], .5), seg=11, wave=.24, lift=.4)
    shell_fan(b, an(-2.55, -3.6)[0] + Z * .02, .22, '#F2E2C4', '#C98A5A', rot=.8, S=6); shell_spire(b, an(2.7, -2.2)[0] - Z * .02, .30, .09, '#EADCC0', '#B08D66', rot=2.4, S=5, whorls=2)
    rs = tidy(rs, [fl]); print('PARTS', n, 'floor', K._tris(fl), 'rocks', sum(K._tris(o) for o in rs), len(rs), 'bits', b.tris()); return A(n, [fl] + rs + [b.obj()], ao=.07)



# ---------------------------------------------------------------- the burrow
@scene('crevice')
def crevice(n):
    """a rock face with one dark doorway at floor level, and the doorstep of someone who eats well"""
    R = random.Random(5); seed = 5; MW, MH, Y0 = .74, 1.5, 2.75; rk = seabed('#6B6670', '#84735F', crust='#C9728A', crust2='#D98A3C', dry='#B8AC98', bed='#3F3B44', stain='#9A6A48', top=3.4, low_=.7, seed=seed)
    def face(x, z): return Y0 + .50 * z + .20 * math.sin(z * 4.2 + .7 * x + 1.5 * nz((x, 0, z), .5, 2)) * sm(.8, 1.6, math.hypot(x, z)) - .30 * sm(1.2, 4.5, abs(x)) * (4.4 - min(4.4, z)) / 2.2 + .30 * nz((x, 0, z), .8, 3)
    N = 23; V = []; C = []; prof = [('t', .60, 2.6), ('t', .80, 1.3), ('t', .95, .35), ('t', 1.06, -.06), ('f', .12, -.10), ('f', .26, 0), ('f', .42, 0), ('f', .58, 0), ('f', .76, 0), ('f', 1.0, 0)]
    for k, (m, r, dy) in enumerate(prof):
        row = []; cc = []
        for j in range(N):
            a = math.pi * j / (N - 1); ax, az = MW * math.cos(a) * (1 + .10 * math.sin(3 * a + 1)), MH * math.sin(a) ** .8 * (1 + .07 * math.sin(5 * a)); fx = max(-5.6, min(5.6, 8 * math.cos(a))); fz = min(4.3, 6.4 * math.sin(a))
            if m == 't': x, z = ax * r, az * r; y = Y0 + .50 * z + dy
            else: x, z = ax * 1.05 + (fx - ax) * r, az * 1.05 + (fz - az) * r; y = face(x, z) + dy
            p = Vector((x, y, z - .02)); row.append(p); q = rk(p, Vector((0, -.8, .55))); cc.append(((L('#0B0A0C'), 0), (L('#100E11'), 0), (mix(q[0], '#141014', .82), .2), (mix(q[0], '#2A2026', .35), .4))[k] if k < 4 else q)
        V.append(row); C.append(cc)
    f_ = Bag(n + 'w'); f_.loft([v[::-1] for v in V], [c[::-1] for c in C], closed=False); f_.loft([V[0][::-1]], [(L('#070608'), 0)], Vector((0, Y0 + 2.5, .4)), None, ca=('#070608', 0), closed=False); wall = f_.obj()
    def spill(x, y): return math.hypot(x * .8, y - Y0)
    def h(x, y):
        s_ = spill(x, y); rip = (.5 + .5 * math.sin(2 * math.pi * (s_ + .25 * nz((x, y, 0), .6, 4)) / .72 + nz((x, y, 0), .9, 7))) ** 1.4; e = min(1, max(0, abs(x) + .4 * nz((x, y, 0), .6, 1) - 3.0) / 1.7); return .10 + .10 * sm(3.2, .6, s_) * sm(1.6, .4, abs(x)) + .055 * rip * sm(.8, 2.2, s_) * (.45 + .55 * sm(5.5, 2, s_)) * (1 - e) + terrace(.9 * e * e * (3 - 2 * e) * (.3 + .7 * sm(-5, -1.5, y)), .3, .7)
    def paint(p, nn):
        s_ = spill(p.x, p.y); rip = .5 + .5 * math.sin(2 * math.pi * (s_ + .25 * nz(p, .6, 4)) / .72); c = mix('#8E6F55', '#D8B888', .35 + .5 * rip * sm(.8, 2.2, s_) + .3 * nz(p, 1.2, 2)); c = mix(c, '#141012', sm(Y0 - .45, Y0 + .25, p.y) * sm(1.5, .7, abs(p.x))); c = mix(c, '#4A3A32', sm(1.4, .3, s_) * .4); k = sm(.18, .4, p.z) * sm(2.7, 3.2, abs(p.x)); q = rk(p, nn); return mix(c, q[0], k), .4
    xs = steps(-5.6, -3.2, .8) + steps(-3.2, 3.2, .53) + steps(3.2, 5.6, .8) + [5.6]; ys = steps(-8.0, -4.6, .7) + steps(-4.6, 3.4, .27) + [3.4, 4.2, 5.4]; fl = terrain(n + 'f', xs, ys, h, paint, k=1.3); sk = Skin([fl])
    T = [(-1.86, 2.85, (1.6, 1.2, 1.25), .35, .1, .6), (1.90, 2.8, (1.6, 1.3, .85), -.3, .08, .5), (-3.2, 2.7, (2.3, 1.8, .75), .25, .08, .45), (3.3, 2.5, (2.2, 1.8, 1.05), -.3, .08, .5),
         (-3.95, 1.0, (2.0, 2.5, .62), .0, .06, .42), (3.9, .6, (2.0, 2.6, .5), .06, .06, .42), (-4.0, -1.2, (1.9, 2.5, .48), .1, .06, .42), (3.95, -1.7, (1.9, 2.4, .6), -.1, .06, .42), (-4.0, -3.4, (1.9, 2.3, .4), -.05, .06, .42), (4.0, -3.9, (1.9, 2.3, .4), .1, .06, .42),
         (-4.8, 2.6, (1.9, 2.4, 1.5), .1, .1, .6), (4.8, 2.0, (1.9, 2.6, 1.3), -.1, .1, .6), (-4.8, -.2, (1.7, 2.6, .95), 0, .1, .55), (4.8, -.6, (1.7, 2.4, .9), .05, .1, .55)]
    rs = [boulder(f'{n}r{i}', (x, y), sz, ro, rk, tris=int(46 + 11 * sz[0] * sz[1]), skin=sk, sink=sink, flat=fl_, seed=300 + i, planes=7 + i % 3, zr=(-.2, .5), k=14, strata=.15, sf=3.2, tilt=(R.uniform(-.03, .08), R.uniform(-.05, .05))) for i, (x, y, sz, ro, sink, fl_) in enumerate(T)]
    lin_ = [(.0, 3.98, 1.50, (2.7, 1.2, .6), .05), (-2.7, 3.75, 1.75, (2.8, 1.5, .8), .1), (2.6, 3.8, 1.6, (3.0, 1.5, .7), -.1), (-.3, 4.75, 2.45, (3.2, 1.5, .8), -.05), (-4.0, 4.6, 2.6, (2.8, 1.8, 1.2), .15), (3.3, 4.7, 2.5, (3.4, 1.8, 1.1), -.15), (.3, 5.3, 3.3, (4.4, 1.9, 1.1), .03)]
    rs += [boulder(f'{n}l{i}', (x, y, z), sz, ro, rk, tris=int(50 + 12 * sz[0] * sz[1]), sink=0, open_=False, cut=0, flat=.55, flatb=.6, seed=340 + i, zr=(-.2, .5), k=14, strata=.16, sf=3.4, tilt=(.10, .04 * (-1) ** i)) for i, (x, y, z, sz, ro) in enumerate(lin_)]
    S_ = Skin(rs + [fl, wall]); b = Bag(n + 'b')
    sp = foot(R, rs[:10], 2) + [q for q in foot(R, rs[14:20], 3, lo=1.0, hi=3.6)]; R.shuffle(sp); sg = [(p, q, w) for p, q in sp[:16] for w in [fit(S_, p, q, .45, .22)] if w][:4]; [sponge(b, S_, p, q, w, ('#EF8A34', '#E9A94A')[i % 2], R) for i, (p, q, w) in enumerate(sg)]
    crusts(b, S_, R, [g for g in sp if all((g[0] - h_[0]).length > .6 for h_ in sg)], ['#DE7A92', '#C9587A', '#E59A5A', '#B48AC0'], 15, (.32, .58))
    for i, (x, y, r) in enumerate(((-1.2, 2.15, .24), (1.3, 2.1, .20), (-2.6, 2.05, .26), (2.75, 1.75, .28))): bloom(b, *S_.down(x, y), r, *(('#A8302C', '#D9503F', '#F5A896'), ('#C4567E', '#F2A7B4', '#FBE3DC'))[i % 2])
    hang(b, S_, R, [(-1.5, 4.6), (1.5, 4.6), (-3.1, 4.4), (3.1, 4.5)], (0, -1), 1.25, OLIVE, k=6); hang(b, S_, R, [(-4.4, -.6)], (1, -.2), 1.0, REDS, k=5); hang(b, S_, R, [(4.4, -1.6)], (-1, -.3), 1.1, OLIVE, k=5)
    for o in rs[14:18] + rs[2:8]: barnacles_on(b, o, R, 2, (.07, .14), lambda p, q: q.z > .3 and p.z > .4 and abs(p.x) < 4.4, .17, seg=5)
    # the midden: empty shells either side of the door, none in the way
    for i, (x, y, r) in enumerate(((-1.15, 1.95, .24), (-1.55, 1.5, .20), (1.1, 1.75, .26), (1.6, 1.25, .18), (-1.95, .9, .22), (2.1, .55, .2))): g = S_.down(x, y)[0] + Z * .02; (shell_fan(b, g, r, *(('#F2E2C4', '#C98A5A'), ('#F6D5C6', '#D9786E'))[i % 2], rot=R.uniform(0, 6), S=6) if i % 3 < 2 else mussel(b, g + Z * .05, pol(1, i), Z, r * 1.6, R))
    shell_spire(b, S_.down(1.45, 2.0)[0], .34, .11, '#EADCC0', '#B08D66', rot=.5, S=5, whorls=2); shell_spire(b, S_.down(-.95, 1.35)[0], .30, .09, '#F0DCD0', '#B8536A', rot=2.6, S=5, whorls=2)
    pebbles(b, S_, R, [(s * R.uniform(.75, 1.5), R.uniform(2.1, 2.75)) for s in (-1, 1) for _ in range(5)] + [(R.choice((-1, 1)) * R.uniform(2.6, 3.1), R.uniform(-4.5, 1.6)) for _ in range(12)], ['#C9BBA2', '#8B8790', '#A4705A', '#E9DCC4', '#5E5A64'])
    rs = tidy(rs, [fl, wall]); print('PARTS', n, 'floor', K._tris(fl), 'rocks', sum(K._tris(o) for o in rs), len(rs), 'bits', b.tris()); return A(n, [fl, wall] + rs + [b.obj()], ao=.08)


# ---------------------------------------------------------------- the surge gully
@scene('channel')
def channel(n):
    """water runs left to right: everything soft leans to the right"""
    R = random.Random(6); seed = 6; rk = seabed('#5C6A70', '#7C7568', crust='#CF7088', crust2='#8E6AA0', dry='#A9A79A', bed='#36424A', stain='#8A6A50', moss=None, top=2.6, seed=seed)
    bend = lambda x: .35 * math.sin(x * .55 + .4)
    def e_(x, y): return max(0, y - bend(x) - 2.15 + .4 * nz((x, y, 0), .7, 1)) / 1.5, max(0, -(y - bend(x)) - 2.15 + .4 * nz((x, y, 0), .7, 2)) / 1.3
    def flow(x, y): return .5 + .5 * math.sin(2 * math.pi * (y - bend(x)) / .62 + 1.6 * nz((x * .35, y, 0), 1.0, 5) + .8 * nz((x * .2, y * 2, 0), 1, 9))
    def h(x, y): a, c = e_(x, y); a, c = sm(0, 1, a), sm(0, 1, c); return .06 + .05 * flow(x, y) ** 1.5 * (1 - max(a, c)) + .06 * nz((x * .4, y, 0), .8, 3) + terrace(a * 1.5, .4, .7) + terrace(c * .7, .35, .7) + .08 * nz((x, y, 0), 1.2, 8) * max(a, c)
    def paint(p, nn): a, c = e_(p.x, p.y); f = flow(p.x, p.y); q = rk(p, nn); s_ = mix(mix('#7B8580', '#B9B6A2', .2 + .6 * f + .4 * nz((p.x * .35, p.y, 0), .9, 4)), '#D9C49A', sm(.05, .3, nz((p.x * .3, p.y, 0), .8, 12)) * .7); k = sm(.05, .3, max(a, c)); return mix(mix(s_, '#3E4A4C', sm(0, .08, max(a, c)) * .55), q[0], k), .55 - .2 * k
    xs = steps(-6.6, 6.6, .66) + [6.6]; ys = steps(-6.6, -2.6, .55) + steps(-2.6, 2.6, .235) + steps(2.6, 6.4, .6) + [6.4]; fl = terrain(n + 'f', xs, ys, h, paint, k=1.4); sk = Skin(fl); T = []
    for i in range(6): x = -5.6 + 2.2 * i + R.uniform(-.2, .2); T.append((x, 2.95 + bend(x), (2.7, 1.5, (.62, .48, .7, .5, .64, .5)[i]), R.uniform(-.15, .15), .06, .42))
    for i in range(5): x = -4.9 + 2.5 * i + R.uniform(-.2, .2); T.append((x, 4.05 + bend(x), (3.0, 1.9, (1.2, 1.5, 1.05, 1.4, 1.2)[i]), R.uniform(-.15, .15), .12, .55))
    for i in range(4): x = -5.0 + 3.3 * i; T.append((x, 5.4, (4.0, 2.2, (2.0, 2.4, 2.1, 2.3)[i]), R.uniform(-.1, .1), .3, .7))
    for i in range(6): x = -5.3 + 2.15 * i + R.uniform(-.2, .2); T.append((x, -2.95 + bend(x), (2.6, 1.6, (.40, .52, .36, .5, .4, .5)[i]), R.uniform(-.12, .12), .06, .42))
    for i in range(5): x = -4.8 + 2.4 * i + R.uniform(-.2, .2); T.append((x, -4.35 + bend(x), (2.9, 2.0, (.75, .6, .8, .62, .75)[i]), R.uniform(-.15, .15), .1, .45))
    for i in range(3): T.append((-3.8 + 3.8 * i, -5.9, (4.2, 2.0, .8), R.uniform(-.1, .1), .1, .5))
    rs = [boulder(f'{n}r{i}', (x, y), sz, ro, rk, tris=int(34 + 6.6 * sz[0] * sz[1]), skin=sk, sink=sink, flat=fl_, seed=400 + i, planes=7 + i % 3, zr=(-.2, .5), k=13, strata=.15, sf=3.0, tilt=(R.uniform(-.03, .08), .03)) for i, (x, y, sz, ro, sink, fl_) in enumerate(T)]
    S_ = Skin(rs + [fl]); b = Bag(n + 'b'); sp = foot(R, rs[:11] + rs[15:21], 2, hi=1.6); sg = [(p, q, w) for p, q in sp[:14] for w in [fit(S_, p, q, .42, .22)] if w][:4]; [sponge(b, S_, p, q, w, ('#E9A23C', '#E2743A')[i % 2], R) for i, (p, q, w) in enumerate(sg)]
    crusts(b, S_, R, [g for g in sp if all((g[0] - h_[0]).length > .6 for h_ in sg)], ['#DE7A92', '#C9587A', '#A77DB8', '#E7A0A8'], 11, (.34, .6))
    hang(b, S_, R, [(x, 4.0) for x in (-3.6, -1.6, .5, 2.4)], (.75, -.65), 1.6, OLIVE[:2] + GREEN[:1], k=6, fan=.12); hang(b, S_, R, [(-3.4, -2.5), (-.6, -2.5), (1.9, -2.6)], (1, .30), 1.3, GREEN[:2] + OLIVE[2:], k=5, fan=.12); hang(b, S_, R, [(-2.4, -4.2), (2.8, -4.3)], (1, .15), 1.5, OLIVE, k=5, fan=.12)
    bed(b, S_, 1.3, -3.4, 8, R); bed(b, S_, -1.9, -3.6, 6, R); bed(b, S_, 2.9, 3.1, 6, R)
    for o in rs[6:11] + rs[15:26]: barnacles_on(b, o, R, 2, (.07, .15), lambda p, q: q.z > .5 and abs(p.x) < 4.6 and p.z > .3, .18, seg=5)
    for x, y, r in ((-2.7, 2.35, .27), (3.3, 2.3, .25), (-.2, 2.55, .22), (3.4, -2.2, .24)): bloom(b, *S_.down(x, y + bend(x)), r, '#A8302C', '#D9503F', '#F5A896')
    pebbles(b, S_, R, [(R.uniform(-4.5, 4.5), bend(0) + s * R.uniform(1.75, 2.15) + .2 * s) for s in (1, 1, -1) for _ in range(6)], ['#E4DCC8', '#8E979A', '#5E6A70', '#B98A74', '#C9BBA2'], r=(.07, .2), gloss=.55)
    rs = tidy(rs, [fl]); print('PARTS', n, 'floor', K._tris(fl), 'rocks', sum(K._tris(o) for o in rs), len(rs), 'bits', b.tris()); return A(n, [fl] + rs + [b.obj()], ao=.07)


# ---------------------------------------------------------------- open sand
@scene('sandflat')
def sandflat(n):
    R = random.Random(7); WL = .82
    def amp(x, y): c = sm(1.0, 3.6, math.hypot(x, (y + .3) * .7)); return (.30 + .70 * c) * (.55 + 1.3 * abs(nz((x, y, 0), .38, 4)))
    def h(x, y): return .16 + .15 * nz((x, y, 0), .28, 2) + .115 * ripple(x, y, WL, 7, bend=.42) * amp(x, y) - .10 * sm(3.4, 6.5, y)
    def paint(p, nn): t = ripple(p.x, p.y, WL, 7, bend=.42) * amp(p.x, p.y); wet = sm(1.5, 5.0, p.y + .9 * nz(p, .5, 9)); c = mix('#A67C52', '#E0B988', .30 + 1.0 * t + .3 * nz(p, .8, 1)); c = mix(c, '#7A6250', wet * .55 * (1 - .5 * t)); c = mix(c, '#8A6244', (1 - sm(.0, .35, t)) * .35); return c, .30 + .28 * (1 - t) + .1 * wet
    xs = steps(-6.4, 6.4, .8) + [6.4]; ys = steps(-7.4, 7.2, .205) + [7.2]; fl = terrain(n + 'f', xs, ys, h, paint, k=1.35); S_ = Skin(fl); b = Bag(n + 'b')
    wv = lambda x, y: .262 - .012 * (y - 3) + .004 * math.sin(x * 2 + y * 3); wx = steps(-6.4, 6.4, 1.6) + [6.4]; wy = [2.6, 3.4, 4.2, 5.0, 5.8, 6.6, 7.2]; water = terrain(n + 'water', wx, wy, lambda x, y: wv(x, y) - .10 * sm(4.4, 2.4, y), lambda p, q: (mix('#8FB4BC', '#CFE3E2', .5 + nz(p, .8, 3) + .12 * (p.y - 5)), .8)); NOAO.add(water.name)
    for x, y, r, k in ((-2.6, 2.3, .30, 0), (2.4, -3.1, .27, 1), (-3.3, -3.4, .24, 1), (3.4, 1.2, .25, 0), (-1.5, 3.6, .2, 1), (.6, 4.2, .22, 0), (3.0, -5.4, .3, 0)): shell_fan(b, S_.down(x, y)[0] + Z * .02, r, *(('#F4E6CB', '#C98A5A'), ('#F8D3C6', '#D9786E'))[k], rot=R.uniform(0, 6), S=7, tilt=.12)
    for x, y in ((-3.2, -.6), (3.0, 3.1), (2.9, -.7)): shell_spire(b, S_.down(x, y)[0], .40, .12, '#EFE2C8', '#B08D66', rot=R.uniform(0, 6), S=6, whorls=3)
    for x, y, s_ in ((-2.7, -1.9, 1.0), (3.2, -4.0, .85), (-3.4, 3.6, .8), (2.5, 2.2, .7), (-2.9, -5.6, .9)):
        g = S_.down(x, y)[0]; pts = []
        for i in range(17): t = i / 16; pts.append(g + (pol(.20 * (1 - t) ** .7 + .03, i * .98 + .2 * math.sin(i), .03 + .22 * t ** 1.3) * s_))
        b.tube(pts, [.046 * s_] * 16 + [.03 * s_], lambda t: (mix('#8E6A48', '#C9A071', .5 + .5 * math.sin(t * 30)), .35), seg=4, per=1, caps=(0, 1))
    b.tube([S_.down(x, y)[0] + Z * z for x, y, z in ((1.0, 3.55, .06), (1.8, 3.35, .12), (2.7, 3.5, .10), (3.5, 3.2, .2))], [.05, .085, .07, .04], lambda t: (mix('#A39382', '#C7B8A4', .5 + .5 * math.sin(t * 12)), .15), seg=6, per=2, grain=.1); b.tube([S_.down(2.3, 3.42)[0] + Z * .12, S_.down(2.5, 3.0)[0] + Z * .22], [.05, .025], ('#B5A592', .15), seg=5, per=1)
    for i in range(4): wrack(b, S_.down(-3.4 + .2 * i, .9 - .2 * i)[0], -.9 + i * .5, .95, WR[i % 3], R, skin=S_, z=.03, rise=.12, w=.07)
    shell_fan(b, S_.down(-1.7, -5.2)[0] + Z * .02, .2, '#F4E6CB', '#B9704A', rot=1.0, S=6); shell_spire(b, S_.down(1.5, -5.7)[0], .3, .09, '#EFE2C8', '#B8536A', rot=2.0, S=5, whorls=2)
    for i in range(3): wrack(b, S_.down(3.6, -1.9 - .2 * i)[0], 2.6 + i * .5, .9, WR[(i + 1) % 3], R, skin=S_, z=.03, rise=.12, w=.07)
    pebbles(b, S_, R, [(R.choice((-1, 1)) * R.uniform(2.3, 3.9), R.uniform(-6, 5)) for _ in range(22)], ['#E9DCC4', '#8B8A8C', '#B97F68', '#5F6872', '#D9C7A6', '#6FA08E'], r=(.05, .13))
    print('PARTS', n, 'floor', K._tris(fl), 'bits', b.tris()); return A(n, [fl, water, b.obj()], ao=.05)


# ---------------------------------------------------------------- under the kelp
@scene('kelpfloor')
def kelpfloor(n):
    R = random.Random(8); seed = 8; rk = seabed('#4A4C54', '#5E5648', crust='#C9668A', crust2='#D9803C', dry='#7E7C74', bed='#2A2C34', stain='#6A5A3A', top=1.6, seed=seed, moss='#5A6636')
    def e_(x, y): return min(1, math.sqrt((max(0, abs(x) + .5 * nz((x, y, 0), .6, 1) - 3.3) / 1.7) ** 2 + (max(0, y + .5 * nz((x, y, 0), .6, 2) - 3.7) / 2.3) ** 2))
    def h(x, y): e = sm(0, 1, e_(x, y)); return -.10 + .06 * nz((x, y, 0), .45, 5) + terrace(e * (.6 + .8 * sm(1, 5, y)), .34, .7)
    def paint(p, nn): q = rk(p, nn); return mix('#23252C', q[0], sm(.02, .3, e_(p.x, p.y))), .5
    fl = terrain(n + 'f', [-5.6, -4.9, -4.2, -3.4, 0, 3.4, 4.2, 4.9, 5.6], steps(-8.0, 7.0, .75) + [7.0], h, paint, k=1.3)
    # bedrock: big worn slabs, broken along irregular joints, dark cracks between them
    pv = Bag(n + 'p'); sd = [Vector((R.uniform(-4, 4), R.uniform(-7.5, 4), 0))]; far = lambda a, q: math.hypot(a.x - q.x, (a.y - q.y) * 1.35)
    while len(sd) < 24: sd.append(max((Vector((R.uniform(-4.3, 4.3), R.uniform(-7.8, 4.3), 0)) for _ in range(14)), key=lambda a: min(far(a, q) for q in sd)))
    def cell(c, gap):
        P = [Vector(q) for q in ((-4.7, -8.2, 0), (4.7, -8.2, 0), (4.7, 4.7, 0), (-4.7, 4.7, 0))]
        for q in sd:
            if q is c: continue
            d = (q - c).normalized(); m = (q + c) / 2 - d * gap; out = []
            for a, e in zip(P, P[1:] + P[:1]):
                u, v = (a - m).dot(d), (e - m).dot(d)
                if u <= 0: out.append(a)
                if u * v < 0: out.append(a.lerp(e, u / (u - v)))
            P = out
        P = [a for a, e in zip(P, P[1:] + P[:1]) if (a - e).length > .22]; out = []
        for a, e in zip(P, P[1:] + P[:1]): l = (e - a).length; f = min(.3, .16 / l); out += [a.lerp(e, f)] + ([a.lerp(e, .5)] if l > 2.0 else []) + [a.lerp(e, 1 - f)]
        return out
    for c in sd:
        o = cell(c, .035); K_ = len(o); m = sum(o, Vector()) / K_; wp = lambda q: q + Vector((nz(q, .9, 4), nz(q, .9, 8), 0)) * .22; z0 = .13 + .07 * nz(c, .5, 3) + R.uniform(-.035, .035); tl = (R.uniform(-.025, .025), R.uniform(-.025, .025)); cc = mix(R.choice(['#4E5563', '#5D5A5C', '#565C66', '#665E58', '#474E5C']), '#8A8078', R.uniform(0, .15))
        def rg(gap, z): return [wp(q + (m - q).normalized() * gap) + Z * (z + tl[0] * (q.x - m.x) + tl[1] * (q.y - m.y) + .05 * nz(q, .9, 5)) for q in o]
        def cl(p): r_ = math.hypot(p.x, p.y * .75); return mix(mix(cc, '#7E7A6E', .5 * sm(-.1, .4, nz(p, .9, 2))), '#A4607A', sm(.06, .24, nz(p, 1.1, 7)) * sm(1.9, 3.1, r_) * sm(-6.5, -3.5, p.y) * .55), .5
        r0, r1, r2 = rg(0, z0 - .28), rg(.03, z0 - .05), rg(.17, z0); pv.loft([r0, r1, r2], [[(L('#1A1B21'), .4)] * K_, [(mix(cl(p)[0], '#22232A', .25), .5) for p in r1], [cl(p) for p in r2]], None, wp(m) + Z * (z0 + .02), cb=cl(m))
    pave = pv.obj(); sk = Skin([fl, pave])
    T = [(-2.6, 4.3, (2.6, 1.5, .55), .1, .06, .42), (.2, 4.7, (2.9, 1.5, .5), 0, .06, .42), (2.8, 4.2, (2.5, 1.6, .7), -.1, .06, .42), (-3.8, 5.4, (3.2, 2.2, 1.1), .1, .1, .55), (3.9, 5.3, (3.2, 2.2, 1.3), -.1, .1, .55), (.1, 6.1, (4.0, 1.9, 1.1), 0, .1, .55), (-4.2, 1.6, (1.9, 2.4, .7), .1, .08, .45), (4.2, .9, (1.9, 2.6, .6), -.1, .08, .45), (-4.2, -2.9, (1.9, 2.4, .5), 0, .08, .45), (4.2, -3.3, (1.9, 2.4, .55), 0, .08, .45)]
    rs = [boulder(f'{n}r{i}', (x, y), sz, ro, rk, tris=int(44 + 10 * sz[0] * sz[1]), skin=sk, sink=sink, flat=fl_, seed=500 + i, planes=8, zr=(-.2, .5), k=11, strata=.12, sf=3, tilt=(.03, 0)) for i, (x, y, sz, ro, sink, fl_) in enumerate(T)]; S_ = Skin(rs + [fl, pave]); b = Bag(n + 'b')
    # holdfasts with their stems leaning out of the picture, blades trailing back in
    H_ = [(-3.05, 2.9, .66, 2.5), (3.15, 2.6, .62, .6), (-3.3, -.7, .56, 3.3), (3.35, -1.2, .60, -.1), (-3.1, -4.3, .58, 3.6), (3.2, -4.9, .54, -.5)]
    for i, (x, y, r, a) in enumerate(H_):
        g = S_.down(x, y)[0]; holdfast(b, g, r, [('#5A3A20', '#855A32', '#B08350'), ('#633C22', '#8E5C34', '#BC8A54')][i % 2], R, k=7, seg=4, skin=S_, per=1); t = g + pol(.30, a, .75); e = g + pol(.75, a, 1.35)
        b.tube([g + Z * r * .5, t, e], [r * .30, r * .22, r * .24], grad(['#6A4524', '#85602C', '#9A7A34'], .5), seg=6, per=2)
        for q in range(4):       # a canopy of blades arching off the top of the stem
            a2 = (-1.9, -.7, 1.0, 2.2)[q] * .75 - math.pi / 2 + R.uniform(-.25, .25); L_ = R.uniform(1.5, 2.1); P = [e, e + pol(L_ * .28, a2, .42)]
            for f in (.6, .85, 1.05): p = e + pol(L_ * f, a2 + .4 * math.sin(f * 3 + i)); P.append(Vector((p.x, p.y, max(S_.down(p.x, p.y)[0].z + .10, e.z + .42 - 2.0 * (f - .28) ** 1.6))))
            strap(b, P, [.10, .25, .29, .24, .10], grad((['#6E5A22', '#94862F', '#B9AB4A'], ['#7A5220', '#A97E2E', '#CFA94C'], ['#5C6426', '#849038', '#AFB650'])[(i + q) % 3], .6), per=2, ruff=.045, rf=2.4, flat=.14, under=.15)
    sp = foot(R, rs, 3) + [S_.down(c.x, c.y) for c in sd if abs(c.x) > 2.0 and c.y > -6]; R.shuffle(sp); sg = [(p, q, w) for p, q in sp[:14] for w in [fit(S_, p, q, .45, .22)] if w][:4]; [sponge(b, S_, p, q, w, ('#E9812F', '#E3B34A')[i % 2], R) for i, (p, q, w) in enumerate(sg)]
    crusts(b, S_, R, [g for g in sp if all((g[0] - h_[0]).length > .6 for h_ in sg)], ['#E07F9A', '#C9587A', '#A77DB8', '#EFA0A8'], 8, (.32, .55))
    for x, y, r in ((-1.8, 3.75, .3), (-1.45, 3.95, .22), (2.2, 3.6, .28), (-3.4, .9, .26), (3.35, .7, .28), (-2.9, -2.6, .22)): b.ruffle(S_.down(x, y)[0] + Z * .05, (0, -.5, 1), r, grad(REDS[R.randrange(2)], .5), seg=11, wave=.26, lift=.45)
    for x, y, r in ((-2.35, 3.2, .26), (2.95, 1.6, .24)): bloom(b, *S_.down(x, y), r, '#C4567E', '#F2A7B4', '#FBE3DC')
    pebbles(b, S_, R, [(R.choice((-1, 1)) * R.uniform(2.4, 3.2), R.uniform(-5.5, 3)) for _ in range(12)], ['#8B8790', '#C9BBA2', '#6A5E58', '#B57A6A'])
    rs = tidy(rs, [fl]); print('PARTS', n, 'floor', K._tris(fl), K._tris(pave), 'rocks', sum(K._tris(o) for o in rs), len(rs), 'bits', b.tris()); return A(n, [fl, pave] + rs + [b.obj()], ao=.07)


# ---------------------------------------------------------------- the drowned street
@scene('streetfloor')
def streetfloor(n):
    R = random.Random(9); b = Bag(n + 'c'); crown = lambda x, y: .10 - .012 * x * x + .05 * nz((x, y, 0), .5, 2)
    # silt lies in the gutters and against the houses, and creeps over the stones
    def drift_(x, y): return sm(2.3, 4.3, abs(x) + .9 * nz((x, y, 0), .55, 4)) * .26 + sm(-4.4, -7.0, y + .8 * nz((x, y, 0), .6, 6)) * .24 + sm(2.6, 4.2, y + .7 * nz((x, y, 0), .8, 5) - .25 * abs(x)) * .10
    COB = ['#7E8288', '#8E8880', '#6C7078', '#9A8E7E', '#757A74', '#87796E', '#5F6670']; N = 13; hh = 11.6 / N; b.add([Vector((x, y, -.28)) for x, y in ((-4.6, -6.4), (4.6, -6.4), (4.6, 4.6), (-4.6, 4.6))], [(0, 1, 2, 3)], [('#4A4A44', .3)] * 4)
    for r in range(N):
        y = -7.3 + (r + .5) * hh; x = -5.1 + R.uniform(-.3, .3)
        while x < 5.0:
            w = R.uniform(.88, 1.25); c = R.choice(COB); cx = x + w / 2; e = sm(2.6, 4.2, abs(cx)) + sm(-4.8, -6.8, y); tl = Vector((R.uniform(-.05, .05) + .025 * cx, R.uniform(-.05, .05), 1)).normalized()
            hid = all(-.17 + drift_(cx + u * w * .35, y + v * hh * .35) * 1.25 > crown(cx, y) + .02 for u, v in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0)))
            if not hid and not (abs(cx) < 1.75 and y > 3.6): brick(b, (cx, y, crown(cx, y) - .30), X, Y, tl, w - .05, hh - .055, R.uniform(.27, .33), lambda p, c=c, e=e: (mix(mix(c, '#5F7444', e * .65 * sm(-.2, .3, nz(p, .9, 3))), '#B9728A', .5 * sm(.12, .3, nz(p, .8, 8)) * sm(1.8, 3.2, abs(p[0]))), .42), jit=.055, tone=.14)
            x += w
    cob = b.obj()
    fl = terrain(n + 'f', steps(-5.4, 5.4, .72) + [5.4], steps(-7.8, 4.9, .55) + [4.9], lambda x, y: -.17 + drift_(x, y) * 1.25 + .03 * nz((x, y, 0), 1.5, 1), lambda p, q: (mix('#A88C68', '#D6B98C', .5 + 1.1 * nz(p, 1.1, 3)), .35), k=1.6); S0 = Skin([cob, fl]); stone_ = lambda c=None: (lambda p, c=c or R.choice(['#9A9184', '#8A8C90', '#A89A84']): (mix(mix(c, '#5F7A46', sm(.7, .1, p[2] + .4 * nz(p, 1, 2)) * .7), '#3A423C', sm(.35, 0, p[2]) * .5), .3)); c2 = Bag(n + 's')
    # doorstep, frame and the two house fronts
    cube(c2, (0, 4.05, .16), (3.1, 1.0, .40), lambda p: (mix('#B0A794', '#8F9A7C', sm(.05, .35, nz(p, .9, 5))), .35), jit=.03, bottom=False, tone=.02); cube(c2, (.05, 4.75, .38), (2.5, .8, .42), lambda p: (mix('#C4BAA4', '#9AA088', sm(.05, .35, nz(p, .9, 7))), .35), jit=.03, bottom=False, tone=.02)
    for s in (-1, 1):
        z = .1
        for i, h_ in enumerate((.85, .7, .95)): cube(c2, (s * (1.42 + .05 * (i % 2)), 5.15 + .06 * i, z + h_ / 2), (.55 + .06 * (i % 2), .75, h_ - .02), stone_('#ADA08C'), jit=.04, bottom=False); z += h_
        for r in range(4):
            x = 1.75 + .15 * (r % 2)
            while x < 5.2: w = R.uniform(.8, 1.3); brick(c2, (s * (x + w / 2), 5.05 + .14 * r, .28 + r * .56), X, Vector((0, .25, 1)), Vector((0, -1, .25)), w - .05, .52, R.uniform(.22, .34), stone_(), jit=.07); x += w
        c2.add([Vector((s * 1.6, 5.05, -.1)), Vector((s * 5.6, 5.05, -.1)), Vector((s * 5.6, 5.75, 2.4)), Vector((s * 1.6, 5.75, 2.4))], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], [('#57584E', .2)] * 4)
    c2.add([Vector((-1.2, 5.35, .4)), Vector((1.2, 5.35, .4)), Vector((1.2, 5.6, 2.7)), Vector((-1.2, 5.6, 2.7))], [(0, 1, 2, 3)], [('#0F1214', .0)] * 4)
    for i, x in enumerate((-.92, -.56)): plank(c2, (x, 5.02, .58), (x - .04, 5.18, 2.5 - .3 * i), .35, .09, lambda t, i=i: (mix('#4A5A48', ('#3E7E78', '#4C8E86')[i], sm(.05, .3, t)), .35), up=(0, -1, .1), segs=2)      # what is left of the door
    # an iron drain and a boot scraper
    for i in range(5): plank(c2, (1.75 + .17 * i, -2.75, .06), (1.75 + .17 * i, -1.95, .06), .09, .12, '#6E4F40', segs=1)
    plank(c2, (1.62, -2.8, .07), (2.56, -2.8, .07), .12, .15, '#5E4A40', segs=1); plank(c2, (1.62, -1.9, .07), (2.56, -1.9, .07), .12, .15, '#5E4A40', segs=1)
    st = c2.obj(); rs = []; S1 = Skin([cob, fl, st])
    for i, (x, y, z, ro, tx, ty) in enumerate(((-2.5, 3.35, None, .5, .10, .05), (-2.15, 3.15, None, 1.3, -.12, .1), (-2.75, 2.75, None, -.3, .05, -.1), (2.45, 3.5, None, .2, .1, -.05), (2.75, 3.05, None, -.7, -.05, .15), (-3.0, -.9, None, .9, .05, .05), (3.0, .6, None, -.2, .06, -.1), (2.2, 4.35, .55, .15, 1.0, .1), (-3.2, -3.9, None, .4, .04, .1))):      # fallen roof slates
        g = S1.down(x, y)[0].z if z is None else z; q = Bag(f'{n}sl{i}'); w, l = R.uniform(.72, .9), R.uniform(.95, 1.2); q.R.seed(i); cube(q, (0, 0, 0), (w, l, .11), lambda p, c=R.choice(['#4F5E72', '#5E6C80', '#66607A', '#475264']): (c, .4), jit=.05); q.dome((.0, l * .38, .05), Z, .055, .012, ('#1E2228', .2), seg=5, sink=.01); o = q.obj(); fix(o); put(o, (x, y, g + .10 + (.3 if z else 0)), (tx, ty, ro)); rs.append(o)
    S_ = Skin([cob, fl, st] + rs); b = Bag(n + 'b')
    hang(b, S_, R, [(-3.4, 5.6), (-2.2, 5.5), (3.2, 5.6)], (0, -1), 1.5, OLIVE, k=5, crest=.3)
    for s in (-1, 1):
        for y in ((1.8, -1.2, -4.4) if s < 0 else (.9, -2.4, -5.4)): y += R.uniform(-.3, .3); g = Vector((s * R.uniform(3.7, 4.1), y, 0)); b.dome(S_.down(g.x, g.y)[0], Z, .22, .16, ('#4A4420', .3), seg=6); hang(b, S_, R, [(g.x, g.y)], (-s, -.45), 1.25, (OLIVE, GREEN)[R.random() < .4], k=4, crest=.05, fan=.36)
    for x, y, r in ((-1.75, 3.55, .3), (1.8, 3.6, .26), (-3.3, .7, .3), (3.35, -1.2, .3)): b.ruffle(S_.down(x, y)[0] + Z * .05, (0, -.4, 1), r, grad(GREEN[R.randrange(3)], .5), seg=11, wave=.24, lift=.4)
    for x, y, r in ((-1.2, 3.72, .22), (3.0, 2.1, .26), (-2.95, 1.6, .24)): bloom(b, *S_.down(x, y), r, '#A8302C', '#D9503F', '#F5A896')
    barnacles_on(b, st, R, 6, (.07, .13), lambda p, q: p.z > .3 and p.z < 2.2 and q.y < .4 and 1.2 < abs(p.x) < 4.4, .2, seg=6)
    for x, y, c in ((-2.3, -4.5, '#F2E2C4'), (2.6, -4.1, '#F6D5C6')): shell_fan(b, S_.down(x, y)[0] + Z * .02, .22, c, '#C9785A', rot=R.uniform(0, 6), S=6)
    pebbles(b, S_, R, [(R.choice((-1, 1)) * R.uniform(2.5, 3.6), R.uniform(-5, 3)) for _ in range(10)], ['#C9BBA2', '#8B8790', '#B5705A', '#E9DCC4', '#5E8E7A'])
    print('PARTS', n, 'cobbles', K._tris(cob), 'silt', K._tris(fl), 'stone', K._tris(st), 'bits', b.tris()); return A(n, [cob, fl, st] + rs + [b.obj()], ao=.06)


# ---------------------------------------------------------------- over the jetty edge
@scene('quayside')
def quayside(n):
    """planks at z = 0 along the bottom of the picture, sea floor at z = -4, empty between the piles"""
    R = random.Random(10); F = -4.0
    def h(x, y): return F + .18 * nz((x, y, 0), .4, 2) + .06 * ripple(x, y, .95, 3) * sm(1.0, 3.5, math.hypot(x, y - .5)) + .5 * sm(3.4, 6.2, abs(x) + .6 * nz((x, y, 0), .5, 5)) + .9 * sm(4.4, 7.5, y + .7 * nz((x, y, 0), .5, 7))
    def paint(p, q): t = ripple(p.x, p.y, .95, 3); return mix(mix('#54706A', '#9DA98A', .2 + .55 * t + .5 * nz(p, .7, 4)), '#3E5A58', sm(2.6, 5.5, math.hypot(p.x, (p.y - .8) * .8)) * .7), .4
    fl = terrain(n + 'f', steps(-6.4, 6.4, .8) + [6.4], steps(-3.4, 6.4, .30) + [6.4, 7.3, 8.2], h, paint, k=1.3); sk = Skin(fl); b = Bag(n + 'w'); rk = lambda p, q: (mix(mix('#4E6460', '#6E7A6A', .5 + nz(p, .9, 2)), '#A56A84', sm(.05, .3, nz(p, .9, 6)) * .6), .4)
    rs = [boulder(f'{n}r{i}', (x, y), sz, ro, rk, tris=int(44 + 10 * sz[0] * sz[1]), skin=sk, flat=.55, seed=600 + i, planes=8, k=12, strata=.12, sf=2.5) for i, (x, y, sz, ro) in enumerate(((-4.3, 3.6, (2.8, 2.2, 1.3), .2), (-3.9, .9, (1.7, 1.5, .8), .7), (4.4, 4.2, (3.0, 2.4, 1.5), -.2), (4.3, 1.3, (1.9, 1.9, .9), .4), (-1.6, 6.4, (3.4, 2.0, 1.1), 0), (2.2, 6.6, (3.2, 2.0, 1.4), .1), (-5.0, -1.8, (1.9, 2.4, 1.0), 0), (4.9, -1.6, (1.9, 2.4, 1.0), 0)))]
    # the edge of the jetty: three boards seen from above, a beam under them
    WC = ['#93714E', '#846246', '#A07E58']
    for i, y in enumerate((-4.72, -5.28, -5.84, -6.40, -6.96, -7.52, -8.08)): x = -5.6 + (.0, 1.7, .6, 2.2, .3, 1.3, .8)[i]; xs_ = [-5.6, x + 2.0, x + 6.2, 5.6]; [plank(b, (p + .03, y, -.09 + R.uniform(-.015, .015)), (q - .03, y + R.uniform(-.03, .03), -.09), .53, .18, lambda t, c=mix(R.choice(WC), '#C9A97C', R.uniform(0, .2)): (mix(c, '#6E8A5A', .22 * (.5 + .5 * math.sin(t * 9))), .3), segs=2, wob=.012) for p, q in zip(xs_, xs_[1:])]
    for x in (-4.4, -1.5, 1.4, 4.3):
        for y in (-4.72, -5.28, -5.84): b.dome((x + R.uniform(-.05, .05), y, .0), Z, .05, .035, ('#4A3A33', .5), seg=5, sink=.01)
    plank(b, (-5.6, -4.62, -.36), (5.6, -4.62, -.36), .24, .34, '#6A5140', segs=2)
    def pile(x, y, top, r, lean):
        S = 9; Zs = [top, top - .06, top - .9, -1.5, -2.4, -3.3, F + .1]; cs = ['#B79B78', '#A58A68', '#8A6A4C', '#6E5C44', '#5E7042', '#40583E', '#2E4038']; f = lambda z: Vector((x + lean[0] * (top - z), y + lean[1] * (top - z), z)); b.loft([[f(z) + pol(r * k * (1.07 if j % 2 else .95), 2 * math.pi * j / S) for j in range(S)] for z, k in zip(Zs[::-1], (1.22, 1.12, 1.08, 1.02, .98, 1, .92))], [(c, .5 if i > 2 else .25) for i, c in enumerate(cs)][::-1]); t = f(top); b.loft([[t + pol(r * .92 * (1.07 if j % 2 else .95), 2 * math.pi * j / S) for j in range(S)]], [('#CDB592', .15)], None, t + Z * .05, cb=('#9A7E5E', .2))
        for i in range(11): a = R.uniform(-2.9, -.2); z = -.7 - .11 * i; b.barnacle(f(z) + pol(r * 1.06, a), pol(1, a, .25), R.uniform(.08, .14), seg=5)
        for i in range(7): a = -2.8 + i * .42; z = R.uniform(-1.2, -1.9); d = pol(1, a); p0 = f(z) + d * r * 1.05; L_ = R.uniform(.9, 1.5); strap(b, [p0, p0 + d * .22 - Z * L_ * .35, p0 + d * .30 + pol(.12, a + 1.5) - Z * L_ * .7, p0 + d * .20 - Z * L_], [.07, .13, .12, .06], grad(OLIVE[i % 3], .55), up=d)
        for i in range(2): a = -2.2 + i * 1.3; p0 = f(-2.3 - .35 * i); bloom(b, p0 + pol(r * 1.05, a), pol(1, a, .3), .2, '#C4567E', '#F2A7B4', '#FBE3DC', k=9)
        return f
    p1 = pile(-3.0, -1.9, .75, .40, (.05, -.05)); p2 = pile(3.05, -.7, .45, .38, (-.03, -.04))
    # rope: a turn round the left pile, a long sag across to the jetty, a coil on the boards
    rope(b, [p1(.35) + pol(.47, a, .03 * math.sin(a * 2) + .015 * a) for a in [i * .8 for i in range(17)]], .062, '#D8B678', seg=5, per=1); rope(b, [p1(.4) + pol(.47, -.6), Vector((-2.1, -3.1, -.25)), Vector((-1.45, -4.2, -.02)), Vector((-1.1, -4.75, .06)), Vector((-1.15, -5.25, .06))], .062, '#D8B678', seg=5, per=3)
    rope(b, [Vector((-1.75, -5.45, .06 + .010 * i)) + pol(.62 - .013 * i, i * .75) for i in range(27)], .062, '#D8B678', seg=5, per=1)
    # ladder going down on the right
    A0, A1 = Vector((2.45, -1.28, .85)), Vector((2.50, -1.12, -3.95)); d = A1 - A0; wd = Vector((1.05, .05, 0)); wood = lambda t: (mix('#A5835C', '#4F6A44', sm(.35, .7, t)), .35)      # lashed to the right-hand pile
    for s in (0, 1): plank(b, A0 + wd * s, A1 + wd * s, .17, .15, wood, up=(0, -1, .2), segs=3)
    for i in range(9): t = .09 + i * .10; c = A0 + d * t; plank(b, c - X * .08 - Y * .06, c + wd + X * .08 - Y * .06, .15, .11, wood(t)[0], up=(0, -1, .2), segs=1)
    for z in (.25, -.9): rope(b, [Vector((2.42, -1.42, z)), Vector((3.0, -1.52, z - .06)), Vector((3.62, -1.38, z)), Vector((3.5, -.8, z + .05))], .055, '#D8B678', seg=5, per=1)
    for i in range(5): c = A0 + d * (.45 + .09 * i) + wd * (i % 2) - Y * .1; strap(b, [c, c + Vector((.08, -.12, -.4)), c + Vector((-.05, -.08, -.85))], [.06, .11, .06], grad(GREEN[i % 3], .5), up=-Y)
    S_ = Skin(rs + [fl]); sp = foot(R, rs, 2, lo=-4, hi=-2.2, wx=5); crusts(b, S_, R, sp, ['#C9728A', '#E08A4A', '#A77DB8'], 7, (.3, .5)); hang(b, S_, R, [(-4.0, 3.4), (3.8, 3.7), (-1.2, 6.0), (1.9, 6.2), (-3.6, .9), (3.8, 1.2)], (0, -1), 1.3, OLIVE + GREEN[2:], k=6)
    pebbles(b, S_, R, [(R.choice((-1, 1)) * R.uniform(2.0, 3.6), R.uniform(-1, 5)) for _ in range(14)], ['#9AA496', '#6E7A78', '#B98A7A', '#C9C6AE'])
    rs = tidy(rs, [fl]); print('PARTS', n, 'floor', K._tris(fl), 'rocks', sum(K._tris(o) for o in rs), 'bits', b.tris()); return A(n, [fl] + rs + [b.obj()], ao=.07)


if __name__ == '__main__': shore.REG = REG; build('sets', 'xsets')
