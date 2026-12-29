"""People: the blue recruit, the red raider, the heavy gunner and the boss. Shapes are signed distance fields, motion is baked per frame."""
from base import *
sin, cos = math.sin, math.cos
def st(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def keys(t, *k):
    """k = (time, value) pairs, eased"""
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: u = st(a, b, t); return tuple(mix(p, q, u) for p, q in zip(x, y)) if isinstance(x, tuple) else mix(x, y, u)
    return k[-1][1]
def cmix(a, b, t): a, b = np.array(a, float).reshape(3, 1), np.array(b, float).reshape(3, 1); return a + (b - a) * t

HUMAN = lambda k=1, z=0: [("root", -1, (0, 0, .56)), ("chest", 0, (0, 0, .62)), ("head", 1, (0, 0, 1.0)), ("armL", 1, (.25, 0, .92)), ("foreL", 3, (.36, -.06, .72)), ("armR", 1, (-.25, 0, .92)), ("foreR", 5, (-.36, -.06, .72)),
    ("thighL", 0, (.12, 0, .54)), ("shinL", 7, (.13, 0, .31)), ("thighR", 0, (-.12, 0, .54)), ("shinR", 9, (-.13, 0, .31)), ("prop", 1, (0, -.3, .8))]

def legs(m, pants, boots, t=(420, 150, 50)):
    I = m.id
    def leg(p): q = mir(p); return smin(smin(cone(q, (.115, 0, .55), (.135, -.01, .16), .125, .1), ell(p, (0, .0, .58), (.225, .165, .13)), .06), cone(q, (.12, .0, .5), (.125, -.005, .34), .13, .118), .03)
    def w(V):
        z = V[2]; L = V[0] >= 0; hi = z > .42; th = np.where(L, I["thighL"], I["thighR"]); sh = np.where(L, I["shinL"], I["shinR"]); b0 = np.where(hi, I["root"], th); b1 = np.where(hi, th, sh)
        return b0, b1, np.where(hi, sstep(.47, .6, z), sstep(.25, .36, z))
    m.sdf(leg, (-.32, -.25, .1), (.32, .25, .76), .022, t, pants, w, .75)
    def boot(p): q = mir(p); return smin(cone(q, (.135, -.005, .1), (.135, -.0, .2), .11, .112), ell(q, (.14, -.075, .065), (.1, .17, .085)), .05)
    m.sdf(lambda p: smax(boot(p), -p[2] - .0, .02), (-.32, -.32, -.02), (.32, .2, .36), .02, (260, 90, 30), boots, sided(rigid(I["shinL"]), rigid(I["shinR"])), .5)

def head(m, skin, angry, t=(420, 140, 40), beard=None):
    h = rigid(m.id["head"])
    def f(p):
        q = mir(p); d = ell(p, (0, -.005, 1.16), (.215, .21, .215)); d = smin(d, ell(p, (0, -.04, 1.06), (.17, .17, .12)), .06); d = smin(d, ell(q, (.215, .01, 1.13), (.035, .055, .07)), .02); d = smin(d, cone(p, (0, 0, .95), (0, 0, 1.08), .085, .1), .03)
        return smin(d, ell(p, (0, -.225, 1.105), (.05, .055, .045)), .025)
    def col(V): c = cmix(skin, [min(255, skin[0] * 1.02), skin[1] * .72, skin[2] * .66], np.exp(-((np.abs(V[0]) - .12) ** 2 + (V[2] - 1.07) ** 2) / .003) * .55 * (V[1] < -.1) + np.exp(-(V[0] ** 2 + (V[2] - 1.1) ** 2) / .0018) * .4 * (V[1] < -.2)); return c
    m.sdf(f, (-.3, -.33, .84), (.3, .26, 1.42), .018, t, col, h, .5)
    m.sdf(lambda p: ell(mir(p), (.078, -.185, 1.15), (.043, .035, .052)), (-.15, -.25, 1.05), (.15, -.12, 1.25), .01, (90, 30), (250, 250, 248), h, .25)
    m.sdf(lambda p: ell(mir(p), (.07, -.212, 1.145), (.023, .018, .032)), (-.12, -.25, 1.08), (.12, -.17, 1.21), .007, (60, 24), (28, 20, 22), h, .2)
    z0, z1 = (1.185, 1.215) if angry else (1.215, 1.205)
    m.sdf(lambda p: cone(mir(p), (.03, -.226, z0), (.125, -.195, z1), .02, .015), (-.18, -.27, 1.14), (.18, -.15, 1.26), .01, (90, 30), (70, 36, 26), h, .7)
    if angry: m.sdf(lambda p: box(p, (0, -.205, 1.022), (.055, .02, .014), .012), (-.1, -.25, .98), (.1, -.15, 1.06), .008, (50, 16), (74, 18, 22), h, .6)

def helmet(m, c, rim, t=(420, 170, 60)):
    h = rigid(m.id["head"]); C = (0, .012, 1.215); R = (.298, .312, .325)
    def dome(p): return smax(ell(p, C, R), 1.185 - p[2], .02)
    def col(V): return cmix(c, [min(255, x * 1.0 + 40) for x in c], sstep(1.38, 1.5, V[2]) * .5)
    m.sdf(dome, (-.36, -.36, 1.12), (.36, .4, 1.56), .02, t, col, h, .28)
    m.prim(lambda l: at(tube([(cos(a) * .292, .012 + sin(a) * .306, 1.2) for a in np.linspace(0, 2 * PI, [20, 12, 8][l], endpoint=False)], .03, [6, 5, 4][l], closed=True), (0, 0, 0), (0, 0, 0)), rim, h, .35)

def torso(m, shirt, strap, t=(420, 130, 50), belt=(84, 54, 38)):
    I = m.id
    def f(p): return smin(smin(ell(p, (0, .0, .84), (.235, .175, .175)), ell(p, (0, -.01, .68), (.205, .165, .13)), .08), ell(mir(p), (.2, .0, .915), (.1, .095, .08)), .07)
    m.sdf(f, (-.36, -.28, .5), (.36, .28, 1.08), .02, t, shirt, lambda V: (np.full(V.shape[1], 0), np.full(V.shape[1], 1), sstep(.72, .6, V[2])), .75)
    ring = lambda l, z, rx, ry, n: [(cos(a) * rx, sin(a) * ry - .004, z) for a in np.linspace(0, 2 * PI, [n, 10, 7][l], endpoint=False)]
    m.prim(lambda l: tube(ring(l, .615, .215, .172, 16), .03, [6, 4, 3][l], closed=True), belt, rigid(0), .6)
    if strap:
        for sx in (1,):
            P = [Vector((.17, -.06, 1.0)), Vector((.1, -.17, .92)), Vector((-.02, -.195, .8)), Vector((-.15, -.15, .67)), Vector((-.2, -.02, .63)), Vector((-.15, .14, .67)), Vector((.0, .185, .8)), Vector((.11, .165, .92)), Vector((.17, .06, 1.0))]
            m.prim(lambda l: tube([tuple(p) for p in P][::[1, 1, 2][l]], .028, [5, 4, 3][l], closed=True), strap, rigid(1), .6, lods=(0, 1))

def arm(m, side, sho, elb, wri, skin, sleeve, bones, t=(240, 90, 32), r=(.078, .07, .06), hand=.075, slv=.42):
    a, b, c = map(np.array, (sho, elb, wri)); w = chain(m.id["chest"], [m.id[x] for x in bones], [sho, elb, wri], [.05, .05]) if bones else rigid(m.id["chest"]); lo = np.minimum(np.minimum(a, b), c) - .2; hi = np.maximum(np.maximum(a, b), c) + .2
    m.sdf(lambda p: smin(path(p, [sho, elb, wri], r, .04), ell(p, wri, (hand, hand * 1.05, hand)), .03), lo, hi, .02, t, skin, w, .5)
    e = a + (b - a) * slv; m.sdf(lambda p: smax(cone(p, sho, tuple(e + (b - a) * .1), r[0] * 1.32, r[0] * 1.36), ((p - v3(*e)) * v3(*((b - a) / np.linalg.norm(b - a)))).sum(0), .02), lo, hi, .02, tuple(int(x * .6) for x in t), sleeve, w, .75)

# ---------- motion ----------
def run(t, A=.95, lean=.14, arms=1.0, bob=.05, k=1.0):
    f = 2 * PI * t; s, c = sin(f), cos(f); q = {}
    q["root"] = (lean * .4, 0, .10 * s, 0, 0, bob * abs(cos(f)) - bob * .6); q["chest"] = (lean, 0, -.22 * s); q["head"] = (-lean * 1.1, 0, .12 * s)
    q["thighL"] = (-A * s - .12, 0, 0); q["thighR"] = (A * s - .12, 0, 0); q["shinL"] = (.35 + 1.0 * k * max(0, c) ** 1.2, 0, 0); q["shinR"] = (.35 + 1.0 * k * max(0, -c) ** 1.2, 0, 0)
    if arms: q["armL"] = (arms * .95 * s, 0, 0); q["armR"] = (-arms * .95 * s, 0, 0); q["foreL"] = (-.25, 0, 0); q["foreR"] = (-.25, 0, 0)
    return q
def march(t, sh=.02):
    q = run(t, .7, .05, 0, .04, .8); q["chest"] = (.05, 0, .05 * sin(2 * PI * t)); q["prop"] = (0, 0, 0, 0, sh * (.5 + .5 * sin(2 * PI * t * 4)), 0); q["root"] = (.02, 0, .05 * sin(2 * PI * t), 0, 0, .035 * abs(cos(2 * PI * t)) - .02); return q
def stand(t):
    f = 2 * PI * t; r = max(0, sin(f * 4)); return {"root": (.02, 0, .03 * sin(f), 0, 0, -.045 + .015 * sin(f)), "chest": (.05 - .03 * r, 0, .02 * sin(f)), "prop": (0, 0, 0, 0, .022 * r, 0), "thighL": (-.42, -.1, 0), "shinL": (.5, 0, 0), "thighR": (.2, .12, 0), "shinR": (.24, 0, 0)}
def fly(t, v):
    """thrown by bullets: 0 = onto the back, 1 = spinning onto the side, 2 = somersault"""
    e = st(0, .55, t); f = sin(PI * min(t / .62, 1)); z = -.42 * e; q = {}; w = sin(t * 26) * (1 - st(.2, .7, t))
    if v == 0: q["root"] = (-1.5 * e, .15 * e, .4 * e, 0, 0, z + f * .55)
    elif v == 1: q["root"] = (-1.25 * e, .5 * e, 2.6 * e, 0, 0, z + f * .7)
    else: q["root"] = (-(2 * PI + 1.45) * st(0, .62, t), .2 * e, -.5 * e, 0, 0, z + f * .95)
    s = 1 if v != 1 else -1; q["chest"] = (-.35 * f, .1 * s * e, .2 * e); q["head"] = (.3 * f - .12 * e, .3 * s * e, .25 * e); q["armL"] = (-1.4 * f - .5 * e + w * .5, .9 * e, 0); q["armR"] = (-1.7 * f - .2 * e - w * .5, -1.1 * e, 0); q["foreL"] = (.35 * e, 0, 0); q["foreR"] = (.2 * e, 0, 0)
    q["thighL"] = (-.9 * f - .25 * e + w * .4, -.25 * e, 0); q["thighR"] = (-.4 * f + .1 * e - w * .4, .3 * e, 0); q["shinL"] = (.9 * f + .45 * e, 0, 0); q["shinR"] = (.6 * f + .1 * e, 0, 0); return q
def cheer(t, s=1):
    f = 2 * PI * t; j = max(0, sin(f)); q = {"root": (0, 0, .06 * sin(f), 0, 0, .28 * j * s - .05 * max(0, -sin(f))), "chest": (-.08, 0, 0), "head": (-.12, 0, .1 * sin(f))}
    q["thighL"] = (-.35 * j - .15 * max(0, -sin(f)), 0, 0); q["thighR"] = (-.1 * j - .15 * max(0, -sin(f)), 0, 0); q["shinL"] = (.7 * j + .3 * max(0, -sin(f)), 0, 0); q["shinR"] = (.4 * j + .3 * max(0, -sin(f)), 0, 0); return q

# ---------- the recruit ----------
SKIN = (240, 170, 128)
def rifle_small(m, w, body=(52, 56, 68), acc=(40, 118, 206)):
    y0 = -.34
    m.prim(lambda l: at(cube(.06, .42, .095, .015, [1, 0, 0][l]), (-.02, y0 - .06, .835)), body, w, .4, .5)
    m.prim(lambda l: at(cyl(.022, .02, .4, [8, 5, 4][l]), (-.02, y0 - .44, .85), (PI / 2, 0, 0)), (74, 78, 90), w, .35, .7)
    m.prim(lambda l: at(cube(.066, .2, .075, .015, [1, 0, 0][l]), (-.02, y0 - .24, .84)), acc, w, .35)
    m.prim(lambda l: at(cube(.05, .2, .1, .015, [1, 0, 0][l]), (-.03, y0 + .2, .80), (.18, 0, 0)), acc, w, .35)
    m.prim(lambda l: at(cube(.045, .075, .16, .01, [1, 0, 0][l]), (-.02, y0 - .1, .74), (.2, 0, 0)), body, w, .4, .5, lods=(0, 1))
    m.prim(lambda l: at(cube(.03, .12, .035, .008, 1), (-.02, y0 - .03, .905)), body, w, .4, .5, lods=(0,))
def recruit():
    m = Model("recruit", HUMAN(), 3, .8, .5, meta=dict(muzzle=[-.02, .85, 1.0])); w = rigid(m.id["prop"])
    legs(m, (44, 56, 102), (52, 40, 40)); torso(m, (238, 218, 190), (96, 62, 44)); head(m, SKIN, False); helmet(m, (26, 122, 222), (128, 200, 246))
    arm(m, 1, (.25, 0, .92), (.35, -.2, .74), (.045, -.57, .79), SKIN, (238, 218, 190), None); arm(m, -1, (-.25, 0, .92), (-.38, -.08, .72), (-.06, -.33, .77), SKIN, (238, 218, 190), None); rifle_small(m, w)
    m.anim("run", 20, 30, True, march); m.anim("stand", 24, 30, True, stand); m.anim("die", 26, 30, False, lambda t: fly(t, 2)); m.anim("die2", 26, 30, False, lambda t: fly(t, 1)); m.anim("cheer", 24, 30, True, cheer); return m

def raider():
    m = Model("raider", HUMAN(), 3, .8, .5); RS = (236, 158, 118)
    legs(m, (84, 56, 54), (46, 32, 32), (320, 110, 36)); torso(m, (142, 62, 48), (74, 44, 34), (320, 100, 36)); head(m, RS, True, (340, 110, 30)); helmet(m, (226, 38, 30), (170, 22, 22), (340, 130, 44))
    arm(m, 1, (.25, 0, .92), (.36, -.03, .72), (.33, -.25, .70), RS, (142, 62, 48), ("armL", "foreL"), (200, 70, 24)); arm(m, -1, (-.25, 0, .92), (-.36, -.03, .72), (-.33, -.25, .70), RS, (142, 62, 48), ("armR", "foreR"), (200, 70, 24)); w = rigid(m.id["foreR"])
    m.prim(lambda l: at(cyl(.026, .026, .2, [7, 5, 3][l]), (-.33, -.27, .73)), (92, 56, 34), w, .7); m.prim(lambda l: at(prism([(-.0, 0), (.09, .0), (.12, .24), (.05, .42), (0, .34)], .022, .006 if l == 0 else 0), (-.33, -.32, .82), (.35, 0, PI / 2)), (178, 186, 200), w, .3, .8)
    m.anim("run", 18, 30, True, lambda t: run(t)); [m.anim("die" + str(i), 26, 30, False, lambda t, i=i: fly(t, i)) for i in range(3)]; m.anim("cheer", 24, 30, True, lambda t: {**cheer(t), "armR": (-2.4 + .3 * sin(4 * PI * t), 0, 0), "armL": (-.6, 0, 0)}); return m

# ---------- the heavy gunner ----------
def heavy():
    B = [("root", -1, (0, 0, .78)), ("chest", 0, (0, 0, .9)), ("head", 1, (0, -.08, 1.78)), ("armL", 1, (.5, 0, 1.55)), ("foreL", 3, (.62, -.1, 1.2)), ("armR", 1, (-.5, 0, 1.55)), ("foreR", 5, (-.62, -.1, 1.2)), ("thighL", 0, (.21, 0, .74)), ("shinL", 7, (.24, 0, .42)), ("thighR", 0, (-.21, 0, .74)), ("shinR", 9, (-.24, 0, .42)), ("prop", 1, (-.38, -.5, 1.02)), ("spin", 11, (-.38, -.9, 1.02))]
    m = Model("heavy", B, 3, .85, .7, meta=dict(muzzle=[-.38, 1.02, 1.62])); I = m.id; BL = (24, 122, 216); BR = (126, 82, 54); TR = (70, 62, 74)
    def leg(p): q = mir(p); return smin(cone(q, (.2, 0, .74), (.245, -.01, .24), .2, .16), ell(p, (0, 0, .82), (.42, .3, .2)), .08)
    def wl(V): z = V[2]; L = V[0] >= 0; hi = z > .57; th = np.where(L, I["thighL"], I["thighR"]); sh = np.where(L, I["shinL"], I["shinR"]); return np.where(hi, 0, th), np.where(hi, th, sh), np.where(hi, sstep(.64, .82, z), sstep(.34, .5, z))
    m.sdf(leg, (-.55, -.4, .15), (.55, .4, 1.08), .032, (420, 150, 50), TR, wl, .75); boot = lambda p: smax(smin(cone(mir(p), (.245, 0, .16), (.245, 0, .28), .17, .175), ell(mir(p), (.26, -.12, .1), (.155, .27, .13)), .07), -p[2], .03)
    m.sdf(boot, (-.5, -.5, -.03), (.5, .3, .5), .03, (260, 90, 30), (92, 62, 46), sided(rigid(I["shinL"]), rigid(I["shinR"])), .5)
    def body(p): q = mir(p); d = smin(ell(p, (0, .03, 1.42), (.58, .43, .38)), ell(p, (0, -.04, 1.08), (.52, .45, .34)), .16); return smin(d, ell(q, (.5, .03, 1.56), (.27, .26, .23)), .14)
    m.sdf(body, (-.8, -.6, .7), (.8, .6, 1.95), .036, (760, 260, 90), BL, lambda V: (np.full(V.shape[1], 0), np.full(V.shape[1], 1), sstep(1.02, .82, V[2])), .6)
    m.prim(lambda l: tube([(cos(a) * .505, sin(a) * .43 - .025, .9) for a in np.linspace(0, 2 * PI, [20, 10, 7][l], endpoint=False)], .055, [6, 4, 3][l], closed=True), (92, 58, 40), rigid(0), .55)
    def surf(x, z, back=1, off=.012):   # a point on the torso surface
        lo, hi = 0., 1.
        for _ in range(24):
            y = (lo + hi) / 2
            if body(v3(x, y * back, z).astype(F_))[0] > 0: hi = y
            else: lo = y
        return (x, (hi + off) * back, z)
    def strap(l, sx):
        n = [9, 5, 4][l]; B_ = [surf(sx * mix(.33, -.24, i / (n - 1)), mix(1.74, .96, i / (n - 1))) for i in range(n)]; F2 = [surf(sx * mix(.33, .26, i / (n - 1)), mix(1.74, .96, i / (n - 1)), -1) for i in range(n)]
        return tube(F2[::-1] + [(sx * .335, 0, 1.80)] + B_, .042, [5, 4, 3][l])
    for sx in (1, -1): m.prim(lambda l, sx=sx: strap(l, sx), BR, rigid(1), .6)
    # ammunition belt: from the left shoulder, round the back and down to the gun
    def belt(n):
        P = []
        for i in range(n):
            t = i / (n - 1)
            if t < .28: u = t / .28; P.append(surf(mix(.0, .40, u), mix(1.22, 1.74, u), -1, .03))
            elif t < .34: P.append((.44, 0, 1.83))
            else: u = (t - .34) / .66; x = mix(.42, -.36, u ** .9); z = mix(1.76, 1.0, u ** .75); P.append(surf(x, z, 1, .035))
        return P
    def bullets(l):
        n = [34, 20, 10][l]; P = [Vector(p) for p in belt(n)]; out = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); o = Vector((p.x * .5, p.y, 0)).normalized(); s = d.cross(o).normalized(); R = Matrix((s, d, s.cross(d))).transposed().to_euler(); out.append(at(join(at(cyl(.024, .024, .15, [6, 4, 3][l]), (0, 0, 0), (0, PI / 2, 0)), at(cyl(.022, .004, .06, [6, 4, 3][l]), (.1, 0, 0), (0, PI / 2, 0))), tuple(p), tuple(R)))
        return join(*out)
    m.prim(bullets, (238, 186, 84), rigid(1), .3, .7); m.prim(lambda l: tube(belt([18, 9, 6][l]), .03, [4, 3, 3][l]), (70, 48, 36), rigid(1), .6)
    h = rigid(I["head"])
    def hd(p): q = mir(p); d = smin(ell(p, (0, -.1, 1.92), (.2, .2, .22)), ell(p, (0, -.13, 1.8), (.18, .17, .13)), .06); d = smin(d, ell(q, (.2, -.08, 1.9), (.035, .05, .065)), .02); d = smin(d, cone(p, (0, 0, 1.66), (0, -.07, 1.82), .17, .15), .05); return smin(d, ell(p, (0, -.315, 1.88), (.05, .05, .045)), .025)
    m.sdf(hd, (-.32, -.42, 1.5), (.32, .25, 2.2), .02, (380, 130, 40), SKIN, h, .5); m.sdf(lambda p: smin(ell(mir(p), (.085, -.285, 1.815), (.1, .055, .042)), ell(p, (0, -.24, 1.74), (.15, .1, .085)), .03), (-.25, -.4, 1.6), (.25, -.05, 1.92), .016, (160, 50), (112, 62, 34), h, .8)
    m.sdf(lambda p: ell(mir(p), (.075, -.283, 1.935), (.026, .02, .034)), (-.13, -.33, 1.87), (.13, -.23, 2.0), .008, (60, 20), (28, 20, 22), h, .2); m.sdf(lambda p: cone(mir(p), (.03, -.3, 1.985), (.13, -.265, 2.0), .022, .016), (-.2, -.35, 1.93), (.2, -.2, 2.05), .012, (80, 24), (96, 52, 30), h, .8)
    m.sdf(lambda p: smin(smax(ell(p, (.03, -.06, 2.1), (.265, .275, .1), rmat(-.06, .14, 0)), 2.03 - p[2], .02), cone(p, (0, -.08, 2.02), (0, -.08, 2.05), .19, .2), .03), (-.36, -.45, 1.95), (.42, .32, 2.3), .02, (300, 110, 40), (22, 108, 204), h, .55); m.prim(lambda l: at(tube([(cos(a) * .213, sin(a) * .213, 0) for a in np.linspace(0, 2 * PI, [16, 10, 6][l], endpoint=False)], .03, [5, 4, 3][l], closed=True), (0, -.085, 2.03)), (16, 66, 140), h, .5)
    # arms hold the gun at the right hip
    arm(m, 1, (.56, 0, 1.55), (.7, -.26, 1.2), (-.18, -.78, 1.12), SKIN, BL, None, (300, 110, 36), (.165, .13, .1), .115, .5); arm(m, -1, (-.56, 0, 1.55), (-.82, .06, 1.2), (-.42, -.28, 1.05), SKIN, BL, None, (300, 110, 36), (.165, .13, .1), .115, .5)
    p, s = rigid(I["prop"]), rigid(I["spin"]); gx, gz = -.38, 1.02; G = (54, 62, 80)
    m.prim(lambda l: at(cyl(.15, .15, .5, [14, 8, 6][l], .03, 1), (gx, -.52, gz), (PI / 2, 0, 0)), (28, 104, 196), p, .35); m.prim(lambda l: at(cyl(.17, .17, .1, [14, 8, 6][l], .02, 1), (gx, -.8, gz), (PI / 2, 0, 0)), G, p, .35, .6); m.prim(lambda l: at(cube(.2, .3, .24, .03, [1, 0, 0][l]), (gx - .16, -.5, gz - .1)), (188, 140, 60), p, .4, .4); m.prim(lambda l: at(cube(.06, .3, .06, .015, [1, 0, 0][l]), (gx, -.62, gz + .2)), G, p, .4, .5, lods=(0, 1))
    m.prim(lambda l: join(*[at(cyl(.034, .034, .74, [7, 5, 3][l]), (gx + cos(a) * .088, -1.2, gz + sin(a) * .088), (PI / 2, 0, 0)) for a in [2 * PI * i / 6 for i in range([6, 6, 3][l])]]), (86, 94, 112), s, .3, .8); m.prim(lambda l: join(at(cyl(.145, .145, .05, [14, 8, 6][l], .01, 1), (gx, -1.0, gz), (PI / 2, 0, 0)), at(cyl(.145, .145, .06, [14, 8, 6][l], .01, 1), (gx, -1.5, gz), (PI / 2, 0, 0))), G, s, .35, .7)
    def walk(t):
        f = 2 * PI * t; s_, c = sin(f), cos(f); return {"root": (.03, .035 * s_, .05 * s_, 0, 0, .05 * abs(c) - .03), "chest": (.06, 0, -.07 * s_), "head": (-.05, 0, .05 * s_), "thighL": (-.5 * s_ - .05, 0, 0), "thighR": (.5 * s_ - .05, 0, 0), "shinL": (.2 + .6 * max(0, c), 0, 0), "shinR": (.2 + .6 * max(0, -c), 0, 0), "prop": (0, 0, 0, 0, .018 * sin(f * 6), .006 * sin(f * 5)), "spin": (0, -f * 4, 0)}
    m.anim("run", 24, 30, True, walk); m.anim("stand", 24, 30, True, lambda t: {**stand(t), "spin": (0, -2 * PI * t * 4, 0)}); D = lambda t, v: {k: x if k != "root" else (*x[:5], x[5] * 1.3) for k, x in fly(t, v).items()}; m.anim("die", 28, 30, False, lambda t: D(t, 0)); m.anim("die2", 28, 30, False, lambda t: D(t, 1)); m.anim("cheer", 26, 30, True, lambda t: cheer(t, .8)); return m

# ---------- the boss: "Big Ad" ----------
def boss():
    B = [("root", -1, (0, 0, 1.55)), ("chest", 0, (0, 0, 2.0)), ("head", 1, (0, -.3, 3.95)), ("armL", 1, (1.22, 0, 3.4)), ("foreL", 3, (1.95, -.05, 2.62)), ("armR", 1, (-1.22, 0, 3.4)), ("foreR", 5, (-1.95, -.05, 2.62)), ("thighL", 0, (.5, 0, 1.45)), ("shinL", 7, (.56, 0, .85)), ("thighR", 0, (-.5, 0, 1.45)), ("shinR", 9, (-.56, 0, .85))]
    m = Model("boss", B, 1, .85, 1.5, meta=dict(h=5.4)); I = m.id; RED = (222, 34, 30); DK = (150, 18, 24); SK = (242, 146, 98); HA = (255, 196, 48); OR = (236, 74, 44)
    def leg(p): q = mir(p); return smin(cone(q, (.46, .02, 1.45), (.58, -.02, .5), .44, .33), ell(p, (0, .02, 1.6), (.85, .62, .38)), .15)
    def wl(V): z = V[2]; L = V[0] >= 0; hi = z > 1.14; th = np.where(L, I["thighL"], I["thighR"]); sh = np.where(L, I["shinL"], I["shinR"]); return np.where(hi, 0, th), np.where(hi, th, sh), np.where(hi, sstep(1.25, 1.65, z), sstep(.68, 1.02, z))
    m.sdf(leg, (-1.1, -.8, .3), (1.1, .8, 2.1), .06, 900, (112, 22, 30), wl, .7)
    m.sdf(lambda p: smax(smin(cone(mir(p), (.58, 0, .3), (.58, -.0, .62), .37, .4), ell(mir(p), (.62, -.28, .2), (.36, .58, .27)), .14), -p[2], .05), (-1.2, -1.1, -.05), (1.2, .6, 1.15), .055, 700, lambda V: cmix((74, 40, 36), (150, 24, 26), sstep(.72, .84, V[2])), sided(rigid(I["shinL"]), rigid(I["shinR"])), .45)
    def body(p):
        q = mir(p); d = smin(ell(p, (0, .05, 3.05), (1.25, .88, .9)), ell(p, (0, -.03, 2.2), (.98, .8, .72)), .35); return smin(d, ell(q, (1.0, .06, 3.42), (.62, .56, .5)), .3)
    def coatcol(V):
        x, y, z = V; c = cmix(RED, (246, 66, 40), sstep(2.6, 3.8, z) * .55); front = sstep(.1, -.3, y); vee = sstep(.02, -.02, np.abs(x) - (.1 + np.maximum(z - 2.3, 0) * .22)) * front; return c * (1 - vee) + cmix((178, 26, 28), (178, 26, 28), 0) * vee
    m.sdf(body, (-1.8, -1.2, 1.4), (1.8, 1.2, 4.2), .062, 2600, coatcol, lambda V: (np.full(V.shape[1], 0), np.full(V.shape[1], 1), sstep(2.5, 1.9, V[2])), .5)
    # coat skirt, open at the front
    def skirt(p): r = np.sqrt((p[0] / 1.08) ** 2 + (p[1] / .86) ** 2); prof = .93 + (2.15 - p[2]) * .16; return smax(smax(np.abs(r - prof) * .9 - .06, np.abs(p[2] - 1.7) - .55, .06), -(np.abs(p[0]) - .16 - (2.2 - p[2]) * .35 + np.maximum(p[1], 0) * 9 + (p[1] > 0) * 9), .05)
    m.sdf(skirt, (-1.4, -1.3, 1.0), (1.4, 1.3, 2.4), .055, 1100, lambda V: cmix(DK, RED, sstep(1.1, 1.5, V[2])), rigid(0), .55)
    # belt and buckle
    m.prim(at(tube([(cos(a) * 1.03, sin(a) * .845 - .015, 2.12) for a in np.linspace(0, 2 * PI, 36, endpoint=False)], .1, 8, closed=True), (0, 0, 0)), (92, 46, 34), rigid(0), .5); star = lambda R, h: prism([(R * (1 if i % 2 == 0 else .48) * sin(PI * i / 5), R * (1 if i % 2 == 0 else .48) * cos(PI * i / 5)) for i in range(10)], h, .03, 2)
    m.prim(at(cyl(.27, .27, .12, 24, .04, 2), (0, -.9, 2.12), (PI / 2, 0, 0)), (226, 228, 238), rigid(0), .25, .8); m.prim(at(star(.19, .1), (0, -.97, 2.12)), (250, 200, 70), rigid(0), .3, .7)
    # flared collar
    def collar(p):
        y = p[1] + .06; r = np.sqrt(p[0] ** 2 + (y * 1.08) ** 2); a, b = np.array([.66, 3.62]), np.array([.98, 4.18]); d = b - a; t = np.clip(((r - a[0]) * d[0] + (p[2] - a[1]) * d[1]) / (d @ d), 0, 1); e = np.sqrt((r - a[0] - d[0] * t) ** 2 + (p[2] - a[1] - d[1] * t) ** 2) - .085; return smax(e, -(np.abs(p[0]) + (p[1] + .25) * .9 - .02 + (p[2] - 3.6) * -.35), .06)
    m.sdf(collar, (-1.3, -1.3, 3.4), (1.3, 1.3, 4.45), .045, 1100, lambda V: cmix(DK, OR, sstep(3.6, 4.05, V[2])), rigid(1), .45)
    # star necklace and rivets
    m.prim(tube([(.62, -.42, 3.72), (.42, -.78, 3.42), (.16, -.9, 3.2), (0, -.94, 3.12), (-.16, -.9, 3.2), (-.42, -.78, 3.42), (-.62, -.42, 3.72)], .035, 6), (232, 190, 80), rigid(1), .3, .8); m.prim(at(star(.27, .12), (0, -.97, 2.92), (.12, 0, 0)), (236, 238, 246), rigid(1), .25, .8)
    m.prim(join(*[at(sphere(.06, 10, 6), (sx * .5, -.82 + abs(i) * .02, 2.62 + .3 * i)) for sx in (1, -1) for i in range(3)]), (250, 200, 80), rigid(1), .3, .8)
    # head
    h = rigid(I["head"])
    def hd(p):
        q = mir(p); d = smin(ell(p, (0, -.36, 4.28), (.44, .46, .47)), ell(p, (0, -.5, 4.02), (.45, .4, .32)), .14); d = smin(d, cone(p, (0, 0, 3.6), (0, -.3, 4.1), .5, .4), .1); d = smin(d, ell(q, (.45, -.34, 4.22), (.07, .11, .15)), .04); d = smin(d, ell(p, (0, -.87, 4.2), (.13, .13, .11)), .06); d = smin(d, cone(q, (.05, -.77, 4.42), (.3, -.66, 4.48), .09, .07), .05)
        return smin(d, ell(q, (.24, -.74, 4.16), (.14, .1, .1)), .06)
    m.sdf(hd, (-.75, -1.15, 3.35), (.75, .35, 4.95), .04, 1900, lambda V: cmix(SK, (232, 98, 74), np.clip(np.exp(-((np.abs(V[0]) - .25) ** 2 + (V[2] - 4.15) ** 2) / .012) * (V[1] < -.5) + np.exp(-(V[0] ** 2 + (V[2] - 4.19) ** 2) / .012) * (V[1] < -.85), 0, 1) * .5), h, .45)
    m.sdf(lambda p: smax(ell(mir(p), (.165, -.775, 4.315), (.088, .05, .05)), p[2] - 4.345 - (mir(p)[0] - .1) * .25, .01), (-.35, -.9, 4.2), (.35, -.65, 4.42), .016, 160, (252, 250, 246), h, .2); m.sdf(lambda p: ell(mir(p), (.145, -.815, 4.308), (.034, .02, .036)), (-.25, -.88, 4.24), (.25, -.75, 4.38), .011, 90, (36, 22, 26), h, .15)
    def beard(p):
        q = mir(p); d = smin(ell(p, (0, -.62, 3.86), (.44, .36, .3)), cone(p, (0, -.78, 3.8), (0, -.86, 3.42), .24, .07), .12); d = smin(d, cone(q, (.42, -.42, 4.2), (.42, -.5, 3.95), .07, .13), .06); d = smin(d, path(q, [(.03, -.92, 4.07), (.2, -.9, 4.04), (.36, -.76, 3.86)], [.085, .1, .05], .04), .035); d = smin(d, cone(q, (.22, -.72, 3.8), (.28, -.78, 3.5), .14, .05), .08); return smax(d, -ell(p, (0, -1.0, 3.965), (.16, .14, .035)), .02)
    m.sdf(beard, (-.65, -1.25, 3.25), (.65, 0, 4.35), .036, 1300, lambda V: cmix((236, 138, 30), HA, sstep(3.45, 4.0, V[2])), h, .55); m.sdf(lambda p: cone(mir(p), (.05, -.875, 4.4), (.36, -.72, 4.52), .06, .035), (-.5, -1.0, 4.28), (.5, -.6, 4.62), .025, 220, (226, 136, 30), h, .6)
    sp = [((0, -.6, 4.62), (.1, -.78, 5.02), .24, .05), ((.02, -.46, 4.66), (.12, -.5, 5.42), .29, .04), ((.2, -.36, 4.62), (.42, -.34, 5.2), .25, .04), ((-.2, -.4, 4.62), (-.24, -.42, 5.16), .25, .04), ((-.04, -.18, 4.66), (.0, -.06, 5.5), .3, .04), ((.2, -.08, 4.6), (.34, .16, 5.12), .25, .04), ((-.24, -.08, 4.6), (-.36, .12, 5.05), .24, .04), ((0, .08, 4.5), (0, .42, 4.95), .26, .04), ((0, .1, 4.3), (0, .4, 4.46), .24, .05), ((-.12, -.7, 4.56), (-.4, -.86, 4.66), .14, .03)]
    def hair(p):
        d = ell(p, (0, -.26, 4.48), (.44, .47, .32)); d = smax(d, -(p[2] - 4.44 + (p[1] + .35) * .55), .05)
        for a, b, r, e in sp: d = smin(d, cone(p, a, b, r, e), .06)
        return d
    m.sdf(hair, (-.8, -1.1, 4.0), (.8, .7, 5.7), .04, 2200, lambda V: cmix((240, 140, 28), (255, 214, 84), sstep(4.45, 5.3, V[2])), h, .5)
    # arms: bare, enormous, red wraps and gloves
    for sx, a, f in ((1, "armL", "foreL"), (-1, "armR", "foreR")):
        S_, E, W = (sx * 1.18, .02, 3.42), (sx * 1.95, -.06, 2.66), (sx * 2.12, -.62, 1.86); w = chain(I["chest"], [I[a], I[f]], [S_, E, W], [.3, .22]); lo, hi = np.array([min(sx * .6, sx * 2.9), -1.6, .9]), np.array([max(sx * .6, sx * 2.9), .9, 4.2])
        def ar(p, S_=S_, E=E, W=W, sx=sx): d = smin(cone(p, S_, E, .52, .44), cone(p, E, W, .46, .4), .1); d = smin(d, ell(p, (sx * 1.62, .06, 3.08), (.5, .48, .46)), .12); d = smin(d, ell(p, (sx * 2.02, -.3, 2.36), (.52, .54, .54)), .12); return d
        m.sdf(ar, lo, hi, .055, 1300, lambda V: cmix(SK, (240, 128, 92), sstep(2.0, 1.75, V[2]) * .6), w, .45)
        rf = rigid(I[f]); H = np.array(W) + np.array([sx * .02, -.2, -.3])
        def hand(p, H=H, sx=sx):
            d = ell(p, tuple(H), (.36, .4, .38))
            for i in range(4): k = H + np.array([-sx * .1 + sx * .0, -.3 + .0 * i, 0]); y = -.26 + i * .17; d = smin(d, path(p, [tuple(H + [sx * .12, y, -.12]), tuple(H + [sx * .05, y - .02, -.4]), tuple(H + [-sx * .2, y - .02, -.38])], [.13, .13, .115], .02), .035)
            return smin(d, path(p, [tuple(H + [-sx * .2, -.25, .12]), tuple(H + [-sx * .36, -.4, -.12]), tuple(H + [-sx * .26, -.42, -.32])], [.14, .125, .105], .03), .05)
        m.sdf(hand, lo, hi, .045, 1300, lambda V, H=H: cmix((206, 30, 32), SK, sstep(H[2] - .3, H[2] - .36, V[2])), rf, .5); d = (np.array(W) - np.array(E)); d = d / np.linalg.norm(d); q = Vector(d).to_track_quat('Z', 'Y').to_euler(); m.prim(at(cyl(.47, .45, .3, 24, .08, 3), tuple(np.array(W) - d * .12), tuple(q)), (196, 26, 28), rf, .5); m.prim(at(torus(.475, .035, 26, 6), tuple(np.array(W) - d * .12), tuple(q)), (246, 196, 80), rf, .3, .7)
    def pose(**k): return k
    G = dict(armL=(-.75, -.25, 0), armR=(-.75, .25, 0), foreL=(-.55, 0, 0), foreR=(-.55, 0, 0))
    def walk(t):
        f = 2 * PI * t; s, c = sin(f), cos(f); return pose(root=(.05, .05 * s, .08 * s, 0, 0, .13 * abs(c) - .08), chest=(.08, -.04 * s, -.1 * s), head=(-.05, 0, .06 * s), thighL=(-.55 * s - .05, 0, 0), thighR=(.55 * s - .05, 0, 0), shinL=(.2 + .65 * max(0, c), 0, 0), shinR=(.2 + .65 * max(0, -c), 0, 0), armL=(-.75 + .28 * s, -.25, 0), armR=(-.75 - .28 * s, .25, 0), foreL=(-.55 + .1 * s, 0, 0), foreR=(-.55 - .1 * s, 0, 0))
    def punch(t):   # right arm winds up over the head and smashes the ground: contact at 45%
        up = keys(t, (0, 0.), (.3, 1.), (.36, 1.), (.45, 0.)); dn = keys(t, (.36, 0.), (.45, 1.), (.66, 1.), (.95, 0.)); g = 1 - max(up, dn)
        return pose(root=(-.18 * up + .5 * dn, 0, .35 * up - .3 * dn, 0, -.35 * dn, .06 * up - .42 * dn), chest=(-.3 * up + .62 * dn, 0, .5 * up - .4 * dn), head=(.15 * up - .75 * dn, 0, -.4 * up + .25 * dn), armR=(-.75 * g - 2.9 * up - 1.05 * dn, .25 * g - .1 * up + .35 * dn, 0), foreR=(-.55 * g - .9 * up - .1 * dn, 0, 0), armL=(-.75 * g - .3 * up + .35 * dn, -.25 * g - .55 * up - .4 * dn, 0), foreL=(-.55 * g - .7 * up - .5 * dn, 0, 0), thighL=(-.05 - .2 * up - 1.0 * dn, 0, 0), shinL=(.2 + .3 * up + 1.25 * dn, 0, 0), thighR=(-.05 + .15 * up - .15 * dn, 0, 0), shinR=(.2 + .1 * up + .75 * dn, 0, 0))
    def roar(t):
        u = keys(t, (0, 0.), (.25, 1.), (.8, 1.), (1, 0.)); s = sin(t * 60) * .03 * u; g = 1 - u; return pose(root=(-.05 * u, 0, 0, 0, 0, -.05 * u), chest=(-.32 * u + s, 0, s), head=(-.35 * u, 0, s * 2), armL=(-.75 * g - .55 * u, -.25 * g - .85 * u, 0), armR=(-.75 * g - .55 * u, .25 * g + .85 * u, 0), foreL=(-.55 * g - 1.0 * u + s, 0, 0), foreR=(-.55 * g - 1.0 * u - s, 0, 0), thighL=(-.12, -.12 * u, 0), thighR=(-.12, .12 * u, 0), shinL=(.24, 0, 0), shinR=(.24, 0, 0))
    def die(t):
        a = st(0, .28, t); b = st(.3, .72, t); bo = .12 * abs(sin(PI * st(.72, .95, t))); return pose(root=(-.12 * a - 1.36 * b + bo * .3, 0, .15 * sin(t * 22) * a * (1 - b), 0, .5 * b, -.12 * a - .55 * b + bo), chest=(-.3 * a * (1 - b) - .05 * b, 0, .25 * a * (1 - b)), head=(-.4 * a * (1 - b) - .15 * b, 0, .3 * b), armL=(-.75 - 1.0 * a + .6 * b, -.25 - 1.0 * a, 0), armR=(-.75 - .8 * a + .5 * b, .25 + 1.05 * a, 0), foreL=(-.55 + .3 * a, 0, 0), foreR=(-.55 + .3 * a, 0, 0), thighL=(-.1 - .55 * b, -.2 * b, 0), thighR=(.25 * a - .4 * b, .2 * b, 0), shinL=(.3 + .7 * b, 0, 0), shinR=(.2 + .3 * b, 0, 0))
    m.anim("run", 38, 30, True, walk); m.anim("punch", 48, 30, False, punch); m.anim("roar", 48, 30, False, roar); m.anim("die", 54, 30, False, die); return m
