"""The street the sea took, twelve years on: a diver's helmet, what people left behind, and what moved in.  Pack `deep`.
tools/blender.sh art/deep.py                        builds everything into public/models/deep.glb
tools/blender.sh art/deep.py deepPiano shoalA       builds just those into the scratch pack public/models/xdeep.glb

Game units, facing -Y, as in shore.py. A thing is built standing straight, then leaned and sunk (`lay`), weathered by hand
(`aged`: silt on what looks up, green at the foot, pink where coralline took), cut off at the sea bed (`done`), and only then
does the sea grow on it: `silt`, `crust`, `colony` and `hang` find the finished surface with rays and press themselves on.

  brassHelm        hang it on the keeper's `head` with no transform, hide `hat` and `hair`. The air hose joins at HOSE
  deepPost.crab    who lives in the letterbox: leave it, duck it (-Y is out), or hide it
  deepTrunk        .lid opens about its back edge (up to 100 degrees), .rope goes up 6 from the ring, .silt is what stays behind when the chest leaves
  lampWeed.glow    the bladders. shoalA, shoalB, shoalC: .tail turns about z where it joins the body
"""
import shore, year
from shore import *
from year import on, lift, disc, rect, soft, press, cloth

REG = {}
def prop(*names):
    def deco(fn):
        for n in names: REG[n] = fn
        return fn
    return deco


CREAM, RUST, BRICK, TEAL, NAVY, MOSS, MUSTARD, PLUM, SAGE, SLATE, INK = '#EBDCC0', '#B4532F', '#C65D3C', '#3E7E78', '#2F4858', '#7E8F4A', '#E3B34A', '#84486A', '#93A886', '#5E7284', '#2F2924'
SILT, SILTD, CORAL, CORALP, IRON, IRONP = '#D3C19A', '#A08F6E', '#D97C8C', '#F6CFC6', '#35525A', '#5E8480'
BRASS, COPPER, STONE = ('#E6AE44', .7), ('#D27A44', .6), ['#A09687', '#8C8A8C', '#B1A48F', '#968C84']
TAU = 2 * math.pi


# ================================================================ bench
def lt(c, k=.3): c = cg(c); return mix(c[0], '#FFF4DC', k), c[1]
def dk(c, k=.3): c = cg(c); return mix(c[0], '#1E1A22', k), c[1]
def tri(b): return b.tris()


def bx(b, c, size, col, rot=0, bev=.03, nx=1, ny=1, tx=1.0, ty=1.0, under=False, jit=.006, at=None):
    """a pressed block about its centre c: flat faces, a soft top edge, corners a little rubbed. 18 triangles when nx = ny = 1.
    col: a spec or fn(point). at: bend it over something, fn(x, y, z) with z up from the back face"""
    R = b.R; w, d, h = (s * .5 for s in size); e = min(bev, w * .7, d * .7, h * (.9 if under else 1.2)); M = Euler(rot if not isinstance(rot, (int, float)) else (0, 0, rot)).to_matrix(); c = Vector(c)
    path = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)]; f = col if callable(col) else (lambda p: cg(col))
    def pt(i, j, z, q):
        x, y = (-1 + 2 * i / nx) * (w - q), (-1 + 2 * j / ny) * (d - q); k = z / (2 * h) + .5
        if i in (0, nx) and j in (0, ny): x *= 1 - e * .30 / w; y *= 1 - e * .30 / d
        v = Vector((x * (1 + (tx - 1) * k), y * (1 + (ty - 1) * k), z)) + Vector((R.uniform(-jit, jit), R.uniform(-jit, jit), R.uniform(-jit, jit))); return at(v.x, v.y, v.z + h) if at else c + M @ v
    V = [[pt(i, j, h, e) for j in range(ny + 1)] for i in range(nx + 1)]; T = [q for r in V for q in r]; idx = lambda i, j: i * (ny + 1) + j; F = [(idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)) for i in range(nx) for j in range(ny)]
    prev = [idx(i, j) for i, j in path]; m = len(path)
    for z, q in ((h - e, 0), (-h + e, 0), (-h, e)) if under else ((h - e, 0), (-h, 0)):
        k = len(T); T += [pt(i, j, z, q) for i, j in path]; F += [(prev[(s + 1) % m], prev[s], k + s, k + (s + 1) % m) for s in range(m)]; prev = list(range(k, k + m))
    if under: F.append(tuple(prev[::-1]))
    b.add(T, F, [f(p) for p in T])


def inset(P, d):
    """draw an outline in by d, corner by corner. P runs counterclockwise"""
    out = []; n = len(P)
    for i in range(n):
        a, p, q = Vector((*P[i - 1], 0)), Vector((*P[i], 0)), Vector((*P[(i + 1) % n], 0)); u, v = (p - a).normalized(), (q - p).normalized(); m = Vector((-u.y - v.y, u.x + v.x, 0)); m = m.normalized() if m.length > 1e-6 else Vector((-u.y, u.x, 0)); k = d / max(.45, m.dot(Vector((-u.y, u.x, 0)))); out.append((p.x + m.x * k, p.y + m.y * k))
    return out


def plate(b, at, P, th, col, edge=None, bev=.025, back=False, w0=0.0):
    """any outline cut from a thick sheet: face, soft edge, side. at(u, v, w) as from `on`; col a spec or fn(u, v)"""
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])) < 0: P = P[::-1]
    f = col if callable(col) else (lambda u, v: cg(col)); n = len(P); I = inset(P, bev); E = [cg(edge)] * n if edge else [f(*p) for p in P]; V = [at(*p, w0) for p in P] + [at(*p, w0 + th - bev * .8) for p in P] + [at(*p, w0 + th) for p in I]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)] + [tuple(range(2 * n, 3 * n))] + ([tuple(range(n))[::-1]] if back else [])
    b.add(V, F, [(mix(c[0], '#1E1A22', .25), c[1]) for c in E] + E + [f(*p) for p in I])


def turn(b, prof, cols, S=16, c=(0, 0, 0), sq=(1, 1), bot=None, top=None, mod=None, a0=0.0, p=None, axis=None):
    """a turned form. prof [(r, z)] from the bottom up; p rounds the plan off toward a box (2 = round, 4 = nearly square); mod(a, i, r, z) -> (r, z); axis turns it over"""
    c = Vector(c); u, v, n = frame(axis) if axis else (X, Y, Z); R_, Q = [], []
    for i, (r, z) in enumerate(prof):
        row = []
        for j in range(S):
            a = a0 + TAU * j / S; q, h = mod(a, i, r, z) if mod else (r, z); x, y = math.cos(a), math.sin(a)
            if p: k = (abs(x) ** p + abs(y) ** p) ** (-1 / p); x *= k; y *= k
            row.append(c + u * x * q * sq[0] + v * y * q * sq[1] + n * h)
        R_.append(row); k = cols[i] if isinstance(cols, list) else cols; Q.append([k(q) for q in row] if callable(k) else cg(k))
    b.loft(R_, Q, None if bot is None else c + n * bot, None if top is None else c + n * top)


def lay(b, i0=0, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """lean, sink or shrink everything made since i0"""
    M = Euler(rot).to_matrix(); loc = Vector(loc)
    for i in range(i0, len(b.V)): b.V[i] = loc + M @ (b.V[i] * s)
    return b


def crook(b, amp=.02, f=1.3, i0=0, s=0):
    """nothing down here is straight any more"""
    for i in range(i0, len(b.V)): v = b.V[i]; b.V[i] = v + Vector((nz(v, f, s), nz(v, f, s + 3), nz(v, f, s + 6))) * amp * 2
    return b


def normals(V, F):
    """each corner looks where its big faces look: flats stay flat, edges stay soft"""
    N = [Vector() for _ in V]
    for f in F:
        p = [V[i] for i in f]; a = Vector()
        for i in range(1, len(p) - 1): a += (p[i] - p[0]).cross(p[i + 1] - p[0])
        for i in f: N[i] += a
    return [n.normalized() if n.length > 1e-12 else Vector((0, 0, 1)) for n in N]


def aged(b, i0=0, silt=.45, foot=.5, green='#5F7D58', pink=.0, s=0, z1=.9):
    """twelve years: silt on what looks up, green and dark toward the foot, a breath of pink. Its own color stays"""
    N = normals(b.V, b.F)
    for i in range(i0, len(b.V)):
        p, n = b.V[i], N[i]; c, g = cg(b.C[i])
        if g > .82: continue
        k = 1 - sm(.0, z1, p.z + .35 * nz(p, 1.1, s)); c = mix(c, green, foot * k); c = mix(c, '#24343A', foot * .45 * (1 - sm(0, .35, p.z)))
        if pink: c = mix(c, CORAL, pink * sm(.10, .30, nz(p, 1.5, s + 4)))
        t = silt * sm(.55, .95, n.z) * (.55 + .8 * nz(p, 2.2, s + 2) + .3); c = mix(c, SILT, t); b.C[i] = (c, g * (1 - .6 * max(0, min(1, t))))
    return b


def cut(b, z=-.015):
    """the sea bed is closed: drop what is under it"""
    V, C, F, m, new = [], [], [], {}, {}
    def keep(i):
        if i not in m: m[i] = len(V); V.append(b.V[i]); C.append(cg(b.C[i]))
        return m[i]
    def between(i, j):
        k = (min(i, j), max(i, j))
        if k not in new: i, j = k; t = (z - b.V[i].z) / (b.V[j].z - b.V[i].z); new[k] = len(V); V.append(b.V[i].lerp(b.V[j], t)); a, c = cg(b.C[i]), cg(b.C[j]); C.append((mix(a[0], c[0], t), a[1] + (c[1] - a[1]) * t))
        return new[k]
    for f in b.F:
        q = []
        for i, j in zip(f, f[1:] + f[:1]):
            a, c = b.V[i].z >= z, b.V[j].z >= z
            if a: q.append(keep(i))
            if a != c: q.append(between(i, j))
        if len(q) > 2: F.append(tuple(q))
    b.V, b.C, b.F = V, C, F; return b


def done(b, z=-.015):
    """settle a bag into a finished piece"""
    if z is not None: cut(b, z)
    return mesh(b.n, b.V, b.F, [cg(c) for c in b.C], b.mat, normals=[tuple(n) for n in normals(b.V, b.F)])


def pack(n, objs, parts=None, ao=.045):
    """body pieces, and other parts as name -> (pivot in game units, pieces)"""
    P = {'body': (None, objs)}; P.update({k: (tuple(Vector(p) * U), o) for k, (p, o) in (parts or {}).items()}); return A(n, P, ao=ao)


# ---------------------------------------------------------------- what the sea does
def silt(b, hx, hy, h, R, wide=.26, S=20, at=(0, 0), rot=0.0, drift=1.0, p=3.0, k=1.0, col=(SILT, SILTD), fill=False, well=False):
    """what the current has swept against the foot of a thing: hx, hy half its footprint, drift the side where it lies deepest. fill: a floor of it, for things you can see under. well: a clean hole, for things that will be lifted out"""
    f = [R.uniform(0, 6.28) for _ in range(3)]; rings, cols = [], []
    for q, z in ((1.0, -.02), (.66, .26), (.26, .74), (-.12, 1.0), (-.14, -.02) if well else (-.55, .80 if fill else 1.02)):
        row = []
        for j in range(S):
            a = TAU * j / S; c, s_ = math.cos(a), math.sin(a); r = ((abs(c) / hx) ** p + (abs(s_) / hy) ** p) ** (-1 / p); w = wide * (1 + .24 * math.sin(2 * a + f[0]) + .18 * math.sin(3 * a + f[1]) + .10 * math.sin(5 * a + f[2])) * (1 + .35 * math.cos(a - drift)); t = max(.02, r + w * q) if q > 0 else max(.02, r * (1 + q * .55))
            up = h * (.62 + .38 * math.cos(a - drift)) * (1 + .16 * math.sin(3 * a + f[2])) * k; row.append(Vector((at[0] + t * math.cos(a + rot), at[1] + t * math.sin(a + rot), z * up if z > 0 else z)))
        rings.append(row); cols.append([(mix(col[0], col[1], (.62, .30, .08, .12, .2)[len(rings) - 1] + .22 * nz(v, 2.6, 3)), .08) for v in row])
    b.loft(rings, cols, None, sum(rings[-1], Vector()) / S - Z * h * .12 if fill else None)


def dust(b, sk, p, r, R, d=(0, 0, -1), h=.05, seg=9, sq=(1, .7), spin=None):
    """a little silt lying on something flat"""
    t = sk.cast(p, d)
    if t: b.pad(sk, t[0], t[1], r, (SILT, .06), h=h, seg=seg, edge=(mix(SILT, SILTD, .45), .06), sq=sq, spin=spin, wob=.26, top=(mix(SILT, '#FFFFFF', .12), .06))


def crust(b, sk, p, d, r, R, col=CORAL, pale=CORALP, seg=11, h=.026, sq=(1, 1), k=2):
    """coralline: rosettes of pink crust with pale growing edges, run together, wherever the line from p along d lands"""
    t = sk.cast(p, d)
    if not t: return
    u, v, n = frame(t[1]); a = R.uniform(0, 6.28)
    for i in range(k):
        q = t[0] + (u * math.cos(a) * sq[0] + v * math.sin(a) * sq[1]) * r * (.0, 1.05, .95)[i]; a += R.uniform(1.6, 2.6) * (i > 0); w = sk.cast(q + n * .2, -n, .5)
        if not w or w[1].dot(n) < .5 or w[0].z < .05: continue
        c = mix(col, R.choice((pale, '#C4627E')), R.uniform(0, .22)); b.pad(sk, w[0], w[1], r * (.80, .52, .40)[i], (c, .22), h=h * (1, .8, .7)[i], seg=seg - 2 * i, edge=(mix(pale, c, .15), .22), wob=.20, sq=sq, top=(mix(c, '#8E3A5A', .18), .22))


def colony(b, sk, p, d, r, k, R, big=.085, col='#F3EBD8'):
    """barnacles in company: one big one first, small ones squeezed in round it"""
    t = sk.cast(p, d); put_ = []
    if not t: return
    u, v, n = frame(t[1])
    for i in range(k * 9):
        if len(put_) >= k: break
        s = big * (1 if i == 0 else R.choice((.82, .62, .5, .42))); a = R.uniform(0, 6.28); q = t[0] + (u * math.cos(a) + v * math.sin(a)) * r * (0 if i == 0 else math.sqrt(R.random())); w = sk.cast(q + n * .25, -n, .6)
        if not w or w[1].dot(n) < .35 or w[0].z < .02 or any((w[0] - o).length < (s + e) * .92 for o, e in put_): continue
        put_.append((w[0], s)); acorn(b, w[0], w[1], s, mix(col, '#E7C9B0', R.uniform(0, .5)), seg=6) if s > big * .7 else b.barnacle(w[0], w[1], s * 1.1, mix(col, '#E7C9B0', R.uniform(0, .5)), seg=5)


KELP = {'gold': ('#5E4716', '#A87E26', '#E2B84C'), 'olive': ('#3F4A1C', '#7F8630', '#C6BC50'), 'green': ('#1F5A34', '#4F9A3E', '#B4DC66'), 'wine': ('#4A1226', '#9A2A44', '#E0708A'), 'teal': ('#1C5450', '#3E9484', '#9ED8BC')}
def blade(b, pts, w, kind, up=(0, -1, 0), per=2, flat=.17, ruff=0.0, rf=4.0, g=.5, t0=0.0, tip=1.0, wave=None):
    """a leaf of weed with two good sides: pale edges, a rib down the middle. w: half width, one per point. 8 triangles a step"""
    cs = KELP[kind] if isinstance(kind, str) else kind; pts = [Vector(p) for p in pts]; n = len(pts); w = [w] * n if isinstance(w, (int, float)) else list(w); P, W = [], []
    for i in range(n - 1):
        q = [pts[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]; ww = [w[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]
        for j in range(per): P.append(K._cr(*q, j / per)); W.append(max(.008, K._cr(*ww, j / per)))
    P.append(pts[-1]); W.append(max(.008, w[-1])); m = len(P); T = (P[1] - P[0]).normalized(); up = Vector(up); up = up if abs(up.normalized().dot(T)) < .95 else Vector((.3, -.3, 1)); A_ = (up - T * up.dot(T)).normalized(); rings, cols = [], []; ph = b.R.uniform(0, 6.28); col = grad(list(cs), g)
    for i, p in enumerate(P):
        T2 = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); A_ = (T.rotation_difference(T2) @ A_).normalized(); T = T2; B_ = T.cross(A_); r = W[i]; h = max(.014, r * flat); e1, e2 = ruff * math.sin(i * rf / per + ph), ruff * math.sin(i * rf / per + ph + 2.0); c = col(t0 + (1 - t0) * i / (m - 1))[0]
        rings.append([p + B_ * r + A_ * e1, p - A_ * h, p - B_ * r + A_ * e2, p + A_ * h]); cols.append([(mix(c, '#F6EBA8', .26), g), (mix(c, '#141C14', .28), g), (mix(c, '#F6EBA8', .26), g), (mix(c, '#141C14', .10), g)])
    b.loft(rings, cols, None, P[-1] + T * W[-1] * tip * 1.3, cb=(mix(col(1)[0], '#F6EBA8', .2), g)); return P


def hang(b, sk, p, d, l, w, kind, R, side=0.0, k=1, gap=.13, out=.05):
    """weed hanging from where the line p, d lands: k blades side by side"""
    t = sk.cast(p, d)
    if not t: return
    n = Vector((t[1].x, t[1].y, 0)); n = n.normalized() if n.length > .3 else Vector((0, -1, 0)); s = Z.cross(n)
    for i in range(k):
        q = t[0] + s * gap * (i - (k - 1) / 2); m = l * R.uniform(.62, 1.05) if i else l; j = side + (.10 + .10 * R.random()) * l; e = R.choice((-1, 1)) * .07; o = out + .035 * (i % 2)
        blade(b, [q - n * .02 - Z * .01, q + n * (o + .05) - Z * m * .20 + s * (j * .1 - e * .5), q + n * (o + .07) - Z * m * .60 + s * (j * .55 + e), q + n * (o + .03) - Z * m + s * j * 1.3], [w * .5, w, w * 1.12, w * .40], kind if isinstance(kind, str) else kind[i % len(kind)], up=n, per=1, t0=.12)


def shoots(b, p, n, h, w, kinds, R, spread=.5, lean=(0, 0), per=1):
    """a few blades standing up from one place"""
    p = Vector(p); a0 = R.uniform(0, 6.28)
    for i in range(n):
        a = a0 + TAU * i / n + R.uniform(-.3, .3); s = spread * R.uniform(.6, 1.2); l = h * (1 if i == 0 else R.uniform(.62, .95)); d = pol(s, a) + Vector((*lean, 0)); blade(b, [p + pol(w * .5, a), p + d * l * .30 + Z * l * .42, p + d * l * .80 + Z * l * .80, p + d * l * 1.25 + Z * l * .96], [w * .55, w, w * .95, w * .45], kinds[i % len(kinds)], up=Vector((math.cos(a), math.sin(a), .2)), per=per)


def fingers(b, p, s, R, k=5):
    """a handful of dead man's fingers"""
    p = Vector(p)
    for i in range(k): a = i * 2.4 + .6; d = pol(.12 * math.sqrt(i), a); h = (.40, .30, .33, .22, .18, .2)[i] * s; r = (.075, .066, .070, .058, .054, .05)[i] * s; q = p + d * s; b.tube([q - Z * .02, q + d * s * .35 + Z * h * .55, q + d * s * .6 + Z * h], [r * .85, r * .95, r * .95], grad(['#D8657F', '#F3A9B4', '#FFF3DC'], .2), seg=6, per=1, caps=(0, 1), tip=.7)


def pipes(b, p, s, R, k=4, cs=('#B97A1E', '#F0B83E', '#FFE096')):
    """a few sponge tubes with their mouths open"""
    p = Vector(p)
    for i in range(k):
        a = i * 2.4 + .4; d = pol(.15 * math.sqrt(i), a); h = (.44, .32, .25, .19)[i] * s; r = (.082, .075, .070, .060)[i] * s; rg = lambda t, q: [p + d * s * (1 + .6 * t) + Z * (h * t - .02) + pol(r * q, TAU * j / 7) for j in range(7)]
        b.loft([rg(0, .85), rg(.8, 1.0), rg(1.0, .92), rg(.94, .55)], [(cs[0], .1), (cs[1], .1), (cs[2], .1), ('#3A2212', .1)], None, p + d * s * 1.5 + Z * h * .6, cb=('#2A180E', .1))


def anem(b, p, n, r, R, body='#B4456E', arms=('#F7E2DC', '#E98AA4'), k=10, rows=2, h=1.1, l=1.0):
    """an anemone: a fat stalk and a crown of blunt fingers"""
    p = Vector(p); u, v, n = frame(n, R.uniform(0, 6)); S = 8; ring_ = lambda q, z: [p + (u * math.cos(TAU * j / S) + v * math.sin(TAU * j / S)) * r * q + n * r * h * z for j in range(S)]
    b.loft([ring_(1.12, -.05), ring_(.82, .40), ring_(1.0, .92), ring_(.55, 1.0)], [(mix(body, '#2A1014', .3), .5), (body, .5), (mix(body, '#FFFFFF', .15), .5), (mix(body, '#F6C08A', .5), .5)], None, p + n * r * h * .9, cb=(mix(body, '#3A1418', .4), .5))
    for q in range(rows):
        m = k if q == 0 else max(4, k - 4)
        for i in range(m):
            a = TAU * (i + .5 * q) / m + R.uniform(-.1, .1); o = u * math.cos(a) + v * math.sin(a); f = R.uniform(.88, 1.1) * l; e = (1.0, .55)[q]; c0 = p + n * r * h * .95 + o * r * (.80, .40)[q]
            b.tube([c0, c0 + o * r * .62 * e * f + n * r * .62 * f, c0 + o * r * (1.05 * e) * f + n * r * (1.0 + .35 * q) * f], [r * .20, r * .22, r * .15], lambda t: (mix(arms[0], arms[1], .5 + .5 * math.cos(t * 6.3)), .5), seg=4, per=1, caps=(0, 1), tip=.8)


def star(b, P, r, col, R, seg=6, dots=True, tip='#F9B27A', up=(0, -1, 0)):
    """a starfish. P: (centre, [five arm paths]), each arm a list of points from the middle out"""
    c, arms = P; dn = Vector(up).normalized()
    for a in arms:
        q = b.tube([c] + a, [r * .95] + [r * (1 - .52 * (i + 1) / len(a)) for i in range(len(a))], lambda t: (mix(col, tip, .15 + .55 * t), .25), seg=seg, per=1, flat=.72, up=up, caps=(0, 1), tip=.9)
        if dots:
            for f, i in ((.5, 1), (0, 2)):
                if i < len(q): p = q[i].lerp(q[i - 1], f); b.dome(p + dn * r * (.60 - .12 * i), up, r * .20, r * .13, ('#FFE9C8', .2), seg=4, sink=.01)
    b.dome(c + dn * r * .35, up, r * .95, r * .55, (mix(col, tip, .1), .25), seg=7, wob=.04)


# ================================================================ things that grow
@prop('weedTall')
def weed_tall(n):
    """kelp in a slow current: three stems out of one fist of roots, every blade streaming up and over to one side"""
    b = Bag(n); R = random.Random(3)
    for i in range(5): a = TAU * i / 5 + R.uniform(-.2, .2); b.tube([pol(.05, a, .30), pol(.20, a, .16), pol(.42, a + .2, .0)], [.060, .055, .032], grad(['#8A5C2C', '#5E3E22'], .3), seg=3, per=1, caps=(0, 0))
    for k, (x, y, h, ph, q, m) in enumerate(((0, .04, 4.45, .2, 1.0, 5), (.12, -.08, 3.25, 1.9, .94, 4), (-.14, -.02, 2.15, 3.4, .84, 2))):
        at = lambda t, x=x, y=y, h=h, ph=ph, k=k: Vector((x + (.50, .62, -.50)[k] * t * t + .17 * math.sin(t * 5.2 + ph) * sm(0, .3, t), y + .16 * math.sin(t * 4 + ph * 2) * t, .12 + (h - .12) * t)); N = 4
        b.tube([at(i / N) for i in range(N + 1)], [.080, .064, .054, .044, .032], grad(['#7A4E20', '#8E7028', '#B4983A'], .4), seg=3, per=1, caps=(0, 0))
        for i in range(m):          # broad blades, left and right in turn, some from their own float
            t = .22 + .64 * i / max(1, m - 1); p = at(t); s = 1 if (i + k) % 2 else -1; l = q * (1.42 - .30 * t) * R.uniform(.94, 1.06); f = R.uniform(-.25, .12); w = .245 * q * R.uniform(.94, 1.08)
            if i % 2 == 0 and k < 2: b.dome(p + Vector((s * .06, 0, .04)), (s, -.2, .7), .080, .16, ('#D9B444', .65), seg=5, top=('#F6E294', .7), sink=.03)
            X_ = (.32, .58, .76, .90) if s > 0 else (-.20, -.33, -.33, -.22)       # upstream blades lie closer in
            blade(b, [p, p + Vector((X_[0], f * .5, .22)) * l, p + Vector((X_[1], f, .55)) * l, p + Vector((X_[2], f * 1.2, .87)) * l, p + Vector((X_[3], f * 1.3, 1.10)) * l], [w * .30, w * .88, w * 1.05, w * .70, w * .16], 'gold' if (i + k) % 3 else 'olive', up=Vector((-s * .25, -1, .30)), per=1, ruff=.020, rf=1.9, t0=.15)
        p = at(1); l = q * .95; blade(b, [p - Z * .06, p + Vector((.06, -.02, .26)) * l, p + Vector((.20, -.05, .52)) * l, p + Vector((.44, -.06, .66)) * l], [.05, .20 * q, .17 * q, .04], 'gold', up=(-.2, -1, .2), per=1, t0=.35)
    return pack(n, [done(b)], ao=.08)


@prop('weedRibbon')
def weed_ribbon(n):
    """ribbon weed, combed over to one side by the current"""
    b = Bag(n); R = random.Random(5); N = 11; H = (1.72, 2.02, 1.30, 1.62, 1.10, 1.86, 1.42, .92, 1.55, 1.22, .80)
    for i in range(N):
        a = TAU * i * .382 + .4; r = .32 * math.sqrt((i + .5) / N); p = pol(r, a); h = H[i]; w = R.uniform(.078, .100) * (.8 + .12 * h); o = Vector((.62 + .5 * p.x + R.uniform(-.15, .15), .9 * p.y, 0)) * h * .62; s = R.uniform(-.05, .05) - .10 * h
        blade(b, [p + o * t ** 2.7 + X * s * math.sin(t * 3.14) + Z * h * (t - .10 * t ** 5) / .9 for t in (0, .28, .52, .72, .88, 1.0)], [w * .75, w, w * 1.1, w * 1.05, w * .85, w * .35], ('green', 'green', 'teal')[i % 3], up=Vector((R.uniform(-.5, .5), -1, .25)), per=1, flat=.22, t0=.05, tip=1.6)
    for i in range(3): bead(b, pol(.22, i * 2.1 + .5, .01), Z, .10, (SILT, .1), h=.5, seg=6)
    return pack(n, [done(b)], ao=.06)


@prop('seaFan')
def sea_fan(n):
    """a plum fan, flat across the current like a hand held up"""
    b = Bag(n); R = random.Random(8); cs = grad(['#5A2450', '#8E3E78', '#CC6FA6', '#F2B4D0'], .25); T_ = []
    def grow(p, a, l, r, k, t):
        q = p + Vector((math.sin(a) * l, 0, math.cos(a) * l)); bow = Vector((0, -.18 * q.x * q.x, 0)); q = Vector((q.x, -.22 * q.x * q.x - .04 * math.sin(q.z * 4), q.z)); t2 = t + .17; T_.append((p, q, r, k)); b.tube([p, q], [r, r * .80], lambda u: cs(min(.99, t + (t2 - t) * u)), seg=4 if k > 4 else 3, per=1, caps=(0, 1 if k == 0 else 0), tip=1.4)
        if k == 0: return
        m = 3 if k == 5 else 1 if k == 1 and R.random() < .32 else 2
        for i in range(m): s = (i - (m - 1) / 2) * (2 / max(1, m - 1)); grow(q, a * .92 + s * (.62 if m == 3 else .36) + R.uniform(-.07, .07), l * R.uniform(.74, .90), r * .78, k - 1, t2)
    grow(Vector((0, 0, .02)), .03, .34, .085, 5, 0.0); bead(b, (0, 0, 0), Z, .17, ('#5A2450', .3), top=('#7A3468', .3), h=.45, seg=8); return pack(n, [done(b)], ao=.05)


@prop('spongeTubes')
def sponge_tubes(n):
    """mustard organ pipes, each with its mouth open"""
    b = Bag(n); R = random.Random(4); C1, C2 = '#E8AE36', '#B97A1E'
    for i, (x, y, h, r) in enumerate(((.02, .10, 1.15, .155), (-.27, .04, .82, .140), (.28, .02, .90, .145), (-.10, -.20, .56, .130), (.17, -.22, .42, .115), (-.40, -.16, .36, .105))):
        S = 8; o = Vector((x * .55, y * .5, 0)); d = Vector((x * .55, y * .4 - .05, h)); at = lambda t: Vector((x, y, 0)) + Vector((d.x * t * t, d.y * t * t, d.z * t)); f = R.uniform(0, 6.28)
        rg = lambda t, k, z=0: [at(t) + Z * z + pol(r * k * (1 + .06 * math.sin(3 * TAU * j / S + f)), TAU * j / S) for j in range(S)]
        b.loft([rg(0, .92), rg(.45, .86), rg(.86, 1.10), rg(1.0, .98, .01), rg(.97, .62, .0), rg(.62, .42)], [(mix(C2, '#5A3A1C', .35), .1), (C2, .1), (C1, .1), ('#FFDC84', .1), (C2, .1), ('#3A2212', .1)], None, at(.6), cb=('#2A180E', .1))
    return pack(n, [done(b)], ao=.05)


@prop('coralKnob')
def coral_knob(n):
    """dead man's fingers, which look more like a baby's"""
    b = Bag(n); R = random.Random(6)
    for i, (x, y, h, r) in enumerate(((0, .06, .98, .125), (-.23, .02, .74, .115), (.24, .0, .82, .120), (-.10, -.18, .54, .108), (.13, -.20, .42, .100), (.39, -.08, .44, .092), (-.40, -.07, .40, .092))):
        c = ('#FFF3DC', '#F3A9B4', '#E98698') if i % 3 != 1 else ('#FFD9D6', '#F0929F', '#D8657F'); g = lambda t, c=c: (mix(mix(c[2], c[1], sm(0, .4, t)), c[0], sm(.35, .95, t)), .2); d = Vector((x * .55, y * .35, 1)); p = Vector((x, y, 0))
        b.tube([p, p + d * h * .45 + pol(.02, i), p + d * h * .82, p + d * h], [r * .85, r * .88, r * 1.10, r * .82], g, seg=7, per=1, caps=(0, 1), tip=.55)
        if i < 4:                   # a thumb
            s = 1 if x >= 0 else -1; q = p + d * h * .42; b.tube([q, q + Vector((s * r * 1.35, -.05, r * .65)), q + Vector((s * r * 1.5, -.06, r * 1.55))], [r * .62, r * .62, r * .50], lambda t, g=g: g(.45 + .5 * t), seg=6, per=1, caps=(0, 1), tip=.6)
    return pack(n, [done(b)], ao=.05)


@prop('lampWeed')
def lamp_weed(n):
    """a weed that has taken the street lamps' place: bent stems, and a round bladder on each"""
    b = Bag(n); g = Bag(n + 'g', glow('#D8F7A0', 1.6)); NOAO.add('~' + n + 'g'); R = random.Random(7)
    for i, (a, h, o, r) in enumerate(((-1.15, 1.14, .17, .125), (-2.75, .92, .30, .115), (-.35, .86, .32, .115), (-2.05, .56, .34, .100), (-.95, .46, .40, .095), (.75, .66, .34, .100))):
        d = pol(1, a); p = d * .05; q = p + d * o + Z * (h - .10); P = [p, p + d * o * .18 + Z * h * .55, p + d * o * .52 + Z * h * .98, q + Z * .02 + d * .05]; b.tube(P, [.042, .034, .028, .030], grad(['#2C6A48', '#58A05A', '#B9DC78'], .45), seg=4, per=1, caps=(0, 0))
        c = P[-1] - Z * r * .92 + d * .02; S = 7; rows = [(.50, .86), (.92, .36), (1.0, -.10), (.70, -.72)]; g.loft([[c + pol(r * k, TAU * j / S, r * z) for j in range(S)] for k, z in rows[::-1]], [('#A8E88C', 0), ('#E6F9A8', 0), ('#FFFDD8', 0), ('#C6F096', 0)], c - Z * r, None, ca=('#8ED88A', 0))
        b.loft([[c + pol(r * k, TAU * j / 6, r * z) for j in range(6)] for k, z in ((.66, .72), (.40, 1.06))], [('#3E8A50', .4), ('#6FB45E', .4)], None, c + Z * r * 1.22, cb=('#8CC868', .4))
    for i in range(6): a = TAU * i / 6 + .2; l = R.uniform(.34, .46); blade(b, [pol(.03, a, .02), pol(l * .5, a, l * .50), pol(l * 1.0, a, l * .34)], [.045, .085, .035], 'green', up=pol(.5, a, 1), per=1, t0=.1)
    return pack(n, [done(b)], {'glow': ((0, 0, 0), [done(g)])}, ao=.05)


@prop('siltHeap')
def silt_heap(n):
    """a soft heap, combed by the tide, with somebody's shell in it"""
    b = Bag(n); R = random.Random(2); S = 22; rings, cols = [], []; f = [R.uniform(0, 6.28) for _ in range(3)]
    for r, z in ((1.0, -.02), (.85, .13), (.75, .12), (.58, .31), (.49, .30), (.32, .46), (.15, .50)):
        row = []
        for j in range(S): a = TAU * j / S; k = r * (1 + (.07 * math.sin(2 * a + f[0]) + .05 * math.sin(3 * a + f[1])) * (1.2 - r)); row.append(Vector((.80 * k * math.cos(a) + .06 * (1 - r), .66 * k * math.sin(a) + .05 * (1 - r), z + (.018 * math.sin(3 * a + r * 9 + f[2]) if .1 < r < .95 else 0))))
        rings.append(row); cols.append([(mix(SILT, SILTD, (.7, .25, .55, .10, .42, .02, 0)[len(rings) - 1] + .15 * nz(v, 3, 1)), .06) for v in row])
    b.loft(rings, cols, None, Vector((.06, .05, .505)), cb=(mix(SILT, '#FFFFFF', .15), .06)); sk = Skin(mesh(n + 'x', b.V, b.F, b.C)); bpy.data.objects.remove(bpy.data.objects['~' + n + 'x'])
    h = sk.down(-.26, -.30); shell_fan(b, h[0] + Vector((0, .04, -.03)), .15, '#F7E6CC', '#D98A6E', rot=-1.9, tilt=-.55, S=8)
    for x, y, r, c in ((.36, -.32, .055, '#8E8A90'), (.45, -.22, .035, '#C9796A'), (-.48, .02, .045, '#6E7A86')): h = sk.down(x, y); bead(b, h[0], h[1], r, (c, .3), h=.8, seg=6)
    return pack(n, [done(b)], ao=.04)


# ================================================================ fish that go past in crowds
def fish(n, st, cols, S, eye, fins, tail, hinge, er=.045):
    """st: (y, half width, half height, middle height) from the nose back; cols(i, a) with a = 90 degrees on top"""
    b, t = Bag(n), Bag(n + 't'); rings = [[Vector((w * math.cos(a), y, m + h * math.sin(a))) for a in [TAU * j / S + math.pi / 2 for j in range(S)]][::-1] for y, w, h, m in st]
    b.loft(rings, [[cg(cols(i, TAU * j / S + math.pi / 2)) for j in range(S)][::-1] for i in range(len(st))], Vector((0, st[0][0] - st[0][1] * .5, st[0][3])), Vector((0, st[-1][0] + .01, st[-1][3])))
    for s in (-1, 1): p = Vector((s * eye[0], eye[1], eye[2])); d = Vector((s, -.25, .12)); u, v, d = frame(d); b.loft([[p + (u * math.cos(TAU * j / 6) + v * math.sin(TAU * j / 6)) * er * k + d * er * z for j in range(6)] for k, z in ((1.0, -.1), (.60, .42))], [('#FBF4E0', .9), ('#17130F', 1)], None, p + d * er * .62, cb=('#17130F', 1))
    def fin(bag, P, c, c2, th=.016, x=0.0, lean=0.0):
        """a flat fin with two sides: P in (y, z), the first two points sit in the body"""
        q = [Vector((x + lean * i * .5, y, z)) for i, (y, z) in enumerate(P)]; m = len(q); k = [(mix(c, c2, min(1, i / (m - 1) * 1.6)), .4) for i in range(m)]; c0 = sum(q, Vector()) / m; turn_ = sum(a.y * b_.z - b_.y * a.z for a, b_ in zip(q, q[1:] + q[:1])) < 0; q, k = (q[::-1], k[::-1]) if turn_ else (q, k); bag.add(q + [c0 + X * th, c0 - X * th], [(i, (i + 1) % m, m) for i in range(m)] + [((i + 1) % m, i, m + 1) for i in range(m)], k + [(c, .4)] * 2)
    for f in fins: fin(b, *f)
    for f in tail: fin(t, *f)
    return pack(n, [done(b, None)], {'tail': (hinge, [done(t, None)])}, ao=.03)


@prop('shoalA')
def shoal_a(n):
    """slim, silver below and bottle green above"""
    def c(i, a): s = math.sin(a); return ('#2F7A62', .7) if s > .55 else ('#8FD0A8', .75) if s > -.1 else ('#F1F5EC', .75)
    return fish(n, [(-.30, .030, .034, .0), (-.23, .058, .070, .0), (-.08, .074, .100, .0), (.10, .058, .080, .0), (.27, .020, .026, .0)], c, 6, (.050, -.215, .022), [([(-.06, .085), (.07, .080), (.11, .165), (.04, .160)], '#2F7A62', '#7FC49A'), ([(.02, -.080), (.10, -.066), (.13, -.13)], '#CFE8D4', '#F1F5EC')],
                [([(.25, -.022), (.25, .022), (.43, .125), (.36, .0), (.43, -.125)], '#2F7A62', '#9ED8B4')], (0, .26, 0), .034)


@prop('shoalB')
def shoal_b(n):
    """round and coppery with one cream stripe, like a button"""
    cu, cr = ('#D8743A', .6), ('#FBE6BC', .6)
    def c(i, a): return [('#E99A58', .6), ('#D8743A', .6), cr, cu, ('#B4532F', .6)][i] if math.sin(a) > -.7 else [('#F6C894', .6), ('#F0AE74', .6), cr, ('#F0AE74', .6), ('#B4532F', .6)][i]
    return fish(n, [(-.24, .040, .050, -.01), (-.16, .092, .135, .0), (-.045, .110, .185, .0), (.075, .088, .160, .0), (.21, .022, .040, .0)], c, 7, (.080, -.165, .035), [([(-.05, .165), (.10, .135), (.15, .215), (.03, .275), (-.05, .24)], '#8E3A24', '#E99A58'), ([(.0, -.165), (.10, -.125), (.13, -.235)], '#8E3A24', '#E99A58')],
                [([(.19, -.035), (.19, .035), (.35, .130), (.37, .0), (.35, -.130)], '#8E3A24', '#F2B06A')], (0, .20, 0), .046)


@prop('shoalC')
def shoal_c(n):
    """tall and flat: plum and cream, a small sail going by"""
    pl, cr = ('#7A3E70', .55), ('#F7E8CE', .55)
    def c(i, a): return [cr, pl, cr, pl, ('#E3B34A', .55)][i]
    return fish(n, [(-.24, .024, .035, -.02), (-.15, .050, .150, .0), (-.03, .062, .265, .01), (.09, .048, .220, .01), (.19, .018, .050, .0)], c, 6, (.043, -.165, .015), [([(-.05, .24), (.09, .20), (.24, .40), (.10, .47)], '#7A3E70', '#E9B8D0'), ([(.09, -.19), (-.05, -.24), (.08, -.44), (.22, -.38)], '#7A3E70', '#E9B8D0')],
                [([(.175, -.045), (.175, .045), (.32, .120), (.32, -.120)], '#E3B34A', '#FBE7B0')], (0, .18, 0), .042)


@prop('hoseBit')
def hose_bit(n):
    """half a unit of air hose: red rib, brass rib, red rib. The ends run into the next one"""
    b = Bag(n); S = 6; pr = [(-.275, .078, '#8E3022')] + [q for i in (-1, 0, 1) for q in ((i / 6, .114, '#E6AE44' if i == 0 else '#D8543B'), (i / 6 + 1 / 12, .080, '#8E3022'))][:-1] + [(.275, .078, '#8E3022')]
    b.loft([[Vector((r * math.cos(a), y, r * math.sin(a))) for a in [-TAU * j / S for j in range(S)]] for y, r, _ in pr], [(c, .4) for *_, c in pr]); return pack(n, [done(b, None)], ao=.02)


# ================================================================ the helmet
HOSE = (Vector((0, .71, .61)), Vector((0, .80, .60)))        # where the air hose joins, and which way it leaves (head space)
@prop('brassHelm')
def brass_helm(n):
    """a copper pot with a round front door left open. Made in the space of the keeper's head, like the hats in wardrobe.py"""
    b = Bag(n); CU, CD, BR, BD = ('#D2703C', .6), ('#8E4428', .45), BRASS, ('#A87422', .6); PALE = ('#FFF1CC', .8); c = Vector((0, .03, .335)); R_ = .57; t = .34; d = Vector((0, -math.cos(t), math.sin(t))); v = Vector((0, math.sin(t), math.cos(t))); S = 22; W0 = .76
    def ring_(th, r, k=S, z0=-.06): return [Vector((q.x, q.y, max(q.z, z0))) for q in [c + (d * math.cos(th) + (X * math.cos(TAU * j / k) + v * math.sin(TAU * j / k)) * math.sin(th)) * r for j in range(k)]]
    pat = lambda q: (mix(mix(CU[0], '#F09A5E', .30 * sm(-.2, .5, nz(q, 3, 2))), '#6FA08C', .55 * sm(.18, .42, nz(q, 2.1, 5))), .55)
    T = [3.0, 2.62, 2.22, 1.82, 1.42, 1.06, W0]; rows = [ring_(th, R_) for th in T]; b.loft(rows, [[pat(q) for q in r] for r in rows], c - d * R_, None)
    b.loft([ring_(th, R_ - e, 12) for th, e in ((.838, .03), (1.5, .055), (2.5, .055))], [('#B4663E', .3), ('#8A4A30', .2), ('#6A3826', .2)], None, c - d * (R_ - .06))
    # the front door: a brass flange, and on it a fat pale ring that frames the face
    w = c + d * R_ * math.cos(W0); r = R_ * math.sin(W0); o = lambda a, q=0.0, z=0.0: w + (X * math.cos(a) + v * math.sin(a)) * (r + q) + d * z; m = 20
    rg = lambda q, z: [o(TAU * j / m, q, z) for j in range(m)]; b.loft([rg(.050, -.075), rg(.105, -.045), rg(.105, .012), rg(.085, .034), rg(.052, .038)], [BD, BR, BR, lt(BR, .15), BD]); b.loft([rg(.062, .030), rg(.056, .078), rg(.022, .100), rg(-.016, .080), rg(-.022, .010), rg(-.010, -.05)], [dk(PALE, .3), PALE, ('#FFF9E6', .85), PALE, dk(PALE, .22), dk(PALE, .4)])
    for i in range(10):             # square bolts, none of them straight
        a = TAU * (i + .5) / 10; q = o(a, .083, .030); b.dome(q, d, .034, .036, lt(BR, .25), seg=4, sink=.0, mid=(.92, .92), wob=.05, spin=b.R.uniform(0, 1.5))
    # two side windows with a cross bar, looking a little forward
    for s in (-1, 1):
        q = Vector((s, -.16, .10)).normalized(); p = c + q * (R_ - .02); e, f, _ = frame(q); g = lambda k, z: [p + (e * math.cos(TAU * j / 12) + f * math.sin(TAU * j / 12)) * k + q * z for j in range(12)]
        b.loft([g(.185, -.025), g(.190, .030), g(.170, .062), g(.128, .060), g(.112, .020)], [BD, BR, lt(BR, .2), BR, BD], None, p + q * .045, cb=('#5FA3A8', .9)); [b.tube([p + (e * math.cos(a) + f * math.sin(a)) * .15 + q * .058, p - (e * math.cos(a) + f * math.sin(a)) * .15 + q * .058], .019, BR, seg=4, per=1, caps=(0, 0), up=q) for a in (.785, 2.356)]
        for i in range(4): a = TAU * i / 4; b.dome(p + (e * math.cos(a) + f * math.sin(a)) * .178 + q * .044, q, .024, .026, lt(BR, .25), seg=4, sink=0)
    # a riveted band from the door over the top to the hose
    A_ = [W0 + .22 + (2.12 - W0 - .22) * i / 6 for i in range(7)]; up = lambda a, x, h: c + (d * math.cos(a) + v * math.sin(a)) * (R_ + h) * math.cos(x) + X * math.sin(x) * (R_ + h)
    b.loft([[up(a, -.105, -.01), up(a, -.098, .024), up(a, 0, .032), up(a, .098, .024), up(a, .105, -.01)] for a in A_], [[BD, BR, lt(BR, .12), BR, BD]] * 7, closed=False)
    for a in A_[1:-1]:
        for s in (-1, 1): b.dome(up(a, s * .062, .026), up(a, s * .062, 1) - c, .018, .016, lt(BR, .3), seg=4, sink=0)
    # the collar it sits on, with wing nuts
    turn(b, [(.40, -.115), (.48, -.110), (.505, -.075), (.480, -.030), (.435, -.010), (.435, .055), (.38, .06)], [BD, BR, lt(BR, .15), BR, CD, CU, CU], S=18, c=(0, .02, 0), sq=(1, .94))
    for a in (-2.35, -.79, .75, 2.4): q = Vector((0, .02, -.045)) + pol(.48, a); b.dome(q, pol(1, a, .8), .036, .055, lt(BR, .2), seg=5, sink=0); s = pol(1, a + math.pi / 2); b.tube([q + pol(.03, a, .045) - s * .062, q + pol(.03, a, .035), q + pol(.03, a, .045) + s * .062], [.026, .018, .026], BR, seg=4, per=1, tip=.3)
    # the stub the air comes in by
    p, e = HOSE; e = e.normalized(); q = c + (p - c).normalized() * (R_ - .04); b.tube([q, p - e * .06], [.115, .098], BR, seg=8, per=1, caps=(0, 0)); u, f, _ = frame(e); g = lambda k, z: [p + (u * math.cos(TAU * j / 8) + f * math.sin(TAU * j / 8)) * k + e * z for j in range(8)]
    b.loft([g(.095, -.10), g(.132, -.085), g(.132, -.030), g(.105, -.015), g(.070, .0), g(.105, .060), g(.070, .125), g(.060, .125)], [BD, BR, BR, BD, ('#7E2A20', .4), ('#D2513A', .4), ('#8E3022', .4), ('#3A1614', .2)], None, p + e * .10, cb=('#2A1012', .1))
    o_ = done(crook(b, .008, 2.2), None); return pack(n, [o_], ao=.03)


# ================================================================ what people left in the street
@prop('deepPiano')
def deep_piano(n):
    """an upright, listing to one side. Somebody has moved into the candle holder and is lit most evenings"""
    b = Bag(n); R = random.Random(n); W1, W2, W3 = ('#8C3F33', .4), ('#6A2C2A', .35), ('#B05A3E', .4); IV, EB = ('#FFF3DA', .55), ('#2A2428', .6); H = .92
    side = [(-.30, 0), (-.30, .60), (-.70, .66), (-.72, .90), (-.34, .97), (-.30, 1.62), (.30, 1.62), (.30, 0)]
    for s in (-1, 1): at = lambda u, v, w, s=s: Vector((s * (H - .07 + w), u, v)); plate(b, (at if s > 0 else (lambda u, v, w: Vector((-(H - .07 + w), -u, v)))), side if s > 0 else [(-u, v) for u, v in side[::-1]], .14, W1, bev=.030, back=True)
    bx(b, (0, .16, .80), (1.72, .28, 1.60), W2, nx=2)
    f = on((0, -.10, .34)); plate(b, f, rect(1.72, .62), .06, W2, bev=.02); plate(b, lift(f, 0, .01, .055), rect(1.42, .42), .035, W3, bev=.03); bx(b, (0, -.10, .03), (1.76, .16, .12), W2)
    bx(b, (0, -.48, .72), (1.72, .46, .12), W2, under=True); bx(b, (0, -.70, .75), (1.76, .055, .15), W1, under=True)                 # key bed and its lip
    N = 14; kw = 1.66 / N; gone = (4, 9, 10)
    for i in range(N):
        x = -.83 + kw * (i + .5)
        if i in gone: continue
        lean_ = .10 if i in (5,) else 0; bx(b, (x, -.475, .805 - .02 * (i == 11)), (kw * .90, .40, .075), lambda p, k=R.uniform(0, .16): (mix(IV[0], '#D8B98A', k), .55), rot=(-lean_, R.uniform(-.02, .02), R.uniform(-.02, .02)), bev=.018)
        if i % 7 in (0, 1, 3, 4, 5) and i + 1 < N and i + 1 not in gone: bx(b, (x + kw * .5, -.385, .865), (kw * .52, .24, .075), EB, bev=.018)
    for i in gone: bx(b, (-.83 + kw * (i + .5), -.40, .775), (kw * .5, .30, .03), ('#3A2422', .1), bev=.01)
    f = on((0, -.285, .92), (0, -1, .32)); plate(b, f, rect(1.70, .22), .03, W2, bev=.02)       # fall board
    f = on((0, -.20, 1.32), (0, -1, .10)); plate(b, f, rect(1.70, .60), .05, W1, bev=.025); plate(b, lift(f, 0, .02, .045), [(-.66, -.21), (.66, -.21), (.66, .10), (.48, .20), (-.48, .20), (-.66, .10)], .030, ('#D29A48', .25), bev=.03)
    for k in range(-2, 3): a = k * .42; plate(b, lift(f, .0, -.15, .07, r=-a), [(-.018, .05), (.018, .05), (.054, .25 - .02 * abs(k)), (0, .30 - .02 * abs(k)), (-.054, .25 - .02 * abs(k))], .018, ('#8C3F33', .3), bev=.012)          # a pressed fan, for looks
    bx(b, (0, -.36, 1.03), (1.30, .16, .05), W3, under=True); bx(b, (0, .0, 1.655), (2.02, .76, .10), lambda p: (mix(W3[0], W1[0], sm(-.2, .3, p.y)), .4), nx=3, under=True, bev=.035)
    for s in (-1, 1):
        turn(b, [(.085, 0), (.095, .07), (.055, .12), (.075, .34), (.055, .52), (.085, .58), (.085, .66)], W1, S=7, c=(s * .82, -.60, 0))
        P = [(s * .74, -.24, 1.27), (s * .76, -.40, 1.20), (s * .78, -.47, 1.28), (s * .78, -.47, 1.35)]; b.tube(P, [.034, .032, .030, .034], BRASS, seg=5, per=1, caps=(0, 0)); turn(b, [(.05, 1.33), (.135, 1.375), (.145, 1.40), (.09, 1.395)], BRASS, S=9, c=(s * .78, -.47, 0), top=1.385)
        b.tube([(s * .13, -.14, .10), (s * .13, -.30, .07), (s * .15, -.40, .05)], [.026, .032, .055], BRASS, seg=5, per=1, flat=.5, tip=.5)
    b.tube([(-.78, -.47, 1.37), (-.785, -.47, 1.50), (-.76, -.48, 1.58)], [.060, .058, .046], ('#F4E6C6', .4), seg=7, per=1, tip=.6)     # what is left of the other candle
    lay(b, 0, (.02, .02, -.06), (.035, .125, .0)); crook(b, .016, 1.2); aged(b, silt=.55, foot=.55, z1=.8, pink=.35); o = done(b); sk = Skin(o); g = Bag(n + 'g')
    q = Euler((.035, .125, 0)).to_matrix() @ Vector((.78, -.47, 1.39)) + Vector((.02, .02, -.06)); anem(g, q, (.12, -.1, 1), .125, R, k=9, l=1.15)
    silt(g, 1.0, .56, .24, R, at=(.02, -.06), drift=-.3, wide=.34); dust(g, sk, (-.45, .08, 3), .36, R, sq=(1, .6), spin=0)
    for x, r_ in ((-.72, .17), (.62, .14)): crust(g, sk, (x, -.02 - .1 * (x > 0), 3), -Z, r_, R)
    crust(g, sk, (-3, -.02, .80), X, .22, R); crust(g, sk, (-.52, -3, .36), Y, .15, R, sq=(1, .8)); colony(g, sk, (.60, -3, .42), Y, .20, 6, R, .085); colony(g, sk, (.98, -3, 1.50), Y, .16, 2, R, .08); 
    hang(g, sk, (-.86, -3, 1.66), Y, .74, .078, ('gold', 'olive'), R, k=2, gap=.15); shoots(g, (-1.12, -.30, .06), 5, .62, .062, ('green', 'teal'), R, .35)
    return pack(n, [o, done(g)])


def hull_ring(hx, hy, p, S, a0=0.0): return [((abs(math.cos(a)) ** p + abs(math.sin(a)) ** p) ** (-1 / p) * math.cos(a) * hx, (abs(math.cos(a)) ** p + abs(math.sin(a)) ** p) ** (-1 / p) * math.sin(a) * hy) for a in [a0 + TAU * j / S for j in range(S)]]


@prop('deepBath')
def deep_bath(n):
    """a bath on four feet with a well kept garden in it. The duck is staying"""
    b = Bag(n); R = random.Random(n); EN, EO, RU = ('#FFF6E4', .6), ('#F0DFC0', .55), '#A8552E'; S = 18
    prof = [(.60, .30, .30), (.80, .37, .34), (.92, .435, .56), (.985, .47, .84), (1.03, .51, .90), (1.10, .575, .925), (1.115, .59, .97), (1.07, .55, 1.005), (1.00, .485, .985), (.955, .45, .90), (.93, .43, .80)]
    rise = lambda x: .20 * sm(-.25, -1.05, x); rows = [[Vector((x - .05 * (z - .5) * (x < 0), y, z + rise(x) * sm(.45, .95, z))) for x, y in hull_ring(hx, hy, 2.35, S)] for hx, hy, z in prof]
    def col(i, q): c, g = (EO, EO, EO, EO, EN, EN, EN, EN, EN, EN, EN)[i]; k = sm(.12, .30, nz(q, 2.6, 4)) * (i < 4) * .8 + .7 * sm(.22, .06, math.hypot(q.x - .80, .0)) * (i in (2, 3)) * (q.y < 0); return mix(c, RU, k), g * (1 - k * .7)
    b.loft(rows, [[col(i, q) for q in r] for i, r in enumerate(rows)], Vector((0, 0, .29)), None)
    b.loft([[Vector((x, y, .81 + rise(x) * .3)) for x, y in hull_ring(.94, .44, 2.35, S)], [Vector((x, y, .87 + rise(x) * .2)) for x, y in hull_ring(.5, .24, 2.2, S)]], [(mix(SILT, SILTD, .5), .1), (SILT, .1)], None, Vector((0, 0, .90)), cb=(SILT, .1))
    for x, y in ((-.62, -.34), (.62, -.34), (-.62, .34), (.62, .34)):      # feet: a knee, an ankle, and three toes on a ball
        s, q = (1 if x > 0 else -1), (1 if y > 0 else -1); b.tube([(x, y * .85, .46), (x + s * .12, y + q * .10, .32), (x + s * .06, y + q * .08, .14)], [.105, .085, .058], BRASS, seg=6, per=1, caps=(0, 0)); f = Vector((x + s * .10, y + q * .12, .085)); b.dome(f - Z * .06, Z, .105, .13, dk(BRASS, .1), seg=7, wob=.03)
        if q < 0: [b.tube([f + Vector((k * .05, .02, .075)), f + Vector((k * .085, -.07, .05)), f + Vector((k * .095, -.105, -.05))], [.036, .034, .026], lt(BRASS, .1), seg=4, per=1, caps=(0, 1)) for k in (-1, 0, 1)]
    b.tube([(1.09, 0, .92), (1.17, 0, 1.02), (1.17, 0, 1.30), (1.08, 0, 1.44), (.93, 0, 1.42), (.89, 0, 1.30)], [.062, .058, .054, .056, .056, .064], BRASS, seg=7, per=1, caps=(0, 0)); turn(b, [(.045, 1.24), (.074, 1.24), (.074, 1.27), (.064, 1.28)], BRASS, S=7, c=(.89, 0, 0), bot=1.27)
    for a in (.4, 1.97): b.tube([Vector((1.17, 0, 1.17)) + Vector((.0, math.cos(a), math.sin(a))) * k * .13 + X * .08 for k in (-1, 1)], .026, BRASS, seg=4, per=1, tip=.6)
    b.tube([(1.17, 0, 1.17), (1.27, 0, 1.17)], .036, BRASS, seg=5, per=1)
    lay(b, 0, (0, .02, -.03), (.04, -.03, .03)); crook(b, .014, 1.2); aged(b, silt=.25, foot=.45, z1=.55); o = done(b); sk = Skin(o); g = Bag(n + 'g')
    shoots(g, sk.down(-.55, .12)[0] - Z * .03, 7, .98, .078, ('green', 'green', 'teal'), R, .34, lean=(.12, 0)); shoots(g, sk.down(-.02, .20)[0] - Z * .03, 4, .52, .10, ('wine',), R, .55)
    h = sk.down(.10, -.14)[0]; frill(g, h - Z * .02, (.1, -.35, 1), .25, ('#2A6A34', '#63AC3C', '#C2EA70'), R, seg=13, waves=4, cup=.40, wave=.15); anem(g, sk.down(-.42, -.20)[0] - Z * .02, (-.05, -.2, 1), .115, R, body='#C9503A', arms=('#FFE9C4', '#F29A5C'), k=8)
    h = sk.down(-.78, -.02)[0]; [g.tube([h + Vector((x, y, -.03)), h + Vector((x * 1.3, y * 1.2, z))], [.060, .072], grad([CORAL, '#FBE9DC'], .2), seg=6, per=1, caps=(0, 1), tip=.6) for x, y, z in ((0, .02, .26), (.10, -.08, .17), (-.08, -.10, .19))]
    # the duck
    i0 = len(g.V); YE, OR = ('#FFCF3C', .6), ('#EE7B2C', .5); bead(g, (0, 0, .07), Z, .150, YE, top=('#FFE27A', .6), h=.86, seg=10, sq=.76, spin=0); b2 = Vector((-.085, 0, .235)); bead(g, b2, Z, .098, YE, top=('#FFE27A', .6), h=1.05, seg=9, sink=.7); g.tube([b2 + Vector((-.075, 0, .025)), b2 + Vector((-.150, 0, .012))], [.044, .036], OR, seg=6, per=1, flat=.5, tip=.4); g.tube([(.10, 0, .13), (.17, 0, .19), (.19, 0, .25)], [.065, .042, .018], YE, seg=5, per=1, flat=.8, caps=(0, 1))
    for s in (-1, 1): g.dome(b2 + Vector((-.060, s * .066, .055)), (-.7, s, .3), .019, .014, ('#17130F', 1), seg=5, sink=0)
    h = sk.down(.52, -.06)[0]; lay(g, i0, h - Z * .02, (.05, -.12, .85), 1.12)
    silt(g, .74, .40, .13, R, drift=2.2, wide=.30, fill=True); crust(g, sk, (-1.0, -.1, 3), -Z, .10, R, sq=(1, .7)); crust(g, sk, (-.30, -3, .62), Y, .17, R); crust(g, sk, (.92, -3, .74), Y, .12, R); colony(g, sk, (.36, -3, .60), Y, .16, 5, R, .085); colony(g, sk, (.72, -3, 1.0), Y, .10, 3, R, .06)
    hang(g, sk, (-.62, -3, 1.02), Y, .60, .074, 'gold', R)
    return pack(n, [o, done(g)])


@prop('deepPost')
def deep_post(n):
    """a letterbox. The slot is a front door now, and he is always in"""
    b = Bag(n); R = random.Random(n); RD, RL, BK = ('#D23F2C', .5), ('#E4614A', .5), ('#2E3A40', .4); S = 18
    turn(b, [(.54, 0), (.55, .20), (.52, .27), (.46, .31), (.44, .36), (.425, .80), (.425, 1.25), (.425, 1.68), (.46, 1.72), (.475, 1.76)], [BK, BK, BK, BK, RD, RD, RD, RD, RD, RL], S=S)
    turn(b, [(.470, 1.76), (.500, 1.79), (.508, 1.85), (.485, 1.91), (.415, 1.96), (.31, 2.055), (.16, 2.12)], [RD, RL, RD, RL, RD, RD, RL], S=S, top=2.14)
    wrap = lambda x, y, w: Vector(((.417 + w) * math.sin(x / .43), -(.417 + w) * math.cos(x / .43), y))
    bx(b, (0, .70, 0), (.58, .66, .060), RL, nx=4, ny=1, at=lambda x, y, z: wrap(x, y + .78, z), bev=.03); bx(b, (0, 0, 0), (.48, .56, .035), RD, nx=4, ny=1, at=lambda x, y, z: wrap(x, y + .78, z + .045), bev=.03)
    bead(b, wrap(-.18, .80, .085), wrap(-.18, .80, 1) - wrap(-.18, .80, 0), .040, BRASS, seg=6)
    F = [(-.13, 0), (-.05, .055), (.05, .045), (.11, .008), (.17, .062), (.165, -.062), (.11, -.008), (.05, -.045), (-.05, -.055)]; plate(b, lambda u, v, w: wrap(u + .04, v + .80, w), F, .035, BRASS, bev=.012, w0=.075)      # a brass fish where the crest should be
    # the slot: a cream frame, a dark hole, a little roof
    bx(b, (0, 0, 0), (.74, .44, .085), ('#F9ECCF', .55), nx=5, ny=1, at=lambda x, y, z: wrap(x, y + 1.42, z), bev=.035); bx(b, (0, 0, 0), (.56, .245, .012), ('#140F12', .1), nx=5, ny=1, at=lambda x, y, z: wrap(x, y + 1.425, z + .084), bev=.004)
    M = (.03, -.085, 0); lay(b, 0, (.03, .0, -.05), M); crook(b, .013, 1.2); aged(b, silt=.32, foot=.5, z1=.8, pink=.25); o = done(b); sk = Skin(o); g = Bag(n + 'g')
    # him
    k = Bag(n + 'c'); OR, OD, OL = ('#EE7A2E', .5), ('#B84A24', .5), ('#FFB25E', .5); q = lambda x, y, z: Vector((x, y - .455, z + 1.415))
    bead(k, q(.02, .02, -.045), (0, -1, .25), .125, OR, top=('#F7A860', .5), h=.60, seg=9)
    for s in (-1, 1): k.tube([q(.02 + s * .045, -.03, .02), q(.02 + s * .070, -.105, .075), q(.02 + s * .075, -.135, .105)], [.024, .021, .022], OD, seg=5, per=1, caps=(0, 0)); p = q(.02 + s * .076, -.145, .135); bead(k, p, (0, -.45, 1), .050, ('#FFFDF4', .9), h=1.0, seg=8, sink=.9); k.dome(p + Vector((.004, -.036, .022)), (0, -1, .55), .028, .018, ('#17130F', 1), seg=6, sink=0)
    for s in (-1, 1): k.tube([q(.02 + s * .05, -.06, -.02), q(.02 + s * .13, -.20, .07), q(.02 + s * .10, -.30, .12)], [.012, .009, .006], ('#C4552A', .4), seg=3, per=1)
    for s, m in ((-1, 1.25), (1, .95)):         # two claws over the sill, like elbows on a window ledge
        a = q(s * .185, -.055, -.085); bead(k, a, (0, -1, .5), .082 * m, OR, top=OL, h=.80, seg=8, sq=1.15); [k.tube([a + Vector((e * .030 * m, -.040, -.035 * m)), a + Vector((e * .052 * m, -.075, -.100 * m)), a + Vector((e * .016 * m, -.070, -.165 * m))], [.044 * m, .036 * m, .014], OL if e * s > 0 else OR, seg=5, per=1, caps=(0, 1)) for e in (-1, 1)]
        k.tube([q(s * .10, .02, -.05), a], [.040, .050], OD, seg=5, per=1, caps=(0, 0))
    Mm = Euler(M).to_matrix(); k.V = [Mm @ v + Vector((.03, 0, -.05)) for v in k.V]
    silt(g, .52, .50, .26, R, drift=.4, wide=.28, p=2); dust(g, sk, (.10, .05, 4), .30, R, sq=(1, .8)); colony(g, sk, (-.62, -3, .62), Y, .16, 6, R, .085); colony(g, sk, (.36, -3, 1.86), Y, .12, 4, R, .075); colony(g, sk, (.42, -3, .40), Y, .14, 4, R, .08)
    crust(g, sk, (.34, -3, 1.02), Y, .15, R); crust(g, sk, (-.36, -3, .40), Y, .15, R); crust(g, sk, (-.30, .0, 4), -Z, .16, R); crust(g, sk, (3, -.1, 1.2), -X, .20, R)
    hang(g, sk, (-.50, -3, 1.84), Y, 1.05, .080, 'gold', R, side=-.12); hang(g, sk, (3, -.2, 1.82), -X, .70, .07, 'olive', R); shoots(g, (.62, -.30, .05), 5, .50, .055, ('green', 'teal'), R, .4); limpet(g, *sk.cast((-.10, -3, .28), Y), .09, R)
    return pack(n, [o, done(g)], {'crab': ((.03, -.40, 1.36), [done(k)])})

@prop('deepBoat')
def deep_boat(n):
    """a rowing boat asleep on its side. The crew are mussels, and all of them are facing the right way"""
    b = Bag(n); R = random.Random(n); L_ = 1.55; OUT, TOP, INN, INN2, RIB, RED = ('#3F7C98', .4), ('#F0DDB6', .4), ('#8F5E40', .2), ('#A06C48', .2), ('#EBD2A4', .15), ('#C24A30', .4)
    beam = lambda u: max(.02, .64 * (1 - max(0, (u - .40) / .60) ** 2.3) * (.72 + .28 * sm(0, .4, u)))
    def pt(u, v, off=0.0):
        a = v * math.pi / 2; w, d = max(.006, beam(u) - off), .58 * (1 - .30 * sm(.55, 1, u)) - off; return Vector((-L_ + 2 * L_ * u - off * sm(.9, 1, u), w * math.copysign(abs(math.sin(a)) ** .80, v), -d * abs(math.cos(a)) ** .85 + (.16 * ((u - .38) / .62) ** 2 + .02) * abs(v)))
    NU, NV = 10, 8; stop = {7: (4, 7), 6: (4, 6)}       # what the winters broke out of the upper side
    for j in range(NV):
        v0, v1 = -1 + 2 * j / NV, -1 + 2 * (j + 1) / NV; top = j in (0, NV - 1); runs = [(0, NU)] if j not in stop else [(0, stop[j][0]), (stop[j][1], NU)]; co = TOP if top else OUT; ci = lambda k, j=j: (INN, INN2)[(j + k // 4) % 2]
        for r0, r1 in runs:
            us = [i / NU for i in range(r0, r1 + 1)]; us = [u + (R.uniform(-.035, .035) if (r1 < NU and u == us[-1]) or (r0 > 0 and u == us[0]) else 0) for u in us]; lo = .0 if j < NV / 2 else .018; hi = .018 - lo
            if j in stop: b.loft([[pt(u, v0, -lo), pt(u, v1, -hi), pt(u, v1, .05), pt(u, v0, .05)] for u in us], [[co, co, ci(i), ci(i)] for i, u in enumerate(us)], pt(us[0], (v0 + v1) / 2, .02), pt(us[-1], (v0 + v1) / 2, .02), ca=('#D8B586', .1), cb=('#D8B586', .1))
            else: b.loft([[pt(u, v0, -lo), pt(u, v1, -hi)] for u in us], [co] * len(us), closed=False); b.loft([[pt(u, v1, .05), pt(u, v0, .05)] for u in us], [ci(i) for i in range(len(us))], closed=False)
    for i, u in enumerate((.10, .25, .40, .55, .70, .85)): vs = (-.92, -.62, -.30, .02, .34, .66, .95); b.tube([pt(u, v, .075) for v in vs], [.050, .052, .055, .058, .055, .052, .046], lambda t: (mix(RIB[0], '#B98E5E', .25 * math.sin(t * 9) ** 2), .15), seg=4, per=1, up=X, tip=.4)
    rail = lambda u0, u1, v, k: b.tube([pt(u0 + (u1 - u0) * i / k, v, .02) + Z * .015 for i in range(k + 1)], .060, RED, seg=5, per=1, tip=.4)
    rail(.0, 1.0, -1, 9); rail(.0, .37, 1, 4); rail(.70, 1.0, 1, 3); b.tube([pt(u, 0, .0) - Z * .04 for u in (0, .3, .6, .85, 1)] + [pt(1, 1, 0) + Vector((.05, 0, .10))], [.05, .05, .05, .055, .06, .06], RED, seg=4, per=1)
    P = [(p.y, p.z) for p in [pt(0, -1 + i / 4, -.01) for i in range(9)]]; plate(b, lambda x, y, w: Vector((-L_ + .05 - w, -x, y)), [(-x, y) for x, y in P], .09, RED, bev=.025, back=True)
    for u, dz in ((.33, -.15), (.62, -.13)): w = beam(u) - .05; bx(b, (-L_ + 2 * L_ * u, 0, dz), (.27, 2 * w, .065), ('#DDB67E', .2), rot=(0, 0, R.uniform(-.05, .05)), ny=2, under=True)
    i1 = len(b.V); th = 1.04; rot = (th, -.03, .14); lift_ = (0, .10, .53); lay(b, 0, lift_, rot)
    a, q = Vector((1.20, -.62, -.05)), Vector((.80, .36, 1.42)); d = (q - a).normalized(); b.tube([a, a.lerp(q, .72)], [.040, .036], ('#E2C08A', .2), seg=6, per=1, tip=.3); f = on(a.lerp(q, .70), Vector((-.1, -1, .7)), 0); u_ = Vector((f(1, 0) - f(0, 0))); ang = math.atan2(d.dot(f(0, 1) - f(0, 0)), d.dot(u_)) - math.pi / 2; f = lift(f, r=ang)
    plate(b, f, [(-.040, .0), (.040, .0), (.125, .16), (.125, .36)] + [(-.125, .36), (-.125, .16)], .055, ('#E2C08A', .2), bev=.018, back=True, w0=-.02); plate(b, f, [(-.125, .37), (.125, .37), (.118, .60), (.06, .68), (-.06, .68), (-.118, .60)], .055, ('#C24A30', .35), bev=.018, back=True, w0=-.02)
    crook(b, .014, 1.1); aged(b, silt=.55, foot=.38, z1=.6, pink=.12); o = done(b); sk = Skin(o); g = Bag(n + 'g'); Mm = Euler(rot).to_matrix(); W = lambda p: Mm @ Vector(p) + Vector(lift_)
    silt(g, 1.42, .44, .13, R, at=(.0, .02), drift=2.8, wide=.26, rot=.14); bead(g, (-.40, -.20, .02), Z, .44, (mix(SILT, SILTD, .5), .08), top=(SILT, .08), h=.52, seg=12, sq=.42, spin=.16, sink=.1)
    for i in range(5): y = -.40 + .20 * i; c = W((-L_ + 2 * L_ * .62 + .0, y, -.095)); nn = Mm @ Z; mussel(g, c - Mm @ Vector((0, .0, .02)), Mm @ Vector((.10, 0, 1)), Mm @ X * -1, .25 + .03 * (i % 2), R)
    crust(g, sk, (-1.05, -3, .52), Y, .14, R); crust(g, sk, (.36, -3, .40), Y, .12, R); colony(g, sk, (-.92, -3, .10), Y, .18, 5, R, .08); colony(g, sk, (1.18, -3, .45), Y, .14, 5, R, .075); colony(g, sk, (-1.30, -.1, 3), -Z, .10, 3, R, .07)
    t = W(pt(.12, 1, .02)); [blade(g, [t + X * x, t + Vector((x, -.10, -.16)), t + Vector((x + .05, -.18, -.42)), t + Vector((x - .02, -.20, -l))], [.035, .070, .072, .035], kd, up=(0, -1, .3), per=1, t0=.1) for x, l, kd in ((-.05, .72, 'gold'), (.08, .52, 'olive'))]
    fingers(g, (-1.50, -.40, .06), 1.15, R); shoots(g, (-.36, -.20, .20), 5, .52, .060, ('green', 'teal'), R, .5)
    return pack(n, [o, done(g)])


@prop('deepBench')
def deep_bench(n):
    """a street bench. A starfish has the best of it, and is not moving up"""
    b = Bag(n); R = random.Random(n); IR, IL = ('#2C5E64', .4), ('#4C8886', .4); WD = ('#C78A50', '#B67742', '#D39A60', '#BE8048')
    for s in (-1, 1):
        x = s * .92; F = lambda P: [(x, y, z) for y, z in P]
        b.tube(F([(-.50, 0), (-.40, .22), (-.44, .46), (-.52, .60), (-.55, .80), (-.44, .93), (-.20, .94), (.10, .90), (.22, .88)]), [.062, .052, .056, .056, .054, .060, .060, .052, .050], IR, seg=6, per=1, tip=.3)
        b.tube(F([(.44, 0), (.24, .30), (.16, .56), (.22, .84), (.33, 1.14), (.42, 1.34), (.50, 1.38), (.53, 1.30)]), [.062, .052, .056, .054, .052, .050, .046, .040], IR, seg=6, per=1, tip=.3); b.tube(F([(-.46, .53), (-.1, .50), (.18, .53)]), .050, IR, seg=5, per=1, caps=(0, 0))
        b.tube(F([(-.30, .06), (-.13, .22), (.0, .40), (.10, .26), (.0, .16), (-.06, .26)]), [.030, .034, .034, .034, .030, .026], IL, seg=4, per=2, tip=.3); b.dome((x + s * .045, -.52, .80), (s, -.3, 0), .05, .035, IL, seg=6)
        for y in (-.50, .44): bx(b, (x, y, .03), (.17, .20, .10), IR)
    wood = lambda c: (lambda p: (mix(c, '#8A5630', .30 + .45 * nz((p.x * .7, p.y * 5, p.z * 5), 1.6, 4)), .15))
    for i, (y, z, a) in enumerate(((-.44, .600, .16), (-.27, .580, .03), (-.10, .572, .0), (.06, .585, -.05))): bx(b, (R.uniform(-.02, .02), y, z), (2.10 + R.uniform(-.05, .05), .145, .070), wood(WD[i]), rot=(a, R.uniform(-.008, .008), R.uniform(-.012, .012)), nx=4, under=True, bev=.022)
    for i, (y, z) in enumerate(((.17, .80), (.235, .98), (.30, 1.16), (.355, 1.32))):
        if i == 1: bx(b, (.42, y, z), (1.30, .135, .066), wood(WD[1]), rot=(math.pi / 2 - .33, 0, .0), nx=3, under=True, bev=.022); bx(b, (-.74, y - .10, z - .11), (.66, .135, .066), wood(WD[1]), rot=(math.pi / 2 - .33, .62, .0), nx=2, under=True, bev=.022)       # one board let go at one end
        else: bx(b, (R.uniform(-.03, .03), y, z), (2.10 + R.uniform(-.06, .06), .135, .066), wood(WD[(i + 2) % 4]), rot=(math.pi / 2 - .33, R.uniform(-.012, .012), .0), nx=4, under=True, bev=.022)
    M, D = (.0, .055, .05), (0, .02, -.06); lay(b, 0, D, M); crook(b, .014, 1.2); aged(b, silt=.50, foot=.45, z1=.6, pink=.15); o = done(b); sk = Skin(o); g = Bag(n + 'g'); Mm = Euler(M).to_matrix(); q = lambda x, y, z: Mm @ Vector((x, y, z)) + Vector(D)
    c = q(.30, -.02, .90); arms = [[q(.31, .12, 1.18), q(.33, .22, 1.44), q(.37, .24, 1.62)], [q(.58, .10, 1.10), q(.86, .20, 1.31), q(1.06, .22, 1.37)], [q(.02, .10, 1.10), q(-.24, .19, 1.33), q(-.46, .24, 1.40)], [q(.44, -.24, .73), q(.50, -.54, .66), q(.52, -.63, .42)], [q(.17, -.24, .73), q(.04, -.52, .69), q(-.12, -.66, .56)]]
    star(g, (c, arms), .150, '#EC6C38', R, seg=6, up=(0, -1, .35), tip='#FBB070')
    silt(g, 1.0, .44, .13, R, drift=2.4, wide=.26, fill=True); dust(g, sk, (.84, -.30, .82), .14, R)
    crust(g, sk, (-.95, -3, 1.32), Y, .10, R); crust(g, sk, (-.30, -.42, 3), -Z, .10, R, sq=(1, .7)); colony(g, sk, (-.94, -3, .20), Y, .10, 4, R, .07); colony(g, sk, (.72, -3, .62), Y, .14, 4, R, .065); colony(g, sk, (-.70, .1, 3), -Z, .12, 4, R, .075); colony(g, sk, (.93, -3, .92), Y, .08, 3, R, .065)
    for x, l, kd in ((-.70, .74, 'gold'),): t = q(x, .33, 1.40); blade(g, [t + Z * .0, t + Vector((0, -.13, .01)), t + Vector((.03, -.17, -.30)), t + Vector((-.02, -.16, -l))], [.040, .070, .072, .036], kd, up=(0, -1, .5), per=1, t0=.1)
    shoots(g, (1.12, -.36, .04), 6, .60, .058, ('green', 'teal'), R, .4); return pack(n, [o, done(g)])


def urchin(b, p, r, R, c1, c2, tipc, n=(0, 0, 1), k=24):
    """a ball of spines: short, thick, and pointing everywhere at once"""
    p = Vector(p); bead(b, p - Vector(n).normalized() * r * .10, n, r * .74, (mix(c1, '#1A0E20', .30), .4), top=(c1, .4), h=.95, seg=8, sink=.75); u, v, n = frame(n)
    for i in range(k):
        z = 1 - 1.45 * (i + .5) / k; q = math.sqrt(max(0, 1 - z * z)); a = i * 2.39996 + R.uniform(-.15, .15); d = u * q * math.cos(a) + v * q * math.sin(a) + n * z; e, f, _ = frame(d, R.uniform(0, 2)); w = r * .115; o = p + d * r * .52
        b.add([o + (e * math.cos(TAU * j / 3) + f * math.sin(TAU * j / 3)) * w for j in range(3)] + [p + d * r * R.uniform(1.08, 1.30)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], [(c2, .4)] * 3 + [(tipc, .4)])


@prop('deepPram')
def deep_pram(n):
    """a coach built pram, hood up, five to a bed. None of them will be told"""
    b = Bag(n); R = random.Random(n); PL, PD, CR, HD, HL, LN = ('#96486E', .5), ('#6A2F52', .45), ('#F6E6C6', .4), ('#35506E', .3), ('#4C6E8C', .3), ('#E9D2C2', .1); S = 18
    prof = [(.42, .20, .54), (.60, .27, .60), (.74, .345, .80), (.78, .375, .90), (.79, .38, .905), (.80, .39, .96), (.805, .392, .965), (.82, .405, 1.02), (.80, .39, 1.055), (.745, .335, 1.04), (.70, .30, .86)]
    curve = lambda x: .13 * (abs(x) / .8) ** 2.4; b.loft([[Vector((x, y, z + curve(x) * sm(.5, 1.0, z))) for x, y in hull_ring(hx, hy, 2.5, S)] for hx, hy, z in prof], [PD, PD, PL, PL, CR, CR, PL, PL, lt(PL, .2), PD, ('#4A2440', .1)], Vector((0, 0, .53)), Vector((0, 0, .86)), cb=('#4A2440', .1))
    # the hood: four folds, a cream bow in front, a pale lining
    o_ = Vector((-.20, 0, 1.10)); RH, hy = .74, .40; dr = lambda f: Vector((-math.cos(f), 0, math.sin(f))); hp = lambda f, a, k=1.0: o_ + dr(f) * RH * k * max(.0, math.sin(a)) ** .72 + Y * hy * k * math.copysign(abs(math.cos(a)) ** .72, math.cos(a)); NA = 8; fs = []
    for i in range(4): f0, f1 = -.02 + i * .50, -.02 + (i + 1) * .50; fs += [(f0, 1.0, HL), (f0 + .06, 1.012, HD), ((f0 + f1) / 2, .955, HD)]
    fs.append((1.98, 1.0, HL)); b.loft([[hp(f, math.pi * j / NA, k) for j in range(NA + 1)] for f, k, _ in fs], [c for *_, c in fs], closed=False); b.loft([[hp(f, math.pi * j / NA, .93) for j in range(NA, -1, -1)] for f in (-.02, .65, 1.3, 1.98)], [LN, LN, LN, LN], closed=False)
    b.tube([hp(1.99, math.pi * j / NA, .985) for j in range(NA + 1)], .040, CR, seg=5, per=1, tip=.2)
    b.dome(o_ + Y * -(hy + .01), (0, -1, 0), .075, .045, BRASS, seg=8, wob=0); q0, q1 = o_ - Y * (hy + .025), hp(1.55, math.pi * .93, 1.03); b.tube([q0, q0.lerp(q1, .5) + Vector((.10, -.03, .02)), q1], .022, BRASS, seg=4, per=1, caps=(0, 0))
    b.tube([(.74, -.30, 1.12), (.98, -.32, 1.26), (1.12, -.32, 1.42), (1.15, 0, 1.44), (1.12, .32, 1.42), (.98, .32, 1.26), (.74, .30, 1.12)], [.034, .032, .032, .050, .032, .032, .034], lambda t: CR if .38 < t < .62 else BRASS, seg=5, per=1, caps=(0, 0))
    for s in (-1, 1):       # springs and wheels
        b.tube([(-.62, s * .34, .36), (-.70, s * .34, .52), (-.48, s * .32, .60), (0, s * .30, .50), (.48, s * .32, .60), (.70, s * .34, .52), (.62, s * .34, .36)], [.030, .032, .034, .036, .034, .032, .030], BRASS, seg=4, per=1, caps=(0, 0))
        for x in (-.60, .60):
            r = .37; c = Vector((x, s * .43, .36)); m = 11 if s < 0 else 8; P = [c + Vector((r * math.cos(TAU * i / m), 0, r * math.sin(TAU * i / m))) for i in range(m + 1)]; b.tube(P, .048, ('#F3E2C0', .3) if s < 0 else ('#BFAE92', .2), seg=4, per=1, up=Y, caps=(0, 0))
            if s < 0: [b.tube([c + Vector((k * r * .95 * math.cos(a), 0, k * r * .95 * math.sin(a))) for k in (-1, 1)], .021, ('#C24A30', .4), seg=3, per=1, caps=(0, 0)) for a in (.2, .985, 1.77, 2.555)]
            b.dome(c + Y * s * .03, (0, s, 0), .068, .055, BRASS, seg=6, wob=.03)
    for x in (-.60, .60): b.tube([(x, -.42, .36), (x, .42, .36)], .030, BRASS, seg=4, per=1, caps=(0, 0))
    M, D = (.03, .075, -.42), (0, .0, -.08); lay(b, 0, D, M); crook(b, .013, 1.2); aged(b, silt=.38, foot=.42, z1=.55, pink=.12); o = done(b); sk = Skin(o); g = Bag(n + 'g'); Mm = Euler(M).to_matrix(); q = lambda x, y, z: Mm @ Vector((x, y, z)) + Vector(D)
    U_ = [('#6A3A88', '#9E62BC', '#E6C6F0'), ('#C24E70', '#EC8AA0', '#FFE2DC'), ('#5E7E3A', '#9CC060', '#EAF2B4'), ('#8A3E78', '#CC78B4', '#FBDCEC'), ('#D07A34', '#F2AE5E', '#FFEBC0')]
    for i, (x, y, z, r) in enumerate(((.46, .06, 1.05, .235), (.12, -.10, 1.06, .230), (.10, .16, 1.20, .19), (.40, -.18, 1.12, .165), (-.22, .02, 1.12, .20))): urchin(g, q(x, y, z), r, R, *U_[i], n=(Mm @ Vector((.15 * (i - 1), -.5, 1))), k=(25, 25, 17, 19, 17)[i])
    urchin(g, (.98, -.72, .11), .17, R, *U_[3], k=20)       # one is out already
    silt(g, .74, .48, .15, R, drift=2.0, wide=.26, rot=-.42, fill=True); crust(g, sk, (-.62, -.2, 4), -Z, .13, R); crust(g, sk, (.02, -3, .78), Y, .12, R); colony(g, sk, (-.52, -3, .82), Y, .14, 5, R, .08); colony(g, sk, (-.50, -3, 1.50), Y, .14, 4, R, .075); 
    hang(g, sk, (-.80, -3, 1.30), Y, .58, .066, 'gold', R); shoots(g, (-1.02, -.12, .04), 5, .56, .058, ('green', 'teal'), R, .4); return pack(n, [o, done(g)])


@prop('deepBed')
def deep_bed(n):
    """an iron bed. The sea has made up the quilt, one pink patch at a time, and tucked in what it found"""
    b = Bag(n); R = random.Random(n); IR, W_, T_, F_ = ('#2F5A62', .4), .82, 1.12, -1.12
    rod = lambda P, r=.034, s=5: b.tube(P, r, IR, seg=s, per=1, caps=(0, 0))
    for y, h, k in ((T_, 1.55, 5), (F_, 1.02, 5)):
        for x in (-W_, W_): b.tube([(x, y, 0), (x, y, h)], [.060, .054], IR, seg=7, per=1, caps=(0, 0)); bead(b, (x, y, h + .055), Z, .098, BRASS, top=lt(BRASS, .3), h=1.0, seg=8, sink=.7); b.tube([(x, y, h - .12), (x, y, h - .06)], .080, BRASS, seg=7, per=1, tip=.2)
        top = lambda x, y=y, h=h: h - .14 + (.30 if y > 0 else .12) * (1 - (x / W_) ** 2); rod([(x, y, top(x)) for x in (-W_, -.5, -.18, .18, .5, W_)], .044); rod([(-W_, y, .50), (W_, y, .50)], .038)
        for i in range(k): x = W_ * (-1 + 2 * (i + 1) / (k + 1)); rod([(x, y, .50), (x, y, top(x))], .026, 4); bead(b, (x, y - .0, (.50 + top(x)) / 2), Z, .050, BRASS, h=.9, seg=6, sink=.8) if i % 2 == 0 else None
    for s in (-1, 1): bx(b, (s * (W_ - .02), 0, .44), (.07, 2.2, .11), IR, ny=1)
    bx(b, (0, .0, .56), (1.58, 2.14, .24), lambda p: (mix('#F0E2C6', '#D8B890', sm(.2, .8, nz(p, 2, 3))), .1), nx=2, ny=3, bev=.07)
    # pillow, with the dent somebody left
    P = lambda u, v: Vector((.62 * u, .80 + .25 * v, .70 + .15 * (1 - abs(u) ** 3) * (1 - abs(v) ** 3) ** .7)); b.loft([[P(-1 + 2 * i / 6, v) for i in range(7)] for v in (-1, -.6, 0, .6, 1)], [('#D9C6A6', .1), ('#FFF6E4', .1), ('#FFFAEE', .1), ('#FFF6E4', .1), ('#D9C6A6', .1)], closed=False); b.loft([[P(-1 + 2 * i / 6, -1) - Z * .10 + Y * .04 for i in range(7)], [P(-1 + 2 * i / 6, -1) for i in range(7)]], [('#C9B494', .1)] * 2, closed=False)
    # the quilt: puffed patches of coralline, over the edge on both sides, one corner turned back
    NX, NY = 7, 7; PINKS = ['#E08C98', '#F3BDB6', '#C9647E', '#F8DFD2', '#DE7F94', '#EFA8A8', '#B9567A']; hump = lambda x, y: .15 * math.exp(-(x / .30) ** 2) * sm(-1.05, -.2, y)
    def Q(u, v, h=0.0):
        s = u * 1.20; y = .50 - 1.60 * v; x = max(-.83, min(.83, s)); over = max(0, abs(s) - .83); z = .70 + hump(x, y) - .02 * abs(x) - over * 1.0 + .015 * math.sin(v * 17 + u * 3); return Vector((x + math.copysign(.02 + .10 * over, s) * (over > 0), y, z)) + (Vector((math.copysign(1, s), 0, .15)) if over > .02 else Z) * h
    for i in range(NX):
        for j in range(NY):
            if (i, j) == (NX - 1, 0): continue
            u0, u1, v0, v1 = -1 + 2 * i / NX, -1 + 2 * (i + 1) / NX, j / NY, (j + 1) / NY; e, f = (u1 - u0) * .17, (v1 - v0) * .17; c = PINKS[(i * 3 + j * 2 + R.randrange(2)) % 7]; h = R.uniform(.045, .070); A_ = [Q(u, v) for u, v in ((u0, v0), (u0, v1), (u1, v1), (u1, v0))]; B_ = [Q(u, v, h * .9) for u, v in ((u0 + e, v0 + f), (u0 + e, v1 - f), (u1 - e, v1 - f), (u1 - e, v0 + f))]
            m = Q((u0 + u1) / 2, (v0 + v1) / 2, h * 1.3); b.add(A_ + B_ + [m], [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)] + [(4 + k, 4 + (k + 1) % 4, 8) for k in range(4)], [(mix(c, '#5A2438', .55), .2)] * 4 + [(c, .25)] * 4 + [(mix(c, '#FFF0E4', .30), .25)])
    b.tube([Q(-1 + 2 * i / 7, -.015, .035) for i in range(7)], .062, ('#FFF3E0', .1), seg=5, per=1, tip=.5)       # the sheet, folded over
    # who is in it
    i0 = len(b.V); BR, BL = ('#C98E4C', .1), ('#EBC48C', .1); bead(b, (0, 0, 0), (0, -.35, 1), .225, BR, top=lt(BR, .2), h=.86, seg=11, sink=.55); bead(b, (0, -.165, .065), (0, -.75, .6), .105, BL, h=.85, seg=8); b.dome((0, -.250, .130), (0, -.7, .7), .036, .030, (INK, .6), seg=6, sink=0)
    for s in (-1, 1): bead(b, (s * .185, .06, .11), (s * .5, -.35, .9), .092, BR, top=BL, h=.62, seg=8); b.dome((s * .088, -.120, .165), (s * .25, -.6, .8), .030, .022, ('#17130F', 1), seg=6, sink=0)
    b.tube([(-.035, -.255, .085), (0, -.262, .068), (.035, -.255, .085)], .010, (INK, .2), seg=3, per=1)
    lay(b, i0, (.0, .66, .86), (.30, .10, .10)); [bead(b, (s * .22, .455, .80), (s * .2, -.3, 1), .095, BR, top=BL, h=.75, seg=8, sq=1.2, spin=0) for s in (-1, 1)]
    M, D = (-.02, .045, .05), (0, .10, -.07); lay(b, 0, D, M); crook(b, .013, 1.1); aged(b, silt=.10, foot=.35, z1=.45); o = done(b); sk = Skin(o); g = Bag(n + 'g')
    silt(g, .84, 1.14, .13, R, at=(0, .10), drift=2.0, wide=.22, p=5, fill=True); colony(g, sk, (-.86, -3, .62), Y, .10, 4, R, .075); colony(g, sk, (.42, -.62, 4), -Z, .18, 5, R, .085); colony(g, sk, (-.60, .02, 4), -Z, .12, 4, R, .07); colony(g, sk, (.50, 1.0, 4), -Z, .10, 3, R, .06)
    t = Vector((-.45, 1.15, 1.62)); [blade(g, [t + X * x, t + Vector((x, -.13, .0)), t + Vector((x - .03, -.18, -.28)), t + Vector((x, -.16, -l))], [.038, .066, .070, .034], kd, up=(0, -1, .5), per=1, t0=.1) for x, l, kd in ((-.06, .62, 'olive'),)]; pipes(g, (1.02, -.86, .05), 1.15, R)
    return pack(n, [o, done(g)])

def hat(b, kind, p, c, band, s=1.0, tilt=(0, 0, 0)):
    """a hat that has been in the window so long it is stone"""
    i0 = len(b.V); c0, c1 = dk(c, .16), lt(c, .30); brim = {'top': .050, 'bowler': .045, 'boater': .0, 'sun': .035, 'bobble': .0}[kind]
    prof = {'top': [(.225, 0), (.240, .028), (.150, .034), (.138, .050), (.140, .110), (.142, .300), (.160, .335)], 'bowler': [(.215, 0), (.230, .032), (.150, .036), (.152, .050), (.158, .105), (.148, .185), (.092, .245)], 'boater': [(.245, 0), (.252, .034), (.152, .038), (.150, .050), (.150, .110), (.150, .160), (.130, .176)],
            'sun': [(.300, .0), (.312, .026), (.170, .048), (.156, .060), (.152, .110), (.128, .180), (.070, .215)], 'bobble': [(.165, 0), (.188, .040), (.178, .100), (.158, .112), (.156, .150), (.128, .230), (.060, .290)]}[kind]
    m = lambda a, i, r, z: (r, z + (brim * (math.cos(a) ** 2 if kind != 'sun' else .5 + .5 * math.sin(3 * a)) if i < 2 else 0)); cols = [c0, c, c, band, band, c, c1] if kind != 'bobble' else [c0, band, band, c0, c, c, c1]
    turn(b, prof, cols, S=9, top=prof[-1][1] + .012, mod=m)
    if kind == 'bobble': bead(b, (0, 0, .30), Z, .072, band, h=1.0, seg=6, sink=.4)
    if kind == 'sun': b.dome((-.06, -.150, .085), (-.3, -1, .3), .062, .040, band, seg=5)
    return lay(b, i0, p, tilt, s)


@prop('deepShop')
def deep_shop(n):
    """the hatter's. The awning has gone to stone and so has the spring collection"""
    b = Bag(n); R = random.Random(n); TE, TD, MU, CR, RU, DK = ('#3F8580', .4), ('#2B5E60', .4), ('#E0AC46', .4), ('#F1E3C4', .4), ('#BC4E34', .25), ('#33293A', .1); st = tide(WALLC, R, .35)
    for s in (-1, 1):       # the party walls, ragged where the rest of the terrace was
        for i, (z, h, d) in enumerate(((.38, .80, .86), (1.14, .74, .80), (1.86, .74, .70))): bx(b, (s * (1.47 + .03 * (i % 2)), .10 + (.86 - d) * .4, z), (.26, d, h), st, bev=.05, jit=.03)
    bx(b, (0, .45, 1.10), (2.80, .12, 2.10), ('#4A4258', .1), bev=.03); bx(b, (0, .12, 2.28), (2.92, .74, .20), st, nx=4, bev=.05, jit=.02); bx(b, (-.98, .16, 2.44), (.60, .50, .24), st, rot=(0, .04, .06), bev=.07, jit=.04); cube(b, (.62, .22, 2.42), (.44, .40, .18), st, rot=(0, -.05, -.1), jit=.05, bottom=False)
    bx(b, (0, -.28, .26), (2.72, .20, .54), TE, bev=.03); f = on((0, -.38, .27))
    for x in (-.88, 0, .88): plate(b, lift(f, x), rect(.76, .34), .035, TD, bev=.03); plate(b, lift(f, x, 0, .030), [(0, -.11), (.24, 0), (0, .11), (-.24, 0)], .03, MU, bev=.025)
    bx(b, (0, -.08, .575), (2.78, .88, .10), CR, nx=3, bev=.03, under=True)                       # the sill the hats stand on
    for s in (-1, 1): bx(b, (s * 1.33, -.30, 1.14), (.20, .22, 2.24), MU, bev=.04); bx(b, (s * 1.33, -.32, .10), (.26, .28, .20), TD); bx(b, (s * 1.33, -.33, 1.93), (.27, .28, .13), CR, bev=.04, under=True)
    bx(b, (0, -.27, 2.11), (2.92, .20, .30), TE, nx=3, bev=.04, under=True); bx(b, (0, -.31, 2.30), (3.06, .34, .11), CR, nx=2, bev=.04, under=True)
    bx(b, (-1.00, -.28, 1.66), (.48, .07, .07), CR, rot=(0, .03, 0)); bx(b, (-.77, -.28, 1.80), (.07, .07, .32), CR)        # what is left of the glazing bars
    N = 7; w = 2.66 / N; A1, A2 = lambda p: (mix('#C25A3C', '#8E7468', .25 + .5 * nz(p, 2.2, 5)), .12), lambda p: (mix('#EFE2C6', '#B5AC9C', .20 + .5 * nz(p, 2.2, 6)), .12)
    for i in range(N):
        x = -1.33 + w * (i + .5); j = R.uniform(-.02, .02); rows = []
        for y, z, k in ((-.34, 2.24, 1), (-.60, 2.14 + j, 1), (-.84, 2.00 + j, 1), (-.895, 1.91 + j, .98), (-.905, 1.84 + j, .60)):
            t = Vector((0, -.10, .13)).normalized() * .085 if y > -.89 else Vector((0, -.09, 0)); q = Vector((x, y, z)); e = X * w * .5 * k; rows.append([q - e, q + e, q + e + t, q - e + t])
        c = (A1, A2)[i % 2]; b.loft(rows, [[c(q) if m > 1 else dk(c(q), .35) for m, q in enumerate(r)] for r in rows], None, Vector((x, -.945, 1.815 + j)), cb=c(rows[-1][2]))
    for s in (-1, 1): b.tube([(s * 1.30, -.42, 1.62), (s * 1.30, -.84, 2.00)], .030, IRON, seg=4, per=1)
    S1, S2, S3 = ('#CFCBC2', .1), ('#DDD2BE', .1), ('#B4BAC0', .1)
    H_ = (('bowler', -1.02, -.20, .0, S3, '#A06A62', (.05, .06, .3)), ('sun', -.50, -.16, .20, S2, '#E09A92', (.22, -.04, .2)), ('top', .02, -.18, .0, S1, '#8E6E96', (-.03, -.05, -.2)), ('boater', .53, -.12, .24, S2, '#C8684C', (.30, .05, .1)), ('bobble', 1.02, -.20, .0, S1, '#7FB0A4', (.05, .10, 0)))
    for k, x, y, z, c, bd, t in H_:
        if z: turn(b, [(.13, .62), (.12, .65), (.035, .68), (.035, .63 + z)], ('#8A6038', .3), S=7, c=(x, y, 0))
        hat(b, k, (x, y - .06, .625 + z), c, (bd, .1), 1.22, t)
    lay(b, 0, (0, .10, -.05), (.0, .022, .0)); crook(b, .014, 1.0); aged(b, silt=.34, foot=.40, z1=.8, pink=.12); o = done(b); sk = Skin(o); g = Bag(n + 'g')
    silt(g, 1.56, .42, .22, R, at=(0, .10), drift=-2.3, wide=.26, p=5); dust(g, sk, (-.30, .20, 4), .40, R, sq=(1, .6), spin=0); crust(g, sk, (-.58, -.52, 4), -Z, .13, R, k=1); crust(g, sk, (1.36, -3, 1.18), Y, .12, R)
    colony(g, sk, (-1.34, -3, .62), Y, .15, 4, R, .09); colony(g, sk, (.42, -3, .20), Y, .16, 3, R, .085); colony(g, sk, (1.18, -.52, 4), -Z, .15, 4, R, .08)
    hang(g, sk, (-1.36, -3, 2.32), Y, .95, .080, ('gold', 'olive'), R, k=2, out=.10); hang(g, sk, (1.38, -3, 2.32), Y, .62, .075, 'olive', R, out=.08)
    shoots(g, (1.66, -.40, .05), 4, .72, .066, ('green', 'teal'), R, .32); fingers(g, (-1.62, -.46, .06), 1.0, R, k=4); return pack(n, [o, done(g)])


@prop('deepSign')
def deep_sign(n):
    """the tea room's sign. The kettle is always just about to boil"""
    b = Bag(n); R = random.Random(n); IR, IL = ('#2C545C', .4), ('#4A8482', .4); MU = ('#F0BC4A', .5)
    turn(b, [(.30, 0), (.30, .13), (.20, .20), (.125, .30), (.10, .42), (.135, .47), (.135, .53), (.088, .58), (.072, 1.5), (.066, 2.42), (.105, 2.48), (.105, 2.55), (.066, 2.60), (.066, 2.78)], [IR, IR, IR, IR, IR, IL, IL, IR, IR, IR, IL, IL, IR, IR], S=9); bead(b, (0, 0, 2.83), Z, .115, BRASS, h=1.1, seg=8, sink=.6); b.tube([(0, 0, 2.92), (0, 0, 3.06)], [.05, .02], BRASS, seg=5, per=1, tip=.8)
    b.tube([(.05, 0, 2.52), (.70, 0, 2.55), (1.18, 0, 2.52), (1.36, 0, 2.60), (1.34, 0, 2.74), (1.22, 0, 2.74), (1.20, 0, 2.66)], [.052, .050, .046, .044, .040, .036, .034], IR, seg=6, per=1, tip=.4)
    b.tube([(.06, 0, 2.10), (.24, 0, 2.18), (.40, 0, 2.38), (.38, 0, 2.52)], .036, IL, seg=4, per=2, caps=(0, 0)); b.tube([(-.05, 0, 2.52), (-.30, 0, 2.54), (-.42, 0, 2.44), (-.36, 0, 2.33), (-.26, 0, 2.38)], [.046, .042, .038, .034, .030], IR, seg=5, per=1, tip=.4)
    i0 = len(b.V); W_, H_ = .60, .50; P = soft([(-W_, -.34), (-.34, -H_), (.34, -H_), (W_, -.34), (W_, .32), (.30, .40), (0, H_), (-.30, .40), (-W_, .32)], 2); f = on((0, -.055, 0))
    plate(b, f, P, .11, ('#E9D8B4', .3), bev=.03, back=True); plate(b, lift(f, w=.095), [(u * .87, v * .86) for u, v in P], .030, ('#2F7F86', .4), bev=.015)
    F = lift(f, -.02, -.10, .115); press(b, F, disc(.215, 12, .86), .055, MU, puff=.045); plate(b, F, [(-.12, -.21), (.12, -.21), (.14, -.165), (-.14, -.165)], .06, dk(MU, .15), bev=.012)
    plate(b, F, [(-.13, .155), (.13, .155), (.09, .215), (-.09, .215)], .060, dk(MU, .12), bev=.012); b.dome(F(0, .235, .03), f(0, 0, 1) - f(0, 0, 0), .042, .045, MU, seg=6, sink=0)
    b.tube([F(-.17, -.04, .03), F(-.29, .02, .035), F(-.325, .14, .035), F(-.39, .17, .03)], [.062, .046, .036, .042], MU, seg=5, per=1, tip=.2); b.tube([F(.17, .12, .03), F(.32, .11, .035), F(.33, -.05, .035), F(.19, -.10, .03)], [.032, .036, .034, .030], MU, seg=4, per=2, caps=(0, 0))
    for x, l in ((-.40, .0), (-.29, .05)): b.tube([F(x, .22 + l, .02), F(x + .040, .29 + l, .025), F(x - .015, .37 + l, .025), F(x + .030, .46 + l, .02)], [.020, .027, .024, .010], ('#FBF1DA', .2), seg=4, per=2)
    lay(b, i0, (.72, .0, 1.80), (-.05, -.075, .10))
    for x, z in ((.36, 2.29), (1.06, 2.24)):          # three links each
        for i in range(3): t = Vector((x, 0, 2.50 - (2.50 - z) * (i + .5) / 3 - .01)); u = X if i % 2 else Y; b.tube([t + (u * math.cos(a) * .042 + Z * math.sin(a) * .068) for a in [TAU * k / 6 for k in range(7)]], .017, BRASS, seg=3, per=1, up=u.cross(Z), caps=(0, 0))
    lay(b, 0, (-.42, .02, -.05), (.0, .055, .0)); crook(b, .012, 1.1); aged(b, silt=.40, foot=.40, z1=1.1, pink=.18); o = done(b); sk = Skin(o); g = Bag(n + 'g')
    silt(g, .24, .24, .24, R, at=(-.42, .02), drift=.6, wide=.36, S=16, p=2); colony(g, sk, (-.42, -3, .50), Y, .10, 4, R, .085); colony(g, sk, (-.34, -3, 1.30), Y, .06, 3, R, .065); colony(g, sk, (.76, -3, 1.42), Y, .10, 4, R, .065); colony(g, sk, (.40, -3, 2.52), Y, .10, 3, R, .06)
    crust(g, sk, (.78, -3, 2.10), Y, .10, R); crust(g, sk, (-.36, -3, .90), Y, .07, R); crust(g, sk, (.0, -3, 1.60), Y, .08, R)
    t = Vector((-.62, .0, 2.50)); [blade(g, [t + X * x + Z * .05, t + Vector((x - .02, -.09, .03)), t + Vector((x - .06, -.12, -.35 * l)), t + Vector((x + .03, -.10, -l))], [.035, .068, .075, .032], kd, up=(0, -1, .4), per=1, t0=.1) for x, l, kd in ((-.05, .92, 'gold'), (.10, .60, 'olive'))]
    t = Vector((.86, 0, 2.60)); blade(g, [t + Y * .06 - Z * .02, t + Vector((.03, -.08, .02)), t + Vector((.07, -.11, -.16)), t + Vector((.05, -.10, -.42))], [.03, .058, .060, .028], 'wine', up=(0, -1, .4), per=1, t0=.1)
    shoots(g, (-.78, -.30, .05), 6, .74, .062, ('green', 'teal'), R, .34); anem(g, Vector((-.10, -.34, .06)), (.1, -.2, 1), .12, R, k=9); return pack(n, [o, done(g)])


@prop('deepStair')
def deep_stair(n):
    """five steps up to where a door was. Somebody left their boots outside it"""
    b = Bag(n); R = random.Random(n); W_, RI, RU = 1.66, .275, .37; IR, IL = ('#2C545C', .4), ('#4A8482', .4); pal = ['#B8A98E', '#A79C8C', '#C2B294', '#A09A90']
    yf = lambda i: -.98 + RU * i; st = lambda c: (lambda p: (mix(mix(c, '#8A8378', .3 + .6 * nz(p, 1.7, 3)), '#EADFC6', .28 * sm(.1, .4, nz(p, 3.1, 8))), .12))
    for i in range(5):
        z = RI * (i + 1); y0 = yf(i); d = .98 - y0; c = st(pal[i % 4]); w = W_ - (.10 if i == 4 else 0)
        bx(b, (R.uniform(-.015, .015), y0 + .10 + (d - .10) / 2 + .03, z - RI / 2 - .02), (w - .06, d - .06, RI + .03), st('#A3988A'), bev=.03, jit=.012)
        bx(b, (R.uniform(-.02, .02) - .04 * (i == 4), y0 + .22, z - .045), (w, .46, .11), lambda p, c=c, y0=y0: (mix(c(p)[0], '#6E6A62', .35 * math.exp(-((p.x / .30) ** 2)) * sm(y0 + .3, y0, p.y)), .14), rot=(0, R.uniform(-.012, .012), R.uniform(-.015, .015)), nx=4, bev=.035, jit=.012, under=True)
    cube(b, (-.50, 1.02, .58), (.55, .22, 1.10), st(pal[1]), jit=.06, bottom=False); cube(b, (.36, 1.04, .40), (.60, .26, .78), st(pal[0]), jit=.06, bottom=False)
    cp = []            # a stair carpet, rods and all: this was indoors once
    for i in range(5): y0, z = yf(i) - .035, RI * (i + 1) + .018; cp += [(y0, z - RI + .03), (y0 - .008, z - .02), (y0 + .03, z + .006)] + ([(.60, z + .006), (.74, z + .012)] if i == 4 else [])
    PC, MC = ('#A23E50', .1), ('#EBC070', .1); cw_ = lambda k, i: .36 + .010 * math.sin(i * 1.9 + k); b.loft([[Vector((-cw_(0, i), y + .012, z - .016)), Vector((-.295, y, z + .002)), Vector((-.250, y, z + .004)), Vector((.250, y, z + .004)), Vector((.295, y, z + .002)), Vector((cw_(2, i), y + .012, z - .016))] for i, (y, z) in enumerate(cp)], [[dk(PC, .2), MC, PC, PC, MC, dk(PC, .2)]] * len(cp), closed=False)
    for i in range(1, 5): b.tube([(-.43, yf(i) - .06, RI * i + .045), (.43, yf(i) - .06, RI * i + .045)], .022, BRASS, seg=4, per=1, tip=.8)
    q = lambda i, h: Vector((.72, yf(i) + .20, RI * (i + 1) + h)); T = [q(0, .80), q(1, .80), q(2, .80), q(3, .80), q(4, .80)]
    for i in range(5): b.tube([q(i, -.02), q(i, .80)], [.036, .030], IR, seg=5, per=1, caps=(0, 0)); bead(b, q(i, .36), Z, .055, BRASS, h=.9, seg=5, sink=.8); b.dome(q(i, 0), Z, .075, .05, IR, seg=5)
    b.tube([q(0, .42) + Vector((0, -.20, 0)), q(0, .36) + Vector((0, -.30, .06)), q(0, .54) + Vector((0, -.38, .06)), q(0, .74) + Vector((0, -.22, .02))] + T + [q(4, .84) + Vector((0, .22, .10)), q(4, .74) + Vector((.03, .38, .06))], [.030, .040, .046, .050, .052, .052, .052, .052, .052, .048, .034], IL, seg=6, per=1, tip=.4)
    lay(b, 0, (0, .0, -.05), (.012, -.035, .0)); crook(b, .014, 1.0); aged(b, silt=.36, foot=.45, z1=.9, pink=.12); o = done(b); sk = Skin(o); g = Bag(n + 'g')
    # the boots: toes to the door, one fallen in toward the other
    YB, SO = ('#F2BE3E', .7), ('#A8432E', .4)
    for s, yaw, lean in ((-1, .16, .0), (1, -.34, .05)):
        i0 = len(g.V); rg = lambda c, rx, ry, m=8: [Vector((c[0] + rx * math.cos(TAU * j / m), c[1] + ry * math.sin(TAU * j / m), c[2] + (c[3] if len(c) > 3 else 0) * math.sin(TAU * j / m))) for j in range(m)]
        g.loft([rg((0, .0, 0), .088, .175), rg((0, 0, .035), .092, .182), rg((0, .0, .042), .082, .165), rg((0, .01, .10), .082, .150), rg((0, -.05, .175, -.03), .076, .095), rg((0, -.075, .26), .080, .084), rg((0, -.08, .40), .092, .094), rg((0, -.08, .405), .102, .104), rg((0, -.08, .455), .102, .104), rg((0, -.08, .455), .076, .078), rg((0, -.08, .36), .070, .072)], [SO, SO, YB, YB, YB, YB, YB, SO, SO, ('#8E5A28', .2), ('#3A2A20', .1)], None, Vector((0, -.08, .34)), cb=('#2A1E1A', .1)); lay(g, i0, sk.down(-.02 + s * .135, .66)[0] - Z * .01, (lean, 0, yaw + .2), 1.22)
        top = sk.down(-.02 + s * .135, .66)[0] + Vector((0, -.09, .50)); anem(g, top + Vector((.02, 0, -.05)), (.1, -.35, 1), .098, R, k=8, l=1.15) if s > 0 else shoots(g, top - Z * .08, 5, .50, .046, ('green', 'teal'), R, .42)
    silt(g, W_ / 2, .98, .16, R, drift=-1.2, wide=.26, p=5); dust(g, sk, (-.44, yf(1) + .20, 4), .30, R, sq=(1, .34), spin=0)
    crust(g, sk, (-.56, yf(2) + .16, 4), -Z, .12, R, sq=(1, .7), k=1); crust(g, sk, (.44, yf(3) + .14, 4), -Z, .12, R, sq=(1, .7), k=1); colony(g, sk, (-.62, -3, .40), Y, .14, 3, R, .08); colony(g, sk, (.46, -3, .16), Y, .12, 4, R, .08)
    t = q(3, .84) + Vector((-.05, 0, -.05)); [blade(g, [t + Y * y, t + Vector((-.10, y, .0)), t + Vector((-.13, y - .04, -.26)), t + Vector((-.11, y + .02, -l))], [.034, .064, .068, .030], kd, up=(-1, -.3, .4), per=1, t0=.1) for y, l, kd in ((-.06, .62, 'gold'),)]
    pipes(g, (-1.0, -.62, .05), .95, R, k=3); return pack(n, [o, done(g)])


@prop('deepClock')
def deep_clock(n):
    """the face of the clock from the square. It stopped; the snail did not, and is about as fast"""
    b = Bag(n); R = random.Random(n); IR, IL, FA = ('#2F6A6C', .4), ('#4E8E88', .4), '#FFF4DA'; ax = Vector((-.10, -math.cos(.70), math.sin(.70))).normalized(); r = .74; S = 22; ROLL = .42; c = Vector((0, -.02, .56)); u, v, w = frame(ax); v = (Z - w * w.z).normalized(); u = v.cross(w); at = lambda a, q, z: c + (u * math.sin(a + ROLL) + v * math.cos(a + ROLL)) * q + w * z      # a: clock angle, clockwise from its own twelve
    rg = lambda q, z: [at(-TAU * j / S, q, z) for j in range(S)]
    b.loft([rg(.40, -.36), rg(.60, -.30), rg(.76, -.16), rg(.80, .0), rg(.80, .10), rg(.86, .13), rg(.86, .21), rg(.80, .25)], [IR, IR, IR, IR, IR, IL, IL, IL], c - w * .40); b.loft([rg(.80, .235), rg(.775, .285), rg(.725, .285), rg(.705, .20)], [BRASS, lt(BRASS, .15), BRASS, dk(BRASS, .3)])
    a0, a1 = .55, 3.55                    # where the snail has been
    def fc(a, q): d = (a - a0) % TAU; on_ = d < a1 - a0 and .335 < q < .622; k = .5 + .7 * nz((q * math.sin(a), q * math.cos(a), 0), 2.4, 5); return (mix(FA, '#7F9455', .62 + .26 * k), .12) if not on_ else ('#FFF8E6', .5)
    m = 32; rows = [[(at(-TAU * j / m, q, .20 + .02 * (1 - q / r)), fc((-TAU * j / m) % TAU, q)) for j in range(m)] for q in (.715, .625, .620, .340, .333)]; b.loft([[p for p, _ in x] for x in rows], [[k for _, k in x] for x in rows], None, c + w * .225, cb=fc(0, 0))
    for i in range(12):
        a = TAU * i / 12; big = i % 3 == 0; l = lift(on(at(a, .635, .20), ax), r=0); f = lambda p, q, z, a=a: at(a, .635 + q, .205 + z) + (u * math.cos(a + ROLL) - v * math.sin(a + ROLL)) * p
        if i == 5: continue               # one has dropped off
        plate(b, f, [(-.032, -.055), (.032, -.055), (.032, .055), (-.032, .055)] if big else [(-.018, -.032), (.018, -.032), (.018, .032), (-.018, .032)], .035, ('#3A4A52', .4), bev=.010)
    for a, l, k in ((-1.02, .36, .046), (.62, .54, .034)):
        f = lambda p, q, z, a=a: at(a, q, .215 + z) + (u * math.cos(a + ROLL) - v * math.sin(a + ROLL)) * p; plate(b, f, [(-k, -.10), (k, -.10), (k * .8, l * .62), (k * 1.9, l * .66), (0, l), (-k * 1.9, l * .66), (-k * .8, l * .62)], .035, ('#2B3238', .5), bev=.010, w0=.03 if l > .4 else .0)
    b.dome(c + w * .24, w, .060, .065, BRASS, seg=8, wob=0)
    # its crown, and the neck it stood on, snapped
    b.dome(at(0, .84, .06), at(0, 1, 0) - c, .17, .12, IL, seg=8, wob=0); bead(b, at(0, .98, .06), at(0, 1, 0) - c, .085, BRASS, h=1.1, seg=8, sink=.4)
    d = at(math.pi, 1, 0) - c; p = at(math.pi, .80, .02); q = p + d * .30; e, f_, _ = frame(d); ring_ = lambda o, k: [o + (e * math.cos(TAU * j / 9) + f_ * math.sin(TAU * j / 9)) * k for j in range(9)]; b.loft([ring_(p - d * .05, .20), ring_(p + d * .06, .20), ring_(p + d * .10, .12), ring_(p + d * .26, .11)], [IL, IL, IR, IR])
    for s in (-1, 1):          # scrolls either side of the crown
        g_ = lambda a, q, z=.05: at(s * a, q, z); b.tube([g_(.30, .86), g_(.42, 1.00), g_(.60, .98), g_(.60, .88), g_(.50, .90)], [.040, .040, .036, .032, .028], IL, seg=4, per=1, tip=.3)
    crook(b, .008, 1.6); aged(b, silt=.22, foot=.40, z1=.55, pink=.20); o = done(b); sk = Skin(o); g = Bag(n + 'g')
    # the snail, on time
    a = a1 + .10; p = at(a, .475, .218); fw = u * math.cos(a + ROLL) - v * math.sin(a + ROLL); sd = w.cross(fw); BO = ('#F0C99A', .5); i0 = len(g.V)
    g.tube([p - fw * .16 + w * .012, p - fw * .02 + w * .035, p + fw * .12 + w * .035, p + fw * .175 + w * .055], [.030, .056, .054, .040], BO, seg=6, per=1, flat=.62, up=w, tip=.7); [g.tube([p + fw * .17 + w * .075 + sd * k * .02, p + fw * .22 + w * .15 + sd * k * .045], [.013, .017], BO, seg=4, per=1, caps=(0, 1)) for k in (-1, 1)]
    h = p - fw * .045 + w * .115; ang = [i * .80 for i in range(12)]; g.tube([h + (fw * math.cos(t_) * -1 + w * math.sin(t_)) * (.105 * (1 - i / 13)) + sd * (.050 * i / 11 - .01) * -1 for i, t_ in enumerate(ang)], [.030, .072, .078, .074, .070, .062, .056, .050, .044, .038, .032, .022], lambda t_: (mix('#C2522F', '#F4C46A', .5 + .5 * math.cos(t_ * 34)), .6), seg=5, per=1, up=sd, tip=.5)
    silt(g, .66, .34, .30, R, at=(.0, .06), drift=.3, wide=.34, p=2.4); bead(g, (.10, -.56, .0), (0, -.3, 1), .40, (mix(SILT, SILTD, .30), .08), top=(SILT, .08), h=.58, seg=12, sq=.62, spin=.1, sink=.1)
    colony(g, sk, at(4.4, .83, .6), -w, .13, 6, R, .085); colony(g, sk, at(1.0, .83, .6), -w, .09, 4, R, .07); crust(g, sk, at(5.55, .82, .6), -w, .10, R); crust(g, sk, at(5.0, .60, .6), -w, .10, R); crust(g, sk, at(.10, .3, -.3) + Z * 2, -Z, .14, R)
    t = at(.42, .88, .12); [blade(g, [t + u * x - w * .08, t + u * x + w * .10 + v * .03, t + u * (x + .10) + w * .18 - v * .20, t + u * (x + .16) + w * .16 - v * l], [.034, .064, .068, .030], kd, up=w, per=1, t0=.1) for x, l, kd in ((.0, .56, 'wine'),)]
    shoots(g, (-.92, -.22, .06), 6, .74, .062, ('green', 'teal'), R, .36); fingers(g, (.92, -.36, .06), .95, R); return pack(n, [o, done(g)])

def purse(b, p, d, n, l, R, c=('#7A3A12', '#C46A1A', '#F9AE40')):
    """a mermaid's purse: a horny little pillow with a curl at every corner. It hangs from p along d and shows its face to n"""
    p, d = Vector(p), Vector(d).normalized(); n = (Vector(n) - d * Vector(n).dot(d)).normalized(); s = d.cross(n); f = lambda u, v, z: p + s * u * l * .30 + d * (l * (.52 + v * .40)) + n * z * l; P = [(-.86, -.92), (0, -.84), (.86, -.92), (1.02, 0), (.86, .92), (0, .84), (-.86, .92), (-1.02, 0)]
    b.loft([[f(u, v, -.02) for u, v in P], [f(u * .90, v * .92, .09) for u, v in P], [f(u * .50, v * .60, .19) for u, v in P]], [(c[0], .7), (c[1], .8), (c[2], .85)], None, f(0, 0, .215), cb=('#FFDA8A', .9)); b.loft([[f(u, v, -.02) for u, v in P[::-1]]], [(c[1], .75)], None, f(0, 0, -.14), cb=(c[0], .7))
    for u, v in ((-1, -1), (1, -1), (-1, 1), (1, 1)): b.tube([f(u * .70, v * .80, .03), f(u * 1.00, v * 1.20, .06), f(u * .66, v * 1.46, .14)], [l * .085, l * .048, l * .014], (c[0], .7), seg=3, per=1, caps=(0, 1))


@prop('deepTree')
def deep_tree(n):
    """a plane tree that drowned standing. The dogfish hang their purses on it, so it fruits every spring"""
    b = Bag(n); R = random.Random(n); BK = lambda t: (mix(mix('#6A5668', '#A08C92', sm(.1, .9, t)), '#4A3C4C', .28 * (math.sin(t * 23) * .5 + .5)), .12); W = lambda p: (mix('#7E6876', '#5A4658', .5 + .6 * nz(p, 3.2, 2)), .12)
    for i in range(4):      # an iron grate round the foot, in four slabs, one lifted by a root
        a = math.pi / 2 * i; o = pol(.56, a, .05 + .10 * (i == 3)); bx(b, o, (.24, 1.36, .07), IRON, rot=(0, -.24 * (i == 3), a), bev=.02); [bx(b, o + pol(.0, a, .040) + Vector((-math.sin(a), math.cos(a), 0)) * k * .30, (.15, .11, .02), ('#1C2A30', .1), rot=(0, -.24 * (i == 3), a), bev=.006) for k in (-1.4, 0, 1.4)] if i != 1 else None
    T = [Vector(p) for p in ((0, 0, -.05), (.03, 0, .36), (-.06, .02, .95), (.03, .0, 1.42), (.01, .03, 1.75))]; b.tube(T, [.34, .215, .175, .170, .165], BK, seg=8, per=2, caps=(0, 0), grain=.08)
    for a, l in ((-2.6, .62), (-1.2, .50), (.15, .66), (1.7, .50)): b.tube([pol(.08, a, .30), pol(l * .55, a, .12), pol(l, a + .15, .0)], [.12, .095, .05], BK, seg=5, per=1, caps=(0, 0))
    b.dome((-.09, -.155, 1.12), (0, -1, .1), .085, .02, ('#2A1E2A', .1), seg=7, top=('#1A1220', .1)); b.tube([Vector((-.09, -.150, 1.12)) + Vector((.095 * math.cos(TAU * i / 7), -.02, .12 * math.sin(TAU * i / 7))) for i in range(8)], .030, ('#9A8488', .1), seg=4, per=1, caps=(0, 0))        # a hollow, for whoever wants it
    LIM = [([(-.02, .02, 1.60), (-.42, -.10, 1.98), (-.86, -.20, 2.16), (-1.12, -.24, 2.50)], [.15, .115, .080, .035]), ([(.02, .02, 1.62), (.36, -.12, 2.06), (.80, -.10, 2.24), (1.16, -.20, 2.62)], [.15, .11, .078, .032]), ([(.0, .03, 1.66), (.06, .20, 2.22), (-.10, .26, 2.72), (.04, .20, 3.22)], [.15, .115, .080, .030]), ([(.05, .0, 1.30), (.42, .10, 1.52), (.74, .02, 1.64), (.98, -.10, 1.60)], [.105, .080, .055, .028])]
    for P, r in LIM: b.tube(P, r, lambda t: BK(.35 + .65 * t), seg=6, per=2, caps=(0, 1), grain=.06)
    TW = [((-.62, -.15, 2.06), (-.70, -.26, 2.46), (-.58, -.30, 2.78)), ((-.78, -.19, 2.12), (-1.12, -.14, 2.08), (-1.36, -.24, 2.20)), ((.60, -.11, 2.16), (.56, -.24, 2.54), (.72, -.28, 2.86)), ((.92, -.14, 2.36), (1.22, -.08, 2.32), (1.42, -.16, 2.40)), ((.0, .24, 2.46), (.30, .14, 2.74), (.42, .06, 3.02)), ((-.06, .25, 2.60), (-.36, .12, 2.88), (-.40, .04, 3.12)), ((-.36, -.08, 1.93), (-.54, -.30, 1.86), (-.62, -.44, 1.98))]
    for P in TW: b.tube(P, [.055, .040, .018], lambda t: BK(.6 + .4 * t), seg=4, per=1, caps=(0, 1))
    lay(b, 0, (0, 0, 0), (.02, .03, .0)); crook(b, .022, 1.1); aged(b, silt=.34, foot=.42, z1=.9, pink=.16); o = done(b); sk = Skin(o); g = Bag(n + 'g'); M_ = Euler((.02, .03, 0)).to_matrix(); q = lambda *p: M_ @ Vector(p)
    for (x, y, z), l, t, yw in (((-1.24, -.16, 2.12), .58, -.10, .3), ((-.74, -.16, 2.10), .50, .12, -.2), ((.44, -.12, 2.06), .60, .10, -.3), ((.86, -.10, 2.26), .50, -.12, .2), ((1.30, -.12, 2.34), .54, .06, -.2), ((.34, .12, 2.80), .44, .08, 0), ((-.32, .14, 2.86), .46, -.10, .2)):
        t0 = sk.near(q(x, y, z - .10))[0]; e = t0 + Vector((t * .25, -.045, -.13)); g.tube([t0 + Z * .03, e, e - Z * .05], [.022, .017, .017], ('#8A5216', .6), seg=3, per=1, caps=(0, 0)); purse(g, e, (t, -.04, -1), (yw, -1, .25), l, R)
    for (x, y, z), l, kd, w in (((-.96, -.20, 2.26), .92, 'gold', .070), ((.66, -.12, 2.22), .84, 'olive', .066), ((.92, -.08, 1.62), .60, 'gold', .062)):
        t = sk.near(q(x, y, z + .10))[0]; j = R.choice((-1, 1)) * .10; blade(g, [t + Y * .05 - Z * .02, t + Vector((0, -.08, .02)), t + Vector((j * .3, -.12, -l * .35)), t + Vector((j, -.12, -l * .70)), t + Vector((j * 1.1, -.09, -l))], [w * .5, w * .9, w * 1.1, w, w * .4], kd, up=(0, -1, .3), per=1, t0=.05)
    silt(g, .56, .54, .17, R, drift=.8, wide=.34, S=18, p=5, fill=True); colony(g, sk, (-.10, -3, .50), Y, .16, 5, R, .085); colony(g, sk, (.04, -3, 1.58), Y, .10, 3, R, .07); crust(g, sk, (.05, -3, .80), Y, .11, R); crust(g, sk, (.52, -.16, 4), -Z, .09, R, k=1); shoots(g, (.72, -.52, .05), 5, .58, .060, ('green', 'teal'), R, .36); return pack(n, [o, done(g)])


@prop('deepFount')
def deep_fount(n):
    """the fountain. It has not run for twelve years, and has never looked more like water"""
    b = Bag(n); R = random.Random(n); S = 20; sc = lambda c, k=.4: (lambda p: (mix(mix(c, '#7E7A78', k * (.4 + .8 * nz(p, 2.0, 4))), '#F2E6CC', .25 * sm(.1, .4, nz(p, 3.3, 7))), .12)); A1, A2, A3 = sc('#C4B79C'), sc('#A89E8E'), sc('#8E8882', .3)
    turn(b, [(.87, 0), (.88, .11), (.77, .18), (.80, .42), (.90, .50), (.94, .58), (.90, .66), (.80, .675), (.745, .63), (.72, .46)], [A3, A3, A2, A1, A1, A1, A1, A1, A2, A3], S=S); b.loft([[pol(.73, TAU * j / 12, .50 + .03 * math.sin(j * 2.2)) for j in range(12)], [pol(.38, TAU * j / 12, .555) for j in range(12)]], [(mix(SILT, SILTD, .5), .08), (SILT, .08)], None, Vector((0, 0, .57)), cb=(SILT, .08))
    for i in range(8): a = TAU * (i + .5) / 8 - math.pi / 2; plate(b, on(pol(.785, a, .32), pol(1, a, -.12)), rect(.36, .16), .035, ('#D2C6AC', .12), bev=.025) if math.sin(a) < .5 else None
    turn(b, [(.24, .50), (.23, .60), (.15, .66), (.13, .82), (.17, .88), (.27, .93), (.27, .99), (.18, 1.02)], [A2, A2, A1, A2, A1, A1, A1, A2], S=12, top=1.03)
    # the fish: a round old carver's fish standing on its belly, tail in the air, mouth open. Made facing -Y, then turned to show its side
    i0 = len(b.V); F1, F2, F3 = ('#F6E9CC', .25), ('#7A9E96', .2), ('#C98F78', .2); P = [Vector(p) for p in ((0, -.52, 1.36), (0, -.34, 1.30), (0, -.08, 1.32), (0, .15, 1.50), (0, .17, 1.78), (0, .04, 2.02), (0, .0, 2.16))]; Rr = [.140, .235, .315, .290, .200, .115, .085]; S2 = 12; rings, cols, UP, N_ = [], [], [], 13; cr = lambda A_, t: K._cr(*[A_[max(0, min(6, int(t) + j))] for j in (-1, 0, 1, 2)], t - int(t))
    for i in range(N_ + 1):
        t = i / N_ * 5.998; p, r = cr(P, t), cr(Rr, t); d = (cr(P, min(5.999, t + .06)) - cr(P, max(0, t - .06))).normalized(); up = Vector((0, -d.z, d.y)); UP.append((p, up, r)); sc_ = 3 < i < 12
        rings.append([p + X * math.cos(TAU * j / S2) * r * .80 * (1.05 if sc_ and (i + j) % 2 else 1) - up * math.sin(TAU * j / S2) * r * 1.08 * (1.05 if sc_ and (i + j) % 2 else 1) for j in range(S2)]); cols.append([F1 if not sc_ or (i + j) % 2 else F2 for j in range(S2)])
    b.loft(rings, cols, None, P[-1] + Z * .05)
    m = P[0]; dm = Vector((0, -.95, .31)); um = Vector((0, .31, .95)); mo = lambda k, z: [m + X * math.cos(TAU * j / 10) * k + um * math.sin(TAU * j / 10) * k + dm * z for j in range(10)]; b.loft([mo(.130, -.03), mo(.185, .02), mo(.185, .075), mo(.115, .095), mo(.100, .0)], [F1, F3, lt(F3, .2), F3, ('#5A3A44', .1)], None, m, cb=('#33222C', .1))
    for s in (-1, 1):
        e = Vector((s * .185, -.260, 1.475)); bead(b, e, (s * 1.0, -.35, .45), .092, ('#FFF6E2', .4), h=.8, seg=9, sink=.6); b.dome(e + Vector((s * .060, -.026, .030)), (s, -.45, .4), .044, .024, ('#33404A', .6), seg=7, sink=0, wob=.03)
        b.tube([Vector((s * x, y, z)) for x, y, z in ((.13, .02, 1.60), (.235, -.06, 1.46), (.245, -.09, 1.28), (.15, -.10, 1.10))], [.020, .032, .032, .020], F2, seg=4, per=1)
        f = lambda u, v, z, s=s: (lambda z: Vector((s * (.225 + u * .55 + z * .5), .0 + u * .75, 1.26 + v - u * .10 + z * .3)))(z if s > 0 else .06 - z); plate(b, f, [(0, -.06), (.16, -.16), (.32, -.14), (.27, -.02), (.33, .09), (.18, .12), (.0, .07)], .06, F3, bev=.02, back=True)
    side = lambda u, v, z: Vector((z - .05, u, v)); tl = [(-.07, 2.08), (.07, 2.10), (.20, 2.22), (.36, 2.32), (.48, 2.52), (.24, 2.50), (.02, 2.38), (-.20, 2.54), (-.46, 2.62), (-.36, 2.38), (-.20, 2.22)]; plate(b, side, tl, .10, ('#EAC2A6', .2), bev=.03, back=True)
    top_ = [(p + up * r * .92) for p, up, r in UP[4:12]]; out_ = [(p + up * (r * 1.08 + (.15, .22, .16, .21, .14, .17, .09, .02)[k])) for k, (p, up, r) in enumerate(UP[4:12])]; b.loft([[p - X * .055, o_ - X * .030, o_ + X * .030, p + X * .055] for p, o_ in zip(top_, out_)], [[F3, lt(F3, .3), lt(F3, .3), F3]] * len(top_), closed=False)
    YAW = -.80; lay(b, i0, (0, 0, 0), (0, 0, YAW))
    lay(b, 0, (0, 0, -.05), (.0, .035, .0)); crook(b, .014, 1.2); aged(b, silt=.34, foot=.50, z1=.8, pink=.12); o = done(b); sk = Skin(o); g = Bag(n + 'g'); M_ = Euler((0, .035, 0)).to_matrix(); q = lambda *p: M_ @ Vector(p) - Z * .05
    # the water: pale weed, streaming from its mouth
    WA, WB = ('#8CCFC8', '#CDEFE2', '#FFFFF6'), ('#6DBFC0', '#B4E4DA', '#F6FFF4'); Mz = Matrix.Rotation(YAW, 3, 'Z'); w_ = lambda x, y, z: q(*(Mz @ Vector((x, y, z))))
    for x, y1, z1, kd, w in ((.0, -.80, 1.60, WA, .066), (-.05, -.73, 1.66, WB, .058), (.05, -.72, 1.54, WB, .058)):
        blade(g, [w_(x * .6, -.50, 1.37), w_(x * .9, -.50 + (y1 + .5) * .45, z1 - .03), w_(x * 1.4, y1 + .06, z1 - .06), w_(x * 2.0, y1 - .02, 1.24), w_(x * 3.2, y1 - .04, .92), w_(x * 5.0, y1 - .01, .57)], [w * .7, w, w, w * .95, w * 1.05, w * .8], kd, up=(0, .2, 1), per=1, g=.6)
    for i in range(5): a = i * 1.26; c_ = w_(0, -.66, .57) + pol(.11 + .05 * (i % 2), a); bead(g, c_ - Z * .02, Z, .055 + .018 * (i % 3), ('#F4FBEF', .5), h=.9, seg=6)        # where it lands: a ring of white bubble weed
    for a, r, h in ((.1, .54, .42),): shoots(g, q(*pol(r, a, .55)), 4, h, .046, ('green', 'teal'), R, .5)
    anem(g, q(.36, -.44, .60), (.1, -.3, 1), .095, R, k=7); silt(g, .84, .84, .18, R, drift=-.6, wide=.26, S=18, p=2); crust(g, sk, (-.52, -3, .56), Y, .11, R); colony(g, sk, (.52, -3, .36), Y, .18, 4, R, .085); colony(g, sk, (-.30, -3, .24), Y, .12, 2, R, .07); return pack(n, [o, done(g)])


def crate(b, w, d, h, c, R, lid=True, col2='#8A5E38', sides=(1, 1), rows=3):
    """a packing case of thick slats, standing on the origin"""
    W_ = lambda p, k=0: (mix(mix(c, col2, .35 + .7 * nz((p.x * 1.2, p.y * 1.2, p.z * 3), 1.7, 3)), '#F0DDB4', .22 * sm(.15, .4, nz(p, 3.4, 9))), .12); bx(b, (0, 0, h / 2), (w - .07, d - .07, h - (.05 if lid else .34)), ('#2E2430', .05), bev=.01)
    for i in range(rows):
        z = h * (i + .5) / rows; e = h / rows * .90; bx(b, (0, -d / 2 + .01, z), (w * R.uniform(.985, 1.01), e, .06), W_, rot=(math.pi / 2, R.uniform(-.02, .02), 0), bev=.018)
        for s, on_ in zip((-1, 1), sides):
            if on_: bx(b, (s * (w / 2 - .01), 0, z), (d, e, .06), W_, rot=(math.pi / 2, R.uniform(-.02, .02), s * math.pi / 2), bev=.018)
    for s in (-1, 1): bx(b, (s * (w / 2 - .07), -d / 2 - .035, h / 2), (.13, h * 1.0, .05), W_, rot=(math.pi / 2, 0, 0), bev=.016)
    if not lid: q = [Vector((x * (w / 2 - .045), y * (d / 2 - .045), z)) for z in (h * .40, h * .94) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; b.add(q, [((i + 1) % 4, i, 4 + i, 4 + (i + 1) % 4) for i in range(4)], [('#4A3428', .1)] * 4 + [('#A07444', .1)] * 4)
    if lid: [bx(b, (0, -d / 2 + d * (i + .5) / 3, h + .02), (w * R.uniform(.99, 1.03), d / 3 * .90, .06), W_, rot=(0, 0, R.uniform(-.02, .02)), bev=.018) for i in range(3)]


@prop('deepCrates')
def deep_crates(n):
    """somebody was moving house. The good china came through without a chip"""
    b = Bag(n); R = random.Random(n)
    crate(b, 1.05, .82, .74, '#D09A5E', R, sides=(1, 0)); f = on((.10, -.455, .40)); plate(b, f, [(-.20, -.17), (.20, -.17), (.20, .17), (-.20, .17)], .03, ('#EBDAB6', .2), bev=.015); plate(b, lift(f, -.02, 0, .028), [(-.085, -.09), (.085, -.09), (.115, .08), (-.115, .08)], .02, RUST, bev=.012); b.tube([f(.08, .045, .04), f(.155, .035, .04), f(.075, -.045, .04)], .018, (RUST, .1), seg=3, per=1)       # a pressed cup: this way up
    lay(b, 0, (-.55, .22, -.05), (0, .03, .10)); i0 = len(b.V); crate(b, .78, .66, .58, '#7FB0A6', R, sides=(1, 1), rows=2, col2='#4C7F7C'); lay(b, i0, (-.42, .24, .70), (.02, .0, -.24))
    i0 = len(b.V); crate(b, .98, .80, .60, '#E2B478', R, lid=False, sides=(1, 1), rows=2); bx(b, (0, .39, .30), (.98, .06, .58), ('#8E6238', .1), bev=.018)
    straw = lambda p: (mix('#E4C466', '#A8843A', .5 + .7 * nz(p, 6, 3)), .1); b.loft([[Vector((x, y, .38 + .04 * math.sin(3 * i))) for i, (x, y) in enumerate(hull_ring(.45, .36, 5, 12))], [Vector((x, y, .46)) for x, y in hull_ring(.25, .2, 2.5, 12)]], [straw(Vector((.1, .2, .3))), straw(Vector((.5, .1, .2)))], None, Vector((0, 0, .48)), cb=straw(Vector((.3, .3, .1))))
    WH, BL = ('#FBF3E0', .8), ('#3C6FA8', .8); cup = lambda x, y, z, k=1.0, r=(0, 0, 0): (lambda j: (turn(b, [(.055, 0), (.085, .03), (.112, .09), (.122, .150), (.124, .168), (.102, .165), (.085, .07)], [WH, WH, WH, WH, BL, BL, dk(WH, .25)], S=9, top=.06), b.tube([(.10, 0, .135), (.175, 0, .125), (.165, 0, .055), (.09, 0, .05)], .020, BL, seg=4, per=1, caps=(0, 0)), lay(b, j, (x, y, z), r, k)))(len(b.V))
    turn(b, [(.10, .44), (.20, .47), (.215, .485), (.17, .487), (.20, .505), (.212, .52), (.17, .522), (.20, .54), (.215, .558), (.15, .548)], [WH, WH, BL, WH, WH, BL, WH, WH, BL, WH], S=12, c=(-.20, .06, 0), top=.54); cup(.22, -.06, .43, 1.18, (.2, .15, .6)); cup(-.20, .06, .55, 1.0, (.05, -.04, -.7)); cup(-.17, .05, .69, .98, (-.10, .13, .5))
    lay(b, i0, (.42, -.52, -.06), (.03, -.10, -.26))
    # the barrel, half in
    i0 = len(b.V); OK_, HO = lambda p: (mix('#9A6238', '#6E4228', .5 + .8 * nz((p.x * 4, p.y * 4, p.z * .6), 1.3, 2)), .15), ('#3C5C64', .4); turn(b, [(.27, 0), (.31, .10), (.335, .12), (.335, .22), (.345, .235), (.375, .45), (.345, .665), (.335, .68), (.335, .78), (.31, .80), (.27, .90), (.225, .90), (.225, .85)], [OK_, OK_, HO, HO, OK_, OK_, OK_, HO, HO, OK_, OK_, OK_, dk('#6E4228', .3)], S=12, top=.85); lay(b, i0, (.62, .36, -.12), (.10, .20, .3))
    crook(b, .012, 1.3); aged(b, silt=.36, foot=.42, z1=.65, pink=.12); o = done(b); sk = Skin(o); g = Bag(n + 'g'); Mm = Euler((.03, -.10, -.26)).to_matrix(); t = Mm @ Vector((-.15, .04, .85)) + Vector((.42, -.52, -.06)); anem(g, t, (-.08, -.15, 1), .085, R, k=8, body='#C9503A', arms=('#FFE9C4', '#F29A5C'), l=1.2)
    silt(g, .98, .58, .20, R, at=(.02, -.04), drift=2.8, wide=.30, p=3.4, rot=-.10); dust(g, sk, (.62, .30, 4), .13, R, sq=(1, .8)); dust(g, sk, (-.50, .30, 4), .24, R, sq=(1, .7)); crust(g, sk, (-.86, -3, .50), Y, .11, R, k=1); colony(g, sk, (-.16, -3, .96), Y, .12, 3, R, .07); colony(g, sk, (.72, -3, .24), Y, .12, 3, R, .08)
    hang(g, sk, (-.66, -3, 1.24), Y, .62, .066, 'gold', R); shoots(g, (-1.06, -.38, .05), 5, .62, .060, ('green', 'teal'), R, .36); return pack(n, [o, done(g)])


@prop('deepTrunk')
def deep_trunk(n):
    """a sea chest, roped and ready: somebody meant to come back for it"""
    R = random.Random(n); W_, D_, H_ = 1.30, .84, .60; RD, RK, MU, PL, RO = ('#B8492E', .4), ('#8E3424', .35), ('#EAB44A', .55), ('#7C4468', .15), '#D9B878'; b = Bag(n); l = Bag(n + 'l')
    grain_ = lambda c: (lambda p: (mix(c[0], RK[0], .30 + .7 * nz((p.x * .8, p.y * 3, p.z * 5), 1.8, 4)), c[1]))
    # the box: outside, rim, plum lining
    rg = lambda q, z, w=W_ / 2, d=D_ / 2: [Vector((x * (w - q), y * (d - q), z)) for x, y in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))]; g0 = grain_(RD); rows = [rg(.03, 0), rg(0, .04), rg(-.005, .30), rg(0, H_ - .02), rg(.02, H_), rg(.075, H_), rg(.085, H_ - .04), rg(.10, .12)]; b.loft(rows, [[g0(p) for p in r] if i < 5 else [((mix('#C98A5A', '#8E5A3A', .4), .2), PL, dk(PL, .35))[i - 5]] * 8 for i, r in enumerate(rows)], Vector((0, 0, 0)), Vector((0, 0, .11)), cb=dk(PL, .45))
    for x in (-W_ / 2 + .06, W_ / 2 - .06): bx(b, (x, -D_ / 2 - .005, .30), (.17, .58, .05), MU, rot=(math.pi / 2, 0, 0), bev=.018)
    bx(b, (0, -D_ / 2 - .01, .06), (W_ + .02, .12, .05), MU, rot=(math.pi / 2, 0, 0), nx=2, bev=.018)
    for s in (-1, 1): bx(b, (s * (W_ / 2 + .005), 0, .06), (D_ + .02, .12, .05), MU, rot=(math.pi / 2, 0, s * math.pi / 2), bev=.018); b.tube([(s * (W_ / 2 + .03), -.15, .42), (s * (W_ / 2 + .10), -.10, .33), (s * (W_ / 2 + .10), .10, .33), (s * (W_ / 2 + .03), .15, .42)], .032, (RO, .1), seg=5, per=1)
    f = on((0, -D_ / 2 - .005, H_ - .13)); plate(b, f, [(-.12, .12), (-.13, -.04), (0, -.17), (.13, -.04), (.12, .12)], .05, MU, bev=.02); b.dome(f(0, -.01, .05), (0, -1, 0), .034, .012, ('#2A1E1A', .1), seg=6, sink=0)
    # the lid, made about its hinge at the back edge
    HG = Vector((0, D_ / 2 - .01, H_ + .01)); ar = [(-D_ / 2 - .02, .0), (-D_ / 2 - .02, .12), (-D_ * .36, .235), (-D_ * .13, .295), (D_ * .13, .295), (D_ * .36, .235), (D_ / 2 - .01, .12), (D_ / 2 - .01, .0)]; us = (-W_ / 2 - .015, -W_ / 4, 0, W_ / 4, W_ / 2 + .015); P = lambda x, k=1.0, e=0.0: [Vector((x, y * k, H_ + .01 + max(0, z * k - (e if z > .05 else 0)))) for y, z in ar]
    rows = [P(x)[::-1] for x in us]; g1 = grain_(('#C4563A', .4)); l.loft(rows, [[g1(p) for p in r] for r in rows], Vector((us[0] - .01, 0, H_ + .12)), Vector((us[-1] + .01, 0, H_ + .12)), closed=False); l.loft([[Vector((x * .86, p.y * .84, H_ + .01 + max(0, p.z - H_ - .07))) for p in P(x)] for x in us], [PL] * 5, None, None, closed=False)
    for x, sg in ((us[0], 1), (us[-1], -1)): r0 = P(x); r1 = [Vector((x * .86, p.y * .84, H_ + .01 + max(0, p.z - H_ - .07))) for p in r0]; q = [r0[0], r0[-1], r1[-1], r1[0]]; l.add(q, [(0, 1, 2, 3)[::sg]], [('#8E5A3A', .2)] * 4)        # the edge it closes on, four strips
    for i, sg in ((0, -1), (-1, 1)): q = [P(us[0])[i], P(us[-1])[i], Vector((us[-1] * .86, P(0)[i].y * .84, H_ + .01)), Vector((us[0] * .86, P(0)[i].y * .84, H_ + .01))]; l.add(q, [(0, 1, 2, 3)[::sg]], [('#8E5A3A', .2)] * 4)
    for x, sg in ((us[0], -1), (us[-1], 1)): l.add([P(x)[0], P(x)[-1], Vector((x + sg * .01, 0, H_ + .12))], [(0, 1, 2)[::sg]], [g1(P(x)[0])] * 3)        # the foot of either end
    band = lambda bag, x, w, c, pts: bag.loft([[Vector((x - w / 2, *p)) for p in (a, o_)] + [Vector((x + w / 2, *p)) for p in (o_, a)] for a, o_ in pts], [c] * len(pts), closed=False)
    ou = lambda k: [((y, H_ + .01 + z), (y * (1 + k * 1.6), H_ + .01 + z + k * (.6 if z < .15 else 1.0))) for y, z in ar]
    for x in (-W_ / 2 + .07, W_ / 2 - .07): band(l, x, .17, MU, ou(.045))
    plate(l, on((0, -D_ / 2 - .015, H_ + .065)), [(-.07, .05), (-.06, -.13), (.06, -.13), (.07, .05)], .055, lt(MU, .12), bev=.018)
    # rope: twice round the chest, once along the lid, to a ring that would hold a boat
    ro = lambda t: (mix(RO, '#8E6A3C', .5 + .5 * math.sin(t * 60)), .1)
    for x in (-.30, .30): b.tube([(x, -D_ / 2 - .03, .0), (x + .01, -D_ / 2 - .045, .30), (x, -D_ / 2 - .035, H_ - .01)], .042, ro, seg=5, per=3, caps=(0, 1), tip=.2); l.tube([Vector((x, y * 1.03 - (.02 if y < 0 else -.02), H_ + .02 + z + .025)) for y, z in ar[:-1]] + [Vector((x, D_ / 2 + .03, H_ + .03))], .042, ro, seg=5, per=1, caps=(1, 1), tip=.2)
    for s in (-1, 1): l.tube([(s * .32, -.02, H_ + .36), (s * .18, .0, H_ + .37), (s * .05, .0, H_ + .40)], .040, ro, seg=5, per=1)
    TOP = Vector((0, 0, H_ + .36)); l.dome(TOP - Z * .06, Z, .13, .08, MU, seg=8); RI = TOP + Z * .125; l.tube([RI + (X * math.cos(a) + Z * math.sin(a)) * .115 for a in [TAU * k / 12 for k in range(13)]], .032, ('#4E7478', .5), seg=5, per=1, up=Y, caps=(0, 0))
    PV = RI + Z * .115; rp = Bag(n + 'r')         # the line up: a knot on the ring, then six units of rope
    kn = [PV + Vector(p) for p in ((0, .07, -.02), (.0, .0, .055), (0, -.075, -.01), (.05, -.05, -.075), (.07, .02, .04), (-.02, .07, .10), (-.07, .0, .08), (-.02, -.06, .13), (.03, .0, .16))]; rp.tube(kn, .040, (RO, .1), seg=5, per=1, caps=(1, 1)); m = 24; s6 = 6; rp.loft([[PV + Vector((.036 * math.cos(TAU * j / 6 + i * .9), .036 * math.sin(TAU * j / 6 + i * .9), .08 + 5.92 * i / m)) for j in range(6)] for i in range(m + 1)], [[(mix(RO, '#8E6A3C', .85 if j % 2 else .0), .1) for j in range(6)] for i in range(m + 1)], None, PV + Z * 6.02)
    crook(b, .010, 1.4); crook(l, .010, 1.4); aged(b, silt=.0, foot=.42, z1=.55, pink=.10); aged(l, silt=.42, foot=.0, pink=.14); bo, li, ro_ = done(b, None), done(l, None), done(rp, None); sk, sl = Skin(bo), Skin(li); g, h, t = Bag(n + 'g'), Bag(n + 'h'), Bag(n + 't')
    colony(g, sk, (-.46, -3, .36), Y, .10, 4, R, .08); colony(g, sk, (.48, -3, .44), Y, .08, 3, R, .06); crust(g, sk, (.16, -3, .32), Y, .09, R, k=1); crust(h, sl, (.14, -.30, 4), -Z, .11, R, k=1); crust(h, sl, (-.46, .10, 4), -Z, .12, R); colony(h, sl, (.52, -.05, 4), -Z, .12, 4, R, .07); dust(h, sl, (-.14, .24, 4), .16, R, sq=(1, .7))
    e = Vector((.50, .10, H_ + .30)); blade(h, [e, e + Vector((.14, -.03, .06)), e + Vector((.26, -.07, -.10)), e + Vector((.27, -.05, -.42))], [.034, .062, .066, .030], 'gold', up=(.7, -.2, 1), per=1, t0=.1)
    silt(t, W_ / 2 + .03, D_ / 2 + .03, .36, R, drift=2.7, wide=.46, S=22, p=4.5, well=True); shoots(t, (-.98, -.30, .10), 5, .56, .058, ('green', 'teal'), R, .36); fingers(t, (.92, -.42, .06), .80, R, k=4)
    return pack(n, [bo, done(g, None)], {'lid': (HG, [li, done(h, None)]), 'rope': (PV, [ro_]), 'silt': ((0, 0, 0), [done(t)])})


if __name__ == '__main__':
    ids = [a for a in sys.argv[sys.argv.index('--') + 1:] if not a.startswith('--')] if '--' in sys.argv else []; bad = [i for i in ids if i not in REG]; assert not bad, bad
    export('xdeep' if ids else 'deep', [REG[i](i) for i in (ids or REG)])
