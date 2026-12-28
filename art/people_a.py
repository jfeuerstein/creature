"""Pell, Wick, Ines."""
from people_kit import *


def pell():
    RED, PALE, CREAM, BLUE, NAVY, TAN, DEEP = '#C4502F', '#F2A67C', '#EFE3CB', '#33659B', '#26456A', '#8A5530', '#9E3A24'
    C = clay; tilt = (math.radians(-15), 0, 0); sh = V((0, .044, .060)); R = Euler(tilt).to_matrix()
    on = lambda p: tuple(R @ V(p) + sh)
    # the teapot she lives in, tilted on her back
    pot = [lathe('pot', [(0, -.050), (.030, -.050), (.050, -.039), (.0665, -.012), (.0685, .015), (.055, .040), (.0385, .051), (.0365, .0555), (.031, .055), (.030, .048), (.020, .040), (0, .038)], C(CREAM, .45), loc=sh, rot=tilt, lump=.0014, dents=9, dent=.0022, dr=.018)]
    S = Surf(pot[0])
    for i, (z, w) in enumerate(((-.006, .0062), (.0165, .0062))): pot.append(ribbon(f'band{i}', S, [on((.075 * math.cos(a), .075 * math.sin(a), z)) for a in [k * PI / 8 for k in range(16)]], w, C(BLUE, .45), per=4, closed=True, lift=.0014, jit=.12))
    for i, a in enumerate((-2.62, -2.2, -.95, -.52, .1, .75, 1.35, 1.95, 2.6)): pot.append(stud(f'dot{i}', S, on((.09 * math.cos(a), .09 * math.sin(a), .0052)), .0036, C(BLUE, .45), flat=.3))
    pot.append(wire('crack', S, [on(p) for p in ((.038, -.044, .046), (.046, -.050, .037), (.045, -.058, .030), (.054, -.058, .022))], .0011, C('#9A7450')))
    pot.append(wire('crack2', S, [on(p) for p in ((.046, -.057, .031), (.040, -.062, .028))], .0008, C('#9A7450')))
    # a lit window
    wd = on((-.053, -.050, .034)); wq, wn = S.near(wd); wr = V((0, 0, 1)).rotation_difference(wn).to_euler()
    pot += [ell('wglow', wq, (.0072, .0072, .0016), glow('#FFC872', 1.6), rot=wr, sub=3), ring('wfr', wq + wn * .0004, .0080, .0022, C(BLUE, .45), rot=wr, n=10), sweep('wbar', [wq + wn * .0014 + wr.to_matrix() @ V((-.007, .0005, 0)), wq + wn * .0018, wq + wn * .0014 + wr.to_matrix() @ V((.007, 0, 0))], .0011, C(BLUE, .45), seg=6), sweep('wbar2', [wq + wn * .0014 + wr.to_matrix() @ V((0, -.007, 0)), wq + wn * .0018, wq + wn * .0014 + wr.to_matrix() @ V((.0004, .007, 0))], .0011, C(BLUE, .45), seg=6)]
    pot.append(fuse('spout', [sweep('sp', [on(p) for p in ((.054, 0, -.014), (.080, 0, -.006), (.091, 0, .018), (.103, 0, .040))], [.0175, .0130, .0098, .0092], C(CREAM, .45)), ring('spr', on((.1035, 0, .0405)), .0072, .0036, C(CREAM, .45), rot=(tilt[0], .5, 0), n=10)], vox=.0014, smooth=3))
    pot.append(ell('spin', on((.1050, 0, .0440)), (.0052, .0052, .002), C('#4A3226'), rot=(tilt[0], .5, 0), sub=3))
    pot.append(sweep('handle', [on(p) for p in ((-.056, 0, .032), (-.084, 0, .038), (-.099, 0, .012), (-.088, 0, -.017), (-.058, 0, -.024))], [.0082, .0072, .0070, .0072, .0085], C(CREAM, .45), dents=3, dent=.0012))
    # lid = roof
    lt = on((0, 0, .0565)); lr = (tilt[0] - .10, .09, 0); LR = Euler(lr).to_matrix(); ln = lambda p: tuple(LR @ V(p) + V(lt))
    lid = [lathe('lid', [(0, .0225), (.012, .0215), (.027, .0130), (.0365, .0035), (.0370, -.0005), (.0330, -.0030), (0, -.004)], C(CREAM, .45), loc=lt, rot=lr, dents=5, dent=.0016), ell('knob', ln((0, 0, .0305)), (.0098, .0098, .0090), C(BLUE, .5), dents=2, dent=.001, lump=.0006)]
    lb = Surf(lid[0]); lid += bite(lid[0], ln((-.0205, -.0335, .003)), (.0085, .0066, .0100), C('#B98455'))[1:]; fine(lid[:2], 1.6)
    lid.append(ribbon('lidband', lb, [ln((.029 * math.cos(a), .029 * math.sin(a), .0125)) for a in [k * PI / 6 for k in range(12)]], .0042, C(BLUE, .45), per=4, closed=True, lift=.0011, jit=.15))
    # body: one skin from the belly up into the eye stalks
    E = [V((-.0245, -.064, .1135)), V((.0245, -.064, .1135))]
    skin = [ell('b0', (0, -.034, .047), (.051, .040, .033), C(RED)), ell('b1', (0, -.052, .052), (.041, .028, .027), C(RED))]
    for s, e in ((-1, E[0]), (1, E[1])): skin += [sweep(f's{s}', [(s * .019, -.045, .064), (s * .0215, -.053, .084), e + V((0, .003, -.012))], [.0115, .0078, .0088], C(RED)), ell(f'sh{s}', (s * .040, -.036, .050), (.017, .017, .015), C(RED))]
    body = [fuse('skin', skin, vox=.0014, smooth=7, dents=9, dent=.0017)]; B = Surf(body[0])
    tag(body, '') if False else None
    tum = sweep('tummy', [(0, .000, .040), (.004, .030, .044), (.012, .052, .060), (.004, .060, .078), (-.008, .052, .086)], [.026, .025, .021, .015, .008], C('#E9A98E'), dents=5); body.append(tag(tum, 'under')[0] if isinstance(tag(tum, 'under'), list) else tum)
    face = Face(B, (0, -.055, .0405), d=(0, -1, -.05))
    chin = lens('chin', face, lambda t: .0125 * (1 - abs(t) ** 3) ** .7 - .0015 * math.cos(t * 3), lambda t: -.0185 * (1 - t * t) ** .55, -.0345, .0345, C(PALE), lift=.0032, sink=.0010, nx=26, ny=10, k=5); body.append(chin)
    B2 = Surf(body[0], chin)
    for s in (-1, 1): body.append(ell(f'cheek{s}', B2.ray((s * .0300, -.2, .0475), (0, 1, 0))[0] + V((0, .0012, 0)), (.0088, .0044, .0066), C('#F08A74'), rot=(0, 0, s * .55), sub=3, dents=0))
    # freckles and a paler brow spot, two tones of shell
    for i, (x, z) in enumerate(((-.012, .0665), (-.004, .0700), (.006, .0668), (.014, .0690), (.040, .058), (-.041, .060), (.036, .0665), (-.034, .0680))): body.append(stud(f'fr{i}', B, (x, -.09, z), .0026 - .0004 * (i % 3), C(DEEP), d=(0, 1, 0), flat=.4))
    # cap
    cc = (.001, -.056, .0775); CR = (.04, .12, 0)
    body += [lathe('cap', [(0, -.006), (.0165, -.006), (.0170, .000), (.0225, .0065), (.0205, .0118), (.010, .0138), (0, .014)], C(NAVY), loc=cc, rot=CR, seg=24, dents=3), ribbon('capb', Surf(lathe('tmp', [(0, -.006), (.0166, -.006), (.0172, .000), (.0185, .003)], C(NAVY), loc=cc, rot=CR, seg=20)), [V(cc) + Euler(CR).to_matrix() @ V((.02 * math.cos(a), .02 * math.sin(a), -.0005)) for a in [k * PI / 6 for k in range(12)]], .0045, C(BLUE), closed=True, per=3, lift=.001)]
    body.append(ell('peak', (.0010, -.0745, .0705), (.0160, .0105, .0028), C(NAVY, .4), rot=(.42, .12, 0), sub=3, dents=1)); body.append(ell('badge', (.0002, -.0785, .0835), (.0048, .0024, .0052), C('#E3B34A', .6), rot=(.1, 0, 0), sub=3, dents=0))
    # satchel
    st = ribbon('strap', B, [(-.036, -.030, .078), (-.030, -.070, .066), (-.040, -.075, .050), (-.047, -.060, .030)], .0062, C(TAN), lift=.0018)
    bg = [ell('bag', (0, 0, 0), (.0205, .0105, .0160), C(TAN), power=.6, dents=4), ell('flap', (0, -.0045, .0062), (.0212, .0098, .0098), C('#A9703F'), rot=(.2, 0, 0), power=.62, dents=2), ell('buck', (0, -.0142, -.0010), (.0036, .0022, .0040), C('#E3B34A', .6), sub=3)]
    for i, (x, rz, h, col) in enumerate(((-.008, .20, .0185, '#F7F2E4'), (.003, -.12, .0225, '#EFE0BF'), (.011, .26, .0170, '#F7F2E4'))): bg.append(ell(f'let{i}', (x, .001 + i * .0022, h), (.0088, .0014, .0085), C(col), rot=(.06, rz, .05), power=.4, sub=3, dents=0, lump=.0003))
    bg.append(ell('stamp', (.0062, .0002, .0280), (.0022, .0010, .0024), C('#C65D3C'), rot=(0, .1, 0), power=.5, sub=2))
    body += move(bg, (.0540, -.0570, .0215), (0, .10, .42), 1.12)
    # claws, one much larger
    def claw(s, k, base, el, hand, yaw, pitch, roll=0):
        h = V(hand); CM = Euler((pitch, 0, yaw)).to_matrix() @ Euler((0, roll, 0)).to_matrix(); ce = tuple(CM.to_euler()); q = lambda p: tuple(h + CM @ (V((s * p[0], p[1], p[2])) * k))
        a = [sweep(f'a{s}', [base, el, hand], [.0105 * k ** .5, .0108 * k ** .5, .0095 * k], C(RED)), ell(f'p{s}', q((0, -.016, .003)), (.0205 * k, .0235 * k, .0180 * k), C(RED), rot=ce),
             sweep(f't{s}', [q((.003, -.030, .010)), q((.001, -.044, .024)), q((-.006, -.058, .024))], [.0125 * k, .0100 * k, .0042 * k], C(RED))]
        f = sweep(f'f{s}', [q((.002, -.026, -.005)), q((.004, -.044, -.010)), q((-.004, -.058, -.001))], [.0110 * k, .0088 * k, .0040 * k], C(PALE), dents=1)
        a = fuse(f'claw{s}', a, vox=.0013, smooth=5, dents=5, dent=.0015); return [a, f] + [stud(f'cs{s}{i}', Surf(a), q(p), .0028 * k, C(DEEP), flat=.4) for i, p in enumerate(((.010, -.012, .022), (.016, -.020, .012), (.004, -.020, .022)))]
    P = {'body': (None, body), 'pot': (tuple(sh), tag(pot, 'over')), 'lid': (lt, tag(lid, 'over'))}
    P['armL'] = ((-.040, -.048, .044), claw(-1, 1.36, (-.040, -.048, .043), (-.066, -.062, .036), (-.078, -.076, .034), .30, -.55, -.75))
    P['armR'] = ((.042, -.046, .050), claw(1, .86, (.040, -.046, .049), (.070, -.054, .058), (.082, -.060, .074), -.30, -1.0, .7))
    for s, n in ((-1, 'legsL'), (1, 'legsR')):
        L = []
        for i, (ay, ln_, fy) in enumerate(((-.034, 1.0, -.016), (-.010, 1.08, .000), (.014, .95, .016))):
            x0 = .036; L.append(sweep(f'leg{s}{i}', [(s * x0, ay - .006, .034), (s * (x0 + .026 * ln_), ay + fy * .4, .047), (s * (x0 + .046 * ln_), ay + fy * .8, .024), (s * (x0 + .056 * ln_), ay + fy, .003)], [.0098, .0088, .0066, .0030], C(RED if i != 1 else '#B5452A'), dents=2)); L.append(ell(f'knee{s}{i}', (s * (x0 + .028 * ln_), ay + fy * .45, .0475), (.0085, .0085, .0070), C(RED), sub=3))
        P[n] = ((s * .036, -.010, .036), L)
    # eyes
    op, sh_, r = [], [], .0172
    for s, e in ((-1, E[0]), (1, E[1])):
        op += ball_eye(f'e{s}', e, r, look=(-s * .16, -1, .02), pupil=.50, lid=RED, lidup=(s * .10, .10, 1), lida=1.12); sh_ += shut_eye(f'e{s}', e, r, RED, sag=.30)
    P['eyes_open'] = ((0, -.060, .100), op); P['eyes_shut'] = ((0, -.060, .100), sh_)
    # worried inside, proud outside
    for s, n in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; P[n] = (tuple(e + V((0, -.010, .014))), [brow(f'br{s}', [e + V(p) for p in ((s * .0190, -.0070, .0085), (s * .0105, -.0135, .0135), (0, -.0140, .0180), (-s * .0110, -.0105, .0205))], .0050, C(DEEP))])
    m = mouths(Face(B2, (0, -.058, .0412), d=(0, -1, -.02)), .0190, .0185, th=.0021, curl=.36, skew=.05, lip='#CF6A48')
    for k, v in m.items(): P[k] = ((0, -.080, .0385), v)
    # parcel balanced on the roof
    pt = V(ln((0, 0, .040))); K1 = block('box', (0, 0, 0), (.040, .032, .026), C('#C79A62'), tx=.95, ty=.95, dents=5); SB = Surf(K1); st_ = C('#EFE3CB')
    pc = [K1, ribbon('s1', SB, [(0, -.03, .002), (0, -.02, .013), (0, -.02, .024), (0, 0, .030), (0, .02, .024), (0, .02, .013), (0, .03, .002)], .0030, st_, per=4), ribbon('s2', SB, [(-.03, 0, .002), (-.03, 0, .013), (-.022, 0, .025), (0, 0, .030), (.022, 0, .025), (.03, 0, .013), (.03, 0, .002)], .0030, st_, per=4), sweep('bow1', [(0, 0, .027), (-.008, -.003, .034), (-.012, 0, .029), (0, 0, .027)], .0016, st_, seg=8), sweep('bow2', [(0, 0, .027), (.008, -.002, .035), (.013, .002, .030), (0, 0, .027)], .0016, st_, seg=8), stud('stp', SB, (.012, -.02, .019), (.0045, .0050), C('#C65D3C'), flat=.2)]
    P['held_parcel'] = (tuple(pt), move(pc, pt + V((0, 0, -.0045)), (-.12, .10, .35)))
    return person('pell', P, tris=8000, face='body', parents={'held_parcel': 'lid'})


def bell(name, z0, z1, r0, r1, mat, sway, waist=.0, thick=.004, sq=.92, ruck=.0022, folds=7, seed=3, top=.6, **k):
    """a coat or skirt: open bell with a turned hem and soft folds, leaning with sway(z) -> y"""
    r = random.Random(seed); ph = [r.uniform(0, 6) for _ in range(3)]
    prof = [(0, z0 + thick * 2.2), (r0 * .80, z0 + thick * 1.6), (r0 * .95, z0 + .0002), (r0 * 1.02, z0 + thick * .5), (r0 * 1.0, z0 + thick * 1.8)]
    for t in (.22, .42, .62, .8, .93): prof.append((r0 + (r1 - r0) * t ** top - waist * math.sin(PI * t), z0 + (z1 - z0) * t))
    prof += [(r1 * .72, z1 + .002), (0, z1 + .003)]
    k.setdefault('dents', 8); k.setdefault('dent', .0020); k.setdefault('dr', .015); o = lathe(name, prof, mat, seg=48, **k)
    def f(c):
        t = max(0, min(1, (c.z - z0) / (z1 - z0))); a = math.atan2(c.y, c.x); w = ruck * (1 - t) ** 1.3 * (math.sin(a * folds + ph[0]) + .5 * math.sin(a * (folds // 2) + ph[1])); L = math.hypot(c.x, c.y); g = 1 + (w / r0 if L > r0 * .5 else 0)
        return V((c.x * g, c.y * g * sq + sway(c.z), c.z + (.0012 * math.sin(a * 3 + ph[2]) * (1 - t) if L > r0 * .5 else 0)))
    return bend(o, f)


def wick():
    C = clay; OIL, OILD, SHELL, SHELL2, UNDER, HAIR, BRASS, DEEP = '#EDB62C', '#D79A1E', '#B8492F', '#C9603F', '#E9A27A', '#F6F0E2', '#D9A441', '#8E3524'
    sway = lambda z: .010 - .030 * max(0, z / .13) ** 2.2
    coat = bell('coat', .016, .128, .0500, .0300, C(OIL, .35), sway, folds=6, ruck=.0030, dents=12, top=.75); S = Surf(coat)
    # the hump of an old back
    body = [coat]
    front = [(0, -.2, z) for z in (.018, .040, .064, .088, .108, .120)]; fp = [S.ray((.006 + .004 * math.sin(i), -.2, p[2]), (0, 1, 0))[0] for i, p in enumerate(front)]
    body.append(ribbon('placket', S, fp, .0125, C(OILD, .35), lift=.0024, per=4))
    S2 = Surf(coat, body[-1])
    for i, z in enumerate((.034, .058, .082, .104)): body.append(roll(f'tog{i}', [S2.ray((.0055 + d, -.2, z + d * .25), (0, 1, 0))[0] + V((0, -.0018, 0)) for d in (-.0068, 0, .0068)], [.0024, .0035, .0024], C('#5A3520', .4), seg=8))
    for s in (-1, 1):
        q, n = S.ray((s * .030, -.2, .047), (0, 1, 0)); body.append(ribbon(f'pk{s}', S, [q + V((-s * .012, 0, .001)), q, q + V((s * .013, 0, -.002))], .0085, C(OILD, .35), lift=.0024, per=3))
    body.append(ribbon('hem', S, [(.062 * math.cos(a), .058 * math.sin(a), .0245) for a in [k * PI / 8 for k in range(16)]], .0030, C(OILD, .35), closed=True, per=3, lift=.0012, across=4))
    body.append(ring('collar', (0, sway(.126) - .002, .1265), (.0275, .0255), .0085, C('#8A5A34'), rot=(.28, 0, 0), n=14, wob=.0012, dents=4))
    # small tired legs under the hem
    for i, (x, y, k) in enumerate(((-.030, -.030, 1), (-.012, -.040, 1.05), (.013, -.040, .95), (.031, -.028, 1.05), (-.040, .004, .9), (.041, .006, .95))):
        d = V((x, y, 0)).normalized(); body.append(sweep(f'lg{i}', [(x, y, .024), (x + d.x * .010, y + d.y * .010, .017), (x + d.x * .017, y + d.y * .017, .004)], [.0080 * k, .0074 * k, .0044 * k], C(SHELL if i % 2 else SHELL2), seg=12, per=5, dents=1))
    P = {'body': (None, body)}
    # tail, dragged behind
    t = []; path = [(0, .030, .034), (.002, .052, .030), (.006, .070, .024), (.012, .086, .019), (.018, .100, .015)]
    for i, p in enumerate(path): r = .0225 - i * .0021; t.append(ell(f'tl{i}', p, (r * 1.18, r * .80, r), C(SHELL if i % 2 == 0 else SHELL2), rot=(-.45 + i * .16, 0, -.10 * i), sub=3, dents=2)); t.append(ell(f'tk{i}', V(p) + V((0, .004, -r * .3)), (r * 1.28, r * .40, r * .55), C(DEEP), rot=(-.45 + i * .16, 0, -.10 * i), sub=3, dents=0)) if i in (1, 3) else None
    for i, a in enumerate((-1.05, -.52, 0, .50, 1.02)): d = V((math.sin(a + .2), math.cos(a + .2), 0)); c = V((.020, .110, .012)) + d * .016; t.append(ell(f'fan{i}', c, (.0100, .0175, .0040), C(SHELL2 if i % 2 else SHELL), rot=(.12, 0, -(a + .2)), sub=3, dents=1, dent=.001))
    P['tail'] = ((0, .030, .034), t)
    # head: a long kind carapace, chin on chest
    H = V((0, -.036, .148)); neck = (0, -.016, .128)
    skin = fuse('skull', [ell('h0', H, (.0310, .0340, .0275), C(SHELL)), ell('h1', H + V((0, -.031, -.0145)), (.0215, .0215, .0135), C(SHELL)), ell('h2', H + V((0, -.046, -.0150)), (.0125, .0120, .0090), C(SHELL)), ell('nk', (0, -.016, .130), (.020, .020, .016), C(SHELL))] + [ell(f'jw{s}', H + V((s * .019, -.024, -.014)), (.013, .016, .012), C(SHELL)) for s in (-1, 1)], vox=.0012, smooth=6, dents=8, dent=.0013)
    F = Surf(skin); head = [fine(skin, 1.5)]
    chin = ell('chin', H + V((0, -.0350, -.0265)), (.0205, .0205, .0135), C(UNDER), rot=(-.20, 0, 0), dents=2); head.append(chin)
    head.append(ell('nose', H + V((0, -.0575, -.0105)), (.0070, .0060, .0056), C('#D9714E', .3), sub=3, dents=0))
    # hat
    hc = H + V((0, .006, .0215)); hr = (-.20, .06, 0)
    hat = lathe('hat', [(0, -.004), (.0330, -.005), (.0420, -.0075), (.0515, -.0110), (.0530, -.0095), (.0500, -.0060), (.0405, -.0010), (.0345, .0050), (.0325, .0160), (.0270, .0280), (.0150, .0365), (0, .0385)], C(OIL, .35), seg=48, dents=9, dent=.0018, dr=.014)
    def brim(c):
        L = math.hypot(c.x, c.y); a = math.atan2(c.y, c.x); q = max(0, (L - .033) / .020); b = math.sin(a)       # b = 1 behind, -1 in front
        k = 1 + q * (.52 * max(0, b) ** 1.5 - .16 * max(0, -b)); return V((c.x * (1 + q * .02), c.y * k * 1.04, c.z + q * (-.016 * max(0, b) + .0115 * max(0, -b) ** 1.2) + q * .0018 * math.sin(a * 5 + 1)))
    bend(hat, brim); HM = Matrix.Translation(hc) @ Euler(hr).to_matrix().to_4x4(); move(hat, hc, hr); HS = Surf(hat); hp = lambda p: HM @ V(p); head.append(fine(hat, 1.35))
    head.append(ribbon('hband', HS, [hp((.036 * math.cos(a), .036 * math.sin(a), .0085)) for a in [k * PI / 7 for k in range(14)]], .0068, C('#7A4B2C'), closed=True, per=3, lift=.0028, sink=.0012))
    for i, a in enumerate((-2.4, -1.2, .3)): head.append(ribbon(f'seam{i}', HS, [hp((.040 * math.cos(a) * k, .040 * math.sin(a) * k, z)) for k, z in ((1, .013), (.85, .026), (.3, .040), (0, .044))], .0030, C(OILD, .35), per=3, lift=.0010, across=4))
    P['page'] = (tuple(hp((.024, -.026, .010))), ([block('pg', hp((.0228, -.0268, .0060)), (.0125, .0022, .0155), C('#F7F1DF'), rot=(-.12, .22, .62), cuts=1, dents=0, lump=.0004), block('pg2', hp((.0185, -.0292, .0060)), (.0080, .0020, .0120), C('#E9DDC0'), rot=(-.12, .02, .58), cuts=1, dents=0, lump=.0004)]))
    # barnacles he has stopped noticing
    head += sum([barnacle(f'bh{i}', F, H + V(p), r) for i, (p, r) in enumerate((((-.026, -.020, -.006), .0044), ((-.029, -.012, -.011), .0032), ((.027, -.018, -.010), .0036)))], [])
    # spectacles and eyes
    E = [H + V((s * .0142, -.0340, .0068)) for s in (-1, 1)]; r = .0122; br = C(BRASS, .7)
    for s, e in zip((-1, 1), E):
        g = e + V((0, -.0112, -.0044)); head.append(hoop(f'sp{s}', g, .0134, .0018, br, rot=(PI / 2 - .10, 0, s * .16))); head.append(roll(f'arm_{s}', [g + V((s * .0128, .001, .002)), g + V((s * .0165, .012, .005)), g + V((s * .0172, .028, .006))], .0014, br, seg=6))
    head.append(roll('bridge', [E[0] + V((.0112, -.0115, -.0010)), H + V((0, -.0475, .0060)), E[1] + V((-.0112, -.0115, -.0010))], .0016, br))
    op = []; sh_ = []
    for s, e in zip((-1, 1), E):
        op += ball_eye(f'e{s}', e, r, look=(-s * .12, -1, .02), pupil=.46, iris='#8A6232', irisr=.72, lid=SHELL2, lidup=(s * .34, .10, 1), lida=1.18, low=SHELL2, lowa=.66); sh_ += shut_eye(f'e{s}', e, r, SHELL2, sag=.26, th=.0013)
    P['eyes_open'] = (tuple(H + V((0, -.036, .007))), op); P['eyes_shut'] = (tuple(H + V((0, -.036, .007))), sh_)
    # brows like tufts of weed
    for s, n in ((-1, 'browL'), (1, 'browR')):
        e = E[(s + 1) // 2] + V((0, -.0085, .0136)); P[n] = (tuple(e), [fuse(f'br{s}', [sweep(f'b{s}{i}', [e + V((s * x, 0, z)), e + V((s * (x + .006), -.0032, z + .0018)), e + V((s * (x + .0125), .0005, z - .0030 - i * .0005))], [.0030, .0034, .0014], C(HAIR), seg=10, per=4) for i, (x, z) in enumerate(((-.0092, .0062), (-.0044, .0044), (.0010, .0012)))], vox=.0009, smooth=2, dents=0, lump=.0004)])
    # moustache and the two long feelers
    for s in (-1, 1):
        for i, (dx, dz, ln) in enumerate(((.0125, -.0030, 1), (.0105, -.0070, .85))): b = H + V((s * .0040, -.0545, -.0160)); head.append(sweep(f'mo{s}{i}', [b, b + V((s * dx * .55, -.0042, dz * .2)), b + V((s * dx * 1.25 * ln, .0020, dz * .9)), b + V((s * dx * 1.75 * ln, .0085, dz * 1.05 - .001))], [.0040, .0044, .0032, .0013], C(HAIR), seg=10, per=5, dents=1))
        b = H + V((s * .0150, -.0480, -.0150)); pts = [b, b + V((s * .016, -.013, .006)), b + V((s * .033, -.013, .002)), b + V((s * .047, -.007, -.013)), b + V((s * .053, -.001, -.033)), b + V((s * .058, .002, -.052)), b + V((s * .069, .001, -.062)), b + V((s * .079, -.001, -.056))]
        P['feelR' if s > 0 else 'feelL'] = (tuple(b), [roll(f'fl{s}', [p + V((0, 0, .005 * (s > 0) * (i > 2))) for i, p in enumerate(pts)], [.0026, .0036, .0038, .0036, .0033, .0029, .0025, .0019], C(HAIR), seg=8, per=3, lump=.0003)])
    FM = Surf(skin, chin); m = mouths(Face(FM, H + V((0, -.046, -.0290)), d=(0, -1, -.05), up=(0, 0, 1)), .0125, .0130, th=.0016, curl=.30, skew=-.04, lip='#C97955')
    for k, v in m.items(): P[k] = (tuple(H + V((0, -.052, -.029))), v)
    # claws: enormous, kept low and still. the right one grew back smaller
    def claw(s, k, sh, el, wr, yaw, pitch, roll):
        h = V(wr); M = Euler((pitch, 0, yaw)).to_matrix() @ Euler((0, roll, 0)).to_matrix(); ce = tuple(M.to_euler()); q = lambda p: tuple(h + M @ (V((s * p[0], p[1], p[2])) * k)); c1, c2 = C(SHELL), C(SHELL2)
        o = [sweep(f'sl{s}', [sh, el, h], [.0155, .0158, .0165], C(OIL, .35), seg=20, dents=5), ring(f'cu{s}', h + M @ V((0, -.001, 0)), .0140, .0058, C(OILD, .35), rot=tuple((M @ Euler((PI / 2, 0, 0)).to_matrix()).to_euler()), n=10, dents=2)]
        a = fuse(f'cl{s}', [sweep(f'w{s}', [q((0, -.001, 0)), q((0, -.014, 0))], .0095 * k, c1), ell(f'p{s}', q((.001, -.030, .001)), (.0170 * k, .0245 * k, .0215 * k), c1, rot=ce), sweep(f'th{s}', [q((0, -.042, .010)), q((0, -.060, .018)), q((0, -.077, .015)), q((0, -.086, .008))], [.0135 * k, .0118 * k, .0085 * k, .0040 * k], c1), ell(f'kn{s}', q((0, -.022, .018)), (.010 * k, .012 * k, .008 * k), c1, rot=ce)], vox=.0014, smooth=6, dents=8, dent=.0018, dr=.014)
        dabs(a, [(q((.004, -.083, .011)), .012 * k)], C('#E3B08A')); f = sweep(f'fi{s}', [q((0, -.036, -.012)), q((0, -.054, -.0165)), q((0, -.070, -.010)), q((0, -.078, -.002))], [.0105 * k, .0098 * k, .0070 * k, .0036 * k], C(UNDER), dents=2); A = Surf(a); o += [a, f]
        for i in range(3): o.append(keep(ell(f'to{s}{i}', q((0, -.050 - i * .009, .004 + i * .0012)), (.0030 * k, .0032 * k, .0036 * k), C(HAIR), sub=1, dents=0)))
        return o, A, q
    aL, AL, qL = claw(-1, 1.12, (-.027, -.008, .112), (-.050, -.018, .092), (-.0610, -.034, .0800), .20, .66, 1.05)
    aL += sum([barnacle(f'bc{i}', AL, qL(p), rr) for i, (p, rr) in enumerate((((.016, -.020, .008), .0054), ((.016, -.030, .014), .0042), ((.017, -.031, .003), .0036), ((.014, -.022, .018), .0030), ((.016, -.012, .000), .0033)))], [])
    aR, AR, qR = claw(1, .80, (.027, -.008, .112), (.050, -.020, .092), (.0590, -.040, .0800), -.25, .50, -.95)
    P['armL'] = ((-.027, -.008, .112), aL); P['armR'] = ((.027, -.008, .112), aR)
    # the saucepan lid and the wooden spoon
    ld = V(qL((0, -.062, .001))); st = C('#8C9AA0', .55)
    lid = [lathe('pan', [(0, -.001), (.030, -.0035), (.0365, -.0045), (.0375, -.0015), (.0350, .0010), (.022, .0065), (0, .0085)], st, seg=36, dents=8, dent=.0022, dr=.012), ell('pk', (0, 0, .0165), (.0062, .0062, .0046), C('#3A2F2A', .4), sub=3), sweep('pks', [(0, 0, .006), (0, 0, .014)], .0030, st, seg=8), ring('prm', (0, 0, -.0025), .0368, .0018, C('#6F7C82', .55), n=20)]
    P['held_lid'] = (tuple(ld), move(lid, ld + V((-.004, -.018, -.002)), (1.35, .10, -.15)))
    sp = V(qR((0, -.060, .002))); wd = C('#B07A46'); spoon = [fuse('spn', [sweep('sh', [(0, 0, -.034), (.001, 0, .010), (0, 0, .040)], [.0034, .0030, .0036], wd), ell('sb', (0, 0, .052), (.0125, .0050, .0165), wd)], vox=.0011, smooth=3, dents=2), ell('sbw', (0, -.0036, .053), (.0088, .0030, .0122), C('#8A5A30'), sub=3)]
    P['held_spoon'] = (tuple(sp), move(spoon, sp, (.55, -.25, .15)))
    return person('wick', P, tris=8000, parents={'feelL': 'head', 'feelR': 'head', 'page': 'head', 'held_lid': 'armL'}) if P.setdefault('head', (neck, head)) else None


def ines():
    C = clay; RED, DEEP, FACE, ROSE, TIP, CREAM, TEAL, MID, BLUE, MUST = '#AC2F38', '#7E2030', '#F0A28C', '#EC6B74', '#F7B3A2', '#F3E7CE', '#2F7F78', '#93C2B3', '#3F86CC', '#E8B443'
    # column with a ruffled foot
    col = lathe('col', [(0, .001), (.040, .001), (.0480, .0045), (.0450, .0100), (.0370, .0180), (.0325, .030), (.0350, .043), (.0385, .054), (.0360, .064), (.0270, .072), (0, .074)], C(RED, .15), seg=48, dents=8, dent=.0018)
    bend(col, lambda c: V((c.x * (1 + .055 * max(0, 1 - c.z / .016) * math.sin(math.atan2(c.y, c.x) * 9)), c.y * .95 * (1 + .055 * max(0, 1 - c.z / .016) * math.sin(math.atan2(c.y, c.x) * 9)), c.z))); S = Surf(col); body = [col]
    # gingham apron, gathered at the waist
    def ap(z, a, lift=.0026): p, n = S.ray((math.sin(a) * .2, -math.cos(a) * .2, z), (-math.sin(a), math.cos(a), 0)); return p + n * lift
    rows = []; ny, nx = 13, 19
    for i in range(ny + 1):
        t = i / ny; w = 1.02 * (.62 + .38 * min(1, (1 - t) * 2.2)) if t > .5 else 1.02 + .10 * (1 - t); r = []
        for j in range(nx + 1): u = -1 + 2 * j / nx; r.append(ap(.0085 + .0520 * t + .007 * abs(u) ** 5 * (1 - t) ** 2 - .004 * abs(u) ** 3 * t ** 3, u * w, .0024 + .0009 * math.sin(u * 13 + 1) * (1 - t) ** 1.5 + (.0010 if 0 < i < ny and 0 < j < nx else -.0012)))
        rows.append(r)
    g = {(0, 0): C(CREAM), (0, 1): C(MID), (1, 0): C(MID), (1, 1): C(TEAL)}; o, src = tiles('apron', rows, lambda i, j: g[(i % 2, j % 2)]); body.append(tile_done(o, src, surf=S)); SA = Surf(col, body[-1])
    body.append(keep(ribbon('waist', SA, [(.05 * math.cos(a), .05 * math.sin(a), .0385) for a in [k * PI / 9 for k in range(18)]], .0050, C(TEAL), closed=True, per=2, lift=.0018, across=4)))
    for s in (-1, 1): body.append(roll(f'bowl{s}', [(s * .001, .034, .0385), (s * .012, .043, .046), (s * .019, .040, .040), (s * .010, .037, .036), (s * .001, .034, .038)], .0036, C(TEAL), per=2)); body.append(roll(f'bowt{s}', [(s * .001, .034, .038), (s * .007, .040, .028), (s * .010, .043, .018)], [.0032, .0036, .0030], C(TEAL), per=2))
    # head
    H = V((0, -.003, .0960)); neck = (0, -.001, .070)
    skin = fuse('skull', [ell('h0', H, (.0375, .0345, .0320), C(RED)), ell('h1', H + V((0, -.004, -.0120)), (.0360, .0310, .0205), C(RED))], vox=.0013, smooth=6, dents=6, dent=.0012); F = Surf(skin); head = [fine(skin, 1.3)]
    fp = pad('face', Face(F, H + V((0, 0, -.0030)), d=(0, -1, .05)), lambda a: .0285 * (1 + .10 * max(0, -math.sin(a)) - .05 * abs(math.sin(a)) + .03 * math.cos(2 * a)), C(FACE), lift=.0032, sink=.0014, seg=40, rings=9, k=6); head.append(fine(fp, 1.7)); FF = Surf(skin, fp)
    # the blue beads every beadlet wears
    r = random.Random(4); BS = Surf(col, skin)
    for i in range(15): a = 2 * PI * i / 15 + r.uniform(-.05, .05); q, n = BS.ray((.2 * math.cos(a), .2 * math.sin(a), .0675 + r.uniform(-.0008, .0008) + .0022 * math.sin(a)), (-math.cos(a), -math.sin(a), 0)); body.append(fine(ell(f'bd{i}', q - n * .0004, r.uniform(.0047, .0058), C(BLUE, .65), sub=2, dents=0), 1.15))
    for s in (-1, 1): q, n = FF.ray((s * .0195, -.2, H.z - .0125), (0, 1, 0)); head.append(ell(f'chk{s}', q + V((0, .0005, 0)), (.0072, .0036, .0060), C(ROSE), rot=(0, 0, s * .5), sub=3, dents=0))
    q, n = FF.ray((0, -.2, H.z - .0045), (0, 1, 0)); head.append(ell('nose', q + V((0, -.0010, 0)), (.0046, .0044, .0040), C(ROSE), sub=3, dents=0))
    # headscarf, tied on top
    scarf = ribbon('scarf', F, [H + V((.05 * math.cos(a), .046 * math.sin(a), .0205 - .0125 * math.sin(a))) for a in [k * PI / 9 for k in range(18)]], .0185, C(MUST), closed=True, per=3, lift=.0040, sink=.0014, across=6, lump=.0007, jit=.05); head.append(scarf); SS = Surf(scarf)
    for i in range(16): a = 2 * PI * (i + .5) / 16; z = .0205 - .0125 * math.sin(a) + (.0046 if i % 2 else -.0046); head.append(gem(f'dot{i}', SS, H + V((.046 * math.cos(a), .043 * math.sin(a), z)), (.0026, .0026), C(CREAM), seg=8, rings=1, lift=.0010))
    kq = SS.ray((.003, -.2, H.z + .0305), (0, 1, 0))[0]; head.append(ell('knot', kq + V((0, -.0018, .0005)), (.0072, .0062, .0068), C(MUST), sub=3, dents=1))
    for s in (-1, 1): head.append(fuse(f'kn{s}', [sweep(f'k{s}', [kq + V((0, -.001, .002)), kq + V((s * .0080, -.0050, .0095)), kq + V((s * .0135, -.0040, .0175 + s * .0018)), kq + V((s * .0150, -.0020, .0225 + s * .0018))], [.0050, .0088, .0082, .0040], C(MUST), flat=.62)], vox=.0012, smooth=2, dents=2))
    P = {'body': (None, body)}
    # crown: eight that sway, a few short ones that fill
    r = random.Random(11); top = H + V((0, .001, .0240))
    def tent(n, a, rad, ln, lean, th, sw):
        d = V((math.cos(a), math.sin(a), 0)); sd = V((-math.sin(a), math.cos(a), 0)); b = top + d * rad + V((0, 0, -.003)); p1 = b + d * ln * .22 * lean + V((0, 0, ln * .36)); p2 = b + d * ln * .62 * lean + V((0, 0, ln * .66)) + sd * sw * ln * .16; p3 = b + d * ln * .98 * lean + V((0, 0, ln * .78)) + sd * sw * ln * .02; p4 = b + d * ln * 1.18 * lean + V((0, 0, ln * .98)) - sd * sw * ln * .12
        o = sweep(n, [b, p1, p2, p3, p4], [th, th * .95, th * .82, th * .74, th * .72], C('#C43C46', .2), seg=16, per=6, dents=2); t = ell(n + 't', p4 + (p4 - p3).normalized() * th * .15, th * .90, C(TIP, .2), sub=3, dents=0); return b, [o, t]
    for i in range(8): a = -PI / 2 + PI / 8 + 2 * PI * i / 8 + r.uniform(-.10, .10); back = math.sin(a) > .2; b, o = tent(f'hr{i}', a, .0215, r.uniform(.0340, .0400) * (1.10 if back else .92), r.uniform(.72, .95) if not back else .75, .0074, 1 if i % 2 else -1); P[f'hair{i+1}'] = (tuple(b), o)
    for i in range(5): a = 2 * PI * i / 5 + .4; b, o = tent(f'hs{i}', a, .0095, r.uniform(.034, .040), .35, .0072, 1 if i % 2 else -1); head += o
    head.append(ell('crown', top + V((0, 0, -.002)), (.0285, .0265, .0070), C(DEEP), dents=2)); P['head'] = (neck, head)
    # eyes with lashes
    E = [FF.ray((s * .0118, -.2, H.z + .0030), (0, 1, 0))[0] + V((0, .0040, 0)) for s in (-1, 1)]; r_ = .0092; sq = (1, .85, 1.16); op, sh_ = [], []
    for s, e in zip((-1, 1), E):
        op += ball_eye(f'e{s}', e, r_, look=(-s * .06, -1, .02), pupil=.56, iris='#8A4A2A', irisr=.80, lid='#E07C70', lidup=(s * .06, .16, 1), lida=1.02, sq=sq)
        for i, (a, b) in enumerate(((.62, .52), (.86, .36))): op.append(roll(f'la{s}{i}', [e + V((s * r_ * math.sin(a) * 1.0, -r_ * .62, r_ * 1.0 * b * 1.5)), e + V((s * r_ * (math.sin(a) * 1.0 + .30), -r_ * .86, r_ * (b * 1.5 + .16))), e + V((s * r_ * (math.sin(a) + .52), -r_ * .80, r_ * (b * 1.5 + .46)))], [.0013, .0012, .0008], C('#3A1518'), seg=5))
        sh_ += shut_eye(f'e{s}', e, r_, '#E88C78', sag=.30, sq=sq, lash=2, th=.0013)
    ec = tuple(H + V((0, -.030, .0030))); P['eyes_open'] = (ec, op); P['eyes_shut'] = (ec, sh_)
    for s, n in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; pts = [FF.ray((e.x + s * x, -.2, e.z + z), (0, 1, 0))[0] + V((0, -.0014, 0)) for x, z in ((-.0066, .0128), (.0006, .0142), (.0084, .0106))]; P[n] = (tuple(pts[1]), [roll(f'br{s}', pts, [.0014, .0021, .0012], C(DEEP), per=4)])
    m = mouths(Face(FF, H + V((0, 0, -.0165)), d=(0, -1, -.02)), .0135, .0150, th=.0019, curl=.42, skew=.03, lip='#C4303F')
    for k, v in m.items(): P[k] = (tuple(H + V((0, -.034, -.0165))), v)
    # arms: one on the hip, one offering
    P['armL'] = ((-.032, -.004, .0590), [mitt('aL', [(-.030, -.004, .0590), (-.050, -.004, .0530), (-.0600, -.010, .0420), (-.0510, -.024, .0350)], [.0100, .0098, .0092, .0082], C(RED, .15), thumb=(-.1, -.5, 1), curl=(.5, -.2, -.2), hand=1.30), hoop('bg', (-.0545, -.0195, .0372), .0092, .0022, C(MUST, .6), rot=(1.10, .75, 0), n=14)])
    P['armR'] = ((.032, -.004, .0590), [mitt('aR', [(.030, -.004, .0590), (.049, -.010, .0500), (.0600, -.024, .0500), (.0610, -.040, .0610)], [.0100, .0098, .0092, .0082], C(RED, .15), thumb=(-1, .1, .3), curl=(.1, -.6, -.1), hand=1.30)])
    tc = V((.0630, -.0480, .0745)); tr = [lathe('tray', [(0, 0), (.0270, 0), (.0315, .0014), (.0335, .0050), (.0318, .0056), (.0288, .0030), (0, .0028)], C('#9A6A3E', .3), seg=30, dents=4)]
    for i, (x, y, c, f) in enumerate(((-.013, -.008, CREAM, '#4A2A1C'), (.012, -.010, TEAL, '#6B3D24'), (.001, .013, MUST, '#4A2A1C'))):
        cz = .0028; tr += [lathe(f'cup{i}', [(0, 0), (.0062, 0), (.0072, .0020), (.0090, .0095), (.0094, .0140), (.0082, .0142), (.0074, .0100), (0, .0098)], C(c, .5), loc=(x, y, cz), seg=18, per=3, dents=2), ell(f'cof{i}', (x, y, cz + .0105), (.0078, .0078, .0010), C(f, .6), sub=2, dents=0), keep(sweep(f'cuh{i}', [(x + .0085, y - .001, cz + .011), (x + .0145, y - .003, cz + .010), (x + .0135, y - .003, cz + .004), (x + .0075, y - .001, cz + .0035)], .0017, C(c, .5), seg=7, per=2, cap=False, dents=0))]
    P['held_tray'] = (tuple(tc), move(tr, tc, (.06, -.05, .3)))
    return person('ines', P, tris=8000, parents={f'hair{i}': 'head' for i in range(1, 9)})


ALL = {'pell': pell, 'wick': wick, 'ines': ines}
