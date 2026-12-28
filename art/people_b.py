"""Mr. Sepple, Bram, Otto."""
from people_kit import *
from people_kit import _grid, _orient
from people_a import bell


def sepple():
    C = clay; SKIN, STR, PALE, COAT, C2, C3, C4, LAPEL, CREAM = '#B493BE', '#5B3A68', '#EBD6DC', '#E2A32E', '#2F7F7B', '#C2452E', '#F1DDB4', '#7C2F52', '#F1E4C8'
    sway = lambda z: .004 + .010 * math.sin(max(0, z) / .105 * PI * .9) - .004 * z / .105       # hips forward, chest out
    P = {}
    # the plain man underneath: pale mantle, plain apron
    inner = lathe('in', [(0, .006), (.024, .006), (.0275, .014), (.0225, .036), (.0180, .062), (.0185, .086), (.0160, .102), (.0120, .112), (0, .114)], C(SKIN), seg=36, dents=6); bend(inner, lambda c: V((c.x, c.y * .9 + sway(c.z), c.z))); S0 = Surf(inner)
    body = [inner]; rows = []
    for i in range(9):
        t = i / 8; w = 1.12 if t < .6 else .74; r = []
        for j in range(11): u = -1 + 2 * j / 10; a = u * w; p, n = S0.ray((math.sin(a) * .2, sway(.05) - math.cos(a) * .2, .024 + .068 * t), (-math.sin(a), math.cos(a), 0)); r.append(p + n * (.0040 if 0 < i < 8 and 0 < j < 10 else -.0008))
        rows.append(r)
    bm = _grid('ap', rows, C(CREAM)); _orient(bm, (0, -1, 0)); ap = K._finish('apron', bm, C(CREAM), dents=3, lump=.0005); SA = Surf(inner, ap)
    body += [ap, ribbon('apw', SA, [(.04 * math.cos(a), sway(.062) + .036 * math.sin(a), .062) for a in [k * PI / 7 for k in range(14)]], .0048, C('#CDB588'), closed=True, per=2, lift=.0030, across=4), gem('appk', SA, (.004, -.05, .042), (.0095, .0075), C('#DCC79A'), lift=.0024)]
    tag(body, 'under')
    # two long tentacles for feet, tips turned out like good shoes
    for s in (-1, 1): body.append(sweep(f'ft{s}', [(s * .012, .004, .020), (s * .014, -.010, .0110), (s * .018, -.028, .0092), (s * .026, -.043, .0092), (s * .031, -.049, .0125)], [.0110, .0100, .0086, .0088, .0040], C(SKIN), dents=2))
    P['body'] = (None, body)
    # the coat
    coat = bell('coat', .012, .110, .0440, .0235, C(COAT), sway, waist=.0050, folds=8, ruck=.0026, dents=5, top=.62, sq=.90); S = Surf(coat); r = random.Random(5); pal = [C(c) for c in (COAT, C2, COAT, C3, COAT, C4, C2, COAT, LAPEL)]
    def cf(u, v): a = u * 2 * PI + .2; d = V((math.cos(a), math.sin(a), 0)); z = .0165 + .0885 * v; return S.ray(d * .15 + V((0, sway(z), z)), -d)[0]
    ct = [harlequin('patches', cf, S, 13, 9, lambda i, j: pal[(j * 2 + i * 3 + (i * j) % 4) % 9])]; bend(coat, lambda c: V((c.x * .955, sway(c.z) + (c.y - sway(c.z)) * .95, c.z + .0006))); ct.append(coat)
    for i, (a, z) in enumerate(((-2.35, .036), (-1.12, .030), (-.62, .055), (-2.62, .066), (-1.95, .058), (-.2, .032), (.5, .05), (1.3, .032), (2.2, .06), (3.0, .036), (-2.05, .024), (-.85, .078))): d = V((math.cos(a), math.sin(a), 0)); q, n = S.ray(d * .15 + V((0, sway(z), z)), -d); ct.append(gem(f'dd{i}', S, q, (.0026, .0026), C((C4, '#E58F86', C4)[i % 3]), seg=8, rings=1, lift=.0024))
    ct.append(ribbon('hem', S, [(.055 * math.cos(a), sway(.018) + .050 * math.sin(a), .0165) for a in [k * PI / 9 for k in range(18)]], .0055, C(LAPEL), closed=True, per=2, lift=.0030, across=4, jit=.1))
    fr = lambda x, z: S.ray((x, -.2, z), (0, 1, 0))[0]
    ct.append(ribbon('pl', S, [fr(.001, z) for z in (.020, .040, .060, .075)],   .0085, C(LAPEL), lift=.0034, per=3, across=4)); SL = Surf(coat, ct[-1])
    for i, z in enumerate((.032, .049, .066)): ct.append(fine(stud(f'bt{i}', SL, (.001, -.2, z), .0042, C('#F0C24E', .6), d=(0, 1, 0), flat=.6, sub=3, out=.5), 1.4))
    for s in (-1, 1): ct.append(ribbon(f'lp{s}', S, [fr(s * .0015, .072), fr(s * .0085, .084), fr(s * .0125, .096), S.ray((s * .014, -.2, .106), (0, 1, 0))[0], (s * .015, .010, .110)], [.0050, .0140, .0155, .0110, .0080], C(LAPEL), lift=.0046, per=3, across=5))
    P['coat'] = ((0, .004, .108), tag(ct, 'over'))
    # cape of fin: from the crown to the hem, all ruffle at the edge
    rows = []; ny, nx = 15, 19; amp = lambda e: max(0, abs(e) - .30) / .70
    def spine(z):
        t = max(0, min(1, (z - .100) / .030)); t = t * t * (3 - 2 * t); return (sway(min(z, .108)) + .006) * (1 - t) + (-.003 + (z - .1385) * .44) * t
    def girth(z): return max(.0285 + .0010 * math.sin((z - .11) * 60), .0585 - .0345 * (max(0, z - .024) / .084) ** .62 if z < .108 else 0) - (.006 * max(0, (z - .165) / .018) ** 2)
    for i in range(ny):
        t = i / (ny - 1); z = .183 - .159 * t; rad = girth(z); half = 1.45 + .30 * min(1, t * 3); row = []
        for j in range(nx):
            u = -1 + 2 * j / (nx - 1); a = PI / 2 - u * half; e = amp(u); b = max(0, t - .80) / .20; g = .45 + .55 * min(1, t * 2.2); w = .0085 * g * e ** 1.4 * math.sin(t * 21 + (1.4 if u > 0 else 0)) + .0070 * b ** 1.2 * math.sin(u * 14 + .6); R_ = rad + w + .0075 * e * g
            row.append((R_ * math.cos(a), .92 * R_ * math.sin(a) + spine(z), z + .0040 * e * math.cos(t * 21 + (1.4 if u > 0 else 0))))
        rows.append(row)
    P['frill'] = ((0, .012, .178), [keep(sheet('frill', rows, C('#D9B7D6'), thick=.0030))])
    bm = _grid('fo', rows, C(STR)); _orient(bm, (0, 1, 0)); fo = K._finish('fo', bm, C(STR), dents=0, lump=0); bend(fo, lambda c: c); fs = Surf(fo); bpy.data.objects.remove(fo)
    def cape(t, u): i = min(ny - 2, int(t * (ny - 1))); f = t * (ny - 1) - i; g = (u + 1) / 2 * (nx - 1); j = min(nx - 2, int(g)); h = g - j; q = [V(rows[a][b]) for a, b in ((i, j), (i, j + 1), (i + 1, j), (i + 1, j + 1))]; return (q[0] * (1 - h) + q[1] * h) * (1 - f) + (q[2] * (1 - h) + q[3] * h) * f
    r = random.Random(8)
    for i, t in enumerate((.10, .21, .32, .43, .54, .65, .76, .87)):      # zebra bars, broken in the middle like the real animal
        for q in (-1, 1):
            w = .0040 + .0005 * i; st, en = (.05 + r.uniform(0, .10)) * q, (.66 + r.uniform(-.12, .12)) * q; P['frill'][1].append(ribbon(f'fst{i}{q}', fs, [cape(t + .014 * math.sin(k * 4 + i) + .03 * k * (1 if i % 2 else -.4), st + (en - st) * k) for k in (0, .25, .5, .75, 1)], [.0016, w, w * 1.3, w, .0016], C(STR), per=2, lift=.0032, sink=-.0008, across=4, jit=.15))
    # head: long, narrow at the chin, the mantle swept back like good hair
    H = V((0, -.010, .1385)); neck = (0, .004, .112)
    skin = fuse('skull', [ell('h0', H + V((0, .001, .002)), (.0245, .0225, .0225), C(SKIN)), ell('h1', H + V((0, -.006, -.0145)), (.0165, .0165, .0175), C(SKIN)), sweep('mt', [H + V((0, .004, .006)), H + V((0, .011, .023)), H + V((0, .019, .038)), H + V((0, .0255, .0480))], [.0240, .0248, .0215, .0125], C(SKIN)), sweep('nk', [(0, .004, .108), H + V((0, .002, -.008))], .0120, C(SKIN))] + [ell(f'es{s}', H + V((s * .0175, -.0070, .0045)), (.0120, .0125, .0130), C(SKIN)) for s in (-1, 1)], vox=.0012, smooth=6, dents=6, dent=.0012); F = Surf(skin); head = [fine(skin, 1.7)]
    mz = pad('muz', Face(F, H + V((0, 0, -.0150)), d=(0, -1, -.10)), (.0135, .0125), C(PALE), lift=.0026, sink=.0012, seg=28, rings=6, k=5); head.append(mz); FF = Surf(skin, mz)
    for i, (z, w, y) in enumerate(((.0245, 1.0, 0), (.0345, .95, 0), (.0445, .85, 0), (.0530, .62, 0))):      # zebra bars over the brow and back
        pts = [H + V((math.sin(a) * .032 * w, .012 + z * .3 - math.cos(a) * .034 * w, z + .0040 * math.sin(a * 2.4 + i) - .003 * abs(a))) for a in (-1.5, -1.0, -.5, 0, .5, 1.0, 1.5)]; wd = .0062 - .0004 * i; head.append(ribbon(f'st{i}', F, pts, [.0014, wd, wd * 1.2, wd * .45, wd * 1.15, wd, .0014], C(STR), per=3, lift=.0014, across=4, jit=.12))
    for s in (-1, 1): q = FF.ray((s * .0105, -.2, H.z - .0105), (0, 1, 0))[0]; head.append(ell(f'ck{s}', q + V((s * .001, .0008, 0)), (.0052, .0028, .0042), C('#DE8FA8'), rot=(0, 0, s * .5), sub=3, dents=0))
    # tape measure round the neck, over the coat
    tp = [ribbon('tape', Surf(coat), [(-.0235, -.040, .058), (-.0225, -.036, .076), (-.0170, -.026, .096), (-.012, .006, .111), (0, .016, .1125), (.012, .006, .111), (.0170, -.026, .096), (.0215, -.036, .078), (.0190, -.040, .064), (.0225, -.040, .050)], .0074, C('#F4DC6A', .3), per=4, lift=.0066, sink=-.0030, across=4)]; TS = Surf(tp[0])
    tl = [V(p) for p in ((-.0235, -.040, .058), (-.0225, -.036, .076), (-.0170, -.026, .096))]; tr_ = [V(p) for p in ((.0225, -.040, .050), (.0190, -.040, .064), (.0215, -.036, .078), (.0170, -.026, .096))]
    for k_, sd, ch in ((0, -1, tl), (1, 1, tr_)):
        for i in range(6): f = .25 + i * (len(ch) - 1.35) / 6; j = int(f); c = ch[j] + (ch[j + 1] - ch[j]) * (f - j); q, n = TS.near(c); ln = .0024 if i % 2 else .0040; tp.append(roll(f'tk{k_}{i}', [q + V((sd * .0024, 0, 0)) + n * .0003, q + V((sd * (.0024 - ln), 0, 0)) + n * .0003], .0008, C('#3A2A2A'), seg=4, per=1))
    P['tape'] = ((0, .004, .110), tag(tp, 'over'))
    bow = V((0, -.0350, .1010)); tie = C('#C2452E', .2); head += [ell('bk', bow, (.0040, .0038, .0042), tie, sub=3, dents=0)] + [fuse(f'bw{s}', [sweep(f'bw{s}a', [bow, bow + V((s * .0055, -.0006, .0004)), bow + V((s * .0118, .0014, .0012))], [.0026, .0050, .0074], tie, flat=.5)], vox=.0009, smooth=1, dents=1, dent=.0008) for s in (-1, 1)]
    # eyes with the W
    E = [H + V((s * .0172, -.0150, .0062)) for s in (-1, 1)]; er = .0122; op, sh_ = [], []; W = [(-.60, .24), (-.50, -.02), (-.33, -.24), (-.14, -.02), (0, .20), (.14, -.02), (.33, -.24), (.50, -.02), (.60, .24)]
    for s, e in zip((-1, 1), E):
        lk = (s * .16, -1, -.03); eye = ball_eye(f'e{s}', e, er, look=lk, pupil=.1, iris='#F0C75E', irisr=.88, lid='#A27FB0', lidup=(-s * .05, .16, 1), lida=1.00, low='#C7A7CC', lowa=.62, sparkr=.15, spark=(-.42, .50)); op += [o for i, o in enumerate(eye) if i != 2]
        op.append(on_ball(f'w{s}', e, er, lk, W, [.0016, .0020, .0024, .0020, .0018, .0020, .0024, .0020, .0016], eye_black(), lift=1.03)); sh_ += shut_eye(f'e{s}', e, er, '#A27FB0', look=lk, sag=.30, line='#3E2348', th=.0014)
    ec = tuple(H + V((0, -.014, .0062))); P['eyes_open'] = (ec, op); P['eyes_shut'] = (ec, sh_)
    for s, n in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; P[n] = (tuple(e + V((0, -.008, .017))), [roll(f'br{s}', [e + V((-s * .0100, -.0078, .0128)), e + V((-s * .0030, -.0082, .0178)), e + V((s * .0050, -.0060, .0186)), e + V((s * .0122, -.0020, .0142))], [.0014, .0024, .0021, .0010], C(STR), seg=7, per=3)])
    m = mouths(Face(FF, H + V((0, 0, -.0165)), d=(0, -1, -.12)), .0100, .0115, th=.0015, curl=.40, skew=.12, lip='#B06C92', dark='#4A1A38')
    for k, v in m.items(): P[k] = (tuple(H + V((0, -.023, -.0165))), v)
    # six of his eight arms, worn as a beard
    for i, (x, ang, ln) in enumerate(((-.0135, -1.22, .031), (-.0095, -.80, .030), (-.0046, -.46, .026), (.0046, .44, .027), (.0095, .84, .029), (.0135, 1.18, .032))):
        b = H + V((x, -.0135 + abs(x) * .35, -.0255)); d = V((math.sin(ang), 0, -math.cos(ang))); f = V((0, -1, 0)); s = 1 if x > 0 else -1; sd = V((d.z * -s, 0, d.x * s)) * (1 if abs(ang) > .3 else .8)
        pts = [b, b + d * ln * .34 + f * .0050, b + d * ln * .68 + f * .0060, b + d * ln * .92 + f * .0036 + sd * ln * .10, b + d * ln * .92 + f * .0060 + sd * ln * .30, b + d * ln * .74 + f * .0070 + sd * ln * .34]
        P[f'beard{i+1}'] = (tuple(b), [fine(sweep(f'bd{i}', pts, [.0052, .0050, .0040, .0031, .0026, .0018], C(SKIN if i % 2 else '#C6A9CD'), seg=12, per=4, dents=1), 2.6)])
    # arms: one poised with the pincushion, one mid flourish
    aL = [V(p) for p in ((-.0200, .004, .0985), (-.0420, .002, .0830), (-.0500, -.014, .0660), (-.0400, -.034, .0640), (-.0280, -.044, .0720), (-.0290, -.045, .0800), (-.0345, -.0450, .0790))]; aR = [V(p) for p in ((.0200, .004, .0985), (.0430, -.002, .0900), (.0610, -.012, .1020), (.0680, -.022, .1230), (.0790, -.027, .1360), (.0870, -.026, .1310), (.0830, -.025, .1250))]
    for s, n, a in ((-1, 'L', aL), (1, 'R', aR)):
        P[f'arm{n}'] = (tuple(a[0]), [fine(sweep(f'a{n}', a, [.0080, .0078, .0074, .0066, .0050, .0036, .0024], C(SKIN), seg=14, per=5, dents=2), 2.4)]); sl = [sweep(f'sl{n}', a[:3] + [a[2] + (a[3] - a[2]) * .30], [.0118, .0124, .0128, .0140], C(COAT), seg=20, per=6, dents=3)]; SS = Surf(sl[0]); e = a[2] + (a[3] - a[2]) * .32; dr = (a[3] - a[2]).normalized()
        sl.append(ring(f'cf{n}', e, .0126, .0050, C(LAPEL), rot=tuple(V((0, 0, 1)).rotation_difference(dr).to_euler()), n=10, dents=2)); sl.append(ell(f'ci{n}', e + dr * .0010, (.0112, .0112, .0030), C('#4A2038'), rot=tuple(V((0, 0, 1)).rotation_difference(dr).to_euler()), sub=2, dents=0))
        ap_ = a[:3] + [e]
        def sf(u, v, ap_=ap_):
            t = .12 + v * 2.80; k = min(2, int(t)); c = ap_[k] + (ap_[k + 1] - ap_[k]) * (t - k); dr_ = (ap_[k + 1] - ap_[k]).normalized(); x = dr_.cross(V((0, 0, 1))).normalized(); y = dr_.cross(x); return c + (x * math.cos(u * 2 * PI) + y * math.sin(u * 2 * PI)) * .013
        sl.append(harlequin(f'sp{n}', sf, SS, 5, 6, lambda i, j: pal[(j * 2 + i * 3 + (i * j) % 3 + 1) % 9])); bend(sl[0], lambda c, ap_=ap_: c + (min((ap_[k] + (ap_[k + 1] - ap_[k]) * f for k in range(3) for f in (0, .25, .5, .75, 1)), key=lambda q: (q - c).length) - c) * .10)
        P[f'sleeve{n}'] = (tuple(a[0]), tag(sl, 'over'))
    pc = aL[2] + V((-.0050, -.0040, .0105)); cs = [ell('cush', pc, (.0100, .0100, .0074), C('#D2432F'), rot=(.2, -.5, 0), dents=0, sub=3)]; P['sleeveL'][1].append(ribbon('cstr', Surf(P['sleeveL'][1][0]), [aL[2] + V(p) for p in ((-.013, -.004, .006), (-.012, -.010, -.004), (0, -.014, -.010))], .0040, C('#3A2A2A'), lift=.0034, per=2, across=4)); CS = Surf(cs[0])
    for i, (d, c) in enumerate((((-.5, -.3, 1), CREAM), ((.1, -.7, 1), C2), ((.4, .2, 1), '#F0C24E'), ((-.9, -.6, .5), CREAM), ((-.2, .5, 1), '#E58F86'))): q, n = CS.near(pc + V(d).normalized() * .02); cs += [roll(f'pin{i}', [q - n * .001, q + n * .0062], .0008, C('#B9BDC2', .6), seg=4, per=1), keep(ell(f'ph{i}', q + n * .0074, .0021, C(c, .6), sub=1, dents=0))]
    P['armL'][1].extend(cs); P['head'] = (neck, head)
    return person('sepple', P, tris=8300, parents={**{f'beard{i}': 'head' for i in range(1, 7)}, 'sleeveL': 'armL', 'sleeveR': 'armR'})


def bram():
    C = clay; INK, WHITE_, BILL, PINK, NAVY, ROPE, GOLD, BOOT = '#33343D', '#F2EBDA', '#EC5A28', '#F08F86', '#2C4A72', '#CDA76C', '#E9B844', '#E8B02E'
    P = {'body': (None, [])}
    top = fuse('top', [ell('t0', (0, .010, .106), (.0390, .0400, .0360), C(INK), rot=(-.25, 0, 0)), ell('t1', (0, -.0185, .1105), (.0365, .0330, .0300), C(INK)), sweep('nk', [(0, -.004, .118), (0, -.010, .148)], [.0250, .0190], C(INK)), sweep('tail', [(0, .034, .094), (0, .058, .078), (0, .072, .066)], [.0190, .0120, .0050], C(INK))], vox=.0014, smooth=8, dents=8, dent=.0018); ST = Surf(top)
    belly = ell('belly', (0, -.0050, .0845), (.0390, .0420, .0330), C(WHITE_), dents=7, dent=.0018, sub=5, rot=(-.15, 0, 0)); body = [fine(top, 1.5), fine(belly, 1.7), ell('rump', (0, .046, .0745), (.0150, .0170, .0110), C(WHITE_), rot=(.65, 0, 0), dents=2)]
    for s in (-1, 1): body.append(ell(f'thigh{s}', (s * .0165, .002, .0600), (.0125, .0140, .0130), C(WHITE_), dents=2))
    SB = Surf(top, belly)
    # legs: one down because it must be, one held well clear of the wet
    def leg(n, pts, yaw, pitch):
        k = V(pts[1]); a = V(pts[-1]); M = Euler((pitch, 0, yaw)).to_matrix(); o = [sweep(n + 'l', pts, [.0060, .0062, .0050, .0052], C(PINK), seg=14, per=6, dents=2), ell(n + 'k', k, (.0078, .0078, .0072), C('#E57F78'), sub=3, dents=1)]
        toes = [sweep(n + f't{i}', [a, a + M @ V((math.sin(t) * ln * .5, -math.cos(t) * ln * .5, -.0002)), a + M @ V((math.sin(t) * ln, -math.cos(t) * ln, -.0010))], [.0056, .0050, .0036], C(PINK)) for i, (t, ln) in enumerate(((-.62, .019), (0, .023), (.62, .019), (PI, .009)))]
        return o + [fuse(n + 'f', toes, vox=.0011, smooth=3, dents=0)]
    P['legR'] = ((.014, .002, .058), leg('r', [(.0140, .002, .0600), (.0130, -.006, .0340), (.0120, .0000, .0160), (.0120, .0010, .0050)], .12, 0))
    P['legL'] = ((-.0165, -.002, .058), leg('l', [(-.0165, -.004, .0580), (-.0210, -.0400, .0560), (-.0215, -.0360, .0400), (-.0225, -.0300, .0290)], -.15, 1.05))
    # rope over the shoulder, twice round
    for q, (dz, k) in enumerate(((0, 1), (.0062, .9))):
        pts = []; m = 44; u = V((.80, 0, .60)); w = V((0, -1, 0)); c = V((.002, .001, .1040 + dz))
        for i in range(m + 1): a = 2 * PI * i / m; p = c + (u * math.cos(a) + w * math.sin(a)) * .09; h, n = SB.ray(p, c - p); pts.append(h + n * .0022)
        body.append(keep(sweep(f'rope{q}', pts, [.0037 * k * (1 + .20 * (i % 2)) for i in range(m + 1)], C(ROPE), seg=6, per=1, cap=False, dents=0, lump=.0004)))
    P['body'] = (None, body)
    # head
    H = V((0, -.0170, .1600)); neck = (0, -.008, .140)
    skin = fuse('skull', [ell('h0', H, (.0265, .0270, .0250), C(INK)), ell('h1', H + V((0, -.012, -.0050)), (.0190, .0180, .0170), C(INK)), sweep('nk2', [(0, -.009, .136), H], .0195, C(INK))], vox=.0013, smooth=6, dents=5, dent=.0012); F = Surf(skin); head = [fine(skin, 1.3)]
    b = H + V((0, -.0250, -.0055)); cut = lambda c: b.z - .0105 * max(0, -(c.y - b.y) - .014) / .060
    up = fuse('up', [sweep('u', [b + V((0, .006, .0010)), b + V((0, -.012, .0022)), b + V((0, -.034, .0008)), b + V((0, -.058, -.0050)), b + V((0, -.074, -.0105))], [.0100, .0092, .0070, .0054, .0036], C(BILL, .3), flat=.86)], vox=.0011, smooth=2, dents=3, dent=.0010)
    bend(up, lambda c: V((c.x, c.y, max(c.z, cut(c) - .0022)))); head.append(fine(up, 1.3))
    for s in (-1, 1): head.append(ell(f'nost{s}', b + V((s * .0066, -.0140, .0052)), (.0010, .0040, .0012), C('#8C2E18'), sub=2, dents=0))
    head.append(ell('gape', b + V((0, .003, -.0030)), (.0125, .0060, .0055), C('#F48A4A', .3), sub=3, dents=0))
    lo = fuse('lo', [sweep('l', [b + V((0, .004, -.0060)), b + V((0, -.014, -.0068)), b + V((0, -.036, -.0090)), b + V((0, -.066, -.0150))], [.0072, .0066, .0050, .0030], C(BILL, .3), flat=.92)], vox=.0011, smooth=2, dents=2, dent=.0008)
    bend(lo, lambda c: V((c.x, c.y, min(c.z, cut(c) - .0020)))); tong = ell('tg', b + V((0, -.020, -.0042)), (.0036, .0170, .0014), C('#C23A4A', .4), rot=(.10, 0, 0), sub=3, dents=0)
    P['bill'] = (tuple(b + V((0, .004, -.0040))), [fine(lo, 1.3), tong])
    # captain's cap, a little too large
    cc = H + V((0, .0050, .0205)); cr = (-.24, -.10, 0); CM = Euler(cr).to_matrix(); cp = lambda p: cc + CM @ V(p)
    cap_ = lathe('cap', [(0, -.004), (.0255, -.004), (.0262, .0030), (.0265, .0060), (.0335, .0130), (.0325, .0190), (.0200, .0225), (0, .0232)], C(NAVY), loc=cc, rot=cr, seg=36, dents=7, dent=.0018); bend(cap_, lambda c: c + V((0, 0, .0028 * max(0, -(c.y - cc.y) / .03)))); head.append(fine(cap_, 1.2)); CS = Surf(cap_)
    head.append(ribbon('cband', CS, [cp((.032 * math.cos(a), .032 * math.sin(a), .0008)) for a in [k * PI / 7 for k in range(14)]], .0070, C('#1E3048'), closed=True, per=2, lift=.0016, across=4))
    rows = []
    for i in range(5):
        t = i / 4; row = []
        for j in range(11): u = -1 + 2 * j / 10; a = u * 1.02; R_ = .0245 + .0175 * t * (1 - .22 * u * u); row.append(cp((math.sin(a) * R_, -math.cos(a) * R_, -.0075 * t * (1 - .15 * u * u) - .0012 * abs(u) * t)))
        rows.append(row)
    head.append(sheet('peak', rows, C('#23252E', .6), thick=.0034)); head.append(roll('cord', [cp((math.sin(a) * .0288, -math.cos(a) * .0288, .0030 - .0010 * math.cos(a))) for a in (-1.15, -.6, 0, .6, 1.15)], .0017, C(GOLD, .6), per=3)); head.append(fine(ell('bdg', cp((0, -.0312, .0118)), (.0052, .0026, .0058), C(GOLD, .6), rot=(-.35, 0, 0), sub=3, dents=1, dent=.0008), 1.4))
    for s in (-1, 1): head.append(ell(f'cb{s}', cp((s * .0258, -.0135, .0030)), .0024, C(GOLD, .6), sub=2, dents=0))
    # red eye, orange ring
    E = [H + V((s * .0138, -.0212, .0042)) for s in (-1, 1)]; er = .0106; op, sh_ = [], []
    for s, e in zip((-1, 1), E):
        lk = (s * .22, -1, .04); d = V(lk).normalized(); op += ball_eye(f'e{s}', e, er, look=lk, face=lk, pupil=.60, white='#D8402A', lid='#474954', lidup=(s * .22, .20, 1), lida=.98, sparkr=.24); rt = tuple(V((0, 0, 1)).rotation_difference(d).to_euler())
        head.append(hoop(f'er{s}', e + d * .0016, .0110, .0026, C('#F7903F', .3), rot=rt, n=16)); sh_ += shut_eye(f'e{s}', e, er, '#474954', look=lk, face=lk, sag=.30, line='#F5823A', th=.0014)
    ec = tuple(H + V((0, -.022, .004))); P['eyes_open'] = (ec, op); P['eyes_shut'] = (ec, sh_)
    for s, n in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; P[n] = (tuple(e + V((0, -.006, .012))), [brow(f'br{s}', [e + V((-s * .0085, -.0100, .0128 + .0014 * s)), e + V((0, -.0098, .0148 + .0016 * s)), e + V((s * .0100, -.0030, .0110 + .0012 * s))], .0036, C('#6A6E7C'), flat=.8)])
    P['head'] = (neck, head)
    # wings: a fist on the hip, and one to tell you how it was
    def wing(n, pts, tips, s):
        a = [V(p) for p in pts]; o = [sweep(n + 'a', a, [.0125, .0150, .0165, .0120], C(INK), flat=.62)] + [sweep(n + f'f{i}', [a[-1] - (a[-1] - a[-2]) * .4, a[-1] + V(t) * .55, a[-1] + V(t)], [.0090, .0076, .0050], C(INK), flat=.80) for i, t in enumerate(tips)]
        w = fuse(n, o, vox=.0013, smooth=4, dents=5, dent=.0016); of = V((s * .0052, .0010, -.0062)); return [fine(w, 2.0), sweep(n + 'b', [a[1] * .75 + a[2] * .25 + of, a[1] * .2 + a[2] * .8 + of, a[2] * .4 + a[3] * .6 + of * .9], [.0070, .0122, .0060], C(WHITE_), flat=.66, dents=2)]
    P['armL'] = ((-.034, .004, .122), wing('wL', [(-.0320, .006, .1220), (-.0560, .006, .1090), (-.0620, -.006, .0900), (-.0490, -.022, .0790)], [(.014, -.010, .002), (.013, -.012, -.006), (.008, -.012, -.012)], -1))
    P['armR'] = ((.034, .004, .122), wing('wR', [(.0320, .006, .1220), (.0550, .000, .1130), (.0700, -.012, .1230), (.0770, -.022, .1420)], [(-.006, -.006, .020), (.005, -.006, .023), (.015, -.004, .018)], 1))
    # the boots: rubber, spotless
    pts = []; cz = .1250
    for t in (-1.36, -1.1, -.7, -.35, 0, .35, .7, 1.1, 1.36): a = PI * .5 + t * PI * .72; d = V((math.cos(a), math.sin(a), 0)); q, n = SB.ray(d * .1 + V((0, -.004, cz + .008 + .004 * math.sin(a))), -d); pts.append(q + n * .0016)
    BL = [V((-.0125, -.0530, .1080)), V((.0110, -.0545, .1035))]; lo_, hi_ = (BL[1], BL[0]) if pts[0].x > 0 else (BL[0], BL[1]); bt = [roll('cd', [lo_ + V((0, .004, .001))] + pts + [hi_ + V((0, .004, .001))], .0019, C('#5A3520'), per=3)]
    for i, (t, yaw) in enumerate(((BL[0], -.75), (BL[1], .55))):
        k = [bend(fuse(f'wb{i}', [sweep('w1', [(0, 0, 0), (0, .0005, -.013), (0, 0, -.022)], [.0088, .0080, .0086], C(BOOT, .5)), sweep('w2', [(0, .001, -.0235), (0, -.009, -.0250), (0, -.0150, -.0252)], [.0085, .0078, .0068], C(BOOT, .5))], vox=.0011, smooth=4, dents=3, dent=.0010), lambda c: V((c.x, c.y, min(c.z, .0004 + (c.z - .0004) * .05)) if c.z > .0004 else c)), ring(f'wr{i}', (0, 0, .0010), .0078, .0024, C('#F2D06A', .5), n=10), ell(f'wh{i}', (0, 0, .0006), (.0072, .0072, .0012), C('#4A3420'), sub=2, dents=0), ell(f'ws{i}', (0, -.0070, -.0318), (.0092, .0172, .0030), C('#F2EBDA'), sub=3, dents=0, power=.8)]
        bt += move(k, t, (.16 - .1 * i, .08 - .2 * i, yaw), .82)
    P['boots'] = ((0, -.010, .134), bt)
    return person('bram', P, tris=8000, parents={'bill': 'head'})


def otto():
    C = clay; R1, R2, FACE, NOSE, GILL, GILL2, LEATH, LD, SAND, WET, BRASS = '#A9502F', '#8A3D26', '#D9845A', '#C95F42', '#E0412F', '#F4775A', '#8F6038', '#6B4427', '#DDB880', '#BC9360', '#D9A441'
    lean = lambda z: .008 - .016 * (max(0, z) / .1) ** 1.6 + .003 * math.sin(z * 60); P = {}; r = random.Random(3)
    # body: fat rings, thicker where he lifts from
    prof = [(0, .0)]; edges = []; z = 0; n = 9
    for i in range(n):
        h = .0125 - .0004 * i; R_ = .0325 + .0045 * math.sin(PI * (i + .8) / n) - .0060 * (i / n) ** 2; prof += [(R_ * .87, z + .0006), (R_ * .985, z + h * .26), (R_ * 1.01, z + h * .60), (R_ * .88, z + h - .0006)]; edges.append(z); z += h
    prof += [(0, z + .002)]; tor = lathe('tor', prof, C(R1), seg=40, per=3, dents=9, dent=.0016, lump=.0010); tor.data.materials.append(C(R2))
    for f in tor.data.polygons: k = sum(1 for e in edges if f.center.z > e) - 1; f.material_index = 1 if k % 2 else 0
    bend(tor, lambda c: V((c.x + .0018 * math.sin(c.z * 55), c.y * .94 + lean(c.z), c.z))); S = Surf(tor); body = [fine(tor, 1.8)]
    # leather apron, straps up over the back
    rows = []; rad = lambda z_: .0355 + .0045 * math.sin(PI * (z_ / .105 * .9 + .09)) - .0060 * (z_ / .105) ** 2
    for i in range(9):
        t = i / 8; w = 1.00 if t < .56 else .60 - .12 * (t - .56); row = []
        for j in range(13): u = -1 + 2 * j / 12; a = u * w; zz = .008 + .072 * t; e = .0014 + .0010 * math.sin(u * 9 + t * 4) - (.0045 if i in (0, 8) or j in (0, 12) else 0); row.append(V((math.sin(a) * (rad(zz) + e), lean(zz) - math.cos(a) * (rad(zz) + e) * .95, zz)))
        rows.append(row)
    bm = _grid('ap', rows, C(LEATH)); _orient(bm, (0, -1, 0)); ap = keep(K._finish('apron', bm, C(LEATH), dents=5, dent=.0012, lump=.0006)); SA = Surf(tor, ap); body.append(ap)
    body.append(ring('belt', (0, lean(.0505) - .0004, .0505), (rad(.05) - .0016, (rad(.05) - .0004) * .94), .0036, C(LD), n=14, wob=.0008, dents=3)); fr = lambda x, z_: SA.ray((x, -.2, z_), (0, 1, 0))[0]
    body.append(ribbon('pok', SA, [fr(-.013, .0295), fr(.001, .0285), fr(.015, .0295)], .0175, C('#A06D41'), lift=.0024, per=3, across=5)); body.append(hoop('buc', V((.002, lean(.05) - rad(.05) * .95 - .0044, .0505)), (.0050, .0044), .0015, C(BRASS, .6), rot=(PI / 2, 0, 0), n=10))
    for i in range(7): x = -.0125 + i * .0043; body.append(roll(f'sti{i}', [fr(x, .0365) + V((0, -.0030, 0)), fr(x + .0022, .0367) + V((0, -.0030, 0))], .0008, C('#E8D3A8'), seg=4, per=1))
    for i, (x, zz, rr) in enumerate(((.017, .064, .0052), (-.012, .070, .0040), (-.019, .022, .0058), (.009, .018, .0038))): body.append(gem(f'du{i}', SA, fr(x, zz), lambda a, rr=rr, i=i: rr * (1 + .25 * math.sin(a * 3 + i)), C('#CDBFA6'), lift=.0007, seg=10, rings=1, sink=.0002))
    P['body'] = (None, body)
    # his front step: a ring of sand and the coil he left this morning
    m = lathe('mound', [(.030, .003), (.034, .010), (.041, .0145), (.050, .0110), (.061, .0040), (.068, .0014), (.068, .0002), (.030, .0002)], C(SAND), seg=44, dents=14, dent=.0028, dr=.013, lump=.0022, freq=60); hole = lathe('hole', [(0, .0030), (.030, .0034), (.0355, .0085)], C('#7A5A3A'), seg=24, dents=0)
    pts = []; cx, cy = .049, -.030
    for i in range(46): t = i / 45; a = t * 23; q = (.0140 * (1 - t) ** .6 + .0022) * (1 + .28 * math.sin(a * .37 + 1)); pts.append((cx + q * math.cos(a) + .0018 * math.sin(a * .23), cy + q * math.sin(a), .0070 + .0170 * t + .0022 * math.sin(a * 1.7)))
    m2 = keep(sweep('cast', pts, [.0031 + .0004 * math.sin(i) for i in range(46)], C('#CFA974'), seg=6, per=2, dents=0, lump=.0006, freq=120))
    P['mound'] = ((0, 0, 0), [m, hole, m2] + [ell(f'pb{i}', (x, y, .004), (q, q * .8, q * .6), C(c), sub=2, dents=0) for i, (x, y, q, c) in enumerate(((-.058, .012, .0060, '#7C7F86'), (.055, .022, .0048, '#A9937A'), (.020, -.058, .0042, '#8E9096')))])
    # head
    H = V((0, -.0125, .1330)); neck = (0, -.006, .106)
    prof = [(0, -.034), (.0255, -.034), (.0290, -.030), (.0300, -.0250), (.0268, -.0212), (.0305, -.0170), (.0318, -.0060), (.0314, .0060), (.0298, .0150), (.0262, .0225), (.0195, .0290), (.0105, .0330), (0, .0342)]
    skin = lathe('skull', prof, C(FACE), loc=H, seg=44, per=5, dents=7, dent=.0012, dr=.012); bend(skin, lambda c: V((c.x * 1.02, H.y + (c.y - H.y) * .95 - .0030 * max(0, 1 - abs(c.z - H.z + .010) / .02) * (c.y < H.y), c.z))); F = FF = Surf(skin); head = [fine(skin, 2.0)]; f_ = lambda x, z_: FF.ray((x, -.2, H.z + z_), (0, 1, 0))[0]
    head.append(ell('nose', f_(0, -.0035) + V((0, -.0030, 0)), (.0086, .0078, .0070), C(NOSE), dents=1, dent=.0006, sub=4))
    for s in (-1, 1): head.append(ell(f'ck{s}', f_(s * .0195, -.0105) + V((0, .0008, 0)), (.0068, .0034, .0052), C('#E8785A'), rot=(0, 0, s * .6), sub=3, dents=0))
    # goggles pushed up
    st = [H + V((.0318 * math.cos(a), .0300 * math.sin(a), .0215 - .0060 * math.sin(a))) for a in [k * PI / 8 for k in range(16)]]; head.append(keep(ribbon('strap', F, st, .0062, C(LD), closed=True, per=2, lift=.0022, across=4)))
    for s in (-1, 1):
        q, nn = F.ray(H + V((s * .0120, -.2, .0262)), (0, 1, 0)); nn = (nn + V((0, -.25, .10))).normalized(); rt = tuple(V((0, 0, 1)).rotation_difference(nn).to_euler()); head += [keep(lathe(f'gg{s}', [(.0104, -.003), (.0112, .0020), (.0108, .0060), (.0090, .0068), (.0084, .0050)], C(BRASS, .5), loc=q, rot=rt, seg=18, per=1, dents=0)), keep(ell(f'gl{s}', q + nn * .0042, (.0090, .0090, .0026), C('#4F8F98', .9), rot=rt, sub=2, dents=0))]; head.append(roll(f'gs{s}', [q + nn * .0058 + V((-.0035, 0, .0040)), q + nn * .0066 + V((-.0008, 0, .0050))], .0010, C('#E8F4F2', .9), seg=5, per=1))
    # feathery gills, worn like a scarf
    g = []; GS = Surf(tor, skin)
    for i in range(12):
        a = 2 * PI * i / 12 + r.uniform(-.1, .1); d = V((math.cos(a), math.sin(a), 0)); b = V((0, -.0070, .1035)) + V((d.x * .0255, d.y * .0245, r.uniform(-.002, .002))); L = r.uniform(.0170, .0225); sd = V((-d.y, d.x, 0)); dn = V((0, 0, -1))
        for j, (u, v, k) in enumerate(((-.62, .30, .85), (-.10, .72, .98), (.22, .20, 1.05), (.62, .55, .88))): e = (d * 1.0 + sd * u + dn * v).normalized(); g.append(roll(f'g{i}{j}', [b, b + e * L * k * .55 + d * .0015, b + e * L * k + dn * .0025], [.0038, .0044, .0024], C(GILL if j % 2 == 0 else GILL2, .3), seg=5, per=1))
    head_g = ring('gr', (0, -.0070, .1040), (.0235, .0225), .0070, C(GILL, .3), n=14, dents=3); P['gills'] = ((0, -.007, .108), g + [head_g])
    # small shy eyes
    E = [f_(s * .0128, .0062) + V((0, .0030, 0)) for s in (-1, 1)]; er = .0070; op, sh_ = [], []
    for s, e in zip((-1, 1), E): op += ball_eye(f'e{s}', e, er, look=(-s * .05, -1, .06), pupil=.66, lid=NOSE, lidup=(s * .34, .16, 1), lida=1.06, sq=(1, .9, 1.08), sparkr=.24); sh_ += shut_eye(f'e{s}', e, er, NOSE, sag=.30, sq=(1, .9, 1.08), th=.0013)
    ec = tuple(H + V((0, -.028, .006))); P['eyes_open'] = (ec, op); P['eyes_shut'] = (ec, sh_)
    for s, nme in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; P[nme] = (tuple(e + V((0, -.004, .010))), [brow(f'br{s}', [e + V((-s * .0070, -.0050, .0128)), e + V((0, -.0052, .0116)), e + V((s * .0082, -.0016, .0074))], .0030, C(R2), flat=.8)])
    mm = mouths(Face(FF, H + V((0, 0, -.0140)), d=(0, -1, -.02)), .0125, .0125, th=.0017, curl=.36, skew=-.03, lip='#B95A3C')
    for k, v in mm.items(): P[k] = (tuple(H + V((0, -.030, -.0140))), v)
    P['head'] = (neck, head)
    # arms: hands held together, not sure where to put them
    P['armL'] = ((-.030, .000, .0840), [mitt('aL', [(-.0280, .000, .0840), (-.0470, -.008, .0720), (-.0480, -.030, .0600), (-.0270, -.0450, .0585)], [.0100, .0094, .0090, .0088], C(R1), thumb=(.1, .1, 1), curl=(.6, .3, -.3), hand=1.32, dents=5)])
    P['armR'] = ((.030, .000, .0840), [mitt('aR', [(.0280, .000, .0840), (.0480, -.008, .0710), (.0500, -.030, .0610), (.0320, -.0470, .0620)], [.0100, .0094, .0090, .0088], C(R1), thumb=(-.1, .1, 1), curl=(-.6, .3, -.3), hand=1.32, dents=5)])
    wd, ir = C('#B98950'), C('#7F8890', .5); hR = V((.0215, -.0500, .0630)); hL = V((-.0165, -.0480, .0590))
    P['held_mallet'] = (tuple(hR), move([roll('mh', [(0, 0, -.024), (.0006, 0, .006), (0, 0, .034)], [.0042, .0038, .0040], wd, seg=8, per=3), fine(block('mb', (0, 0, .030), (.024, .038, .024), C('#9A6A3E'), tx=.94, ty=.94, dents=6, dent=.0014), 1.4)], hR, (.30, .28, .5)))
    P['held_chisel'] = (tuple(hL), move([roll('ch', [(0, 0, -.006), (0, 0, .010), (0, 0, .022)], [.0040, .0052, .0046], wd, seg=8, per=3), roll('cb', [(0, 0, -.004), (0, 0, -.026), (0, 0, -.036)], [.0030, .0030, .0046], ir, seg=8, per=2, flat=.55), hoop('cf', (0, 0, -.0060), .0042, .0014, C(BRASS, .6), n=10)], hL, (-.35, .30, 0)))
    return person('otto', P, tris=8300, parents={'held_chisel': 'armL'})


ALL = {'sepple': sepple, 'bram': bram, 'otto': otto}
