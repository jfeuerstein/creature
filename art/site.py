"""What stands about while Hobb is on a big job: it goes up in four mornings.  Pack `site`.
tools/blender.sh art/site.py        -> public/models/site.glb

Game units, facing -Y, base at z 0.
  hobbSite   .s1 two trestles, a stack of planks, pegs and a string.  .s2 four posts and the beams, one of them propped.
             .s3 boards on the back and one side, a ladder against the front.  .s4 a sheet over the top, tied down, with one corner loose
"""
import deep
from deep import *
from tideline import plank, damp, bob, WOOD, WOODD, PALE

REG = {}
def prop(fn): REG[fn.__name__] = fn; return fn
def beam(b, p, q, w=.13, c=WOOD, d=WOODD, seed=0, roll=0.0):
    """a squared timber from p to q, a little out of true, with worn ends"""
    p, q = Vector(p), Vector(q); a = (q - p); L = a.length; a.normalize(); s = a.cross(Vector((0, 0, 1)) if abs(a.z) < .9 else Vector((0, 1, 0))).normalized(); u = s.cross(a); s, u = s * math.cos(roll) + u * math.sin(roll), u * math.cos(roll) - s * math.sin(roll)
    rings = []; g = plank(c, d, seed, 0 if abs(a.x) > .7 else 1 if abs(a.y) > .7 else 2)
    for i, t in enumerate((0, .015, .25, .5, .75, .985, 1)):
        k = .86 if i in (0, 6) else 1.0; m = p + a * (L * t) + s * .012 * nz(p + a * t, 3, seed) + u * .012 * nz(q + a * t, 3, seed + 2); rings.append([m + s * x * w / 2 * k + u * y * w / 2 * k for x, y in ((-1, -.72), (-.72, -1), (.72, -1), (1, -.72), (1, .72), (.72, 1), (-.72, 1), (-1, .72))])
    b.loft(rings, [(lambda v, g=g: g(v), .15)] * 7 if False else [(c if i % 2 else mix(c, d, .22), .15) for i in range(7)], a=rings and p, b=q, ca=(PALE, .15), cb=(PALE, .15))

@prop
def hobbSite(n):
    """he has it all in his head. The string is for everybody else"""
    W, D, H = 2.3, 1.5, 2.1; R = random.Random(9); parts = {}
    # 1: trestles, planks, pegs and string
    b = Bag(n + 'a')
    for x in (-.62, .62):
        beam(b, (x, -.36, .56), (x, .36, .56), .12, '#C48C50', '#7E5230', 3)
        for s in (-1, 1): beam(b, (x - .16, s * .30, .0), (x - .02, s * .26, .56), .08, '#B98348', '#7E5230', 5 + s); beam(b, (x + .16, s * .30, .0), (x + .02, s * .26, .56), .08, '#B98348', '#7E5230', 7 + s)
    for i, (y, z, L, r) in enumerate(((-.20, .665, 1.9, .02), (.02, .67, 2.05, -.03), (.23, .665, 1.86, .015), (-.10, .755, 1.96, -.05), (.14, .757, 1.7, .06), (.02, .845, 1.8, .10))): bx(b, (.04 * R.uniform(-1, 1), y, z), (L, .20, .075), ('#DCA868', '#CF9858', '#E2B47C', '#D59E5C', '#E6BC86', '#CB9250')[i], rot=(0, 0, r), nx=3, bev=.022)
    peg = [(-W / 2 - .12, -D / 2 - .12), (W / 2 + .12, -D / 2 - .12), (W / 2 + .12, D / 2 + .12), (-W / 2 - .12, D / 2 + .12)]
    for x, y in peg: beam(b, (x, y, -.02), (x + .02, y, .30), .06, '#E2C48C', '#A07842', 2)
    for i in range(4): p, q = peg[i], peg[(i + 1) % 4]; b.tube([Vector((p[0], p[1], .25)), Vector(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, .215)), Vector((q[0], q[1], .25))], [.011] * 3, (RED if False else '#D9543A', .1), seg=5, per=4)
    parts['s1'] = ((0, 0, 0), [b.obj()])
    # 2: posts and beams
    b = Bag(n + 'b'); c = [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)]
    for i, (x, y) in enumerate(c): beam(b, (x, y, 0), (x + .015 * (-1) ** i, y, H + (.22 if y > 0 else 0)), .15, WOOD, WOODD, i + 1)
    for (x0, y0), (x1, y1), z0, z1 in ((c[0], c[1], H, H), (c[3], c[2], H + .22, H + .22), (c[0], c[3], H, H + .22), (c[1], c[2], H, H + .22), (c[3], c[2], .32, .32), (c[0], c[3], 1.12, 1.12)): d = Vector((x1 - x0, y1 - y0, 0)).normalized() * .10; beam(b, (x0 - d.x, y0 - d.y, z0), (x1 + d.x, y1 + d.y, z1), .13, '#D09A58', WOODD, x1 + y1)
    beam(b, (W / 2 + .62, -D / 2 - .1, 0), (W / 2 + .02, -D / 2, 1.45), .09, '#C48C50', '#7E5230', 9)
    for x, y in c: bead(b, (x, y - .085, H - .02 if y < 0 else H + .2), Vector((0, -1, 0)), .035, ('#5A5F66', .5), h=.5, seg=6)
    parts['s2'] = ((0, 0, 0), [b.obj()])
    # 3: boards, ladder
    b = Bag(n + 'c'); k = 7
    for i in range(k): z = .26 + i * .275; bx(b, (0, D / 2 + .09, z), (W * R.uniform(.98, 1.05), .27, .05), ('#D9A566', '#CF9858', '#E2B47C')[i % 3], rot=(math.pi / 2, R.uniform(-.014, .014), 0), nx=3, bev=.016)
    for i in range(k - 2): z = .26 + i * .275; bx(b, (-W / 2 - .09, 0, z), (D * R.uniform(.98, 1.05), .27, .05), ('#E2B47C', '#D9A566', '#CF9858')[i % 3], rot=(math.pi / 2, R.uniform(-.014, .014), math.pi / 2), nx=3, bev=.016)
    for x in (.38, .84): beam(b, (x, -D / 2 - .72, 0), (x, -D / 2 - .10, H + .5), .075, '#C9573C', '#8E3628', 4)
    for i in range(7): t = .10 + i * .125; y = -D / 2 - .72 + .62 * t; z = (H + .5) * t; b.tube([Vector((.36, y, z)), Vector((.86, y, z))], [.030, .030], ('#E9B08E' if i == 3 else '#C9573C', .12), seg=7, per=2)
    parts['s3'] = ((0, 0, 0), [b.obj()])
    # 4: the sheet
    b = Bag(n + 'd'); nu, nv = 18, 14; a = ('#5FA79C', .06)
    def f(u, v):
        x = (u - .5) * (W + .5); y = (v - .5) * (D + .55); e = max(0, abs(u - .5) * 2 - .80) / .20; g = max(0, abs(v - .5) * 2 - .76) / .24; z = H + .13 + .22 * v - .10 * math.sin(u * math.pi) * math.sin(v * math.pi)
        drop = .62 * max(e, g) ** 1.3 + (.22 if u > .7 and v < .3 else 0) * e * g; z -= drop; x = x - math.copysign(.10 * e, x); y = y - math.copysign(.10 * g, y); z += .030 * math.sin(u * 21) * g + .030 * math.sin(v * 17 + 1) * e; return Vector((x, y, z))
    P = [[f(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]
    def add(P, off, col, flip):
        i0 = len(b.V)
        for j, row in enumerate(P):
            for i, p in enumerate(row): b.V.append(p + Vector((0, 0, off))); b.C.append((mix(col, '#CFE3D0', .16 * (nz(p, 3, 2) + 1) / 2 + (.35 if (i // 3) % 2 else 0)), .06))
        w = nu + 1
        for j in range(nv):
            for i in range(nu): q = (i0 + j * w + i, i0 + j * w + i + 1, i0 + (j + 1) * w + i + 1, i0 + (j + 1) * w + i); b.F.append(q[::-1] if flip else q)
    add(P, .02, '#4F9A90', False); add(P, -.02, '#2F6F68', True)
    for (u, v), (x, y) in (((.02, .06), (-W / 2 - .34, -D / 2 - .30)), ((.98, .94), (W / 2 + .34, D / 2 + .30)), ((.02, .94), (-W / 2 - .34, D / 2 + .30))): p = f(u, v); b.tube([p, (p + Vector((x, y, .06))) / 2 + Vector((0, 0, -.05)), Vector((x, y, .06))], [.018] * 3, ('#D9BE86', .1), seg=5, per=5); beam(b, (x, y, -.02), (x * 1.02, y * 1.02, .18), .06, '#E2C48C', '#A07842', 3)
    parts['s4'] = ((0, 0, 0), [b.obj()])
    return A(n, parts, ao=.06)

if __name__ == '__main__':
    ids = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    export('xsite' if ids else 'site', [REG[i](i) for i in REG if not ids or any(i.startswith(q) for q in ids)])
