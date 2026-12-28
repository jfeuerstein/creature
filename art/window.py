"""The old window in the lighthouse: twenty-four empty panes, one loose one, and two things for a doorway under the sea.  Pack `window`.

  tools/blender.sh art/window.py                 everything -> public/models/window.glb
  tools/blender.sh art/window.py homeLamp seaMat just those -> public/models/xwindow.glb (scratch, delete after)

Numbers in LAYOUT are game units, everything else Blender metres (a tenth). The frame is not warped: the panes stay where the
table says, and all the unevenness is in the stone and the lead round them. The lead is melted into one skin by seasons.fuse, so
the crossings are really soldered. Panes carry UVs the way three's PlaneGeometry does: (0, 0) bottom left, (1, 1) top right.
"""
import clay
KIT = clay._color, clay._ao
import seasons as S
import works2
from works2 import *
works2._color0, works2._ao0 = KIT           # both files dress the kit up; one coat is enough

ONLY = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
tone, mixt, ns = S.tone, S.mix, S.ns
UPZ = V((0, 0, 1))

# ---------------------------------------------------------------- LAYOUT, in game units
PITCH, OPEN, LAP = .95, .85, .015          # column and row spacing, the hole, how far a pane tucks under the lead on each side
COLS, ROW0 = [-1.425, -.475, .475, 1.425], .86
SPRING, A_, RISE, POW = 5.135, 1.89, 1.21, 2.06      # where the arch begins, half its width, its height, how full its shoulders are
SILL, PY = .34, .10                        # top of the sill, the plane of the glass
LEAN = .13                                 # the two outer leads of the arch lean in at the top


def head(x): return SPRING + RISE * max(0, 1 - (abs(x) / A_) ** POW) ** (1 / POW)
def bar(k, z): return (-.95, 0, .95)[k] * (1 - LEAN * max(0, z - SPRING))          # where an upright lead stands at height z


def path():
    """the inner edge of the stone, from the left foot over the top to the right foot, with the length so far"""
    side = [V((-A_, SILL - .02))] + [V((-A_, SILL + (SPRING - SILL) * i / 20)) for i in range(1, 20)]
    P = side + [V((-A_ * math.copysign(abs(math.cos(t)) ** (2 / POW), math.cos(t)), SPRING + RISE * math.sin(t) ** (2 / POW))) for t in [math.pi * i / 80 for i in range(81)]] + [V((A_, p.y)) for p in side[::-1]]; L = [0]
    for a, c in zip(P, P[1:]): L.append(L[-1] + (c - a).length)
    return P, L


PATH, LEN = path(); FULL = LEN[-1]
def edge_at(s):
    s = max(0, min(FULL - 1e-6, s)); i = next(k for k in range(len(LEN) - 1) if LEN[k + 1] > s); a, c = PATH[max(0, i - 1)], PATH[min(len(PATH) - 1, i + 2)]; d = (c - a).normalized(); return PATH[i].lerp(PATH[i + 1], (s - LEN[i]) / (LEN[i + 1] - LEN[i])), V((-d.y, d.x))
def rim(s, r, y=0.0): p, n = edge_at(s); return V((p.x + n.x * r, y, p.y + n.y * r)) * .1
def gu(*p): return V(p) * .1
def outward(b, i, N):
    """turn a whole piece the right way out: face i should look along N"""
    f = b.f[i]
    if (b.v[f[1]] - b.v[f[0]]).cross(b.v[f[2]] - b.v[f[0]]).dot(V(N)) < 0: b.f = [q[::-1] for q in b.f]


# ---------------------------------------------------------------- glass
def pane(name, pts, mat, puff=.034, y=PY, ks=(1, .62, .30)):
    """one flat pane from its outline (game units, seen from the front), a little pillowed. Front face only; UVs over its own box"""
    x0, x1, z0, z1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts); cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts); n = len(pts)
    P = [(cx + (p[0] - cx) * k, y - puff * (1 - k * k), cz + (p[1] - cz) * k) for k in ks for p in pts] + [(cx, y - puff, cz)]; m = (len(ks) - 1) * n
    F = [(a + i, a + (i + 1) % n, a + n + (i + 1) % n, a + n + i) for a in range(0, m, n) for i in range(n)] + [(m + i, m + (i + 1) % n, len(P) - 1) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata([V(p) * .1 for p in P], [], F); me.update()
    if me.polygons[0].normal.y > 0: me.flip_normals()
    uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: p = P[l.vertex_index]; uv.data[l.index].uv = ((p[0] - x0) / (x1 - x0), 1 - (p[2] - z0) / (z1 - z0))       # the exporter turns v over, so this lands the right way up in three
    for f in me.polygons: f.use_smooth = True
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o['keep'] = 1; return o, ((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0)


def outlines():
    """p1 to p24: bottom left first, then right, then up; the last four are the arch"""
    h = OPEN / 2 + LAP; out = [[(x + a * h, ROW0 + PITCH * k + c * h) for a, c in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))] for k in range(5) for x in COLS]
    g = .05 - LAP; z0 = SPRING + g; top = lambda x: head(x) - .036; m = 8
    for i in range(4):
        L, R_ = i > 0, i < 3; xl = (lambda z: bar(i - 1, z) + g) if L else (lambda z: -A_ + .036); xr = (lambda z: bar(i, z) - g) if R_ else (lambda z: A_ - .036)
        def meet(f):
            z = z0 + .8
            for _ in range(20): z = top(f(z))
            return z
        zl, zr = meet(xl) if L else z0, meet(xr) if R_ else z0; P = [(xl(z0) + (xr(z0) - xl(z0)) * t, z0) for t in (0, .5)]
        if R_: P += [(xr(z0 + (zr - z0) * t), z0 + (zr - z0) * t) for t in (0, .5)]
        else: P.append((xr(z0), z0))
        a, c = xr(zr), xl(zl)
        for j in range(m + (not L)):
            t = j / m; x = c + (a - c) * math.cos(t * math.pi / 2) if not R_ else a + (c - a) * math.sin(t * math.pi / 2) if not L else a + (c - a) * t; P.append((x, max(z0, top(x))))
        if L: P += [(xl(z0 + (zl - z0) * t), z0 + (zl - z0) * t) for t in (1, .5)]
        out.append(P)
    return out


# ---------------------------------------------------------------- the frame
def lead():
    """hand rolled, never quite straight, with a blob of solder wherever two lengths meet"""
    r = random.Random(7); T = []; X = []; y0 = PY - .012; wb = lambda k: r.uniform(-k, k)
    def came(pts, q=.062): n = len(pts) - 1; T.append(S.tube([gu(x + wb(.011) * (0 < i < n), y0 + wb(.010), z + wb(.011) * (0 < i < n)) for i, (x, z) in enumerate(pts)], [q * .1 * r.uniform(.86, 1.16) for _ in pts]))
    zs = [SILL + .045] + [ROW0 + PITCH * (k + .5) for k in range(5)]; n = 19
    for i, z in enumerate(zs): came([(-A_ + 2 * A_ * i_ / n, z) for i_ in range(n + 1)], .064 if i else .056)
    for k in range(3): top = head(bar(k, SPRING + 1.1)); came([(bar(k, z), z) for z in [zs[0] + (top - zs[0]) * i / 27 for i in range(28)]])
    m = 62; T.append(S.tube([rim(FULL * i / m, .004 + wb(.007), y0 * .1) for i in range(m + 1)], [.0054 * r.uniform(.88, 1.14) for _ in range(m + 1)]))
    for z in zs: X += [(bar(k, z), z, .112 if z > .6 else .086) for k in range(3)] + [(s * (A_ - .030), z, .086) for s in (-1, 1)]
    for k in range(3): x = bar(k, SPRING + 1.1); X.append((x, head(x) - .03, .092))
    for x, z, q in X: q *= .1 * r.uniform(.86, 1.18); T.append(S.ball(gu(x + wb(.012), PY - .040, z + wb(.012)), (q, q * .66, q * r.uniform(.86, 1.1)), rot=(0, wb(.5), 0)))
    DK, MID, LT, TIN = tone('#363D49'), tone('#606A77'), tone('#939DA6'), tone('#C9CDCC'); XX = [V((x, z)) * .1 for x, z, _ in X]
    def col(p, n):
        d = min((V((p.x, p.z)) - q).length for q in XX); k = .5 + .5 * noise.noise(p * 55) + .3 * noise.noise(p * 140); c = mixt(mixt(DK, MID, ns(-.2, .75, -n.y)), LT, ns(.35, 1.1, k) * ns(.2, .9, -n.y) * .55); return mixt(c, TIN, ns(.0118, .0082, d) * ns(-.1, .7, -n.y) * .85)
    f_ = PY * .1 - .0050; flat = lambda p, n: V((p.x, max(p.y, f_) + min(0, p.y - f_) * .50, p.z))          # thumbed flat along the front
    return S.fuse(T, 4300, col, voxel=.00135, smooth=2, gloss=.42, ground=False, push=flat, lump=.0007, freq=95, dents=70, dent=.0009, dr=.0060, seed=5)


STONE = ('#CDC0AC', '#AFABA6', '#C2B4A2', '#9FA0A3', '#D9CBB0', '#B7A8A0')
def aged(p, k=1.0, z=.075):
    """the tint of old stone: uneven, damp at the foot, orange lichen where the weather gets to it"""
    q = k + .13 * noise.noise(p * 38) + .12 * noise.noise(p * 11); t = tuple(c * q * (1 - .24 * ns(z, z * .4, p.z)) for c in (1, .99, .97)); a = noise.noise(p * 24 + V((3, 1, 7))) + .45 * noise.noise(p * 75); return mixt(mixt(t, (1.22, .86, .34), ns(.34, .52, a) * .75), (.80, .92, .66), ns(.36, .55, noise.noise(p * 19 + V((9, 4, 2)))) * .6)


def ashlar(i, s0, s1, w, y0, y1, r, wt=1.0, r0=0.0, col=None):
    """one stone of the surround: a pressed block bent along the inner edge from length s0 to s1"""
    g = .012; L = s1 - s0 - 2 * g; o = block(f'st{i}', (0, 0, 0), (L * .1, (y1 - y0) * .1, w * .1), C(col or STONE[(i * 5 + i // 3) % 6], .05), round_=.42, cuts=9, lump=.0011, freq=42, dents=6, dent=.0019, dr=.012, seed=i); j0, j1 = r.uniform(-.010, .010), r.uniform(-.010, .010)
    def F(p): q = rim(s0 + g + p.x * 10 + L / 2, r0 + p.z * 10 + j0); q.y = p.y + ((y0 + y1) / 2 + j1) * .1; return q
    dk = r.uniform(-.05, .05); return tinted(shaped(o, F), lambda p: aged(p, 1 + dk), wt)


TABLE = []


def lightWindow():
    """old stone, older lead. Somebody has started: the putty is open and there is a candle to see by"""
    r = random.Random(3); b = Bag('lw'); big = [lead()]; J = SPRING - SILL + .02; Y0, Y1 = -.09, .26; key = .56; half = (FULL - 2 * J - key) / 2
    # jambs and arch, stone by stone; the two sides break in different places
    i = 0
    for side, cuts in enumerate(([0, .98, 1.86, 2.98, 3.80], [0, .80, 1.90, 2.72, 3.88])):
        marks = cuts + [J] + [J + half * t for t in (.27, .53, .77, 1)]
        for a, c in zip(marks, marks[1:]): s0, s1 = (a, c) if side == 0 else (FULL - c, FULL - a); big.append(ashlar(i, s0, s1, (.245, .215, .250, .225)[(i + side) % 4], Y0 + (.012, -.010, .004)[i % 3], Y1, r, .62)); i += 1
    big.append(ashlar(40, FULL / 2 - key / 2 + .02, FULL / 2 + key / 2 - .02, .335, Y0 - .055, Y1, r, .9, r0=-.012, col='#D6CAB4'))
    m = 46; o = Bag('mortar'); o.add([rim(FULL * k / m, *q) for k in range(m + 1) for q in ((.030, (Y1 - .03) * .1), (.030, (Y0 + .055) * .1), (.175, (Y0 + .055) * .1), (.175, (Y1 - .03) * .1))], [(4 * k + e, 4 * k + 4 + e, 4 * k + 4 + (e + 1) % 4, 4 * k + (e + 1) % 4) for k in range(m) for e in range(4)], C('#6E645C'), (.8, .78, .76)); outward(o, 1, (0, -1, 0))
    # the sill: one long stone, worn in the middle where people have leaned
    q = block('sill', (0, -.0035, 0), (.440, .0590, .0350), C('#C4B8A4', .06), round_=.55, cuts=22, lump=.0016, freq=26, dents=7, dent=.0009, dr=.020, seed=9)
    def worn(p): k = max(0, 1 - (p.x / .15) ** 2) ** 2 * ns(.016, -.030, p.y); return V((p.x, p.y + .0016 * math.sin(p.x * 31) * (p.y < 0), p.z - .0024 * k * ns(.004, .034, p.z)))
    big.append(tinted(shaped(q, worn), lambda p: aged(p, 1, .012), 1.0))
    # a shell pressed into the keystone
    scallop(b, gu(0, Y0 - .062, SPRING + RISE + .158), .0094, (0, -1, .05), (0, 0, 1), '#E9B08E', n=6, gloss=.25, cup=.34)
    # a candle stub in its own puddle
    c = V((-.1890, -.0195, SILL * .1)); wax = [S.tube([c - UPZ * .002, c + UPZ * .014, c + V((.0004, 0, .0290))], [.0116, .0114, .0112]), S.ball(c + UPZ * .0005, (.0195, .0140, .0034)), S.ball(c + V((.007, -.0095, 0)), (.0100, .0075, .0036)), S.ball(c + V((.0060, -.0040, .0315)), (.0062, .0062, .0030)), S.ball(c + V((-.0050, .0010, .0320)), (.0060, .0070, .0042))]
    for a, L in ((-2.15, .019), (-.95, .011)): d = V((math.cos(a), math.sin(a), 0)); wax.append(S.tube([c + d * .0092 + UPZ * .0320, c + d * .0122 + UPZ * (.0300 - L * .5), c + d * .0124 + UPZ * (.0300 - L)], [.0024, .0025, .0035]))
    wax.append(S.tube([c + V((.008, -.0125, .0010)), c + V((.0085, -.0165, -.0020)), c + V((.0080, -.0172, -.0125))], [.0042, .0038, .0046])); T0, T1, T2 = tone('#D9BE8C'), tone('#F6EACB'), tone('#E0A862')
    big.append(S.fuse(wax, 420, lambda p, n: mixt(mixt(T0, T1, ns(-.5, .5, n.z - n.y * .7)), T2, ns(.0065, .0030, V((p.x - c.x, p.y - c.y)).length) * ns(.024, .028, p.z - c.z)), voxel=.0010, smooth=2, gloss=.35, ground=False, lump=.0004, dents=0)); stick(b, [c + UPZ * .032, c + V((.0006, 0, .0400)), c + V((.0036, -.0004, .0440))], [.0018, .0017, .0014], C(INK), n=4)
    # the putty, and the knife left in it
    j = V((.1835, -.0185, SILL * .1)); tl = C('#4F958E', .55); turn(b, [(.0110, 0), (.0142, .0016), (.0150, .0085)], tl, j, n=14, tints=[(.75, .75, .75), (.95, .95, .95), (1, 1, 1)]); turn(b, [(.0150, .0085), (.0150, .0135)], C('#F1E6CF', .5), j, n=14); turn(b, [(.0150, .0135), (.0140, .0200), (.0128, .0222), (.0146, .0240), (.0142, .0262), (.0122, .0262), (.0118, .0235)], tl, j, n=14, tints=[(1, 1, 1), (.95, .95, .95), (.8, .8, .8), (1.15, 1.15, 1.15), (1.2, 1.2, 1.2), (.9, .9, .9), (.7, .7, .7)])
    turn(b, [(.0120, .0245), (.0104, .0290), (.0062, .0322), (0, .0330)], C('#EFE3CC', .1), j, n=10, r=r, jit=.10, tints=[(.88, .86, .82), (1, 1, 1), (1.05, 1.05, 1.03), (1.05, 1.05, 1.03)])
    d = V((.36, -.10, 1)).normalized(); p = j + V((.002, -.001, .0285)); slab(b, p - d * .003 + V((0, -.0006, 0)), [(-.0042, 0), (.0042, 0), (.0034, .0150), (-.0034, .0150)], .0016, C('#B9C0C2', .6), X=(1, 0, -.36), Y=d, back=True); stick(b, [p + d * .0110, p + d * .0180, p + d * .0275], [.0030, .0042, .0036], C(RUST, .3), n=7)
    blob(b, j + V((-.0205, -.0040, .0028)), (.0052, .0046, .0036), C('#EFE3CC', .1), r=r, tint=(.92, .9, .87), top=(1.06, 1.06, 1.04))
    parts = {'body': (None, big + [o, b])}; TABLE.clear()
    for k, pts in enumerate(outlines()): g, box = pane(f'p{k + 1}', pts, glass('#FFFFFF')); parts[f'p{k + 1}'] = (gu(box[0], PY, box[1]), [g]); TABLE.append(box)
    return make('lightWindow', parts, 11800, ao=.05)


# ---------------------------------------------------------------- the small things
def paneBlank():
    """a loose one, one corner gone. Sea glass is never the same thickness twice"""
    b = Bag('pb'); h = .0425; r = random.Random(4)
    P = [(-h + .005, .0006), (-.012, -.0004), (.014, .0002), (h - .004, .0008), (h, .005), (h + .0010, .030), (h - .0004, .0545), (.0340, .0585), (.0262, .0640), (.0230, .0725), (.0235, .0838), (.002, .0852), (-.022, .0842), (-h + .005, .0850), (-h - .0004, .080), (-h + .0008, .055), (-h - .0010, .028), (-h, .005)]; n = len(P); cx, cz = -.003, .040; chip = range(6, 11)
    def ring_(k, y, c=0.0): return [V((cx + (x - cx) * k * (1 - c * (i in chip)), y, cz + (z - cz) * k * (1 - c * (i in chip)))) for i, (x, z) in enumerate(P)]
    lo, hi, fr, mid = tone('#5FAE9E'), tone('#C9F1E4'), tone('#E6FAF2'), tone('#86CDBB'); rows = [(.88, .0046, .05, lo), (.975, .0032, .03, lo), (1.0, 0, 0, hi), (.972, -.0034, .07, hi), (.86, -.0046, .13, mid), (.45, -.0054, .10, tone('#7CC6B4'))]; m = (len(rows) - 1) * n
    vs = [q for k, y, c, _ in rows for q in ring_(k, y, c)] + [V((cx, -.0056, cz)), V((cx, .0050, cz))]; tt = [S.jog(r, fr if i in chip and 0 < j < 4 else mixt(t, hi, ns(.02, .08, P[i][1]) * .35), .04) for j, (_, _, _, t) in enumerate(rows) for i in range(n)] + [mid, lo]
    b.add(vs, [(a + i, a + (i + 1) % n, a + n + (i + 1) % n, a + n + i) for a in range(0, m, n) for i in range(n)] + [(m + i, m + (i + 1) % n, len(vs) - 2) for i in range(n)] + [((i + 1) % n, i, len(vs) - 1) for i in range(n)], S.P_(.75), tt); outward(b, m, (0, -1, 0))
    stick(b, [(-.0315, -.0052, .0480), (-.0305, -.0056, .0640), (-.0230, -.0056, .0735), (-.0120, -.0052, .0760)], [.0010, .0024, .0024, .0010], C('#F1FFFA', .8), n=5, per=2, flat=.4, ups=(0, 1, 0)); blob(b, (-.0318, -.0050, .0400), (.0021, .0010, .0026), C('#F1FFFA', .8), sub=1)       # the light on it
    for x, z, q in ((.016, .020, .0030), (.0235, .0275, .0019), (.012, .0300, .0015)): blob(b, (x, -.0048, z), (q, q * .5, q), C('#C4F0E3', .8), sub=1)
    return make('paneBlank', [b], 500, warp=bent(wob=.0012, seed=5))


def homeLamp():
    """a jam jar with a limpet for a hat, on a nail that went in wrong"""
    r = random.Random(21); b, g, f = Bag('hl'), Bag('hlg'), Bag('hlf'); n = 14; GL = C('#9CC9BC', .7)
    turn(b, [(0, .0010), (.0100, 0), (.0128, .0012), (.0136, .0042), (.0124, .0050), (0, .0050)], GL, n=n, tints=[(.6, .6, .6), (.7, .7, .7), (.85, .85, .85), (1.1, 1.1, 1.1), (.9, .9, .9), (.7, .7, .7)])
    turn(g, [(.0136, .0042), (.0144, .0130), (.0142, .0220), (.0120, .0262)], glass('#E3F6EE'), n=n); turn(b, [(.0120, .0260), (.0128, .0268), (.0126, .0286), (.0112, .0292)], GL, n=n, tints=[(.95, .95, .95), (1.2, 1.2, 1.2), (1.15, 1.15, 1.15), (.8, .8, .8)])
    # the limpet: ribs, growth rings and a pale eye, worn a little to one side
    turn(b, [(.0120, .0280), (.0170, .0284), (.0168, .0298), (.0136, .0340), (.0098, .0378), (.0046, .0412), (0, .0420)], C('#D98A5A', .2), (0, 0, 0), n=18, rot=(.03, .07, 0), lobes=lambda s: 1.09 if s % 2 else .94, tints=[(.40, .36, .36), (.80, .72, .68), (1.22, 1.16, 1.08), (.84, .74, .70), (1.16, 1.12, 1.08), (.98, .96, .95), (1.5, 1.6, 1.7)], cols=[(.70, .62, .60), (1.16, 1.14, 1.10)])
    # wire round the neck, over the nail
    wr = C('#6E4A34', .4); turn(b, [(.0126, .0246), (.0146, .0254), (.0126, .0262)], wr, n=10)
    for s in (-1, 1): stick(b, [(s * .0138, 0, .0256), (s * .0188, -.0004, .0310), (s * .0180, -.0006, .0400), (s * .0084, -.0004, .0488), (0, 0, .0506)], .0014, wr, n=4, per=2)
    nl = C('#7E8890', .55); stick(b, [(-.0006, .0170, .0490), (0, .0060, .0486), (.0004, -.0030, .0486), (.0012, -.0085, .0510), (.0018, -.0098, .0546)], [.0020, .0021, .0021, .0021, .0020], nl, n=6); turn(b, [(.0020, -.0004), (.0044, .0002), (.0042, .0016), (0, .0020)], nl, (.0019, -.0099, .0542), n=8, ax=(.10, -.18, 1), tints=[(.8, .8, .8), (1, 1, 1), (1.2, 1.2, 1.2), (1.15, 1.15, 1.15)])
    # what is left of a candle, and the light
    turn(b, [(.0086, .0044), (.0082, .0070), (.0060, .0082), (0, .0078)], C('#F3E3BC', .3), n=9, r=r, jit=.05, tints=[(.95, .8, .6), (1.05, 1, .9), (1.1, 1.05, .95), (1.1, 1.05, .95)])
    prof = ((.0030, .0078, 0), (.0064, .0098, 0), (.0066, .0122, .0002), (.0046, .0156, .0007), (.0024, .0188, .0003), (0, .0226, -.0012)); hot = [(.90, .40, .20), (.98, .66, .34), (1.0, .95, .74), (1.0, .98, .80), (1.0, .74, .38), (1.0, .46, .18)]; m = 8
    f.add([V((q * math.cos(TAU * i / m) + dx, q * .9 * math.sin(TAU * i / m), z)) for q, z, dx in prof[:-1] for i in range(m)] + [V((prof[-1][2], 0, prof[-1][1]))], [(a + i, a + (i + 1) % m, a + m + (i + 1) % m, a + m + i) for a in range(0, 4 * m, m) for i in range(m)] + [(4 * m + i, 4 * m + (i + 1) % m, 5 * m) for i in range(m)], glow('#FFC25E', 1.8), [h for h in hot[:-1] for _ in range(m)] + [hot[-1]])
    return make('homeLamp', {'body': (None, [b, g]), 'glow': ((0, 0, .0078), [f])}, 1500, ao=.02)


def seaMat():
    """six plaits of eelgrass sewn side by side. The ends were meant to be trimmed"""
    r = random.Random(31); b = Bag('sm'); K_ = 6; L, D = .088, .058; m = 9; w = D / K_; st = L / m; pal = [('#7E8F4A', '#93A558'), ('#6E8A54', '#86A060'), ('#D2A94C', '#E3C06A'), ('#6E8A54', '#7E9A50'), ('#7E8F4A', '#9AA85A'), ('#5F7F4E', '#7A9656')]
    slab(b, (0, 0, 0), rect(L * .985, D * .96, .004, full=True), .0032, C('#56683A'), X=(1, 0, 0), Y=(0, 1, 0), tint=(.72, .74, .70))
    for k in range(K_):
        y0 = -D / 2 + w * (k + .5)
        for i in range(m + 1):
            for s in (-1, 1):
                x = -L / 2 + st * (i + (.25 if s < 0 else -.25))
                if abs(x) > L / 2: continue
                c = V((x, y0 + s * w * .20 + .0004 * math.sin(x * 160 + k), .0040)); a = s * .62 * (1 if k % 2 else -1); X = V((math.cos(a), math.sin(a), 0)); Y = V((-X.y, X.x, 0)); l, h = st * .82, w * .30; e = .0036 * r.uniform(.9, 1.12); t = jt(r, .09)
                b.add([c - X * l, c - X * l * .35 - Y * h, c + X * l * .45 - Y * h * .95, c + X * l, c + X * l * .35 + Y * h, c - X * l * .45 + Y * h * .95, c - X * l * .30 + UPZ * e, c + X * l * .34 + UPZ * e * .92], [(0, 1, 6), (1, 2, 7, 6), (2, 3, 7), (3, 4, 7), (4, 5, 6, 7), (5, 0, 6)], C(pal[k][(i + (s > 0)) % 2], .12), [tuple(q * .56 for q in t)] * 6 + [tuple(q * 1.12 for q in t)] * 2, UPZ)
        for s in (-1, 1):        # bound off, then left hanging
            stick(b, [(s * L * .492, y0 - w * .44, .0048), (s * L * .500, y0, .0066), (s * L * .492, y0 + w * .44, .0048)], [.0022, .0031, .0022], C('#C9693E' if k % 2 else '#B4532F'), n=5)
            for q in range(3): a = r.uniform(-.5, .5); ln = r.uniform(.0065, .0120); p = V((s * L * .50, y0 + w * .30 * (q - 1), .0034)); d = V((s * math.cos(a), math.sin(a), 0)); S.spike(b, p, p + d * ln - UPZ * .0022, .0020, tone(pal[k][0], .85), tone(pal[k][1], 1.15), p + d * ln * .5 + UPZ * .0016)
    return make('seaMat', [b], 1800, warp=lambda p: V((p.x + .0016 * math.sin(p.y * 90), p.y + .0014 * math.sin(p.x * 60 + 1), p.z * (1 + .10 * math.sin(p.x * 70 + p.y * 50)))), ao=.02)


BUILD = [lightWindow, paneBlank, homeLamp, seaMat]


def export_uv(name, assets):
    """the kit's export, then the same file written again with texture coordinates in it"""
    export(name, assets); bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, 'art', 'build', name + '.glb'), use_selection=True, export_format='GLB', export_yup=True, export_vertex_color='NAME', export_vertex_color_name='Col', export_all_vertex_colors=False, export_extras=True, export_materials='EXPORT', export_texcoords=True, export_animations=False)


if __name__ == '__main__':
    T_ = {f.__name__: f for f in BUILD}; export_uv('xwindow' if ONLY else 'window', [T_[n]() for n in ONLY or T_])
    for i, (x, z, w, h) in enumerate(TABLE): print(f'PANE p{i + 1:<3d} x {x:+.3f}  z {z:.3f}  w {w:.3f}  h {h:.3f}')
