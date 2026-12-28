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


VIEW = Vector((0, -.64, .77))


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


# ---------------------------------------------------------------- the kit for every set seen from above
# The camera stands at (0, -14.8, 18.2) and looks down 50 to 62 degrees. The player works inside |x| < 2.4, -2 < y < 3.
# Everything beyond y = 4 is scenery: it steps up and closes the picture. The ground runs from y = -8.6 to y = 13.6.
EYES = [(0, -14.8, 18.2), (0, -11, 20.9), (-3, -13, 19), (3, -13, 19)]
def span(*q):
    """rows of a floor: span(-8.6, .6, -5, .2, 4, .5, 13.6) steps .6 up to -5, then .2 up to 4, then .5"""
    out = []
    for i in range(0, len(q) - 2, 2): out += steps(q[i], q[i + 2], q[i + 1])
    return out + [q[-1]]


def crest(f, c=.64):
    """one ripple: a long slope up to a sharp crest, a short steep back"""
    return (1 - math.cos(math.pi * f / c)) / 2 if f < c else (1 + math.cos(math.pi * (f - c) / (1 - c))) / 2
def ripples(x, y, wl, seed=0, bend=.5, lean=.10):
    q = (y + lean * x + bend * nz((x, y * .7, 0), .30, seed) * 2.2 + .16 * nz((x, y, 0), .9, seed + 4)) / wl; return crest(q - math.floor(q)) * (.62 + .75 * abs(nz((x * .8, y, 0), .42, seed + 8)))


def sheet(name, xs, ys, level, ground, cols, deep, foam=.035, gloss=.9, streak=(.5, 2.6)):
    """a film of water poured into the ground: only where it is wet, with a rounded lip and pale foam at the edge.
    deep(x, y) 0 to 1 says how far to mix from the first colour (sand shining through) to the last"""
    def z(x, y): d = level(x, y) - ground(x, y); return level(x, y) - .045 * (1 - sm(0, .10, d))
    def col(p, n):
        d = level(p.x, p.y) - ground(p.x, p.y); t = deep(p.x, p.y) + .16 * nz((p.x * .4, p.y * .9, 0), 1, 2); c = mix(mix(cols[0], cols[1], sm(.0, .5, t)), cols[2], sm(.45, 1, t)); s_ = nz((p.x * streak[0], p.y * streak[1], 0), 1.0, 3); c = mix(c, '#F2FBF4', .55 * sm(.18, .42, s_)); return mix(c, '#FBF4E2', 1 - sm(foam * .3, foam * 1.7, d + .012 * nz(p, 4, 1))), gloss
    V, N, C, F = [], [], [], []; e = .05; idx = {(i, j): level(x, y) - ground(x, y) for j, y in enumerate(ys) for i, x in enumerate(xs)}; vid = {}
    def v(i, j):
        if (i, j) not in vid: x, y = xs[i], ys[j]; vid[i, j] = len(V); V.append(Vector((x, y, z(x, y)))); N.append(Vector((-(z(x + e, y) - z(x - e, y)) / (2 * e), -(z(x, y + e) - z(x, y - e)) / (2 * e), 1)).normalized()); C.append(col(V[-1], N[-1]))
        return vid[i, j]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            if max(idx[i, j], idx[i + 1, j], idx[i, j + 1], idx[i + 1, j + 1]) > -.02: a, b_, c, d = v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1); F += [(a, b_, c), (a, c, d)]
    o = mesh(name, V, F, C, normals=N); NOAO.add(o.name); return o


def coil(b, p, r, R, col=('#94683F', '#E2B480'), n=18, seg=5):
    """a worm cast: a squeezed string of sand piled on itself"""
    p = Vector(p); pts = []; ph = R.uniform(0, 6)
    for i in range(n): t = i / (n - 1); pts.append(p + pol(r * (.80 * (1 - t) ** .75 + .08), ph + i * .80 + .35 * math.sin(i * .9), r * (.10 + .95 * t ** 1.3 + .09 * math.sin(i * 1.3))))
    b.tube(pts, [r * .23] * (n - 2) + [r * .19, r * .11], lambda t: (mix(col[0], col[1], .35 + .65 * t + .25 * math.sin(t * 50)), .4), seg=seg, per=1, caps=(0, 1))


def grit(b, sk, R, pts, cols, r=(.03, .08), gloss=.35):
    """crushed shell and pebbles, scattered in drifts"""
    for x, y in pts:
        h = sk.down(x, y); q = R.uniform(*r); m = h[1] + Vector((R.uniform(-.4, .4), R.uniform(-.4, .4), .7)); c = (R.choice(cols), gloss)
        if q > .055: bead(b, h[0], m, q * 1.05, c, h=R.uniform(.45, .75), seg=6, sq=R.uniform(.6, 1))
        else: b.dome(h[0], m, q, q * R.uniform(.5, .8), c, seg=5, sq=(1, R.uniform(.6, 1)))
def drift_of(R, n, c, rx, ry, a=0.0):
    out = []
    for _ in range(n): q = pol(abs(R.gauss(0, .55)), R.uniform(0, 6.28)); x, y = q.x * rx, q.y * ry; out.append((c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)))
    return out


def weedy(b, sk, R, x, y, a, l, kinds, k=5, w=.10, fan=.34, lift=.03, spread=.5, g=.6, per=2, n=6, lite=False, pods=.3, curl=.6, fork=.55):
    """a clump of straps sharing one root, lying over whatever is below and hanging off its edges. Some fork at the end, with fat pale tips"""
    for i in range(k):
        e = i - (k - 1) / 2; aa = a + e * fan + R.uniform(-.12, .12); d = pol(1, a + math.pi / 2); L_ = l * R.uniform(.55, 1.15); c = WEED[R.choice(kinds)]; ww = w * R.uniform(.75, 1.2); back_ = pol(R.uniform(0, .25), a + math.pi)
        P = drape(sk, x + d.x * e * spread * w * 2.2 + back_.x, y + d.y * e * spread * w * 2.2 + back_.y, aa, L_, lift=lift + .04 * ((i * 2) % 3), R=R, curl=curl)
        if len(P) < 5: continue
        q = thin_path(P, min(n, max(4, len(P) // 2))); m = len(q) - 1; T = (P[-1] - P[-3]).normalized(); sd = T.cross(Vector((0, -.6, 1))).normalized(); fk = R.random() < fork and len(P) > 7
        frond(b, q, [ww * (.52 + .52 * sm(0, .55, t / m) - (.12 * (t == m))) for t in range(m + 1)], grad([mix(c[0], c[1], .10), mix(c[0], c[1], .8), mix(c[1], c[2], .35), mix(c[1], c[2], .8)], g), per=per, lite=lite, ruff=.012, rf=1.6, start=.8)
        if fk:
            for s_ in (-1, 1): e0 = P[-1] - T * ww * .4; f = ww * R.uniform(2.6, 4.0); frond(b, [e0, e0 + T * f * .5 + sd * s_ * f * .38, e0 + T * f + sd * s_ * f * R.uniform(.5, .75)], [ww * .7, ww * .72, ww * .84], grad([mix(c[1], c[2], .6), c[2], mix(c[2], '#FFE9A0', .25)], g), per=1, lite=True, th=.42, tip=.9)
        if R.random() < pods and len(P) > 6:
            t = P[int(len(P) * .72)]
            for s_ in (-1, 1): bead(b, t + sd * s_ * ww * .8, (0, -.4, 1), ww * .55, (mix(c[1], c[2], .6), .75), top=(mix(c[2], '#FFF4C0', .35), .8), h=1.1, seg=6)


def ledges(C, R, tiers, cols, kind, x0=-7.8, x1=7.8, gap=.06):
    """rows of clay stones stepping up and away. tiers: (y of the front edge, base height, height, depth, smallest and largest width).
    kind: pillow (fat chalk), plate (thin slabs in a stack), lump (rolled boulders)"""
    lips = []
    for q, (y, z0, h, dp, w0, w1) in enumerate(tiers):
        x = x0 - R.uniform(0, .8)
        while x < x1:
            w = R.uniform(w0, w1) if R.random() < .7 else w0 * R.uniform(.55, .8); hh = h * R.uniform(.72, 1.18); yy = y + R.uniform(-.26, .26) + dp / 2; cx = x + w / 2; ro = R.uniform(-.20, .20); c = R.choice(cols)
            if kind == 'pillow':
                C.slab((cx, yy, z0 + hh / 2), (w * 1.04, dp, hh), c, (R.uniform(-.05, .14), R.uniform(-.12, .12), ro), rnd=.5, tx=.30)
                if R.random() < .6: C.ball((cx + w * R.uniform(-.45, .45), yy - dp * .46, z0 + hh * .2), (R.uniform(.28, .5), .30, R.uniform(.24, .4)), R.choice(cols), ro)
            elif kind == 'lump':
                C.ball((cx, yy, z0 + hh * .46), (w * .56, dp * .60, hh * .58), c, (0, R.uniform(-.08, .08), ro))
                if R.random() < .5: C.ball((cx + w * R.uniform(-.3, .3), yy - dp * .2, z0 + hh * .82), (w * .30, dp * .34, hh * .26), R.choice(cols), ro)
            else:
                m = 2; zz = z0; th = hh / m
                for i in range(m): k = 1 - .13 * i; C.slab((cx + R.uniform(-.2, .2), yy + .27 * i + R.uniform(-.08, .08), zz + th * .5), (w * k * R.uniform(.92, 1.06), dp * (1 - .05 * i), th * 1.02), R.choice(cols) if i else c, (R.uniform(.00, .07), R.uniform(-.05, .05), ro + R.uniform(-.12, .12)), rnd=.5); zz += th * .92
            lips.append((cx, yy - dp / 2, z0 + hh, w, q)); x += w + gap
    return lips


def flat_sand(d, p, t, v, wet=0.0):
    c = mix(d['sand'][1], d['sand'][0], sm(.08, .95, t) * .85 + .25 * v); return mix(c, d['sand'][2], (1 - sm(.0, .45, t)) * .5 + wet), .30 + .12 * (1 - t)


# ---------------------------------------------------------------- the three rock pools
BASIN = {
    'basinA': dict(kind='pillow', sand=('#F4DEB4', '#D2AC7C', '#A98660'), rock=['#EBDCC2', '#DCC6A6', '#D8B79E', '#EFE4CE', '#CDB79C'], dark='#7C6152', pale='#FFF6E2', foot='#A98C78', crust='#D98C98', k=.15, warp=.09, seed=1, weeds=(['green', 'olive'], ['ox', 'mustard']), pads=['#E58799', '#D9647F', '#F0A7A8', '#B99ACB', '#F2B36A'],
                   peb=['#F4EBDA', '#DDA59C', '#A9A7A8', '#E9DCC2', '#8E8F96', '#C97F6E'], bloom=[('#C4567E', '#F2A7B4', '#FBE3DC'), ('#7E9A54', '#A9D07A', '#C487D0')], wl=.72),
    'basinB': dict(kind='plate', sand=('#EAD3AE', '#BFA382', '#85705E'), rock=['#53627F', '#6B7B95', '#434F6A', '#7A7688', '#5A6E86', '#846A66'], dark='#1E222E', pale='#A9B6C6', foot='#343C50', crust='#8E5262', k=.13, warp=.08, seed=2, weeds=(['olive', 'mustard'], ['ox', 'brown']), pads=['#EE8A34', '#F2A848', '#DB6432', '#C9504C', '#B36A86'],
                   peb=['#4E5A6C', '#6C7886', '#39424F', '#A9765A', '#D8CDB8', '#8A94A0'], bloom=[('#A8302C', '#E0503F', '#F8B09A')], wl=.66),
    'basinC': dict(kind='lump', sand=('#F3E0B6', '#D0B482', '#9C8964'), rock=['#A3957A', '#8B8570', '#B39C7C', '#8F8A86', '#7A8070'], dark='#2E3022', pale='#D6CFA6', foot='#4A5038', crust='#B98288', k=.17, warp=.10, seed=3, moss='#7C9A3E', weeds=(['ox', 'mustard'], ['bottle', 'mustard', 'green']), pads=['#E2A0AA', '#93B650', '#E3B94A', '#F0C862'],
                   peb=['#6E7060', '#8C8A72', '#B5A684', '#D9CDB0', '#55604A', '#B5705A'], bloom=[('#8A8F4A', '#A5CE6A', '#C487D0'), ('#B8402E', '#EE6E50', '#F6B39A')], wl=.80),
}
def an(sk, x, y): return sk.down(x, y)
@scene(*BASIN)
def basin(n):
    """a pool you lean over: ribbed sand, a stone rim at the sides, ledges with weed over their lips stepping up behind"""
    d = BASIN[n]; R = random.Random(n + '3'); seed = d['seed']; A_, B_, C_ = (n[-1] == c for c in 'ABC')
    side = lambda x, y: sm(2.75, 4.1, abs(x) + .35 * nz((x, y, 0), .6, seed)); back = lambda x, y: sm(3.7, 5.0, y - .025 * x * x + .35 * nz((x, y, 0), .7, seed + 1)); edge = lambda x, y: max(side(x, y), back(x, y))
    rip = lambda x, y: ripples(x, y, d['wl'], seed, bend=.45, lean=(-.08, .12, .02)[seed - 1]) * (.40 + .60 * sm(.8, 3.2, math.hypot(x, y * .75))) * (1 - .85 * edge(x, y))
    def h(x, y): return .10 + .05 * nz((x, y, 0), .5, seed + 2) + .105 * rip(x, y) + .22 * side(x, y) + .30 * back(x, y) + .22 * sm(6, 13, y) * 4
    def paint(p, nn): c, g = flat_sand(d, p, rip(p.x, p.y), .5 + nz(p, .6, seed), .55 * edge(p.x, p.y)); return mix(c, d['foot'], sm(.55, 1, edge(p.x, p.y)) * .7), g + .1
    fl = terrain(n + 'f', span(-8, 1.1, -4.4, .56, 4.4, 1.1, 8), span(-8.8, .7, -5.6, .235, 3.6, .45, 5.2, 1.7, 13.7), h, paint, k=1.35)
    wash = lambda q: rubbed(dark=d['dark'], pale=d['pale'], foot=d['foot'], H=1.0, foot_to=.42, moss=d.get('moss'), moss_at=-.02, crust=d['crust'], crust_z=(.25, .95), seed=seed + q, z0=.05, tops=.35 if not C_ else .15, pale_k=.40)
    # what closes the picture: three near ledges in fine clay, two far ones roughed out
    near_ = Clay(n + 'n', seed, warp=d['warp'], wf=.9, k=d['k']); lips = ledges(near_, R, [(4.05, -.12, .80, 1.5, 1.5, 2.5), (5.35, .10, 1.36, 1.7, 1.7, 2.9), (6.95, .30, 1.95, 1.9, 1.9, 3.2)], d['rock'], d['kind'])
    for x, y, z, w, q in lips:
        if abs(x) < 4.6: near_.thumb((x + w * R.uniform(-.25, .25), y + .12, z - R.uniform(.12, .3)), R.uniform(.24, .38), R.uniform(.05, .09)); q < 2 and R.random() < .6 and near_.score((x - w * .32, y, z - .30), (x + w * .25, y, z - .36), .045, .032)
    nr = near_.skin(2150, .066, wash(0), floor=lambda x, y: np.full(len(x), .06), eye=EYES, lump=.035, lf=1.8)
    far_ = Clay(n + 'g', seed + 9, warp=d['warp'] * 1.4, wf=.7, k=d['k'] * 1.2); ledges(far_, R, [(8.7, .6, 2.35, 2.3, 2.3, 3.6), (11.0, .9, 2.9, 3.0, 2.6, 4.0)], d['rock'], d['kind']); fr = far_.skin(600, .10, wash(4), floor=1.2, eye=EYES, lump=.05, lf=1.2)
    sd = Clay(n + 's', seed + 5, warp=d['warp'], wf=1.0, k=d['k'])
    for s_, L_ in ((-1, ((2.75, 1.0, .80), (.75, .9, .52), (-1.4, 1.05, .62), (-3.6, .95, .46), (-5.7, 1.1, .60))), (1, ((2.45, .95, .62), (.2, 1.0, .70), (-2.1, .9, .44), (-4.3, 1.1, .58), (-6.4, 1.0, .5)))):
        for y, r, hh in L_:
            x = s_ * (2.78 + r * 1.02); c = R.choice(d['rock'])
            if d['kind'] == 'plate': sd.ball((x + s_ * .3, y, .05), (r, r * 1.05, hh * .9), c, 0); [sd.slab((x + R.uniform(-.1, .1), y + .1 * i, .08 + hh * (.25 + .46 * i)), (r * 2.05 * (1 - .14 * i), r * 2.1 * (1 - .1 * i), hh * .56), R.choice(d['rock']), (.03, 0, R.uniform(-.3, .3)), rnd=.48) for i in range(2)]
            else: sd.ball((x, y, .05), (r, r * 1.05, hh), c, R.uniform(-.3, .3)); sd.ball((x + s_ * .35, y + .4, hh * .55), (r * .6, r * .55, hh * .62), R.choice(d['rock']), .2)
            sd.ball((s_ * 5.3, y - .3, .25), (1.2, 1.35, .95), R.choice(d['rock']), 0); sd.thumb((x - s_ * r * .3, y - .2, hh), .28, .06)
    sr = sd.skin(800, .075, wash(8), floor=.05, eye=EYES, lump=.03); S_ = Skin([fl, nr, fr, sr]); b = Bag(n + 'b')
    # weed over the lips
    T = lambda k_, far, m: sorted([q for q in lips if q[4] == k_ and abs(q[0]) < far and q[3] > 1], key=lambda q: abs(abs(q[0]) - 1.6))[:m]
    for i, (x, y, z, w, q) in enumerate(T(1, 3.9, 3)): weedy(b, S_, R, x + R.uniform(-.2, .2), y + 1.2, -1.57 + R.uniform(-.25, .25), 2.7, d['weeds'][0], k=5, w=.122, fan=.16, spread=.95, n=6, lite=True, per=1)
    for i, (x, y, z, w, q) in enumerate(T(2, 4.2, 2)): weedy(b, S_, R, x, y + 1.3, -1.57 + R.uniform(-.2, .2), 3.0, d['weeds'][1], k=4, w=.155, fan=.17, spread=.9, n=5, lite=True, per=1, pods=0, fork=.3)
    for i, (x, y, z, w, q) in enumerate(T(0, 3.4, 1)): weedy(b, S_, R, x + w * .2, y + 1.0, -1.57, 1.6, d['weeds'][1], k=5, w=.10, fan=.18, spread=.9, n=5, lite=True, per=1)
    for x, y, a in ((-3.3, .9, -.35), (3.35, -.2, 3.4), (-3.2, -3.5, .1), (3.3, -4.4, 3.0)): weedy(b, S_, R, x, y, a, 1.05, d['weeds'][0], k=2, w=.085, fan=.40, n=5, lite=True, per=1)
    # crusts, barnacles, flowers
    low_ = lambda p, q: q.y < .05 and q.z < .9 and .22 < p.z < 1.25 and abs(p.x) < 4.4
    for i, (p, q) in enumerate(pick(nr, R, 7, low_, .7)): lichen(b, S_, p, q, R.uniform(.17, .34), (R.choice(d['pads']), .35), R, seg=10)
    for o, k, m in ((nr, 8, lambda p, q: q.z > .5 and p.z > .5 and p.y < 7 and abs(p.x) < 4.2), (sr, 5, lambda p, q: q.z > .4 and p.z > .3 and abs(p.x) < 3.8)): [acorn(b, p, q, R.uniform(.06, .12), seg=6) for p, q in cluster(o, R, k, m, .4, .15, 4)]
    mx = (1, -1, 1)[seed - 1]; ox = (0, .5, -.7)[seed - 1]
    for i, (x, y, r) in enumerate(((-2.9 * mx, 3.35, .30), (-2.45 * mx, 3.62, .21), (3.05 * mx, 3.15 - .4 * ox, .28), (2.75 * mx, -1.1 + ox, .22), (-2.8 * mx, -1.9 - ox, .23), (.55 * mx + ox, 3.95, .22))[:5]): bloom(b, *S_.down(x, y), r, *d['bloom'][i % len(d['bloom'])], k=8, seg=3, style='open' if i % 2 == 0 else 'long')
    fr_ = GREEN if not B_ else REDS
    for x, y, r in ((-1.65 * mx - ox, 3.85, .34), (-1.25 * mx - ox, 4.0, .24), (1.75 * mx + .8 * ox, 3.85, .32), (-3.0 * mx, .1 - ox, .26), (3.0 * mx, 1.3, .28)): frill(b, S_.down(x, y)[0] + Z * .02, (0, -.45, 1), r, fr_[R.randrange(len(fr_))] if x < 1 or not A_ else REDS[0], R)
    if A_:
        for p, q in pick(nr, R, 7, lambda p, q: q.y < .1 and q.z < .8 and p.z > .5 and abs(p.x) < 4.4, .9): r = R.uniform(.09, .16); bead(b, p, q, r, (R.choice(['#5E6470', '#7A6E68', '#4E5664']), .6), top=('#8E949C', .6), h=.55, seg=8, sq=R.uniform(.45, .65)); bead(b, p + pol(r * 1.5, R.uniform(0, 6), r * .3), q, r * .5, ('#6E7078', .6), h=.6, seg=6)
    if B_: bed(b, S_, 1.55, 4.45, 7, R, r=.12); bed(b, S_, -2.95, 2.5, 3, R, r=.12)
    if C_:
        for x, y in ((-2.6, 3.0), (2.5, 3.45), (2.9, -3.2)): [bead(b, S_.down(x + .13 * i, y + .1 * (i % 2))[0], Z, R.uniform(.07, .12), ('#E3B94A', .5), top=('#F6DC84', .5), h=1.3, seg=7) for i in range(3)]
    G = [(R.choice((-1, 1)) * R.uniform(2.45, 2.9), R.uniform(-5.5, 2.5)) for _ in range(8)] + [(R.uniform(-2.8, 2.8), 3.55 + R.uniform(-.25, .2)) for _ in range(10)]; pebbles_ = [(x, y) for x, y in G if S_.down(x, y)[0].z < .4]
    for x, y in pebbles_: h_ = S_.down(x, y); bead(b, h_[0], h_[1] + pol(.3, R.uniform(0, 6)), R.uniform(.06, .17), (R.choice(d['peb']), .45), h=R.uniform(.5, .8), seg=6, sq=R.uniform(.65, 1))
    shell_fan(b, an(S_, -2.55, -3.6)[0] + Z * .02, .24, '#F2E2C4', '#C98A5A', rot=.8, S=10); shell_spire(b, an(S_, 2.6, -2.9)[0], .36, .11, '#EADCC0', '#B08D66', rot=2.4, S=7, whorls=3)
    return A(n, [fl, nr, fr, sr, b.obj()], ao=.08)


STONEC = ['#8F8880', '#7C7F88', '#A2937F', '#756F70', '#A89A82', '#86827C']


# ---------------------------------------------------------------- the burrow
@scene('crevice')
def crevice(n):
    """one dark doorway between boulders at the foot of the harbor wall, and the doorstep of someone who eats well"""
    R = random.Random(5); seed = 5; Y0 = 2.75; spill = lambda x, y: math.hypot(x * .8, y - Y0); side = lambda x, y: sm(2.7, 4.0, abs(x) + .4 * nz((x, y, 0), .6, 1))
    fan_ = lambda x, y: crest(((spill(x, y) + .25 * nz((x, y, 0), .6, 4)) / .66) % 1.0) * (.7 + .5 * nz((x, y, 0), .7, 7)) * sm(.8, 2.2, spill(x, y)) * (.45 + .55 * sm(6.5, 2, spill(x, y))) * (1 - side(x, y))
    def h(x, y): s_ = spill(x, y); return .10 + .10 * sm(3.2, .6, s_) * sm(1.6, .4, abs(x)) + .085 * fan_(x, y) + .25 * side(x, y) + .6 * sm(4.5, 9, y)
    hole = lambda x, y, z: np.sqrt((x / .86) ** 2 + ((y - 3.75) / 1.55) ** 2 + ((z - .15) / 1.42) ** 2)
    def paint(p, nn): t = fan_(p.x, p.y); s_ = spill(p.x, p.y); c = mix('#A5825F', '#E8CB9A', .15 + .75 * t + .3 * nz(p, .8, 2)); c = mix(c, '#7A5E4A', (1 - sm(0, .4, t)) * .35 + .30 * sm(1.5, .3, s_)); return mix(c, '#0E0C10', sm(Y0 - .25, Y0 + .55, p.y) * sm(1.35, .75, abs(p.x))), .38
    fl = terrain(n + 'f', span(-8, 1.1, -4.4, .52, 4.4, 1.1, 8), span(-8.8, .6, -5.4, .23, 3.4, .5, 5.4, 2.0, 13.7), h, paint, k=1.35)
    RC = ['#7D7480', '#8F8074', '#6C6A7C', '#9A8878', '#756E72']; w0 = rubbed(dark='#231D26', pale='#D6C6B4', foot='#4A424C', H=1.2, foot_to=.32, crust='#C46E84', crust_z=(.2, 1.0), seed=5, tops=.22)
    def dark(P, N, C, G, K_): C, G = w0(P, N, C, G, K_); e = hole(P[:, 0], P[:, 1], P[:, 2]); m = (1 - ns(1.0, 1.18, e)) * ns(Y0 - .05, Y0 + .85, P[:, 1]); return cmix(C, '#0B090D', m * 1.0), G * (1 - m)
    k = Clay(n + 'n', 3, warp=.09, wf=.9, k=.16)
    for c, r, ro in (((-1.62, 3.42, .42), (.92, .80, 1.12), .3), ((1.72, 3.36, .34), (.98, .82, .98), -.2), ((-3.1, 3.3, .22), (1.0, .85, .72), .1), ((3.35, 3.25, .2), (1.05, .9, .78), -.1), ((-2.35, 4.35, .75), (1.2, .95, 1.05), .1), ((2.5, 4.4, .7), (1.25, 1.0, 1.10), 0), ((-4.6, 4.0, .5), (1.2, 1.2, 1.1), 0), ((4.7, 3.9, .5), (1.2, 1.2, 1.15), 0)): k.ball(c, r, R.choice(RC), ro)
    k.ball((0, 5.15, .6), (2.1, 1.05, 1.35), '#6C6A7C'); k.slab((.05, 4.42, 1.78), (3.7, 1.35, .84), '#A08E7C', (.14, .04, .05), rnd=.5)
    k.ball((0, 3.75, .15), (.86, 1.55, 1.42), None, 0, k=.12, sub=True)
    for q, r, dp in (((-1.7, 2.6, .8), .34, .10), ((1.8, 2.5, .7), .34, .09), ((.5, 3.8, 1.9), .32, .08), ((-.9, 3.8, 2.0), .28, .07), ((3.2, 2.5, .6), .3, .07)): k.thumb(q, r, dp)
    k.score((-1.3, 3.75, 1.75), (1.1, 3.75, 1.70), .05, .04); k.score((-2.2, 2.75, .40), (-1.2, 2.65, .50), .045, .035); k.score((1.3, 2.6, .85), (2.3, 2.7, .80), .045, .035)
    rk = k.skin(2500, .062, dark, floor=.04, eye=EYES, lump=.035, lf=1.9)
    # the harbor wall stands on them: courses of pressed blocks
    wl = Clay(n + 'w', 4, warp=.045, wf=.9, k=.035); z = 1.0
    for r, hh in enumerate((.98, .84, .92, .80, .86)):
        x = -7.6 + .8 * (r % 2) + R.uniform(-.2, .2)
        while x < 7.4: w = R.uniform(1.15, 2.0); wl.slab((x + w / 2, 6.0 + .07 * r + R.uniform(-.05, .05), z + hh / 2), (w - .06, 1.0, hh - .05), R.choice(STONEC), (R.uniform(-.04, .04), 0, R.uniform(-.02, .02)), rnd=.32); x += w
        z += hh
    for q in ((-2.2, 5.5, 2.5), (1.0, 5.5, 3.2), (2.8, 5.5, 2.4), (-.4, 5.5, 3.9)): wl.thumb(q, .3, .06)
    wall = wl.skin(1250, .075, rubbed(dark='#2A2626', pale='#DCD0B8', foot='#5A6A3C', H=2.2, foot_to=.55, moss='#6E8040', moss_at=.34, z0=1.2, seed=7), floor=1.0, eye=EYES, lump=.03); S_ = Skin([fl, rk, wall]); b = Bag(n + 'b')
    # a mooring ring, rusted thin on one side
    q = S_.cast((-1.75, 3, 3.45), (0, 1, 0)); q = q[0] if q else Vector((-1.75, 5.5, 3.45)); bead(b, q, -Y, .17, ('#54302A', .3), top=('#7E4630', .3), h=.55, seg=8); rr = [q + Vector((.36 * math.sin(a), -.20 - .10 * math.cos(a), -.30 + .36 * math.cos(a))) for a in [2 * math.pi * i / 12 for i in range(13)]]; b.tube(rr, [.075 + .02 * math.sin(i * .9) for i in range(13)], lambda t: (mix('#5A342C', '#98583A', .5 + .5 * math.sin(t * 15)), .25), seg=6, per=1, caps=(0, 0))
    for i in range(3): strap_ = q + Vector((-.05 + .06 * i, -.02, -.15)); b.dome(strap_ - Z * (.25 + .22 * i), -Y, .06, .012, ('#8A4A30', .2), seg=6)
    # skirts of weed on the wall's foot, a curtain over the lintel but not over the door
    for x, z_, l_ in ((-3.3, 2.75, 1.2), (.15, 3.0, 1.0), (2.5, 2.8, 1.25), (1.4, 3.75, .7)): f_ = S_.cast((x, 3, z_), (0, 1, 0)); skirt(b, f_[0] if f_ else (x, 5.5, z_), -Y, X, 7, 1.5, l_, ['olive', 'bottle', 'mustard'], R, w=.095)
    for x in (-2.35, 2.45): weedy(b, S_, R, x, 5.2, -1.57 + R.uniform(-.2, .2), 2.5, ['ox', 'brown', 'mustard'], k=6, w=.10, fan=.16, spread=.8, n=6, lite=True, per=1)
    weedy(b, S_, R, .75, 5.0, -1.45, 1.35, ['olive', 'mustard'], k=4, w=.09, fan=.2, n=5, lite=True, per=1)
    for x, y, a in ((-3.4, .3, -.3), (3.4, -1.2, 3.3)): weedy(b, S_, R, x, y, a, 1.1, ['olive', 'ox'], k=3, w=.09, fan=.36, n=5, lite=True, per=1)
    front = lambda p, q: q.y < -.05 and q.z < .85 and .25 < p.z < 2.4 and abs(p.x) < 4.2 and float(hole(p.x, p.y, p.z)) > 1.25
    for p, q in pick(rk, R, 9, front, .62): lichen(b, S_, p, q, R.uniform(.18, .34), (R.choice(['#E8899C', '#CE5F80', '#EFA45E', '#B48AC0', '#EF8A34']), .35), R, seg=12)
    for p, q in cluster(rk, R, 11, lambda p, q: q.z > .3 and p.z > .5 and abs(p.x) < 4 and float(hole(p.x, p.y, p.z)) > 1.2, .4, .15, 4): acorn(b, p, q, R.uniform(.06, .12), seg=6)
    for i, (x, y, r) in enumerate(((-1.35, 2.22, .24), (1.45, 2.15, .20), (-2.7, 2.15, .27), (2.8, 1.95, .28))): bloom(b, *S_.down(x, y), r, *(('#A8302C', '#E0503F', '#F8B09A'), ('#C4567E', '#F2A7B4', '#FBE3DC'))[i % 2], k=10, seg=3)
    # the midden: empty shells either side of the door, none in the way
    for i, (x, y, r) in enumerate(((-1.10, 1.85, .27), (-1.75, 1.55, .22), (1.15, 1.70, .28), (1.75, 1.35, .20), (-2.05, .85, .24), (2.2, .55, .22), (-1.4, 1.3, .2))):
        g = S_.down(x, y)[0] + Z * .02
        if i % 3 < 2: shell_fan(b, g, r, *(('#F5E8CC', '#C98A5A'), ('#F9D3C4', '#D9786E'))[i % 2], rot=R.uniform(0, 6), S=9, tilt=.12)
        else: mussel(b, g + Z * .06, pol(1, i), Z, r * 1.8, R)
    shell_spire(b, S_.down(1.5, 1.95)[0], .40, .13, '#EADCC0', '#B08D66', rot=.5, S=7, whorls=3); shell_spire(b, S_.down(-1.0, 1.35)[0], .32, .10, '#F0DCD0', '#B8536A', rot=2.6, S=7, whorls=3); b.tube([S_.down(x, y)[0] + Z * .07 for x, y in ((2.0, 1.75), (2.25, 1.62), (2.42, 1.75))], [.07, .10, .03], grad(['#C65D3C', '#E88A5E'], .5), seg=6, per=2)
    for x, y in [(s_ * R.uniform(.85, 1.6), R.uniform(2.05, 2.5)) for s_ in (-1, 1) for _ in range(4)] + [(R.choice((-1, 1)) * R.uniform(2.45, 2.95), R.uniform(-5.2, 1.4)) for _ in range(12)]: h_ = S_.down(x, y); bead(b, h_[0], h_[1] + pol(.3, R.uniform(0, 6)), R.uniform(.06, .16), (R.choice(['#C9BBA2', '#8B8790', '#A4705A', '#E9DCC4', '#5E5A64']), .45), h=R.uniform(.5, .8), seg=6, sq=R.uniform(.65, 1))
    return A(n, [fl, rk, wall, b.obj()], ao=.08)


# ---------------------------------------------------------------- the surge gully
@scene('channel')
def channel(n):
    """water runs left to right and everything soft leans with it. Behind the far bank the legs of the jetty stand in the shallows"""
    R = random.Random(6); seed = 6; bend = lambda x: .35 * math.sin(x * .55 + .4)
    e_ = lambda x, y: (sm(2.0, 3.2, y - bend(x) + .35 * nz((x, y, 0), .7, 1)), sm(2.0, 3.0, -(y - bend(x)) + .35 * nz((x, y, 0), .7, 2)))
    flow = lambda x, y: crest(((y - bend(x) + .22 * nz((x * .35, y, 0), 1.0, 5) + .06 * x) / .58) % 1.0, .6) * (.55 + .8 * abs(nz((x * .3, y, 0), .8, 9)))
    far_ = lambda x, y: ripples(x, y, .8, 16, bend=.5) * sm(5.2, 6.4, y)
    def h(x, y): a, c = e_(x, y); return .07 + .095 * flow(x, y) * (1 - max(a, c)) + .05 * nz((x * .4, y, 0), .8, 3) + .34 * a + .26 * c + .10 * far_(x, y) + .12 * sm(8, 13, y)
    def paint(p, nn): a, c = e_(p.x, p.y); f = flow(p.x, p.y); far = far_(p.x, p.y); q = mix(mix('#8E9284', '#D5CBA8', .1 + .8 * f + .3 * nz((p.x * .35, p.y, 0), .9, 4)), '#E6CD9A', sm(.02, .3, nz((p.x * .3, p.y, 0), .8, 12)) * .6); q = mix(q, '#4E5A58', (1 - sm(.0, .4, f)) * .35 * (1 - a)); back_ = mix('#A98F6C', '#E0C492', .2 + .8 * far); return mix(mix(q, '#55595A', max(a * (1 - sm(5.0, 5.8, p.y)), c) * .6), back_, sm(5.0, 5.8, p.y)), .45
    fl = terrain(n + 'f', span(-8, 1.1, -4.8, .60, 4.8, 1.1, 8), span(-8.8, .9, -3.2, .20, 2.8, .7, 5.6, .32, 9.5, .7, 13.7), h, paint, k=1.4)
    RC = ['#6A7C84', '#7F8C8A', '#8C8478', '#5E6E7A', '#978C7C']; w = lambda q, z0=.05, H=1.0: rubbed(dark='#1F2A30', pale='#D2D0BE', foot='#46565A', H=H, foot_to=.35, crust='#C46E88', crust_z=(.22, .75), crust_k=.45, seed=q, tops=.25, z0=z0)
    k = Clay(n + 'n', 2, warp=.08, wf=.9, k=.12); lips = [(x, y + bend(x), z, w_, q) for x, y, z, w_, q in ()]
    def bank(y, z0, hh, dp, w0_, w1_, s_):
        x = -7.6
        while x < 7.6:
            w_ = R.uniform(w0_, w1_); cx = x + w_ / 2; H = hh * R.uniform(.75, 1.2); yy = y + bend(cx) + R.uniform(-.15, .15); k.slab((cx, yy + s_ * dp / 2, z0 + H / 2), (w_ * 1.04, dp, H), R.choice(RC), (s_ * R.uniform(-.02, .12), R.uniform(-.08, .08), R.uniform(-.15, .15)), rnd=.5, tx=.22); R.random() < .4 and k.ball((cx + w_ * .4, yy + s_ * .1, .12), (.36, .30, .32), R.choice(RC)); lips.append((cx, yy, z0 + H, w_, s_)); x += w_ + .05
    bank(2.62, -.12, .78, 1.35, 1.3, 2.5, 1); bank(3.75, .0, 1.12, 1.35, 1.5, 2.8, 1); bank(-2.55, -.12, .62, 1.4, 1.4, 2.6, -1); bank(-3.75, -.05, .82, 1.7, 1.6, 2.9, -1); bank(-5.3, -.05, .95, 2.4, 1.9, 3.2, -1)
    for x, y, z, w_, s_ in lips:
        if abs(x) < 4 and R.random() < .8: k.thumb((x + w_ * R.uniform(-.3, .3), y + s_ * .3, z), R.uniform(.24, .36), .07)
    for a_, b_ in (((-2.4, 2.7, .42), (-1.2, 2.75, .46)), ((.7, 2.7, .40), (1.9, 2.8, .44)), ((-1.0, 3.85, .85), (.4, 3.9, .80)), ((-1.8, -3.0, .5), (-.6, -3.0, .52))): k.score(a_, b_, .05, .035)
    rk = k.skin(2300, .068, w(6), floor=.05, eye=EYES, lump=.035, lf=1.8); S0 = Skin([fl, rk]); b = Bag(n + 'b')
    # the jetty legs: old trunks, pale and dry above, green and shaggy below, a collar of foam where the water moves
    pl = Clay(n + 'p', 5, warp=.05, wf=1.2, k=.08); P_ = [(-2.55, 6.35, .36, .06), (2.25, 6.75, .38, -.05), (-2.85, 9.2, .36, .03), (2.55, 9.7, .36, -.04), (-3.1, 12.2, .36, .0), (2.9, 12.7, .36, 0), (-6.6, 7.4, .36, 0), (6.6, 7.9, .36, 0)]
    for x, y, r, ln in P_: pl.log([(x, y, .0), (x + ln * 2, y + .05, 1.6), (x + ln * 5, y + .1, 5.4)], [r * 1.12, r, r * .92], '#8E7052')
    for a_, b_ in ((P_[0], P_[1]), (P_[2], P_[3]), (P_[4], P_[5])): pl.log([(a_[0] + .1, a_[1] - .30, 3.3), (b_[0] - .1, b_[1] - .30, 1.75)], .15, '#A3835E', k=.04); pl.log([(a_[0] - .2, a_[1] - .22, 3.9), (b_[0] + .2, b_[1] - .22, 3.95)], .19, '#9A7A58', k=.04)
    for i in (0, 2): a_, b_ = P_[i], P_[i + 2]; pl.log([(a_[0] + .3, a_[1], 3.75), (b_[0] + .3, b_[1], 3.8)], .15, '#8E7052', k=.04)
    def wood(P, N, C, G, K_): g = np.sin(P[:, 0] * 17 + 2.0 * pn(P * np.array([1, 1, .35], np.float32), 1.6, 2) + P[:, 1] * 9); C = C * (1 + .10 * g + .10 * pn(P, .9, 3))[:, None]; C = cmix(C, '#D9C09A', ns(2.0, 3.4, P[:, 2]) * .45); z = P[:, 2] + .35 * pn(P, 1.6, 5); C = cmix(C, '#4E6A34', (1 - ns(1.3, 2.0, z)) * .75); C = cmix(C, '#26352C', (1 - ns(.3, 1.0, z)) * .65); return cmix(C, '#2A1E16', ns(-.02, -.4, K_) * .7), .12 + .4 * (1 - ns(1.2, 2.0, z))
    legs = pl.skin(1250, .075, wood, floor=.0, eye=EYES, lump=.03, lf=2.5, fine=.012); S_ = Skin([fl, rk, legs])
    for x, y, r, ln in P_[:4]:
        c = Vector((x + ln * 2, y, 0)); m = 8 if y < 8 else 5
        for i in range(m): a = -2.95 + 2.75 * i / (m - 1) + R.uniform(-.12, .12); d = pol(1, a); z = R.uniform(1.35, 1.95); L_ = R.uniform(.8, 1.35); q = c + d * r * 1.02 + Z * z; col = WEED[('olive', 'bottle', 'mustard')[i % 3]]; frond(b, [q, q + d * .12 - Z * L_ * .3 + X * .06, q + d * .17 - Z * L_ * .65 + X * .16, q + d * .12 - Z * L_ + X * .24], [.06, .10, .105, .08], grad([col[0], col[1], col[2]], .55), per=1, up=d, lite=True)
        for i in range(5 if y < 8 else 0): a = R.uniform(-2.8, -.35); z = R.uniform(1.95, 2.5); acorn(b, c + X * ln * .6 + pol(r * .98, a, z), pol(1, a, .15), R.uniform(.06, .11), seg=7)
        S1 = 18; f = [1 + R.uniform(-.07, .07) for _ in range(S1)]; b.loft([[c + pol(r * k_ * f[j] * (1 + (.18 if math.cos(2 * math.pi * j / S1) > .3 else 0) * (k_ > 1.1)), 2 * math.pi * j / S1, 1.30 + z_) for j in range(S1)] for k_, z_ in ((1.55, -.03), (1.42, .035), (1.05, .03))], [('#A9C9C0', .6), ('#E6EEE2', .4), ('#C4D8CC', .5)])
    near2 = sorted([q for q in lips if q[4] > 0 and .9 < q[2] and abs(q[0]) < 3.9], key=lambda q: abs(q[0]))[:3]
    for x, y, z, w_, s_ in near2: weedy(b, S_, R, x - .3, y + .9, -1.05, 2.0, ['olive', 'mustard', 'bottle'], k=4, w=.125, fan=.18, spread=1.0, n=5, lite=True, per=1, curl=.35)
    for x, y in ((-2.7, 3.2), (1.0, 3.3)): weedy(b, S_, R, x, y + bend(x), -.95, 1.2, ['green', 'bottle'], k=4, w=.085, fan=.16, n=5, lite=True, per=1, curl=.35)
    for x, y, c in ((-2.9, -3.3, ['green', 'olive']), (-.3, -3.4, ['olive', 'mustard']), (2.2, -3.3, ['ox', 'brown'])): weedy(b, S_, R, x, y + bend(x), .25, 1.5, c, k=4, w=.095, fan=.16, spread=1.0, n=5, lite=True, per=1, curl=.35)
    bed(b, S_, 1.5, -3.5, 5, R, r=.12); bed(b, S_, 2.7, 3.35, 3, R, r=.12)
    low_ = lambda p, q: q.z < .9 and .2 < p.z < 1.1 and abs(p.x) < 4.2 and (q.y < .1 or p.y < 0)
    for p, q in pick(rk, R, 9, low_, .7): lichen(b, S_, p, q, R.uniform(.17, .32), (R.choice(['#E8899C', '#CE5F80', '#B48AC0', '#EFAE50', '#E9743C']), .35), R, seg=12)
    for p, q in cluster(rk, R, 8, lambda p, q: q.z > .5 and p.z > .4 and abs(p.x) < 4, .4, .15, 4): acorn(b, p, q, R.uniform(.06, .12), seg=6)
    for x, y, r in ((-2.6, 2.32, .27), (2.9, 2.35, .25), (-.2, 2.42, .22), (2.7, -2.25, .24)): bloom(b, *S_.down(x, y + bend(x)), r, '#A8302C', '#E0503F', '#F8B09A', k=10, seg=3)
    for x, y in [(R.uniform(-3.6, 3.6), s_ * R.uniform(1.95, 2.3)) for s_ in (1, -1) for _ in range(6)]: h_ = S_.down(x, y + bend(x)); bead(b, h_[0], h_[1] + pol(.3, R.uniform(0, 6)), R.uniform(.07, .17), (R.choice(['#E4DCC8', '#8E979A', '#5E6A70', '#B98A74', '#C9BBA2']), .5), h=R.uniform(.5, .8), seg=6, sq=R.uniform(.65, 1))
    return A(n, [fl, rk, legs, b.obj()], ao=.08)


# ---------------------------------------------------------------- open sand, for digging
SANDS = dict(lit='#F0C893', mid='#D9A86F', low_='#9A6C49', wet='#8C6248')
@scene('sandflat')
def sandflat(n):
    """ribbed sand with worm casts, then a run-off of bright water, a weedy rock, a bar, and the sea far back"""
    R = random.Random(7); WL = .68
    yc = lambda x: 4.75 + .42 * math.sin(x * .55 + .5) - .10 * x + .12 * math.sin(x * 1.7); hw = lambda x: .95 + .22 * math.sin(x * .8 + 2)
    def run(x, y): return 1 - sm(.55, 1.25, abs(y - yc(x) + .10 * nz((x, y, 0), 1.3, 3)) / hw(x))          # 1 in the bed of the run-off
    sea = lambda x, y: sm(9.6, 11.2, y + .5 * math.sin(x * .5 + 1) + .3 * nz((x, y, 0), .5, 6))
    def rip(x, y): c = sm(.9, 3.4, math.hypot(x, (y + .3) * .7)); return ripples(x, y, WL, 7, bend=.42) * (.42 + .58 * c) * (1 - .92 * sm(.0, .55, run(x, y))) * (1 - .8 * sea(x, y))
    rx, ry = 2.35, 6.75; pit = lambda x, y: math.exp(-((x - rx) ** 2 / 2.6 + (y - ry + .3) ** 2 / 1.5))
    def h(x, y): return .12 + .10 * nz((x, y, 0), .28, 2) * sm(1, 4, math.hypot(x, y)) + .135 * rip(x, y) - .34 * run(x, y) + .10 * sm(1.9, 1.2, abs(y - yc(x)) / hw(x)) * (1 - run(x, y)) - .22 * pit(x, y) + .16 * sm(6.0, 7.6, y) * (1 - sea(x, y)) - .45 * sea(x, y)
    lv = lambda x, y: -.035 + .012 * math.sin(x * 1.3 + y * 2.0)
    def paint(p, nn):
        t = rip(p.x, p.y) / .9; d = lv(p.x, p.y) - p.z; wet = max(sm(-.16, .02, d), .55 * sm(2.4, 4.0, p.y) * (1 - sm(6.2, 7.6, p.y))); u = .5 + .9 * nz(p, .55, 1) + .3 * nz(p, 1.7, 5)
        c = mix(SANDS['mid'], SANDS['lit'], sm(.15, .95, t) * .9 + .25 * (u - .5)); c = mix(c, SANDS['low_'], (1 - sm(.02, .42, t)) * .62 * (.7 + .5 * u)); c = mix(c, SANDS['wet'], wet * .72); return c, .16 + .34 * wet + .10 * (1 - t)
    xs = span(-8, 1.1, -4.4, .55, 4.4, 1.1, 8); ys = span(-8.8, .36, -5.4, .162, 3.9, .28, 9.2, .7, 13.7); fl = terrain(n + 'f', xs, ys, h, paint, k=1.25)
    water = sheet(n + 'w', span(-8, .8, -4.8, .40, 4.8, .8, 8), span(2.9, .19, 7.3, .4, 9.3, .3, 11.4, .6, 13.7), lv, h, ('#D8CFA8', '#A5D3C8', '#4FA3AA'), lambda x, y: .62 * sm(.1, 1, run(x, y)) + 1.0 * sea(x, y))
    # the rock in the corner, with a scour round its foot
    k = Clay(n + 'k', 3, warp=.10, wf=.9, k=.22); g0 = h(rx, ry); k.ball((rx + .1, ry + .1, .25), (1.20, .82, .88), '#6B6F7C', .15); k.ball((rx - .72, ry - .12, .08), (.72, .62, .60), '#7F7873', .3); k.ball((rx + .85, ry - .25, .05), (.70, .58, .52), '#5C6474', -.2); k.ball((rx + .30, ry + .15, .82), (.72, .55, .42), '#8A8580', .1)
    k.thumb((rx - .1, ry - .8, .6), .34, .09); k.thumb((rx + .75, ry - .5, .75), .26, .07); k.score((rx - 1.0, ry - .55, .42), (rx + .1, ry - .75, .30), .05, .035); k.score((rx - .2, ry - .5, 1.02), (rx + .9, ry - .4, .92), .045, .03)
    rock_ = k.skin(1100, .055, rubbed(H=1.2, z0=-.2, foot_to=.42, moss='#6E7E3A', moss_at=.12, seed=3), floor=-.45, eye=EYES); S_ = Skin([fl, rock_]); b = Bag(n + 'b')
    weedy(b, S_, R, rx - .1, ry + .1, -1.75, 1.75, ['olive', 'mustard', 'olive'], k=6, w=.14, fan=.32, spread=1.0, lite=True); weedy(b, S_, R, rx + .9, ry - .05, -1.1, 1.35, ['ox'], k=4, w=.12, fan=.30, spread=.9, lite=True); weedy(b, S_, R, rx - .8, ry + .1, -2.4, 1.2, ['bottle', 'olive'], k=3, w=.12, fan=.36, lite=True)
    for p, q in cluster(rock_, R, 9, lambda p, q: q.y < .2 and q.z > .1 and p.z > .35, .5): acorn(b, p, q, R.uniform(.06, .12))
    # what the tide forgot
    for x, y, s_ in ((-2.62, -1.7, 1.0), (2.75, -3.9, .85), (-2.15, 3.05, .8), (2.55, 2.35, .72), (-2.7, -5.4, .95), (3.1, -.6, .7), (-1.9, 7.3, .8), (-.6, 7.9, .65)): coil(b, S_.down(x, y)[0] - Z * .02, .27 * s_, R)
    for x, y, r, c in ((-2.75, 2.2, .30, 0), (2.5, -2.6, .26, 1), (-2.85, -3.4, .24, 1), (.9, 3.35, .21, 0), (2.4, -5.6, .27, 0), (-.9, 7.0, .22, 1)): shell_fan(b, S_.down(x, y)[0] + Z * .02, r, *(('#F7EBD2', '#C98A5A'), ('#F9D3C4', '#D9786E'))[c], rot=R.uniform(0, 6), S=11, tilt=.12)
    for x, y in ((-3.0, -.55), (2.85, 1.3)): shell_spire(b, S_.down(x, y)[0], .42, .13, '#F1E4C9', '#B0784E', rot=R.uniform(0, 6), S=8, whorls=4)
    for i in range(3): fucus(b, S_.down(-3.1 + .1 * i, 3.0 - .15 * i)[0] + Z * .03, -.75 + i * .5, .95, ('olive', 'mustard', 'brown')[i], R, S_, w=.078, lite=True)
    for i in range(2): fucus(b, S_.down(3.5, -1.7 - .2 * i)[0] + Z * .03, 2.7 + i * .5, .9, ('ox', 'olive')[i], R, S_, w=.075, lite=True)
    grit(b, S_, R, drift_of(R, 18, (-2.4, 3.55), 1.6, .25, -.05) + drift_of(R, 16, (2.0, 3.3), 1.5, .25, -.1) + drift_of(R, 8, (2.75, -4.6), .4, .8) + drift_of(R, 7, (-2.85, -2.4), .3, .8), ['#F4EAD6', '#E6C7AE', '#8B8A8C', '#C98A76', '#5F6872', '#93A698'])
    return A(n, [fl, water, rock_, b.obj()], ao=.06)


# ---------------------------------------------------------------- smooth damp sand, for brushing
@scene('sandbrush')
def sandbrush(n):
    """damp sand with broad soft swells and a skin of water here and there. Far back an old anchor, half sunk in its own puddle"""
    R = random.Random(17); ax, ay, aa = -1.25, 5.75, .38; D = pol(1, aa); S = pol(1, aa + math.pi / 2); u = lambda x, y: (Vector((x - ax, y - ay, 0)).dot(D), Vector((x - ax, y - ay, 0)).dot(S))
    def pool(x, y): p, q = u(x, y); return math.exp(-((p - .9) ** 2 / 2.6 + (q + .25) ** 2 / 1.0))
    sea = lambda x, y: sm(8.9, 10.8, y - .06 * x + .35 * math.sin(x * .6) + .3 * nz((x, y, 0), .5, 6))
    def rip(x, y): return ripples(x, y, 1.85, 17, bend=.55, lean=-.16) * (.35 + .65 * sm(.8, 3.6, math.hypot(x, y * .75))) * (1 - .8 * pool(x, y)) * (1 - sea(x, y))
    fine_ = lambda x, y: ripples(x, y, .44, 21, bend=.3, lean=-.22) * sm(3.2, 5.2, y + .5 * x * .3 + .7 * nz((x, y, 0), .6, 9)) * (1 - pool(x, y)) * (1 - sea(x, y))
    def h(x, y): return .12 + .09 * nz((x, y, 0), .3, 12) * sm(1, 4, math.hypot(x, y)) + .115 * rip(x, y) + .05 * fine_(x, y) - .36 * pool(x, y) - .42 * sea(x, y)
    lv = lambda x, y: -.055 + .01 * math.sin(x * 1.1 + y * 1.7)
    def paint(p, nn):
        t = rip(p.x, p.y); f = fine_(p.x, p.y); d = lv(p.x, p.y) - p.z; damp = sm(-.02, .30, nz(p, .34, 31) + .10 * (1 - t)); wet = max(sm(-.18, .0, d), .8 * damp * (1 - .5 * t)); v = .5 + .8 * nz(p, .6, 2)
        c = mix('#C39B74', '#E6C49A', sm(.1, .9, t) * .8 + .3 * (v - .5) + .25 * f); c = mix(c, '#9A7460', (1 - sm(.0, .5, t)) * .40); c = mix(c, '#84695F', wet * .62); return c, .22 + .46 * wet
    fl = terrain(n + 'f', span(-8, 1.1, -4.6, .5, 4.6, 1.1, 8), span(-8.8, .5, -5.0, .26, 3.2, .18, 8.2, .6, 13.7), h, paint, k=1.35); water = sheet(n + 'w', span(-8, .9, -4.8, .34, 4.8, .9, 8), span(4.2, .17, 7.8, .35, 10.6, .6, 13.7), lv, h, ('#D8CFA8', '#A9D0C8', '#4F9FA8'), lambda x, y: .55 * sm(.2, .9, pool(x, y)) + 1.05 * sea(x, y))
    # the anchor lies on its side, crown to the lower left, one arm already gone into the sand
    k = Clay(n + 'k', 5, warp=.035, wf=1.6, k=.10); at = lambda p, q, z: Vector((ax, ay, 0)) + D * p + S * q + Z * z; RU, RD, RO = '#8A4632', '#5E342C', '#AE6A44'
    k.log([at(-.05, 0, -.02), at(1.3, .03, .26), at(2.55, 0, .52)], [.20, .165, .13], RU); k.ball(at(-.10, 0, .0), (.30, .30, .26), RD)
    arc = lambda s_, t: at(-.10 + 1.05 * (1 - math.cos(t)), s_ * 1.22 * math.sin(t), .02 + (.30 if s_ < 0 else -.24) * t); k.log([arc(-1, t) for t in (0, .35, .7, 1.05)], [.19, .175, .15, .13], RD); k.log([arc(1, t) for t in (0, .35, .7, 1.0)], [.19, .17, .15, .12], RU)
    for s_ in (-1, 1): q = arc(s_, .98); k.slab(q + Z * .02, (.62, .44, .15), RO, (0, .15 * s_, aa + s_ * 1.0), rnd=.45, tx=0, k=.09)
    k.log([at(2.12, -.78, .40), at(2.14, 0, .45), at(2.12, .82, .52)], [.10, .125, .10], RD); [k.ball(at(2.12, q, z), .16, RO) for q, z in ((-.82, .40), (.86, .53))]; k.ring(at(2.80, 0, .56), .24, .065, RU, (.35, .2, aa), k=.04)
    k.thumb(at(.7, -.2, .3), .2, .05); k.score(at(.35, -.12, .2), at(1.7, -.12, .4), .035, .025)
    iron = k.skin(1500, .042, rubbed(dark='#2E1C1A', pale='#C08A62', foot='#3A2A28', H=.8, foot_to=.18, z0=-.05, seed=4, pale_k=.5), floor=-.42, eye=EYES, lump=.022, lf=4.5, fine=.010, ff=11, soft=.12); S_ = Skin([fl, iron]); b = Bag(n + 'b')
    for p, q in cluster(iron, R, 12, lambda p, q: q.z > .3 and p.z > .08, .4, .12, 3): acorn(b, p, q, R.uniform(.05, .10))
    weedy(b, S_, R, *at(1.0, .10, 0).xy, -1.35, 1.25, ['olive', 'mustard'], k=5, w=.10, fan=.36, spread=.9, lite=True); weedy(b, S_, R, *at(1.95, .3, 0).xy, -1.7, 1.15, ['bottle', 'green'], k=4, w=.10, fan=.36, lite=True)
    e = at(2.98, .02, .5); cordage(b, [e + Vector(q) for q in ((-.10, .05, .08), (.12, -.14, .10), (.35, -.40, -.18), (.85, -.52, -.38), (1.4, -.20, -.36), (2.0, -.35, -.36), (3.2, .2, -.36))], .085, ('#B98A4C', '#EBCB8E'), tuft=False)
    # shell grit in drifts at the edges, thicker toward the water
    G = ['#F6ECD8', '#EBCBB2', '#D98C7A', '#8B8A8C', '#F1DCC0', '#5F6872', '#93A698']
    grit(b, S_, R, drift_of(R, 34, (-2.75, 2.6), .75, .5, .5) + drift_of(R, 30, (2.75, .9), .55, .8, .2) + drift_of(R, 24, (-2.8, -3.6), .6, .7) + drift_of(R, 26, (2.6, -4.9), .7, .6) + drift_of(R, 20, (1.6, 3.9), 1.0, .3, .2), G, r=(.03, .085))
    for x, y, r, c in ((-2.55, 2.45, .28, 0), (2.7, 1.5, .27, 1), (-2.65, -3.2, .25, 1), (2.4, -4.4, .30, 0), (1.9, 4.05, .20, 1), (-3.0, 3.0, .2, 1), (2.85, .1, .19, 0)): shell_fan(b, S_.down(x, y)[0] + Z * .02, r, *(('#F7EBD2', '#C98A5A'), ('#F9D3C4', '#D9786E'))[c], rot=R.uniform(0, 6), S=11, tilt=.12)
    mussel(b, S_.down(-2.85, 1.7)[0] + Z * .08, pol(1, .5), Z, .5, R); mussel(b, S_.down(2.6, -5.5)[0] + Z * .08, pol(1, 2.5), Z, .46, R); shell_spire(b, S_.down(2.9, -2.1)[0], .44, .13, '#F1E4C9', '#B0784E', rot=2.5, S=8, whorls=4); feather(b, S_.down(-2.9, -1.2)[0] + Z * .03, .9, .95)
    return A(n, [fl, water, iron, b.obj()], ao=.06)


# ---------------------------------------------------------------- the strandline
@scene('strandset')
def strandset(n):
    """where the last tide stopped: damp sand below, a thick roll of wrack and lost things across, dry sand above, the foot of the harbor steps"""
    R = random.Random(27); wy = lambda x: 4.85 + .34 * math.sin(x * .95 + .5) + .10 * math.sin(x * 2.3); dry = lambda x, y: sm(-.7, .5, y - wy(x) + .3 * nz((x, y, 0), .9, 2)); sw = [(-1.9, .10, .9, 1.1), (-4.6, -.12, .8, .2), (2.55, -.04, .7, 2.6)]     # swash marks: height, slope, bow, phase
    def mark(x, y): return max(math.exp(-((y - (y0 + s_ * x + b_ * .30 * math.sin(x * .8 + p_))) / .15) ** 2) * sm(-.45, .1, nz((x, y0, 0), .5, 7)) for y0, s_, b_, p_ in sw) * sm(.6, 1.6, math.hypot(x, y))
    soft = lambda x, y: ripples(x, y, 1.05, 27, bend=.7, lean=.22) * dry(x, y)
    def h(x, y): c = sm(1.4, 3.4, math.hypot(x, y)); return .08 + .07 * nz((x, y, 0), .35, 3) * c + .035 * nz((x, y, 0), 1.4, 4) * c + .055 * mark(x, y) + dry(x, y) * (.16 + .07 * soft(x, y) + .10 * nz((x, y, 0), .8, 5)) + .06 * sm(5.5, 9, y)
    def paint(p, nn):
        d = dry(p.x, p.y); m = mark(p.x, p.y); t = soft(p.x, p.y); v = .5 + .8 * nz(p, .5, 3) + .3 * nz(p, 1.9, 5); low_ = mix(mix('#A67C5A', '#C2966C', v), '#82624E', sm(-1.5, -6.5, p.y) * .5); w = .5 * sm(-.05, .3, nz(p, .4, 11)); low_ = mix(low_, '#94705A', w * .6); hi_ = mix(mix('#EBCB9C', '#FBE8C4', v), '#C99A6A', (1 - sm(0, .4, t)) * .35); c = mix(low_, hi_, d); return mix(c, '#EBD2AE', m * .20 * (1 - d)), (.32 + .24 * w) * (1 - d) + .04 * d
    fl = terrain(n + 'f', span(-8, 1.1, -4.4, .5, 4.4, 1.1, 8), span(-8.8, .55, -5.2, .235, 6.4, .6, 13.7), h, paint, k=1.35)
    # harbor steps: big pressed blocks, green to the height of the spring tides
    st = Clay(n + 's', 2, warp=.03, wf=.8, k=.035); z = .0; y = 7.1
    for r in range(5):
        x = -2.15 + R.uniform(-.1, .1)
        for i in range(3): w = (1.35, 1.75, 1.45)[(i + r) % 3] * R.uniform(.94, 1.06); st.slab((x + w / 2, y + .75, z + .10), (w - .05, 1.75, .66 + R.uniform(-.03, .03)), R.choice(STONEC), (R.uniform(-.02, .02), R.uniform(-.02, .02), R.uniform(-.02, .02)), rnd=.24); x += w
        y += .92; z += .46
    for s_, x0 in ((-1, -2.65), (1, 3.0)):
        for r in range(4):
            for i in range(3): w = R.uniform(1.5, 1.9); st.slab((x0 + s_ * (w / 2 + i * 1.75 - .1 + .5 * (r % 2) * (i > 0)), 8.3 + .06 * r, .10 + r * .62), (w, 1.0, .60), R.choice(STONEC), (0, 0, R.uniform(-.03, .03)), rnd=.28)
    for q in ((-1.0, 7.1, .3), (1.3, 8.0, .75), (.2, 7.2, .32), (-3.6, 7.8, .7), (3.9, 7.8, 1.0)): st.thumb(q, .3, .05)
    st.score((-1.6, 7.0, .18), (-.7, 7.0, .22), .04, .03); st.score((.9, 7.9, .62), (1.7, 7.9, .68), .04, .03)
    walls = st.skin(1350, .055, rubbed(moss='#76863F', moss_at=.42, foot='#5E7038', H=1.3, foot_to=.42, z0=0, seed=6, pale='#E4DAC2', tops=.45), floor=.0, eye=EYES, lump=.025, fine=.012)
    # the roll of wrack: a dark core, then straps, forks, pods and lost things
    core = Clay(n + 'c', 3, warp=.12, wf=1.7, k=.25); X_ = [-6.5 + .72 * i for i in range(19)]
    for i, x in enumerate(X_): core.ball((x, wy(x) + R.uniform(-.10, .10), .26), (.62, .46 * R.uniform(.85, 1.2), .24 * R.uniform(.85, 1.25)), ('#5E4226', '#4C4A28', '#6A302C', '#66502A')[i % 4], R.uniform(-.4, .4))
    roll = core.skin(650, .07, rubbed(dark='#2A2016', pale='#94743E', foot='#3A2C1E', H=.4, foot_to=.2, seed=2), floor=.05, eye=EYES, lump=.05, lf=4); S_ = Skin([fl, roll, walls]); b = Bag(n + 'b')
    for i in range(34):
        x = -4.3 + 8.6 * (i + .5) / 34 + R.uniform(-.15, .15); y = wy(x) + R.gauss(0, .16); a = R.choice((0, math.pi)) + R.gauss(0, .55); c = WEED[('brown', 'olive', 'ox', 'mustard', 'brown', 'bottle')[i % 6]]; l = R.uniform(.7, 1.35); w = R.uniform(.08, .14); up_ = .04 + .05 * (i % 3); P = [Vector((x, y, 0)) + pol(l * t, a + .5 * t * (-1) ** i) for t in (-.5, -.22, .08, .34, .55)]
        frond(b, [Vector((q.x, q.y, S_.down(q.x, q.y)[0].z + up_ * (1.2 if 0 < j < 4 else .3))) for j, q in enumerate(P)], [w * .6, w, w * 1.1, w, w * .7], grad([c[0], c[1], mix(c[1], c[2], .5)], .45), per=2, lite=True, ruff=.02, rf=1.4)
    for i, (x, dy, a, k_) in enumerate(((-3.0, -.15, -1.9, 'mustard'), (-1.75, -.2, -1.2, 'olive'), (-.2, -.2, -2.0, 'brown'), (1.15, -.2, -1.25, 'olive'), (2.6, -.15, -1.75, 'mustard'), (-2.3, .25, 1.3, 'ox'), (.6, .3, 1.7, 'olive'), (3.3, .1, -.9, 'brown'))): fucus(b, S_.down(x, wy(x) + dy)[0] + Z * .05, a, .92, k_, R, S_, w=.075, lite=True)
    # a crate end, a branch, blue rope, a cork, a feather
    cr = Clay(n + 'e', 4, warp=.02, wf=1.2, k=.015); M = Matrix.Translation((2.05, 5.35, .32)) @ Euler((.62, .10, .42)).to_matrix().to_4x4(); ro = (.62, .10, .42)
    for i in range(3): cr.slab(M @ Vector((0, -.42 + .42 * i, 0)), (1.75, .38, .13), ('#B98A56', '#A87848', '#C99C66')[i], ro, rnd=.36)
    for s_ in (-1, 1): cr.slab(M @ Vector((s_ * .70, 0, .12)), (.26, 1.28, .14), '#8E6440', ro, rnd=.36)
    crate = cr.skin(600, .035, rubbed(dark='#3A2618', pale='#E8CDA0', foot='#5A4230', H=.6, foot_to=.12, seed=5, pale_k=.5), floor=-.1, eye=EYES, lump=.012, lf=4, fine=.008, ff=14)
    for s_ in (-1, 1):
        for i in range(3): bead(b, M @ Vector((s_ * .70, -.42 + .42 * i, .185)), M.to_3x3() @ Z, .055, ('#7A4A34', .4), h=.6, seg=6)
    g = lambda x, y, z: S_.down(x, y)[0] + Z * z; wood = lambda t: (mix('#9C8A78', '#D2C2AA', .5 + .5 * math.sin(t * 13)), .1); b.tube([g(-3.6, 5.75, .10), g(-2.7, 5.55, .22), g(-1.7, 5.42, .30), g(-.75, 5.62, .42)], [.15, .17, .13, .06], wood, seg=8, per=3, tip=.4, grain=.10); b.tube([g(-2.4, 5.5, .28), g(-2.15, 5.95, .42), g(-1.7, 6.35, .40)], [.10, .075, .04], wood, seg=6, per=2, grain=.1); b.tube([g(-1.55, 5.4, .32), g(-1.35, 5.05, .30), g(-1.2, 4.75, .12)], [.08, .06, .035], wood, seg=6, per=2, grain=.1)
    cordage(b, [g(.15, 4.35, .06), g(.45, 4.75, .16), g(.95, 4.95, .20), g(1.05, 5.35, .16), g(.6, 5.5, .14), g(.35, 5.15, .20), g(.75, 4.75, .22), g(1.35, 4.65, .14), g(1.75, 4.25, .06), g(2.3, 4.15, .05)], .07); cork(b, g(-.55, 4.55, .17), .20, '#D8603A', 1); cork(b, g(3.15, 4.75, .24), .17, '#E3B34A', 2.2)
    feather(b, g(-1.15, 4.05, .03), .35, 1.05); feather(b, g(1.2, 6.5, .03), 2.4, .7, cols=('#8E8A8C', '#6E6A70', '#2F2C34'))
    G = ['#F6ECD8', '#EBCBB2', '#D98C7A', '#8B8A8C', '#F1DCC0', '#5F6872', '#93A698']; pts = []
    for y0, s_, b_, p_ in sw: pts += [(x, y0 + s_ * x + b_ * .30 * math.sin(x * .8 + p_) + R.gauss(0, .07)) for x in [R.uniform(-3.4, 3.4) for _ in range(10)] if math.hypot(x, y0) > 2.3]
    grit(b, S_, R, pts + drift_of(R, 14, (-2.6, 3.7), .8, .2) + drift_of(R, 10, (2.7, 3.75), .6, .2), G, r=(.03, .075))
    for x, y, r, c in ((-2.75, 1.3, .27, 1), (2.6, -.6, .25, 0), (-2.3, -4.75, .27, 0), (2.5, -5.2, .24, 1), (2.75, 3.3, .24, 1), (-3.2, 3.6, .24, 0)): shell_fan(b, S_.down(x, y)[0] + Z * .02, r, *(('#F7EBD2', '#C98A5A'), ('#F9D3C4', '#D9786E'))[c], rot=R.uniform(0, 6), S=11, tilt=.12)
    weedy(b, S_, R, -1.4, 7.5, -1.6, .8, ['green', 'bottle'], k=5, w=.085, fan=.2, spread=1.2, lite=True, pods=0, per=1); weedy(b, S_, R, 1.0, 7.6, -1.5, .7, ['green', 'olive'], k=5, w=.085, fan=.2, spread=1.2, lite=True, pods=0, per=1)
    return A(n, [fl, walls, roll, crate, b.obj()], ao=.07)


# ---------------------------------------------------------------- under the kelp
def stem(b, p, a, h, R, cols, sk, r=.15, blades=4, l=2.6, w=.26, lite=False, face=-math.pi / 2, root=True):
    """one kelp: a gripping root, a stalk that leans with the surge, and heavy straps arching over toward the camera"""
    p = Vector(p); t1 = p + pol(h * .16, a + .4, h * .5); t2 = p + pol(h * .42, a, h)
    if root: holdfast(b, p, r * 3.6, ['#5E3C22', '#8E6236', '#B98A52'], R, k=5 if lite else 7, seg=4, skin=sk, per=1)
    b.tube([p + Z * r * 1.2, t1, t2], [r * 1.25, r * .85, r * 1.1], grad([mix(cols[0], '#5E3C22', .5), cols[0], cols[1]], .45), seg=5 if lite else 7, per=2 if lite else 3)
    for q in range(blades):
        f = (q - (blades - 1) / 2); a2 = face + f * .60 + R.uniform(-.16, .16); L_ = l * R.uniform(.78, 1.15); ww = w * R.uniform(.8, 1.15); up_ = R.uniform(.25, .5); P = [t2 - Z * .05]; n = 5 if lite else 6
        for i in range(1, n + 1): t = i / n; o = t2 + pol(L_ * (t - .18 * t * t), a2 + .35 * math.sin(t * 3 + q)); g = sk.down(o.x, o.y)[0].z; P.append(Vector((o.x, o.y, max(g + .10 + .05 * (q % 3), t2.z + up_ * math.sin(min(1, t * 2.2) * 1.6) - 1.9 * max(0, t - .22) ** 1.35 * L_ * .62))))
        k = R.uniform(-.12, .12); c = [mix(x, '#F0D880' if k > 0 else '#2A2410', abs(k)) for x in cols]; frond(b, P, [ww * (.26 + .84 * sm(0, .5, i / n) - .55 * sm(.66, 1, i / n)) for i in range(n + 1)], grad([c[0], mix(c[0], c[1], .7), c[1], mix(c[1], c[2], .7)], .6), per=1 if lite else 2, lite=lite, ruff=.085, rf=1.9 if not lite else 2.6, th=.11, tip=1.6, rib=.5, twist=R.uniform(-.5, .5))
KELP = [('#4A3A1C', '#7E6A2A', '#B29C48'), ('#56321A', '#8E5A28', '#C08A40'), ('#36421E', '#5E6E30', '#98A050')]


@scene('kelpfloor')
def kelpfloor(n):
    """worn bedrock slabs with dark joints, and behind them the forest: stalks, straps and shade"""
    R = random.Random(8); seed = 8; e_ = lambda x, y: max(sm(2.9, 4.2, abs(x) + .5 * nz((x, y, 0), .6, 1)), sm(4.0, 5.4, y + .5 * nz((x, y, 0), .6, 2)))
    fl = terrain(n + 'f', [-8, -6, -4.6, -3.4, 0, 3.4, 4.6, 6, 8], span(-8.8, 1.1, 4.0, 1.4, 13.7), lambda x, y: -.12 + .06 * nz((x, y, 0), .45, 5) + .25 * e_(x, y) + .7 * sm(6, 13, y), lambda p, nn: (mix('#1E2027', '#4A4636', .8 * e_(p.x, p.y) + .3 * nz(p, .8, 3)), .5), k=1.3)
    # bedrock: big worn slabs, broken along irregular joints, dark cracks between them, each pressed a little hollow
    pv = Bag(n + 'p'); sd = [Vector((R.uniform(-4, 4), R.uniform(-7.5, 4), 0))]; far = lambda a, q: math.hypot(a.x - q.x, (a.y - q.y) * 1.35)
    while len(sd) < 27: sd.append(max((Vector((R.uniform(-4.4, 4.4), R.uniform(-8.6, 4.6), 0)) for _ in range(14)), key=lambda a: min(far(a, q) for q in sd)))
    def cell(c, gap):
        P = [Vector(q) for q in ((-4.8, -9.0, 0), (4.8, -9.0, 0), (4.8, 5.2, 0), (-4.8, 5.2, 0))]
        for q in sd:
            if q is c: continue
            d = (q - c).normalized(); m = (q + c) / 2 - d * gap; out = []
            for a, e in zip(P, P[1:] + P[:1]):
                u, v = (a - m).dot(d), (e - m).dot(d)
                if u <= 0: out.append(a)
                if u * v < 0: out.append(a.lerp(e, u / (u - v)))
            P = out
        P = [a for a, e in zip(P, P[1:] + P[:1]) if (a - e).length > .22]; out = []
        for a, e in zip(P, P[1:] + P[:1]): l = (e - a).length; f = min(.34, .24 / l); out += [a.lerp(e, f)] + ([a.lerp(e, .5)] if l > 1.5 else []) + [a.lerp(e, 1 - f)]
        return out
    for c in sd:
        o = cell(c, .045); K_ = len(o); m = sum(o, Vector()) / K_; wp = lambda q: q + Vector((nz(q, .9, 4), nz(q, .9, 8), 0)) * .24; z0 = .13 + .07 * nz(c, .5, 3) + R.uniform(-.035, .035); tl = (R.uniform(-.025, .025), R.uniform(-.025, .025)); cc = mix(R.choice(['#5A6478', '#6E6A70', '#66707E', '#7A7068', '#525C70']), '#94897E', R.uniform(0, .2))
        def rg(gap, z): return [wp(q + (m - q).normalized() * gap) + Z * (z + tl[0] * (q.x - m.x) + tl[1] * (q.y - m.y) + .05 * nz(q, .9, 5)) for q in o]
        def cl(p, k=0): r_ = math.hypot(p.x, p.y * .75); q = mix(mix(cc, '#A49C8A', .45 * sm(-.1, .4, nz(p, .9, 2)) + k), '#B4687E', sm(.02, .24, nz(p, 1.1, 7)) * sm(1.9, 3.1, r_) * .55); return q, .5
        r0, r1, r2, r3 = rg(0, z0 - .28), rg(.02, z0 - .09), rg(.12, z0 - .005), rg(.34, z0 + .012); pv.loft([r0, r1, r2, r3], [[(L('#16171D'), .4)] * K_, [(mix(cl(p)[0], '#1E1F28', .5), .5) for p in r1], [(cl(p, .22)[0], .5) for p in r2], [cl(p) for p in r3]], None, wp(m) + Z * (z0 - .015), cb=(mix(cl(m)[0], '#2A2C36', .12), .5))
    pave = pv.obj()
    RC = ['#5C6070', '#6E6A62', '#525A68', '#76705E', '#5E6A5E']; w = lambda q: rubbed(dark='#1A1B22', pale='#B4AE98', foot='#33363C', H=1.0, foot_to=.4, crust='#B8607C', crust_z=(.2, .9), crust_k=.55, moss='#66743A', moss_at=.16, seed=q, z0=.0, tops=.12)
    k = Clay(n + 'n', 2, warp=.10, wf=.85, k=.17); lips = ledges(k, R, [(4.15, -.12, .74, 1.6, 1.5, 2.7), (5.7, .05, 1.25, 2.0, 1.8, 3.0), (8.0, .4, 1.6, 2.8, 2.2, 3.6)], RC, 'lump')
    for s_, L_ in ((-1, ((2.6, 1.0, .62), (-.9, .95, .46), (-4.2, 1.0, .5))), (1, ((1.7, 1.0, .55), (-2.4, .95, .5), (-5.8, 1.0, .5)))):
        for y, r, hh in L_: x = s_ * (2.85 + r); k.ball((x, y, .05), (r, r * 1.2, hh), R.choice(RC), R.uniform(-.3, .3)); k.ball((x + s_ * .9, y + .6, .3), (r, r * 1.1, hh * 1.1), R.choice(RC), 0)
    for x, y, z, w_, q in lips:
        if abs(x) < 4 and q < 2: k.thumb((x + w_ * R.uniform(-.25, .25), y + .15, z - .2), .32, .07)
    rk = k.skin(2000, .075, w(3), floor=.03, eye=EYES, lump=.04, lf=1.7); S_ = Skin([fl, pave, rk]); b = Bag(n + 'b')
    # the stand: four near stems in full, the rest roughed out behind
    for i, (x, y, h_, a, l, wd) in enumerate(((-2.35, 5.3, 1.75, .5, 2.7, .27), (1.75, 5.6, 1.9, -.2, 2.8, .29), (-.35, 6.7, 2.3, .3, 3.0, .28), (3.5, 4.9, 1.5, 2.6, 2.4, .26))): stem(b, S_.down(x, y)[0], a, h_, R, KELP[i % 3], S_, l=l, w=wd, blades=6 if i < 3 else 4)
    for i, (x, y, h_, a) in enumerate(((-3.6, 7.2, 2.4, .2), (.9, 8.2, 2.7, .1), (2.9, 7.7, 2.5, .5), (-1.9, 8.9, 2.9, .2), (4.7, 9.0, 2.8, 0), (-4.7, 9.6, 2.9, .3), (.2, 10.6, 3.2, .1))): stem(b, S_.down(x, y)[0], a, h_, R, [mix(c, '#2A3A30', .18) for c in KELP[(i + 1) % 3]], S_, l=3.1, w=.30, blades=4 if i < 3 else 3, lite=True, root=False)
    for i, (x, y, a, l) in enumerate(((-3.55, .3, 2.9, 1.9), (3.6, -.9, .2, 1.9), (-3.4, -5.2, 2.8, 1.8))): stem(b, S_.down(x, y)[0], a, .9, R, KELP[i], S_, l=l, w=.22, blades=3, face=(-.75, math.pi + .75, .35)[i], lite=True)
    low_ = lambda p, q: q.z < .95 and .15 < p.z < 1.1 and abs(p.x) < 4.2 and p.y < 6
    for p, q in pick(rk, R, 9, low_, .65): lichen(b, S_, p, q, R.uniform(.17, .33), (R.choice(['#EA8FA4', '#CE5F80', '#B48AC0', '#EE8A38', '#E9BC52']), .35), R, seg=12)
    for x, y, r in ((-1.75, 3.95, .32), (-1.35, 4.12, .23), (2.25, 3.85, .30), (3.05, .8, .27), (-2.9, -2.3, .24)): frill(b, S_.down(x, y)[0] + Z * .02, (0, -.45, 1), r, REDS[R.randrange(2)], R)
    for x, y, r in ((-2.55, 3.3, .27), (2.85, 2.3, .25), (.5, 3.95, .22), (2.8, -4.3, .24)): bloom(b, *S_.down(x, y), r, '#C4567E', '#F2A7B4', '#FBE3DC', k=10, seg=3)
    for x, y in [(R.choice((-1, 1)) * R.uniform(2.4, 2.9), R.uniform(-5.5, 3)) for _ in range(9)] + [(R.uniform(-2.5, 2.5), R.uniform(3.7, 4.0)) for _ in range(8)]: h_ = S_.down(x, y); bead(b, h_[0], h_[1] + pol(.3, R.uniform(0, 6)), R.uniform(.06, .15), (R.choice(['#8B8790', '#C9BBA2', '#6A5E58', '#B57A6A']), .45), h=R.uniform(.5, .8), seg=6, sq=R.uniform(.65, 1))
    return A(n, [fl, pave, rk, b.obj()], ao=.09)


# ---------------------------------------------------------------- the drowned street
def cobble(b, c, w, d, h, ro, col, tilt=(0, 0), n=10, crown=.22, sq=.62, g=.42):
    """a cushion of clay pressed into a floor. c: middle of the top edge; col(p) gives the colour"""
    c = Vector(c); M = Euler((tilt[0], tilt[1], ro)).to_matrix(); P = [(math.copysign(abs(math.cos(a)) ** sq, math.cos(a)) * w / 2 * b.R.uniform(.96, 1.04), math.copysign(abs(math.sin(a)) ** sq, math.sin(a)) * d / 2 * b.R.uniform(.95, 1.05)) for a in [2 * math.pi * (j + .5) / n for j in range(n)]]
    R_ = lambda k, z: [c + M @ Vector((x * k, y * k, z)) for x, y in P]; r0, r1, r2 = R_(.96, -h), R_(1.0, -h * .30), R_(.76, 0); t = c + M @ Vector((0, 0, h * crown)); b.loft([r0, r1, r2], [[(mix(col(p), '#1C2024', .7), g) for p in r0], [(mix(col(p), '#1C2024', .22), g) for p in r1], [(mix(col(p), '#E8DCC0', .12), g) for p in r2]], None, t, cb=(col(t), g))


@scene('streetfloor')
def streetfloor(n):
    """a street that went under: round setts with silt in the joints, a front door with nobody in, a lamp that leans to look"""
    R = random.Random(9); b = Bag(n + 'c'); crown = lambda x, y: .10 - .012 * min(x * x, 16) + .05 * nz((x, y, 0), .5, 2)
    drift_ = lambda x, y: sm(2.1, 4.2, abs(x) + .9 * nz((x, y, 0), .55, 4)) * .30 + sm(-5.6, -8.4, y + .8 * nz((x, y, 0), .6, 6)) * .20 + sm(2.4, 4.0, y + .7 * nz((x, y, 0), .8, 5) - .22 * abs(x)) * .13
    COB = ['#848A94', '#9A948A', '#6E7480', '#A89A86', '#7E867E', '#94867A', '#626C7A', '#A28E88']; b.add([Vector((x, y, -.30)) for x, y in ((-5, -8.8), (5, -8.8), (5, 5.0), (-5, 5.0))], [(0, 1, 2, 3)], [('#3E403E', .3)] * 4)
    hh = .92
    for r in range(15):
        y = -8.6 + (r + .5) * hh; x = -4.7 + R.uniform(-.4, .2)
        while x < 4.4:
            w = R.uniform(.88, 1.34); c = R.choice(COB); cx = x + w / 2; e = sm(1.9, 3.6, abs(cx)) + sm(-6, -8, y)
            if not all(-.16 + drift_(cx + u * w * .35, y + v * hh * .35) > crown(cx, y) + .05 for u, v in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0))) and not (abs(cx) < 1.9 and y > 3.4): cobble(b, (cx, y + R.uniform(-.04, .04), crown(cx, y)), w - .07, hh - .075, .32, R.uniform(-.05, .05), lambda p, c=c, e=e: mix(mix(c, '#6E8448', e * .70 * sm(-.2, .3, nz(p, .9, 3))), '#BC7890', .55 * sm(.10, .3, nz(p, .8, 8)) * sm(1.7, 3.0, abs(p[0]))), tilt=(R.uniform(-.05, .05), R.uniform(-.05, .05) - .025 * cx), n=9, crown=.26)
            x += w
    cob = b.obj()
    fl = terrain(n + 'f', span(-8, 1.3, -4.8, .64, 4.8, 1.3, 8), span(-8.8, .55, 5.2, 1.7, 13.7), lambda x, y: -.16 + drift_(x, y) + .05 * nz((x, y, 0), 1.3, 1) + .05 * sm(3.2, 4.4, abs(x)) * math.sin(y * 7 + 2 * nz((x, y, 0), .8, 2)), lambda p, q: (mix('#B4946C', '#E2C89C', .5 + 1.0 * nz(p, 1.0, 3)), .35), k=1.6); S0 = Skin([cob, fl])
    # the house: a wall of pressed blocks with a doorway and a window, leaning back a little
    hs = Clay(n + 'h', 4, warp=.05, wf=.9, k=.035); Y1 = 4.95; HC = ['#A89C8A', '#94908E', '#B4A48A', '#8A8078', '#BCAE96', '#9A8E7E']; z = .0
    hs.slab((0, 4.10, .12), (3.3, 1.05, .52), '#B9AE9A', (0, 0, .02), rnd=.36); hs.slab((.04, 4.80, .38), (2.7, .95, .52), '#C8BCA4', (0, 0, -.015), rnd=.36)
    door = lambda x, z: abs(x) < 1.62 and z < 3.0; win = lambda x, z: 2.35 < abs(x) < 3.75 and 1.45 < z < 2.85
    for r, hh_ in enumerate((.70, .66, .74, .68, .72, .70, .8, .8)):
        for s_ in (-1, 1):
            x = 1.62 + .20 * (r % 2) if z < 2.9 else -.05
            while x < 7.6:
                w = R.uniform(.85, 1.45); cx = s_ * (x + w / 2)
                if not win(cx, z + hh_ / 2) and not door(cx, z + hh_ / 2): hs.slab((cx, Y1 + .55 + .09 * z + R.uniform(-.04, .04), z + hh_ / 2), (w - .05, 1.0, hh_ - .045), R.choice(HC), (R.uniform(-.04, .04), 0, R.uniform(-.03, .03)), rnd=.32)
                x += w
        z += hh_
    for s_ in (-1, 1):
        for i, (z0, h_) in enumerate(((.55, .95), (1.50, .80), (2.30, .75))): hs.slab((s_ * (1.40 + .03 * (i % 2)), Y1 + .22 + .08 * z0, z0 + h_ / 2), (.52, .80, h_ - .03), ('#CBBEA4', '#BDB09A', '#C4B498')[i], (0, 0, R.uniform(-.04, .04)), rnd=.34)
        hs.slab((s_ * 3.05, Y1 + .20, 1.34), (1.75, .62, .24), '#C4B69C', (0, .02 * s_, 0), rnd=.4); hs.slab((s_ * 3.05, Y1 + .38, 2.98), (1.80, .55, .34), '#BDAE94', (0, -.02 * s_, 0), rnd=.4)
    hs.slab((0, Y1 + .40, 3.22), (3.7, .85, .50), '#CFC1A6', (.05, .015, 0), rnd=.36)
    for q in ((-1.2, 3.6, .4), (.8, 3.6, .4), (-1.4, 4.8, 1.9), (.4, 4.9, 3.2), (3.1, 5.0, .8), (-2.4, 5.0, .9)): hs.thumb(q, .28, .05)
    hs.score((-.9, 4.85, 3.25), (.2, 4.85, 3.28), .045, .03); hs.score((.3, 3.6, .3), (1.2, 3.6, .28), .045, .03)
    house = hs.skin(2550, .068, rubbed(dark='#23262A', pale='#E8DCC2', foot='#5E7A46', H=1.6, foot_to=.34, moss='#74894A', moss_at=.34, seed=5, z0=.1, tops=.10, crust='#B8708A', crust_z=(.5, 1.5), crust_k=.35), floor=lambda x, y: np.full(len(x), -.02), eye=EYES, lump=.03, lf=2.2)
    c2 = Bag(n + 's'); dk = ('#0C1013', .0); c2.add([Vector((-1.7, Y1 + .85, .3)), Vector((1.7, Y1 + .85, .3)), Vector((1.7, Y1 + .95, 3.2)), Vector((-1.7, Y1 + .95, 3.2))], [(0, 1, 2, 3)], [('#1A2A2C', 0), ('#1A2A2C', 0), dk, dk])
    for s_ in (-1, 1): c2.add([Vector((s_ * 3.05 + x, Y1 + .55, z_)) for x, z_ in ((-.85, 1.3), (.85, 1.3), (.85, 3.0), (-.85, 3.0))], [(0, 1, 2, 3)], [('#1C3236', .3), ('#1C3236', .3), dk, dk]); plank(c2, (s_ * 3.05, Y1 + .42, 1.42), (s_ * 3.05, Y1 + .48, 2.9), .10, .10, '#4F8E88', up=-Y, segs=2); plank(c2, (s_ * 3.05 - .72, Y1 + .44, 2.12), (s_ * 3.05 + .72, Y1 + .44, 2.16), .10, .10, '#4F8E88', up=-Y, segs=2)
    # what is left of the door hangs on one hinge
    dr = Clay(n + 'd', 6, warp=.02, wf=1, k=.02)
    for i, x in enumerate((-1.02, -.68, -.34)): dr.slab((x + .02 * i, Y1 + .02 + .20 * i, 1.68 - .10 * i), (.33, .13, 2.05 - .28 * i), ('#3E8A82', '#4C9C92', '#35786F')[i], (-.05, .03, .50), rnd=.4)
    dr.slab((-.72, Y1 + .02, 1.05), (.95, .13, .22), '#2F6A64', (-.05, .03, .50), rnd=.4); dr.slab((-.74, Y1 + .05, 2.15), (.90, .13, .22), '#2F6A64', (-.05, .03, .50), rnd=.4)
    door_ = dr.skin(380, .045, rubbed(dark='#16302E', pale='#A9D2C0', foot='#4A6A4A', H=1.4, foot_to=.3, z0=.5, seed=2, pale_k=.5), eye=EYES, lump=.012, lf=4)
    # a leaning lamp, still trying
    lp = Clay(n + 'l', 7, warp=.03, wf=1.2, k=.06); B0 = Vector((2.45, 3.55, .0)); ax = Vector((-.24, .16, 1)).normalized(); at = lambda t, dx=0: B0 + ax * t + X * dx
    lp.ball(B0 + Z * .10, (.42, .42, .26), '#3E5F62'); lp.ball(at(.42), (.27, .27, .20), '#4A7274'); lp.log([at(.3), at(1.6), at(3.15)], [.155, .12, .105], '#3F6467'); lp.ball(at(1.65), (.18, .18, .10), '#4A7274'); lp.log([at(2.75, -.36), at(2.79, .36)], .06, '#4A7274'); rot = (-.16, -.24, .3); lp.slab(at(3.26), (.50, .50, .12), '#3F6467', rot, rnd=.4); lp.slab(at(4.02), (.66, .66, .14), '#4A7274', rot, rnd=.4); lp.ball(at(4.20), (.30, .30, .22), '#3F6467', rot); lp.ball(at(4.44), (.09, .09, .12), '#4A7274')
    e1 = Euler(rot).to_matrix()
    for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1)): lp.log([at(3.30) + e1 @ Vector((x * .19, y * .19, 0)), at(4.0) + e1 @ Vector((x * .26, y * .26, 0))], .045, '#3F6467', k=.03)
    lamp = lp.skin(800, .042, rubbed(dark='#142426', pale='#8FC0B4', foot='#6E5A3A', H=1.2, foot_to=.3, seed=9, pale_k=.55), floor=-.05, eye=EYES, lump=.014, lf=4); gl = Bag(n + 'g'); u_, v_, n_ = e1 @ X, e1 @ Y, e1 @ Z; gl.loft([[at(z_) + (u_ * x + v_ * y) * k_ for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z_, k_ in ((3.32, .17), (3.98, .23))], [('#E8C878', .7), ('#F6E3A6', .7)])
    st = c2.obj(); S1 = Skin([cob, fl, house]); b = Bag(n + 'b')
    # roof slates that slid off, a drain, a boot scraper
    for i, (x, y, z_, ro, tx, ty) in enumerate(((-2.45, 3.35, 0, .5, .10, .05), (-2.10, 3.05, .10, 1.3, -.12, .1), (-2.85, 2.75, .05, -.3, .05, -.1), (-1.95, 3.75, .15, .1, .2, -.1), (-3.0, -.9, 0, .9, .05, .05), (2.95, .6, 0, -.2, .06, -.1), (-2.9, -4.2, 0, .4, .04, .1), (2.8, -5.4, 0, 1.1, .0, .08))): c = R.choice(['#54647A', '#66758C', '#6E6680', '#4A586C']); cobble(b, S1.down(x, y)[0] + Z * (.13 + z_), R.uniform(.74, .92), R.uniform(.98, 1.2), .13, ro, lambda p, c=c: mix(c, '#8A98A8', .3 * sm(-.1, .3, nz(p, 1.6, 4))), tilt=(tx, ty), n=10, crown=.12, sq=.38)
    for i in range(5): plank(b, (1.78 + .17 * i, -2.75, .10), (1.78 + .17 * i, -1.95, .10), .10, .12, '#7A5646', segs=1)
    for y in (-2.80, -1.90): plank(b, (1.64, y, .11), (2.60, y, .11), .13, .16, '#6A4E42', segs=1)
    S_ = Skin([cob, fl, house, lamp])
    for x, z_, m, wd, l_ in ((-3.05, 1.40, 5, 1.4, 1.0), (3.05, 1.40, 5, 1.4, .95), (.75, 3.25, 5, 1.4, .85), (-1.9, 3.7, 5, 1.4, .9)): f_ = S_.cast((x, 2, z_), (0, 1, 0)); skirt(b, f_[0] if f_ else (x, 5, z_), -Y, X, m, wd, l_, ['olive', 'bottle', 'green'], R, w=.09)
    skirt(b, at(2.76) - Y * .08, -Y, X, 4, .55, .8, ['olive', 'mustard'], R, w=.075)
    for s_, ys in ((-1, (1.6, -2.6, -5.6)), (1, (2.2, -.9, -4.0))):
        for y in ys: weedy(b, S_, R, s_ * 3.45, y, (0 if s_ < 0 else math.pi) - s_ * .35 * s_, 1.35, ['olive', 'green', 'mustard'] if y > 0 else ['bottle', 'olive'], k=3, w=.10, fan=.36, n=5, lite=True, per=1)
    for x, y, r in ((-1.55, 3.42, .27), (1.55, 3.35, .30), (-2.85, .7, .28), (2.85, -1.6, .27)): frill(b, S_.down(x, y)[0] + Z * .02, (0, -.4, 1), r, GREEN[R.randrange(3)], R)
    for x, y, r in ((-.95, 3.42, .22), (2.75, 1.9, .26), (-2.8, 1.7, .24)): bloom(b, *S_.down(x, y), r, '#A8302C', '#E0503F', '#F8B09A', k=10, seg=3)
    for p, q in cluster(house, R, 9, lambda p, q: p.z > .3 and p.z < 2.4 and q.y < .4 and abs(p.x) < 3.6, .4, .15, 4): acorn(b, p, q, R.uniform(.06, .11), seg=7)
    for p, q in pick(house, R, 5, lambda p, q: .4 < p.z < 2.6 and q.y < -.2 and 1.2 < abs(p.x) < 3.8, .9): lichen(b, S_, p, q, R.uniform(.16, .28), (R.choice(['#E8899C', '#EFA45E', '#B48AC0']), .35), R, seg=12)
    for x, y, c in ((-2.4, -3.1, '#F2E2C4'), (2.5, -3.6, '#F6D5C6')): shell_fan(b, S_.down(x, y)[0] + Z * .02, .24, c, '#C9785A', rot=R.uniform(0, 6), S=10)
    for x, y in [(R.choice((-1, 1)) * R.uniform(2.45, 2.95), R.uniform(-5.5, 3)) for _ in range(12)]: h_ = S_.down(x, y); bead(b, h_[0], h_[1] + pol(.3, R.uniform(0, 6)), R.uniform(.06, .14), (R.choice(['#C9BBA2', '#8B8790', '#B5705A', '#E9DCC4', '#5E8E7A']), .45), h=R.uniform(.5, .8), seg=6, sq=R.uniform(.65, 1))
    return A(n, [cob, fl, house, door_, st, lamp, gl.obj(), b.obj()], ao=.08)


# ---------------------------------------------------------------- over the jetty edge
@scene('quayside')
def quayside(n):
    """planks at z = 0 along the bottom of the picture, sea floor at z = -4, empty between the piles"""
    R = random.Random(10); F = -4.0
    def h(x, y): return F + .18 * nz((x, y, 0), .4, 2) + .06 * ripple(x, y, .95, 3) * sm(1.0, 3.5, math.hypot(x, y - .5)) + .5 * sm(3.4, 6.2, abs(x) + .6 * nz((x, y, 0), .5, 5)) + .9 * sm(4.4, 7.5, y + .7 * nz((x, y, 0), .5, 7))
    def paint(p, q): t = ripple(p.x, p.y, .95, 3); return mix(mix('#54706A', '#9DA98A', .2 + .55 * t + .5 * nz(p, .7, 4)), '#3E5A58', sm(2.6, 5.5, math.hypot(p.x, (p.y - .8) * .8)) * .7) if p.y < 7 else mix('#4B6660', '#0C3640', sm(7, 10.5, p.y)), .4
    fl = terrain(n + 'f', steps(-6.4, 6.4, .8) + [6.4], steps(-3.4, 6.4, .34) + [6.4, 7.3, 8.2, 9.6, 11.2, 13.7], h, paint, k=1.3); sk = Skin(fl); b = Bag(n + 'w'); rk = lambda p, q: (mix(mix('#4E6460', '#6E7A6A', .5 + nz(p, .9, 2)), '#A56A84', sm(.05, .3, nz(p, .9, 6)) * .6), .4)
    k_ = Clay(n + 'r', 11, warp=.10, wf=.8, k=.18); RC = ['#5E726C', '#6E7A6E', '#7C7A6E', '#56686A']
    for x, y, sz, ro in ((-4.3, 3.6, (2.8, 2.2, 1.3), .2), (-3.9, .9, (1.7, 1.5, .8), .7), (4.4, 4.2, (3.0, 2.4, 1.5), -.2), (4.3, 1.3, (1.9, 1.9, .9), .4), (-1.6, 6.4, (3.4, 2.0, 1.1), 0), (2.2, 6.6, (3.2, 2.0, 1.4), .1), (-5.0, -1.8, (1.9, 2.4, 1.0), 0), (4.9, -1.6, (1.9, 2.4, 1.0), 0)):
        g0 = h(x, y); k_.ball((x, y, g0 + .1), (sz[0] * .5, sz[1] * .5, sz[2] * .92), R.choice(RC), ro); k_.ball((x + sz[0] * R.choice((-.24, .24)), y - sz[1] * .16, g0), (sz[0] * .34, sz[1] * .36, sz[2] * .6), R.choice(RC), -ro); k_.thumb((x + R.uniform(-.3, .3), y - sz[1] * .3, g0 + sz[2] * .8), .34, .09)
    rs = [k_.skin(1100, .09, rubbed(dark='#22302E', pale='#B9C2A8', foot='#3E5A58', H=1.2, foot_to=.35, crust='#A56A84', crust_z=(.2, 1.0), crust_k=.5, z0=F + .3, seed=5, tops=.2), floor=F + .02, lump=.045, lf=1.6)]
    # the edge of the jetty: three boards seen from above, a beam under them
    WC = ['#93714E', '#846246', '#A07E58']
    for i, y in enumerate((-4.72, -5.28, -5.84, -6.40, -6.96, -7.52, -8.08)): x = -5.6 + (.0, 1.7, .6, 2.2, .3, 1.3, .8)[i]; xs_ = [-5.6, x + 2.0, x + 6.2, 5.6]; [plank(b, (p + .03, y, -.09 + R.uniform(-.015, .015)), (q - .03, y + R.uniform(-.03, .03), -.09), .53, .18, lambda t, c=mix(R.choice(WC), '#C9A97C', R.uniform(0, .2)): (mix(c, '#6E8A5A', .22 * (.5 + .5 * math.sin(t * 9))), .3), segs=2, wob=.012) for p, q in zip(xs_, xs_[1:])]
    b.add([Vector((x, y, -.24)) for x, y in ((-5.6, -8.34), (5.6, -8.34), (5.6, -4.5), (-5.6, -4.5))], [(0, 1, 2, 3)], [('#2A221E', .2)] * 4)      # dark under the boards
    for x in (-4.4, -1.5, 1.4, 4.3):
        for y in (-4.72, -5.28, -5.84): b.dome((x + R.uniform(-.05, .05), y, .0), Z, .05, .035, ('#4A3A33', .5), seg=5, sink=.01)
    plank(b, (-5.6, -4.62, -.36), (5.6, -4.62, -.36), .24, .34, '#6A5140', segs=2)
    def pile(x, y, top, r, lean):
        S = 9; Zs = [top, top - .06, top - .9, -1.5, -2.4, -3.3, F + .1]; cs = ['#B79B78', '#A58A68', '#8A6A4C', '#6E5C44', '#5E7042', '#40583E', '#2E4038']; f = lambda z: Vector((x + lean[0] * (top - z), y + lean[1] * (top - z), z)); b.loft([[f(z) + pol(r * k * (1.07 if j % 2 else .95), 2 * math.pi * j / S) for j in range(S)] for z, k in zip(Zs[::-1], (1.22, 1.12, 1.08, 1.02, .98, 1, .92))], [(c, .5 if i > 2 else .25) for i, c in enumerate(cs)][::-1]); t = f(top); b.loft([[t + pol(r * .92 * (1.07 if j % 2 else .95), 2 * math.pi * j / S) for j in range(S)]], [('#CDB592', .15)], None, t + Z * .05, cb=('#9A7E5E', .2))
        for i in range(11): a = R.uniform(-2.9, -.2); z = -.7 - .11 * i; b.barnacle(f(z) + pol(r * 1.06, a), pol(1, a, .25), R.uniform(.08, .14), seg=5)
        for i in range(7): a = -2.8 + i * .42; z = R.uniform(-1.2, -1.9); d = pol(1, a); p0 = f(z) + d * r * 1.05; L_ = R.uniform(.9, 1.5); frond(b, [p0 - d * .06, p0 + d * .22 - Z * L_ * .35, p0 + d * .30 + pol(.12, a + 1.5) - Z * L_ * .7, p0 + d * .20 - Z * L_], [.10, .14, .14, .11], grad(OLIVE[i % 3], .55), up=d, per=1, lite=True, start=.9)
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
    for i in range(5): c = A0 + d * (.45 + .09 * i) + wd * (i % 2) - Y * .1; frond(b, [c, c + Vector((.08, -.14, -.4)), c + Vector((-.05, -.10, -.85))], [.09, .12, .10], grad(GREEN[i % 3], .5), up=-Y, per=1, lite=True, start=.9)
    S_ = Skin(rs + [fl])
    for p, q in pick(rs[0], R, 8, lambda p, q: q.z < .92 and q.y < .15 and p.z > F + .4 and abs(p.x) < 5, .7): lichen(b, S_, p, q, R.uniform(.24, .42), (R.choice(['#C9728A', '#E08A4A', '#A77DB8']), .35), R, seg=11)
    for x, y in ((-4.0, 3.9), (3.8, 4.4), (-1.2, 6.5), (2.0, 6.8), (-3.6, 1.2), (3.9, 1.6)): weedy(b, S_, R, x, y, -1.57 + R.uniform(-.2, .2), 1.7, ['olive', 'bottle', 'mustard'], k=5, w=.13, fan=.2, spread=1.0, n=5, lite=True, per=1)
    pebbles(b, S_, R, [(R.choice((-1, 1)) * R.uniform(2.0, 3.6), R.uniform(-1, 5)) for _ in range(14)], ['#9AA496', '#6E7A78', '#B98A7A', '#C9C6AE'])
    return A(n, [fl] + rs + [b.obj()], ao=.07)


if __name__ == '__main__': shore.REG = REG; build('sets', 'xsets')
