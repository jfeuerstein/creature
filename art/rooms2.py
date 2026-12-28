"""Places with their own bones: seven shells for the drowned street, eleven things from it that can be handled, and the tank room of the Tide House.

    tools/blender.sh art/rooms2.py                        all of it, public/models/rooms2.glb
    tools/blender.sh art/rooms2.py tankRoom shellHall     just those, public/models/xrooms2.glb (scratch, delete it after)

The things themselves come from rooms.py and are only taken apart here. Shells are built with Bag, below: every face is meant, nothing is thinned out afterward.
Lengths handed to Bag are GAME UNITS (x right, y away from the camera, z up), so game z = -y. Bag turns them into kit metres.
"""
from rooms import *
import rooms as RM, finds as FN, house as H
pi, sin, cos = math.pi, math.sin, math.cos
lerp = lambda a, b, t: a + (b - a) * t
clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
def sm(a, b, x): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def ns(x, y=0.0, z=0.0, f=1.0): return noise.noise(Vector((x * f + 3.1, y * f + 7.7, z * f + 1.3)))


# ================================================================ the kit, so that both kinds of piece can share a room
_shade_rooms, _shade_house = FN._ao, H._ao
def _color(o):
    FN._color(o); f = H.PAINT.get(o.name)
    if f:
        C_ = o.data.color_attributes['Col']; n = len(o.data.vertices); c = np.empty(n * 4, np.float32); C_.data.foreach_get('color', c); c = c.reshape(-1, 4)
        for i, v in enumerate(o.data.vertices): c[i, :3] = np.clip(f(v.co, c[i, :3]), 0, 1)
        C_.data.foreach_set('color', c.ravel())
def _ao(objs, dist):
    """soft shadow is baked with loose parts held half open (pose), so the inside of a shut case is not pitch black"""
    P = [(o, Matrix([o['pose'][k:k + 4] for k in (0, 4, 8, 12)])) for o in objs if o.get('pose')]
    for o, M in P: o.data.transform(M); o.data.update()
    bpy.context.view_layer.update(); (_shade_rooms if any(o.get('look') for o in objs) else _shade_house)(objs, dist)
    for o, M in P: o.data.transform(M.inverted()); o.data.update()
K._color, K._ao = _color, _ao


class Bag:
    """a sack of faces that becomes one piece. Every corner carries its own colour, gloss and the way it looks, so two triangles can pass for a pressed tile."""
    def __init__(s, name, gloss=.1, kind='clay', seed=0): s.name, s.g, s.kind = name, gloss, kind; s.V, s.F, s.C, s.N = [], [], [], []; s.r = random.Random(name + str(seed)); s.M = None
    def v(s, p, h, n=None, g=None):
        p = Vector(p); n = Vector(n) if n is not None else None
        if s.M is not None: p = s.M @ p; n = (s.M.to_3x3() @ n) if n is not None else None
        s.V.append(p); s.C.append((h, s.g if g is None else g)); s.N.append(n.normalized() if n is not None and n.length > 1e-9 else None); return len(s.V) - 1
    def f(s, *i): s.F.append(tuple(i))
    def j(s, h, a=.10): return shade(h, s.r.uniform(-a, a))
    # ---- one face, or a pressed block with soft shoulders
    def quad(s, P, h, n=None, bend=.0, g=None):
        """a flat face. bend tips the corners outward so it shades like a pillow. h: one colour or one per corner"""
        P = [Vector(p) for p in P]; c = sum(P, Vector()) / len(P); n = Vector(n).normalized() if n is not None else (P[1] - P[0]).cross(P[-1] - P[0]).normalized(); L = max((p - c).length for p in P); s.f(*[s.v(p, h[i] if isinstance(h, (list, tuple)) else h, n + (p - c) / L * bend, g) for i, p in enumerate(P)])
    def pil(s, P, up, hgt, h, inset=.05, g=None, soft_=.42, foot_=None, top=None):
        """a block with four corners P on some surface that looks toward up, hgt proud of it. 10 triangles"""
        P = [Vector(p) for p in P]; up = Vector(up).normalized(); c = sum(P, Vector()) / 4; b, t = [], []
        for i, p in enumerate(P):
            q, w = P[i - 1], P[(i + 1) % 4]; ins = (q - p).normalized() + (w - p).normalized(); d = (p - c).normalized(); b.append(s.v(p, foot_ or shade(h, -.28), d + up * .15, g)); t.append(s.v(p + ins * inset + up * hgt, shade(top or h, s.r.uniform(-.07, .10)), up + d * soft_, g))
        s.f(*t)
        for i in range(4): k = (i + 1) % 4; s.f(b[i], b[k], t[k], t[i])
    def slab(s, x0, x1, y0, y1, z, hgt, h, inset=.04, jit=.02, g=None, rot=0.0, **k):
        """something lying on the floor, seen from above. z is its foot"""
        r = s.r; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; P = [(x + r.uniform(-jit, jit), y + r.uniform(-jit, jit)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; s.pil([(cx + (x - cx) * cos(rot) - (y - cy) * sin(rot), cy + (x - cx) * sin(rot) + (y - cy) * cos(rot), z) for x, y in P], (0, 0, 1), hgt, h, inset, g, **k)
    def wall(s, x0, x1, z0, z1, y, hgt, h, inset=.03, jit=.015, g=None, **k):
        """something on a wall that looks at the camera. y is the wall"""
        r = s.r; s.pil([(x + r.uniform(-jit, jit), y, z + r.uniform(-jit, jit)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], (0, -1, 0), hgt, h, inset, g, **k)
    def beam(s, a, b, w, t, h, up=(0, 0, 1), ch=.22, ends=True, g=None, n=1, sag=0.0, wob=.0):
        """a hewn board or post from a to b: w wide, t thick toward up. Six-sided with soft edges"""
        a, b = Vector(a), Vector(b); T = (b - a).normalized(); S = T.cross(Vector(up)).normalized(); U = S.cross(T); c = min(w, t) * ch; X = [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2 - c), (w / 2 - c, t / 2), (-w / 2 + c, t / 2), (-w / 2, t / 2 - c)]; R = []; hs = [s.j(h, .10) for _ in X]
        for i in range(n + 1):
            f = i / n; p = a.lerp(b, f) + U * (-sag * 4 * f * (1 - f)) + (S * s.r.uniform(-wob, wob) + U * s.r.uniform(-wob, wob)) * (0 < i < n); k = 1 + s.r.uniform(-.04, .04); R.append([s.v(p + (S * x + U * y) * k, shade(hs[j], -.12 if i in (0, n) else 0), S * x / w + U * y / t, g) for j, (x, y) in enumerate(X)])
        for A_, B_ in zip(R, R[1:]):
            for j in range(6): k = (j + 1) % 6; s.f(A_[j], A_[k], B_[k], B_[j])
        if ends:
            for Q, d in ((R[0], -T), (R[-1], T)): s.f(*[s.v(s._raw(i), shade(h, .16), d, g) for i in Q])
    def _raw(s, i): return s.V[i] if s.M is None else s.M.inverted() @ s.V[i]
    # ---- skins
    def grid(s, fn, ni, nj, col, look=None, closed=False, skip=None, g=None, nrm=None):
        """fn(i, j) -> place for i 0..ni, j 0..nj. look: a direction, or a point function away from which it should face"""
        m = ni if closed else ni + 1; P = [[Vector(fn(i, j)) for i in range(m)] for j in range(nj + 1)]; N = [[Vector() for _ in range(m)] for _ in range(nj + 1)]
        for j in range(nj):
            for i in range(ni):
                q = (i + 1) % m; n = (P[j][q] - P[j + 1][i]).cross(P[j + 1][q] - P[j][i])
                for a, b in ((j, i), (j, q), (j + 1, q), (j + 1, i)): N[a][b] += n
        if look is not None:
            t = sum((N[j][i].dot(Vector(look(P[j][i]) if callable(look) else look)) for j in range(nj + 1) for i in range(m)))
            if t < 0: N = [[-n for n in row] for row in N]
        I = [[s.v(P[j][i], col(i, j) if callable(col) else col, nrm(i, j, N[j][i]) if nrm else N[j][i], g(i, j) if callable(g) else g) for i in range(m)] for j in range(nj + 1)]
        for j in range(nj):
            for i in range(ni):
                q = (i + 1) % m
                if not (skip and skip(i, j)): s.f(I[j][i], I[j][q], I[j + 1][q], I[j + 1][i])
        return I
    def tube(s, pts, r, h, seg=5, closed=False, cap=True, g=None, smooth=0, flat=1.0):
        """a pipe, rope or rail through pts. r and h: one, or one per point"""
        P = [Vector(p) for p in pts]
        if smooth: n0 = len(P); P = [K._cr(*(P[(i + k) % n0] if closed else P[max(0, min(n0 - 1, i + k))] for k in (-1, 0, 1, 2)), q / smooth) for i in range(n0 if closed else n0 - 1) for q in range(smooth)] + ([] if closed else [P[-1]])
        n = len(P); ra = (lambda i: r) if isinstance(r, (int, float)) else (lambda i: float(np.interp(i / max(1, n - 1), np.linspace(0, 1, len(r)), r))); hh = (lambda i: h) if isinstance(h, str) else (lambda i: h[i % len(h)]); T = (P[1] - P[0]).normalized(); up = Z if abs(T.z) < .9 else Vector((0, 1, 0)); U = (up - T * up.dot(T)).normalized(); R = []
        for i, p in enumerate(P):
            T2 = ((P[(i + 1) % n] - P[i - 1]) if closed else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])).normalized(); U = (T.rotation_difference(T2) @ U).normalized(); T = T2; W = T.cross(U); R.append([s.v(p + (U * cos(2 * pi * q / seg) * flat + W * sin(2 * pi * q / seg)) * ra(i), hh(i), U * cos(2 * pi * q / seg) + W * sin(2 * pi * q / seg), g) for q in range(seg)])
        for i in range(n if closed else n - 1):
            for q in range(seg): k = (q + 1) % seg; s.f(R[i][q], R[i][k], R[(i + 1) % n][k], R[(i + 1) % n][q])
        if cap and not closed:
            for Q, d in ((0, P[0] - P[1]), (-1, P[-1] - P[-2])): s.f(*[s.v(P[Q] + (s._raw(i) - P[Q]), hh(0 if Q == 0 else n - 1), d.normalized() + (s._raw(i) - P[Q]).normalized() * .6, g) for i in R[Q]])
    def turn(s, prof, h, c=(0, 0, 0), seg=8, a0=0.0, a1=2 * pi, rot=None, g=None, k=(1, 1)):
        """turned on a wheel, or half of it. prof [(radius, height[, colour]), ...] upward; corners in the profile stay crisp enough"""
        full = abs(a1 - a0 - 2 * pi) < 1e-6; m = seg if full else seg + 1; M = Euler(rot).to_matrix() if rot else Matrix.Identity(3); R = []; hx = h
        for i, q in enumerate(prof):
            a, z = q[0], q[1]; hx = q[2] if len(q) > 2 else hx; p0, p1 = prof[max(0, i - 1)], prof[min(len(prof) - 1, i + 1)]; dr, dz = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dr, dz) or 1; nr, nz_ = dz / L, -dr / L; hv = s.j(hx, .06); R.append([s.v(Vector(c) + M @ Vector((a * k[0] * cos(t), a * k[1] * sin(t), z)), hv, M @ Vector((nr * cos(t), nr * sin(t), nz_ + (1e-3 if a < 1e-4 else 0))), g) for t in [a0 + (a1 - a0) * w / seg for w in range(m)]])
        for A_, B_ in zip(R, R[1:]):
            for w in range(seg): k_ = (w + 1) % m; s.f(A_[w], A_[k_], B_[k_], B_[w])
    def ball(s, c, r, h, seg=7, rows=4, g=None, rot=None, h2=None):
        r = (r,) * 3 if isinstance(r, (int, float)) else r; M = Euler(rot).to_matrix() if rot else Matrix.Identity(3); at_ = lambda a, b: Vector((sin(a) * cos(b), sin(a) * sin(b), cos(a))); put = lambda d: s.v(Vector(c) + M @ Vector([d[i] * r[i] for i in range(3)]), hexmix(h2, h, .5 + .5 * d.z) if h2 else h, M @ Vector([d[i] / r[i] for i in range(3)]), g); R = [[put(at_(pi * j / rows, 2 * pi * (i + .5 * j) / seg)) for i in range(seg)] for j in range(1, rows)]; t, b = put(Vector((0, 0, 1))), put(Vector((0, 0, -1)))
        for i in range(seg):
            k = (i + 1) % seg; s.f(t, R[0][i], R[0][k]); s.f(b, R[-1][k], R[-1][i])
            for A_, B_ in zip(R, R[1:]): s.f(A_[i], B_[i], B_[k], A_[k])
    def dome(s, p, n, r, hgt, h, seg=5, g=None, top=None):
        """a rivet, barnacle or button"""
        M = RM._fr(n); p = Vector(p); tw = s.r.random() * 6; o = [s.v(p + M @ Vector((r * cos(tw + 2 * pi * i / seg), r * sin(tw + 2 * pi * i / seg), 0)), h, M @ Vector((cos(tw + 2 * pi * i / seg), sin(tw + 2 * pi * i / seg), .5)), g) for i in range(seg)]; t = s.v(p + Vector(n).normalized() * hgt, top or h, n, g)
        for i in range(seg): s.f(o[i], o[(i + 1) % seg], t)
    def flat(s, pts, y=None, z=None, h='#888888', n=None, g=None, M=None):
        """a painted shape. pts are (x, z) on a wall at y, or (x, y) on the floor at z, or anything through M"""
        P = [Vector((a, y, b)) if y is not None else Vector((a, b, z)) if z is not None else M @ Vector((a, b, 0)) for a, b in pts]; n = n or ((0, -1, 0) if y is not None else (0, 0, 1) if z is not None else M.to_3x3() @ Z); I = [s.v(p, h[i % len(h)] if isinstance(h, (list, tuple)) else h, n, g) for i, p in enumerate(P)]
        for t in tessellate_polygon([P]): s.f(*[I[k] if isinstance(k, int) else k for k in t])
    # ---- done
    def done(s, w=1.0):
        me = bpy.data.meshes.new(s.name); F = []; acc = [Vector() for _ in s.V]
        for f in s.F:
            f = list(dict.fromkeys(f)); n = Vector()
            if len(f) < 3: continue
            for i in range(1, len(f) - 1): n += (s.V[f[i]] - s.V[f[0]]).cross(s.V[f[i + 1]] - s.V[f[0]])
            if n.length < 1e-10: continue
            m = sum((s.N[i] for i in f if s.N[i] is not None), Vector())
            if n.dot(m) < 0: f = f[::-1]; n = -n
            F.append(tuple(f)); [acc.__setitem__(i, acc[i] + n) for i in f]
        me.from_pydata([v * .1 for v in s.V], [], F); me.update()
        for q in me.polygons: q.use_smooth = True
        me.normals_split_custom_set_from_vertices([tuple((n if n is not None else (a if a.length else Z)).normalized()) for n, a in zip(s.N, acc)]); o = bpy.data.objects.new(s.name, me); bpy.context.collection.objects.link(o); me.materials.append(K._mat(s.kind, s.C[0][0], s.g)); o['lock'] = 1; return FN._setc(o, [[*lin(h), g] for h, g in s.C])
def bend(objs, amp=.022, freq=.55, seed=0):
    """lean a whole room a little, together, so nothing is straight but everything still touches. Units"""
    o = Vector((seed * 3.1 + 7, seed * 1.7, seed * 5.3))
    for b in objs:
        for v in b.data.vertices: p = v.co * 10; v.co = (p + noise.noise_vector(p * freq + o) * amp) * .1
        b.data.update()
    return objs
def pick(r, hs, a=.08): return shade(r.choice(hs), r.uniform(-a, a))
def asset(name, parts, ao=.06, dark=.40, limit=None, parents=None):
    if isinstance(parts, (list, tuple)): parts = {'body': (None, list(parts))}
    parts = {k: (tuple(Vector(p) * .1) if p else None, [o for o in v if o]) for k, (p, v) in parts.items()}; fl = [o for _, v in parts.values() for o in v]; n = sum(FN._tris0(o) for o in fl)
    for o in fl: o['dark'] = dark
    if '--why' in sys.argv: print('BUDGET', name, sorted(((FN._tris0(o), o.data.name) for o in fl), reverse=True)[:40])
    if limit and n > limit: print(f'OVER {name} {n} > {limit}')
    return Asset(name, parts, tris=10 ** 9, ao=ao, parents=parents)


# ================================================================ C. the tank room: a low whitewashed cellar in the rock under the house
CXS = (-3.72, -1.24, 1.24, 3.72)
def tankRoom():
    r = random.Random('tankRoom'); X, YB, YF, YN = 5.4, 3.45, 2.55, -3.55; R, S = 1.11, 2.45; Z0, HB, HW = 2.62, 2.42, 1.24
    WH, ST, BRS = '#EAE3CF', '#D3C19A', '#D9A03E'; body = []
    cove = lambda z: 1.75 * (1 - math.sqrt(max(0, 1 - (max(0, z - Z0) / 3.0) ** 2)))                       # how far the vault has come forward by height z
    half = lambda z: HW * math.sqrt(max(0, 1 - (clamp((z - Z0) / HB)) ** 2)); TOP = 5.42
    def white(x, y, z):                                                                                    # limewash over stone, damp at the foot, warmer up in the vault
        h = hexmix(WH, '#C4CFC2', clamp(.35 + .9 * ns(x, y, z, .8))); h = hexmix(h, '#7E9C8E', .75 * sm(1.1, 0, z + .25 * ns(x, y, z, 2))); return shade(h, .22 * ns(x, y, z, 2.6))
    # ---- wall with four openings, their soffits, their tiles
    w = Bag('wall', .10); t = Bag('tiles', .66); u = Bag('light', 0, 'glow'); arch = Bag('arch', .14); AN = [180, 163, 147, 131, 114.7, 102, 90, 78, 65.3, 49, 33, 17, 0]
    TE = ('#1D5556', '#23625F', '#194A50', '#2B726C', '#205B62'); ACC = (('#E2725B', '#F0C36A'), ('#EBB64C', '#F3E3BC'), ('#A98BC4', '#F2C6C0'), ('#6FB58C', '#F0D98C'))
    for b, cx in enumerate(CXS):
        kx = r.uniform(-.015, .015); I = [(-R, 0), (-R, 1.3)] + [(R * cos(math.radians(a)), S + R * sin(math.radians(a)) * (1.02 + kx)) for a in AN] + [(R, 1.3), (R, 0)]; O = [(-HW, 0), (-HW, 1.3)]
        for a in AN: c, s_ = cos(math.radians(a)), sin(math.radians(a)); q = min(HW / abs(c) if abs(c) > 1e-6 else 99, (5.15 - S) / s_ if s_ > 1e-6 else 99); O.append((c * q, S + s_ * q))
        O += [(HW, 1.3), (HW, 0)]; n = len(I) - 1; ks = (0, .30, .62, 1)
        w.grid(lambda i, j: (cx + lerp(I[i][0], O[i][0], ks[j]), YF - .03 * ns(cx + O[i][0] * ks[j], 0, O[i][1], 1.7), lerp(I[i][1], O[i][1], ks[j])), n, 3, lambda i, j: white(cx + lerp(I[i][0], O[i][0], ks[j]), 0, lerp(I[i][1], O[i][1], ks[j])), look=(0, -1, 0))
        w.grid(lambda i, j: (cx + I[i][0], lerp(YF, YB, j), I[i][1]), n, 1, lambda i, j: '#8FA79C' if j == 0 else '#1F4A4B', look=lambda p, cx=cx: (cx - p.x, 0, S - p.z))
        t.quad([(cx - 1.2, YB + .02, -.05), (cx + 1.2, YB + .02, -.05), (cx + 1.2, YB + .02, 3.7), (cx - 1.2, YB + .02, 3.7)], '#0F3236', (0, -1, 0), g=.3); nu, sz = 8, 2.36 / 8; gone = {(r.randrange(1, 7), r.randrange(8, 11)) for _ in range(3)}
        for j in range(13):
            for i in range(nu):
                x0 = cx - 1.18 + i * sz; z0 = -.02 + j * sz; mx, mz = x0 + sz / 2 - cx, z0 + sz / 2
                if (mz > S and math.hypot(mx, mz - S) > R + .14) or (i, j) in gone: continue
                e = .013; band = j == 9; h = ACC[b][i % 2] if band else pick(r, TE, .06); h = hexmix(h, '#0E3338', .45 * sm(1.0, 0, mz)); tl = Vector((r.uniform(-.06, .06), -1, r.uniform(-.06, .06))); P = [(x0 + e, YB - r.uniform(0, .012), z0 + e), (x0 + sz - e, YB - r.uniform(0, .012), z0 + e), (x0 + sz - e, YB - r.uniform(0, .012), z0 + sz - e), (x0 + e, YB - r.uniform(0, .012), z0 + sz - e)]; t.quad(P, [shade(h, r.uniform(-.05, .09)) for _ in P], tl, .34)
        # light off the water, thrown on the tiles in a loose net
        for k in range(6):
            row, sg = k // 2, 1 if k % 2 else -1; z0 = 1.26 + row * .74 + r.uniform(-.04, .04); m = 15; W = 1.0 if z0 < S else math.sqrt(max(.05, .98 - (z0 - S) ** 2)); L = []; dx_ = b * .9 + row * 1.35
            for i in range(m + 1): x = lerp(-W, W, i / m); q = z0 + .10 * sin(x * 2.1 + dx_ * 2) + sg * .135 * sin(x * 4.6 + dx_); th = (.008 + .024 * (.5 + .5 * cos(x * 9.2 + 2 * dx_ + pi)) ** 1.5) * (1 if 0 < i < m else .1); hx = hexmix('#256A68', '#7CC9B9', clamp(th * 30) * (1 - .8 * abs(i / m * 2 - 1) ** 2.5)); L.append((u.v((cx + x, YB - .03, q - th), hx, (0, -1, 0)), u.v((cx + x, YB - .03, q + th), hx, (0, -1, 0))))
            for A_, B_ in zip(L, L[1:]): u.f(A_[0], B_[0], B_[1], A_[1])
        # stones round the arch, one of them glazed
        nb = 11
        for i in range(nb):
            a0, a1 = math.radians(174 - i * 168 / nb), math.radians(174 - (i + 1) * 168 / nb); key = i == nb // 2; r0, r1 = R + .005, R + (.26 if key else r.uniform(.155, .185)); e = .012; h = ACC[b][0] if key else pick(r, (ST, '#C9B58C', '#DCCDAA', '#C2B79E'), .07)
            arch.pil([(cx + q * cos(a), YF - .005, S + q * sin(a) * 1.02) for q, a in ((r0, a0 - e), (r1, a0 - e), (r1, a1 + e), (r0, a1 + e))], (0, -1, 0), .15 if key else r.uniform(.07, .10), h, .03, .55 if key else .12)
    for s_ in (-1, 1): w.grid(lambda i, j: (s_ * lerp(4.95, X + .05, i), YF, (0, .9, 1.8, 2.8, 4, 5.3)[j]), 1, 5, lambda i, j: white(s_ * 5, 1, (0, .9, 1.8, 2.8, 4, 5.3)[j]), look=(0, -1, 0))
    # ---- slim half pillars; the vault fans out from them
    col = Bag('pillars', .16); fan = Bag('vault', .08); rib = Bag('ribs', .16); PX = (-4.96, -2.48, 0, 2.48, 4.96)
    for i, x in enumerate(PX):
        c1 = ('#B4532F', '#2F6E6A', '#C99A3A', '#2F6E6A', '#B4532F')[i]; col.turn([(.165, 0, '#8D977F'), (.165, .14), (.122, .22, '#C4B791'), (.112, 1.3, ST), (.115, 2.12), (.145, 2.17, c1), (.145, 2.28), (.13, 2.34, ST), (.255, 2.60), (.25, 2.70)], ST, (x, YF, 0), 5, pi, 2 * pi)
        zs = [2.62, 3.05, 3.5, 3.95, 4.35, 4.70, 4.93, 5.04, TOP]; W = lambda z: max(.10, HW - half(z) + .02) if z < 5.03 else HW; nu = 6
        def P(i_, j, x=x): z = zs[j]; f = i_ / nu * 2 - 1; q = x + W(z) * f; q = clamp(q, -X, X); return (q, YF - cove(z) - .16 * sm(2.6, 3.8, z) * (1 - f * f) * (1 - sm(4.6, 5.2, z)) + .02 * ns(q, 0, z, 1.6), z + (.03 * ns(q, 4, 0, 1.3) if j == len(zs) - 1 else 0))
        fan.grid(P, nu, len(zs) - 1, lambda i_, j: hexmix(white(*P(i_, j)), '#F6EDD3', .35 * sm(3, 5, zs[j])), look=(0, -1, -.4))
    for b, cx in enumerate(CXS):
        L = [(cx + HW * cos(a) * .985, YF - cove(Z0 + HB * sin(a)) - .03, Z0 + HB * sin(a)) for a in [pi * k / 14 for k in range(15)]]; rib.tube(L, [.062, .075, .08, .075, .062], [pick(r, (ST, '#C6B48E', '#DDCFAE'), .08) for _ in range(15)], 5, cap=False); rib.dome((cx, YF - cove(Z0 + HB) - .08, Z0 + HB - .01), (0, -1, -.1), .13, .11, ACC[b][1], 7, .6)
    pa = Bag('painted', .1); FISH = [(-.27, .0), (-.13, .12), (.07, .11), (.17, .02), (.29, .13), (.27, -.12), (.17, -.02), (.06, -.10), (-.13, -.11)]; WHALE = [(-.32, -.06), (-.28, .10), (-.08, .16), (.12, .08), (.22, .04), (.30, .16), (.37, .13), (.33, .0), (.18, -.10), (-.10, -.14)]; STAR = [((.20 if i % 2 == 0 else .085) * cos(pi / 2 + i * pi / 5), (.20 if i % 2 == 0 else .085) * sin(pi / 2 + i * pi / 5)) for i in range(10)]
    for x, pts, h, fl_ in ((-4.98, STAR, '#C99A5A', 1), (-2.48, WHALE, '#5C93A0', 1), (0, FISH, '#D08A72', 1), (2.48, STAR, '#5C93A0', 1), (4.98, FISH, '#7FA88C', -1)):
        zc = 4.92; n = Vector((0, -1, -(cove(zc + .05) - cove(zc - .05)) / .1)).normalized(); up = Vector((1, 0, 0)).cross(n); up = up if up.z > 0 else -up; o_ = Vector((x, YF - cove(zc) - .13, zc)); pa.flat([(a * fl_ + (0 if abs(x) < 4.9 else -.12 * x / 4.98), b_) for a, b_ in pts], M=Matrix.Translation(o_) @ Matrix((Vector((1, 0, 0)), up, n)).transposed().to_4x4(), h=[hexmix(h, WH, .12 + .18 * r.random()) for _ in pts], n=n)
    # ---- where the cellar was cut open: a course of dressed stone, then the rock it was dug out of
    cut = Bag('cut', .12); yc = YF - cove(TOP); x = -X - .32
    while x < X + .28: q = min(r.uniform(.52, .86), X + .34 - x); cut.wall(x + .01, x + q - .01, TOP - .04 + .02 * sin(x), TOP + .30 + r.uniform(-.03, .03), yc + .04, r.uniform(.13, .19), pick(r, ('#D8CCAE', '#C6BA9E', '#E0D6BC', '#B9B29C'), .07), .05); x += q
    rock_ = Bag('rock', .16); nx = 20; RK = ('#5A646B', '#6C7478', '#4D565F'); sk = lambda x: 6.32 + .30 * ns(x, 0, 0, .55) + .16 * ns(x, 3, 0, 1.6) + .28 * math.exp(-((x + 1.9) / 1.5) ** 2) - .16 * sm(3.2, 5.6, abs(x))
    def P(i, j): x = lerp(-X - .36, X + .36, i / nx) + (.12 * ns(i, j, 2, 1.7) if 0 < i < nx else 0); z = sk(x); return [(x, yc - .02, TOP + .22), (x, yc - .20 - .16 * ns(x, 1, 0, 1.3), lerp(TOP + .22, z, .45)), (x, yc - .06 + .1 * ns(x, 9, 0, 1.2), z - .10), (x, yc + .28, z + .02), (x, YB + .3, z - .15)][j]
    rock_.grid(P, nx, 4, lambda i, j: pick(r, RK, .10) if j < 2 else pick(r, ('#66753F', '#7E8F4A', '#5B6A3C'), .12) if j < 4 else '#4B5A38', look=(0, -1, .5))
    for x, z, q, h in ((-3.3, 5.98, .17, '#7F878A'), (-.55, 6.02, .13, '#8B9294'), (2.75, 5.97, .19, '#79827F'), (4.4, 5.93, .12, '#8B9294')): rock_.dome((x, yc - .27, z), (0, -1, .1), q, .12, h, 6, .2)
    for x, z in ((-1.9, 5.93), (1.15, 5.98)): cut.tube([(x + q * cos(a), yc - .36, z + q * sin(a)) for q, a in [(.17 * .80 ** k, k * .95) for k in range(12)]], [.055, .02], ['#E3D3B2', '#C9AE86'], 4)
    grass = [q for k, (x, l) in enumerate(((-4.3, .040), (-2.3, .052), (-1.2, .034), (1.6, .040), (3.3, .046))) for q in RM.tuft(f'gr{k}', (x * .1, (yc + .12) * .1, (sk(x) - .06) * .1), 4, l, k, ('#7E8F4A', '#A3AC5A', '#64763C'), w=.0042, lean=.55)]
    # ---- side walls, seen edge on
    for s_ in (-1, 1):
        top = lambda y: float(np.interp(y, [YN, -2, 0, 1.4, YF], [3.5, 3.95, 4.7, 5.35, 5.45])); w.grid(lambda i, j: (s_ * (X + .03 * ns(i, j, s_, 1.1)), lerp(YN, YF + .1, i / 6), top(lerp(YN, YF + .1, i / 6)) * j / 4), 6, 4, lambda i, j: white(s_ * 5, lerp(YN, YF, i / 6), top(lerp(YN, YF, i / 6)) * j / 4), look=(-s_, 0, 0)); z = 0; j = 0
        while z < 3.45: q = min(r.uniform(.38, .58), 3.5 - z); cut.wall(s_ * (X + .17) - .19, s_ * (X + .17) + .19, z + .01, z + q - .01, YN + .02, .10, pick(r, ('#D8CCAE', '#C6BA9E', '#B9B29C', '#A9AB98'), .07), .045); z += q; j += 1
        y = YN - .04
        while y < 1.3: q = r.uniform(.5, .8); a, b_ = top(y), top(y + q); cut.pil([(s_ * (X + .17) - .19, y + .01, a - .02), (s_ * (X + .17) + .19, y + .01, a - .02), (s_ * (X + .17) + .19, y + q - .01, b_ - .02), (s_ * (X + .17) - .19, y + q - .01, b_ - .02)], (0, -.3, 1), .10, pick(r, ('#D8CCAE', '#C6BA9E', '#B9B29C'), .07), .045); y += q
        cut.quad([(s_ * (X + .34), YN, 0), (s_ * (X + .34), 1.3, 0), (s_ * (X + .34), 1.3, 5.4), (s_ * (X + .34), YN, 3.4)], '#59615F', (s_, 0, 0))
    # ---- wet slate
    fl = Bag('slate', .62); SL = ('#4C5A63', '#596972', '#42505A', '#61707A', '#50626A', '#5B6470'); fl.quad([(-X, YN, -.07), (X, YN, -.07), (X, YB, -.07), (-X, YB, -.07)], '#1E2A30', (0, 0, 1), g=.75)
    for y0, y1 in ((YN, -2.78), (-2.78, -1.93), (-1.93, -1.15), (-1.15, -.34), (.98, 1.78), (1.78, 2.60), (2.60, YB)):
        x = -X; k = r.uniform(.6, 1.2)
        while x < X - .01: q = X - x if X - x < k + .5 else k; fl.slab(x + .02, x + q - .02, y0 + .02, y1 - .02, -.07, .068, pick(r, SL, .10), .045, .025, r.uniform(.5, .74)); x += q; k = r.uniform(.95, 1.55)
    for x0, y0, rx, ry in ((1.55, -1.75, .62, .24), (2.75, -2.35, .50, .17), (-2.9, -1.5, .55, .20), (-1.1, -2.6, .42, .13)): [fl.f(c_, q[i], q[(i + 1) % 12]) for c_, q in [(fl.v((x0 - rx * .2, y0 + ry * .25, .008), '#8DB2B4', (0, 0, 1), .81), [fl.v((x0 + rx * (1 + .5 * ns(i * .9, x0, 0, 1)) * cos(2 * pi * i / 12), y0 + ry * (1 + .5 * ns(i * .9, y0, 5, 1)) * sin(2 * pi * i / 12), .006), '#465B64', (0, 0, 1), .81) for i in range(12)])] for i in range(12)]
    dr = Bag('drain', .55); dx, dy = 1.75, -1.02; dr.flat([(dx + .30 * cos(2 * pi * i / 14), dy + .30 * sin(2 * pi * i / 14)) for i in range(14)], z=.008, h='#11181B', g=.2); dr.tube([(dx + .33 * cos(2 * pi * i / 14), dy + .33 * sin(2 * pi * i / 14), .012) for i in range(14)], .045, BRS, 4, closed=True)
    for k in (-2, -1, 0, 1, 2): l = .30 * math.sqrt(1 - (k * .36) ** 2); dr.beam((dx + k * .115, dy - l, .018), (dx + k * .115, dy + l, .018), .042, .03, '#B98634', ends=False)
    ed = Bag('kerb', .2); x = -X - .36
    while x < X + .3: q = min(r.uniform(1.0, 1.6), X + .36 - x); h = pick(r, ('#46525A', '#3D4850', '#525E66'), .08); ed.slab(x + .012, x + q - .012, YN - .30, YN + .02, -.10, .10, h, .05, .02, .45); ed.wall(x + .012, x + q - .012, -.52, -.06, YN - .27, .06, shade(h, -.12), .05, .02); x += q
    # duckboards, in a trough so feet stay level with the floor
    db = Bag('duck', .22); x = -4.86; WD = ('#A9794A', '#96683F', '#B88A58', '#8A6242'); db.beam((-4.84, -.24, -.03), (4.84, -.24, -.03), .10, .08, '#6E4B31', n=3); db.beam((-4.84, .82, -.03), (4.84, .82, -.03), .10, .08, '#6E4B31', n=2)
    while x < 4.78:
        q = r.uniform(.17, .225); y0, y1 = -.31 + r.uniform(-.035, .035), .90 + r.uniform(-.035, .035)
        if not (1.0 < x < 1.12): db.slab(x, x + q, y0, y1, -.045, .058, pick(r, WD, .10), .022, .012, .26, rot=r.uniform(-.02, .02))
        x += q + r.uniform(.05, .075)
    # ---- brass: one long pipe with a tap over every tank
    br = Bag('brass', .72); py, pz = 2.16, 2.52; ZZ = lambda x: pz + .035 * sin(x * .9 + 1); br.tube([(-5.12, 2.2, -.05), (-5.12, 2.2, 2.3), (-5.03, 2.18, ZZ(-5) - .03), (-4.86, py, ZZ(-4.9))] + [(x, py, ZZ(x)) for x in (-3.2, -1.6, 0, 1.6, 3.2)] + [(4.86, py, ZZ(4.9)), (5.05, 2.17, ZZ(5) + .04), (5.12, 2.0, 2.8), (5.12, 1.7, 4.9)], .062, ['#C88F34', BRS, '#CF973A'], 5)
    for x in PX[1:4] + (-4.55, 4.55): br.tube([(x - .09, py, ZZ(x)), (x + .09, py, ZZ(x))], .098, '#B77F2D', 5); br.beam((x, py + .04, ZZ(x) - .02), (x, YF, ZZ(x) - .02), .05, .05, '#B77F2D', ends=False) if abs(x) < 4.5 else None
    for i, cx in enumerate(CXS):
        x = cx + (.62, -.60, .60, -.62)[i]; z = ZZ(x); br.tube([(x, py, z), (x, py - .16, z), (x, py - .245, z - .07), (x, py - .25, z - .22)], [.046, .046, .046, .056], BRS, 5); br.beam((x, py, z), (x, py - .02, z + .20), .045, .045, '#B77F2D', up=(0, -1, 0), ends=False)
        a0 = r.random(); red = '#CB4B36'; br.tube([(x + .115 * cos(a0 + 2 * pi * k / 8), py - .03, z + .24 + .115 * sin(a0 + 2 * pi * k / 8)) for k in range(8)], .029, red, 3, closed=True, g=.5)
        for k in range(2): a = a0 + k * pi / 2; br.beam((x - .11 * cos(a), py - .03, z + .24 - .11 * sin(a)), (x + .11 * cos(a), py - .03, z + .24 + .11 * sin(a)), .028, .024, red, up=(0, -1, 0), ends=False, g=.5)
    gx = -4.78; br.turn([(.17, 0), (.17, .07), (.145, .09), (0, .075, '#F1E8D2')], BRS, (gx + .30, py - .05, ZZ(gx) + .24), 10, rot=(pi / 2, 0, 0)); br.beam((gx + .30, py - .135, ZZ(gx) + .24), (gx + .36, py - .135, ZZ(gx) + .34), .024, .012, '#B4332A', up=(0, -1, 0), ends=False); br.beam((gx + .30, py, ZZ(gx)), (gx + .30, py, ZZ(gx) + .1), .05, .05, BRS, up=(0, -1, 0), ends=False)
    # ---- portholes, with a picture in each. By day the sea is behind them; after dark somebody has put a lamp there
    ph = Bag('port', .70); PZ, PR = 4.27, .385; day, nig = Bag('day', 0, 'glow'), Bag('night', 0, 'glow')
    for b, cx in enumerate(CXS):
        ph.tube([(cx + PR * cos(2 * pi * i / 14), YF - .05, PZ + PR * sin(2 * pi * i / 14)) for i in range(14)], .074, ['#C28A32', '#D9A03E'], 4, closed=True); ph.flat([(cx + PR * cos(2 * pi * i / 12), PZ + PR * sin(2 * pi * i / 12)) for i in range(12)], y=YF - .035, h='#2A2320', g=.3)
        for i in range(5): a = 2 * pi * (i + .3) / 5; ph.dome((cx + (PR + .015) * cos(a), YF - .115, PZ + (PR + .015) * sin(a)), (0, -1, 0), .026, .022, '#F0C568', 4)
        for pts, d, n_ in _glass(b): q = [(cx + a * PR * .93, PZ + c * PR * .93) for a, c in pts]; day.flat(q, y=YF - .046, h=d); nig.flat(q, y=YF - .046, h=n_)
    # ---- lamps
    bk, gd, gn = Bag('brackets', .7), Bag('globes', 0, 'glow'), Bag('globesOff', .7)
    for x in PX:
        bk.tube([(x, YF - .20, 2.80), (x, YF - .42, 2.80), (x, YF - .56, 2.88), (x, YF - .57, 3.0)], .034, BRS, 5); bk.turn([(.03, 0), (.10, .03), (.115, .09), (.09, .10)], BRS, (x, YF - .57, 2.98), 7); c = (x, YF - .57, 3.255); gd.ball(c, (.21, .21, .20), '#FFF6E0', 9, 5, h2='#FFDFA0'); gn.ball(c, (.21, .21, .20), '#C3CFCC', 7, 4); bk.dome((x, YF - .57, 3.44), (0, 0, 1), .04, .05, BRS, 5)
    lan, cord_ = Bag('lanterns', 0, 'glow'), Bag('cord', .1); yl = yc - .34; anchors = (-5.30, -2.48, 0, 2.48, 5.30); zl = lambda x: 5.22 - .30 * min(1, 4 * abs(((x - (-5.30 if x < -2.48 else -2.48 if x < 0 else 0 if x < 2.48 else 2.48)) / (2.82 if abs(x) > 2.48 else 2.48))) * (1 - abs((x - (-5.30 if x < -2.48 else -2.48 if x < 0 else 0 if x < 2.48 else 2.48)) / (2.82 if abs(x) > 2.48 else 2.48)))); cord_.tube([(x, yl + .02, zl(x)) for x in np.linspace(-5.3, 5.3, 21)], .018, '#4A3A2C', 3, cap=False)
    LA = (('round', -4.62, .30, '#C8452F', '#F0913F'), ('tall', -3.10, .20, '#2E8C86', '#8FD6B4'), ('round', -2.02, .24, '#C9891E', '#FFD873'), ('fish', -.62, .30, '#94301A', '#D9702E'), ('round', .52, .20, '#7E4FA0', '#D99BD6'), ('tall', 1.90, .23, '#C9891E', '#FFD267'), ('round', 3.02, .25, '#2E8C86', '#9BE0BE'), ('tall', 4.55, .24, '#B93C55', '#FF9A8C'))
    for kind, x, q, lo, hi in LA: _lantern(lan, cord_, kind, (x, yl, zl(x)), q, lo, hi)
    hoops = [o for o in (w.done(), t.done(), arch.done(), col.done(), fan.done(), rib.done(), cut.done(), rock_.done(), fl.done(), dr.done(), ed.done(), db.done(), br.done(), ph.done(), bk.done(), u.done())]; D, N = [day.done(), gd.done()], [nig.done(), gn.done(), lan.done(), cord_.done()]
    bend(hoops + D + N, .040, .45, 3); return asset('tankRoom', {'body': (None, hoops + grass), 'lamp_day': ((0, YF - .5, 3.2), D), 'lamp_night': ((0, yl, 5.0), N)}, ao=.07, dark=.42, limit=10600)


def _glass(k):
    """four pictures in colored glass, in a unit circle: (outline, by day, after dark)"""
    o = []; W = lambda a0, a1, r0, r1, n=2: [(r1 * cos(lerp(a0, a1, i / n)), r1 * sin(lerp(a0, a1, i / n))) for i in range(n + 1)] + ([(r0 * cos(lerp(a1, a0, i / n)), r0 * sin(lerp(a1, a0, i / n))) for i in range(n + 1)] if r0 > .02 else [(0, 0)]); g = .045
    if k == 0:                                                                                              # a fish going round
        for i in range(8): o.append((W(i * pi / 4 + g, (i + 1) * pi / 4 - g, .52, 1.0), ('#8CD0CF', '#B9E4D8', '#6DB7C4')[i % 3], ('#12505C', '#1F6F70', '#0F3F58')[i % 3]))
        o += [([(-.46, .02), (-.20, .26), (.12, .24), (.34, .0), (.12, -.24), (-.20, -.24)], '#F58B4C', '#D9541E'), ([(.36, .02), (.50, .24), (.47, -.22)], '#F7C35C', '#D98A18'), ([(-.30, .02), (-.24, .09), (-.17, .03), (-.23, -.04)], '#24303A', '#180E0A')]
    if k == 1:                                                                                              # the sun, or a flower
        for i in range(8): a = i * pi / 4 + .2; o.append((W(a + g, a + pi / 4 - g, .62, 1.0, 2), ('#F6D98B', '#F3C0A6')[i % 2], ('#A8741A', '#8E3E22')[i % 2])); o.append(([(.34 * cos(a + .1), .34 * sin(a + .1)), (.62 * cos(a + pi / 8), .62 * sin(a + pi / 8)), (.34 * cos(a + pi / 4 - .1), .34 * sin(a + pi / 4 - .1))], '#EF7D45', '#D04A1C'))
        o.append(([(.28 * cos(i * pi / 4), .28 * sin(i * pi / 4)) for i in range(8)], '#FFE79A', '#F0A828'))
    if k == 2:                                                                                              # a boat
        o += [([(-.98, .02), (-.86, .46), (-.52, .84), (-.10, .98), (-.10, .02)], '#F9DDB4', '#5A3F78'), ([(-.02, .98), (.48, .86), (.84, .50), (.98, .02), (.62, .02)], '#F6C7A8', '#6E3F70'), ([(-.02, .80), (-.02, .02), (.52, .02)], '#FFF7E2', '#E8B25A'), ([(-.62, -.05), (.62, -.05), (.38, -.34), (-.38, -.34)], '#E0563C', '#C03A20'), ([(-.99, -.06), (-.68, -.06), (-.42, -.41), (.42, -.41), (.68, -.06), (.99, -.06), (.88, -.46), (-.88, -.46)], '#6FC0C6', '#175A6A'), ([(-.83, -.54), (.83, -.54), (.45, -.88), (0, -.99), (-.45, -.88)], '#3F97A6', '#0F3F56')]
    if k == 3:                                                                                              # a jellyfish
        for i in range(7): a = i * 2 * pi / 7 - .3; o.append((W(a + g, a + 2 * pi / 7 - g, .66, 1.0, 2), ('#A9C7E8', '#C4D9EE', '#8FB2DD')[i % 3], ('#22366E', '#2F4A88', '#1B2A58')[i % 3]))
        o.append((W(0, pi, 0, .50, 6)[:-1], '#E79CC0', '#B8487E')); o += [([(x - .06, -.06), (x + .06, -.06), (x + .02 + q, -.34), (x + .07, -.58), (x - .03, -.58), (x - .06 + q, -.32)], h, m) for x, q, h, m in ((-.34, .05, '#F3BFD2', '#8E3A78'), (-.11, -.05, '#D48FC6', '#A24C94'), (.12, .05, '#F3BFD2', '#8E3A78'), (.35, -.05, '#D48FC6', '#A24C94'))]
    return o


def _lantern(b, c, kind, p, q, lo, hi):
    """a paper lantern hanging from p. q = its radius"""
    x, y, z = p; c.beam((x, y, z), (x, y, z - .10), .022, .022, '#4A3A2C', up=(0, -1, 0), ends=False)
    if kind == 'fish':
        cz = z - .10 - q * .62; prof = [(-1.0, .10), (-.62, .46), (-.1, .62), (.45, .44), (.80, .13)]; R = []
        for i, (u, a) in enumerate(prof): R.append([b.v((x + u * q, y + a * q * .62 * cos(2 * pi * k / 6), cz + a * q * sin(2 * pi * k / 6)), hexmix(lo, hi, clamp((.1, .9, 1, .8, .2)[i] + .25 * sin(2 * pi * k / 6))), (0, -1, 0)) for k in range(6)])
        for A_, B_ in zip(R, R[1:]):
            for k in range(6): m = (k + 1) % 6; b.f(A_[k], A_[m], B_[m], B_[k])
        for s_ in (-1, 1): i = [b.v((x + .74 * q, y - .01, cz), hi, (0, -1, 0)), b.v((x + 1.30 * q, y - .01, cz + s_ * .44 * q), lo, (0, -1, 0)), b.v((x + 1.08 * q, y - .01, cz + s_ * .06 * q), hi, (0, -1, 0))]; b.f(*i)
        c.dome((x - .58 * q, y - .30 * q, cz + .12 * q), (0, -1, 0), .035, .02, '#1C1412', 5, .9); return
    n = 8; hgt = q * (1.75 if kind == 'round' else 2.7); prof = [(.42, 0), (.88, .18), (1.02, .50), (.86, .84), (.42, 1.0)] if kind == 'round' else [(.60, 0), (.76, .12), (.80, .50), (.76, .88), (.60, 1.0)]; zb = z - .12 - hgt; R = []
    for i, (a, u) in enumerate(prof): e = 1 - abs(u * 2 - 1); R.append([b.v((x + a * q * cos(2 * pi * k / n), y + a * q * sin(2 * pi * k / n), zb + u * hgt), hexmix(shade(lo, -.18 if k % 2 else .0), hi, clamp(e * 1.05 - (.28 if k % 2 else 0))), (cos(2 * pi * k / n), sin(2 * pi * k / n), .01)) for k in range(n)])
    for A_, B_ in zip(R, R[1:]):
        for k in range(n): m = (k + 1) % n; b.f(A_[k], A_[m], B_[m], B_[k])
    for zz, top in ((zb - .03, 0), (zb + hgt - .005, 1)): c.turn([(prof[0][0] * q * 1.12, 0), (prof[0][0] * q * 1.08, .04)] + [(0, .041)] * top, '#3A2A22', (x, y, zz), 6)
    c.beam((x, y, zb - .02), (x, y, zb - .02 - q * .75), .05, .03, hexmix(lo, '#2A1A14', .35), up=(0, -1, 0), ends=False)


def viewBench():
    """to sit and watch them from: a bent-back bench. Its open side, and whoever sits on it, faces the tanks"""
    r = random.Random('viewBench'); b = Bag('bench', .22); cy = 2.35; WD = ('#A8703F', '#B57C48', '#99623A'); A0 = .375; at_ = lambda a, R, z: (R * sin(a), cy - R * cos(a), z); n = 8
    def rail(R0, R1, z0, z1, h, a=A0, nn=n, tilt=0.0):                                                       # a board bent round the arc
        X = [(R0, z0), (R1, z0), (R1, z1 - .02), (R1 - .025, z1), (R0 + .025, z1), (R0, z1 - .02)]; I = b.grid(lambda i, j: at_(lerp(-a, a, j / nn), X[i % 6][0] + tilt * (X[i % 6][1] - z0), X[i % 6][1] + .008 * sin(j * 1.7 + R0 * 9)), 6, nn, lambda i, j: shade(h, .07 * sin(j * 2.3 + i) - (.10 if i % 6 in (0, 1) else 0)), closed=True, look=lambda p: (0, 0, 1), nrm=lambda i, j, m: Vector(at_(lerp(-a, a, j / nn), 1, 0)) .__class__((( X[i][0] - (R0 + R1) / 2) / (R1 - R0) * sin(lerp(-a, a, j / nn)), -(X[i][0] - (R0 + R1) / 2) / (R1 - R0) * cos(lerp(-a, a, j / nn)), (X[i][1] - (z0 + z1) / 2) / (z1 - z0))))
        for j in (0, nn): b.f(*[b.v(b.V[I[j][i]], shade(h, .15), (-cos(A0) if j == 0 else cos(A0), 0, 0)) for i in range(6)])
    for k, (a, c) in enumerate(((2.03, 2.18), (2.195, 2.345), (2.36, 2.52))): rail(a, c, .43, .50, WD[k], A0 + (.006, -.008, .004)[k])
    rail(2.49, 2.565, .725, .865, '#A96E40', A0 + .012, tilt=.12)
    for a in (-.335, .0, .335):
        for R0, zt in ((2.10, .43), (2.46, .43)): b.beam(at_(a, R0 + (.03 if R0 > 2.3 else -.03), 0), at_(a, R0, zt), .085, .085, pick(r, ('#6E452A', '#7A4E30'), .06), up=(0, -1, 0))
        b.beam(at_(a, 2.10, .37), at_(a, 2.47, .37), .06, .09, '#6E452A', ends=False); b.beam(at_(a, 2.50, .44), at_(a, 2.545, .84), .075, .045, '#7A4E30', up=(sin(a), -cos(a), 0))
        b.dome((at_(a, 2.572, .80)[0], at_(a, 2.572, .80)[1], .80), (sin(a), -cos(a), .1), .026, .02, '#D9A03E', 5, .6)
    cu = []
    for k, (a, h, h2, t) in enumerate(((-.17, '#C8563A', '#F4E2BE', .12), (.155, '#2F7C78', '#EDC25C', -.15))):
        o = ell(f'cush{k}', (0, 0, 0), (.0250, .0100, .0245), clay(h, .08), sub=3, power=.58, dents=3, dent=.0016, seed=k); p = Vector(at_(a, 2.31, .765)); M = Euler((.22, t, a)); dab([o], where(lambda x, y, z: sst(.0034, .0022, np.abs(np.abs(x) - .0105)), h2, .95)); move([o], p * .1, tuple(M)); o['w'] = 1; cu.append(o)
        q = Bag(f'pip{k}', .2); m = M.to_matrix()
        for sx in (-1, 1):
            for sz in (-1, 1): q.ball(p + m @ Vector((sx * .228, 0, sz * .222)), .030, h2, 5, 3)
        cu.append(q.done())
    dec = [o for o in cu if not o.get('lock')]
    for o in dec: H._shrink(o, 150)
    body = [b.done()] + cu; bend(body, .012, 1.4, 2); return asset('viewBench', body, ao=.03, dark=.40, limit=1200)


# ================================================================ A. seven shells for the drowned street
LIM = 4149                                                                                                  # what the first shell cost
XW, YW, YFR = 2.5, 1.8, -1.9                                                                                # half width, back wall, front lip
def rows(*zs): return list(zs)
def sheet_(b, us, zs, top, y, pt, look=(0, -1, 0), at_=None, wob=.018):
    """a wall in one skin: columns us, rows zs cut off by top(u)"""
    at_ = at_ or (lambda u, z: (u, y + wob * ns(u, z, y, 2.6), z)); Q = lambda i, j: (us[i], min(zs[j], top(us[i])) if j < len(zs) - 1 else top(us[i])); return b.grid(lambda i, j: at_(*Q(i, j)), len(us) - 1, len(zs) - 1, lambda i, j: pt(*Q(i, j)), look=look)
def hole_(b, I, O, y, pt, ks=(0, .4, 1), deep=.24, edge='#3A302B', wob=.018):
    """a wall between an opening I and a frame O (same number of points), and the thickness of the wall inside it"""
    yy = y if callable(y) else (lambda x: y); n = len(I) - 1; P = lambda i, j: (lerp(I[i][0], O[i][0], ks[j]), lerp(I[i][1], O[i][1], ks[j])); b.grid(lambda i, j: (P(i, j)[0], yy(P(i, j)[0]) + (wob * ns(P(i, j)[0], P(i, j)[1], 1.8, 2.6) if j else 0), P(i, j)[1]), n, len(ks) - 1, lambda i, j: pt(*P(i, j)), look=(0, -1, 0)); c = (sum(p[0] for p in I) / len(I), sum(p[1] for p in I) / len(I))
    if deep: b.grid(lambda i, j: (I[i][0], yy(I[i][0]) + deep * j, I[i][1]), n, 1, lambda i, j: shade(pt(*I[i]), -.18) if j == 0 else edge, look=lambda p: (c[0] - p.x, 0, c[1] - p.z))
def frame_(I, x0, x1, z1, c):
    """push the points of an opening out onto the box x0..x1, 0..z1, seen from c"""
    O = []
    for x, z in I:
        dx, dz = x - c[0], z - c[1]
        if dz <= 0: O.append((x0 if dx < 0 else x1, z)); continue
        q = min(((x1 if dx > 0 else x0) - c[0]) / dx if abs(dx) > 1e-6 else 99, (z1 - c[1]) / dz); O.append((c[0] + dx * q, c[1] + dz * q))
    for k in ((x0, z1), (x1, z1)): i = min(range(len(O)), key=lambda i: (O[i][0] - k[0]) ** 2 + (O[i][1] - k[1]) ** 2); O[i] = k                       # and into both corners
    return O
def side_(b, s_, top, pt, zs, th=.24, out='#6B4A3C', nu=5, y0=-1.84, y1=YW, x=XW):
    """a side wall: painted inside, cut face to the front, plain outside"""
    ys = [lerp(y0, y1, i / nu) for i in range(nu + 1)]; Q = lambda i, j: min(zs[j], top(ys[i])) if j < len(zs) - 1 else top(ys[i]); b.grid(lambda i, j: (s_ * (x + .02 * ns(ys[i], Q(i, j), s_, 2)), ys[i], Q(i, j)), nu, len(zs) - 1, lambda i, j: pt(s_ * (4 + ys[i]), Q(i, j)), look=(-s_, 0, 0))
    b.grid(lambda i, j: (s_ * (x + th * (j > 0)), ys[i], top(ys[i]) if j < 2 else -.25), nu, 2, lambda i, j: shade(out, .10 if j < 2 else -.2), look=(s_, 0, 1)); b.quad([(s_ * x, y0, -.25), (s_ * (x + th), y0, -.25), (s_ * (x + th), y0, top(y0)), (s_ * x, y0, top(y0))], [shade(out, -.2)] * 2 + [shade(out, .05)] * 2, (0, -1, 0))
def crumble(b, pts, th, hexs, r, w=(.30, .48), hgt=.15, y=YW, skip=.12, lean=0.0):
    """loose bricks or stones along the top of a broken wall. pts: function x -> height, x range"""
    f, x0, x1 = pts; x = x0
    while x < x1 - .1:
        q = min(r.uniform(*w), x1 - x)
        if r.random() > skip: a, c = f(x + .02), f(x + q - .02); k = r.uniform(-.04, .04); b.pil([(x + .012, y - .03 + k, a - .03), (x + q - .012, y - .03 + k, c - .03), (x + q - .012, y + th + k, c - .03), (x + .012, y + th + k, a - .03)], (-(c - a) / q, -.10, 1), hgt * r.uniform(.8, 1.2), pick(r, hexs, .10), .035)
        x += q
def crumble_y(b, s_, top, hexs, r, x=XW, th=.24, y0=-1.86, y1=1.7, hgt=.14, w=(.32, .5)):
    y = y0
    while y < y1 - .1: q = min(r.uniform(*w), y1 - y); a, c = top(y + .02), top(y + q - .02); k = r.uniform(-.03, .03); b.pil([(s_ * (x - .02) + k, y + .012, a - .03), (s_ * (x + th) + k, y + .012, a - .03), (s_ * (x + th) + k, y + q - .012, c - .03), (s_ * (x - .02) + k, y + q - .012, c - .03)], (0, -(c - a) / q, 1), hgt * r.uniform(.8, 1.2), pick(r, hexs, .10), .035); y += q
def sand_(name, hf, nx=16, ny=14, hexv='#CDB28A', y1=YW + .04):
    """silt, over whatever floor there is. Where hf dips under 0 the floor shows"""
    b = Bag(name, .2); wv = lambda x, y: sin(y * 10.5 + 1.5 * sin(x * 1.5 + 1) + .8 * sin(x * 3.4)); P = lambda i, j: (lerp(-XW, XW, i / nx), lerp(YFR, y1, j / ny)); h = lambda x, y: hf(x, y) + .016 * wv(x, y); b.grid(lambda i, j: (*P(i, j), h(*P(i, j))), nx, ny, lambda i, j: hexmix(shade(hexv, .16 * wv(*P(i, j))), '#8A7F62', .45 * max(0, ns(*P(i, j), 3, 1.1))), look=(0, 0, 1), skip=lambda i, j: max(h(*P(a, c)) for a in (i, i + 1) for c in (j, j + 1)) < -.035); return b
bump = lambda x, y, cx, cy, rx, ry, a: a * math.exp(-((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2)
def lip_(b, hexs, r, w=(.7, 1.2), z=0.0, h=.25, inset=.04, hang=.0):
    """the cut front of the floor"""
    x = -XW - .24
    while x < XW + .2: q = min(r.uniform(*w), XW + .24 - x); b.wall(x + .008, x + q - .008, z - h, z - .005, YFR + .03, .06, pick(r, hexs, .08), inset, .012); x += q
def life(b, r, stars=(), muss=(), urchins=()):
    """what moved in"""
    for p, n, q in stars: b.g = .3; _star(b, p, n, q)
    for (x, y, z), (nx_, ny_, nz_), k in muss:
        for i in range(k): b.dome((x + r.uniform(-.17, .17), y + r.uniform(-.03, .03), z + r.uniform(-.12, .12)), (nx_ + r.uniform(-.4, .4), ny_, nz_ + r.uniform(-.3, .5)), .07, .16, r.choice(('#2E3A54', '#3B4A66', '#4A3B4E')), 4, .55)
def _star(b, p, n, R, h='#E07A35'):
    M = RM._fr(n); p = Vector(p); c = b.v(p + M @ Vector((0, 0, R * .3)), shade(h, .15), M @ Z); o = [b.v(p + M @ Vector(((R if i % 2 == 0 else R * .40) * cos(i * pi / 5), (R if i % 2 == 0 else R * .40) * sin(i * pi / 5), .01)), h, M @ Vector((cos(i * pi / 5) * .5, sin(i * pi / 5) * .5, 1))) for i in range(10)]
    for i in range(10): b.f(c, o[i], o[(i + 1) % 10])
def weed(name, at_, seed, n=3, L=.055, **k): return RM.tuft(name, tuple(v * .1 for v in at_), n, L, seed, **k)
def droop(name, pts, L, seed): return RM.hang(name, [tuple(v * .1 for v in p) for p in pts], L, seed)
def stain(h, x, z, seed, wet=.55, green='#55755C', low=.9):
    """twelve years of tides on any paint: pale salt high up, green low down, blooms between"""
    a, c = ns(x, z, seed, 1.0), ns(x, z, seed + 9, 2.6); h = hexmix(h, '#E4DFCB', max(0, .15 + .8 * a) * .40); h = hexmix(h, '#5E7467', max(0, c) * .45); h = hexmix(h, green, wet * sm(low, 0, z + .3 * a)); return shade(h, .10 * c)
def finish(name, bags, more=(), glows=(), lim=LIM, amp=.035, seed=1, dark=.42, ao=.06):
    o = [b.done() if isinstance(b, Bag) else b for b in bags]; bend(o + list(glows), amp, .5, seed); return asset(name, o + list(glows) + [q for q in more if q], ao=ao, dark=dark, limit=lim)


def shellHall():
    """a tall narrow hallway. The stair climbs over the front door and stops in the open air"""
    r = random.Random('hall'); DADO = 1.06; UP, LOW, BR = '#A79AB4', '#4F4766', ('#8C6A72', '#9C7A7C', '#775A66'); CR = '#E2D8C0'; w, tr, st, br, fl = Bag('hw', .10), Bag('ht', .16), Bag('hs', .20), Bag('hb', .06), Bag('hf', .34); PEG = Bag('hp', .3)
    pt = lambda x, z: stain(UP if z > DADO + .004 else LOW, x, z, 1); topb = lambda x: float(np.interp(x, [-2.7, -2.0, -1.3, -.6, .2, 1.0, 1.7, 2.7], [4.45, 4.30, 4.02, 3.62, 3.40, 3.55, 3.80, 3.95])) + .10 * ns(x, 1, 1, 2.1); tops = lambda y: float(np.interp(y, [-1.9, -1.2, -.5, .3, 1.0, 1.8], [.75, 1.15, 1.75, 2.6, 3.45, 4.2])) + .07 * ns(y, 5, 1, 2)
    zs = rows(0, .5, DADO, DADO + .008, 1.5, 2.05, 2.6, 3.1, 3.6, 9); DX, DW, DH = .02, .52, 1.96; A_ = [pi - pi * k / 10 for k in range(11)]; I = [(DX - DW, z) for z in (0, .5, DADO, DADO + .008, 1.5)] + [(DX + DW * cos(a), DH + DW * 1.02 * sin(a)) for a in A_] + [(DX + DW, z) for z in (1.5, DADO + .008, DADO, .5, 0)]; O = frame_(I, -.92, .96, 2.92, (DX, DH)); hole_(w, I, O, YW, pt)
    sheet_(w, [-2.5, -2.15, -1.75, -1.35, -.92], zs, topb, YW, pt); sheet_(w, [.96, 1.35, 1.75, 2.15, 2.5], zs, topb, YW, pt); us = sorted({round(p[0], 4) for p in O if p[1] > 2.9} | {-.92, .96}); sheet_(w, us, rows(2.92, 3.2, 9), topb, YW, pt)
    for s_ in (-1, 1): side_(w, s_, tops if s_ < 0 else (lambda y: tops(y) * .96), pt, rows(0, .4, DADO, DADO + .008, 1.7, 2.4, 3.2, 9), out='#6E5560'); crumble_y(br, s_, tops if s_ < 0 else (lambda y: tops(y) * .96), BR, r)
    crumble(br, (topb, -2.7, 2.7), .24, BR, r)
    # the front door: only the frame is left, and the fan of glass above it
    for a, b_, k in (((DX - DW - .05, YW - .03, 0), (DX - DW - .05, YW - .03, DH + .02), 1), ((DX + DW + .05, YW - .03, 0), (DX + DW + .05, YW - .03, DH + .02), 2)): tr.beam(a, b_, .15, .13, CR, up=(0, -1, 0), n=2, wob=.008)
    tr.beam((DX - DW - .14, YW - .04, DH), (DX + DW + .14, YW - .04, DH - .01), .12, .20, CR, up=(0, -1, 0), n=2, wob=.006); tr.tube([(DX + (DW + .05) * cos(a), YW - .03, DH + (DW + .05) * 1.02 * sin(a)) for a in [pi - pi * k / 12 for k in range(13)]], .078, [CR, shade(CR, -.08)], 5)
    tr.tube([(DX + .19 * cos(a), YW + .05, DH + .05 + .19 * sin(a)) for a in [pi * k / 6 for k in range(7)]], .030, CR, 4)
    for k in (1, 2, 3, 4): a = pi * k / 5; tr.beam((DX + .17 * cos(a), YW + .05, DH + .05 + .17 * sin(a)), (DX + .53 * cos(a), YW + .05, DH + .53 * sin(a)), .045, .045, CR, up=(0, -1, 0), ends=False)
    gl = Bag('hg', 0, 'glow')
    for k, h in ((0, '#3E8C8A'), (1, '#C98A3C'), (3, '#8E4A58')): a0, a1 = pi * k / 5 + .06, pi * (k + 1) / 5 - .06; q = [(DX + .22 * cos(a0), DH + .06 + .22 * sin(a0)), (DX + .50 * cos(a0), DH + .02 + .49 * sin(a0)), (DX + .51 * cos((a0 + a1) / 2), DH + .51 * sin((a0 + a1) / 2)), (DX + .50 * cos(a1), DH + .02 + .49 * sin(a1)), (DX + .22 * cos(a1), DH + .06 + .22 * sin(a1))]; gl.flat(q if k != 3 else [q[0], q[1], q[2], (DX + .36 * cos(a1 - .2), DH + .38 * sin(a1 - .2))], y=YW + .06, h=[h, shade(h, -.25), shade(h, -.1), shade(h, .12), h])
    # dado rail, skirting, picture rail
    for a, b_, z, k in ((-2.5, -.70, DADO, .10), (-2.5, -.70, .09, .18), (-2.5, -.78, 3.02, .07)): tr.beam((a, YW - .035, z), (b_, YW - .035, z + r.uniform(-.015, .015)), k, .07, CR, up=(0, -1, 0), n=2, wob=.006)
    tr.beam((.78, YW - .035, 3.05), (1.02, YW - .035, 3.02), .07, .07, CR, up=(0, -1, 0)); tr.beam((-XW + .03, YW, DADO), (-XW + .03, -.55, DADO - .02), .10, .06, CR, up=(1, 0, 0), n=2, wob=.006)
    for x in (-2.28, -1.92, -1.56, -1.20): w.beam((x, YW - .012, .19), (x + .006, YW - .012, DADO - .06), .035, .02, '#3D3650', up=(0, -1, 0), ends=False)
    # hat pegs, all empty, and where the hats were
    PEG.beam((-2.36, YW - .045, 2.36), (-.86, YW - .045, 2.32), .17, .07, '#6E4A34', up=(0, -1, 0), n=3, wob=.008)
    for i in range(6): x = -2.22 + i * .25; z = 2.37 - i * .007; PEG.tube([(x, YW - .07, z), (x, YW - .22, z + .015), (x + r.uniform(-.02, .02), YW - .26, z + .07)], [.030, .026, .034], '#C9973E', 5, g=.5); w.flat([(x + a * (1 + .1 * (i % 3)), z + .085 + b * (1 + .22 * ((i * 2) % 3))) for a, b in ((-.125, 0), (.125, 0), (.12, .028), (.066, .036), (.056, .125), (0, .138), (-.056, .125), (-.066, .036), (-.12, .028))], y=YW - .024, h='#C9BFD2')
    # the stair: thirteen steps, then nothing
    N, x0, run_, rise, YS = 14, 2.46, .213, .292, 1.02; WD = ('#8E5F3E', '#9C6B46', '#82553A'); slope = lambda x: (x0 - x) / run_ * rise; under = lambda x: max(0, slope(x) - .34)
    for i in range(N):
        xa, xb, z = x0 - (i + 1) * run_, x0 - i * run_, (i + 1) * rise; last = i > N - 3; ye = YW - .02 - (.18 if i == N - 1 else 0); st.pil([(xa - .015, YS - .05, z - .06), (xb + .045, YS - .05, z - .06), (xb + .045, ye, z - .06), (xa - .015, ye, z - .06)], (0, 0, 1), .06, pick(r, WD, .08), .018, .3)
        z0a, z0b = under(xa), under(xb); st.quad([(xa, YS, z0a), (xb, YS, z0b), (xb, YS, z - .05), (xa, YS, z - .05)], [shade('#B98A5E', q) for q in (-.12, -.12, .08, .06)], (0, -1, 0), .12); st.quad([(xb, YS, z - rise - .02), (xb, YW, z - rise - .02), (xb, YW, z - .05), (xb, YS, z - .05)], '#6E4731', (1, 0, 0))
    b_ = x0 - N * run_; st.quad([(b_, YS, under(b_)), (b_, YW, under(b_)), (b_, YW, N * rise - .05), (b_, YS, N * rise - .05)], '#5A3A2A', (-1, 0, 0)); st.quad([(b_, YS, under(b_)), (x0 - .34 / rise * run_, YS, 0), (x0 - .34 / rise * run_, YW, 0), (b_, YW, under(b_))], '#4A3024', (-.8, 0, -.6))
    for k, (z, l) in enumerate(((3.72, .24), (3.86, .16), (3.98, .09))): st.beam((b_ + .02, YS + .12 + k * .2, z - .02), (b_ - l, YS + .13 + k * .2, z - .05 - l * .3), .11, .05, WD[k])       # splinters
    st.beam((x0 - .30, YS - .02, .10), (b_ + .05, YS - .02, (x0 - .30 - b_ - .05) / run_ * rise + .10), .15, .05, '#7A4C33', up=(0, -1, 0), n=4, wob=.008)                                      # the string
    for x in (1.62, 1.18): zt = under(x) - .02; st.beam((x, YS - .015, .04), (x + .004, YS - .015, max(.3, zt + .1)), .07, .04, '#7A4C33', up=(0, -1, 0), ends=False)
    tp = under(1.40) - .16; st.wall(1.24, 1.56, .12, tp, YS - .005, .035, '#A0724C', .04, .008); st.ball((1.32, YS - .07, .62), .035, '#C9973E', 6, 3, .5)                                       # a cupboard, for boots
    rail = lambda x: slope(x) + .86; gone = (4, 7, 8, 12, 13)
    for i in range(N):
        x = x0 - (i + .5) * run_; z = (i + 1) * rise
        if i in gone: continue
        lean_ = .10 if i == 9 else 0; st.tube([(x, YS + .02, z), (x + lean_, YS + .02 - lean_ * .6, z + .30), (x + lean_ * 2, YS + .02 - lean_, rail(x) - (.26 if i == 9 else .02))], [.026, .038, .024], CR, 4, cap=False)
    st.tube([(x, YS + .02, rail(x) + .02 * sin(x * 5)) for x in np.linspace(x0 - .05, x0 - 11.4 * run_, 7)], .056, ['#6B3F2B', '#744732'], 6); st.beam((x0 + .0, YS + .02, 0), (x0 + .004, YS + .02, 1.18), .15, .15, '#7A4C33', up=(0, -1, 0)); st.ball((x0, YS + .02, 1.27), .10, '#8E5F3E', 7, 4)
    # chequered tiles, half under the sand
    sz = .42; fl.quad([(-XW, YFR, -.03), (XW, YFR, -.03), (XW, YW + .3, -.03), (-XW, YW + .3, -.03)], '#3B2C28', (0, 0, 1)); hf = lambda x, y: -.075 + bump(x, y, -2.5, 1.8, .9, .8, .38) + bump(x, y, -2.5, -.6, .5, 1.2, .16) + bump(x, y, 2.5, -1.4, .9, 1.1, .20) + bump(x, y, 0, 1.95, .55, .55, .17) + bump(x, y, -.9, -2.1, 1.4, .55, .13) + .05 * ns(x, y, 2, .9)
    for j in range(9):
        for i in range(12):
            x, y = -XW - .02 + i * sz, YFR + j * sz; e = .012
            if hf(x + sz / 2, y + sz / 2) > .05 or r.random() < .04: continue
            fl.quad([(x + e, y + e, r.uniform(-.012, .004)), (x + sz - e, y + e, r.uniform(-.012, .004)), (x + sz - e, min(y + sz - e, YW), r.uniform(-.012, .004)), (x + e, min(y + sz - e, YW), r.uniform(-.012, .004))], hexmix(pick(r, ('#D9CBAE', '#CDBD9E') if (i + j) % 2 else ('#7A3B33', '#6C342E'), .07), '#8FA08A', .25 * max(0, ns(x, y, 1, 1))), (r.uniform(-.04, .04), r.uniform(-.04, .04), 1), .22)
    sd = sand_('hsand', hf); lip_(fl, ('#6E5A5C', '#5E4C52', '#7C686A'), r); lf = Bag('hl', .2); life(lf, r, [((-2.44, .55, .70), (1, 0, .1), .17), ((1.85, YS - .03, .30), (0, -1, 0), .13)], [((-2.38, 1.6, .42), (.5, -.6, .6), 5)])
    walls = [b.done() for b in (w, st)]; ex = [RM.barn('hbn', walls[:1], 12, 5, lambda p, n: .015 < p.z < .075 and abs(p.x) > .10, (.0045, .0085)), RM.barn('hbs', walls[1:], 6, 4, lambda p, n: n.y < -.5 and p.z < .06, (.004, .0075))]
    return finish('shellHall', walls + [tr, br, fl, PEG, sd, lf], weed('hw1', (-2.26, 1.3, .16), 2, 4, .070, a0=-1.6, spread=2.2) + weed('hw2', (2.28, -1.2, .10), 6, 3, .05) + droop('hw3', [(-.30, 1.0, 3.72), (.45, .97, 2.62), (-1.75, 1.74, 2.28)], .075, 4) + ex, [gl.done()], seed=4)


def shellShop():
    """a shop on a corner: small panes in a bow window, a wall of pigeonholes, the end of a counter"""
    r = random.Random('shop'); UP, GR, CR = '#D0A24E', '#2F5E50', '#E6D7B2'; BR = ('#A9654A', '#BB7858', '#935339'); w, sh, ph, br, fl = Bag('sw', .10), Bag('ss', .24), Bag('sp', .16), Bag('sb', .06), Bag('sf', .2)
    pt = lambda x, z: stain(UP, x, z, 3, green='#5E7048'); topb = lambda x: float(np.interp(x, [-2.7, -1.9, -.9, .4, 1.5, 2.1, 2.7], [3.62, 3.72, 3.52, 3.50, 3.58, 3.30, 3.05])) + .05 * ns(x, 1, 4, 2.1); tops = lambda y: float(np.interp(y, [-1.9, -1.0, -.2, .6, 1.8], [.62, .95, 1.65, 2.5, 3.4])) + .07 * ns(y, 5, 7, 2)
    X0, X1, Z0, Z1 = -.52, 1.88, .92, 2.72; sheet_(w, [-2.5, -2.0, -1.5, -1.0, X0], rows(0, .5, 1.1, 1.8, 2.5, 3.1, 9), topb, YW, pt); sheet_(w, [X1, 2.2, 2.5], rows(0, .5, 1.1, 1.8, 2.5, 3.1, 9), topb, YW, pt); sheet_(w, [X0, .1, .7, 1.3, X1], rows(Z1, 3.05, 9), topb, YW, pt); crumble(br, (topb, -2.7, 2.7), .24, BR, r)
    for s_ in (-1, 1): side_(w, s_, tops if s_ < 0 else (lambda y: tops(y) * .9), pt, rows(0, .5, 1.1, 1.8, 2.6, 9), out='#8B5441'); crumble_y(br, s_, tops if s_ < 0 else (lambda y: tops(y) * .9), BR, r)
    # ---- the bow: five leaves on a curve, four panes high
    m = 6; cx, hw = (X0 + X1) / 2, (X1 - X0) / 2; bx = [cx + hw * sin(lerp(-1.18, 1.18, i / m)) / sin(1.18) for i in range(m + 1)]; by = [YW + .06 + .62 * (cos(lerp(-1.18, 1.18, i / m)) - cos(1.18)) / (1 - cos(1.18)) for i in range(m + 1)]; zz = [Z0 + (Z1 - Z0) * k / 4 for k in range(5)]
    sh.grid(lambda i, j: (bx[i], by[i], (.0, Z0)[j]), m, 1, lambda i, j: shade(GR, -.1 if j == 0 else .05), look=(0, -1, 0)); sh.grid(lambda i, j: (bx[i], (by[i] + .05, YW - .10)[j], Z0 + .02), m, 1, lambda i, j: shade(CR, -.08 * (1 - j)), look=(0, 0, 1)); sh.grid(lambda i, j: (bx[i], YW - .10, (Z0 - .09, Z0 + .02)[j]), m, 1, lambda i, j: shade(CR, -.12 * (1 - j)), look=(0, -1, 0))   # stall riser and a deep sill
    for i in range(m): a = Vector((bx[i], by[i], .12)); b_ = Vector((bx[i + 1], by[i + 1], .12)); d = (b_ - a) * .16; n = Vector((-(b_ - a).y, (b_ - a).x, 0)).normalized() * -1; n = n if n.y < 0 else -n; sh.pil([a + d, b_ - d, b_ - d + Z * .62, a + d + Z * .62], n, .035, shade(GR, .10), .04)
    for i in range(m + 1): sh.beam((bx[i], by[i], Z0), (bx[i] + r.uniform(-.012, .012), by[i], Z1 + .02), .075, .075, CR, up=(0, -1, 0), ends=False, n=1)
    for k in range(1, 4):
        for i in range(m):
            if (i, k) in ((1, 2), (4, 3), (2, 1)): sh.beam((bx[i], by[i], zz[k]), (lerp(bx[i], bx[i + 1], .45), lerp(by[i], by[i + 1], .45), zz[k] - .05), .05, .045, CR, up=(0, -1, 0)); continue
            sh.beam((bx[i], by[i], zz[k] + r.uniform(-.01, .01)), (bx[i + 1], by[i + 1], zz[k] + r.uniform(-.01, .01)), .05, .05, CR, up=(0, -1, 0), ends=False)
    sh.tube([(bx[i], by[i] - .02, Z1 + .05) for i in range(m + 1)], .085, CR, 5); sh.beam((X0 - .06, YW - .05, Z1 + .10), (X1 + .06, YW - .05, Z1 + .08), .20, .12, GR, up=(0, -1, 0), n=3, wob=.008); sh.beam((X0 - .10, YW - .06, Z1 + .23), (X1 + .10, YW - .06, Z1 + .21), .07, .20, CR, up=(0, -1, 0), n=2, wob=.006)
    for x in (X0 - .05, X1 + .05): sh.beam((x, YW - .04, 0), (x, YW - .04, Z1 + .06), .14, .12, GR, up=(0, -1, 0), n=2, wob=.008); sh.wall(x - .10, x + .10, Z1 - .02, Z1 + .20, YW - .09, .07, CR, .03)
    gl = Bag('sg', 0, 'glow'); P = lambda i, u, z: (lerp(bx[i], bx[i + 1], u), lerp(by[i], by[i + 1], u) + .03, z); whole = {(0, 0), (0, 3), (3, 3), (5, 0), (5, 2), (4, 1)}; GC = ('#16464C', '#1D5354', '#123C46', '#2A5E56')
    for i in range(m):
        for k in range(4):
            z0, z1 = zz[k] + .02, zz[k + 1] - .02; h = r.choice(GC)
            if (i, k) in whole: q = [P(i, .06, z0), P(i, .94, z0), P(i, .94, z1), P(i, .06, z1)]; gl.quad(q, [shade(h, -.35), shade(h, -.25), shade(h, .02), shade(h, .16)], (0, -1, 0)); continue
            if r.random() < .62:                                                                            # what is left of a pane hangs in a corner of the putty
                u, z, du, dz = r.choice(((.06, z0, 1, 1), (.94, z0, -1, 1), (.06, z1, 1, -1), (.94, z1, -1, -1))); q = [P(i, u, z), P(i, u + du * r.uniform(.45, .8), z), P(i, u + du * .25, z + dz * r.uniform(.08, .16)), P(i, u, z + dz * r.uniform(.2, .36))]; gl.flat([(p[0], p[2]) for p in q], y=(q[0][1] + q[1][1]) / 2, h=[h, shade(h, -.2), shade(h, .15), shade(h, -.1)])
    # ---- pigeonholes: seven across, six up, no two quite square
    A0, A1, B0, B1, YP = -2.44, -.72, .98, 3.06, 1.52; nx, nz = 6, 6; gx = [lerp(A0, A1, i / nx) + (r.uniform(-.018, .018) if 0 < i < nx else 0) for i in range(nx + 1)]; gz = [lerp(B0, B1, k / nz) + (r.uniform(-.018, .018) if 0 < k < nz else 0) for k in range(nz + 1)]; WD = '#8E5F3C'
    ph.quad([(A0, YW - .02, B0), (A1, YW - .02, B0), (A1, YW - .02, B1), (A0, YW - .02, B1)], '#3A2618', (0, -1, 0))
    for i, x in enumerate(gx): e = i in (0, nx); ph.beam((x, (YP + YW) / 2, B0 - .02), (x, (YP + YW) / 2, B1 + .02), .055 if not e else .09, YW - YP, pick(r, (WD, '#9C6B44'), .06), up=(0, -1, 0), ch=.08, ends=False)
    for k, z in enumerate(gz): ph.beam((A0, (YP + YW) / 2 - .01, z), (A1, (YP + YW) / 2 - .01, z + r.uniform(-.01, .01)), YW - YP, .05 if 0 < k < nz else .08, pick(r, (WD, '#A3734A'), .06), ch=.10, ends=False)
    ph.beam((A0 - .06, YP + .14, B1 + .10), (A1 + .06, YP + .14, B1 + .08), .50, .09, '#A3734A', ch=.2); YQ = YW - .09; ph.wall(A0 - .02, A1 + .02, 0, B0 - .04, YQ, .04, shade(GR, -.12), .05, .0); [ph.wall(x0, x1, .14, B0 - .16, YQ - .03, .03, GR, .05) for x0, x1 in ((A0 + .10, (A0 + A1) / 2 - .05), ((A0 + A1) / 2 + .05, A1 - .10))]; [ph.beam((x, YW - .02, B0 - .34), (x, YP + .05, B0 - .05), .09, .08, '#A3734A') for x in (A0 + .10, A1 - .10)]
    PC = ('#E9DDC0', '#D8C9A6', '#C98B7A', '#8FB0B4', '#E3C27A', '#B7A3C4')
    for i in range(nx):
        for k in range(nz):
            x0, x1, z0, z1 = gx[i] + .035, gx[i + 1] - .035, gz[k] + .03, gz[k + 1] - .03; q = r.random(); h = pick(r, PC, .06)
            if q < .30: n = r.randint(1, 3); [ph.pil([(x0 + .01, YP + .03 + .02 * e, z0 + e * .055), (x1 - r.uniform(.01, .06), YP + .05, z0 + e * .055 + r.uniform(-.004, .01)), (x1 - .02, YP + .05, z0 + e * .055 + .045), (x0 + .02, YP + .03, z0 + e * .055 + .045)], (0, -1, .1), .02, pick(r, PC, .06), .008, .08) for e in range(n)]
            elif q < .42: ph.ball(((x0 + x1) / 2, YP + .12, z0 + .08), (.085, .09, .085), h, 6, 4)                                                               # a ball of string, a shell
            elif q < .52: ph.quad([(x0 + .02, YP + .06, z0), (x1 - .05, YP + .10, z0), (x1 - .12, YP + .14, z1 - .03), (x0 + .03, YP + .12, z1 - .07)], h, (0, -1, .2))    # one letter, standing
    for x, q, hh, h in ((-2.02, .24, .26, '#B7A3C4'), (-1.42, .19, .20, '#C98B7A')): z = B1 + .14; ph.turn([(q * .94, 0), (q * .94, hh), (q * 1.06, hh, shade(h, .2)), (q * 1.04, hh + .08), (0, hh + .10)], h, (x, YP + .14, z), 9); ph.tube([(x + q * 1.0 * cos(a), YP + .14 + q * 1.0 * sin(a), z + hh * .5) for a in [pi + pi * k / 6 for k in range(7)]], .016, '#E6D7B2', 3, cap=False)     # hat boxes nobody could reach
    for x, l in ((.15, .62), (1.05, .40)): sh.beam((x, YW + .2, topb(x) - .14), (x + .02, YW - l, topb(x) - .16), .17, .19, '#7A5236', n=1)                                         # joists, broken off short
    # ---- counter end, with a bell to ring
    C0, D0, D1, H_ = 1.78, .50, 1.40, 1.0; ph.beam((C0 - .10, (D0 + D1) / 2, H_ - .02), (XW + .02, (D0 + D1) / 2, H_ - .02), D1 - D0 + .16, .09, '#A3734A', n=1); ph.wall(C0, XW, 0, H_ - .06, D0 + .02, .04, GR, .04, 0, g=.24); ph.quad([(C0, D0, 0), (C0, D1, 0), (C0, D1, H_ - .06), (C0, D0, H_ - .06)], shade(GR, -.05), (-1, 0, 0)); ph.wall(C0 + .09, C0 + .56, .14, H_ - .18, D0 - .02, .03, shade(GR, .14), .05, g=.24); ph.wall(C0 - .06, XW, 0, .10, D0 - .02, .05, '#24463C', .02)
    ph.turn([(.11, 0, '#7A4C33'), (.11, .035), (.085, .05, '#D9A03E'), (.075, .10), (.035, .145), (0, .15)], '#7A4C33', (C0 + .12, D0 + .20, H_ + .025), 8, g=.6); ph.ball((C0 + .12, D0 + .20, H_ + .19), .022, '#D9A03E', 5, 3, .6); ph.slab(C0 + .30, C0 + .62, D0 + .1, D0 + .34, H_ + .02, .05, '#D8C9A6', .02, .02, rot=.2)
    # ---- wide boards, a few sprung
    hf = lambda x, y: -.085 + bump(x, y, -2.5, -1.0, .5, 1.1, .17) + bump(x, y, 2.5, -1.6, .8, .8, .24) + bump(x, y, .7, 1.75, .9, .28, .20) + bump(x, y, .5, -2.1, 1.3, .5, .13) + bump(x, y, -2.4, 1.7, .5, .6, .15) + .05 * ns(x, y, 6, .9); fl.quad([(-XW, YFR, -.05), (XW, YFR, -.05), (XW, YW, -.05), (-XW, YW, -.05)], '#2A1C14', (0, 0, 1)); fl.quad([(X0, YW - .1, -.012), (X1, YW - .1, -.012), (X1, YW + .75, -.012), (X0, YW + .75, -.012)], '#6E4E36', (0, 0, 1)); y = YFR + .02; WF = ('#9C7048', '#8A6040', '#AC8056', '#7C5638')
    while y < YW - .05:
        q = min(r.uniform(.25, .33), YW - y); cut_ = [-XW] + sorted(r.sample([-1.6, -1.1, -.5, .2, .8, 1.3, 1.8], r.randint(1, 2))) + [XW]
        for a, b_ in zip(cut_, cut_[1:]): fl.slab(a + .008, b_ - .008, y + .008, y + q - .008, -.05, .05 + r.uniform(-.006, .006), pick(r, WF, .08), .016, .006, .22)
        y += q
    sd = sand_('ssand', hf); lip_(fl, ('#6E4B31', '#7C5638', '#5E4029'), r, (1.0, 1.7)); lf = Bag('sl', .2); life(lf, r, [((1.35, YW - .13, .55), (0, -1, 0), .13), ((-2.45, .1, .5), (1, 0, 0), .14)], [((2.30, 1.62, .25), (-.4, -.6, .6), 5)]); walls = [b.done() for b in (w, sh)]
    ex = [RM.barn('sbn', walls, 14, 5, lambda p, n: .015 < p.z < .085 and n.y < -.5, (.0045, .0085))]
    return finish('shellShop', walls + [ph, br, fl, sd, lf], weed('sw1', (-.58, 1.62, .02), 2, 3, .055) + weed('sw2', (2.20, -1.2, .10), 6, 3, .05) + droop('sw3', [(X0 + .3, YW - .11, Z0), (X1 - .35, YW - .11, Z0), (A1 - .2, YP - .1, B1 + .02)], .06, 4) + ex, [gl.done()], seed=7)


def shellKitchen():
    """the big low kitchen: a brick range you could stand inside, a rail for pans, blue and cream tiles"""
    r = random.Random('kitchen'); PL, BL, CM, BR = '#E3D8BC', '#4F7FA6', '#EADFC6', ('#B4633F', '#C4744C', '#9C5236', '#BE6A48'); TT = 1.98; w, t, b_, ir, fl, st = Bag('kw', .10), Bag('kt', .60), Bag('kb', .06), Bag('ki', .45), Bag('kf', .28), Bag('kst', .22)
    pt = lambda x, z: stain(PL, x, z, 5, green='#6B8468', wet=.4); topb = lambda x: float(np.interp(x, [-2.7, -2.1, -1.4, 1.5, 2.1, 2.7], [2.75, 2.95, 3.10, 3.15, 2.86, 2.60])) + .05 * ns(x, 1, 4, 2.1); tops = lambda y: float(np.interp(y, [-1.9, -1.0, -.2, .8, 1.8], [.70, 1.0, 1.5, 2.2, 2.7])) + .07 * ns(y, 5, 7, 2)
    # ---- chimney breast: the arch, courses of brick, the taper into the flue
    CX, HW, RW, SP = .10, 1.22, .86, 1.14; YB_ = YW - .30; top_c = 4.36; wd = lambda z: float(np.interp(z, [0, 2.45, 2.62, 3.5, 4.5], [HW, HW, HW - .10, .62, .56])); A_ = [pi - pi * k / 10 for k in range(11)]; arc = lambda a, R: (CX + R * cos(a), SP + R * .82 * sin(a))
    w.quad([(CX - HW, YB_ + .02, 0), (CX - RW, YB_ + .02, 0), (CX - RW, YB_ + .02, SP), (CX - HW, YB_ + .02, SP)], '#6E4A38', (0, -1, 0)); w.quad([(CX + RW, YB_ + .02, 0), (CX + HW, YB_ + .02, 0), (CX + HW, YB_ + .02, SP), (CX + RW, YB_ + .02, SP)], '#6E4A38', (0, -1, 0)); I = [arc(a, RW) for a in A_]; O = frame_(I, CX - HW, CX + HW, 2.45, (CX, SP)); O[0] = (CX - HW, SP); O[-1] = (CX + HW, SP); hole_(w, I, O, YB_ + .02, lambda x, z: '#6E4A38', ks=(0, 1), deep=0)
    w.grid(lambda i, j: (CX + (i * 2 - 1) * wd((2.45, 2.62, 3.5, top_c)[j]), YB_ + .02 + (.0, .02, .12, .14)[j], (2.45, 2.62, 3.5, top_c)[j]), 1, 3, '#6E4A38', look=(0, -1, 0))
    for s_ in (-1, 1): w.grid(lambda i, j: (CX + s_ * wd((0, 2.45, 2.62, 3.5, top_c)[j]), (YB_ + .02, YW + .25)[i], (0, 2.45, 2.62, 3.5, top_c)[j]), 1, 4, '#7A5240', look=(s_, 0, 0))
    IN = [(CX - RW, 0), (CX - RW, SP * .5)] + I + [(CX + RW, SP * .5), (CX + RW, 0)]; soot = lambda x, z: hexmix('#7A4A38', '#1C1412', clamp(.45 + z * .45)); w.grid(lambda i, j: (IN[i][0], lerp(YB_ + .02, YW + .42, j / 2), IN[i][1]), len(IN) - 1, 2, lambda i, j: hexmix(soot(*IN[i]), '#120D0C', .35 * j), look=lambda p: (CX - p.x, 0, SP * .6 - p.z)); w.grid(lambda i, j: (CX + (i - 2) / 2 * (RW + .02), YW + .42, j / 3 * 2.0), 4, 3, lambda i, j: hexmix('#5A3830', '#120D0C', clamp(.25 + j * .3)), look=(0, -1, 0))
    k = 0; z = .02; H0 = .215
    while z < top_c - .08:                                                                                   # bricks in courses, stopping short of the arch; small panels left bare to save them
        x0, x1 = CX - wd(z + .1), CX + wd(z + .1); yb = YB_ + float(np.interp(z, [0, 2.62, 3.5, 4.5], [0, .04, .12, .14])); x = x0 - (.19 if k % 2 else 0)
        while x < x1 - .05:
            a, c = max(x, x0) + .012, min(x + .38, x1) - .012; mz = z + H0 / 2; x += .38
            if z < SP + RW * .82 + .20:
                lim = RW + .17 if mz < SP else ((RW + .20) * math.sqrt(max(0, 1 - ((mz - SP) / ((RW + .20) * .82 + .02)) ** 2)) if mz - SP < (RW + .20) * .82 else 0)
                if a < CX < c: (a, c) = (a, CX - lim) if CX - lim - a > .06 else (CX + lim, c) if c - CX - lim > .06 else (0, 0) if lim else (a, c)
                elif c <= CX: c = min(c, CX - lim) if lim else c
                else: a = max(a, CX + lim) if lim else a
            if c - a < .07 or r.random() < .035: continue
            b_.wall(a, c, z + .012, z + H0 - .012, yb + .02, r.uniform(.035, .065), hexmix(pick(r, BR, .10), '#3A2A24', .35 * math.exp(-((mz - 2.1) / .5) ** 2) * (abs(x - CX) < 1.0)), .022, .006)
        z += H0; k += 1
    nb = 13
    for i in range(nb): a0, a1 = pi - pi * i / nb - .02, pi - pi * (i + 1) / nb + .02; key = i == nb // 2; b_.pil([(*(lambda q: (q[0], YB_ + .0, q[1]))(arc(a, R)),) for a, R in ((a0, RW), (a0, RW + (.30 if key else .22)), (a1, RW + (.30 if key else .22)), (a1, RW))], (0, -1, 0), .10 if key else .07, pick(r, ('#C98457', '#B9724A', '#D39263'), .08), .022)
    for s_ in (-1, 1):
        for k in range(5): b_.wall(CX + s_ * (RW + .085) - .085, CX + s_ * (RW + .085) + .085, k * SP / 5 + .012, (k + 1) * SP / 5 - .012, YB_, .07, pick(r, ('#C98457', '#B9724A'), .08), .022, .005)
    # the shelf over it, a fire basket, a crane for the kettle
    st.beam((CX - HW - .14, YB_ - .10, 2.38), (CX + HW + .14, YB_ - .10, 2.34), .34, .15, '#6E4A32', n=4, wob=.012); [st.beam((CX + s_ * (HW - .12), YB_ - .02, 2.02), (CX + s_ * (HW - .12), YB_ - .16, 2.29), .12, .10, '#5E3F2B', up=(0, -1, 0)) for s_ in (-1, 1)]
    for s_ in (-1, 1): ir.beam((CX + s_ * .42, YW - .10, .0), (CX + s_ * .42, YW - .10, .42), .05, .05, '#3A3B40', up=(0, -1, 0)); ir.ball((CX + s_ * .42, YW - .10, .46), .05, '#4A4B50', 5, 3)
    for z in (.16, .28): ir.tube([(CX - .42, YW - .10, z), (CX, YW - .14, z - .01), (CX + .42, YW - .10, z)], .022, '#3A3B40', 4, cap=False)
    for x, q in ((-.18, .10), (.05, .12), (.24, .09)): b_.ball((CX + x, YW + .04, .10), (q * 1.3, q, q * .8), '#2A2422', 5, 3)
    # ---- the rail: hooks, two pans, a ladle and an empty hook
    RZ, RY = 2.86, YB_ - .34; ir.tube([(CX - 1.12, RY, RZ + .02), (CX, RY, RZ - .02), (CX + 1.12, RY, RZ)], .034, '#4A4B50', 5)
    for x in (-1.0, 1.0): ir.tube([(CX + x, RY, RZ), (CX + x, RY + .02, RZ + .5), (CX + x * .62, YB_ + .1, 3.38)], .020, '#4A4B50', 4, cap=False)
    CO = '#C8743E'
    for x, kd in ((-.88, 'pan'), (-.46, 'none'), (-.12, 'small'), (.30, 'ladle'), (.60, 'none'), (.92, 'pan')):
        x += CX; ir.tube([(x, RY, RZ + .05), (x + .03, RY, RZ + .02), (x, RY, RZ - .09), (x - .02, RY, RZ - .15), (x + .02, RY, RZ - .17)], .017, '#55565C', 4, cap=False); z = RZ - .15
        if kd in ('pan', 'small'):
            q = .225 if kd == 'pan' else .155; ck = {-.88: '#5E93B4', -.12: '#E8DCC0', .92: '#CF7A3C'}[round(x - CX, 2)]; tw = r.uniform(-.12, .12); c = Vector((x + tw * .5, RY - .03, z - .30 - q)); ir.beam((x, RY - .02, z), (x + tw * .3, RY - .02, z - .34), .05, .03, '#4A3A30', up=(0, -1, 0)); ir.turn([(0, 0), (q * .9, .0), (q, .05), (q * 1.04, .13), (q * .94, .13, shade(ck, -.25)), (q * .84, .03), (0, .035)], ck, c + Vector((0, .06, 0)), 10, rot=(pi / 2, 0, tw), g=.55)
        elif kd == 'ladle': ir.beam((x, RY - .01, z), (x + .02, RY - .01, z - .42), .032, .022, CO, up=(0, -1, 0), g=.5); ir.ball((x + .02, RY - .04, z - .47), (.075, .06, .06), CO, 6, 4, .5)
    # ---- back wall either side, tiled to the shoulder
    for a, c in ((-2.5, CX - HW), (CX + HW, 2.5)): us = [a, (a + c) / 2, c]; sheet_(w, us, rows(0, .7, 1.4, TT, 2.4, 9), topb, YW, lambda x, z: '#8A8272' if z < TT + .001 else pt(x, z))
    for s_ in (-1, 1): w.grid(lambda i, j: (CX + s_ * lerp(HW + .02, .60, i / 2), YW, lerp(2.3, topb(CX + s_ * lerp(HW + .02, .60, i / 2)), j)), 2, 1, lambda i, j: pt(CX + s_ * 1.0, 2.4 + j * .5), look=(0, -1, 0))
    b2 = Bag('kc', .06); SC = ('#BEB49C', '#A79D88', '#CFC5AC'); crumble(b2, (topb, -2.72, CX - .75), .24, SC, r); crumble(b2, (topb, CX + .8, 2.72), .24, SC, r); crumble(b2, (lambda x: top_c - .02, CX - .58, CX + .58), .30, BR, r, (.26, .4), .2, YB_ + .2, 0)
    sz = .215
    for a, c in ((-2.5, CX - HW), (CX + HW, 2.5)):
        n = round((c - a) / sz); q = (c - a) / n
        for i in range(n):
            for j in range(9):
                x, z = a + i * q, .02 + j * .2165; e = .009
                if r.random() < .10 + .05 * (j > 6) or (a > 0 and .62 < z < 1.1 and x > 1.36): continue
                h = hexmix(pick(r, (BL, '#467398', '#5B8BB0') if (i + j) % 2 else (CM, '#DDD0B2'), .05), '#6B8468', .4 * sm(.7, 0, z)); y = YW - .012 - r.uniform(0, .010); t.quad([(x + e, y, z + e), (x + q - e, y, z + e), (x + q - e, y, z + .2165 - e), (x + e, y, z + .2165 - e)], [shade(h, r.uniform(-.05, .08)) for _ in range(4)], (r.uniform(-.06, .06), -1, r.uniform(-.06, .06)), .30)
        t.beam((a, YW - .025, TT + .01), (c, YW - .025, TT + .005), .06, .05, '#35597A', up=(0, -1, 0), ends=False)
    for s_ in (-1, 1): f = tops if s_ < 0 else (lambda y: tops(y) * 1.05); side_(w, s_, f, pt, rows(0, .5, 1.1, 1.8, 9), out='#9A907A'); crumble_y(b2, s_, f, SC, r)
    # ---- plate rack on the left, stone sink on the right
    st.beam((-2.46, YW - .13, 2.30), (-1.28, YW - .13, 2.27), .22, .05, '#7A5236', n=2, wob=.006); st.beam((-2.46, YW - .22, 2.42), (-1.28, YW - .22, 2.39), .04, .03, '#7A5236', up=(0, -1, 0))
    for x, h, q in ((-2.24, '#E6D9BC', .17), (-1.90, '#7FA3B8', .19), (-1.50, '#E6D9BC', .16)): st.turn([(q * .5, -.03, h), (q, .01), (q * .99, .03), (q * .70, .008, '#4F7FA6' if h[1] == 'E' else '#EADFC6'), (q * .62, .004, h), (0, .004)], h, (x, YW - .07, 2.33 + q), 10, rot=(pi / 2 - .16, 0, 0), g=.6)
    S0, S1, SY = 1.50, 2.48, 1.02; G_ = '#A9A797'; st.slab(S0, S1, SY, YW, .74, .30, G_, .03, .01, .3); st.flat([(S0 + .10, SY + .10), (S1 - .10, SY + .10), (S1 - .10, YW - .12), (S0 + .10, YW - .12)], z=1.046, h=['#4A5450', '#56605A', '#2C3634', '#26302E'], g=.6); st.wall(S0, S1, .76, 1.02, SY + .02, .05, shade(G_, .06), .04, .01)
    for x in (S0 + .14, S1 - .16): [st.wall(x - .12, x + .12, k * .185 + .008, (k + 1) * .185 - .006, SY + .10, .05, pick(r, BR, .08), .02) for k in range(4)]
    ir.tube([(1.96, YW - .03, 1.42), (1.96, YW - .22, 1.44), (1.96, YW - .30, 1.38), (1.96, YW - .30, 1.27)], [.035, .035, .035, .045], '#D09A3C', 5, g=.6); ir.beam((1.87, YW - .16, 1.52), (2.05, YW - .16, 1.52), .035, .03, '#D09A3C'); st.turn([(.09, 0), (.10, .03), (.09, .20), (.095, .22)], '#7FA3B8', (1.68, 1.30, 1.04), 7, g=.6)
    # ---- quarry tiles
    sz = .5; hf = lambda x, y: -.085 + bump(x, y, -2.5, 1.6, .7, .7, .30) + bump(x, y, -2.6, -.8, .6, 1.0, .18) + bump(x, y, 2.5, -1.3, .8, 1.2, .24) + bump(x, y, -.6, -2.1, 1.5, .5, .13) + bump(x, y, .1, 1.7, .6, .3, .10) + .05 * ns(x, y, 4, .9); fl.quad([(-XW, YFR, -.04), (XW, YFR, -.04), (XW, YW, -.04), (-XW, YW, -.04)], '#4A372C', (0, 0, 1)); fl.quad([(CX - RW, YB_ - .02, .008), (CX + RW, YB_ - .02, .008), (CX + RW, YW + .44, .008), (CX - RW, YW + .44, .008)], ['#5A443A', '#5A443A', '#1E1614', '#1E1614'], (0, 0, 1))
    for j in range(8):
        for i in range(-1, 10):
            x, y = -XW + i * sz + (.25 if j % 2 else 0), YFR + j * .465; a, c = max(-XW, x), min(XW, x + sz)
            if c - a < .1 or hf((a + c) / 2, y + .2) > .05: continue
            z = r.uniform(-.012, .003); fl.quad([(a + .012, y + .012, z), (c - .012, y + .012, z), (c - .012, min(y + .453, YW), z), (a + .012, min(y + .453, YW), z)], [pick(r, ('#A8684A', '#B87858', '#98593F', '#A2735A'), .05)] * 4, (r.uniform(-.04, .04), r.uniform(-.04, .04), 1), .24)
    sd = sand_('ksand', hf, 14, 12); lip_(fl, ('#8A5A42', '#7A4E3A', '#95664C'), r); lf = Bag('kl', .2); life(lf, r, [((1.14, YB_ - .03, .62), (0, -1, 0), .13)], [((-2.36, 1.62, .40), (.5, -.6, .6), 5)]); walls = [b.done() for b in (w, b_)]
    ex = [RM.barn('kbn', walls[1:], 9, 5, lambda p, n: .01 < p.z < .07 and n.y < -.5, (.0045, .0080))]
    return finish('shellKitchen', walls + [t, b2, ir, fl, st, sd, lf], weed('kw1', (-2.30, 1.2, .14), 2, 3, .06, a0=-1.6, spread=2.2) + weed('kw2', (2.30, -1.0, .14), 6, 3, .05) + droop('kw3', [(CX - 1.0, YB_ - .26, 2.29), (CX + .75, YB_ - .26, 2.28)], .06, 4) + ex, seed=9)


def shellBed():
    """up under the roof: slates coming down on both sides, a dormer with one curtain, a striped paper letting go in strips"""
    r = random.Random('bed'); A_, B_ = '#D79A98', '#EFE2C8'; SL = ('#4F5C6A', '#5E6B78', '#44505E', '#68737C'); CR = '#E4D8BE'; w, rf, tr, ir, fl, cu = Bag('bw', .10), Bag('brf', .22), Bag('bt', .16), Bag('bi', .42), Bag('bf', .16), Bag('bc', .06)
    RX, RZ = -.15, 4.15; T = lambda x: RZ - (abs(x - RX) * (1.045 if x < RX else 1.0)); D0, D1, DZ, DP = .98, 2.06, 2.66, 3.24; DC = (D0 + D1) / 2; dorm = lambda x: DP - abs(x - DC) * (DP - DZ) / ((D1 - D0) / 2) if D0 <= x <= D1 else 0; top = lambda x: max(T(x), dorm(x)); W0, W1, WZ0, WZ1 = D0 + .13, D1 - .13, 1.46, 2.52; CX = .10; F0, F1, FZ = CX - .46, CX + .46, 1.00
    # ---- the paper: every stripe is its own strip
    marks_ = [-XW, F0, F1, W0, W1, XW]; xs = []
    for a, b in zip(marks_, marks_[1:]): n = max(1, round((b - a) / .185)); xs += [lerp(a, b, i / n) for i in range(n)]
    xs.append(XW); peel = {3: 1.32, 6: 2.05, 9: 2.75, 18: 2.35, 26: 1.15}
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        h = A_ if i % 2 else B_; mid = (a + b) / 2; spans = [(0, 9)]
        if F0 <= mid <= F1: spans = [(FZ, 9)]
        if W0 <= mid <= W1: spans = [(0, WZ0), (WZ1, 9)]
        for z0, z1 in spans:
            m = max(1, round((min(z1, top(mid)) - z0) / .85)); P = lambda q, j: (lerp(a, b, q), YW + .015 * ns(lerp(a, b, q), j, 1, 1.6), lerp(z0, min(z1, top(lerp(a, b, q))), j / m)); bare = peel.get(i, 99)
            w.grid(P, 1, m, lambda q, j: stain(h, P(q, j)[0], P(q, j)[2], 2, green='#7E8A62', wet=.5), look=(0, -1, 0))
        if i in peel:                                                                                       # plaster where it was, and the strip itself folded over on its own back
            z = peel[i]; t = top(mid) - .08; e = .012; w.grid(lambda q, j: (lerp(a + e, b - e, q), YW - .012, lerp(z, min(t, z + 1.05), j / 2) + (.06 * (q - .5) if j == 2 else 0)), 1, 2, lambda q, j: shade('#B3A68C', .06 * (j - 1)), look=(0, -1, 0)); L = r.uniform(.50, .80); C = [(0, 0), (.03, .10), (.10, .15), (.18, .10), (.20, -.04), (.17, -.30 * L), (.20, -.62 * L), (.27, -.82 * L), (.24, -.98 * L)]; sw = r.uniform(-.10, .10)
            w.grid(lambda q, j: (lerp(a + .005, b - .005, q) + sw * (j / 8) ** 2, YW - .02 - C[j][0] - .03 * q, z + C[j][1] + .03 * q), 1, 8, lambda q, j: shade('#DCCDAC', -.16 + .05 * j), look=(0, -1, .2)); w.grid(lambda q, j: (lerp(a + .005, b - .005, q) + sw * (j / 8) ** 2, YW - .012 - C[j][0] - .03 * q, z + C[j][1] + .03 * q), 1, 8, h, look=(0, .2, 1))
    tr.beam((-XW, YW - .03, .10), (F0 - .02, YW - .03, .09), .20, .06, CR, up=(0, -1, 0), n=2, wob=.006); tr.beam((F1 + .02, YW - .03, .10), (XW, YW - .03, .11), .20, .06, CR, up=(0, -1, 0), n=2, wob=.006)
    # ---- a small iron fireplace, just big enough for one scuttle
    I = [(CX - .30, 0), (CX - .30, .36)] + [(CX + .30 * cos(a), .42 + .30 * sin(a)) for a in [pi - pi * k / 8 for k in range(9)]] + [(CX + .30, .36), (CX + .30, 0)]; hole_(ir, I, frame_(I, F0, F1, FZ, (CX, .40)), YW - .045, lambda x, z: shade('#74808A', .10 * ns(x, z, 2, 3)), ks=(0, 1), deep=.34, edge='#141011'); ir.quad([(CX - .34, YW + .28, 0), (CX + .34, YW + .28, 0), (CX + .34, YW + .28, .8), (CX - .34, YW + .28, .8)], ['#3E302A', '#3E302A', '#141011', '#141011'], (0, -1, 0)); ir.quad([(CX - .34, YW - .05, .008), (CX + .34, YW - .05, .008), (CX + .34, YW + .3, .008), (CX - .34, YW + .3, .008)], '#2C2321', (0, 0, 1))
    ir.tube([(CX + .335 * cos(a), YW - .055, .42 + .335 * sin(a)) for a in [pi - pi * k / 8 for k in range(9)]], .024, '#98A2A6', 4, cap=False); tr.beam((F0 - .08, YW - .13, FZ + .04), (F1 + .08, YW - .13, FZ + .03), .24, .08, CR, n=2, wob=.004)
    for s_ in (-1, 1): tr.beam((CX + s_ * .50, YW - .05, 0), (CX + s_ * .50, YW - .05, FZ), .10, .10, CR, up=(0, -1, 0)); [ir.quad([(CX + s_ * .385 - .055, YW - .055, z), (CX + s_ * .385 + .055, YW - .055, z), (CX + s_ * .385 + .055, YW - .055, z + .11), (CX + s_ * .385 - .055, YW - .055, z + .11)], pick(r, ('#D9B25E', '#7FA3A0'), .05), (0, -1, 0), .3, .6) for z in (.10, .23, .36, .49)]
    for x in (-.16, -.05, .06, .17): ir.beam((CX + x, YW - .02, .04), (CX + x, YW - .04, .23), .026, .026, '#2C3034', up=(0, -1, 0), ends=False)
    ir.beam((CX - .26, YW - .03, .22), (CX + .26, YW - .03, .23), .035, .03, '#3A4046', up=(0, -1, 0), ends=False); ir.beam((CX - .26, YW - .03, .06), (CX + .26, YW - .03, .06), .035, .03, '#3A4046', up=(0, -1, 0), ends=False); [ir.ball((CX + x, YW + .08, .13), (.09, .08, .07), '#241E1D', 5, 3) for x in (-.13, .03, .16)]
    # ---- the roof: slates in two courses, thick at the edge, and the barge boards
    YA, YZ = YW - .52, YW + .26
    def slope(xa, xb, za, zb, y0, y1, nc, nr=2, drop=()):
        d = Vector((xb - xa, 0, zb - za)); n = Vector((-(zb - za), 0, xb - xa)).normalized(); n = n if n.z > 0 else -n
        for i in range(nc):
            for j in range(nr):
                if (i, j) in drop: continue
                a, b = i / nc - .02, (i + 1) / nc - .004; c, e = lerp(y0, y1, j / nr) + .008, lerp(y0, y1, (j + 1) / nr) - .008; o_ = r.uniform(-.02, .02); lift = n * .05; P = lambda f, y, k: Vector((xa, y, za)) + d * f + lift * k; rf.pil([P(a, c + o_, 1.6), P(b, c + o_, .4), P(b, e, .4), P(a, e, 1.6)], n, .07, pick(r, SL, .10), .022)
        rf.quad([(xa, y0, za - .02), (xb, y0, zb - .02), (xb, y1, zb - .02), (xa, y1, za - .02)], '#3B2E28', n); rf.quad([(xa, y0, za - .02), (xb, y0, zb - .02), (xb, y1, zb - .02), (xa, y1, za - .02)], '#3B2E28', -n)
    ev = -2.92; slope(ev, RX, T(ev), T(RX), YA, YZ, 9, 2, {(6, 0), (7, 0), (2, 1)}); slope(D0 - .10, RX, T(D0 - .10), T(RX), YA, YZ, 4, 2, {(1, 0)}); slope(2.92, D1 - .02, T(2.92), T(D1 - .02), YA, YZ, 3, 2)
    BB = '#8A6448'
    for a, b in ((ev - .03, RX + .04), (2.95, D1 + .02), (D0 - .03, RX - .04)): tr.beam((a, YA + .02, T(a) - .10), (b, YA + .02, T(b) - .10), .20, .07, BB, up=(0, -1, 0), n=3, wob=.012)
    for x in (-2.35, -1.75, -1.15, -.55, .40): tr.beam((x, YA + .10, T(x) - .13), (x, YW, T(x) - .13), .10, .13, '#6E4E38', ends=False)                                                 # rafters
    tr.beam((RX, YZ + .05, RZ + .05), (RX, YA - .12, RZ + .03), .17, .17, '#6E4E38'); tr.beam((RX - 1.03, YW - .16, RZ - 1.10), (RX + 1.03, YW - .16, RZ - 1.13), .15, .12, '#7A583E', up=(0, -1, 0), n=2, wob=.01)
    # ---- the dormer
    YD = YW - .30; slope(D0 - .12, DC, DZ - .10, DP, YD - .10, YZ, 2, 1); slope(D1 + .12, DC, DZ - .10, DP, YD - .10, YZ, 2, 1)
    for a in (D0 - .13, D1 + .13): tr.beam((a, YD - .09, DZ - .19), (DC, YD - .09, DP - .08), .13, .06, CR, up=(0, -1, 0))
    for x in (D0 + .03, D1 - .03): tr.beam((x, YD + .16, WZ0 - .12), (x, YD + .16, DZ), .12, .34, CR, up=(0, -1, 0), n=1)
    for x in (W0, W1): tr.beam((x, YW + .03, WZ0), (x, YW + .03, WZ1), .09, .09, CR, up=(0, -1, 0), ends=False)
    tr.beam((D0 - .06, YW - .10, WZ0 - .02), (D1 + .06, YW - .10, WZ0 - .03), .34, .07, CR, n=2, wob=.005); tr.beam((W0 - .05, YW + .01, WZ1 + .02), (W1 + .05, YW + .01, WZ1 + .01), .10, .12, CR, up=(0, -1, 0)); tr.beam((DC + .01, YW + .06, WZ0), (DC, YW + .06, WZ1), .055, .055, CR, up=(0, -1, 0), ends=False); tr.beam((W0, YW + .06, 1.99), (DC, YW + .06, 2.0), .05, .05, CR, up=(0, -1, 0), ends=False); tr.beam((DC, YW + .06, 2.0), (W1 - .16, YW + .06, 1.93), .05, .05, CR, up=(0, -1, 0))
    gl = Bag('bg', 0, 'glow'); gl.flat([(W0 + .03, 2.03), (DC - .03, 2.03), (DC - .03, 2.48), (W0 + .03, 2.48)], y=YW + .09, h=['#123C46', '#16464C', '#2A6A68', '#1D5354']); gl.flat([(DC + .04, WZ0 + .02), (DC + .30, WZ0 + .02), (DC + .16, 1.62), (DC + .04, 1.80)], y=YW + .09, h=['#123C46', '#16464C', '#1D5354', '#2A6A68'])
    ir.tube([(D0 - .02, YD - .02, 2.58), (DC, YD - .03, 2.55), (D1 + .02, YD - .02, 2.58)], .024, '#B98634', 5); [ir.ball((x, YD - .02, 2.58), .045, '#D09A3C', 5, 3) for x in (D0 - .05, D1 + .05)]; [ir.tube([(x + .035 * cos(2 * pi * k / 6), YD - .025, 2.545 + .045 * sin(2 * pi * k / 6)) for k in range(6)], .009, '#D09A3C', 3, closed=True) for x in (1.60, 1.74, 1.92)]
    nu, nv = 10, 5; CT = lambda i, j: (D0 + .03 + (i / nu) * lerp(.50, .34, sin(pi * min(1, j / 3.2)) * .9) + .10 * (j / nv) ** 2 * (i / nu), YD - .03 - .045 * (1 if i % 2 else -1) * (.5 + .5 * j / nv) - .10 * (j / nv) ** 2, 2.55 - 1.32 * j / nv + .05 * (i / nu) * (j / nv)); cu.grid(CT, nu, nv, lambda i, j: hexmix('#4F8794' if j not in (4,) else '#E9D9B2', '#2F5562', .35 * (i % 2)), look=(0, -1, 0)); cu.grid(lambda i, j: Vector(CT(i, j)) + Vector((0, .015, 0)), nu, nv, '#3A6672', look=(0, 1, 0))
    # ---- something to look at from bed
    mx, my = -1.02, YW - .62; zt = T(mx) - .2; ir.beam((mx, my + .02, zt), (mx, my, zt - .24), .014, .014, '#6A5A48', up=(0, -1, 0), ends=False); tr.beam((mx - .30, my, zt - .25), (mx + .30, my, zt - .22), .03, .03, '#A3734A', up=(0, -1, 0))
    for x, l, h, pts in ((-.27, .30, '#E3B34A', [(.10 * cos(a), .10 * sin(a)) for a in np.linspace(.7, 5.6, 8)] + [(.055 * cos(a) + .035, .062 * sin(a)) for a in np.linspace(5.2, 1.1, 5)]), (.02, .42, '#E07A5E', [(-.12, 0), (-.03, .06), (.05, .015), (.11, .06), (.10, -.05), (.05, -.01), (-.03, -.05)]), (.28, .26, '#EFE2C8', [((.09 if i % 2 == 0 else .04) * cos(pi / 2 + i * pi / 5), (.09 if i % 2 == 0 else .04) * sin(pi / 2 + i * pi / 5)) for i in range(10)])): z = zt - .24 - l; ir.beam((mx + x, my, zt - .24), (mx + x, my, z + .06), .012, .012, '#D8CBB0', up=(0, -1, 0), ends=False); cu.flat([(mx + x + a, z + b) for a, b in pts], y=my - .01, h=h)
    for s_ in (-1, 1): f = lambda y, s_=s_: float(np.interp(y, [-1.9, -.9, .2, 1.8], [.55, .80, 1.12, 1.36])) + .05 * ns(y, 5, s_, 2); side_(w, s_, f, lambda x, z: stain('#D9BFA8', x, z, 5), rows(0, .4, .8, 9), out='#7A5F52'); crumble_y(cu, s_, f, ('#B08A72', '#9C7862', '#BF9A80'), r, hgt=.11)
    # ---- scrubbed boards, front to back
    hf = lambda x, y: -.085 + bump(x, y, -2.5, 1.5, .5, .8, .30) + bump(x, y, -2.6, -.9, .6, .9, .15) + bump(x, y, 2.5, -1.3, .8, .9, .22) + bump(x, y, 2.3, 1.7, .7, .4, .22) + bump(x, y, .3, -2.1, 1.7, .5, .13) + .05 * ns(x, y, 8, .9); fl.quad([(-XW, YFR, -.05), (XW, YFR, -.05), (XW, YW, -.05), (-XW, YW, -.05)], '#33251C', (0, 0, 1)); x = -XW
    while x < XW - .05:
        q = min(r.uniform(.24, .32), XW - x); c = r.uniform(-1.0, 1.1)
        for a, b in ((YFR + .02, c), (c, YW)): fl.slab(x + .008, x + q - .008, a + .008, b - .008, -.05, .05 + r.uniform(-.006, .006), pick(r, ('#C0A688', '#AF9474', '#CDB597', '#A3896C'), .07), .016, .006)
        x += q
    sd = sand_('bsand', hf); lip_(fl, ('#8A6B4C', '#7A5D42', '#977757'), r, (.24, .34)); lf = Bag('bl', .2); life(lf, r, [((-1.62, YW - .03, .52), (0, -1, 0), .13)], [((2.34, 1.62, .32), (-.4, -.6, .6), 5)]); walls = [w.done()]
    ex = [RM.barn('bbn', walls, 9, 5, lambda p, n: .02 < p.z < .06 and n.y < -.5 and abs(p.x - .01) > .06, (.0045, .0080))]
    return finish('shellBed', walls + [rf, tr, ir, cu, fl, sd, lf], weed('bw1', (-2.30, 1.35, .14), 2, 3, .055, a0=-1.6, spread=2.2) + weed('bw2', (2.26, -1.1, .12), 6, 3, .05) + droop('bw3', [(-2.0, YA - .02, T(-2.0) - .16), (.62, YA - .02, T(.62) - .16)], .055, 4) + ex, [gl.done()], seed=12)


def shellRound():
    """a round tower room: a round window to climb in by, a wiped board, shelves bent to the wall"""
    r = random.Random('round'); UP, WD, CR = '#45707A', '#7D5338', '#E2D6BA'; ST = ('#8E9490', '#A3A79C', '#7C8480', '#B3B09E'); w, tr, bk, ir, fl, cp = Bag('rw', .10), Bag('rt', .20), Bag('rb', .18), Bag('ri', .4), Bag('rf', .18), Bag('rc', .08)
    AX, BY, YC, NN = 2.62, 2.06, -.20, 3.2; yw = lambda x: YC + BY * max(0, 1 - (abs(x) / AX) ** NN) ** (1 / NN); path = [(-AX, -1.84), (-AX, -1.0), (-AX, YC)]
    for a in np.linspace(pi * .93, pi * .07, 23): c, s_ = cos(a), sin(a); path.append((AX * math.copysign(abs(c) ** (2 / NN), c), YC + BY * abs(s_) ** (2 / NN)))
    path += [(AX, YC), (AX, -1.0), (AX, -1.84)]; pts = [Vector((x, y, 0)) for x, y in path]; inn = lambda i: (lambda t: Vector((t.y, -t.x, 0)).normalized())(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); htop = lambda x, y: float(np.interp(y, [-1.9, -1.0, -.1, .8, 1.5, 1.9], [.62, 1.0, 1.75, 2.75, 3.55, 3.98])) + .13 * ns(x, y, 3, 1.4) - (.30 * math.exp(-((x + 1.0) / .5) ** 2) if y > 1 else 0)
    DA = 1.10; pt = lambda x, z: stain(UP if z > DA else WD, x, z, 7, green='#4C6A52'); CX, CZ, RW = .20, 2.62, .66; X0, X1, Z0, Z1 = -.72, 1.12, 1.70, 3.48; zs = rows(0, .5, DA, DA + .008, Z0, 2.3, 2.9, Z1, 9); keep = []
    for x in (X0, X1): keep.append(min(range(len(path)), key=lambda i: abs(path[i][0] - x) + (9 if path[i][1] < 1 else 0)))
    path[keep[0]] = (X0, yw(X0)); path[keep[1]] = (X1, yw(X1)); pts = [Vector((x, y, 0)) for x, y in path]; n = len(path) - 1; Q = lambda i, j: min(zs[j], htop(*path[i])) if j < len(zs) - 1 else htop(*path[i])
    w.grid(lambda i, j: (*path[i], Q(i, j)), n, len(zs) - 1, lambda i, j: pt(path[i][0] + path[i][1] * .6, Q(i, j)), nrm=lambda i, j, m: inn(i), skip=lambda i, j: keep[0] <= i < keep[1] and 4 <= j < 7)
    ang = [pi / 2 + 2 * pi * k / 20 for k in range(21)]; I = [(CX + RW * cos(a), CZ + RW * sin(a)) for a in ang]; O = []
    for x, z in I: dx, dz = x - CX, z - CZ; q = min(((X1 if dx > 0 else X0) - CX) / dx if abs(dx) > 1e-6 else 99, ((Z1 if dz > 0 else Z0) - CZ) / dz if abs(dz) > 1e-6 else 99); O.append((CX + dx * q, CZ + dz * q))
    for k in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)): O[min(range(20), key=lambda i: (O[i][0] - k[0]) ** 2 + (O[i][1] - k[1]) ** 2)] = k
    O[20] = O[0]; hole_(w, I, O, yw, lambda x, z: pt(x + yw(x) * .6, z), wob=0, deep=.26, edge='#2C3A3C')
    # ---- outside skin and loose stones on the rim
    out_ = lambda i, d: Vector((*path[i], 0)) - inn(i) * d; w.grid(lambda i, j: out_(i, .24) + Z * (htop(*path[i]) if j == 0 else -.25), n, 1, '#6C726C', nrm=lambda i, j, m: -inn(i)); w.grid(lambda i, j: out_(i, .24 * j) + Z * htop(*path[i]), n, 1, '#7C8480', look=(0, 0, 1))
    for s_, i in ((-1, 0), (1, n)): a, b_ = out_(i, 0), out_(i, .24); w.quad([a - Z * .25, b_ - Z * .25, b_ + Z * htop(*path[i]), a + Z * htop(*path[i])], ['#565C58', '#565C58', '#8E9490', '#8E9490'], (0, -1, 0))
    L = [0]
    for a, b_ in zip(pts, pts[1:]): L.append(L[-1] + (b_ - a).length)
    def on(s_, d=0.0, z=None): f = float(np.interp(s_, L, range(len(L)))); i = min(int(f), n - 1); q = f - i; v = pts[i].lerp(pts[i + 1], q) + (inn(i) * (1 - q) + inn(i + 1) * q).normalized() * d; v.z = lerp(htop(*path[i]), htop(*path[i + 1]), q) if z is None else z; return v
    s_ = .02
    while s_ < L[-1] - .1:
        q = min(r.uniform(.30, .46), L[-1] - s_)
        if r.random() > .10: P = [on(s_ + .012, .03), on(s_ + q - .012, .03), on(s_ + q - .012, -.26), on(s_ + .012, -.26)]; P = [p - Z * .03 for p in P]; m = (P[1] - P[0]).cross(P[3] - P[0]).normalized(); cp.pil(P, m if m.z > 0 else -m, r.uniform(.13, .18), pick(r, ST, .10), .035)
        s_ += q
    # ---- the window
    tr.tube([(CX + (RW + .03) * cos(a), yw(CX) - .05, CZ + (RW + .03) * sin(a)) for a in [2 * pi * k / 18 for k in range(18)]], .085, [CR, shade(CR, -.10)], 5, closed=True); yy = yw(CX) + .07
    tr.beam((CX + .01, yy, CZ - RW), (CX - .01, yy, CZ + RW), .06, .06, CR, up=(0, -1, 0), ends=False); tr.beam((CX - RW, yy, CZ + .01), (CX, yy, CZ), .06, .06, CR, up=(0, -1, 0), ends=False); tr.beam((CX, yy, CZ), (CX + .34, yy - .02, CZ - .07), .06, .06, CR, up=(0, -1, 0)); gl = Bag('rg', 0, 'glow')
    gl.flat([(CX - .03, CZ + .04)] + [(CX + RW * cos(a), CZ + RW * sin(a)) for a in np.linspace(pi / 2 + .05, pi - .06, 6)], y=yy + .03, h=['#16464C', '#2A6A68', '#1D5354', '#235C5C', '#16464C', '#123C46', '#123C46']); gl.flat([(CX + .04, CZ - RW + .03), (CX + .30, CZ - RW + .09), (CX + .16, CZ - .34), (CX + .04, CZ - .22)], y=yy + .03, h=['#123C46', '#16464C', '#1D5354', '#235C5C'])
    tr.beam((CX - .62, yw(CX) - .13, CZ - RW - .10), (CX + .62, yw(CX) - .13, CZ - RW - .12), .30, .09, CR, n=2, wob=.006)
    # ---- panelling to the elbow, a rail, a frieze of waves
    s0, s1 = float(np.interp(1, range(len(L)), L)), float(np.interp(n - 1, range(len(L)), L)); k = s0 + .1
    while k < s1: x, y, _ = on(k, 0, 0); (tr.beam(on(k, .012, .18), on(k, .012, DA - .06), .05, .025, '#5E3C28', up=tuple(-(on(k, 0, 0) - on(k, .1, 0))), ends=False) if x < 1.2 else None); k += .27
    for z, a, t in ((DA, .10, .10), (.09, .18, .06)):
        P = [on(float(L[i]), .035, z) for i in range(1, n)]; tr.grid(lambda i, j: P[i] + Vector((0, 0, (-a / 2, a / 2)[j])) , len(P) - 1, 1, lambda i, j: shade(CR, -.12 + .16 * j), nrm=lambda i, j, m: inn(i + 1) + Z * (.5 * j)); tr.grid(lambda i, j: on(float(L[i + 1]), .035 * j, z + a / 2), len(P) - 1, 1, shade(CR, .05), look=(0, 0, 1))
    k = .0
    for i in range(26):
        u = lerp(s0 + 1.3, s1 - 1.9, i / 26)
        if on(u + .17, 0, 0).x < 1.26: w.f(*[w.v(on(u + d, .02, z), h, inn(12)) for d, z, h in ((0, 1.30, '#D9B25E'), (.17, 1.30, '#D9B25E'), (.115, 1.40, '#EBD9A0'))])
    # ---- the board: what was on it has been wiped, once, by a sleeve
    P0, P1 = Vector((-2.10, 1.24, 0)), Vector((-.90, 1.70, 0)); T_ = (P1 - P0).normalized(); N_ = Vector((T_.y, -T_.x, 0)); bw = (P1 - P0).length; B = Matrix((T_, Z, N_)).transposed().to_4x4(); B.translation = P0 + Z * 1.62; ir.g = .1; ir.pil([B @ Vector(q) for q in ((0, 0, 0), (bw, 0, 0), (bw, 1.0, 0), (0, 1.0, 0))], N_, .03, '#33443F', .02)
    for a, b_ in (((-.03, 0), (bw + .03, .0)), ((-.03, 1.0), (bw + .03, 1.0)), ((0, -.02), (0, 1.02)), ((bw, -.02), (bw, 1.02))): tr.beam(B @ Vector((*a, .04)), B @ Vector((*b_, .04)), .085, .07, '#A3734A', up=tuple(N_))
    M_ = lambda q: B @ Matrix.Translation((0, 0, .034 + q)); ir.M = M_(0)
    for R0, R1, a0, a1, h in ((.44, .60, 1.28, .30, '#51645D'), (.58, .76, 1.18, .24, '#667A71'), (.73, .90, 1.24, .42, '#586B64')): ir.grid(lambda i, j: (.10 + (R0, R1)[j] * cos(lerp(a0, a1, i / 9)), -.02 + (R0, R1)[j] * .92 * sin(lerp(a0, a1, i / 9)), .0012 * (R0 * 10 - 4)), 9, 1, lambda i, j: hexmix(h, '#33443F', (.75 if i in (0, 9) else .0) + .25 * (j == 0)), look=(0, 0, 1))
    ir.M = None
    for pt_, h in (([(.20 + .09 * cos(a), .80 + .09 * sin(a)) for a in np.linspace(.3, 5.4, 9)], '#C9CFC0'), ([(.96, .20), (1.02, .30), (1.08, .19)], '#A9B4A6')): ir.flat([(a, b_) for a, b_ in line2(pt_, .013)], M=M_(.004), h=h, n=N_)
    for k in range(5): a = -.5 + k * .62; ir.flat(line2([(.20 + .125 * cos(a + 1), .80 + .125 * sin(a + 1)), (.20 + .175 * cos(a + 1), .80 + .175 * sin(a + 1))], .010), M=M_(.004), h='#B9C1B2', n=N_)
    tr.beam(B @ Vector((.1, -.07, .09)), B @ Vector((bw - .1, -.07, .09)), .12, .03, '#8A6142'); ir.beam(B @ Vector((.3, -.04, .10)), B @ Vector((.40, -.04, .11)), .03, .03, '#F1EAD8'); ir.beam(B @ Vector((.78, -.03, .10)), B @ Vector((.94, -.03, .10)), .07, .06, '#B4532F')
    # ---- shelves that follow the wall, five deep
    ka = float(np.interp(1.36, [path[i][0] for i in range(4, n - 2)], [L[i] for i in range(4, n - 2)])); kb = L[-3] - .15; m = 8; SH = [.06, .68, 1.24, 1.80, 2.32, 2.80]; DP = .30; ed = '#8E5F3E'; f = lambda i: lerp(ka, kb, i / m)
    bk.grid(lambda i, j: on(f(i), .012, (.0, SH[-1])[j]), m, 1, '#2E1F17', nrm=lambda i, j, q: on(f(i), 1, 0) - on(f(i), 0, 0))
    for z in SH: bk.grid(lambda i, j: on(f(i), DP * j, z), m, 1, lambda i, j: shade(ed, -.10 + .12 * j), look=(0, 0, 1)); bk.grid(lambda i, j: on(f(i), DP + .004, z - .065 * (1 - j)), m, 1, lambda i, j: shade(ed, .04 + .10 * j), nrm=lambda i, j, q: on(f(i), 1, 0) - on(f(i), 0, 0) + Z * .4 * j)
    for u in (ka - .02, lerp(ka, kb, .5), kb + .02): a = on(u, DP / 2, 0); bk.beam(a, a + Z * (SH[-1] + .02), .07, DP + .05, pick(r, (ed, '#7A5034'), .05), up=tuple(on(u, 1, 0) - on(u, 0, 0)), ch=.06, ends=False)
    BC = ('#B4532F', '#3E7E78', '#D9A03E', '#6E5A8A', '#E0CFA8', '#8E3E3A', '#4F7FA6', '#7E8F4A')
    for j, z in enumerate(SH[:-1]):
        u = ka + .06; hh = SH[j + 1] - z - .10
        while u < kb - .08:
            if abs(u - lerp(ka, kb, .5)) < .10: u += .10; continue
            c = r.random(); q = r.uniform(.07, .125); t = hh * r.uniform(.62, .95); d = DP - r.uniform(.02, .07)
            if c < .20: u += r.uniform(.12, .26); continue                                                  # gaps, where somebody chose one to save
            le = r.uniform(.05, .11) if c > .86 else 0; h = pick(r, BC, .08); N1 = on(u, 1, 0) - on(u, 0, 0); bk.pil([on(u + .004, d - .05, z + .004), on(u + q - .004, d - .05, z + .004), on(u + q - .004 + le, d - .05, z + t), on(u + .004 + le, d - .05, z + t)], N1, .05, h, .010); a, b_, c_, e = on(u + le, d - .05, z + t), on(u + q + le, d - .05, z + t), on(u + q + le, .05, z + t), on(u + le, .05, z + t); bk.quad([a, b_, c_, e], '#E6D9BC', (0, 0, 1)); u += q + le + .004
    # ---- boards, with a star let into them
    hf = lambda x, y: -.085 + bump(x, y, -2.6, -.9, .6, 1.0, .18) + bump(x, y, 2.6, -1.2, .8, 1.1, .24) + bump(x, y, -2.1, 1.5, .8, .6, .24) + bump(x, y, .3, 1.85, .8, .3, .20) + bump(x, y, -.4, -2.1, 1.5, .5, .13) + .05 * ns(x, y, 9, .9); fl.quad([(-AX, YFR, -.05), (AX, YFR, -.05), (AX, YW + .1, -.05), (-AX, YW + .1, -.05)], '#2A1C14', (0, 0, 1)); y = YFR + .02
    while y < YW:
        q = min(r.uniform(.28, .36), YW + .08 - y); cs = [-AX] + sorted(r.sample([-1.7, -1.2, -.6, .3, .9, 1.4, 1.9], 1)) + [AX]
        for a, b_ in zip(cs, cs[1:]): fl.slab(a + .008, b_ - .008, y + .008, y + q - .008, -.05, .046 + r.uniform(-.005, .005), pick(r, ('#8A6446', '#7A563A', '#97704E', '#6E4C34'), .08), .016, .006, .22)
        y += q
    for i in range(8): a, R_a = i * pi / 4 + pi / 2, (1.05 if i % 2 == 0 else .62); c = Vector((.05, -.25, .012 if i % 2 else .014)); t_ = c + Vector((R_a * cos(a), R_a * .92 * sin(a), 0)); [fl.f(*[fl.v(p, h, (0, 0, 1), .3) for p in (c, t_, c + Vector((.22 * cos(a + e * pi / 4), .20 * sin(a + e * pi / 4), 0)))]) for e, h in ((-1, '#E0C58C'), (1, '#B4573A' if i % 2 == 0 else '#3E6E70'))]
    ring_ = [(.05 + 1.12 * cos(2 * pi * k / 24), -.25 + 1.04 * sin(2 * pi * k / 24)) for k in range(24)]; fl.grid(lambda i, j: (.05 + (ring_[i % 24][0] - .05) * (1 + .055 * j), -.25 + (ring_[i % 24][1] + .25) * (1 + .055 * j), .012), 24, 1, '#D9BC84', look=(0, 0, 1), closed=True)
    sd = sand_('rsand', hf); lip_(fl, ('#6E4B31', '#7C5638', '#5E4029'), r, (1.0, 1.7)); lf = Bag('rl', .2); life(lf, r, [((-.35, yw(-.35) - .03, .62), (0, -1, 0), .13)], [((-2.50, .30, .30), (.8, -.3, .4), 5)]); walls = [w.done()]
    ex = [RM.barn('rbn', walls, 12, 5, lambda p, n: .015 < p.z < .08 and n.y < -.2 and p.x < .12, (.0045, .0085))]
    return finish('shellRound', walls + [tr, bk, ir, cp, fl, sd, lf], weed('rw1', (-2.36, .10, .10), 2, 3, .06, a0=-1.6, spread=2.2) + weed('rw2', (2.36, -1.0, .14), 6, 3, .05) + droop('rw3', [(CX - .3, yw(CX) - .28, CZ - RW - .1), (CX + .42, yw(CX) - .28, CZ - RW - .1)], .055, 4) + ex, [gl.done()], seed=15)


def shellBoat():
    """a tarred boathouse with the roof gone from its trusses. The big doors stand ajar and the sea is right outside"""
    r = random.Random('boat'); TA, BU, IR = ('#6B5A4E', '#5C4C43', '#776456', '#534640'), '#3F7196', '#4A4C52'; w, tr, dr, ir, fl, ex_ = Bag('ow', .14), Bag('ot', .16), Bag('od', .22), Bag('oi', .45), Bag('of', .26), Bag('ox', .3); gl = Bag('og', 0, 'glow')
    OW, OH = 1.12, 2.62; topb = lambda x: 3.02 + .14 * ns(x, 1, 3, 2.3) + (.10 if abs(x) < 1.2 else 0) - .55 * math.exp(-((x + 2.0) / .28) ** 2)
    for a, c, z in ((-2.55, -OW, 0), (OW, 2.55, 0), (-OW, OW, OH)): w.quad([(a, YW + .04, z), (c, YW + .04, z), (c, YW + .04, 2.80), (a, YW + .04, 2.80)], ['#2C2420', '#2C2420', '#3A302A', '#3A302A'], (0, -1, 0))
    # ---- upright boards, light coming in at the joints
    for a, c, lo in ((-2.5, -OW - .08, 0), (OW + .08, 2.5, 0), (-OW - .06, OW + .06, OH + .10)):
        x = a
        while x < c - .06:
            q = min(r.uniform(.19, .29), c - x); t = topb(x + q / 2) - (r.uniform(.15, .5) if r.random() < .16 else 0); h = hexmix(pick(r, TA, .10), '#5F7A66', .3 if lo == 0 and r.random() < .4 else 0); w.pil([(x + .010, YW + .02, lo + r.uniform(0, .02)), (x + q - .010, YW + .02, lo + r.uniform(0, .02)), (x + q - .010 + r.uniform(-.012, .012), YW + .02, t + r.uniform(-.04, .04)), (x + .010, YW + .02, t + r.uniform(-.04, .04))], (0, -1, 0), r.uniform(.045, .075), h, .018)
            if lo == 0 and r.random() < .55 and x > a: z0 = r.uniform(.3, 1.5); gl.quad([(x - .013, YW - .018, z0), (x + .013, YW - .018, z0), (x + .010, YW - .018, z0 + r.uniform(.5, 1.2)), (x - .010, YW - .018, z0 + .5)], ['#123C46', '#123C46', '#2F7A78', '#2F7A78'], (0, -1, 0))
            x += q
    for a, c in ((-2.5, -OW - .12), (OW + .12, 2.5)):
        for z in (.62, 2.02): tr.beam((a, YW - .07, z), (c, YW - .07, z + r.uniform(-.03, .03)), .15, .08, '#7E6A58', up=(0, -1, 0), n=2, wob=.01)
    # ---- what is outside: the slip going on down, and the sea
    fl.quad([(-OW, YW - .02, .0), (OW, YW - .02, .0), (OW * 1.1, YW + 1.5, -.42), (-OW * 1.1, YW + 1.5, -.42)], ['#6E7468', '#6E7468', '#2C5654', '#2C5654'], (0, -.2, 1)); gl.grid(lambda i, j: (lerp(-1.5, 1.5, i / 4), YW + 1.5, (-.55, .10, .62, .90, 1.5, 2.48)[j]), 4, 5, lambda i, j: hexmix(('#1D5A5C', '#2E7C78', '#5AA796', '#3C8C86', '#1B555E', '#103642')[j], '#103642', .16 * abs(i - 2)), look=(0, -1, 0))
    for z, x, l in ((.12, -.1, .5), (.27, .12, .34), (.40, -.02, .26), (.02, .15, .3)): gl.quad([(x - l, YW + 1.46, z), (x, YW + 1.46, z - .012), (x + l, YW + 1.46, z + .004), (x, YW + 1.46, z + .026)], '#8CCDB4', (0, -1, 0))
    # ---- two leaves, pushed outward
    for s_, a in ((-1, .56), (1, .74)):
        dr.M = ir.M = Matrix.Translation((s_ * OW, YW + .02, .05)) @ Matrix.Rotation(-s_ * a, 4, 'Z') @ Matrix.Rotation(s_ * .010, 4, 'Y'); W_ = 1.10; n = 5
        X = lambda u: -s_ * u
        for i in range(n): u0, u1 = i * W_ / n + .008, (i + 1) * W_ / n - .008; h = pick(r, (BU, '#4A7FA4', '#376587', '#5688A8'), .06); x0, x1 = sorted((X(u0), X(u1))); dr.pil([(x0, .02, r.uniform(0, .05)), (x1, .02, r.uniform(0, .05)), (x1, .02, OH - .10 - r.uniform(0, .05)), (x0, .02, OH - .10 - r.uniform(0, .05))], (0, -1, 0), .06, h, .016, foot_='#203C50', top=h)
        for z in (.40, 2.12): dr.beam((X(.02), -.08, z), (X(W_ - .03), -.08, z + r.uniform(-.02, .02)), .17, .07, '#5C8CAC', up=(0, -1, 0)); ir.beam((X(-.02), -.13, z), (X(.46), -.13, z), .055, .025, IR, up=(0, -1, 0))
        dr.beam((X(.08), -.08, .52), (X(W_ - .10), -.08, 2.02), .15, .06, '#5C8CAC', up=(0, -1, 0))
        ir.M = None; dr.M = None
    for x in (-OW - .04, OW + .04): tr.beam((x, YW - .04, 0), (x + r.uniform(-.02, .02), YW - .04, OH + .06), .17, .20, '#8A7460', up=(0, -1, 0), n=2, wob=.012)
    tr.beam((-OW - .30, YW - .06, OH + .06), (OW + .30, YW - .06, OH + .03), .22, .22, '#8A7460', up=(0, -1, 0), n=3, wob=.014)
    # ---- the trusses: a tie, two rafters, a king post, two struts each. Nothing on them any more but a few battens
    AP = lambda y: 4.42 - .02 * y; EX, EZ = 2.62, 3.06; TW = '#8E755C'
    for y, k in ((1.50, 0), (.42, 1)):
        c = pick(r, (TW, '#83694F'), .06); lx, rx = -.02 + .03 * k, 0; tr.beam((-EX, y, EZ), (EX, y, EZ + .02), .19, .17, c, up=(0, -1, 0), n=3, wob=.014, sag=.03)
        for s_ in (-1, 1): tr.beam((s_ * (EX + .12), y - .02, EZ + .03), (s_ * .02, y - .02, AP(y)), .17, .15, c, up=(0, -1, 0), n=2, wob=.012); tr.beam((s_ * .06, y + .02, EZ + .22), (s_ * 1.22, y + .02, lerp(AP(y), EZ, 1.22 / EX) - .07), .11, .10, shade(c, -.1), up=(0, -1, 0)); tr.beam((s_ * 2.42, y, 0), (s_ * 2.42, y, EZ), .19, .19, c, up=(0, -1, 0), n=2, wob=.012); tr.beam((s_ * 2.40, y - .01, 2.35), (s_ * 1.86, y - .01, EZ - .04), .12, .12, shade(c, -.06), up=(0, -1, 0))
        tr.beam((0, y - .03, EZ), (.01, y - .03, AP(y) + .08), .15, .15, c, up=(0, -1, 0)); [ir.ball((x, y - .10, EZ + .01), .034, IR, 5, 3) for x in (-.05, .06)]
    tr.beam((0, 1.98, AP(1)), (0, .10, AP(1) - .02), .13, .15, TW, n=2, wob=.012)
    for f, y0, y1 in ((-.72, 1.96, .20), (-.36, 1.98, .02), (.40, 1.96, .62), (.74, 1.98, .10)): x = f * EX; z = lerp(AP(1), EZ, abs(f)) + .12; tr.beam((x, y0, z), (x, y1, z - .02), .12, .07, '#7A624C', up=(f, 0, 1.6))
    for f, y0, y1, h in ((-.86, 1.95, .95, '#A8523A'), (-.62, 1.97, 1.12, '#8F4634'), (.80, 1.95, 1.05, '#A8523A')): x = f * EX; z = lerp(AP(1), EZ, abs(f)) + .17; n = 6; ex_.grid(lambda i, j: (x + (i / n - .5) * .62 , lerp(y0, y1, j / 1) + .05 * (i % 2) * j, z - (i / n - .5) * .62 * (AP(1) - EZ) / EX * (1 if f > 0 else -1) + .035 * (i % 2)), n, 1, lambda i, j: shade(h, .12 * (i % 2) - .06), look=(0, 0, 1))                      # three sheets of rusty tin
    # ---- rings, a coil, oars, a glass float
    for x in (-1.74, 1.74): ir.wall(x - .10, x + .10, 1.24, 1.46, YW - .06, .035, IR, .02); ir.ball((x, YW - .12, 1.36), .05, IR, 5, 3); ir.tube([(x + .185 * sin(2 * pi * k / 12), YW - .145 - .02 * cos(2 * pi * k / 12), 1.19 + .185 * cos(2 * pi * k / 12)) for k in range(12)], .036, ['#5A5C62', '#8A5236'], 5, closed=True)
    for k, q in enumerate((.20, .23, .19)): ex_.tube([(-1.74 + .02 * k + q * .62 * sin(2 * pi * i / 10), YW - .19 - .03 * k, .90 - q * (1.15 + .1 * k) * cos(2 * pi * i / 10)) for i in range(10)], .030, ['#C09458', '#94703F'], 4, closed=True)
    for x0, x1, h, y in ((2.02, 2.22, '#D9634A', YW - .16), (2.32, 2.16, '#E3B34A', YW - .13)): ex_.beam((x0, y - .12, .55), (x1, y, 2.72), .06, .05, '#C9AE86', up=(0, -1, 0)); a = Vector((x0, y - .12, .55)); d = (Vector((x1, y, 2.72)) - a).normalized(); ex_.beam(a - d * .52, a + d * .06, .18, .035, h, up=(0, -1, 0), ch=.3); ex_.beam(a - d * .20, a - d * .10, .19, .045, '#F0E4C8', up=(0, -1, 0), ch=.3)
    ex_.tube([(1.36, .42, EZ - .08), (1.37, .40, EZ - .30), (1.36, .40, EZ - .52)], .014, '#C09458', 3, cap=False); ex_.ball((1.36, .40, EZ - .66), .15, '#4E9A8C', 8, 5, .8, h2='#2F6E70')
    for s_ in (-1, 1):                                                                                      # the long sides, boards let down toward the front
        f = lambda y, s_=s_: float(np.interp(y, [-1.9, -1.1, -.3, .4, 1.1, 1.8], [.55, .85, 1.5, 2.2, 2.75, 3.0])); side_(w, s_, lambda y: f(y) - .12, lambda x, z: '#3A302A', rows(0, 9), out='#4A3E36', nu=4); y = -1.86
        while y < YW - .1: q = min(r.uniform(.26, .36), YW - y); t = f(y + q / 2) + r.uniform(-.10, .10); w.pil([(s_ * (XW + .02), y + .01, 0), (s_ * (XW + .02), y + q - .01, 0), (s_ * (XW + .02), y + q - .01, t + .05), (s_ * (XW + .02), y + .01, t - .05)], (-s_, 0, 0), .06, pick(r, TA, .10), .018); w.pil([(s_ * (XW - .03), y + .01, t - .07), (s_ * (XW - .03), y + q - .01, t + .03), (s_ * (XW + .20), y + q - .01, t + .03), (s_ * (XW + .20), y + .01, t - .07)], (0, 0, 1), .05, '#7E6A58', .015); y += q
    # ---- the slip: setts either side, sleepers and two rails down the middle
    hf = lambda x, y: -.085 + bump(x, y, -2.5, 1.5, .7, .7, .28) + bump(x, y, -2.6, -.9, .6, 1.0, .18) + bump(x, y, 2.5, -1.3, .8, 1.0, .24) + bump(x, y, .1, 1.85, .7, .22, .13) + bump(x, y, .9, -2.1, 1.3, .5, .13) + .05 * ns(x, y, 3, .9); fl.quad([(-XW, YFR, -.04), (XW, YFR, -.04), (XW, YW, -.04), (-XW, YW, -.04)], '#2C2A28', (0, 0, 1)); GX = .62; y = YFR + .02; j = 0
    while y < YW - .05:
        q = min(.285, YW - y); fl.slab(-GX + .07, GX - .07, y + .015, y + q - .015, -.05, .046 + r.uniform(-.006, .004), pick(r, ('#6E5B48', '#7D6852', '#5F4E3E'), .08), .018, .01, .3)
        for a, c in ((-XW, -GX - .06), (GX + .06, XW)):
            n = 5; e = (.5 if j % 2 else 0)
            for i in range(n + (1 if e else 0)):
                x0, x1 = max(a, lerp(a, c, (i - e) / n)), min(c, lerp(a, c, (i + 1 - e) / n))
                if x1 - x0 < .06 or hf((x0 + x1) / 2, y + .14) > .05: continue
                g_ = .016; d_ = r.uniform(-.01, .01); fl.quad([(x0 + g_, y + g_ + d_, 0), (x1 - g_, y + g_, .004), (x1 - g_ + d_, y + q - g_, 0), (x0 + g_, y + q - g_ + d_, r.uniform(-.012, .006))], pick(r, ('#7F8A8A', '#8F968E', '#6F7B80', '#9A9A8C'), .08), (0, 0, 1), .55, .34)
        y += q; j += 1
    for s_ in (-1, 1): ir.beam((s_ * GX, YFR + .02, -.012), (s_ * GX, YW + .02, -.010), .075, .06, '#8A5A42', n=4, wob=.006, g=.4)
    for x, y, l in ((-.03, 1.62, .30), (.04, 1.46, .40), (-.08, 1.27, .26), (.06, 1.10, .16)): gl.quad([(x - l, y, .012), (x, y - .016, .012), (x + l, y + .006, .012), (x, y + .020, .012)], ['#123C40', '#2F7A74', '#123C40', '#2F7A74'], (0, 0, 1))                       # the sea, on wet boards
    sd = sand_('osand', hf); lip_(fl, ('#6F7B80', '#7F8A8A', '#5F6A6E'), r); lf = Bag('ol', .2); life(lf, r, [((-1.42, YW - .06, .50), (0, -1, 0), .13)], [((2.36, 1.60, .30), (-.4, -.6, .6), 5)]); walls = [w.done(), tr.done()]
    ex = [RM.barn('obn', walls[:1], 12, 5, lambda p, n: .02 < p.z < .09 and n.y < -.5 and abs(p.x) > .13, (.0045, .0085))]
    return finish('shellBoat', walls + [dr, ir, ex_, fl, sd, lf], weed('ow1', (-2.30, 1.2, .14), 2, 3, .06, a0=-1.6, spread=2.2) + weed('ow2', (2.28, -1.0, .14), 6, 3, .05) + droop('ow3', [(-.95, 1.38, EZ - .08), (.62, .30, EZ - .08), (OW - .2, YW - .18, OH - .04)], .06, 4) + ex, [gl.done()], seed=18)


def shellStreet():
    """out of doors, at night: cobbles, two houses with their heads together, an arch, and nothing on the other side of it"""
    r = random.Random('street'); ST = ('#8E8C84', '#A09C8E', '#7C7E7C', '#ACA796'); w, tr, rf, ar, fl, ir, cl = Bag('tw', .10), Bag('tt', .18), Bag('tr', .24), Bag('ta', .08), Bag('tf', .36), Bag('ti', .45), Bag('tc', .10); gl = Bag('tg', 0, 'glow')
    def frame(x, y, a, k): return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix(((1, 0, k, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    def on(M): w.M = tr.M = rf.M = gl.M = cl.M = M
    def window(x0, x1, z0, z1, y, h, nx=2, nz=2, lit=(), gone=()):
        tr.quad([(x0, y - .005, z0), (x1, y - .005, z0), (x1, y - .005, z1), (x0, y - .005, z1)], ['#101A20', '#101A20', '#1C2A30', '#1C2A30'], (0, -1, 0)); tr.beam((x0 - .07, y - .05, z0 - .03), (x1 + .07, y - .05, z0 - .04), .08, .14, h, up=(0, -1, 0)); tr.beam((x0 - .05, y - .03, z1 + .03), (x1 + .05, y - .03, z1 + .03), .09, .09, h, up=(0, -1, 0))
        for x in (x0, x1): tr.beam((x, y - .03, z0), (x, y - .03, z1), .07, .08, h, up=(0, -1, 0), ends=False)
        for i in range(1, nx): x = lerp(x0, x1, i / nx); tr.beam((x, y - .025, z0), (x, y - .025, z1), .04, .05, h, up=(0, -1, 0), ends=False)
        for k in range(1, nz): z = lerp(z0, z1, k / nz); tr.beam((x0, y - .022, z), (x1 if k not in gone else lerp(x0, x1, .6), y - .022, z - (.05 if k in gone else 0)), .04, .05, h, up=(0, -1, 0), ends=k in gone)
        for i, k in lit: a, c, e, f = lerp(x0, x1, i / nx) + .03, lerp(x0, x1, (i + 1) / nx) - .03, lerp(z0, z1, k / nz) + .03, lerp(z0, z1, (k + 1) / nz) - .03; gl.quad([(a, y - .012, e), (c, y - .012, e), (c, y - .012, f), (a, y - .012, f)], ['#123C46', '#16464C', '#2A6A68', '#1D5354'], (0, -1, 0))
    def shutter(x, z0, z1, wd, y, h, a=0.0):
        M = w.M; tr.M = M @ Matrix.Translation((x, y - .03, z1)) @ Matrix.Rotation(a, 4, 'Y'); tr.wall(0, wd, z0 - z1, 0, 0, .05, h, .02, .004); [tr.wall(.05, wd - .05, z0 - z1 + q0, z0 - z1 + q1, -.045, .02, shade(h, .16), .015, .003) for q0, q1 in ((.05, (z1 - z0) * .46), ((z1 - z0) * .54, z1 - z0 - .05))]; tr.M = M
    def slates(P0, P1, U, nc, nr, hs, drop=()):                                                              # P0..P1 along the eave, U up the slope
        P0, P1, U = Vector(P0), Vector(P1), Vector(U); d = P1 - P0; n = d.cross(U).normalized(); n = n if n.z > 0 else -n; rf.quad([P0, P1, P1 + U, P0 + U], '#2E2A2C', n)
        for j in range(nr):
            for i in range(nc + j % 2):
                if (i, j) in drop: continue
                a, c = clamp((i - .5 * (j % 2)) / nc), clamp((i + 1 - .5 * (j % 2)) / nc); b0, b1 = j / nr - .02, (j + 1) / nr; q = r.uniform(-.02, .02); rf.pil([P0 + d * (a + .008) + U * (b0 + q) + n * .06, P0 + d * (c - .008) + U * (b0 + q) + n * .06, P0 + d * (c - .008) + U * b1 + n * .01, P0 + d * (a + .008) + U * b1 + n * .01], n, .06, pick(r, hs, .10), .02)
    # ---- left: tall and thin, the upper floor stepping out over the door
    TL, WD, CO = '#8DB3AA', '#7A5A42', '#CC5A40'; ML = frame(-2.62, 1.52, .17, .085); on(ML); W1, RX = 1.62, .84; top = lambda x: 3.92 - abs(x - RX) * 1.42; pt = lambda x, z: stain(TL, x, z, 4, green='#4F7058'); sheet_(w, [0, .4, .84, 1.24, W1], rows(0, .55, 1.1, 1.62), lambda x: 1.62, 0, pt); sheet_(w, [0, .4, RX, 1.24, W1], rows(1.55, 2.1, 2.6, 3.1, 9), top, -.16, pt)
    tr.beam((-.04, -.13, 1.56), (W1 + .05, -.13, 1.55), .16, .20, WD, up=(0, -1, 0), n=3, wob=.01); [tr.beam((x, .02, 1.44), (x, -.24, 1.43), .11, .12, shade(WD, .1)) for x in (.10, .62, 1.10, 1.54)]
    for a, c in (((.05, 1.64), (.05, 2.72)), ((W1 - .05, 1.64), (W1 - .05, 2.76)), ((.05, 2.72), (W1 - .05, 2.74)), ((.10, 1.70), (.42, 2.66)), ((W1 - .10, 1.70), (1.30, 2.66)), ((RX, 2.78), (RX, 3.72))): tr.beam((a[0], -.18, a[1]), (c[0], -.18, c[1]), .11, .07, WD, up=(0, -1, 0), ends=False)
    window(.56, 1.12, 1.94, 2.54, -.16, '#EADFC4', 2, 3, lit=((0, 2),), gone=(1,)); shutter(.24, 1.94, 2.54, .29, -.16, '#3F5F86'); shutter(1.15, 1.92, 2.52, .29, -.16, '#3F5F86', .30); window(.24, .70, .66, 1.18, 0, '#EADFC4', 2, 2, lit=((1, 1),))
    for i in range(3): tr.wall(.95 + i * .155 + .006, .95 + (i + 1) * .155 - .006, .04, 1.22, -.01, .04, pick(r, (CO, '#D86A4C', '#B94E38'), .05), .014, .006)
    for x in (.91, 1.46): tr.beam((x, -.05, 0), (x, -.05, 1.26), .09, .11, '#EADFC4', up=(0, -1, 0))
    tr.beam((.84, -.06, 1.30), (1.53, -.06, 1.29), .10, .15, '#EADFC4', up=(0, -1, 0)); tr.ball((1.34, -.08, .62), .035, '#D9A548', 5, 3, .7); tr.slab(.88, 1.50, -.22, 0, 0, .10, '#A09C8E', .03, .01)
    for s_ in (-1, 1): a = Vector((RX + s_ * 1.02, -.36, top(RX + 1.02) + .01)); b_ = Vector((RX, -.36, 3.95)); slates(a, a + Vector((0, .70, 0)), b_ - a, 2, 5, ('#4F5C6A', '#5E6B78', '#44505E', '#6A6E7C'), ((1, 3),) if s_ > 0 else ()); tr.beam(a + Vector((-s_ * .02, .02, -.10)), b_ + Vector((s_ * .03, .02, -.10)), .17, .06, '#EADFC4', up=(0, -1, 0), n=2, wob=.01)
    tr.beam((RX, -.42, 3.99), (RX, .40, 4.0), .13, .13, '#6A4E3A')
    # ---- right: low and wide, a shop with its awning still half out, a chimney
    PK, NV = '#D99A78', '#365A6E'; MR = frame(1.27, 1.80, -.20, -.075); on(MR); W2 = 1.46; pt2 = lambda x, z: stain(PK, x, z, 8, green='#6B7A58'); sheet_(w, [0, .36, .72, 1.1, W2], rows(0, .5, 1.1, 1.75, 2.45), lambda x: 2.45, 0, pt2)
    window(.16, 1.02, .60, 1.26, 0, NV, 4, 2, lit=((3, 1), (0, 0)), gone=(1,)); tr.wall(.12, 1.06, .10, .50, 0, .04, shade(NV, .10), .04, .006); window(.18, .60, 1.72, 2.18, 0, '#EADFC4', 2, 2, lit=((0, 0),)); window(.88, 1.28, 1.72, 2.18, 0, '#EADFC4', 2, 2, gone=(1,)); shutter(.64, 1.70, 2.20, .19, 0, '#5E8A5A', -.16)
    n = 9; cl.grid(lambda i, j: (lerp(.02, 1.30, i / n), (-.02, -.24, -.40, -.41)[j] + .02 * (i % 2) * (j > 0), (1.60, 1.50, 1.39 - .05 * sin(i * 1.1), 1.27 - .06 * (i % 2) - .05 * sin(i * 1.1))[j]), n, 3, lambda i, j: '#888888', look=(0, -1, .6), skip=lambda i, j: (i == 6) or (i == 7 and j > 0) or (i == 2 and j == 2)); k0 = len(cl.F)
    # stripes: every strip of the awning gets its own corners
    F0 = cl.F; V0, C0, N0 = cl.V, cl.C, cl.N; cl.V, cl.C, cl.N, cl.F = [], [], [], []
    for f in F0: xs = [i % (n + 1) for i in f]; h = '#CC4E3C' if min(xs) % 2 == 0 else '#EFE3C8'; j = min(i // (n + 1) for i in f); g_ = []; [(cl.V.append(V0[i]), cl.C.append((shade(h, (.10, .0, -.12, -.06)[i // (n + 1)]), .1)), cl.N.append(N0[i]), g_.append(len(cl.V) - 1)) for i in f]; cl.F.append(tuple(g_))
    tr.beam((.0, -.03, 1.62), (1.34, -.03, 1.62), .10, .08, NV, up=(0, -1, 0)); tr.beam((.03, -.40, 1.37), (1.05, -.41, 1.34), .035, .035, '#7A5A42', up=(0, -1, 0)); [tr.beam((x, -.02, 1.18), (x, -.38, 1.37), .03, .03, '#4A4C52', ends=False) for x in (.05, 1.02)]
    slates((-.12, -.24, 2.38), (W2 + .10, -.24, 2.38), (0, .86, .98), 6, 3, ('#A4573E', '#B4654A', '#8F4A38', '#9C6048'), ((2, 1), (4, 2))); tr.beam((-.14, -.22, 2.34), (W2 + .12, -.22, 2.33), .10, .07, '#EADFC4', up=(0, -1, 0), n=2, wob=.01); tr.beam((-.12, .62, 3.40), (W2 + .10, .62, 3.38), .13, .13, '#8F4A38', n=2, wob=.015); tr.beam((-.11, -.20, 2.38), (-.11, .62, 3.34), .16, .05, '#EADFC4', up=(-1, 0, 0))
    CC = (.98, .42); rf.beam((CC[0], CC[1], 2.9), (CC[0], CC[1], 4.02), .40, .36, '#7E4A3A', up=(0, -1, 0), ch=.04)
    for k in range(5): z = 3.18 + k * .165; [rf.wall(CC[0] - .20 + a + .008, CC[0] - .20 + c - .008, z + .008, z + .157, CC[1] - .18, .03, pick(r, ('#B4633F', '#A5573A', '#C4744C'), .10), .012, .003) for a, c in (((0, .24), (.24, .40)) if k % 2 else ((0, .13), (.13, .40)))]
    rf.beam((CC[0] - .27, CC[1], 4.05), (CC[0] + .27, CC[1], 4.06), .46, .10, '#A09C8E'); rf.turn([(.075, 0), (.085, .05), (.065, .24), (.085, .27), (.06, .27), (.05, .20, '#201A18'), (0, .20)], '#C9764E', (CC[0] - .09, CC[1], 4.10), 7); rf.turn([(.075, 0), (.085, .05), (.07, .13), (.05, .10, '#201A18'), (0, .10)], '#B4633F', (CC[0] + .11, CC[1], 4.10), 7, rot=(0, .15, 0))
    on(None)
    # ---- the arch between them, and the dark
    CX, RW, SP, YA = .12, .76, 1.40, YW + .10; A_ = [pi - pi * k / 12 for k in range(13)]; I = [(CX - RW, 0), (CX - RW, SP * .5)] + [(CX + RW * cos(a), SP + RW * 1.04 * sin(a)) for a in A_] + [(CX + RW, SP * .5), (CX + RW, 0)]; X0, X1 = -1.14, 1.40; O = frame_(I, X0, X1, 2.52, (CX, SP)); ps = lambda x, z: stain('#99968A', x, z, 6, green='#56705A'); hole_(ar, I, O, YA, ps, ks=(0, 1), deep=.62, edge='#1B2226'); topa = lambda x: 2.80 + .34 * math.exp(-((x - CX) / .42) ** 4) + .05 * ns(x, 1, 6, 2); sheet_(ar, [X0, -.62, -.24, CX, .48, .86, X1], rows(2.52, 9), topa, YA, ps); crumble(ar, (topa, X0, X1), .34, ST, r, (.24, .38), .13, YA, .10)
    m = 11
    for i in range(m): a0, a1 = pi - pi * i / m - .025, pi - pi * (i + 1) / m + .025; key = i == m // 2; R1 = RW + (.40 if key else r.uniform(.25, .31)); ar.pil([(CX + q * cos(a), YA + .01, SP + q * 1.04 * sin(a)) for a, q in ((a0, RW - .02), (a0, R1), (a1, R1), (a1, RW - .02))], (0, -1, 0), .16 if key else .11, pick(r, ST, .10), .03)
    for s_ in (-1, 1):
        for k in range(4): q = .30 if k % 2 else .22; ar.wall(*sorted((CX + s_ * (RW - .02), CX + s_ * (RW + q))), k * SP / 4 + .012, (k + 1) * SP / 4 - .012, YA + .01, .11, pick(r, ST, .10), .03, .008)
        ar.wall(*sorted((CX + s_ * (RW - .08), CX + s_ * (RW + .36))), SP - .06, SP + .07, YA - .06, .10, '#B4AF9E', .02, .005)
    for x, z, a, h in ((-.56, 2.60, .30, .17), (.80, 2.60, .30, .18), (-.20, 2.72, .22, .17), (.42, 2.72, .24, .17)): ar.wall(x - a / 2, x + a / 2, z - h / 2, z + h / 2, YA + .01, .045, pick(r, ST, .10), .025)
    c = Vector((CX, YA - .19, 2.40)); q = [ar.v(c + Vector((.17 * cos(a) * (1 if k % 2 == 0 else .88), -.01 - .035 * (k % 2 == 0), .20 * sin(a) * (1 if k % 2 == 0 else .88))), '#E9D9BC' if k % 2 == 0 else '#B99A84', (cos(a) * .5, -1, sin(a) * .5), .3) for k, a in enumerate(np.linspace(-.25, pi + .25, 11))]; o = ar.v(c - Z * .06, '#C9A88E', (0, -1, -.2), .3); [ar.f(o, q[k], q[k + 1]) for k in range(10)]           # a scallop on the keystone
    fl.grid(lambda i, j: (CX + (i - 1.5) / 1.5 * (RW + .05), YA - .1 + (0, .7, 1.4, 2.4)[j], (-.004, -.02, -.22, -.62)[j]), 3, 3, lambda i, j: ('#6E716C', '#3A4448', '#18252A', '#0A1418')[j], look=(0, 0, 1))
    # ---- the lamp: the post has given, the head hangs by its neck, the glass is out
    LP = [Vector((1.40, 1.44, 0)), Vector((1.37, 1.44, .9)), Vector((1.28, 1.42, 1.9)), Vector((1.14, 1.40, 2.62))]; ir.turn([(.15, 0), (.15, .06), (.10, .10), (.085, .26), (.11, .30), (.06, .36)], '#56626A', LP[0], 7); ir.tube(LP, [.050, .042, .038, .034], '#5C6A72', 6, cap=False); ir.beam(LP[2] + Vector((-.24, 0, .10)), LP[2] + Vector((.24, 0, .16)), .045, .045, '#56626A', up=(0, -1, 0)); ir.turn([(.07, -.03), (.07, .03)], '#7A868C', LP[2] + Z * .12, 6); ir.tube([LP[3], LP[3] + Vector((-.06, -.01, .17)), LP[3] + Vector((-.22, -.03, .22)), LP[3] + Vector((-.32, -.05, .10))], .030, '#5C6A72', 5, cap=False)
    ir.M = Matrix.Translation(LP[3] + Vector((-.32, -.05, .12))) @ Matrix.Rotation(.24, 4, 'Y') @ Matrix.Rotation(.35, 4, 'Z'); ir.turn([(.035, .02), (.055, -.04), (.21, -.15, '#6E7C84'), (.19, -.19)], '#56626A', (0, 0, 0), 4, rot=(0, 0, pi / 4)); ir.turn([(.115, -.56), (.145, -.52), (.03, -.50), (.03, -.42, '#E9DEC6'), (0, -.41, '#E9DEC6')], '#56626A', (0, 0, 0), 4, rot=(0, 0, pi / 4))
    for i in range(4): a = i * pi / 2 + pi / 4; ir.beam((.18 * cos(a), .18 * sin(a), -.18), (.125 * cos(a), .125 * sin(a), -.53), .028, .028, '#56626A', up=(cos(a), sin(a), 0), ends=False)
    ir.quad([(-.125, -.125, -.19), (.125, -.125, -.19), (-.02, -.11, -.33), (-.11, -.10, -.42)], '#A6D2CC', (0, -1, 0), 0, .9); ir.quad([(.125, -.02, -.19), (.125, .12, -.19), (.105, .09, -.34)], '#7FB4B0', (1, 0, 0), 0, .9); ir.M = None
    # ---- garden walls down both sides, low
    for s_ in (-1, 1): f = lambda y, s_=s_: float(np.interp(y, [-1.9, -1.0, .2, 1.7], [.46, .56, .80 if s_ < 0 else .66, 1.00 if s_ < 0 else .82])) + .05 * ns(y, 5, s_, 2); side_(ar, s_, f, lambda x, z: stain('#99968A', x, z, 5), rows(0, .35, 9), out='#6B6A64', y1=1.55); crumble_y(ar, s_, f, ST, r, y1=1.45, hgt=.15); [ar.pil([(s_ * XW, y - a, z - .08), (s_ * XW, y + a, z - .08), (s_ * XW, y + a, z + .08), (s_ * XW, y - a, z + .08)], (-s_, 0, 0), .04, pick(r, ST, .1), .025) for y, z, a in ((-1.3, .22, .18), (-.7, .36, .16), (-.2, .20, .17), (.4, .42, .18), (.9, .24, .16))]
    # ---- cobbles, a gutter down the middle, kerbs
    hf = lambda x, y: -.085 + bump(x, y, -2.5, -.7, .5, 1.1, .20) + bump(x, y, 2.5, -1.2, .8, 1.1, .24) + bump(x, y, -2.2, 1.45, .7, .4, .20) + bump(x, y, 2.0, 1.55, .8, .4, .20) + bump(x, y, -.5, -2.1, 1.4, .5, .13) + bump(x, y, .7, 1.85, .4, .3, .16) + .05 * ns(x, y, 7, .9); fl.quad([(-XW, YFR, -.045), (XW, YFR, -.045), (XW, YW + .1, -.045), (-XW, YW + .1, -.045)], '#22262A', (0, 0, 1)); gx = lambda y: .10 + .10 * sin(y * 1.1); y = YFR + .02; j = 0; CH = ('#6F7C86', '#7F8A8E', '#5E6C78', '#8E9088', '#75727E')
    while y < YW:
        q = min(r.uniform(.235, .275), YW + .06 - y); g0, g1 = gx(y) - .15, gx(y) + .15
        for a, c in ((-XW, g0), (g1, XW)):
            n = 8; e = .5 * (j % 2); us = [clamp((i - e) / n) for i in range(n + 2)]
            for u, v_ in zip(us, us[1:]):
                x0, x1 = lerp(a, c, u), lerp(a, c, v_)
                if x1 - x0 < .07 or hf((x0 + x1) / 2, y + q / 2) > .05: continue
                g_ = .014; d = lambda: r.uniform(-.012, .012); fl.quad([(x0 + g_ + d(), y + g_ + d(), -.004), (x1 - g_ + d(), y + g_ + d(), -.004), (x1 - g_ + d(), y + q - g_ + d(), -.004), (x0 + g_ + d(), y + q - g_ + d(), -.004)], pick(r, CH, .10), (d() * 6, d() * 6, 1), .80, .42)
        fl.quad([(g0 + .012, y + .008, -.012), (g1 - .012, y + .008, -.012), (gx(y + q) + .138, y + q - .008, -.012), (gx(y + q) - .138, y + q - .008, -.012)], pick(r, ('#A9A594', '#9A978A', '#B5AF9C'), .06), (0, 0, 1), .2, .4); y += q; j += 1
    sd = sand_('tsand', hf); lip_(fl, ('#6F7678', '#7F8580', '#5F686C'), r, (.6, 1.0)); lf = Bag('tl', .2); life(lf, r, [((CX + RW + .16, YA - .13, .42), (0, -1, 0), .13)], [((-2.32, 1.40, .16), (.3, -.8, .5), 5)]); walls = [ar.done(), w.done()]
    ex = [RM.barn('tbn', walls, 10, 5, lambda p, n: .015 < p.z < .075 and n.y < -.5, (.0045, .0085))]
    return finish('shellStreet', walls + [tr, rf, cl, ir, fl, sd, lf], weed('tw1', (-2.28, 1.15, .10), 2, 3, .055, a0=-1.6, spread=2.2) + weed('tw2', (2.28, -1.0, .14), 6, 3, .05) + droop('tw3', [(CX - .5, YA - .14, 2.06), (CX + .60, YA - .14, 1.98), (-1.45, 1.40, 1.48)], .06, 4) + ex, [gl.done()], seed=21)


# ================================================================ B. eleven things with one part you can take hold of
TILT = {}                                                                                                   # part node -> how it is turned at rest, written into the file after export
class Taken:
    """a thing from rooms.py, caught just before it is settled on the floor. Same place, same size, same paint; only sorted into what stays and what moves"""
    def __init__(s, maker):
        got = {}
        def catch(name, parts, tris=1000, wall=False, ao=.05, parents=None, keep=False): got.update(name=name, parts=parts, tris=tris, wall=wall, ao=ao, keep=keep)
        was = RM.R_; RM.R_ = catch
        try: maker()
        finally: RM.R_ = was
        P = got['parts']; s.name, s.tris, s.ao = got['name'], got['tris'], got['ao']; s.all = [o for o in (list(P) if isinstance(P, (list, tuple)) else [o for _, q in P.values() for o in q]) if o is not None and len(o.data.polygons)]; s.piv = {} if isinstance(P, (list, tuple)) else {k: v[0] for k, v in P.items() if v[0]}
        lo, hi = FN._bb(s.all); s.d = Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -float(lo[2]) - (max(0, -float(lo[2])) if got['keep'] else 0)))
        if got['wall']: s.d.y = .005 - float(hi[1])
        s.names = [o.data.name.split('.')[0] for o in s.all]; s.mov, s.extra, s.spin = [], 0, None
    def get(s, *names, after=None, count=99):
        i0 = s.names.index(after) if after else 0; q = [i for i in range(i0, len(s.all)) if s.names[i] in names][:count]; assert q, (s.name, names, s.names); return [s.all[i] for i in q]
    def drop(s, objs):
        k = [i for i, o in enumerate(s.all) if o not in objs]; s.names = [s.names[i] for i in k]; s.all = [s.all[i] for i in k]
    def add(s, objs): objs = [o for o in objs if o]; s.extra += sum(FN._tris0(o) for o in objs); s.all += objs; s.names += [o.data.name.split('.')[0] for o in objs]; return objs
    def loose(s, objs, pivot, frame=None, close=None, mid=None, rest=(), late=()):
        """objs: pieces where rooms.py left them. pivot: in frame. close: turns them from there to how they lie at rest. mid: from rest to half open, for the shadow. rest: new pieces already lying at rest in frame"""
        F = frame or Matrix(); I = Matrix(); R = F.to_3x3().to_4x4(); pv = Vector(pivot); w = F @ pv + s.d; close, mid = close or I, mid or I; T = Matrix.Translation
        for o in objs: o.data.transform(T(w) @ close @ T(-pv) @ F.inverted()); o.data.update()
        for o in rest: o.data.transform(T(w - pv)); o.data.update()
        ps = T(w) @ R @ mid @ T(-w)
        for o in [*objs, *rest]: o['pose'] = [v for row in ps for v in row]
        s.mov += [*objs, *rest]; s.w = w; s.q = F.to_quaternion(); s.add([o for o in rest])
    def done(s, more=None):
        body = [o for o in s.all if o not in s.mov]
        for o in body: o.data.transform(Matrix.Translation(s.d)); o.data.update()
        name = s.name + '2'; parts = {'body': (None, body)}
        for k, (pv, objs) in (more or {}).items(): parts[k] = (tuple(Vector(pv) + s.d), objs); parts['body'] = (None, [o for o in parts['body'][1] if o not in objs])
        parts['mov'] = (tuple(s.w), s.mov); a = FN.A(name, parts, s.tris + s.extra, ao=s.ao, fit=None, centre=False, sink=-float(FN._bb(s.all)[0][2]))
        for o in s.all: o['look'] = 1
        if abs(s.q.angle) > 1e-4: TILT[name + '.mov'] = s.q
        return a
def tilt_(path):
    """parts that sit in a leaning thing keep their lean on the node, so that turning them about one axis is a clean hinge"""
    if not TILT: return
    import json, struct
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); rest_ = b[20 + n:]
    for k in j['nodes']:
        q = TILT.get(k.get('name'))
        if q: k['rotation'] = [q.x, q.z, -q.y, q.w]
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); open(path, 'wb').write(b[:8] + struct.pack('<I', 20 + len(t) + len(rest_)) + struct.pack('<I', len(t)) + b'JSON' + t + rest_)
RX = lambda a: Matrix.Rotation(a, 4, 'X'); RY = lambda a: Matrix.Rotation(a, 4, 'Y'); TR = lambda *v: Matrix.Translation(v)


def threeBeds2():
    t = Taken(RM.threeBeds); m = t.get('bk1'); V = [v.co for v in m[0].data.vertices]; y0 = min(v.y for v in V); f = [v for v in V if v.y < y0 + .005 and v.z > .028]; t.loose(m, (sum(v.x for v in f) / len(f), y0 + .002, min(v.z for v in f)), mid=RX(.25)); return t.done()


def streetClock2():
    t = Taken(RM.streetClock); m = t.get('hm', 'hh', 'hb'); c = m[-1].data.vertices; t.loose(m, sum((v.co for v in c), Vector()) / len(c)); return t.done()


def recipeBook2():
    """shut. The cover carries the left-hand page with it, so page nine is under it when it goes over"""
    t = Taken(RM.recipeBook); t.drop(t.get('bn')); F = TR(0, 0, .0215) @ RX(.62); h = .0106; W, D = .043, .0295; m = t.get('cv-1', 'pg-1', 'l0', 'l1', 'l2', 'l3', 'l4', 'pie', 'crs', 'stm'); z = 2 * h - .0004; G = lambda x=0, y=0, k=0: ground((x, y, z + k)); cr, gd = clay('#F0DFB6', .2), clay('#E0A83E', .6); c = (.0215, -.0010)
    fr = [(.0050, -.0262), (.0392, -.0262), (.0392, .0262), (.0050, .0262)]; r = [flat(f'cf{i}', line2((fr[i], fr[(i + 1) % 4]), .0008), G(0, 0, .0002), gd, .0006) for i in range(4)]
    r += [flat('cp', [(-.0125, .0005), (.0125, .0005), (.0092, -.0082), (-.0092, -.0082)], G(*c, .0002), clay('#D08F45', .15), .0009), flat('cc', [(-.0144, .0005), (.0144, .0005), (.0128, .0050), (.0070, .0082), (0, .0092), (-.0070, .0082), (-.0128, .0050)], G(*c, .0002), clay('#EBC27A', .15), .0012), flat('cs', line2(((.001, .0112), (-.0016, .0142), (.0016, .0172), (-.0006, .0200)), .0008), G(*c, .0002), cr, .0008)] + [flat(f'cv{i}', line2(((x, .0025), (x + .0012, .0055)), .0006), G(*c, .0014), clay('#9A5A2E', .1), .0004) for i, x in enumerate((-.0070, -.0005, .0060))]
    r += [flat('cb', [(W + .0004, D + .0004), (W - .0170, D + .0004), (W - .0128, D - .0044), (W - .0072, D - .0060), (W - .0050, D - .0120), (W + .0004, D - .0165)], G(0, 0, .0002), clay('#2A2220', .05), .0010), flat('cg', [(W - .0170, D + .0004), (W - .0205, D + .0002), (W - .0150, D - .0070), (W - .0085, D - .0090), (W - .0060, D - .0150), (W + .0002, D - .0205), (W + .0003, D - .0165), (W - .0050, D - .0120), (W - .0072, D - .0060), (W - .0128, D - .0044)], G(0, 0, .0002), clay('#6A3A26', .05), .0007)]
    r += [blk(f'cn{i}', (.0395, y, z - .0002), (.0076, .0076, .0022), '#D9A548', seed=i, gloss=.6, cham=.35) for i, y in enumerate((-.0262,))] + [domes('gd', [((.0110, -.0205, z), (0, 0, 1), .0046, .0010), ((.0162, -.0232, z), (0, 0, 1), .0022, .0008)], clay('#6E3A1C', .85), seg=7, rings=1)]
    t.loose(m, (0, 0, h), F, close=RY(pi), mid=RY(-1.5), rest=r); t.add([barn('bn', t.get('cv1'), 2, 3, lambda p, n: p.z > .045 or p.x > .035, (.0020, .0034))]); return t.done()


def suitcase2():
    """shut, belted. Inside, over the stockings, the gown he meant to lecture in, folded square, and one shell"""
    t = Taken(RM.suitcase); W, D, H_ = .046, .030, .026; lt = '#B8743E'; O_ = TR(0, D + .0015, H_ + .0010) @ Euler((-.24, 0, .02)).to_matrix().to_4x4(); t.drop(t.get('lo') + t.get('st0', 'st1', 'st2', 'to0', 'to1', 'to2')); up_ = t.get('li', *[f'ld{i}' for i in range(9)], 'pk', 'ph', 'p2', 'p3')
    for o in up_: o.data.transform(O_ @ TR(0, .0176, 0) @ O_.inverted())
    q = [sheet('lo', [[(-W - .002, 0), (W + .002, 0), (W + .002, .056), (W - .003, .060), (-W + .003, .060), (-W - .002, .056)]], plane((0, .0195, 0)), .0016, clay(lt, .3))] + [plank(f'lr{s_}', (s_ * W, .0095, .001), (s_ * W, .0095, .0575), .0205, .0042, shade(lt, -.05), up=(1, 0, 0), n=1, gloss=.3, tone=.06, seed=s_) for s_ in (-1, 1)] + [plank(f'lt{i}', (-W + .001, .0095, z), (W - .001, .0095, z), .0205, .0042, shade(lt, .04 * i), up=(0, 0, 1), n=1, gloss=.3, tone=.06, seed=i + 5) for i, z in enumerate((.0024, .0574))]
    q += [strap(f'lb{i}', [(x, .0118, .0010), (x, .0220, .0040), (x, .0222, .0300), (x, .0220, .0560), (x, .0120, .0606), (x, .0010, .0604)], [.0048] * 6, clay('#7A4526', .35), up=(0, 1, .3), step=.014, thick=.0012, tip=0) for i, x in enumerate((-.0270, .0270))] + [blk(f'lh{i}', (x, .0050, .0618), (.0070, .0080, .0022), '#D9A548', (0, 0, 0), seed=i + 3, gloss=.7) for i, x in enumerate((-.027, .027))] + [domes('lc', [((x * (W - .003), .0210, z), (x * .5, 1, 0), .0052, .0016) for x in (-1, 1) for z in (.0060, .0540)], clay('#7A4526', .4), seg=6)]
    for o in q: o.data.transform(O_)
    t.add(q); t.loose(up_ + q, (0, D + .0015, H_ + .0010), None, close=RX(pi / 2 + .24), mid=RX(-pi / 2 - .24))
    nv, rd = '#3A3F66', '#C4473B'; g = [blk(f'gw{i}', (-.0085 + .0008 * i, -.0135 - .0006 * i, .0098 + .0056 * i), (.0680 - .0022 * i, .0262 - .0010 * i, .0062), shade(nv, .05 * i), (0, 0, .03 * (-1) ** i), seed=i, gloss=.12, tone=.10, cham=.45) for i in range(4)]; zt = .0098 + .0056 * 3 + .0031
    g += [strap('gr', [(-.0330, -.0262, zt - .010), (-.0325, -.0258, zt - .0006), (-.0180, -.0160, zt + .0008), (-.0070, -.0060, zt + .0008), (-.0040, -.0010, zt - .0020)], [.0062, .0062, .0060, .0052, .0046], clay(rd, .3), up=Z, step=.012, thick=.0010, tip=0), strap('gs', [(.0120, -.0262, zt - .010), (.0115, -.0258, zt - .0006), (.0040, -.0160, zt + .0008), (-.0030, -.0060, zt + .0009), (-.0040, -.0010, zt - .0018)], [.0062, .0062, .0060, .0052, .0046], clay(rd, .3), up=Z, step=.012, thick=.0010, tip=0), domes('gb', [((-.0042, -.0052, zt + .0014), (0, 0, 1), .0024, .0018), ((-.0060, -.0265, zt - .0060), (0, -1, .2), .0018, .0012)], clay('#E3B34A', .7), seg=7)]
    g += [whelk('sh', (.0165, -.0150, zt + .0004), .0044, '#F2D9BE', (.75, -.25, .55), '#C98A6E', seg=8, gloss=.5)]; tk = t.get('tk', 't1', 't3', 't4', 't5', 't6'); M0 = plane((-.0060, -.0170, H_ + .0125), (-.50, .13, 0)); M1 = plane((-.0185, -.0050, H_ + .0060), (-1.12, .02, .30))
    for o in tk: o.data.transform(M1 @ M0.inverted())
    t.add(g); return t.done()


def brokenDoor2():
    t = Taken(RM.brokenDoor); stay = t.get('pr', 'md', 'tf'); t.loose([o for o in t.all if o not in stay], (-.0640, .0085, 0), Euler((-.13, .035, 0)).to_matrix().to_4x4()); return t.done()


def ropeTable2():
    t = Taken(RM.ropeTable); a = -2.05; R = float(np.interp(.014, (.002, .010, .034), (.050, .040, .018))); t.loose(t.get('rp', 'lp', 'lk', 'te'), (R * cos(a), .006 + R * sin(a) - .0070, .0140)); return t.done()


def bellBracket2():
    t = Taken(RM.bellBracket); ir = clay('#5A5558', .45); c = Vector((-.0890, -.0068, .2502)); hk = [tube('hk', [c + Vector(v) for v in ((0, 0, .0030), (.0002, -.0006, -.0070), (-.0004, -.0006, -.0180), (.0050, -.0006, -.0262), (.0126, -.0006, -.0246), (.0152, -.0006, -.0160), (.0142, -.0006, -.0105))], [.0036, .0036, .0038, .0040, .0038, .0032, .0018], ir, seg=5, step=.0085), turn('hc', [(.0030, -.0020), (.0048, .0000), (.0048, .0030), (.0030, .0046)], clay('#8A5236', .3), seg=6, loc=c + Vector((0, -.0004, -.0060)))]; dab(hk, mottle('#A55A32', 40, .10, .4, .8, 6, .05)); t.drop(t.get('wd0', 'wd1')); t.add(hang('wd', [(-.0560, -.012, .2715)], .034, 5, w=.0044)); m = t.get('ey') + t.add(hk); t.loose(m, (-.0890, -.0068, .2700)); return t.done()


def polishTin2():
    """shut, the lid pressed on. Lift it and the two fingers are still there"""
    t = Taken(RM.polishTin); t.drop(t.get('bn')); i = t.names.index('ld'); ld = t.all[i:i + 9]; F = TR(-.010, -.0060, 0) @ RX(.16); L_ = TR(.0130, .0250, .0330) @ Euler((1.08, 0, .30)).to_matrix().to_4x4(); pv = Vector((0, 0, .0062))
    for o in ld: o.data.transform(F @ TR(*pv) @ L_.inverted())
    t.loose(ld, pv, F, mid=TR(.0, .0, .030)); t.add([barn('bn', t.get('tn'), 5, 5, lambda p, n: n.z < .5 and p.z < .012, (.0024, .0044))]); return t.done()


def brokenCart2():
    t = Taken(RM.brokenCart); t.drop(t.get('bn')); w2 = t.get('w2r', 'w2i', 'w2h', *[f'w2s{i}' for i in range(6)]); M0 = TR(-.0300, -.0470, .0075) @ Euler((.10, -.12, .3)).to_matrix().to_4x4(); F = TR(-.0300, -.0470, .0085) @ RX(.15); b = barn('b2', w2[:1], 2, 4, lambda p, n: p.y < -.05 and n.z > .1, (.0026, .0040))
    for o in w2 + [b]: o.data.transform(F @ M0.inverted())
    t.add([b]); wd = [o for o in t.all if o.data.name.split('.')[0] in ('fl0', 'fl1', 'fl2', 'sd-1', 'sd1', 'en-1', 'en1', 'hd-1', 'hd1')]; t.loose(w2 + [b], (0, 0, 0), F); t.add([barn('bn', wd, 6, 5, lambda p, n: p.z < .034 and n.y < .3, (.0028, .0054))]); return t.done()


def mantel2():
    t = Taken(RM.mantel); t.loose(t.get('dg1', 'dg1e', 'dg1l', 'dg1g-1', 'dg1g1'), (.0350, -.0210, .1186)); return t.done()


def oldBell2():
    """the clapper is still in it"""
    t = Taken(RM.oldBell); pv = Vector((.0300, -.0060, .0170)); B = TR(*pv) @ Matrix.Rotation(-.62, 4, 'Z') @ RY(-1.02) @ Matrix.Rotation(-.25, 4, 'Z'); down = (B.inverted().to_3x3() @ Vector((0, 0, -1))); down.z = 0; k = down.normalized() * .001; ir = '#A39A8C'; top = Vector((0, 0, .0840)); e = Vector((k.x, k.y, .0040)); d = (e - top).normalized()
    c = [tube('cl', [top, top.lerp(e, .5), e], [.0036, .0040, .0050], clay(ir, .4), seg=6, step=.030), turn('cb', [(.0050, -.0110), (.0110, -.0060), (.0132, .0010), (.0110, .0080), (.0062, .0120), (.0066, .0190), (.0040, .0210)], clay(ir, .45), seg=9, loc=e, rot=(Vector((0, 0, -1)).rotation_difference(d)).to_euler())]; dab(c, mottle('#9A5636', 34, .10, .4, .7, 6, .05))
    for o in c: o.data.transform(B)
    bell = [o for o in t.all if o.data.name.split('.')[0] in ('bl', 'cr0', 'cr1', 'cr2', 'cr3', 'ct', 'bb')]; t.add(c); t.loose(c, B @ top); a = t.done({'bell': (pv, bell)}); return a


# ================================================================ the table
ROOM = dict(tankRoom=tankRoom, viewBench=viewBench)
SHELLS = dict(shellHall=shellHall, shellShop=shellShop, shellKitchen=shellKitchen, shellBed=shellBed, shellRound=shellRound, shellBoat=shellBoat, shellStreet=shellStreet)
LOOSE = {f.__name__: f for f in (threeBeds2, streetClock2, recipeBook2, suitcase2, brokenDoor2, ropeTable2, bellBracket2, polishTin2, brokenCart2, mantel2, oldBell2)}
ALL = {**ROOM, **SHELLS, **LOOSE}
if __name__ == '__main__':
    ids = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if not a.startswith('--')]; bad = [i for i in ids if i not in ALL]; assert not bad, bad
    out = 'xrooms2' if ids else 'rooms2'; export(out, [ALL[i]() for i in (ids or ALL)]); tilt_(os.path.join(K.ROOT, 'art', 'build', out + '.glb'))
