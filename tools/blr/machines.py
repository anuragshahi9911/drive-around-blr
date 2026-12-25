"""Two-wheelers of Bengaluru -> public/wheels/wheels.bin: commuter motorbike, gearless scooter, electric scooter, sporty bike, the old classic; and the plain bicycle that was there before (raw/wheels/sf.bin).
x: left in the data (on the mirrored screen the rider's right), y up, z ahead; the origin lies between the wheels. Nobody's badge on any of them. python3 machines.py [look]"""
import sys, os, shutil; import numpy as np
R = os.path.abspath(os.path.dirname(__file__) + '/../..'); sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), R + '/pipeline']
from common import pack, unpack; from kit import Mesh, shade
# materials: 0-15 as before (paint.ts, STUFF), 16.. new
P, TYRE, RUBBER, ALU, CHROME, SADDLE, TAIL, HEAD, WALL, RIM, AMBER, SPOKE, BRASS, GLASS, BLACK = range(15); BOX, ENGINE, SEAT, PLATE, INK, MIRROR, DEEP, DASH = range(16, 24); STEER, FRONT, REAR = 1, 2, 3
SHOW = {P: (.75, .12, .1), TYRE: (.08,) * 3, RUBBER: (.1,) * 3, ALU: (.6,) * 3, CHROME: (.8,) * 3, SADDLE: (.12,) * 3, TAIL: (.7, .05, .04), HEAD: (.95,) * 3, WALL: (.1,) * 3, RIM: (.55,) * 3, AMBER: (.9, .45, .08), SPOKE: (.7,) * 3, BRASS: (.7, .5, .2), GLASS: (.05, .06, .08), BLACK: (.13,) * 3, BOX: (.95, .4, .1), ENGINE: (.38, .38, .4), SEAT: (.09,) * 3, PLATE: (.92,) * 3, INK: (.05,) * 3, MIRROR: (.7, .8, .9), DEEP: (.25, .26, .28), DASH: (.2, .55, .8)}
GRIP = (.33, 1.0, .36)      # where the hands are, on all of them
def wheel(m, y, z, w, r, d, part, spokes=5, rim=.70, wire=False):
    n = (30, 16, 9, 7)[d]; h = w / 2; m.lathe([(-h * .82, r * rim), (-h, r * .84), (-h * .8, r * .955), (0, r), (h * .8, r * .955), (h, r * .84), (h * .82, r * rim)] if d < 2 else [(-h, r * rim), (-h, r * .96), (h, r * .96), (h, r * rim)], TYRE, (0, y, z), seg=n, hub=part)
    if d == 3: [m.lathe([(s * h * .7, r * rim), (s * h * .3, 0)][::-s], RIM, (0, y, z), seg=n, hub=part, flip=True) for s in (1, -1)]; return
    m.lathe([(-h * .84, r * rim), (-h * .6, r * (rim - .10)), (h * .6, r * (rim - .10)), (h * .84, r * rim)], RIM, (0, y, z), seg=n, hub=part, flip=False); m.lathe([(-h * .84, r * (rim + .03)), (-h * .84, r * rim), (-h * .35, r * (rim - .11)), (h * .35, r * (rim - .11)), (h * .84, r * rim), (h * .84, r * (rim + .03))], RIM, (0, y, z), seg=n, hub=part, flip=True)
    m.lathe([(-h * 1.1, 0), (-h * 1.1, .035), (-h * .5, .05), (h * .5, .05), (h * 1.1, .035), (h * 1.1, 0)], ALU, (0, y, z), seg=(12, 8, 5)[d], hub=part)
    if wire:
        k = (36, 18, 8)[d]
        for i in range(k): a = 2 * np.pi * i / k; b = a + (.5 if i % 2 else -.5); s = 1 if i % 4 < 2 else -1; m.tube([(s * .03, y + np.cos(b) * .045, z + np.sin(b) * .045), (0, y + np.cos(a) * r * (rim - .08), z + np.sin(a) * r * (rim - .08))], .0022 if d < 2 else .004, SPOKE, 3, cap=False, hub=part)
    else:
        for i in range(spokes):
            a = 2 * np.pi * i / spokes; c, s = np.cos(a), np.sin(a); L = lambda q, t: (y + c * q - s * t, z + s * q + c * t); t0, t1 = .024, .016; R1 = r * (rim - .08)
            for sg in (1, -1): x0, x1 = sg * h * .42, sg * h * .3; q = [(x0, *L(.03, -t0)), (x0, *L(.03, t0)), (x1, *L(R1, t1)), (x1, *L(R1, -t1))]; m.quad(*q[::-sg], RIM, hub=part)
            for tt in (1, -1): q = [(h * .42, *L(.03, tt * t0)), (-h * .42, *L(.03, tt * t0)), (-h * .3, *L(R1, tt * t1)), (h * .3, *L(R1, tt * t1))]; m.quad(*q[::-tt], RIM, hub=part)
def guard(m, y, z, r, w, a0, a1, d, mat=P, part=0, drop=.02):
    """A mudguard over the wheel; angles from straight ahead, upwards."""
    n = (14, 8, 4, 3)[d]; k = (6, 4, 2, 1)[d]; g = [[(w * np.sin(u), y + np.sin(t) * (r - drop * (1 - np.cos(u)) * 2), z + np.cos(t) * (r - drop * (1 - np.cos(u)) * 2)) for u in np.linspace(-1.25, 1.25, k + 1)] for t in np.radians(np.linspace(a0, a1, n + 1))]; m.surf(g, mat, flip=True, thick=.006 if d < 2 else .004, thick_mat=BLACK, smooth=60, hub=part)
def loft(m, S, mat, d, n=(18, 12, 8, 4), e=.62, part=0, cap=True, **k):
    """Rings along z: [(z, middle y, half width, half height)] with round corners."""
    q = n[d]; th = np.linspace(0, 2 * np.pi, q + 1); g = np.array([[(w * np.sign(np.cos(a)) * abs(np.cos(a)) ** e, y + h * np.sign(np.sin(a)) * abs(np.sin(a)) ** e, z) for a in th] for z, y, w, h in S]); fl = S[-1][0] < S[0][0]; m.surf(g, mat, flip=not fl, **{'smooth': 48, 'hub': part, **k})
    if cap and d < 3: m.poly(g[0][:-1] if S[-1][0] < S[0][0] else g[0][:-1][::-1], mat, hub=part); m.poly(g[-1][:-1][::-1] if S[-1][0] < S[0][0] else g[-1][:-1], mat, hub=part)
    return g
# strokes of the letters on a plate: a from left, b from top, both ends, 0 .. 1
SEG = dict(t=(0, 0, 1, 0), m=(0, .5, 1, .5), b=(0, 1, 1, 1), l=(0, 0, 0, .5), r=(1, 0, 1, .5), L=(0, .5, 0, 1), R=(1, .5, 1, 1), k=(1, 0, 0, .5), K=(0, .5, 1, 1))
FACE = {'0': 'tblrLR', '1': 'rR', '2': 'trmLb', '3': 'trmRb', '4': 'lmrR', '5': 'tlmRb', '6': 'tlmLRb', '7': 'trR', '8': 'tlrmLRb', '9': 'tlrmRb', 'K': 'lLkK', 'A': 'tlrmLR', 'H': 'lrmLR', 'E': 'tlmLb', 'J': 'rRbL', 'P': 'tlrmL', 'U': 'lLrRb'}; COUNT = [0]
def plates(m, y, z, d, front=None, t=0):
    if d > 2: return
    m.box(-.10, y - .055, z, .10, y + .055, z + .006, PLATE)
    if d > 1: return
    COUNT[0] += 1; k = COUNT[0]; q = .0028
    for text, top, w, h in (('KA' + ('01', '51', '03', '05')[k % 4] + ('HJ', 'EU', 'JP')[k % 3], y + .042, .0150, .032), (str(1000 + k * 2377 % 9000), y - .010, .0200, .034)):
        gap = w * .62; x0 = -(len(text) * (w + gap) - gap) / 2
        for i, c in enumerate(text):
            for g in FACE[c]:
                a, b, e, f = SEG[g]; x1, y1, x2, y2 = x0 + i * (w + gap) + a * w, top - b * h, x0 + i * (w + gap) + e * w, top - f * h; l = np.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / l * q, (y2 - y1) / l * q; A = (x1 - ux, y1 - uy); B = (x2 + ux, y2 + uy); n = (-uy, ux)
                P = [(A[0] + n[0], A[1] + n[1]), (B[0] + n[0], B[1] + n[1]), (B[0] - n[0], B[1] - n[1]), (A[0] - n[0], A[1] - n[1])]; area = sum(P[j][0] * P[(j + 1) % 4][1] - P[(j + 1) % 4][0] * P[j][1] for j in range(4)); P = P if area < 0 else P[::-1]
                m.quad(*[(u, v, z - .001) for u, v in P], INK)
def box(m, d):
    """What a delivery rider has behind him; its colour is up to the instance (0: none)."""
    if d == 3: m.box(-.22, .86, -.93, .22, 1.30, -.50, BOX); return
    r = .02 if d < 2 else 0; m.box(-.22, .86, -.93, .22, 1.30, -.50, BOX, r, seg=1); 
    if d < 2: m.box(-.228, 1.19, -.938, .228, 1.225, -.492, BOX, .01, seg=1); m.box(-.05, 1.12, -.945, .05, 1.20, -.93, BOX)
def ends(m, d, cowl=False, steel=False):
    """Bars, grips, levers, mirrors: what the hands are on."""
    if d == 3: m.tube([(-.36, 1.0, .33), (0, .97, .45), (.36, 1.0, .33)], .02, BLACK, 4, hub=STEER); return
    n = (10, 6, 4)[d]; b = CHROME if steel else BLACK
    for s in (1, -1):
        m.tube([(0, .955, .465), (s * .10, .965, .46), (s * .19, .992, .42), (s * .27, 1.0, .385)], .012, b, n, cap=False, hub=STEER); m.tube([(s * .265, 1.0, .387), (s * .385, .998, .333)], .0175, RUBBER, n, hub=STEER)
        if d < 2: m.tube([(s * .225, .995, .435), (s * .30, .985, .435), (s * .385, .975, .395)], .0065, ALU if d else CHROME, max(4, n - 3), hub=STEER); m.box(s * .205, .975, .385, s * .255, 1.025, .435, BLACK, .012 if d < 1 else 0, hub=STEER)
        if d < 1: m.box(s * .268, .987, .372, s * .262, 1.013, .398, BLACK, hub=STEER); m.box(s * .212, 1.015, .372, s * .228, 1.021, .384, TAIL if s < 0 else AMBER, hub=STEER)
        # mirrors: their glass looks back
        m.tube([(s * .22, 1.01, .41), (s * .245, 1.10, .42), (s * .30, 1.155, .40)], .006, BLACK, n - 2 if d < 2 else 3, hub=STEER); m.push(s * .335, 1.175, .40, ry=-s * .18, rx=.05); m.box(-.058, -.036, -.008, .058, .036, .022, BLACK, .016 if d < 2 else 0, seg=2 if d < 1 else 1, hub=STEER)
        if d < 2: g = np.linspace(0, 2 * np.pi, 15 if d < 1 else 9)[:-1]; m.poly([(.050 * np.sign(np.cos(a)) * abs(np.cos(a)) ** .6, .029 * np.sign(np.sin(a)) * abs(np.sin(a)) ** .6, -.0088) for a in g][::-1], MIRROR, hub=STEER)
        m.pop()
def fork(m, y, z, d, x=.07, top=(.90, .53), mat=ALU):
    if d > 2: m.tube([(0, y, z), (0, top[0], top[1])], .03, BLACK, 4, hub=STEER); return
    n = (10, 6, 4)[d]
    for s in (1, -1): q = lambda t: (s * x, y + (top[0] - y) * t, z + (top[1] - z) * t); m.tube([q(-.02), q(.5)], .022, mat, n, hub=STEER); m.tube([q(.48), q(1)], .016, CHROME, n, hub=STEER)
    m.box(-x - .02, top[0] - .03, top[1] - .03, x + .02, top[0], top[1] + .03, BLACK, hub=STEER)
def tails(m, y, z, d, w=.05, x=.11, blink=True):
    m.box(-w, y - .025, z - .012, w, y + .025, z + .03, TAIL, .01 if d < 2 else 0, seg=1)
    if blink and d < 3: [m.box(s * (x + .03), y - .045, z + .02, s * (x - .025), y - .015, z + .06, AMBER, .01 if d < 1 else 0) for s in (1, -1)]
def motor(d, kind):
    """kind: 'commuter', 'sport' or 'classic'."""
    m = Mesh(); sp, cl = kind == 'sport', kind == 'classic'; ZF, ZR = .78, -.49; r = .30; rr = .30; wf, wr = (.10, .14) if sp else (.09, .10) if cl else (.078, .088); n = (10, 6, 4, 3)[d]
    wheel(m, r, ZF, wf, r, d, FRONT, 3 if sp else 6, .68 if sp else .72, cl); wheel(m, rr, ZR, wr, rr, d, REAR, 3 if sp else 6, .66 if sp else .72, cl); fork(m, r, ZF, d); ends(m, d, steel=cl)
    guard(m, r, ZF, r + .035, wf * .62 + .012, 20 if not cl else -8, 165, d, P if not cl else P, STEER); guard(m, rr, ZR, rr + (.05 if not sp else .04), wr * .6 + .012, 60, 178 if not sp else 150, d, P if cl else BLACK)
    if d < 2: m.lathe([(-.006 + .045, .11), (.045, .06)], CHROME, (0, r, ZF), seg=16 if d < 1 else 9, hub=FRONT, thick=.004) ; m.box(.045, r + .05, ZF - .10, .075, r + .12, ZF - .04, BLACK, hub=STEER)
    # frame, engine, exhaust
    if d < 3:
        m.tube([(0, .84, .50), (0, .60, .42), (0, .30, .30), (0, .22, .12), (0, .22, -.18)], .021, BLACK, n); m.tube([(0, .86, .48), (0, .70, .2), (0, .66, -.15), (0, .72, -.62)], .024, BLACK, n)
        for s in (1, -1): m.tube([(s * .07, .27, -.12), (s * .085, rr, ZR)], .017, BLACK if not cl else CHROME, n); m.tube([(s * .10, rr + .03, ZR - .01), (s * .10, .66, ZR + .13)], .021, CHROME if d < 1 else ALU, n); m.tube([(s * .10, rr + .10, ZR + .015), (s * .10, .60, ZR + .11)], .030, TAIL if sp and d < 2 else BLACK, n) if not sp or d < 2 else None
    e = .02 if d < 1 else 0; m.box(-.12, .22, -.14, .12, .42, .22, ENGINE, .05 if d < 2 else 0, seg=2 if d < 1 else 1)
    if d < 2:
        m.push(0, .40, .16, rx=.32)
        for i in range(8 if d < 1 else 4): h = i * (.024 if d < 1 else .048); m.box(-.085, h, -.075, .085, h + (.014 if d < 1 else .03), .075, ENGINE if i % 2 == 0 or d < 1 else BLACK)
        m.box(-.06, 0, -.055, .06, .24, .055, BLACK); m.pop(); [m.lathe([(s * .11, .085), (s * .135, .075), (s * .14, 0)][::s], ENGINE if not cl else CHROME, (0, .31, .10), seg=16 if d < 1 else 9) for s in (1, -1)]; m.lathe([(-.135, 0), (-.13, .06), (-.115, .065)][::-1], ENGINE, (0, .29, -.08), seg=12, flip=True)
        m.tube([(-.16, .27, .03), (-.16, .26, .15)], .010, RUBBER, 5); m.tube([(-.13, .27, .03), (-.17, .27, .03)], .008, BLACK, 4); m.tube([(.0, .62, -.02), (-.0, .55, -.12)], .03, BLACK, n)
    X = .135; m.tube([(.03, .50, .24), (.06, .40, .33), (X - .02, .24, .26), (X, .22, .02), (X, .25, -.2)], .019, CHROME if not sp else ENGINE, n, cap=False); m.tube([(X, .25, -.18), (X + .005, .29, -.35), (X + .01, .35 if sp else .30, -.72 if not sp else -.60)], [.026, .043, .040], CHROME if cl else BLACK if not sp else ENGINE, n + 2)
    if d < 2 and not cl: m.tube([(X + .025, .32, -.36), (X + .03, .33, -.56)], .032, CHROME, n)
    # foot rests
    if d < 3: [(m.tube([(s * .08, .30, .10), (s * .19, .30, .12)], .012, RUBBER, n), m.tube([(s * .10, .36, -.24), (s * .19, .37, -.23)], .011, RUBBER, n)) for s in (1, -1)]
    # tank
    if cl: T = [(.46, .80, .03, .05), (.42, .81, .085, .085), (.32, .82, .13, .105), (.18, .81, .135, .10), (.04, .79, .105, .075), (-.05, .775, .06, .045)]
    elif sp: T = [(.47, .80, .05, .05), (.42, .83, .12, .09), (.32, .85, .165, .115), (.18, .83, .16, .115), (.04, .79, .11, .085), (-.04, .77, .085, .05)]
    else: T = [(.46, .81, .04, .05), (.41, .82, .10, .08), (.30, .83, .135, .095), (.14, .82, .135, .09), (.02, .79, .11, .07), (-.06, .775, .08, .045)]
    loft(m, T, P, d, e=.7)
    if d < 1: m.lathe([(0, .032), (.012, .03), (.014, 0)], CHROME, (0, .922 if not sp else .955, .27), 1, 14); [m.box(s * .139, .80, .16, s * .128, .845, .34, CHROME if cl else DEEP, .005) for s in (1, -1)] if not sp else None
    if sp and d < 3:      # shrouds beside the tank and a belly
        for s in (1, -1): m.surf([[(s * .165, .86, .44), (s * .175, .78, .20)], [(s * .18, .72, .58), (s * .19, .66, .26)], [(s * .13, .55, .48), (s * .13, .52, .28)]], P, flip=s < 0, thick=.01, thick_mat=BLACK)
        loft(m, [(.34, .24, .05, .05), (.25, .22, .11, .06), (.0, .20, .12, .06), (-.16, .21, .06, .04)], P, d)
    # side panels and tail
    if not cl:
        S = [(.02, .66, .10, .09), (-.18, .68, .115, .085), (-.40, .73, .105, .06), (-.62, .80, .07, .045), (-.74, .84, .035, .028)] if sp else [(.03, .64, .09, .10), (-.16, .64, .115, .10), (-.36, .69, .11, .07), (-.58, .73, .085, .05), (-.72, .755, .05, .035)]; loft(m, S, P, d); 
        if d < 2 and not sp: loft(m, [(.0, .56, .092, .06), (-.2, .56, .105, .06), (-.3, .60, .09, .05)], BLACK, d)
    elif d < 3: [m.box(s * .135, .50, -.26, s * .08, .68, -.02, P, .03 if d < 2 else 0, seg=1) for s in (1, -1)]
    # seat
    if cl: loft(m, [(.03, .79, .06, .02), (-.04, .795, .115, .035), (-.20, .79, .135, .04), (-.30, .80, .12, .04)], SEAT, d); loft(m, [(-.31, .81, .10, .03), (-.38, .825, .115, .035), (-.58, .83, .11, .035), (-.66, .825, .07, .025)], SEAT, d)
    elif sp: loft(m, [(.04, .775, .06, .03), (-.05, .775, .115, .04), (-.24, .785, .125, .04), (-.32, .81, .11, .035)], SEAT, d); loft(m, [(-.32, .845, .09, .025), (-.42, .865, .10, .03), (-.60, .885, .075, .025)], SEAT, d)
    else: loft(m, [(.05, .77, .06, .03), (-.05, .775, .115, .042), (-.22, .775, .13, .042), (-.36, .79, .125, .042), (-.55, .80, .12, .040), (-.66, .805, .08, .03)], SEAT, d)
    if d < 2:
        for s in (1, -1): m.tube([(s * .10, .74, -.42), (s * .13, .80, -.55), (s * .11, .85, -.72), (0, .855, -.76)], .011, CHROME if not sp else BLACK, n, cap=False)
        if not sp and not cl: m.tube([(-.15, .72, -.30), (-.17, .52, -.30), (-.17, .40, -.40), (-.17, .40, -.62), (-.16, .70, -.62)], .009, CHROME, n - 1); m.tube([(-.17, .55, -.31), (-.17, .55, -.62)], .007, CHROME, n - 2)      # keeps a saree out of the wheel
    tails(m, .77 if not sp else .855, -.77, d, .05 if not cl else .035); plates(m, .60, -.80, d); 
    if d < 3: m.tube([(0, .72, -.70), (0, .56, -.80)], .03, BLACK, 5)
    # head: lamp, clocks, cowl
    if cl: m.lathe([(-.11, .02), (-.10, .07), (-.02, .10), (.0, .102)], P, (0, .87, .66), 2, (18, 10, 6, 5)[d], hub=STEER); m.lathe([(.0, .102), (.01, .10), (.012, .09)], CHROME, (0, .87, .66), 2, (18, 10, 6, 5)[d], hub=STEER); m.lathe([(.008, .092), (.028, .06), (.036, 0)], HEAD, (0, .87, .66), 2, (18, 10, 6, 5)[d], hub=STEER); m.box(-.05, .96, .52, .05, .985, .62, BLACK, .01 if d < 1 else 0, hub=STEER)
    else:
        L = [(.50, .90, .10, .07), (.58, .90, .125, .10), (.655, .875, .105, .095), (.685, .86, .075, .07)] if not sp else [(.48, .86, .11, .06), (.58, .85, .13, .10), (.70, .80, .09, .07), (.76, .765, .04, .03)]; loft(m, L, P, d, part=STEER); q = [(.68, .865, .078, .062), (.70, .86, .055, .045)] if not sp else [(.715, .80, .070, .035), (.765, .775, .035, .018)]; loft(m, q, HEAD, d, part=STEER)
        if d < 2: g = [[(x, (.945 if not sp else .915) + dy, .50 + (.09 if not sp else .13) * (1 - dy / .10) + .0) for x in (-.085, -.03, .03, .085)] for dy in (0, .05, .10)]; m.surf(g, GLASS, flip=True, thick=.004, hub=STEER)
        if d < 1: m.quad((-.055, .965, .475), (.055, .965, .475), (.05, .995, .53), (-.05, .995, .53), DASH, hub=STEER) ; m.box(-.065, .945, .47, .065, .962, .54, BLACK, .006, hub=STEER)
    if d < 3: [m.box(s * .165, .855, .55, s * .12, .885, .59, AMBER, .01 if d < 1 else 0, hub=STEER) for s in (1, -1)]
    if d < 2: plates(m, .755, .655, 2) if not sp else None
    box(m, d); return m
def scooter(d, volt):
    """The scooter without gears: apron, floor for the feet or a gas bottle, a seat over the box for the helmet."""
    m = Mesh(); ZF, ZR = .74, -.50; r = .225; n = (10, 6, 4, 3)[d]; wheel(m, r, ZF, .085, r, d, FRONT, 5 if volt else 3, .62); wheel(m, r, ZR, .09, r, d, REAR, 5 if volt else 3, .62); fork(m, r, ZF, d, .06, (.62, .58)); ends(m, d); q = volt
    guard(m, r + .01, ZF, r + .035, .075, 18, 150, d, P, STEER, .05); m.surf([[(-.02, .20, -.13), (.02, .20, -.13)], [(-.02, .2, -.1), (.02, .2, -.1)]], BLACK) if d < 1 else None
    # apron: outside in paint, inside black
    nu = (10, 6, 4, 2)[d]; rows = [(.96, .10, .50, .03), (.86, .16, .575, .06), (.70, .195, .60, .07), (.52, .205, .575, .06), (.36, .19, .53, .05), (.27, .165, .47, .03)] if not q else [(.95, .085, .515, .02), (.86, .15, .60, .055), (.72, .185, .635, .07), (.54, .19, .60, .055), (.38, .175, .55, .04), (.27, .155, .48, .02)]; rows = rows if d < 3 else rows[::2] + rows[-1:]
    g = [[(w * u, y, z + bul * (1 - abs(u) ** 2.2) - .06 * abs(u) ** 3) for u in np.linspace(-1, 1, nu + 1)] for y, w, z, bul in rows]; m.surf(g, P, flip=False, smooth=50); h = [[(x * .97, y, min(z - .035, .52 - .02 * abs(x / .2))) for x, y, z in a] for a in g]; m.surf(h, DEEP if q else BLACK, flip=True, smooth=50); g, h = np.array(g), np.array(h); m.surf([g[:, 0], h[:, 0]], P, flip=True); m.surf([g[:, -1], h[:, -1]], P); m.surf([g[0], h[0]], P); 
    if d < 2: m.box(-.10, .60, .42, .10, .78, .50, BLACK if not q else DEEP, .03, seg=1); m.tube([(0, .80, .45), (0, .80, .42)], .012, CHROME, n)      # glove box, hook, lock
    # cowl round the bars with the clocks; lamp
    C = [(.36, .985, .05, .025), (.40, .99, .09, .045), (.47, .985, .115, .055), (.54, .96, .10, .055), (.575, .94, .05, .035)] if not q else [(.37, 1.0, .06, .015), (.42, .995, .085, .03), (.50, .97, .08, .035), (.55, .95, .04, .025)]; loft(m, C, P if not q else BLACK, d, part=STEER)
    if d < 3: [m.tube([(s * .08, .985, .455), (s * .21, .998, .415)], [.034, .022], P if not q else BLACK, n, cap=False, hub=STEER) for s in (1, -1)]
    if d < 2: s = (.055, .032) if not q else (.078, .045); m.push(0, 1.042 if not q else 1.035, .425 if not q else .43, rx=-.62); m.box(-s[0] - .012, -.012, -s[1] - .012, s[0] + .012, -.002, s[1] + .012, BLACK, .004); m.quad((-s[0], .0005, s[1]), (s[0], .0005, s[1]), (s[0], .0005, -s[1]), (-s[0], .0005, -s[1]), DASH); m.pop()
    if not q: loft(m, [(.55, .955, .062, .038), (.585, .945, .05, .030), (.60, .94, .025, .015)], HEAD, d, part=STEER); 
    else: m.surf([[(x, y, .635 + .058 * (1 - abs(x / .17) ** 2.2) + (.004 if d < 2 else .01) - (y - .76) * .35 * (y > .72)) for x in np.linspace(-.11, .11, 7 if d < 2 else 3)] for y in (.80, .765)], HEAD, flip=True); loft(m, [(.665, .56, .045, .02), (.675, .56, .03, .012)], BLACK, d) if d < 2 else None
    if d < 3: [m.box(s * .15, .80, .60, s * .11, .83, .635, AMBER, .008 if d < 1 else 0) for s in (1, -1)]; plates(m, .30, .745, 2) if 0 else None
    # floor
    m.box(-.165, .235, .02, .165, .285, .49, DEEP if q else BLACK, .015 if d < 2 else 0, seg=1); [m.box(s * .172, .215, -.02, s * .15, .275, .47, P, .01 if d < 1 else 0, seg=1) for s in (1, -1)] if d < 3 else None
    if d < 1: [m.box(-.13, .2855, z, .13, .289, z + .02, RUBBER) for z in np.arange(.08, .44, .05)]
    # body under the seat
    B = [(.09, .52, .09, .20), (.06, .51, .125, .235), (.0, .52, .15, .235), (-.12, .55, .165, .205), (-.28, .60, .17, .155), (-.48, .645, .155, .11), (-.66, .675, .11, .08), (-.76, .69, .05, .045)] if not q else [(.09, .52, .08, .20), (.06, .51, .12, .235), (.0, .53, .14, .225), (-.12, .57, .148, .185), (-.30, .635, .142, .122), (-.52, .685, .118, .08), (-.70, .72, .075, .05), (-.80, .74, .03, .025)]; loft(m, B, P, d, e=.60)
    if q and d < 3: loft(m, [(.03, .34, .125, .08), (-.12, .36, .135, .09), (-.34, .42, .12, .07)], DEEP, d)
    loft(m, [(.09, .765, .07, .03), (.03, .775, .125, .042), (-.14, .775, .145, .045), (-.34, .79, .145, .045), (-.56, .80, .125, .042), (-.68, .80, .08, .03)], SEAT, d)
    if d < 2: [m.tube([(s * .125, .73, -.48), (s * .135, .79, -.62), (s * .10, .82, -.76), (0, .825, -.79)], .012, CHROME if not q else BLACK, n, cap=False) for s in (1, -1)]
    # motor and swing arm on one side, silencer on the other
    m.box(-.13, .16, -.56, -.055, .32, -.14, ENGINE if not q else BLACK, .03 if d < 2 else 0, seg=1); m.box(-.08, .18, -.30, .08, .34, -.02, BLACK, .03 if d < 1 else 0, seg=1)
    if d < 3: m.tube([(.0 - .10, .30, -.52), (-.10, .52, -.44)], .025, CHROME if d < 1 else BLACK, n)
    if not q: m.tube([(.09, .22, -.1), (.13, .20, -.22), (.135, .24, -.36), (.135, .30, -.72)], [.016, .018, .048, .044], ENGINE if d else CHROME, n + 2)
    guard(m, r, ZR, r + .04, .07, 95, 178, d, BLACK)
    tails(m, .69 if not q else .725, -.775 if not q else -.80, d, .07 if not q else .055, .12); plates(m, .50, -.775, d)
    if d < 3: m.tube([(0, .64, -.68), (0, .46, -.76)], .035, BLACK, 5); m.tube([(-.06, .21, -.16), (-.12, .03, -.20)], .010, BLACK, 4) if d < 2 else None
    box(m, d); return m
KINDS = [('commuter', lambda d: motor(d, 'commuter'), .30, .78, -.49), ('gearless', lambda d: scooter(d, False), .225, .74, -.50), ('volt', lambda d: scooter(d, True), .225, .74, -.50), ('sport', lambda d: motor(d, 'sport'), .30, .78, -.49), ('classic', lambda d: motor(d, 'classic'), .30, .78, -.49)]
def octa(n):
    n = n / (np.abs(n).sum(1)[:, None] + 1e-9); q = n[:, :2].copy(); b = n[:, 2] < 0; s = np.where(q >= 0, 1, -1); q[b] = ((1 - np.abs(n[b][:, 1::-1])) * s[b]); return np.round(q * 127).astype(np.int8)
if __name__ == '__main__':
    if 'look' in sys.argv:
        from look import draw, sheet
        for name, f, *_ in KINDS:
            I = []
            for d in range(4):
                m = f(d); p, n, _, mt, hb, t = m.arrays(); keep = np.array([mt[a] != BOX for a in t[:, 0]]) if d != 1 else np.ones(len(t), bool); t = t[keep]; c = np.array([SHOW[k] for k in mt])[t[:, 0]]; print(name, d, len(p), len(t)); I += [draw(p, t, c, y, q) for y, q in (((40, 12), (90, 3), (205, 16)) if d == 0 else ((40, 12),))]
            sheet(I, f'/tmp/m_{name}.png')
        sys.exit()
    os.makedirs(R + '/raw/wheels', exist_ok=True); sf = R + '/raw/wheels/sf.bin'
    if not os.path.exists(sf): shutil.copy(R + '/public/wheels/wheels.bin', sf)
    om, oa = unpack(sf); pos, nor, info, idx, kinds = [], [], [], [], []; nv = ni = 0; SC = om['scale']
    def put(p, n8, inf, f):
        global nv, ni; r = [nv, ni, int(f.size)]; pos.append(np.round(p / SC).astype(np.int16)); nor.append(n8); info.append(inf); idx.append(f.astype(np.uint16).ravel()); nv += len(p); ni += f.size; return r
    for name, f, r, zf, zr in KINDS:
        L = []
        for d in range(4):
            m = f(d); p, n, _, mt, hb, t = m.arrays(); mt = np.array(mt); s = shade(p, n, t, cell=.016, far=.35, rays=24) if d < 3 else np.clip(.6 + .4 * n[:, 1], .4, 1); L.append(put(p, octa(n), np.c_[(mt & 15) | (hb.astype(int) << 4) | (mt >> 4 << 7), np.round(s * 255)].astype(np.uint8), t)); print(name, d, len(p), len(t))
        kinds.append(dict(id=name, lods=L, front=[r, zf], rear=[r, zr], bb=[.29, .17], steer=[.62, .58, .42]))
    k = om['kinds'][0]; L = []; O = lambda v, n: (oa['pos'][v * 3:(v + n) * 3].reshape(-1, 3) * SC, oa['nor'][v * 2:(v + n) * 2].reshape(-1, 2), oa['info'][v * 2:(v + n) * 2].reshape(-1, 2))
    for v, i, c in k['lods']: f = oa['idx'][i:i + c]; L.append(put(*O(v, int(f.max()) + 1), f))
    kinds.append({**k, 'id': 'cycle', 'lods': L + [L[2]]}); print(pack(R + '/public/wheels/wheels.bin', dict(kinds=kinds, lods=[], scale=SC), dict(pos=np.concatenate(pos).ravel(), nor=np.concatenate(nor).ravel(), info=np.concatenate(info).ravel(), idx=np.concatenate(idx))), 'bytes')
