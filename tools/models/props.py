"""Tyres, gates, prizes, vehicles and the two bridges."""
from base import *
sin, cos = math.sin, math.cos
X90, Y90, Z90 = (PI / 2, 0, 0), (0, PI / 2, 0), (0, 0, PI / 2)
RUB, GUN, STEEL = (40, 40, 46), (58, 62, 74), (150, 158, 172); BLUE, SKYB, DEEPB = (30, 112, 214), (62, 176, 226), (22, 66, 150); GOLD, YEL = (244, 190, 70), (250, 206, 60); REDP, REDD = (202, 40, 34), (138, 24, 26)

def tyre():
    """lying flat, radius 1.3, height .92, tread all round"""
    m = Model("tyre", nl=2, ao=.9, aod=.5, floor=0.); n = lambda l: [40, 20][l]
    prof = [(.70, .16), (.74, .07), (.86, .02), (1.02, .0), (1.13, .035), (1.2, .12), (1.225, .24), (1.225, .68), (1.2, .8), (1.13, .885), (1.02, .92), (.86, .90), (.74, .85), (.70, .76)]
    m.prim(lambda l: lathe(prof, n(l)), RUB, rough=.72); m.prim(lambda l: lathe([(.0, .5), (.24, .5), (.3, .56), (.36, .5), (.6, .55), (.7, .72), (.735, .845)][::1], n(l)), (112, 84, 62), rough=.45, metal=.5); m.prim(lambda l: lathe([(.735, .845), (.77, .875), (.8, .87), (.78, .84)], n(l)), (190, 150, 90), rough=.35, metal=.7)
    m.prim(lambda l: at(cyl(.13, .11, .1, 10, .02), (0, 0, .54)), (70, 56, 48), rough=.4, metal=.6)
    def lugs(l):
        if l: return join(*[at(cube(.13, .34, .4, 0, 0), (cos(a) * 1.235, sin(a) * 1.235, z), (.0, 0, a)) for i in range(12) for z, a in ((.25, 2 * PI * i / 12), (.67, 2 * PI * (i + .5) / 12))])
        o = []
        for i in range(22):
            for k, z in ((0, .235), (1, .685)): a = 2 * PI * (i + .5 * k) / 22; o.append(at(at(cube(.15, .235, .40, .03, 1), (0, 0, 0), ((-.42 if k else .42), 0, 0)), (cos(a) * 1.235, sin(a) * 1.235, z), (0, 0, a)))
            a = 2 * PI * i / 22; o.append(at(cube(.09, .1, .3, .02, 1), (cos(a) * 1.21, sin(a) * 1.21, .46), (.6, 0, a)))
        return join(*o)
    m.prim(lugs, (52, 52, 60), rough=.62); return m
def chunk():
    m = Model("chunk", ao=.4, aod=.4); m.prim(at(join(cube(.42, .2, .3, .05, 1), at(cube(.16, .26, .16, .03, 1), (.12, .06, .1), (.3, .2, 0))), (0, 0, 0)), (36, 34, 38), rough=.8); return m
def splinter():
    m = Model("splinter", ao=0); m.prim(cube(.12, .5, .16, .02, 1), (230, 232, 240), rough=.4); return m
def post(name, c, d):
    m = Model(name, ao=.8, aod=.5, floor=0.); m.prim(at(cube(.46, .46, .22, .05, 2), (0, 0, .11)), d, rough=.4); m.prim(at(cube(.3, .3, 3.1, .045, 2), (0, 0, 1.7)), c, rough=.35); m.prim(at(cube(.42, .42, .2, .05, 2), (0, 0, 3.2)), c, rough=.35); m.prim(at(cube(.36, .36, .1, .03, 1), (0, 0, 2.55)), d, rough=.4); m.prim(at(cube(.36, .36, .1, .03, 1), (0, 0, .75)), d, rough=.4)
    m.prim(join(*[at(cyl(.045, .045, .05, 8, .012), (x, -.155, z), X90) for z in (.45, 2.85) for x in (0,)]), (226, 230, 240), rough=.3, metal=.7); return m
def postblue(): return post("postblue", (28, 100, 220), (18, 64, 160))
def postred(): return post("postred", (214, 40, 36), (150, 22, 24))

def rifle():
    """the blue assault rifle prize, 3 m long, muzzle to +X so it reads from the side"""
    m = Model("rifle", ao=.6, aod=.4); B, G, L = (28, 122, 226), (66, 70, 84), (128, 136, 152)
    m.prim(at(prism([(-1.5, -.34), (-1.42, .1), (-.62, .12), (-.55, -.06), (-.95, -.12), (-1.18, -.36)], .15, .035, 2)), B, rough=.32); m.prim(at(cube(.05, .17, .46, .02, 1), (-1.49, 0, -.11), (0, .15, 0)), G, rough=.6)
    m.prim(at(cube(.95, .17, .27, .04, 2), (-.17, 0, .06)), G, rough=.38, metal=.5); m.prim(at(cube(.6, .19, .12, .03, 1), (-.12, 0, -.07)), L, rough=.35, metal=.6); m.prim(at(cube(.78, .2, .25, .05, 2), (.62, 0, .05)), B, rough=.3); m.prim(join(*[at(cube(.07, .215, .1, .02, 1), (.36 + i * .17, 0, .06)) for i in range(4)]), (16, 78, 160), rough=.4)
    m.prim(at(cyl(.045, .045, .62, 12, .01), (1.25, 0, .08), Y90), G, rough=.3, metal=.8); m.prim(at(cyl(.075, .075, .24, 12, .02), (1.48, 0, .08), Y90), (40, 42, 52), rough=.35, metal=.7); m.prim(at(cube(.05, .06, .2, .015, 1), (1.1, 0, .2)), G, rough=.4, metal=.5)
    m.prim(at(prism([(.0, 0), (.22, 0), (.3, -.52), (.06, -.56)], .12, .025, 1), (-.02, 0, -.1)), (190, 200, 216), rough=.35, metal=.6); m.prim(at(prism([(-.0, 0), (.17, 0), (.05, -.4), (-.14, -.36)], .12, .03, 2), (-.55, 0, -.06)), G, rough=.6); m.prim(at(tube([(-.36, 0, -.1), (-.3, 0, -.24), (-.12, 0, -.24), (-.06, 0, -.1)], .02, 6)), G, rough=.4, metal=.5)
    m.prim(at(cube(1.0, .07, .05, .012, 1), (.0, 0, .22)), (44, 46, 56), rough=.4, metal=.5); m.prim(at(cyl(.095, .095, .46, 14, .025), (-.1, 0, .37), Y90), (44, 46, 58), rough=.3, metal=.5); m.prim(at(cyl(.11, .11, .1, 14, .02), (.16, 0, .37), Y90), B, rough=.3); m.prim(at(cyl(.08, .08, .02, 14), (.215, 0, .37), Y90), (120, 230, 255), rough=.1, emis=.5); m.prim(join(at(cube(.06, .06, .12, .01, 1), (-.2, 0, .27)), at(cube(.06, .06, .12, .01, 1), (.02, 0, .27))), G, rough=.4); return m

def wheel(r, w, n, hub, off=0): # axle along X
    return [(at(lathe([(r * .56, -w * .42), (r * .9, -w * .5), (r, -w * .34), (r, w * .34), (r * .9, w * .5), (r * .56, w * .42)], n), rot=Y90), RUB, .75, 0), (at(join(*[at(cube(.13 * r, .2 * r, w * .92, .02, 1), (cos(a) * r, sin(a) * r, 0), (0, 0, a)) for a in [2 * PI * i / 14 for i in range(14)]]), rot=Y90), (54, 54, 60), .7, 0), (at(lathe([(0, -w * .46), (r * .2, -w * .46), (r * .28, -w * .3), (r * .5, -w * .34), (r * .58, -w * .44), (r * .58, w * .44), (r * .5, w * .34), (r * .28, w * .3), (r * .2, w * .46), (0, w * .46)], n), rot=Y90), hub, .35, .4)]
def put(m, parts, loc, w=None):
    for mesh, c, r, me in parts: m.prim(at(mesh, loc), c, w, r, me)
def turret_gun(m, loc, w, s=1.):
    x, y, z = loc; q = lambda p: (x + p[0] * s, y + p[1] * s, z + p[2] * s); m.prim(at(cyl(.1 * s, .14 * s, .34 * s, 12, .02), q((0, 0, -.15))), GUN, w, .4, .5); m.prim(at(cube(.24 * s, .6 * s, .24 * s, .04, 2), q((0, -.1, .12))), GUN, w, .35, .5); m.prim(at(cube(.2 * s, .3 * s, .2 * s, .03, 1), q((.22, 0, .1))), GOLD, w, .4, .4); m.prim(join(*[at(cyl(.035 * s, .035 * s, .8 * s, 7), q((dx, -.75, .12 + dz)), X90) for dx, dz in ((-.05, .05), (.05, .05), (-.05, -.05), (.05, -.05))]), (90, 98, 116), w, .3, .8); m.prim(at(cyl(.1 * s, .1 * s, .12 * s, 12, .02), q((0, -1.12, .12)), X90), GUN, w, .35, .7)

def jeep():
    B = [("root", -1, (0, 0, .5)), ("wheels", 0, (0, 0, 0)), ("fl", 0, (0, -1.0, .42)), ("rl", 0, (0, .95, .42)), ("gun", 0, (0, .55, 1.75))]; m = Model("jeep", B, 1, .9, .7, floor=0., meta=dict(muzzle=[0, 1.87, 1.15])); C = (38, 150, 206); D = (24, 100, 156); r = m.b("root")
    m.prim(at(cube(1.5, 3.0, .42, .09, 3), (0, 0, .72)), C, r, .3); m.prim(at(cube(1.36, 1.15, .34, .1, 3), (0, -.95, 1.02)), C, r, .3); m.prim(at(cube(1.5, .12, .5, .05, 2), (0, -1.52, .9)), (210, 224, 236), r, .3, .3); m.prim(join(*[at(cube(.07, .06, .32, .02, 1), (-.36 + i * .12, -1.59, .92)) for i in range(7)]), (34, 40, 52), r, .5)
    m.prim(both(at(cyl(.15, .15, .1, 16, .03), (.56, -1.58, .98), X90)), (255, 244, 200), r, .15, 0, .55); m.prim(at(cube(1.75, .22, .2, .06, 2), (0, -1.68, .56)), (62, 66, 80), r, .4, .4); m.prim(at(cube(1.6, .2, .18, .05, 2), (0, 1.58, .6)), (62, 66, 80), r, .4, .4); m.prim(both(at(prism([(-.62, 0), (-.5, .3), (.42, .3), (.62, 0), (.5, 0), (.36, .2), (-.4, .2), (-.5, 0)], .46, .04, 2), (.86, 0, 0), (0, 0, PI / 2))), D, r, .35) if 0 else None
    for y in (-1.0, .95): m.prim(both(at(tube([(0, -.6, .02), (0, -.46, .36), (0, -.2, .5), (0, .2, .5), (0, .46, .36), (0, .6, .02)], .11, 8), (.84, y, .5), scl=(1.6, 1, 1))), D, r, .35)
    m.prim(at(cube(1.42, .07, .5, .03, 1), (0, -.38, 1.32), (.28, 0, 0)), D, r, .3); m.prim(at(cube(1.24, .05, .38, .02, 1), (0, -.405, 1.33), (.28, 0, 0)), (120, 200, 232), r, .08, .1); m.prim(both(at(cube(.36, .4, .42, .08, 2), (.36, .1, 1.08))), (92, 60, 44), r, .6); m.prim(at(cube(1.34, 1.5, .1, .03, 1), (0, .62, .95)), (46, 60, 80), r, .6)
    m.prim(both(at(cube(.09, 1.7, .36, .04, 2), (.71, .62, 1.05))), C, r, .3); m.prim(at(cube(1.5, .09, .36, .04, 2), (0, 1.46, 1.05)), C, r, .3); m.prim(tube([(.66, .32, 1.1), (.66, .34, 1.72), (.5, .36, 1.84), (-.5, .36, 1.84), (-.66, .34, 1.72), (-.66, .32, 1.1)], .055, 8), (44, 50, 64), r, .35, .5); m.prim(both(tube([(.62, .36, 1.8), (.66, 1.0, 1.5), (.68, 1.4, 1.2)], .045, 6)), (44, 50, 64), r, .35, .5)
    m.prim(at(join(torus(.3, .1, 18, 8), ), (0, 1.62, 1.12), X90), RUB, r, .7); m.prim(at(cyl(.2, .2, .1, 14, .02), (0, 1.64, 1.12), X90), GOLD, r, .35, .4); m.prim(both(at(cube(.26, .1, .5, .03, 1), (.5, 1.62, 1.1))), (112, 128, 80), r, .6); m.prim(join(at(cube(.5, .02, .1, 0, 0), (.0, -1.545, .68))), YEL, r, .4)
    for sx in (1, -1):
        for y, b in ((-1.0, "fl"), (.95, "rl")): put(m, wheel(.42, .36, 20, (222, 230, 240)), (sx * .84, y, .42), m.b(b))
    turret_gun(m, (0, .55, 1.98), m.b("gun"), 1.0); f = lambda t: 2 * PI * t; m.anim("run", 20, 30, True, lambda t: {"root": (.012 * sin(f(t)), .012 * sin(f(t) * 2 + 1), 0, 0, 0, .025 * sin(f(t) * 2)), "fl": (f(t), 0, 0), "rl": (f(t), 0, 0), "gun": (0, 0, 0, 0, .03 * (sin(f(t) * 4) > 0), 0)}); return m

def bike():
    """three-wheeled gun bike with a side car"""
    B = [("root", -1, (0, 0, .5)), ("f", 0, (-.3, -1.05, .5)), ("r", 0, (-.3, .95, .5)), ("s", 0, (.95, .35, .4)), ("gun", 0, (.62, 0, 1.3))]; m = Model("bike", B, 1, .9, .6, floor=0., meta=dict(muzzle=[.62, 1.4, 1.3])); r = m.b("root"); C = (52, 168, 226); x = -.3
    m.prim(at(cube(.42, 1.15, .4, .13, 3), (x, -.1, 1.0)), C, r, .28); m.prim(at(cube(.46, .62, .3, .1, 3), (x, .62, 1.02)), (64, 48, 44), r, .6); m.prim(at(cube(.4, .62, .46, .08, 2), (x, 0, .62)), (92, 98, 116), r, .35, .6); m.prim(join(*[at(cube(.5, .5, .035, .01, 1), (x, 0, .5 + i * .08)) for i in range(4)]), STEEL, r, .3, .7); m.prim(at(cube(.36, .5, .2, .07, 2), (x, 1.02, 1.12)), C, r, .3)
    m.prim(both(at(tube([(.16, -.6, 1.25), (.17, -.85, .9), (.17, -1.05, .5)], .05, 8), (0, 0, 0))) if 0 else join(*[tube([(x + s * .2, -.55, 1.28), (x + s * .21, -.85, .85), (x + s * .21, -1.05, .5)], .05, 8) for s in (1, -1)]), STEEL, r, .3, .8); m.prim(tube([(x - .5, -.3, 1.45), (x - .3, -.48, 1.42), (x, -.56, 1.34), (x + .3, -.48, 1.42), (x + .5, -.3, 1.45)], .045, 8), GUN, r, .4, .5); m.prim(at(cyl(.17, .13, .16, 16, .04), (x, -.78, 1.18), X90), (226, 232, 240), r, .3, .5); m.prim(at(cyl(.13, .13, .03, 16), (x, -.865, 1.18), X90), (255, 240, 180), r, .2, 0, .8)
    m.prim(join(*[tube([(x + s * .24, .1, .42), (x + s * .3, .6, .4), (x + s * .3, 1.35, .5)], .06, 8) for s in (-1,)]), GOLD, r, .3, .7)
    S_ = lambda p: smax(ell(p, (.62, .2, .72), (.44, .98, .42)), p[2] - .92, .06); m.sdf(S_, (.05, -1, .2), (1.2, 1.4, 1.2), .05, 700, lambda V: cmix2(C, YEL, (np.abs(V[2] - .66) < .05) * 1.), r, .28); m.prim(at(cube(.5, .7, .1, .04, 1), (.62, .3, .92)), (54, 44, 48), r, .7); m.prim(at(tube([(.62 + cos(a) * .34, .2 + sin(a) * .74, .93) for a in np.linspace(0, 2 * PI, 22, endpoint=False)], .045, 6, closed=True)), STEEL, r, .3, .6)
    for loc, b, rad, w in (((x, -1.05, .5), "f", .5, .3), ((x, .95, .5), "r", .5, .36), ((1.12, .35, .4), "s", .4, .28)): put(m, wheel(rad, w, 20, GOLD), loc, m.b(b))
    turret_gun(m, (.62, -.22, 1.2), m.b("gun"), .95); f = lambda t: 2 * PI * t; m.anim("run", 18, 30, True, lambda t: {"root": (.015 * sin(f(t) * 2), .02 * sin(f(t)), 0, 0, 0, .02 * sin(f(t) * 2)), **{k: (f(t), 0, 0) for k in "frs"}, "gun": (0, 0, 0, 0, .03 * (sin(f(t) * 4) > 0), 0)}); return m
def cmix2(a, b, t): a, b = np.array(a, float).reshape(3, 1), np.array(b, float).reshape(3, 1); return a + (b - a) * t

def heli():
    B = [("root", -1, (0, 0, 1.0)), ("rotor", 0, (0, .1, 2.0)), ("tail", 0, (.16, 2.72, 1.62)), ("gun", 0, (0, -1.35, .5))]; m = Model("heli", B, 1, .85, .8, meta=dict(muzzle=[0, .4, 2.0])); r = m.b("root"); C = (28, 92, 220); D = (18, 58, 150)
    f = lambda p: smin(smin(ell(p, (0, -.35, 1.05), (.5, 1.25, .52)), ell(p, (0, .35, 1.32), (.46, .85, .42)), .2), cone(p, (0, .9, 1.25), (0, 2.6, 1.45), .3, .12), .25); m.sdf(f, (-.8, -1.8, .3), (.8, 3.0, 2.0), .055, 1700, lambda V: cmix2(C, D, sstep(.95, .75, V[2]) * .8), r, .28)
    g = lambda p: smin(ell(p, (0, -.92, 1.28), (.34, .56, .34)), ell(p, (0, -.3, 1.52), (.32, .5, .28)), .06); m.sdf(g, (-.6, -1.7, .7), (.6, .4, 2.0), .045, 700, (30, 44, 66), r, .08, .2); m.prim(join(*[tube([(-.34, y, z - .06), (-.2, y, z + .24), (0, y, z + .31), (.2, y, z + .24), (.34, y, z - .06)], .028, 6) for y, z in ((-.62, 1.36), (-.08, 1.52))]), YEL, r, .4)
    m.prim(join(at(prism([(-.1, 0), (.34, 0), (.5, .78), (.18, .8)], .09, .03, 2), (0, 2.35, 1.45), Z90), at(cube(1.1, .3, .07, .03, 2), (0, 2.3, 1.42))), C, r, .3); m.prim(at(prism([(.17, .6), (.46, .6), (.5, .78), (.18, .8)], .1, .02, 1), (0, 2.35, 1.45), Z90), YEL, r, .4)
    m.prim(at(cube(2.7, .5, .1, .04, 2), (0, .05, 1.02)), C, r, .3); 
    for sx in (1, -1):
        for xx in (.82, 1.28): m.prim(at(cyl(.2, .2, .82, 16, .05), (sx * xx, .0, .78), X90), D if xx < 1 else C, r, .3); m.prim(at(cyl(.12, .2, .16, 16, .02), (sx * xx, -.47, .78), X90), YEL, r, .35); m.prim(at(cube(.08, .3, .2, .02, 1), (sx * xx, .05, .94)), GUN, r, .4)
        m.prim(at(cyl(.16, .2, .9, 14, .05), (sx * .42, .5, 1.52), X90), D, r, .3); m.prim(at(cyl(.12, .12, .06, 14), (sx * .42, .04, 1.52), X90), (24, 26, 34), r, .5); m.prim(tube([(sx * .36, -.6, .66), (sx * .52, -.65, .3)], .045, 6), GUN, r, .4, .5); m.prim(at(cyl(.15, .15, .12, 14, .03), (sx * .54, -.65, .2), Y90), RUB, r, .7)
    m.prim(at(cyl(.1, .14, .4, 12, .02), (0, .1, 1.86)), GUN, r, .35, .6); o = m.b("rotor"); m.prim(at(cyl(.2, .2, .14, 14, .03), (0, .1, 2.06)), YEL, o, .35, .4); m.prim(join(*[at(at(cube(2.3, .2, .045, .015, 1), (1.3, 0, 0), (.1, 0, 0)), (0, .1, 2.08), (0, 0, PI / 2 * i + .5)) for i in range(4)]), (66, 48, 44), o, .5); m.prim(join(*[at(at(cube(.26, .205, .05, .015, 1), (2.36, 0, 0), (.1, 0, 0)), (0, .1, 2.08), (0, 0, PI / 2 * i + .5)) for i in range(4)]), YEL, o, .5)
    t_ = m.b("tail"); m.prim(join(*[at(at(cube(.03, .1, .9, .01, 1), (0, 0, 0)), (.14, 2.72, 2.05), (PI / 2 * i, 0, 0)) for i in range(2)]), (66, 48, 44), t_, .5); m.prim(at(cyl(.08, .08, .1, 10, .02), (.12, 2.72, 2.05), Y90), YEL, t_, .4); m.bones[2] = ("tail", 0, (.14, 2.72, 2.05)); k = m.b("gun"); m.prim(join(at(cyl(.05, .05, .8, 8), (0, -1.55, .52), X90), at(sphere(.17, 12, 8), (0, -1.15, .58))), GUN, k, .35, .6)
    f2 = lambda t: 2 * PI * t; m.anim("run", 12, 30, True, lambda t: {"root": (.03 * 0, .025 * sin(f2(t)) * 0, 0), "rotor": (0, 0, f2(t)), "tail": (f2(t), 0, 0)}); return m

def tank():
    B = [("root", -1, (0, 0, .5)), ("turret", 0, (0, .15, 1.2)), ("barrel", 1, (0, -.6, 1.55))]; m = Model("tank", B, 1, .9, .8, floor=0., meta=dict(muzzle=[0, 1.6, 3.0])); r, t_, b_ = m.b("root"), m.b("turret"), m.b("barrel"); C, D = (40, 126, 220), (24, 78, 160)
    m.prim(at(cube(1.7, 3.2, .5, .1, 3, (1, .92)), (0, 0, .92)), C, r, .32); m.prim(at(cube(1.5, .8, .4, .08, 2), (0, -1.45, .74), (.5, 0, 0)), D, r, .35)
    for sx in (1, -1):
        L = [(1.62 * cos(a) if abs(cos(a)) > .3 else 1.62 * cos(a), .4 + .38 * sin(a)) for a in np.linspace(0, 2 * PI, 28, endpoint=False)]; pts = [(sx * 1.02, max(-1.25, min(1.25, 3 * cos(a))) + .4 * cos(a), .42 + .4 * sin(a)) for a in np.linspace(0, 2 * PI, 36, endpoint=False)]
        m.prim(at(prism([(-1.25 - .4 * cos(a), .42 + .4 * sin(a)) for a in np.linspace(-PI / 2, PI / 2, 9)] + [(1.25 + .4 * cos(a), .42 + .4 * sin(a)) for a in np.linspace(PI / 2, -PI / 2, 9)], .52, .03, 1), (sx * 1.02, 0, 0), Z90), (46, 46, 54), r, .7)
        o = []
        for i in range(30):
            s = i / 30 * (5.0 + 2 * PI * .42); 
            if s < 2.5: p, a = (-1.25 + s, .84), 0
            elif s < 2.5 + PI * .42: q = (s - 2.5) / .42; p, a = (1.25 + .42 * sin(q), .42 + .42 * cos(q)), -q
            elif s < 5 + PI * .42: p, a = (1.25 - (s - 2.5 - PI * .42), 0.), PI
            else: q = (s - 5 - PI * .42) / .42; p, a = (-1.25 - .42 * sin(q), .42 - .42 * cos(q)), PI - q
            o.append(at(cube(.58, .13, .07, .015, 1), (sx * 1.02, p[0], p[1]), (a, 0, 0)))
        m.prim(join(*o), (64, 64, 72), r, .6, .3); m.prim(join(*[at(cyl(.26, .26, .08, 16, .02), (sx * 1.3, y, .42), Y90) for y in (-1.2, -.6, 0, .6, 1.2)]), YEL, r, .4); m.prim(join(*[at(cyl(.1, .1, .12, 10, .02), (sx * 1.32, y, .42), Y90) for y in (-1.2, -.6, 0, .6, 1.2)]), GUN, r, .4, .5); m.prim(at(cube(.62, 3.3, .1, .04, 2), (sx * 1.02, 0, .95)), C, r, .32)
    m.sdf(lambda p: smax(ell(p, (0, .15, 1.38), (.86, 1.02, .48)), 1.18 - p[2], .06), (-1.1, -1.2, 1.0), (1.1, 1.5, 2.1), .055, 800, C, t_, .3); m.prim(at(cyl(.3, .3, .16, 18, .04), (.24, .3, 1.88)), D, t_, .35); m.prim(at(cube(1.2, .5, .34, .08, 2), (0, 1.05, 1.42)), D, t_, .35); m.prim(at(cyl(.17, .14, 2.0, 16, .02), (0, -1.6, 1.52), X90), C, b_, .3); m.prim(at(cyl(.21, .21, .42, 16, .05), (0, -2.65, 1.52), X90), GUN, b_, .35, .6); m.prim(at(cube(.6, .36, .46, .1, 2), (0, -.72, 1.5)), D, t_, .35); m.prim(at(cyl(.22, .22, .02, 5), (-.84, .15, 1.42), (0, -PI / 2 + .25, 0)), YEL, t_, .4)
    turret_gun(m, (-.32, .1, 1.98), t_, .6); f = lambda t: 2 * PI * t; m.anim("run", 20, 30, True, lambda t: {"root": (.012 * sin(f(t)), .01 * sin(f(t) * 2), 0, 0, 0, .015 * sin(f(t) * 3))}); return m

# ---------- bridges: one 64 m span each, deck surface itself is drawn by the game ----------
SPAN = 64
def bay():
    m = Model("bay", ao=.75, aod=1.6, floor=0.); R, D, L = (196, 40, 34), (142, 26, 26), (208, 52, 42); C = (150, 150, 162); H = SPAN / 2
    for sx in (1, -1):
        m.prim(at(cube(.26, SPAN, .3, .04, 1), (sx * 6.16, 0, .1)), (190, 192, 202), rough=.7)                                     # kerb
        # inner guard rail
        m.prim(join(*[at(cube(.12, .12, .95, .015, 1), (sx * 6.2, -H + 1 + 2 * i, .6)) for i in range(32)]), R, rough=.4); m.prim(at(cube(.16, SPAN, .13, .03, 1), (sx * 6.2, 0, 1.08)), L, rough=.35); m.prim(at(cube(.09, SPAN, .08, 0, 0), (sx * 6.2, 0, .72)), R, rough=.4)
        # outer railing with lattice
        m.prim(join(*[at(cube(.15, .15, 1.45, .02, 1), (sx * 8.6, -H + 2 + 4 * i, .72)) for i in range(16)]), R, rough=.4); m.prim(at(cube(.2, SPAN, .14, .03, 1), (sx * 8.6, 0, 1.45)), L, rough=.35); m.prim(at(cube(.09, SPAN, .08, 0, 0), (sx * 8.6, 0, .95)), R, rough=.4); m.prim(at(cube(.09, SPAN, .08, 0, 0), (sx * 8.6, 0, .45)), R, rough=.4); m.prim(join(*[at(cube(.045, .05, 1.3, 0, 0), (sx * 8.6, -H + .5 + i, .72)) for i in range(64) if i % 4 != 1]), D, rough=.5)
        m.prim(at(cube(.7, SPAN, 2.4, .08, 1), (sx * 9.05, 0, -1.24)), D, rough=.5); m.prim(join(*[at(cube(.5, .3, 2.5, .03, 1), (sx * 9.3, -H + 4 + 8 * i, -1.2)) for i in range(8)]), R, rough=.5)
        # art deco tower, at the joint between two spans
        W = (sx * 10.6, 0); y0 = -H + 10; 
        m.prim(at(cube(2.9, 4.2, 74, .12, 1), (W[0], y0, 0)), D, rough=.55); m.prim(join(*[at(cube(3.2, .5, 74, .06, 1), (W[0], y0 + dy, 0)) for dy in (-1.75, -.6, .6, 1.75)]), R, rough=.5); m.prim(join(*[at(cube(.5, 4.5, 74, .06, 1), (W[0] + dx, y0, 0)) for dx in (-1.2, 0, 1.2)]), R, rough=.5); m.prim(join(*[at(cube(3.7, 5.0, .7, .1, 1), (W[0], y0, z)) for z in (-.35, 10, 22, 34)]), L, rough=.45)
        # walkway that bends round the tower foot
        m.prim(at(cube(4.6, 7.4, .3, .05, 1), (sx * 10.2, y0, -.2)), C, rough=.8); b = [(sx * 8.6, y0 - 3.7), (sx * 12.5, y0 - 3.7), (sx * 12.5, y0 + 3.7), (sx * 8.6, y0 + 3.7)]
        for z, r_ in ((1.45, .085), (.95, .05), (.45, .05)): m.prim(tube([(x, y, z) for x, y in b], r_, 5), L if z > 1 else R, rough=.4)
        m.prim(join(*[at(cube(.12, .12, 1.45, .02, 1), (x, y, .72)) for x, y in [(sx * (8.6 + i * 1.3), y0 + s * 3.7) for i in range(4) for s in (1, -1)] + [(sx * 12.5, y0 - 1.9 + 1.9 * i) for i in range(3)]]), R, rough=.4)
    y0 = -H + 10; m.prim(join(*[at(cube(18.6, 2.6, 3.4, .2, 1), (0, y0, z)) for z in (22, 33)]), R, rough=.5); return m
def cables():
    """main cables and hangers; kept apart from the span because they cast no shadow"""
    m = Model("cables", ao=.3, aod=1.); R, D, L = (196, 40, 34), (142, 26, 26), (208, 52, 42); H = SPAN / 2
    for sx in (1, -1):
        # suspension: rope-laid main cable and hangers
        zc = lambda y: 7.5 + 32 * (abs(y) / H) ** 2; P = [(sx * 9.1, y, zc(y)) for y in np.linspace(-H, H, 49)]; m.prim(tube(P, .2, 8, caps=False), R, rough=.45)
        T = [Vector(p) for p in P]; co = []
        for k in range(3): co.append(tube([tuple(Vector(P[0]).lerp(Vector(P[0]), 0) + Vector((0, 0, 0)))] and [(sx * 9.1 + cos(y * 2.945 + k * 2.094) * .13, y, zc(y) + sin(y * 2.945 + k * 2.094) * .13) for y in np.linspace(-H, H, 220)], .15, 5, caps=False))
        m.prim(join(*co), L, rough=.45); m.prim(join(*[tube([(sx * 9.1, y, -.4), (sx * 9.1, y, zc(y))], .07, 6, caps=False) for y in [-H + 4 + 8 * i for i in range(8)]]), R, rough=.45); m.prim(join(*[at(cyl(.14, .14, .5, 8, .03), (sx * 9.1, y, .3)) for y in [-H + 4 + 8 * i for i in range(8)]]), D, rough=.5)
    return m
def canyon():
    m = Model("canyon", ao=.75, aod=1.5, floor=0.); C, D, W = (226, 204, 176), (178, 150, 122), (240, 228, 208); BR = (120, 84, 58); H = SPAN / 2
    for sx in (1, -1):
        m.prim(at(cube(.4, SPAN, .36, .05, 1), (sx * 6.2, 0, .1)), W, rough=.8); m.prim(at(cube(.8, SPAN, 3.2, .1, 1), (sx * 9.0, 0, -1.62)), D, rough=.85); m.prim(at(cube(.6, SPAN, .3, .05, 1), (sx * 8.7, 0, .1)), C, rough=.8)
        m.prim(join(*[at(cube(.34, .34, 1.7, .05, 1, .82), (sx * 8.7, -H + 2 + 4 * i, .8)) for i in range(16)]), W, rough=.75); m.prim(join(*[at(cube(.42, .42, .16, .04, 1), (sx * 8.7, -H + 2 + 4 * i, 1.68)) for i in range(16)]), BR, rough=.6)
        for z in (1.35, .85): m.prim(join(*[tube([(sx * 8.7, -H + 2 + 4 * i + 4 * u, z - .16 * sin(PI * u)) for u in (0, .25, .5, .75, 1)], .055, 5, caps=False) for i in range(-1, 16) if i >= 0 or 1]), BR, rough=.7)
        m.prim(at(cube(3.4, 4.6, 60, .3, 1, 1.0), (sx * 7.6, -H + 12, -31.6)), D, rough=.9); m.prim(at(cube(4.4, 5.6, 1.4, .2, 1), (sx * 7.6, -H + 12, -2.4)), C, rough=.85)
        for y in (-H + 12, 12): m.prim(at(cube(.3, .3, 5.2, .06, 1), (sx * 9.0, y, 2.6)), (92, 96, 108), rough=.4, metal=.4); m.prim(at(cube(1.7, .26, .2, .05, 1), (sx * 8.25, y, 5.2)), (92, 96, 108), rough=.4, metal=.4); m.prim(at(cube(.8, .34, .12, .03, 1), (sx * 7.6, y, 5.08)), (255, 240, 200), rough=.3, emis=.4)
    return m
def divider():
    """8 m of the gap between two lanes: low walls either side, open ground far below"""
    m = Model("divider", ao=.8, aod=1.2); W, D = (238, 224, 200), (172, 142, 112)
    for sx in (1, -1): m.prim(at(cube(.32, 8, 1.0, .05, 1), (sx * .62, 0, .42)), W, rough=.8); m.prim(at(cube(.42, 8, .16, .04, 1), (sx * .62, 0, .96)), (206, 178, 146), rough=.75); m.prim(at(cube(.3, 8, 3.4, 0, 0), (sx * .63, 0, -1.75)), D, rough=.9)
    return m
def dividerend():
    m = Model("dividerend", ao=.8, aod=1.2, floor=0.); m.prim(at(cube(1.66, .5, 1.25, .08, 2), (0, 0, .55)), (240, 228, 208), rough=.75); m.prim(at(cube(1.5, .06, .5, .02, 1), (0, -.26, .62)), YEL, rough=.5); m.prim(join(*[at(prism([(-.16, -.25), (.04, -.25), (.2, .25), (0, .25)], .03), (-.55 + .37 * i, -.29, .62)) for i in range(4)]), (40, 40, 48), rough=.5); return m
