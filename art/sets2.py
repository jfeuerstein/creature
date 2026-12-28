"""More close sets: every zone gets its own stage for the four touches that used to share one.  Pack `sets2`.
tools/blender.sh art/sets2.py                builds everything into public/models/sets2.glb
tools/blender.sh art/sets2.py creviceWall    builds just that one into the scratch pack public/models/xsets2.glb

A variant is a new film set round an old floor. The game puts animals, hand and net down at fixed coordinates, so the
floor under them is taken from the finished mesh in sets.py (see Stage) and never sculpted again: only its colour and
shading change where the player works. New heights may be added outside that area, through `more`. Units as in sets.py.

  creviceWall creviceMussel creviceKelp creviceStreet   vary crevice    work area |x| < 1.7, y -7 to 3.2, mouth 1.72 wide at y 2.9
  sandbrushRib sandbrushWeed sandbrushShell             vary sandbrush  work area |x| < 2.1, y -3 to 3.2
  sandflatRib sandflatMud                               vary sandflat   work area |x| < 2.3, y -3.4 to 3.2
  channelWeed channelKelp                               vary channel    work area the whole run, y -1.9 to 1.9
"""
import shore, sets
from sets import *

REG = {}
def scene(*names):
    def deco(fn):
        for n in names: REG[n] = fn
        return fn
    return deco


# ---------------------------------------------------------------- the old floors
class _Got(Exception): pass
class Stage:
    """the floor of a stage in sets.py: its columns, rows and the height of the finished mesh. It is caught on its way
    into terrain(), so a change to the old stage arrives here by itself"""
    all = {}
    def __init__(s, n):
        got = []; real = sets.terrain
        def grab(name, xs, ys, h, paint, shade_=None, k=1.0): got.extend((xs, ys, h)); raise _Got
        sets.terrain = grab
        try: sets.REG[n](n)
        except _Got: pass
        finally: sets.terrain = real
        s.xs, s.ys, s.h = got; o = real(n + 'old', s.xs, s.ys, s.h, lambda p, q: ('#888888', 0)); s.sk = Skin(o); bpy.data.objects.remove(o)
    def __call__(s, x, y): return s.sk.down(x, y)[0].z
def stage(n):
    if n not in Stage.all: Stage.all[n] = Stage(n)
    return Stage.all[n]


def cut(a, lo, hi, m=1, wide=None):
    """columns or rows of the old floor between lo and hi, each split in m, and a few far ones to reach the edge"""
    q = [v for v in a if lo - 1e-6 <= v <= hi + 1e-6]; out = []
    for u, v in zip(q, q[1:]): out += [u + (v - u) * i / m for i in range(m)]
    out.append(q[-1]); return ([-wide] if wide and -wide < lo - .3 else []) + out + ([wide] if wide and wide > hi + .3 else [])


def floor_(name, old, xs, ys, paint, relief, more=None, k=1.0):
    """the old floor in new clothes. relief(x, y) is what the light sees; more(x, y) is real height added outside the work area"""
    return terrain(name, xs, ys, (lambda x, y: old(x, y) + more(x, y)) if more else old, paint, relief, k)


# ---------------------------------------------------------------- small things
def flakes(b, old, R, pts, cols, r=(.05, .13), g=.4, up=.012):
    """crushed shell pressed flat into the floor: thin, so nothing stands in the way of a hand"""
    for x, y in pts:
        q = R.uniform(*r) * .8; m = R.choice((5, 6, 6, 7)); a = R.uniform(0, 6.28); s_ = R.uniform(.55, .95); P = []
        for j in range(m): d = pol(q * R.uniform(.86, 1.1), a + 2 * math.pi * j / m); d = Vector((d.x * math.cos(a) - d.y * s_ * math.sin(a), d.x * math.sin(a) + d.y * s_ * math.cos(a), 0)); P.append(Vector((x + d.x, y + d.y, old(x + d.x, y + d.y) - .004)))
        A_ = (P[1] - P[0]).cross(P[2] - P[0]).z; P = P if A_ > 0 else P[::-1]; c = mix(R.choice(cols), '#E6D8C6', .42); top = Vector((x, y, old(x, y) + up + q * .30)); b.add([top] + P, [(0, j, j % m + 1) for j in range(1, m + 1)], [(mix(c, '#FFFFFF', .22), g)] + [(mix(c, '#6A5A52', .20), g) for _ in range(m)])


def husk(b, p, d, n, l, hue, R, w=1.0, far=False):
    """a small shut mussel for beds of hundreds: only the upper side, pointed at p, round and pale-rimmed at the far end"""
    d = Vector(d).normalized(); n = Vector(n); n = (n - d * n.dot(d)).normalized(); s_ = d.cross(n); p = Vector(p); rings, cols = [], []; an = (math.pi, math.pi * .64, math.pi * .32, 0) if far else (math.pi, math.pi * .76, math.pi * .5, math.pi * .24, 0); hi = (0, .55, 1, .4, 0)
    for t, wd, h in ((.14, .17, .15), (.52, .33 * w, .31), (.86, .26 * w, .22)) if far else ((.08, .12, .12), (.32, .28 * w, .28), (.66, .35 * w, .31), (.91, .23 * w, .18)):
        c = p + d * l * t; rings.append([c + s_ * l * wd * math.cos(a) + n * l * h * math.sin(a) for a in an]); k = mix('#161B38', hue, .2 + .8 * t); e_ = (mix(k, '#0A0C1C', .55), .6); cols.append([e_, (mix(k, '#C4D0F6', .12 + .30 * t), .72), (k, .72), e_] if far else [e_] + [(mix(k, '#C4D0F6', (.10 + .34 * t) * q), .72) for q in hi[1:4]] + [e_])
    b.loft(rings, cols, p, p + d * l * 1.02, ca=('#5A4C54', .5), cb=(mix(hue, '#C8D2F4', .45), .7), closed=False)


def laid(b, c, x, y, z, w, h, d, col, R):
    """a brick in a wall: crisper than shore.brick. centre of its back face, axes, size; col(point) gives the colour"""
    c, x, y, z = Vector(c), Vector(x), Vector(y), Vector(z); P = outline(w, h, R, c=.15, jit=.06); t = R.uniform(-.16, .16); sl = R.uniform(-.06, .06)
    C = lambda p, k=0: (mix(mix(col(p)[0], '#FFE0C0' if t > 0 else '#1E1420', abs(t)), '#241A1C', k), .3); Q = lambda k, e: [c + x * px * (1 - (1 - k) * h / w) + y * py * k + z * (e + sl * px * d) for px, py in P]
    A0, A1 = Q(1.0, 0), Q(.84, d); b.loft([A0, A1], [[C(p, .50) for p in A0], [C(p) for p in A1]], None, c + z * d * 1.10, cb=C(c + z * d))


def urchin(b, p, r, R, c1='#5E2F6E', c2='#B07CC4', k=46, tipc='#E9C9E6'):
    """a round body and a coat of spines that all point away from it"""
    p = Vector(p) + Z * r * .42; bead(b, p - Z * r * .3, Z, r * .66, (mix(c1, '#1A0E20', .35), .4), top=(c1, .4), h=1.1, seg=8)
    for i in range(k): z = 1 - 1.18 * (i + .5) / k; q = math.sqrt(max(0, 1 - z * z)); a = i * 2.39996 + R.uniform(-.15, .15); d = Vector((q * math.cos(a), q * math.sin(a), z)); l = r * R.uniform(.85, 1.15); b.tube([p + d * r * .5, p + d * (r * .55 + l * .75)], [r * .085, r * .03], grad([c1, c2, tipc], .5), seg=3, per=1, caps=(0, 1))


def spoon(b, p, a, l, R):
    """a teaspoon from the harbor café, a little bent"""
    p = Vector(p); d, s_ = pol(1, a), pol(1, a + math.pi / 2); sil = lambda t, k=0: (mix(mix('#8E989E', '#F2F6F4', t), '#6A6A5E', k), .86); S = 12; bw, bl = l * .15, l * .20; c = p + d * bl + Z * l * .055
    E = lambda k, z: [c + d * bl * k * math.cos(q) * (1.12 if math.cos(q) > 0 else .95) + s_ * bw * k * math.sin(q) + Z * z for q in [2 * math.pi * j / S for j in range(S)]]
    b.loft([E(.80, -.05), E(1.0, .03), E(.86, .045), E(.45, -.015)], [sil(.1, .3), sil(.9), sil(.75), sil(.35)], None, c - Z * .035, cb=sil(.55))
    P = [c + d * bl * .92 + Z * .03, c + d * (bl + l * .13) + Z * .085, c + d * l * .48 + s_ * l * .012 + Z * .06, c + d * l * .74 + s_ * l * .03 + Z * .03]; b.tube(P, [l * .040, l * .034, l * .040, l * .070], lambda t: sil(.55 + .35 * math.sin(t * 5)), seg=6, per=3, flat=.5, tip=.6)


def bottle_cap(b, p, r, c, n=(0, -.25, 1)):
    """a crimped lid, painted, with a rusty edge"""
    u, v, n = frame(n); p = Vector(p); S = 18; Q = lambda k, z, w=0: [p + (u * math.cos(2 * math.pi * j / S) + v * math.sin(2 * math.pi * j / S)) * r * k * (1 + (w if j % 2 else -w)) + n * r * z for j in range(S)]
    b.loft([Q(1.10, .0, .07), Q(1.02, .20, .05), Q(.88, .36), Q(.60, .38), Q(.54, .38)], [('#7A3E28', .4), (mix(c, '#7A3E28', .35), .5), (c, .6), (c, .6), ('#F4E6C8', .6)], None, p + n * r * .37, cb=('#F4E6C8', .6))


def stones_(b, S_, R, pts, cols, r=(.06, .16), g=.45):
    for x, y in pts: h_ = S_.down(x, y); bead(b, h_[0], h_[1] + pol(.3, R.uniform(0, 6)), R.uniform(*r), (R.choice(cols), g), h=R.uniform(.5, .8), seg=6, sq=R.uniform(.65, 1))
def on_wall(S_, x, z, y=0.0):
    """the wall at x, z seen from the front; looks a little higher and lower if there is a joint right there"""
    for d in (0, .08, -.08, .16, -.16, .3):
        h_ = S_.cast((x + d * .3, y, z + d), (0, 1, 0), 6)
        if h_: return h_[0]
    return Vector((x, 3.3, z))
def sides(R, n, x0, x1, y0, y1): return [(R.choice((-1, 1)) * R.uniform(x0, x1), R.uniform(y0, y1)) for _ in range(n)]


# ================================================================ burrows (crevice)
Y0 = 2.75      # where the light stops on the old doorstep
def gloom(c, p, to='#0C0A0E'): return mix(c, to, sm(Y0 - .25, Y0 + .55, p.y) * sm(1.35, .75, abs(p.x)) * sm(5.6, 4.9, p.y))
def black(wash, r_, y0, to='#0A080C'):
    """paint the inside of the mouth: r_(P) below 1 is inside, y0 is where it starts to go dark"""
    def f(P, N, C, G, K_): C, G = wash(P, N, C, G, K_); m = (1 - ns(1.0, 1.10, r_(P))) * ns(y0, y0 + .55, P[:, 1]); return cmix(C, to, m), G * (1 - m)
    return f


@scene('creviceWall')
def crevice_wall(n):
    """the foot of the harbor wall: big dressed blocks leaning back, a drain with an arch of pale stones, green up to the tide line"""
    R = random.Random(21); old = stage('crevice'); face = lambda z: 2.86 + .17 * z
    rib = lambda x, y: ripples(x, y, .74, 21, bend=.22, lean=.05) * sm(3.0, 2.0, y + .2 * abs(x)); run = lambda x, y: sm(.85, .15, abs(x - .22 * math.sin(y * 1.1 + .6))) * sm(-3.2, 2.4, y)
    def paint(p, q): t = rib(p.x, p.y); c = mix('#A98E6C', '#F2DDB2', .10 + .85 * t + .25 * nz(p, .8, 2)); c = mix(c, '#7C6A58', (1 - sm(0, .4, t)) * .5); c = mix(c, '#5E7A34', run(p.x, p.y) * (.42 + .3 * nz(p, 1.6, 4))); c = mix(c, '#4E5E3A', sm(1.5, 2.6, p.y) * .45); return gloom(c, p), .36 + .2 * run(p.x, p.y)
    fl = floor_(n + 'f', old, cut(old.xs, -4.5, 4.5, wide=7.6), cut(old.ys, -8.8, 5.0), paint, lambda x, y: .15 * rib(x, y) + .02 * nz((x, y, 0), 2.2, 3), k=1.5)
    BC = ['#A79C8A', '#8F939A', '#B9A98C', '#9A8E80', '#86898E', '#B0A79A']; w = Clay(n + 'w', 4, warp=.035, wf=.9, k=.03); z = -.05
    for r, hh in enumerate((.70, .66, .72, .70, .74, .78, .80)):
        x = -5.6 + (.0, .85, .3, 1.1, .5, 1.25, .2)[r]
        while x < 5.4: wd = R.uniform(1.25, 1.95); w.slab((x + wd / 2, face(z) + .5 + R.uniform(-.045, .045), z + hh / 2), (wd - .055, 1.0, hh - .05), R.choice(BC), (R.uniform(-.03, .03), R.uniform(-.012, .012), R.uniform(-.02, .02)), rnd=.20); x += wd
        z += hh
    for i in range(7): a = math.pi * (i + .5) / 7; w.slab((1.12 * math.cos(a), face(1.2) + .22, .74 + 1.12 * math.sin(a)), (.56 + .10 * (i == 3), .86 + .12 * (i == 3), .455), ('#F2E6CC', '#DDCBA8', '#E8DCC4')[i % 3], (.10, -a, 0), rnd=.24)
    for s_ in (-1, 1): [w.slab((s_ * 1.15, face(.3) + .22, z_), (.60, .88, .40), ('#DDCBA8', '#F0E4CA')[(s_ > 0) ^ (z_ > .3)], (0, 0, .03 * s_), rnd=.24) for z_ in (.14, .55)]
    w.log([(0, .5, .74), (0, 5.2, .74)], .86, None, k=.05, sub=True); w.slab((0, 3.0, .10), (1.72, 4.6, 1.32), None, 0, rnd=.10, k=.05, sub=True)
    for q in ((-2.2, 2.9, .5), (2.6, 2.9, 1.0), (-1.9, 3.1, 1.9), (1.7, 3.2, 2.5), (-.6, 3.3, 2.4), (.6, 3.4, 3.2), (3.0, 3.2, 2.2)): w.thumb(q, .3, .05)
    for a_, b_ in (((-2.9, 2.9, 1.0), (-2.2, 2.9, .9)), ((1.8, 3.0, .55), (2.3, 3.0, .35)), ((-1.0, 3.3, 2.75), (-.3, 3.3, 2.6))): w.score(a_, b_, .04, .03)
    X0, Z0 = 2.10, 2.30; base = rubbed(dark='#2A2A24', pale='#F4EAD2', foot='#33402C', H=1.0, foot_to=.42, seed=7, pale_k=.6, dark_k=.85)
    def slime(P, N, C, G, K_):
        C, G = base(P, N, C, G, K_); z_ = P[:, 2] + .16 * pn(P, 1.2, 3) + .10 * pn(P * np.array([3.4, 1, .5], np.float32), 1.0, 6); C = cmix(C, '#4F6A2C', (1 - ns(.9, 1.35, z_)) * .72); C = cmix(C, '#8DBB35', ns(.80, 1.08, z_) * (1 - ns(1.42, 1.60, z_)) * .92)
        r_ = np.hypot(P[:, 0], np.maximum(P[:, 2] - .74, 0)); ar = (1 - ns(1.36, 1.44, r_)) * ns(.86, .92, r_); C = cmix(C, '#F2E8CE', ar * ns(.35, 1.2, P[:, 2]) * .62 * ns(-.30, .05, K_))
        C = cmix(C, '#A8512C', np.exp(-((P[:, 0] - X0) / .20) ** 2) * ns(.7, 1.6, P[:, 2]) * (1 - ns(Z0 - .1, Z0 + .1, P[:, 2])) * .75); return C, np.maximum(G, .5 * (1 - ns(1.2, 1.6, z_)))
    wall = w.skin(5600, .052, black(slime, lambda P: np.where(P[:, 2] > .74, np.hypot(P[:, 0], P[:, 2] - .74), np.abs(P[:, 0])) / .90, 3.10), floor=.02, eye=EYES, lump=.022, lf=2.4, fine=.010); S_ = Skin([fl, wall]); b = Bag(n + 'b')
    # the mooring ring, thick as a wrist, with a boss and a frayed blue rope end
    q = on_wall(S_, X0, Z0); bead(b, q, -Y, .24, ('#6A3A2C', .35), top=('#B4623A', .35), h=.6, seg=9); rc = q + Vector((.02, -.34, -.44)); rr = [rc + Vector((.48 * math.sin(a), .02 * math.cos(a), .48 * math.cos(a))) for a in [2 * math.pi * i / 16 for i in range(17)]]
    b.tube(rr, [.105 + .018 * math.sin(i * 1.3) for i in range(17)], lambda t: (mix('#7A4230', '#D07A44', .5 + .5 * math.sin(t * 17)), .35), seg=7, per=1, caps=(0, 0))
    lo = rc - Z * .48; cordage(b, [lo + Vector(v) for v in ((.02, .13, .12), (-.10, -.06, .16), (-.06, -.17, -.02), (.10, -.14, -.22), (.16, -.10, -.62))] + [S_.down(2.38, 2.42)[0] + Z * .09, S_.down(2.75, 1.9)[0] + Z * .08, S_.down(3.4, 1.75)[0] + Z * .08], .082, ('#2C6E96', '#7CC0D8'), per=2)
    # what lives on the line
    for x, m, wd, z_ in ((-2.75, 6, 1.2, 1.28), (-1.55, 3, .5, 1.36), (1.45, 3, .4, 1.34), (3.05, 4, .8, 1.26)): skirt(b, on_wall(S_, x, z_), -Y, X, m, wd, .62, ['green', 'green', 'bottle'], R, w=.075)
    on = lambda x0, x1, z0, z1: (lambda p, q: q.y < -.5 and x0 < p.x < x1 and z0 < p.z < z1)
    for p, q in pick(wall, R, 7, on(-3.2, -1.45, .35, 2.2), .30) + pick(wall, R, 5, on(1.45, 3.2, .3, 1.2), .30): limpet(b, p, q, R.uniform(.15, .25), R, cols=('#D8C8A4', '#8E7A5E'))
    for p, q in cluster(wall, R, 14, lambda p, q: q.y < -.5 and abs(p.x) < 3.3 and 1.7 < p.z < 2.8 and abs(p.x - X0) > .75, .5, .15, 3): b.barnacle(p, q, R.uniform(.07, .12), seg=6)
    spoon(b, S_.down(-2.80, .50)[0], .66, 1.55, R); bottle_cap(b, S_.down(2.12, .95)[0] + Z * .03, .27, '#D23C2C')
    for x, y, s_ in ((-1.35, 2.30, .16), (1.62, 2.12, .14), (-2.05, 2.05, .13)): shell_spire(b, S_.down(x, y)[0], s_ * 2.2, s_, '#6E5E4E', '#3E3A3C', rot=R.uniform(0, 6), S=6, whorls=2)
    cobble(b, S_.down(-2.5, -2.2)[0] + Z * .16, .62, .42, .3, .5, lambda p: '#C2593A', tilt=(.05, .08), n=8, crown=.10, sq=.4); shell_fan(b, S_.down(2.5, -1.6)[0] + Z * .02, .25, '#F2E2C4', '#C98A5A', rot=2.2, S=9)
    stones_(b, S_, R, sides(R, 9, 2.4, 2.95, -5.2, 1.6) + [(s_ * R.uniform(1.0, 2.2), R.uniform(2.25, 2.6)) for s_ in (-1, 1) for _ in range(5)], ['#C9BBA2', '#8B8790', '#A4705A', '#E9DCC4', '#5E5A64'])
    return A(n, [fl, wall, b.obj()], ao=.08)


@scene('creviceMussel')
def crevice_mussel(n):
    """the mussel beds: a flat slab on two squat stones, and hardly a hand of rock to be seen under the blue-black shells"""
    R = random.Random(22); old = stage('crevice'); lump_ = lambda x, y: .05 * nz((x, y, 0), 2.4, 3) + .05 * nz((x, y, 0), 5.0, 5)
    def paint(p, q): v = nz(p, 1.5, 2) + .6 * nz(p, 3.4, 6); c = mix('#6A627E', '#B2A8C0', .5 + .8 * v); c = mix(c, '#3E3A54', .6 * sm(.05, .45, nz(p, .7, 9))); c = mix(c, '#35324A', sm(1.7, 3.0, abs(p.x) + .5 * nz(p, .8, 4)) * .5); return gloom(mix(c, '#2E2C44', sm(1.6, 2.9, p.y) * .5), p), .5
    fl = floor_(n + 'f', old, cut(old.xs, -4.5, 4.5, wide=7.6), cut(old.ys, -8.8, 5.0), paint, lump_, k=1.5)
    RC = ['#5C5A70', '#6E6878', '#4C4E66', '#7A7080']; k = Clay(n + 'k', 3, warp=.08, wf=.9, k=.12)
    for s_ in (-1, 1): k.ball((s_ * 1.72, 3.42, .22), (.84, .82, .86), R.choice(RC), .2 * s_); k.ball((s_ * 2.55, 3.05, .08), (.80, .70, .55), R.choice(RC), -.2 * s_); k.ball((s_ * 3.5, 3.5, .15), (1.0, 1.0, .85), R.choice(RC))
    k.slab((-.10, 4.22, 1.80), (4.7, 1.60, .62), '#C2B6BC', (.10, .045, .03), rnd=.40, k=.03); k.slab((-3.5, 4.4, 1.15), (2.6, 1.6, .5), '#6E6878', (.12, -.10, .1), rnd=.46)
    for x, y, z_, rx, ry, rz in ((-2.3, 5.9, 1.5, 1.9, 1.1, 1.3), (.3, 5.8, 1.6, 1.7, 1.0, 1.25), (2.7, 5.4, 1.2, 1.7, 1.2, 1.3), (-3.9, 7.4, 2.1, 2.2, 1.4, 1.5), (-.9, 7.8, 2.5, 2.1, 1.4, 1.5), (2.2, 7.5, 2.2, 2.1, 1.4, 1.5), (4.8, 6.5, 1.6, 1.8, 1.6, 1.4), (.6, 10.0, 3.0, 5.5, 2.0, 1.9), (-5.8, 5.2, .8, 1.7, 1.6, 1.4), (5.6, 4.2, .6, 1.5, 1.4, 1.1)): k.ball((x, y, z_), (rx, ry, rz), R.choice(RC), R.uniform(-.2, .2))
    k.ball((0, 5.0, .4), (1.7, .7, 1.4), '#2A2838'); k.ball((0, 3.75, .15), (.86, 1.55, 1.42), None, 0, k=.10, sub=True)
    hole = lambda P: np.sqrt((P[:, 0] / .86) ** 2 + ((P[:, 1] - 3.75) / 1.55) ** 2 + ((P[:, 2] - .15) / 1.42) ** 2)
    slab_ = lambda P: ns(1.42, 1.52, P[:, 2]) * (1 - ns(2.05, 2.2, P[:, 2])) * (1 - ns(3.62, 3.80, P[:, 1])) * (1 - ns(2.25, 2.45, np.abs(P[:, 0]))); w0 = rubbed(dark='#16162A', pale='#D8CEDA', foot='#2C2C40', H=1.0, foot_to=.4, seed=8, tops=.1)
    def under(P, N, C, G, K_): C, G = w0(P, N, C, G, K_); m = ns(-.42, -.16, np.array([nz(q, .75, 12) for q in P], np.float32) + .4 * (P[:, 2] < 1.35)) * (1 - .92 * slab_(P)); C = cmix(C, '#20264A', m * .90); return cmix(C, '#3A4680', m * ns(.05, .5, pn(P, 3.6, 2)) * .5), G + .25 * m      # shade between the shells
    rk = k.skin(1650, .070, black(under, lambda P: hole(P) / 1.06, Y0 - .02), floor=.03, eye=EYES, lump=.05, lf=2.6); S_ = Skin([fl, rk]); b = Bag(n + 'b')
    # the beds. Shells stand on their points and lean together, big ones at the edges
    HUE = ['#34427E', '#2A3466', '#46549A', '#3A3A70', '#54609E', '#2E3050']
    out_ = lambda p: float(hole(np.array([tuple(p)], np.float32))[0]) > 1.12
    face_ = lambda p: 1.42 < p.z < 2.06 and p.y < 3.74 and abs(p.x) < 2.35
    lip = lambda p, q: p.z > .10 and p.y < 5.0 and abs(p.x) < 3.6 and q.y < .6 and out_(p) and nz(p, .75, 12) > (-.36 if p.z > 1.4 else -.75) and not face_(p)
    far = lambda p, q: 4.9 <= p.y < 8.4 and abs(p.x) < 4.2 and q.y < .5 and p.z > 1.2 and nz(p, .75, 12) > -.36
    def lean(q): return (q * .42 + Vector((R.uniform(-.75, .75), R.uniform(-.55, .15), R.uniform(-.15, .75)))).normalized()
    for p, q in pick(rk, R, 142, lip, .225, 14000): d = lean(q); l = R.uniform(.44, .62); husk(b, p - d * l * .42 + q * .05, d, q + Vector((0, -.4, .5)), l, R.choice(HUE), R, R.uniform(.98, 1.18))
    for p, q in pick(rk, R, 58, far, .36, 12000): d = lean(q); l = R.uniform(.62, .84); husk(b, p - d * l * .42 + q * .06, d, q + Vector((0, -.4, .5)), l, mix(R.choice(HUE), '#6A7CA6', .22), R, 1.2, far=True)
    for x, y, m in ((-2.45, 1.95, 7), (2.55, 1.85, 8), (-2.95, -.6, 6), (2.95, -2.3, 6), (-2.85, -4.6, 5)):
        for i in range(m): a = i * 2.4 + R.uniform(-.3, .3); d = .13 * i ** .62; g = S_.down(x + d * math.cos(a), y + d * math.sin(a))[0]; husk(b, g - Z * .04, pol(.35 + .10 * i ** .5, a, .9), pol(1, a + 1.3 * i, .5), R.uniform(.36, .50), R.choice(HUE), R, 1.1)
    # barnacles where the shells leave room: on the edge of the slab most of all
    for p, q in pick(rk, R, 40, lambda p, q: face_(p) and q.y < -.3 and out_(p), .15, 12000) : b.barnacle(p, q, R.uniform(.07, .14), seg=5, col=R.choice(['#F4EEDF', '#E6DCCB', '#FFF8EA']))
    # broken shell underfoot: flat in the middle, thicker at the sides
    CH = ['#D8D2EA', '#8E9CD6', '#F2EEE6', '#4A5690', '#B6A8CC', '#EADFD6', '#6C78B4']
    flakes(b, old, R, [(R.gauss(0, 1.5), R.uniform(-6.6, 2.3)) for _ in range(85)] + sides(R, 90, 1.6, 3.2, -6.6, 2.2) + [(R.uniform(-1.9, 1.9), R.uniform(1.7, 2.6)) for _ in range(26)], CH, r=(.05, .15))
    stones_(b, S_, R, sides(R, 14, 1.95, 3.1, -6.0, 2.2), ['#8E86A4', '#5E5874', '#B8B0C4', '#46425C', '#A89AA8'], r=(.06, .15))
    for x, y, a, s_, c1, c2 in ((-2.30, 1.05, .6, 1, '#F8F0DE', '#D8C7A2'), (2.10, .75, 2.4, 1.05, '#F3E2C0', '#9A5A34'), (-2.35, -1.9, 2.0, .95, '#F8F0DE', '#C99A5A'), (1.45, 2.12, .3, .85, '#FBF4E6', '#DCCBAA'), (2.35, -4.0, 1.2, 1, '#F3E2C0', '#8A4C30')): shell_spire(b, S_.down(x, y)[0], .56 * s_, .20 * s_, c1, c2, rot=a, S=7, whorls=3)
    for x, y, r_, ro in ((-2.75, .35, .30, .4), (2.75, -.9, .27, 2.6)): g = S_.down(x, y)[0] + Z * .05; mussel(b, g, pol(1, ro), Z, .62, R)
    return A(n, [fl, rk, b.obj()], ao=.08)


@scene('creviceKelp')
def crevice_kelp(n):
    """the lower shore: one great kelp has thrown its roots over a hole and will not let go"""
    R = random.Random(23); old = stage('crevice'); dap = lambda x, y: sm(.10, .40, nz((x, y * .8, 0), 1.35, 3) + .4 * nz((x, y, 0), 2.8, 8))
    rib = lambda x, y: ripples(x, y, .95, 33, bend=.75, lean=-.12) * sm(2.9, 1.8, y)
    def paint(p, q): t = rib(p.x, p.y); c = mix('#5C6240', '#A89E66', .1 + .75 * t + .45 * nz(p, 1.0, 2)); c = mix(c, '#EFE6A0', dap(p.x, p.y) * .50); c = mix(c, '#2C4030', sm(1.6, 3.1, abs(p.x) + .4 * nz(p, .8, 4)) * .7); return gloom(mix(c, '#1E2E22', sm(1.3, 2.7, p.y) * .6), p), .42
    fl = floor_(n + 'f', old, cut(old.xs, -4.5, 4.5, wide=7.6), cut(old.ys, -8.8, 5.0) + [7.5, 13.7], paint, lambda x, y: .12 * rib(x, y) + .03 * nz((x, y, 0), 2.0, 3), k=1.4)
    # behind: a dark bank, only there to hold the roots
    bk = Clay(n + 'k', 3, warp=.09, wf=.9, k=.18); DK = ['#3A4038', '#463E3A', '#2E3A38', '#54363A']
    for x, y, z_, rx, ry, rz in ((-1.7, 4.1, .4, 1.0, .8, 1.3), (1.7, 4.1, .4, 1.0, .8, 1.25), (0, 4.9, 1.3, 1.9, .9, 1.5), (-3.3, 3.9, .3, 1.3, .9, 1.1), (3.4, 3.9, .3, 1.3, .9, 1.0), (-5.4, 4.0, .3, 1.6, 1.2, 1.3), (5.4, 4.0, .3, 1.6, 1.2, 1.3), (-2.6, 5.4, 1.2, 1.7, .9, 1.4), (2.7, 5.4, 1.1, 1.7, .9, 1.4), (0, 6.6, 1.6, 6.5, 1.2, 1.8)): bk.ball((x, y, z_), (rx, ry, rz), R.choice(DK))
    bk.ball((0, 3.75, .15), (.90, 1.55, 1.46), None, 0, k=.10, sub=True)
    bank = bk.skin(900, .085, black(rubbed(dark='#0E1614', pale='#7C8468', foot='#1C2A22', H=1.2, foot_to=.4, seed=4, crust='#8E3A4C', crust_z=(.3, 1.6), crust_k=.7), lambda P: np.sqrt((P[:, 0] / .92) ** 2 + ((P[:, 1] - 3.75) / 1.6) ** 2 + ((P[:, 2] - .15) / 1.5) ** 2), Y0), floor=.02, eye=EYES, lump=.05)
    # the roots: thick at the crown, knees out, toes spread on the sand. None closer to the middle than the old stones were
    rt = Clay(n + 'r', 6, warp=.07, wf=1.1, k=.13); RT = ['#9C7A2C', '#B49038', '#84652A', '#A8873A', '#C4A24A']; cr = Vector((.05, 3.95, 2.18)); rt.ball(cr + Vector((0, .05, .05)), (.78, .52, .50), '#97762C')
    legs = [(-1.20, 2.50, .21), (-1.92, 2.28, .20), (-2.72, 2.42, .19), (-3.55, 2.75, .20), (1.24, 2.48, .20), (1.90, 2.20, .21), (2.66, 2.36, .19), (3.50, 2.70, .20)]
    for i, (fx, fy, r_) in enumerate(legs):
        s_ = 1 if fx > 0 else -1; f = abs(fx); kn = Vector((s_ * max(1.06 + r_, f * .90), fy + .42, .72 + .10 * f + R.uniform(-.08, .08))); sh = Vector((s_ * f * .60, 3.52 - .04 * f, 1.62 + .10 * f)); ft = Vector((fx, fy, .12)); c = RT[i % 5]
        rt.log([cr + Vector((s_ * min(.55, .22 * f), -.10, .06)), sh, kn, ft], [r_ * 1.35, r_ * 1.15, r_, r_ * .88], c)
        for e in (-1, 0, 1): d = pol(1, -math.pi / 2 + e * .75 + .25 * s_); rt.log([ft + Z * .02, ft + d * .20 + Z * .0, ft + d * .42 - Z * .07], [r_ * .80, r_ * .55, r_ * .26], c)
    for a, m_, c_, r_ in (((-.9, 3.62, 1.95), (-1.75, 2.95, 1.35), (-2.35, 2.75, .10), .115), ((.8, 3.62, 1.95), (1.62, 2.95, 1.42), (2.28, 2.70, .10), .115), ((-1.9, 3.35, 1.70), (-1.62, 2.92, .95), (-1.55, 2.66, .08), .10), ((2.3, 3.3, 1.72), (1.72, 2.92, .95), (1.58, 2.62, .08), .10), ((-2.4, 3.3, 1.8), (-3.0, 2.9, 1.1), (-3.15, 2.5, .08), .11), ((2.2, 3.3, 1.8), (3.0, 2.85, 1.1), (3.12, 2.45, .08), .11)): rt.log([a, m_, c_], [r_ * 1.2, r_, r_ * .8], R.choice(RT))
    for (x0, x1, x2, r_) in ((-.32, -.55, -1.05, .27), (.10, .22, .05, .30), (.50, .95, 1.55, .25)): rt.log([cr + Vector((x0, .02, .25)), (x1, 4.05, 3.5), (x2, 4.35, 5.6)], [r_ * 1.15, r_ * .9, r_ * .85], '#7E6E2C')
    def bark(P, N, C, G, K_): g = np.sin(P[:, 0] * 26 + 3.5 * pn(P * np.array([1, 1, .4], np.float32), 1.3, 2) + P[:, 1] * 12); C = C * (1 + .15 * g + .12 * pn(P, .8, 5))[:, None]; C = cmix(C, '#6E3A2A', ns(.15, .6, pn(P, 1.1, 9)) * .35); C = cmix(C, '#F0CE78', ns(.10, .5, K_) * .45 + ns(.4, .9, N[:, 2]) * .22); C = cmix(C, '#2E1E10', ns(-.02, -.4, K_) * .85); return cmix(C, '#5A4020', (1 - ns(.0, .5, P[:, 2])) * .55), .45 + 0 * g
    roots = rt.skin(3500, .055, bark, floor=.03, eye=EYES, lump=.022, lf=3.0); S_ = Skin([fl, bank, roots]); b = Bag(n + 'b')
    # straps falling away to both sides, never over the door
    for i, (x, y, z_, a, l, w_) in enumerate(((-1.05, 4.2, 4.2, 3.6, 3.0, .27), (1.45, 4.2, 4.1, -.45, 3.0, .27), (-.7, 4.0, 3.2, 3.85, 2.6, .24), (1.0, 4.0, 3.1, -.70, 2.5, .24), (-1.0, 4.3, 5.0, 3.2, 3.4, .28), (1.6, 4.3, 5.0, .05, 3.4, .28))):
        P = [Vector((x, y, z_)) + pol(l * t, a + .25 * math.sin(t * 3 + i), .45 * math.sin(min(1, t * 2.4) * 1.6) - 2.4 * max(0, t - .20) ** 1.3 * l * .42) for t in (0, .18, .38, .58, .79, 1)]; c = KELP[i % 3]; frond(b, P, [w_ * k_ for k_ in (.35, .85, 1.05, 1.0, .8, .4)], grad([c[0], c[1], mix(c[1], c[2], .6), c[2]], .6), per=2, ruff=.08, rf=1.9, th=.11, tip=1.6, rib=.5, twist=R.uniform(-.4, .4))
    # red weed at the foot, two urchins, a fan of shells
    for x, y, r_ in ((-1.62, 2.10, .30), (-2.32, 1.80, .36), (1.66, 1.98, .28), (3.0, 1.75, .36), (-3.05, -.9, .32), (2.95, -3.2, .34)): frill(b, S_.down(x, y)[0] + Z * .02, (0, -.45, 1), r_, REDS[R.randrange(2)], R)
    for x, y, a in ((-3.45, .7, -.2), (3.5, .1, 3.3), (-3.4, -3.4, .2)): weedy(b, S_, R, x, y, a, 1.35, ['ox', 'ox', 'brown'], k=5, w=.10, fan=.30, n=5, lite=True, per=1)
    for x, z_, m, l_ in ((-2.6, 2.05, 5, .8), (2.7, 2.05, 5, .8)): skirt(b, on_wall(S_, x, z_) - Y * .05, -Y, X, m, 1.3, l_, ['ox', 'ox', 'brown'], R, w=.085)
    urchin(b, S_.down(-2.42, .62)[0], .34, R); urchin(b, S_.down(2.40, .95)[0], .27, R, '#7A2E4E', '#D06A8C', tipc='#F8CDD6')
    for p, q in cluster(roots, R, 14, lambda p, q: .5 < p.z < 2.6 and q.y < -.2 and abs(p.x) < 3.3, .42, .14, 3): b.barnacle(p, q, R.uniform(.06, .11), seg=5)
    for p, q in pick(roots, R, 4, lambda p, q: .5 < p.z < 1.9 and q.y < -.3 and 1.2 < abs(p.x) < 3.2, .9): sponge(b, S_, p, q, R.uniform(.15, .21), R.choice(['#C94F4A', '#D8763C']), R, holes=2, h=.06)
    for x, y, c1 in ((2.35, -1.4, '#F6D5C6'), (-2.5, -2.3, '#F2E2C4')): shell_fan(b, S_.down(x, y)[0] + Z * .02, .23, c1, '#C9785A', rot=R.uniform(0, 6), S=9)
    stones_(b, S_, R, sides(R, 14, 2.1, 3.0, -5.6, 1.6), ['#6E7A5C', '#A8A07C', '#8E4A54', '#4C5A4A'])
    return A(n, [fl, bank, roots, b.obj()], ao=.09)


@scene('creviceStreet')
def crevice_street(n):
    """what is left of a house in the old street: brick broken off in steps, a doorway with a cracked lintel, a lamp still on its bracket"""
    R = random.Random(24); old = stage('crevice'); F_ = 2.95; edge = lambda x, y: sm(1.7, 3.2, abs(x) + .7 * nz((x, y, 0), .6, 4))
    silt = lambda x, y: -.052 + edge(x, y) * (.10 + .05 * nz((x, y, 0), .9, 6)) - .10 * sm(4.4, 5.2, y); grain_ = lambda x, y: .035 * nz((x, y, 0), 2.6, 3)
    far = lambda x, y: sm(3.9, 5.2, y)
    def paint(p, q): c = mix('#A98A64', '#EBD2A2', .5 + .9 * nz(p, 1.1, 3)); c = mix(c, '#3E6468', far(p.x, p.y) * .85); return gloom(mix(c, '#224A52', sm(6, 11, p.y) * .8), p), .35
    fl = floor_(n + 'f', old, cut(old.xs, -4.5, 4.5, wide=7.6), [-8.8, -7.6, -6.4] + cut(old.ys, -5.4, 3.4) [::3] + [3.4, 4.4, 5.4, 7.4, 13.7], paint, lambda x, y: old(x, y) + silt(x, y) + grain_(x, y), more=silt, k=1.4); b = Bag(n + 'c')
    # setts: each crown sits at the height of the old floor
    COB = ['#7C8698', '#A29A8E', '#5F6980', '#B09A88', '#8A8F92', '#6E6A7C', '#A0826E']; top_ = lambda x, y: old(x, y) + silt(x, y)
    def sett(x, y, w_, d_, ro, c):
        S = 10; P = [Vector((math.copysign(abs(math.cos(a)) ** .74, math.cos(a)) * w_ / 2 * R.uniform(.96, 1.05), math.copysign(abs(math.sin(a)) ** .74, math.sin(a)) * d_ / 2 * R.uniform(.96, 1.05), 0)) for a in [2 * math.pi * (j + .5) / S for j in range(S)]]
        def r_(k, z_): return [Vector((q.x, q.y, old(q.x, q.y) + z_)) for q in [Vector((x + (p.x * math.cos(ro) - p.y * math.sin(ro)) * k, y + (p.x * math.sin(ro) + p.y * math.cos(ro)) * k, 0)) for p in P]]
        e = edge(x, y); hue = lambda p: gloom(mix(mix(c, '#6E8448', .6 * e * sm(-.2, .3, nz(p, .9, 3))), '#D07E92', .7 * sm(.12, .3, nz(p, .8, 8)) * sm(1.2, 2.4, abs(p.x))), p); A0, A1 = r_(1.0, -.072), r_(.78, -.002); m = Vector((x, y, old(x, y) + .022)); b.loft([A0, A1], [[(mix(hue(p), '#14181C', .62), .4) for p in A0], [(hue(p), .42) for p in A1]], None, m, cb=(mix(hue(m), '#F0E6CE', .20), .42))
    y = -7.2; r = 0
    while y < 3.0:
        d_ = .64; x = -4.0 + (.42 if r % 2 else 0) + R.uniform(-.1, .1)
        while x < 4.0: w_ = R.uniform(.66, .94); cx = x + w_ / 2; cy = y + d_ / 2 - .035 * cx * cx; (top_(cx, cy) < old(cx, cy) + .0 and cy < 2.75) and sett(cx, cy + R.uniform(-.03, .03), w_ + .03, d_ + .035, R.uniform(-.05, .05) - .07 * cx, R.choice(COB)); x += w_
        y += d_; r += 1
    setts = b.obj()
    # the core of the wall: mortar in steps, two jambs and a lintel that gave way in the middle
    steps_ = [(-7.4, -1.62, 6.0), (-1.62, -.98, 4.55), (-.98, -.30, 3.60), (-.30, .52, 2.95), (.52, 1.30, 2.62), (1.30, 2.02, 1.98), (2.02, 2.72, 1.36), (2.72, 3.5, .72), (3.5, 7.4, 1.05)]; high = lambda x: next(h_ for a, c, h_ in steps_ if x < c)
    k = Clay(n + 'k', 5, warp=.02, wf=1.0, k=.02)
    for a, c, h_ in steps_: k.slab(((a + c) / 2, F_ + .42, h_ / 2 - .05), (c - a + .06, .56, h_), '#C9BBA4', 0, rnd=.10)
    for s_ in (-1, 1):
        for i, (z0, h_) in enumerate(((-.05, .82), (.78, .72))): k.slab((s_ * (1.13 + .02 * i), F_ + .20, z0 + h_ / 2), (.50, .84, h_ - .03), ('#EADBBC', '#D8C8A8')[(i + (s_ > 0)) % 2], (0, 0, R.uniform(-.04, .04)), rnd=.26)
    k.slab((-.74, F_ + .16, 1.71), (1.58, .86, .50), '#EEE0C2', (.02, .085, .01), rnd=.24); k.slab((.78, F_ + .17, 1.70), (1.52, .86, .50), '#E2D2B2', (.02, -.10, -.02), rnd=.24)
    k.slab((0, 3.4, .60), (1.72, 3.6, 1.72), None, 0, rnd=.12, k=.04, sub=True); k.score((-.35, F_ - .25, 1.9), (-.55, F_ - .25, 1.5), .035, .03); k.thumb((1.1, F_ - .2, .6), .24, .05); k.thumb((-1.1, F_ - .2, 1.7), .24, .05)
    core = k.skin(1500, .055, black(rubbed(dark='#2E2A2C', pale='#FFF4DC', foot='#5E6E46', H=1.4, foot_to=.34, seed=5, crust='#E88CA0', crust_z=(.4, 1.5), crust_k=.45), lambda P: np.maximum(np.abs(P[:, 0]) / .90, P[:, 2] / 1.52), F_ + .02), floor=.0, eye=EYES, lump=.018, lf=2.6, fine=.008)
    # bricks on it, every one laid by hand
    b = Bag(n + 'b'); BR = ['#A8432C', '#BC5638', '#8F3628', '#C96F4C', '#74302C', '#B25A44', '#9C4A3A']; CH, BW = .31, .68
    def tint(c):
        def f(p): q = mix(c, '#4C5A34', (1 - sm(.1, .9, p[2] + .3 * nz(p, 1.4, 4))) * .6); return mix(q, '#EE93A6', .85 * sm(.08, .26, nz(p, .85, 9)) * sm(2.9, 1.6, p[2])), .3
        return f
    for r in range(20):
        z_ = .02 + CH * (r + .5); x = -5.4 + (BW / 2 if r % 2 else 0)
        while x < 5.4:
            wide_ = 2 if abs(x) > 3.5 else 1; w_ = BW * wide_; cx = x + w_ / 2; x += w_
            if z_ + CH * .35 > high(cx) or (abs(cx) < 1.5 and z_ < 1.42) or (abs(cx) < 1.62 and 1.40 < z_ < 1.98) or z_ > 5.9: continue
            laid(b, (cx + R.uniform(-.015, .015), F_ + .20 + R.uniform(-.02, .02), z_), X, Z + X * R.uniform(-.03, .03), -Y + Z * R.uniform(-.05, .05), w_ - .035, CH - .03, R.uniform(.13, .19), tint(R.choice(BR)), R)
    for a, c, h_ in steps_[1:8]:
        m = max(1, round((c - a) / .36))
        for i in range(m):
            if R.random() < .86: laid(b, (a + (i + .5) * (c - a) / m, F_ + .42 + R.uniform(-.03, .03), h_ - .07), Y, -X, Z + X * R.uniform(-.12, .12), .64, (c - a) / m - .03, R.uniform(.12, .24), tint(R.choice(BR)), R)
    for x, y, ro, tx in ((2.35, 2.25, .5, .1), (2.85, 1.75, -.4, .25), (-2.75, 1.45, .9, .1), (2.6, -.9, 1.2, .12), (-2.65, -3.4, .3, .1), (2.05, 2.62, -.2, .3)): S0 = Skin([fl, setts]); g = S0.down(x, y)[0]; cube(b, g + Z * .11, (.60, .32, .27), tint(R.choice(BR)), (tx, .08, ro), jit=.07, bottom=False)
    # roof slates that slid down against the wall, each with a nail hole
    for i, (x, y, z_, ro, tx) in enumerate(((3.02, 2.66, .52, -.10, 1.12), (2.36, 2.62, .58, .12, 1.16), (1.74, 2.60, .46, -.10, 1.08), (2.72, 2.34, .34, .20, .84), (2.05, 2.24, .30, -.26, .74), (2.50, 1.86, .17, .5, .20), (-2.85, .1, .16, .7, .05), (2.72, -3.3, .16, .3, .06))):
        c = ('#3E557A', '#6680A4', '#4A5E86', '#7A8FB0', '#54688E')[i % 5]; M = Euler((tx, .03, ro)).to_matrix(); at_ = lambda u, v, e: Vector((x, y, z_ + (0 if tx > .1 else old(x, y) - .1))) + M @ Vector((u, v, e)); w_, l_ = .33 * R.uniform(.92, 1.08), .50 * R.uniform(.92, 1.08); O = [(-w_, -l_), (-w_ * .1, -l_ * 1.03), (w_ * .72, -l_), (w_, -l_ * .74), (w_ * 1.02, l_ * .1), (w_, l_), (0, l_ * 1.02), (-w_, l_ * .97)]
        cc = lambda k: (mix(c, '#C8D6E8', k), .4); b.loft([[at_(u, v, -.05) for u, v in O], [at_(u, v, .02) for u, v in O], [at_(u * .90, v * .93, .055) for u, v in O]], [(mix(c, '#141A28', .55), .4), cc(.45), cc(.06)], None, at_(0, 0, .05), cb=cc(.0)); b.dome(at_(0, l_ * .78, .05), M @ Z, .045, .008, ('#1A2030', .2), seg=5)
    # the bracket: a plate, an arm, a curl, and a lantern with one cracked pane
    ir = Clay(n + 'i', 6, warp=.012, wf=1.2, k=.05); lx, ly, lz = -2.16, 1.98, 2.66; at = lambda x, y, z: (lx + x, ly + y, lz + z); I1, I2 = '#3E7E78', '#2F5E62'
    ir.slab(at(0, .82, -.10), (.30, .14, .92), I2, 0, rnd=.4); ir.log([at(0, .80, .16), at(0, .35, .26), at(0, -.06, .20)], .07, I1); ir.log([at(0, .80, -.36), at(0, .52, -.32), at(0, .32, -.10), at(0, .36, .10), at(0, .50, .08), at(0, .50, -.04)], .055, I1); ir.log([at(0, 0, .2), at(0, 0, .02)], .045, I2)
    ir.ball(at(0, 0, -.02), (.12, .12, .12), I1); ir.slab(at(0, 0, -.16), (.62, .62, .15), I1, (.03, .05, .3), rnd=.4, tx=.5); ir.slab(at(0, 0, -.80), (.44, .44, .11), I1, (.03, .05, .3), rnd=.4); e1 = Euler((.03, .05, .3)).to_matrix()
    for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1)): u, v = e1 @ Vector((x * .23, y * .23, 0)), e1 @ Vector((x * .17, y * .17, 0)); ir.log([at(u.x, u.y, -.20), at(v.x, v.y, -.78)], .040, I2, k=.03)
    iron = ir.skin(950, .036, rubbed(dark='#142426', pale='#A6D6C4', foot='#3F6467', H=1, foot_to=.1, z0=0, seed=9, pale_k=.6), eye=EYES, lump=.010, lf=4, fine=.006)
    gl = Bag(n + 'g'); gl.loft([[Vector(at(*(e1 @ Vector((x * k_, y * k_, 0))).xy, z_)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z_, k_ in ((-.76, .14), (-.22, .20))], [('#F0B848', .7), ('#FFE79A', .7)])
    S_ = Skin([fl, setts, core, iron]); skirt(b, at(0, .30, .20), -Y, Y, 3, .5, .75, ['olive', 'mustard'], R, w=.07)
    for x, z_, m, wd, l_ in ((-.95, 2.02, 4, .7, .80), (1.28, 2.0, 3, .5, .72), (-3.0, 1.5, 4, 1.0, .9)): skirt(b, on_wall(S_, x, z_) - Y * .12, -Y, X, m, wd, l_, ['bottle', 'green', 'olive'], R, w=.075)
    for x, y, r_ in ((-1.55, 2.42, .27), (-2.5, 2.35, .32), (1.52, 2.30, .22)): frill(b, S_.down(x, y)[0] + Z * .02, (0, -.4, 1), r_, [REDS[1], ['#C4506E', '#EE8CA2', '#FBD2D2']][x < -2], R)
    for x, y, a in ((-3.3, -1.2, .1), (3.35, .4, 3.2)): weedy(b, Skin([fl, setts]), R, x, y, a, 1.0, ['bottle', 'olive'], k=3, w=.09, fan=.36, n=5, lite=True, per=1)
    # a house across the street, only a shape in the water
    h2 = Bag(n + 'h'); hz = lambda p: (mix('#5E8E8C', '#27525C', sm(.2, 2.6, p.z)), .1); P = [Vector(q) for q in ((1.25, 6.5, -.1), (6.4, 6.6, -.1), (6.4, 6.8, 2.1), (3.85, 6.9, 3.7), (1.25, 6.8, 2.1))]; h2.add(P, [(0, 1, 2, 4), (4, 2, 3)], [hz(p) for p in P])
    for x, z_ in ((2.15, 1.45), (3.35, 1.5)): cube(h2, (x, 6.6, z_), (.52, .2, .74), '#0E2A34', bottom=False); plank(h2, (x, 6.46, z_ - .36), (x, 6.46, z_ + .36), .06, .06, '#5E8E8C', up=-Y, segs=1)
    for s_ in (-1, 1): plank(h2, (3.85 + s_ * 2.95, 6.72, 1.85), (3.85, 6.78, 3.80), .30, .16, '#1E444E', up=-Y, segs=1)
    return A(n, [fl, setts, core, iron, gl.obj(), h2.obj(), b.obj()], ao=.07)


# ================================================================ damp sand (sandbrush), seen from 60 degrees: y -6 to 9 is in the picture
def onto(old, new, w): return lambda x, y: (lambda k: k * (new(x, y) - old(x, y)) if k > 0 else 0)(w(x, y))      # real height: the old floor turns into a new one where w is above 0
def purse(b, p, a, l, R):
    """a mermaid's purse: a flat leathery satchel with a stiff rim down each side and a long tendril at every corner"""
    p = Vector(p); d, s_ = pol(1, a), pol(1, a + math.pi / 2); S = 16; O = [(math.copysign(abs(math.cos(q)) ** .30, math.cos(q)) * .5, math.copysign(abs(math.sin(q)) ** .34, math.sin(q)) * (.31 + .05 * math.cos(q) ** 2)) for q in [2 * math.pi * (j + .5) / S for j in range(S)]]; Q = lambda k, z, m: [p + d * l * x * k + s_ * l * y * m + Z * z * l for x, y in O]; ch = lambda c, e: [(mix(c, '#1C100A', e * (j % 2)), .5) for j in range(S)]
    b.loft([Q(1.0, -.02, 1.08), Q(1.0, .05, 1.14), Q(.97, .055, .90), Q(.88, .11, .76), Q(.60, .13, .42)], [('#140C08', .4), ('#6E4A26', .5), ('#2E1C10', .5), ch('#50341C', .4), ch('#6A4826', .4)], None, p + Z * l * .135, cb=('#7E5A30', .5))
    for u, v in ((-1, -1), (1, -1), (-1, 1), (1, 1)): c = p + d * l * .46 * u + s_ * l * .31 * v + Z * l * .03; o = .95 if u > 0 else .50; b.tube([c, c + d * l * o * .35 * u + s_ * l * .05 * v + Z * l * .05, c + d * l * o * .70 * u + s_ * l * .01 * v + Z * l * .02, c + d * l * o * u - s_ * l * .09 * v + Z * l * .02], [l * .075, l * .042, l * .028, l * .012], grad(['#5E3E20', '#4A2E18', '#20120A'], .5), seg=6, per=2)


def lettuce(b, sk, x, y, r, R, cols, seg=26, sq=.72, z=.02):
    """a sheet of sea lettuce stranded flat: a wandering outline, folds that rise toward the edge"""
    f1, f2, f3, ro = [R.uniform(0, 6.28) for _ in range(4)]; w = [(1 + .26 * math.sin(2 * t + f1) + .16 * math.sin(3 * t + f2)) * (1 + .10 * math.sin(6 * t + f3) + R.uniform(-.09, .09)) for t in [2 * math.pi * j / seg for j in range(seg)]]; rings, C = [], []
    for k, h in ((1.0, .0), (1.0, .05), (.82, .055), (.52, .03), (.24, .02)):
        q_, c_ = [], []
        for j in range(seg):
            t = 2 * math.pi * j / seg; u = Vector((math.cos(t) * r * k * w[j], math.sin(t) * r * k * w[j] * sq, 0)); q = Vector((x + u.x * math.cos(ro) - u.y * math.sin(ro), y + u.x * math.sin(ro) + u.y * math.cos(ro), 0)); fo = (math.sin(6 * t + f3 + 2.2 * k) + .5 * math.sin(11 * t + f1)) * .12 * r * k * k; q.z = sk.down(q.x, q.y)[0].z + z + h + (max(-.02, fo) if h else -.03); q_.append(q)
            c_.append((mix(mix(cols[0], cols[1], .20 + .70 * k + min(0, fo / r * 5)), cols[2], max(0, fo / r * 5.0) * k + .30 * (k > .9)) if h else mix(cols[0], '#101C0C', .5), .7))
        rings.append(q_); C.append(c_)
    b.loft(rings, C, None, Vector((x, y, sk.down(x, y)[0].z + z + .02)), cb=(mix(cols[0], cols[1], .3), .7))


def worm(b, p, r, R, col=('#A87C54', '#F2CE9C')):
    """a lugworm's cast, squeezed out in a pile"""
    p = Vector(p); ph = R.uniform(0, 6.28); n = 27; pts = []
    for i in range(n): t = i / (n - 1); pts.append(p + pol(r * (.84 * (1 - t) ** .8 + .10 + .10 * math.sin(i * 1.7)), ph + i * .66 + .3 * math.sin(i * .8), r * (.12 + .85 * t ** 1.2 + .10 * math.sin(i * 1.15))))
    b.tube(pts, [r * .15] + [r * .21] * (n - 4) + [r * .19, r * .15, r * .09], lambda t: (mix(col[0], col[1], .30 + .60 * t + .30 * math.sin(t * 62)), .4), seg=5, per=1, caps=(1, 1))


def scallop(b, p, r, rot, c1, c2, R, S=15, bite=(9, 13), tilt=.05):
    """a big scallop lying on its open side, with a piece broken out of the rim"""
    M = Matrix.Rotation(rot, 3, 'Z') @ Matrix.Rotation(-tilt, 3, 'Y'); p = Vector(p); A0 = 1.18; f = [1 + R.uniform(-.02, .02) if not bite or not bite[0] <= j <= bite[1] else R.uniform(.50, .74) for j in range(S)]; an = [-A0 + 2 * A0 * j / (S - 1) for j in range(S)]
    P = lambda k, h, j: p + M @ Vector((r * k * math.cos(an[j]) * 1.08 - r * .5, r * k * math.sin(an[j]) * 1.04, r * (h + (.045 if j % 2 else -.03) * min(1, k * 1.6))))
    K_ = ((.12, .20), (.38, .33), (.68, .31), (.90, .20), (1.03, .06)); rings = [[P(k * (1 if k < .4 else f[j]), h if f[j] > .8 else h * .9 + .03, j) for j in range(S)] for k, h in K_]; band = (1, .70, .95, .55, .85)
    cols = [[(mix(mix(c1, c2, band[i] * (1 if j % 2 else .18)), '#FFFFFF', .10 if j % 2 else 0) if f[j] > .8 or i < 4 else '#FFF8EC', .35) for j in range(S)] for i in range(5)]; rings.append([Vector((q.x, q.y, p.z - .03)) for q in rings[-1]]); cols.append([(mix(c1, '#6E5A4A', .5), .3)] * S)
    b.loft(rings[::-1], cols[::-1], None, p + M @ Vector((-.52 * r, 0, .10 * r)), cb=(mix(c2, '#6E4A38', .3), .35), closed=False)
    for v in (-1, 1): b.add([p + M @ Vector(q) for q in ((-.50 * r, 0, .17 * r), (-.56 * r, .34 * r * v, .07 * r), (-.24 * r, .30 * r * v, .13 * r))], [(0, 1, 2) if v < 0 else (0, 2, 1)], [(mix(c1, c2, .5), .35)] * 3)


def razor(b, p, a, l, R, cols=('#7E6A58', '#F0E4CC', '#9C7A9A'), broken=False):
    """a razor shell: a long shallow gutter, banded across, one end snapped off or not"""
    p = Vector(p); d, s_ = pol(1, a), pol(1, a + math.pi / 2); n = 8; w = l * .085; rings, C = [], []; an = (0, math.pi * .22, math.pi * .5, math.pi * .78, math.pi)
    for i in range(n): t = i / (n - 1); c = p + d * l * (t - .5) + s_ * l * .16 * (t - t * t) * 2; k = 1 - .25 * (i in (0, n - 1)); rings.append([c + s_ * w * k * math.cos(q) + Z * w * .75 * k * math.sin(q) + (d * R.uniform(-.09, .09) * l if broken and i == n - 1 else Vector()) for q in an]); C.append([(mix(mix(cols[1], cols[0], (.75 if j in (0, 4) else .12) + .45 * (i % 3 == 1)), cols[2], .55 * (i % 3 == 0)), .6) for j in range(5)])
    b.loft(rings, C, rings[0][2] * .4 + (p - d * l * .5) * .6, None if broken else rings[-1][2] * .4 + (p + d * l * .5) * .6, closed=False)


def glints(b, pts, z, R, r=(.10, .24)):
    """slivers of sky on still water"""
    for x, y in pts: l = R.uniform(*r); h_ = l * R.uniform(.10, .18); b.add([Vector((x - l, y, z)), Vector((x, y - h_, z)), Vector((x + l, y + .01, z)), Vector((x, y + h_, z))], [(0, 1, 2), (0, 2, 3)], [('#FFFFFF', .9)] * 4)


@scene('sandbrushRib')
def sandbrush_rib(n):
    """ribs as hard as a washboard, sky lying in every trough, worm casts, and the bright lip of a tide pool above"""
    R = random.Random(31); old = stage('sandbrush'); edge = lambda x, y: y - (4.35 + .13 * (x - .5) ** 2 + .22 * math.sin(x * 1.3 + .5) + .10 * nz((x, y, 0), 1.2, 4)); pool = lambda x, y: sm(-.35, .95, edge(x, y))
    rib = lambda x, y: ripples(x, y, .60, 31, bend=.95, lean=.10) * (1 - .8 * sm(-.6, .1, edge(x, y))); wide_ = lambda x, y: sm(2.2, 3.0, abs(x)) + sm(3.2, 3.9, y) + sm(-3.4, -4.2, y)
    new = lambda x, y: .10 + .10 * rib(x, y) - .52 * pool(x, y); more = onto(old, new, lambda x, y: min(1, wide_(x, y))); g_ = lambda x, y: old(x, y) + more(x, y); lv = lambda x, y: -.075 + .008 * math.sin(x * 1.3 + y * 1.9)
    def paint(p, q):
        t = rib(p.x, p.y); wet = sm(.42, .10, t); c = mix('#BC9270', '#F7DCB0', sm(.12, .95, t) + .30 * nz(p, .7, 2)); c = mix(c, '#8FA6AE', wet * (.44 + .7 * nz(p, .6, 7))); d = lv(p.x, p.y) - p.z; c = mix(c, '#8E6E58', .7 * sm(-.14, -.01, d)); return c, .16 + .62 * wet
    fl = floor_(n + 'f', old, cut(old.xs, -4.6, 4.6, wide=8), [-8.8, -7.4, -6.7] + cut(old.ys, -6.4, -5.0, 4) + cut(old.ys, -5.0, 3.2, 2)[1:] + cut(old.ys, 3.2, 8.2)[1:] + [10.5, 13.7], paint, lambda x, y: .13 * rib(x, y) - .5 * pool(x, y), more=more, k=1.35)
    water = sheet(n + 'w', cut(old.xs, -4.6, 4.6, wide=8), cut(old.ys, 3.7, 6.4) + [6.9, 7.6, 8.6, 10.5, 13.7], lv, g_, ('#CFE0C4', '#7CCFCB', '#2F8FA6'), lambda x, y: .95 * sm(.1, 2.6, edge(x, y)), streak=(.6, 3.2))
    # the far side of the pool: low dark rocks standing in it, one near corner
    RC = ['#5E6474', '#74707A', '#545C6C', '#82787A']; k = Clay(n + 'k', 3, warp=.10, wf=.9, k=.18)
    for x, y, z_, rx, ry, rz in ((2.75, 5.05, .02, .95, .70, .62), (3.5, 4.55, .0, .75, .62, .46), (2.0, 5.75, -.05, .62, .48, .42), (-3.15, 6.75, .0, 1.05, .75, .72), (-1.95, 7.65, -.05, .95, .65, .60), (-.4, 8.15, -.05, 1.0, .65, .55), (1.1, 8.2, .0, 1.05, .7, .68), (2.7, 7.9, .0, 1.1, .8, .8), (4.4, 6.6, .1, 1.1, 1.2, .9), (-4.6, 6.0, .1, 1.1, 1.2, .8), (0, 10.2, .3, 6.5, 1.3, 1.0)): k.ball((x, y, z_), (rx, ry, rz), R.choice(RC), R.uniform(-.3, .3))
    for q in ((2.6, 4.6, .5), (-3.0, 6.3, .6), (1.1, 7.7, .5)): k.thumb(q, .26, .07)
    rk = k.skin(1500, .066, rubbed(dark='#1E2230', pale='#D8CFC4', foot='#2C3A40', H=.9, foot_to=.34, z0=-.1, moss='#7C9A3E', moss_at=.26, seed=5, tops=.3), floor=-.28, eye=EYES, lump=.035); S_ = Skin([fl, rk]); b = Bag(n + 'b')
    for x, y, a, c in ((2.75, 5.35, -1.75, ['olive', 'mustard']), (3.4, 4.9, -2.2, ['green', 'olive']), (-3.1, 7.0, -1.3, ['green', 'bottle'])): weedy(b, S_, R, x, y, a, 1.0, c, k=4, w=.10, fan=.34, n=5, lite=True, per=1)
    for p, q in cluster(rk, R, 12, lambda p, q: q.z > .2 and p.z > .15 and p.y < 8, .4, .14, 3): b.barnacle(p, q, R.uniform(.06, .11), seg=6)
    for i in range(13): x = -3.2 + 6.0 * i / 12; y = next((y for y in [3.6 + .05 * j for j in range(60)] if lv(x, y) - g_(x, y) > .02), 5); glints(b, [(x + R.uniform(-.1, .1), y + R.uniform(.10, .22))], -.052, R, (.09, .22))
    glints(b, [(R.uniform(-2.6, 1.6), R.uniform(5.2, 7.2)) for _ in range(16)], -.052, R, (.08, .30))
    for x, y, s_ in ((-2.45, 2.35, 1.0), (2.45, 1.55, 1.05), (-2.75, -.7, .85), (2.6, -2.2, .95), (-2.35, -3.9, 1.0), (2.85, 3.05, .8), (-1.45, 3.65, .72), (2.3, -5.2, .9)): g = S_.down(x, y)[0]; worm(b, g - Z * .02, .32 * s_, R); b.dome(g + pol(.62 * s_, R.uniform(3.6, 5.8)), Z, .085, .004, ('#5E4634', .3), seg=6)
    shell_fan(b, S_.down(-2.6, .75)[0] + Z * .02, .25, '#F9D3C4', '#D9786E', rot=1.0, S=9); shell_fan(b, S_.down(2.75, -.5)[0] + Z * .02, .22, '#F7EBD2', '#C98A5A', rot=2.6, S=9)
    return A(n, [fl, water, rk, b.obj()], ao=.06)


@scene('sandbrushWeed')
def sandbrush_weed(n):
    """the tide has just gone: dark sand with a shine on it, wrack thrown everywhere, green sheets, a mermaid's purse"""
    R = random.Random(32); old = stage('sandbrush'); by = lambda x: 4.75 - .20 * x + .35 * math.sin(x * .9 + 1); heap = lambda x, y: math.exp(-((y - by(x) - .3) / .75) ** 2)
    rill = lambda x, y: sm(.16, .02, abs(nz((x * .9 + .35 * y, y * .28, 0), .8, 5))) * sm(.9, 2.0, math.hypot(x, y - .4)); slick = lambda x, y: sm(-.05, .30, nz((x * .8, y * .9, 0), .42, 9)); wide_ = lambda x, y: sm(2.2, 3.0, abs(x)) + sm(3.2, 3.9, y) + sm(-3.4, -4.2, y)
    new = lambda x, y: .10 + .06 * nz((x, y, 0), .7, 3) - .05 * rill(x, y) + .16 * heap(x, y) - .40 * sm(5.9, 7.6, y + .35 * nz((x, y, 0), .7, 21) + .10 * nz((x, y, 0), 2.2, 22)); more = onto(old, new, lambda x, y: min(1, wide_(x, y))); g_ = lambda x, y: old(x, y) + more(x, y); lv = lambda x, y: -.05
    def paint(p, q): v = .5 + .8 * nz(p, .7, 2) + .25 * nz(p, 2.4, 6); w = slick(p.x, p.y); c = mix('#6A4E40', '#A07C5E', v); c = mix(c, '#8494A0', w * .42); c = mix(c, '#4A3A38', rill(p.x, p.y) * .65); m = sm(2.5, .9, math.hypot(p.x, (p.y - .4) * 1.05) + .5 * nz(p, 1.0, 13)); c = mix(c, '#C39A70', m * .60); return c, (.30 + .22 * w + .10 * rill(p.x, p.y)) * (1 - .5 * m)
    fl = floor_(n + 'f', old, cut(old.xs, -4.6, 4.6, wide=8), cut(old.ys, -8.8, 3.2) + cut(old.ys, 3.2, 8.2)[1:] + [9.2, 13.7], paint, lambda x, y: .05 * nz((x, y, 0), 1.1, 3) - .10 * rill(x, y) + .02 * nz((x, y, 0), 3.4, 8), more=more, k=1.5)
    water = sheet(n + 'w', cut(old.xs, -4.6, 4.6), [5.7 + .16 * i for i in range(12)] + [7.9, 8.6, 9.6, 13.7], lv, g_, ('#C2B8A0', '#8DB9BC', '#4A8C9C'), lambda x, y: sm(6.4, 9.0, y))
    core = Clay(n + 'c', 3, warp=.14, wf=1.6, k=.26)
    for i in range(15): x = -4.6 + .66 * i; core.ball((x, by(x) + .3 + R.uniform(-.12, .12), .22), (.62, .52 * R.uniform(.85, 1.25), .30 * R.uniform(.8, 1.3)), ('#4E3A1E', '#4C4A28', '#5A2A2A', '#3E4A2A')[i % 4], R.uniform(-.4, .4))
    roll = core.skin(520, .075, rubbed(dark='#1E1810', pale='#8E7A3E', foot='#2A2018', H=.4, foot_to=.2, seed=2), floor=.03, eye=EYES, lump=.05, lf=4); S_ = Skin([fl, roll]); b = Bag(n + 'b')
    for i in range(30):
        x = -3.6 + 7.2 * (i + .5) / 30 + R.uniform(-.12, .12); y = by(x) + .3 + R.gauss(0, .28); a = R.choice((0, math.pi)) + R.gauss(0, .65); c = WEED[('brown', 'olive', 'mustard', 'olive', 'brown', 'bottle')[i % 6]]; l = R.uniform(.75, 1.35); w = R.uniform(.09, .145); P = [Vector((x, y, 0)) + pol(l * t, a + .5 * t * (-1) ** i) for t in (-.5, -.2, .1, .5)]
        frond(b, [Vector((q.x, q.y, S_.down(q.x, q.y)[0].z + .04 + .05 * (i % 3) * (0 < j < 3))) for j, q in enumerate(P)], [w * .6, w, w * 1.1, w * .7], grad([c[0], c[1], mix(c[1], c[2], .6)], .6), per=1, lite=True)
    # bladderwrack lying where it fell, always pointing down the beach
    for x, y, a, l, kd in ((-2.70, 3.75, -1.3, 1.2, 'mustard'), (-.75, 3.95, -1.75, 1.05, 'olive'), (1.05, 3.85, -1.3, 1.15, 'brown'), (2.75, 3.7, -1.85, 1.2, 'olive'), (-3.05, .55, -.75, 1.05, 'brown'), (3.0, -.6, -2.5, 1.2, 'mustard'), (-2.75, -4.3, -.7, 1.15, 'olive')): fucus(b, S_.down(x, y)[0] + Z * .03, a, l, kd, R, S_, w=.085, lite=True)
    LG = [['#2C6426', '#5C9E34', '#B4DE66'], ['#28562A', '#4C8C3A', '#9CCC5C']]
    for i, (x, y, r_) in enumerate(((-1.85, 3.62, .46), (2.55, 2.50, .52), (-2.60, -.95, .60), (2.65, .75, .44), (2.40, -3.55, .66), (-2.25, -5.4, .46), (.45, 4.05, .50), (-3.1, 4.4, .55))): lettuce(b, S_, x, y, r_, R, LG[i % 2])
    purse(b, S_.down(-2.58, 1.58)[0] + Z * .03, 1.12, .80, R)
    for x, y in ((2.25, -1.75), (-2.45, -2.6)): shell_spire(b, S_.down(x, y)[0], .36, .13, '#6E6258', '#3E3A40', rot=R.uniform(0, 6), S=6, whorls=2)
    stones_(b, S_, R, sides(R, 10, 2.3, 3.0, -5.6, 3), ['#5E5450', '#8A7C74', '#46424A', '#B09A84'])
    return A(n, [fl, water, roll, b.obj()], ao=.06)


@scene('sandbrushShell')
def sandbrush_shell(n):
    """a bank of crushed shell, almost white: big broken scallops, razor shells, and clear shallow water behind the ridge"""
    R = random.Random(33); old = stage('sandbrush'); ridge = lambda x: 4.95 + .25 * math.sin(x * .8 + 2) + .10 * x; wide_ = lambda x, y: sm(2.2, 3.0, abs(x)) + sm(3.2, 3.9, y) + sm(-3.4, -4.2, y)
    drift_ = lambda x, y: ripples(x, y, 1.5, 37, bend=.8, lean=.14); bank = lambda x, y: .52 * sm(-1.6, .1, y - ridge(x)) * sm(1.8, .1, y - ridge(x))
    new = lambda x, y: .11 + .06 * drift_(x, y) + bank(x, y) - .55 * sm(.6, 2.6, y - ridge(x)); more = onto(old, new, lambda x, y: min(1, wide_(x, y))); g_ = lambda x, y: old(x, y) + more(x, y); lv = lambda x, y: -.03 + .008 * math.sin(x * 1.5 + y * 2)
    def paint(p, q): v = .5 + .7 * nz(p, 2.8, 2) + .5 * nz(p, 6.5, 6); t = drift_(p.x, p.y); c = mix('#B7A898', '#F6EEDC', .12 + .42 * t + .55 * v); c = mix(c, '#D9AC9C', .30 * sm(.10, .4, nz(p, .7, 11))); c = mix(c, '#8F8E9A', .45 * sm(.10, .4, nz(p, .8, 15)) * (1 - .6 * t)); m = sm(2.2, .8, math.hypot(p.x, (p.y - .4) * 1.05) + .5 * nz(p, 1.0, 13)); return mix(c, '#E9CDA4', m * .45), .16
    fl = floor_(n + 'f', old, cut(old.xs, -4.6, 4.6, wide=8), cut(old.ys, -8.8, 3.2) + cut(old.ys, 3.2, 8.2)[2::2] + [9.2, 13.7], paint, lambda x, y: .10 * drift_(x, y) + bank(x, y) + .028 * nz((x, y, 0), 3.6, 3) + .02 * nz((x, y, 0), 8, 5), more=more, k=1.6)
    water = sheet(n + 'w', cut(old.xs, -4.6, 4.6)[::2], [5.2, 5.6, 6.0, 6.4, 6.9, 7.5, 8.4, 9.4, 13.7], lv, g_, ('#EFF2DC', '#A5E3DA', '#4FB4C0'), lambda x, y: .9 * sm(.8, 4.2, y - ridge(x))); S_ = Skin(fl); b = Bag(n + 'b')
    CH = ['#FFFFFF', '#F6D8CC', '#E59A90', '#C9B8C6', '#F3E2BC', '#9E98A4', '#D9A878', '#FFF4E0']; live = lambda x, y: S_.down(x, y)[0].z
    flakes(b, live, R, [(R.gauss(0, 1.35), R.uniform(-5.8, 3.4)) for _ in range(210)], CH, r=(.04, .11)); flakes(b, live, R, sides(R, 300, 1.6, 3.2, -6, 3.8) + [(R.uniform(-3.4, 3.4), ridge(0) + R.uniform(-1.5, .5)) for _ in range(230)], CH, r=(.06, .18), up=.03)
    P1, P2, P3 = ('#FBE3CC', '#C9493A'), ('#FFF2DC', '#C46E32'), ('#F6D2DA', '#8E3A62')
    for x, y, r_, a, c, bt in ((-2.72, 2.55, .78, .9, P1, (9, 13)), (2.78, .95, .84, 2.3, P2, (2, 5)), (-2.78, -2.15, .74, -.5, P3, (10, 14)), (2.45, -3.85, .80, 3.6, P1, (4, 7)), (1.55, 4.15, .78, -1.9, P3, (1, 4)), (-.75, 4.45, .62, -1.2, P2, None), (3.0, 3.3, .60, 2.9, P1, None), (-2.75, -5.2, .66, .3, P2, (3, 6))): scallop(b, S_.down(x, y)[0] + Z * .02, r_, a, *c, R, bite=bt)
    for x, y, a, l, br in ((-2.55, .30, 1.25, 1.65, 0), (2.60, -1.45, 1.85, 1.75, 1), (-2.05, 3.85, .25, 1.6, 0), (2.70, 2.40, .75, 1.20, 1), (-2.30, -3.85, 2.2, 1.45, 1), (.55, 3.75, -.12, 1.35, 0)): razor(b, S_.down(x, y)[0] + Z * .02, a, l, R, broken=br)
    for i in range(20): x = -3.3 + 6.6 * (i + .5) / 20 + R.uniform(-.15, .15); y = ridge(x) + R.uniform(-1.1, .15); shell_fan(b, S_.down(x, y)[0] + Z * .02, R.uniform(.20, .34), *(P1, P2, P3, ('#F4ECDC', '#A9A0A6'))[i % 4], rot=R.uniform(0, 6), S=8, tilt=.12)
    for x, y, a in ((-1.55, 3.55, .5), (2.75, -.35, 2.0), (-2.85, 1.45, 5.0)): shell_spire(b, S_.down(x, y)[0], .46, .15, '#FFF4E2', '#D08A5E', rot=a, S=7, whorls=4)
    glints(b, [(R.uniform(-2.8, 2.8), R.uniform(6.1, 7.8)) for _ in range(16)], -.005, R)
    return A(n, [fl, water, b.obj()], ao=.06)


# ================================================================ sand to dig in (sandflat)
@scene('sandflatRib')
def sandflat_rib(n):
    """gold sand in long straight ribs, and across the top what is left of a fish trap: stakes, woven withies, a pool scoured at their feet"""
    R = random.Random(41); old = stage('sandflat'); fy = lambda x: 4.42 + .14 * x + .22 * math.sin(x * .7 + 1); wide_ = lambda x, y: sm(2.3, 3.1, abs(x)) + sm(3.15, 3.8, y) + sm(-3.5, -4.3, y)
    rib = lambda x, y: ripples(x + .10 * y, y, .70, 47, bend=.20, lean=.30); pit = lambda x, y: sm(.75, .05, abs(y - fy(x) + .25 + .16 * nz((x, y, 0), 1.0, 3)) / (.62 + .22 * math.sin(x * 1.7 + 1))); sea = lambda x, y: sm(8.6, 10.2, y + .3 * nz((x, y, 0), .6, 6))
    new = lambda x, y: .12 + .135 * rib(x, y) * (1 - pit(x, y)) - .34 * pit(x, y) + .16 * sm(5.4, 7.0, y) - .55 * sea(x, y); more = onto(old, new, lambda x, y: min(1, wide_(x, y))); g_ = lambda x, y: old(x, y) + more(x, y); lv = lambda x, y: -.04
    def paint(p, q): t = rib(p.x, p.y) * (1 - .8 * pit(p.x, p.y)); u = .5 + .9 * nz(p, .5, 1); c = mix('#C08A4A', '#FBDDA0', sm(.12, .95, t) * .95 + .3 * (u - .5)); c = mix(c, '#875A3C', (1 - sm(.02, .40, t)) * .62); c = mix(c, '#7A5636', pit(p.x, p.y) * .75); return mix(c, '#F6DDA6', .5 * sm(5.6, 7.2, p.y)), .14 + .3 * pit(p.x, p.y)
    fl = floor_(n + 'f', old, cut(old.xs, -4.6, 4.6, wide=8), [-8.8, -7.4, -6.6, -6.0, -5.7] + cut(old.ys, -5.4, 6.2)[::1] + [6.8, 7.6, 8.5, 9.2, 10.2, 13.7], paint, lambda x, y: .15 * rib(x, y) * (1 - pit(x, y)) - .3 * pit(x, y), more=more, k=1.4)
    water = sheet(n + 'w', cut(old.xs, -4.6, 4.6), [3.2 + .15 * i for i in range(18)] + [7, 8.4, 9.0, 9.6, 10.6, 13.7], lv, g_, ('#D9C48E', '#8CCBC0', '#3E98A4'), lambda x, y: .75 * pit(x, y) + 1.0 * sea(x, y))
    # the stakes: driven in long ago, every one its own lean, silver on top, green and barnacled at the foot
    k = Clay(n + 'k', 3, warp=.03, wf=1.6, k=.05); ST = []
    for i in range(11): x = -4.3 + .86 * i + R.uniform(-.12, .12); y = fy(x) + R.uniform(-.06, .06); h_ = (1.7, 1.25, 1.95, 1.5, .65, 1.8, 1.6, .9, 2.0, 1.4, 1.7)[i]; ln = Vector((R.uniform(-.20, .20), R.uniform(-.12, .16), 0)); r_ = R.uniform(.145, .19); ST.append((x, y, h_, ln, r_)); k.log([(x, y, -.4), (x + ln.x * .5, y + ln.y * .5, h_ * .5), (x + ln.x, y + ln.y, h_)], [r_ * 1.08, r_, r_ * .84], R.choice(['#9A8268', '#8A7258', '#A89078']))
    def wood(P, N, C, G, K_): g = np.sin(P[:, 0] * 34 + 2.5 * pn(P * np.array([1, 1, .3], np.float32), 1.8, 2) + P[:, 1] * 21); C = C * (1 + .14 * g)[:, None]; C = cmix(C, '#E4D4BC', ns(.35, .95, N[:, 2]) * .6 + ns(.6, 1.3, P[:, 2]) * .3); C = cmix(C, '#5E7A34', (1 - ns(.10, .55, P[:, 2] + .15 * pn(P, 2, 4))) * .75); return cmix(C, '#2E2016', ns(-.02, -.4, K_) * .7), .15 + .35 * (1 - ns(.1, .5, P[:, 2]))
    posts = k.skin(1700, .045, wood, floor=-.22, eye=EYES, lump=.018, lf=3); S_ = Skin([fl, posts]); b = Bag(n + 'b')
    for r in range(4):       # withies woven in and out, torn away on the right
        z_ = .18 + .20 * r; m = (11, 9, 7, 4)[r]; P = []
        for i in range(m): x, y, h_, ln, r_ = ST[i]; f = z_ / h_; q = Vector((x + ln.x * f, y + ln.y * f, z_ + R.uniform(-.03, .03))); P.append(q + Vector((0, (r_ + .02) * (1 if (i + r) % 2 else -1), 0)))
        if m < 11: P.append(P[-1] + Vector((.42, -.32, -.10 - .10 * r)))
        c = ('#7A5A38', '#96724A', '#6A4C32', '#A98458')[r]; b.tube(P, [.055] * (len(P) - 1) + [.028], lambda t, c=c: (mix(c, '#D8BC90', .5 + .5 * math.sin(t * 60)), .15), seg=5, per=3)
    for x_, i, l_ in ((0, 2, .7), (0, 5, .8), (0, 8, .75)): x, y, h_, ln, r_ = ST[i]; skirt(b, (x + ln.x * .5, y + ln.y * .5 - r_, h_ * .52), -Y, X, 4, .30, l_ * .75, ['olive', 'mustard', 'bottle'], R, w=.065)
    for i, (x, y, h_, ln, r_) in enumerate(ST[1:9]):
        for _ in range(3): a = R.uniform(-2.6, -.5); f = R.uniform(.25, .5); b.barnacle(Vector((x, y, 0)) + ln * f + pol(r_ * 1.0, a, h_ * f), pol(1, a, .2), R.uniform(.05, .08), seg=5)
    for x, y, s_ in ((-2.70, -1.9, 1.0), (2.80, -3.4, .95), (-2.45, 2.95, .8), (2.75, .6, .85), (-2.85, -5.0, 1.0)): worm(b, S_.down(x, y)[0] - Z * .02, .31 * s_, R, col=('#A0682E', '#F6CC80'))
    for x, y in ((-2.35, -.35), (2.45, 2.5), (2.35, -1.75), (-2.5, -3.6)): h_ = S_.down(x, y)[0]; b.dome(h_ + pol(.0, 0, .004), Z, .10, .004, ('#5A3A20', .3), seg=7, sq=(1, .45))          # the keyholes razor clams leave
    star_ = S_.down(2.65, 2.15)[0] + Z * .05
    for i in range(5): a = .4 + i * 1.2566; b.tube([star_ + Z * .05, star_ + pol(.24, a, .05), star_ + pol(.46, a + .12, .0)], [.115, .095, .035], grad(['#E0682E', '#EE8A44', '#F6B070'], .35), seg=6, per=2, flat=.7)
    razor(b, S_.down(-2.55, 1.05)[0] + Z * .02, 1.1, 1.25, R); shell_fan(b, S_.down(2.55, -4.9)[0] + Z * .02, .27, '#F9D3C4', '#D9786E', rot=2.2, S=9); shell_fan(b, S_.down(-2.9, 2.1)[0] + Z * .02, .24, '#F7EBD2', '#C98A5A', rot=.4, S=9)
    return A(n, [fl, water, posts, b.obj()], ao=.06)


def eelgrass(b, sk, R, x, y, a, l, m, cols, w=.045, spread=.34):
    """a tuft of ribbons combed flat by the ebb"""
    for i in range(m):
        q = pol(R.uniform(0, spread), R.uniform(0, 6.28)); a2 = a + R.gauss(0, .20); L_ = l * R.uniform(.6, 1.15); bow = R.uniform(-.35, .35); c = R.choice(cols); P = []
        for t in (0, .25, .55, .8, 1):
            d = pol(L_ * t, a2 + bow * t); u, v = x + q.x + d.x, y + q.y + d.y
            if -3.5 < v < 3.2 and abs(u) < 2.35: u = math.copysign(2.35, x)          # no blade lies over the ground you dig
            g = sk.down(u, v)[0].z; P.append(Vector((u, v, g + .03 + .03 * (i % 4) + .16 * math.sin(math.pi * min(1, t * 1.5 + .12)) * (t < .7))))
        b.tube(P, [w * .9, w * 1.1, w, w * .8, w * .35], grad([mix(c, '#1C2A14', .45), c, mix(c, '#E8F0A0', .30)], .6), strap=True, flat=.35, per=1)


@scene('sandflatMud')
def sandflat_mud(n):
    """grey-brown mud that holds the light: soft humps, a creek winding down through it, breathing holes, eelgrass lying along the edges"""
    R = random.Random(42); old = stage('sandflat'); wide_ = lambda x, y: sm(2.3, 3.1, abs(x)) + sm(3.15, 3.8, y) + sm(-3.5, -4.3, y)
    way = [Vector((x, y, 0)) for x, y in ((4.6, 10.6), (2.6, 9.0), (1.0, 8.1), (.9, 7.1), (2.0, 6.35), (1.9, 5.55), (.5, 5.15), (-.7, 5.3), (-1.7, 4.95), (-2.1, 4.25), (-3.2, 3.95), (-5.0, 4.3))]; line = [Vector(shore.K._cr(*[way[max(0, min(len(way) - 1, i + j))] for j in (-1, 0, 1, 2)], t / 7)) for i in range(len(way) - 1) for t in range(7)]
    side_ = [Vector((x, y, 0)) for x, y in ((1.9, 5.5), (2.5, 4.9), (3.1, 4.65), (4.4, 4.5))]
    def bed_(x, y):
        if y < 3.2: return 0
        q = Vector((x, y, 0)); a = min((q - v).length for v in line); c = min((q - u.lerp(v, k / 4)).length for u, v in zip(side_, side_[1:]) for k in range(5)); w_ = .40 + .05 * (y - 4) + .10 * nz(q, 1.1, 3); return max(sm(w_ * 1.45, w_ * .35, a), .85 * sm(.34, .08, c))
    hump = lambda x, y: sm(-.35, .45, nz((x, y * 1.15, 0), .85, 5) + .35 * nz((x, y, 0), 2.0, 6)); film = lambda x, y: sm(-.02, .30, nz((x * .75, y * 1.2, 0), .62, 9) + .3 * (1 - hump(x, y)) - .10)
    new = lambda x, y: .10 + .16 * hump(x, y) - .46 * bed_(x, y) + .10 * sm(5, 8, y); more = onto(old, new, lambda x, y: min(1, wide_(x, y))); g_ = lambda x, y: old(x, y) + more(x, y); lv = lambda x, y: -.06
    def paint(p, q): h_ = hump(p.x, p.y); f = film(p.x, p.y); v = .5 + .8 * nz(p, 1.3, 2); c = mix('#6A5E54', '#AC9C88', .15 + .6 * h_ + .35 * (v - .5)); c = mix(c, '#AEBAC4', f * .55); c = mix(c, '#4E4642', bed_(p.x, p.y) * .6); m = sm(2.4, .9, math.hypot(p.x, (p.y - .4) * .9) + .5 * nz(p, 1.0, 13)); return mix(c, '#A89074', m * .28), .34 + .26 * f
    fl = floor_(n + 'f', old, cut(old.xs, -4.6, 4.6, 2, wide=8), [-8.8, -7.6, -6.7, -6.0] + cut(old.ys, -5.4, 3.3)[::2] + [3.45 + .19 * i for i in range(28)] + [9.2, 10.5, 13.7], paint, lambda x, y: .16 * hump(x, y) - .40 * bed_(x, y) + .012 * nz((x, y, 0), 4.5, 7), more=more, k=1.3)
    water = sheet(n + 'w', cut(old.xs, -4.6, 4.6, 2), [3.3 + .19 * i for i in range(29)] + [9.2, 10.5, 13.7], lv, g_, ('#C8CCC2', '#A9D2DA', '#6FA9BC'), lambda x, y: .9 * bed_(x, y), foam=.02); S_ = Skin(fl); b = Bag(n + 'b')
    EG = ['#6E9A3C', '#8CB64E', '#557F34', '#A4C860', '#789048']
    for x, y, a, l, m in ((-3.05, 3.1, -1.30, 2.5, 17), (-2.75, 1.1, -1.42, 2.1, 9), (-3.15, -1.2, -1.35, 2.5, 14), (-3.0, -4.0, -1.3, 2.2, 12), (3.05, 2.6, -1.80, 2.5, 17), (3.15, -.4, -1.75, 2.3, 13), (3.05, -3.2, -1.80, 2.4, 13), (-1.0, 6.9, -1.25, 1.5, 11), (-2.7, 6.3, -1.35, 1.7, 11), (3.2, 6.9, -1.7, 1.7, 11), (-2.4, 8.6, -1.4, 1.7, 9), (.0, 4.7, -1.5, .9, 7)): eelgrass(b, S_, R, x, y, a, l, m, EG, w=.040, spread=.36)
    # who lives below: holes with a rim, a few casts, a cockle that did not close
    for x, y in [(R.choice((-1, 1)) * R.uniform(1.5, 2.6), R.uniform(-5.4, 3.0)) for _ in range(15)] + [(R.uniform(-2.2, 2.2), R.uniform(3.3, 3.9)) for _ in range(5)]: h_ = S_.down(x, y); q = R.uniform(.05, .09); b.dome(h_[0], h_[1], q * 1.9, .022, ('#8C7E70', .5), seg=7, top=('#A08F7E', .5)); b.dome(h_[0] + h_[1] * .021, h_[1], q, .006, ('#1E1A1A', .4), seg=6, sink=.004)
    for x, y, s_ in ((2.62, .45, .9), (-2.60, -1.85, 1.0), (2.58, -3.05, .85), (-2.1, 3.42, .75)): worm(b, S_.down(x, y)[0] - Z * .02, .29 * s_, R, col=('#4E4642', '#A2968A'))
    for x, y, a, c in ((-2.55, .9, .7, ('#F4EAD8', '#A89078')), (2.60, -.75, 2.6, ('#EFE0C8', '#8E7864')), (-2.4, -4.7, 1.4, ('#F4EAD8', '#B08A60')), (1.35, 3.7, 2.0, ('#E9DCC8', '#8A7A70'))): shell_fan(b, S_.down(x, y)[0] + Z * .02, .27, *c, rot=a, S=9, dome=.55)
    for x, y in ((2.42, 2.35), (-2.55, 1.75), (2.7, -5.3)): shell_spire(b, S_.down(x, y)[0], .30, .11, '#4A4240', '#2E2A2C', rot=R.uniform(0, 6), S=6, whorls=2)
    glints(b, [(q.x + R.uniform(-.12, .12), q.y + R.uniform(-.08, .08)) for q in line[8:66:3]], -.045, R, (.08, .20))
    return A(n, [fl, water, b.obj()], ao=.06)


# ================================================================ runs to net in (channel): the water goes from side to side, so everything soft is combed along x
def bend(x): return .35 * math.sin(x * .55 + .4)
def flow_(x, y, wl=.58, s_=5): return crest(((y - bend(x) + .22 * nz((x * .35, y, 0), 1.0, s_) + .06 * x) / wl) % 1.0, .6) * (.55 + .8 * abs(nz((x * .3, y, 0), .8, s_ + 4)))
def off_run(x, y): return sm(2.05, 2.9, abs(y - bend(x) * .6))
def combed(b, sk, R, x, y, a, l, m, cols, w=.075, spread=.4, lift=.06, stop=1.95):
    """long green hair lying down in the current. A strand that would reach into the run is cut short at |y| = stop"""
    for i in range(m):
        q = pol(R.uniform(0, spread), R.uniform(0, 6.28)); a2 = a + R.gauss(0, .16); L_ = l * R.uniform(.65, 1.2); ph = R.uniform(0, 6.28); c = R.choice(cols); P = []
        for t in (0, .2, .42, .64, .84, 1):
            d = pol(L_ * t, a2 + .16 * math.sin(t * 2.6 + ph)); v = Vector((x + q.x + d.x, y + q.y + d.y, 0))
            if abs(v.y) < stop: v.y = math.copysign(stop, y)
            P.append(Vector((v.x, v.y, sk.down(v.x, v.y)[0].z + lift + .035 * (i % 4))))
        b.tube(P, [w * .8, w * 1.15, w * 1.05, w * .95, w * .8, w * .45], grad([mix(c, '#143010', .38), c, mix(c, '#F4FFA8', .22), mix(c, '#F4FFA8', .45)], .6), strap=True, flat=.45, per=1)


@scene('channelWeed')
def channel_weed(n):
    """clean pale sand between two banks so thick with green weed that no stone shows, all of it leaning the way the water went"""
    R = random.Random(51); old = stage('channel'); new = lambda x, y: .16 + .10 * nz((x, y, 0), .6, 3) + .10 * sm(5, 7, y); more = onto(old, new, off_run); far = lambda x, y: sm(5.0, 6.0, y + .4 * nz((x, y, 0), .7, 8)); rp = lambda x, y: ripples(x, y, .85, 53, bend=.6) * far(x, y)
    def paint(p, q): f = flow_(p.x, p.y); o = off_run(p.x, p.y); c = mix('#B7B08E', '#FFF4D2', .12 + .75 * f + .3 * nz((p.x * .35, p.y, 0), .9, 4)); c = mix(c, '#7C9A84', (1 - sm(0, .4, f)) * .45); c = mix(c, '#2E5426', o * .85); return mix(c, mix('#C2B07E', '#F2E2B0', .2 + .8 * rp(p.x, p.y)), far(p.x, p.y)), .45
    fl = floor_(n + 'f', old, cut(old.xs, -4.8, 4.8, wide=8), [-8.8, -5.5] + cut(old.ys, -3.2, 2.8) + [3.6, 4.6, 5.4] + [5.9 + .42 * i for i in range(9)] + [10.5, 13.7], paint, lambda x, y: .13 * flow_(x, y) * (1 - off_run(x, y)) + .14 * rp(x, y), more=more, k=1.3)
    RC = ['#4C7436', '#3E6638', '#5E8240', '#46683E']; k = Clay(n + 'k', 2, warp=.09, wf=.9, k=.20)
    def bank(y, z0, rx, ry, rz, st):
        x = -6.6 + R.uniform(0, .6)
        while x < 6.8: s_ = R.uniform(.8, 1.2); k.ball((x, y + bend(x) * .8 + R.uniform(-.12, .12), z0), (rx * s_, ry * R.uniform(.9, 1.1), rz * R.uniform(.8, 1.2)), R.choice(RC), R.uniform(-.2, .2)); x += st * s_
    bank(3.05, .02, .95, .68, .52, 1.35); bank(4.25, .10, 1.15, .85, .86, 1.75); bank(-2.95, .02, .95, .66, .44, 1.35); bank(-4.25, .06, 1.2, .95, .66, 1.8); bank(-6.1, .10, 1.4, 1.3, .80, 2.1)
    for x, y, rx, rz in ((-2.3, 7.4, 1.25, .75), (-.9, 7.9, .8, .5), (2.6, 8.4, 1.5, .95), (.9, 10.3, 1.4, .8), (-4.6, 9.4, 1.6, 1.0), (4.9, 6.9, 1.2, .8), (-2.6, 11.4, 1.6, 1.0)): k.ball((x, y, .1), (rx, rx * .72, rz), ('#7F8A86', '#8E8E84', '#74827E')[int(abs(x) * 3) % 3], R.uniform(-.3, .3))
    base = rubbed(dark='#12301A', pale='#B9D26A', foot='#173A26', H=.8, foot_to=.5, moss='#74A63A', moss_at=.06, seed=6, pale_k=.5)
    def hair(P, N, C, G, K_): C, G = base(P, N, C, G, K_); g = np.sin(P[:, 1] * 9.5 + 3.4 * pn(P * np.array([.35, 1, 1], np.float32), .9, 3)); C = cmix(C, '#1E4A2A', ns(.0, .9, g) * .55); C = cmix(C, '#B4D858', ns(.2, 1, -g) * .30); dry = ns(6.0, 6.4, P[:, 1]) * (1 - ns(.50, .72, P[:, 2] + .22 * pn(P, 1.6, 4))); C = cmix(C, '#A39C8E', dry * .95); return cmix(C, '#4A5A54', dry * (1 - ns(.08, .32, P[:, 2])) * .7), G * 0 + .5
    rk = k.skin(2300, .072, hair, floor=.04, eye=EYES, lump=.045, lf=2.2); S_ = Skin([fl, rk]); b = Bag(n + 'b'); GR = ['#6CA634', '#8CBE46', '#4C8A3C', '#A8D05A', '#5C9A4C', '#3F7A46']
    for i in range(9): x = -4.0 + .92 * i + R.uniform(-.2, .2); combed(b, S_, R, x, 2.80 + bend(x) * .8 + R.uniform(-.15, .25), .08 + R.uniform(-.25, .05), 1.6, 5, GR, stop=2.05, w=.085); combed(b, S_, R, x + .4, 3.85 + bend(x) * .8, -.10, 1.8, 5, GR, w=.10)
    for i in range(8): x = -4.0 + 1.0 * i + R.uniform(-.2, .2); combed(b, S_, R, x, -2.60 + bend(x) * .8, .05, 1.5, 4, GR, stop=2.0); combed(b, S_, R, x - .3, -3.7 + R.uniform(-.2, .2), .10, 1.9, 4, GR, w=.10)
    for i in range(8): x = -4.2 + 1.0 * i + R.uniform(-.2, .2); combed(b, S_, R, x, -4.9 + R.uniform(-.2, .2), .0, 2.0, 4, GR, w=.12, spread=.5); combed(b, S_, R, x + .3, -6.1 + R.uniform(-.2, .2), .08, 2.0, 3, GR, w=.13, spread=.5)
    for x, y in ((-2.7, 7.2), (2.2, 8.0), (-1.1, 7.8)): combed(b, S_, R, x, y, -.3, 1.2, 4, GR, w=.10)
    LG = [['#2E6A2C', '#66A63C', '#C4E672'], ['#285E34', '#549648', '#A8D46C']]
    for x, y, r_ in ((-2.25, 2.70, .30), (1.55, 2.85, .34), (-.45, 3.45, .34), (2.75, -2.55, .32), (-1.15, -2.65, .30), (-2.7, -3.9, .36), (1.3, -3.7, .36)): frill(b, S_.down(x, y + bend(x) * .8)[0] - Z * .02, (.08, -.22, 1), r_, LG[R.randrange(2)], R, seg=14, g=.65)
    # flat periwinkles, bright as sweets
    for x, y in ((-1.5, 2.75), (-1.25, 3.0), (.55, 2.7), (2.4, 3.05), (2.62, 3.3), (-2.9, 3.6), (.2, 4.2), (-.2, -2.75), (.15, -3.0), (1.95, -2.75), (-2.2, -3.1), (2.5, -4.4), (-1.0, -4.6), (.75, -5.3)):
        c = R.choice(['#F6C63A', '#F2A02E', '#FBE27A', '#E8702E']); h_ = S_.down(x, y + bend(x) * .8); r_ = R.uniform(.10, .145); bead(b, h_[0] + h_[1] * .06, h_[1], r_, (c, .65), top=(mix(c, '#FFF6D0', .35), .7), h=.95, seg=8); bead(b, h_[0] + h_[1] * (.06 + r_ * .5) + pol(r_ * .75, R.uniform(0, 6.28)), h_[1], r_ * .45, (mix(c, '#7A3E1A', .25), .6), h=.9, seg=6)
    for x, s_ in ((-2.9, 1), (-.9, 1), (.35, 1), (2.2, 1), (3.1, 1), (-2.0, -1), (-.3, -1), (1.3, -1), (3.0, -1)): h_ = S_.down(x, s_ * 2.02 + bend(x) * .8); bead(b, h_[0], h_[1], R.uniform(.09, .17), (R.choice(['#EDE6D2', '#A9B0AE', '#C9B49A', '#D98C7A']), .5), h=.6, seg=7, sq=R.uniform(.65, 1))
    return A(n, [fl, rk, b.obj()], ao=.08)


@scene('channelKelp')
def channel_kelp(n):
    """a deep run: red rock on both sides, kelp standing on the far bank with its straps streaming, dark water in the middle"""
    R = random.Random(52); old = stage('channel'); new = lambda x, y: .10 + .10 * nz((x, y, 0), .6, 3) + .25 * sm(6, 12, y); more = onto(old, new, off_run); mid_ = lambda x, y: sm(2.1, .5, abs(y - bend(x) * .8) + .5 * nz((x * .5, y, 0), .9, 7))
    def paint(p, q): f = flow_(p.x, p.y, .80, 15); c = mix('#5E7A74', '#B7C6A4', .05 + .8 * f + .3 * nz((p.x * .35, p.y, 0), .9, 4)); c = mix(c, '#1F4A56', mid_(p.x, p.y) * (.66 - .30 * f)); c = mix(c, '#3A2A2C', off_run(p.x, p.y) * .85); return mix(c, '#16343A', sm(5, 8, p.y) * .85), .55
    fl = floor_(n + 'f', old, cut(old.xs, -4.8, 4.8, wide=8), [-8.8, -5.5] + cut(old.ys, -3.2, 2.8) + [3.8, 5.4, 7.4, 10, 13.7], paint, lambda x, y: .12 * flow_(x, y, .80, 15) * (1 - off_run(x, y)), more=more, k=1.3)
    RC = ['#93392C', '#A84A34', '#742A2A', '#84402E', '#B0603E']; k = Clay(n + 'k', 2, warp=.07, wf=.9, k=.07)
    def shelf(y, z0, hh, dp, w0, w1, s_):
        x = -7.4 + R.uniform(0, .6)
        while x < 7.4:
            w_ = R.uniform(w0, w1); cx = x + w_ / 2; H = hh * R.uniform(.75, 1.2); yy = y + s_ * dp / 2 + bend(cx) * .8 + R.uniform(-.14, .14); ro = R.uniform(-.22, .22)
            for i in range(2): k.slab((cx + R.uniform(-.12, .12), yy + s_ * .16 * i, z0 + H * (.28 + .45 * i)), (w_ * (1.02 - .12 * i), dp * (1 - .10 * i), H * .56), R.choice(RC), (s_ * R.uniform(-.02, .14), R.uniform(-.13, .13), ro + R.uniform(-.16, .16)), rnd=.40, tx=R.uniform(.0, .35))
            if R.random() < .45: k.ball((cx + w_ * R.choice((-.42, .42)), yy - .3 * s_, z0 + H * .2), (R.uniform(.3, .5), R.uniform(.28, .42), H * .5), R.choice(RC), ro)
            x += w_ + .06
    shelf(2.42, -.10, .82, 1.25, 1.2, 2.3, 1); shelf(3.55, .0, 1.35, 1.5, 1.4, 2.6, 1); shelf(5.0, .1, 1.9, 1.9, 1.7, 3.0, 1); shelf(-2.40, -.10, .58, 1.3, 1.2, 2.4, -1); shelf(-3.70, -.05, .84, 1.7, 1.5, 2.8, -1); shelf(-5.35, -.05, 1.0, 2.4, 1.8, 3.2, -1)
    for q in ((-1.6, 2.5, .5), (.9, 2.6, .6), (2.7, 3.6, 1.2), (-2.6, 3.7, 1.2), (-.6, -3.2, .5), (1.8, -4.4, .7), (-2.0, -4.6, .7), (.3, 5.1, 1.9)): k.thumb(q, R.uniform(.28, .42), .08)
    for a_, b_ in (((-.9, 2.4, .5), (.1, 2.45, .42)), ((1.4, 3.6, 1.0), (2.4, 3.6, .92)), ((-2.6, -3.0, .5), (-1.7, -3.0, .55)), ((.6, -4.6, .8), (1.6, -4.5, .8))): k.score(a_, b_, .05, .04)
    red = rubbed(dark='#200C12', pale='#E8A47C', foot='#33242C', H=1.0, foot_to=.36, crust='#C4566E', crust_z=(.35, 1.2), crust_k=.24, seed=9, pale_k=.45)
    def deep(P, N, C, G, K_): C, G = red(P, N, C, G, K_); return cmix(C, '#173238', ns(4.2, 7.0, P[:, 1]) * .78), G
    rk = k.skin(2800, .068, deep, floor=.05, eye=EYES, lump=.032, lf=1.9); S_ = Skin([fl, rk]); b = Bag(n + 'b')
    for i, (x, y, h_, a, l, wd, fc) in enumerate(((-2.35, 4.7, 2.3, .5, 2.6, .25, -.30), (.35, 5.0, 2.6, .3, 2.7, .26, -.15), (2.45, 4.6, 2.1, .3, 2.4, .25, -.45))): stem(b, S_.down(x, y)[0], a, h_, R, KELP[i], S_, l=l, w=wd, blades=5, face=fc, r=.17)
    for i, (x, y, h_, a) in enumerate(((-3.7, 6.8, 2.8, .2), (-1.1, 7.2, 3.1, .3), (1.6, 7.4, 3.0, .1), (3.8, 6.9, 2.8, .4))): stem(b, S_.down(x, y)[0], a, h_, R, [mix(c, '#1E3A38', .35) for c in KELP[(i + 1) % 3]], S_, l=2.9, w=.28, blades=3, lite=True, root=False, face=-.35)
    # straps thrown over the near bank, and red weed in the cracks
    for x, y, a, c in ((-3.7, -3.3, .12, KELP[0]), (-.9, -4.9, .02, KELP[1]), (.9, -3.15, .08, KELP[2])):
        for q in range(3):
            P = [Vector((x, y - .16 * q, 0)) + pol(2.4 * t * (1 - .12 * q), a + (q - 1) * .16 + .18 * math.sin(t * 4 + q)) for t in (0, .2, .42, .64, .84, 1)]; P = [Vector((v.x, min(v.y, -2.1), S_.down(v.x, v.y)[0].z + .07 + .05 * q)) for v in P]; frond(b, P, [.24 * k_ for k_ in (.35, .85, 1.05, 1, .8, .4)], grad([c[0], c[1], c[1], mix(c[1], c[2], .7)], .6), per=1, lite=True, ruff=.05, rf=2.2, th=.12, tip=1.4, rib=.5)
    for x, y, a in ((-1.9, 2.75, .1), (1.2, 2.85, .0), (3.0, 3.0, -.1), (-2.3, -2.75, .1), (2.6, -2.7, .0)): weedy(b, S_, R, x, y + bend(x) * .8, a, 1.0, ['ox', 'ox', 'brown'], k=4, w=.085, fan=.24, n=5, lite=True, per=1, curl=.3)
    for x, y, r_, c in ((-.55, 2.55, .30, REDS[1]), (2.05, 2.6, .28, REDS[0]), (-2.95, 2.75, .30, REDS[0]), (.45, -2.6, .28, REDS[1]), (-1.6, -4.2, .34, REDS[0])): frill(b, S_.down(x, y + bend(x) * .8)[0] + Z * .01, (.08, -.25, 1), r_, c, R, seg=14)
    urchin(b, S_.down(2.75, -3.55)[0], .27, R, k=36); urchin(b, S_.down(-.75, 3.30)[0], .26, R, '#7A2E4E', '#D06A8C', k=34, tipc='#F8CDD6')
    for p, q in pick(rk, R, 6, lambda p, q: q.z > .4 and .3 < p.z < 1.2 and abs(p.x) < 3.4 and -5.5 < p.y < 4, 1.2): sponge(b, S_, p, q, R.uniform(.18, .28), R.choice(['#F0A23A', '#F2C458', '#EE8A34']), R, holes=2, h=.07)
    for p, q in cluster(rk, R, 12, lambda p, q: q.z > .4 and p.z > .4 and abs(p.x) < 3.4 and -5 < p.y < 4, .4, .14, 3): b.barnacle(p, q, R.uniform(.06, .11), seg=6)
    for i in range(20): x = R.uniform(-3.4, 3.4); y = (1 if i % 2 else -1) * R.uniform(1.95, 2.2) + bend(x) * .8; h_ = S_.down(x, y); bead(b, h_[0], h_[1], R.uniform(.09, .20), (R.choice(['#F0E6D2', '#D8CDBC', '#B98A7A', '#8E9A9A', '#E9B9A6']), .5), h=.6, seg=7, sq=R.uniform(.65, 1))
    return A(n, [fl, rk, b.obj()], ao=.08)


if __name__ == '__main__': shore.REG = REG; build('sets2', 'xsets2')
