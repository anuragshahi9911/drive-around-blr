"""Bodies of our own for Bengaluru: autorickshaw, three-wheeled goods carrier, mini truck, water tanker. Built from nothing, no maker's mark. x left, y up, z ahead."""
import numpy as np
from kit import Mesh, A
PLAIN, PAINT, GLASS, HEAD, TAIL, BLINK, BACK, PLATE, LENS, LED, SIGN = range(11)
# name: (kind, sRGB, rough, metal)
S = dict(paint=(PAINT, 'coat', .35, 0), hood=(PLAIN, 0xf0b51c, .62, 0), hoodin=(PLAIN, 0x6e6350, .85, 0), black=(PLAIN, 0x1c1c1d, .6, 0), rubber=(PLAIN, 0x232323, .88, 0), rim=(PLAIN, 0xb9bcc0, .42, .7), steel=(PLAIN, 0x8d9196, .38, .85), dark=(PLAIN, 0x2c2b2a, .75, 0), seat=(PLAIN, 0x5b1d1a, .55, 0), seat2=(PLAIN, 0x23272e, .55, 0), glass=(GLASS, 0x202020, .05, 0), head=(HEAD, 0xe9eef2, .15, 0), tail=(TAIL, 0xa31512, .25, 0), blink=(BLINK, 0xd9731a, .3, 0), back=(BACK, 0xdddddd, .3, 0), meter=(PLAIN, 0xd8a616, .5, 0), led=(LED, 0xff3a10, .4, 0), white=(PLAIN, 0xe8e6df, .5, 0), khaki=(PLAIN, 0x9a8455, .85, 0), skin=(PLAIN, 0x6b4530, .6, 0), hair=(PLAIN, 0x141110, .7, 0), trouser=(PLAIN, 0x3b3a3c, .85, 0), shirt=(PLAIN, 0x6f93b5, .85, 0), saree=(PLAIN, 0xa8245a, .8, 0), wood=(PLAIN, 0x8a6a42, .8, 0), bed=(PLAIN, 0x40555c, .6, .1), sack=(PLAIN, 0xbca87e, .95, 0), gas=(PLAIN, 0xb3261c, .45, .1), can=(PLAIN, 0x4a90c0, .3, 0), tank=(PLAIN, 0x2f76a8, .5, .1), tankw=(PLAIN, 0xdfe3e2, .5, 0), chassis=(PLAIN, 0x242321, .85, .2), orange=(PLAIN, 0xd0601c, .5, 0), mirror=(PLAIN, 0xaab4bb, .06, 1.), red=(PLAIN, 0xa8231c, .5, 0), plate=(PLATE, None, .55, 0), board=(SIGN, None, .7, 0))
NAMES = list(S); K = {k: i for i, k in enumerate(NAMES)}
def plate(m, y, z, w=.17, back=True, x=0, t=0): w2, h = w, w / 2; z2 = z + t; q = [(x + w2, y - h, z), (x - w2, y - h, z), (x - w2, y + h, z2), (x + w2, y + h, z2)] if back else [(x - w2, y - h, z), (x + w2, y - h, z), (x + w2, y + h, z2), (x - w2, y + h, z2)]; m.quad(*q, K['plate'], uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
def board(m, a, b, c, d): m.quad(a, b, c, d, K['board'], uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
def wheel(m, x, y, z, r, w, hub, d, sg=1, rim='rim'):
    """sg: which way its outside looks."""
    n = (26, 14, 8)[d]; h = w / 2; T = [(-h, r * .62), (-h, r * .90), (-h * .72, r * .985), (0, r), (h * .72, r * .985), (h, r * .90), (h, r * .62)]; T = T if d < 2 else [(-h, r * .55), (-h, r * .98), (h, r * .98), (h, r * .55)]
    m.lathe([(a * sg, b) for a, b in T][::sg], K['rubber'], (x, y, z), seg=n, hub=hub, flip=False)
    for s in (1, -1): R = [(h * .98, r * .62), (h * .55, r * .56), (h * .5, r * .3), (h * .95, r * .22), (h * .95, 0)] if d < 2 else [(h * .9, r * .56), (h * .7, 0)]; m.lathe([(a * s, b) for a, b in R][::-s], K[rim] if s == sg or d < 2 else K['dark'], (x, y, z), seg=n, hub=hub, flip=True)
def person(m, x, y, z, top='khaki', d=1, hub=0, ahead=.42, sari=False):
    """Someone who sits, seen from some way off: the crowd's own people take this place close by."""
    n = 6 if d else 8; k = dict(hub=hub); m.tube([(x, y - .02, z - .02), (x, y + .22, z - .03), (x, y + .44, z + .01), (x, y + .52, z + .02)], [.15, .15, .17, .07], K[top], n, **k); m.lathe([(-.12, .0), (-.08, .075), (0, .10), (.08, .085), (.12, 0)], K['skin'], (x, y + .66, z + .05), 1, n, **k); m.lathe([(-.02, .105), (.07, .108), (.125, .05), (.14, 0)], K['hair'], (x, y + .67, z + .035), 1, n, **k)
    for s in (1, -1): m.tube([(x + s * .09, y + .03, z), (x + s * .12, y + .06, z + .42), (x + s * .12, y - .36, z + .46)], [.08, .07, .055], K['saree' if sari else 'trouser'], n - 1, **k); m.tube([(x + s * .19, y + .42, z), (x + s * .24, y + .2, z + .1), (x + s * .24, y + .27, z + ahead)] if ahead else [(x + s * .19, y + .42, z), (x + s * .23, y + .17, z + .03), (x + s * .1, y + .1, z + .25)], [.055, .045, .035], K[top], n - 1, **k)
NZ, NY = .62, .30      # the nose begins here, and this high
def nose(m, d, W=.60, top=.96, zf=1.30, mat='paint'):
    """The rounded front of a three-wheeler, from the floor to the edge of its windscreen."""
    nu, nv = ((18, 9), (10, 5), (6, 3))[d]; g = []
    for j in range(nv + 1):
        v = j / nv; y = NY + (top - NY) * v; w = W * (.80 + .20 * min(1, v * 1.7) ** .8); f = zf - .20 * max(0, v - .25) ** 1.6 - .16 * max(0, .22 - v) / .22; th = np.linspace(-np.pi / 2, np.pi / 2, nu + 1); s, c = np.sin(th), np.cos(th); e = .72; X = w * np.sign(s) * abs(s) ** e; Z = NZ + (f - NZ) * abs(c) ** .62; g.append(np.stack([X, np.full(nu + 1, y), Z], 1))
    g = np.array(g).transpose(1, 0, 2); m.surf(g, K[mat], thick=.02 if d < 2 else 0, thick_mat=K['black'], smooth=50); return g
def screen(m, d, top=.96, y1=1.50, zf=1.30, W=.60, roofz=.78):
    a = [(-W * .93, top, NZ + .27), (-.36, top, 1.10), (.36, top, 1.10), (W * .93, top, NZ + .27)]; b = [(-.54, y1, .72), (-.34, y1, .80), (.34, y1, .80), (.54, y1, .72)]; m.surf([[p, q] for p, q in zip(a, b)], K['glass'], smooth=20)
    r = .018 if d < 2 else .025
    for i in (0, 1, 2, 3): m.tube([a[i], b[i]], r if i in (0, 3) else r * .8, K['black'], 6 if d < 1 else 4, cap=False)
    m.tube(a, r, K['black'], 5 if d < 1 else 3, cap=False); m.tube(b, r, K['black'], 5 if d < 1 else 3, cap=False)
    if d < 1: m.tube([(.05, .985, 1.105), (.12, 1.0, 1.10), (.02, 1.32, .955)], .007, K['black'], 4)
def bars(m, d, x=0, z=.66):
    m.tube([(x, .35, z + .22), (x, .92, z + .02)], .035, K['black'], 6); m.tube([(x - .31, .97, z - .12), (x - .16, .99, z - .02), (x + .16, .99, z - .02), (x + .31, .97, z - .12)], .016, K['black'], 5); 
    if d < 1: m.box(x - .11, .93, z - .04, x + .11, 1.03, z + .08, K['dark'], .03)
def mirrors(m, d, y=1.05, z=.86, W=.60):
    for s in (1, -1): m.tube([(s * (W - .04), y - .1, z), (s * (W + .06), y + .02, z + .05)], .01, K['black'], 4); m.box(s * (W + .06) - .055, y - .03, z + .03, s * (W + .06) + .055, y + .13, z + .06, K['black'], .015 if d < 1 else 0); m.quad(*[(s * (W + .06) + a, y + .05 + b, z + .028) for a, b in ((.045, -.065), (-.045, -.065), (-.045, .065), (.045, .065))], K['mirror'])
def lamps3(m, d, zf=1.30, y=.70):
    m.lathe([(-.05, .10), (0, .115), (.015, .105)], K['black'], (0, y, zf - .015), 2, 16 if d < 1 else 8); m.lathe([(.012, .098), (.03, .07), (.038, 0)], K['head'], (0, y, zf - .015), 2, 16 if d < 1 else 8, flip=True) if False else m.lathe([(.038, 0), (.03, .07), (.012, .098)][::-1], K['head'], (0, y, zf - .015), 2, 16 if d < 1 else 8)
    for s in (1, -1): m.box(s * .43 - .05, y - .03, 1.05, s * .43 + .05, y + .03, 1.155, K['blink'], .02 if d < 1 else 0)
def canopy(m, d, z0=.84, z1=-1.20, W=.62, mat='hood'):
    """The hood of cloth over its bows: roof, sides at the back, and the back itself down to the panel."""
    nu, nv = ((14, 16), (8, 8), (4, 4))[d]; g = []
    for j in range(nv + 1):
        t = j / nv; z = z0 + (z1 - z0) * t; k = max(0, t - .72) / .28; h = 1.675 - .03 * (1 - min(1, t * 6)) ** 2 - .30 * k ** 2.6 - (.008 * abs(np.sin(t * np.pi * 4)) if d < 1 else 0) * 0; w = W - .05 * k ** 2; row = []
        for i in range(nu + 1): a = -np.pi / 2 + np.pi * i / nu; row.append((w * np.sign(np.sin(a)) * abs(np.sin(a)) ** .55, h - .16 + .16 * abs(np.cos(a)) ** .6 + (0 if d > 0 else -.012 * abs(np.sin(t * np.pi * 4)) ** .5 * np.cos(a)) , z - .06 * k * abs(np.cos(a))))
        g.append(row)
    g = np.array(g); m.surf(g, K[mat], flip=True, thick=.018 if d < 2 else 0, thick_mat=K['hoodin'], smooth=60)
    e = g[-1]; low = np.array([(p[0] * 1.02, .95, -1.32) for p in e]); mid = np.array([(p[0] * 1.01, (p[1] + .95) / 2 + .03, -1.29) for p in e]); m.surf([e, mid, low], K[mat], flip=True, thick=.018 if d < 2 else 0, thick_mat=K['hoodin'], smooth=50)
    # curtains at the sides, behind the door
    for s in (1, -1):
        zs = np.linspace(-.62, -1.20, 5 if d < 2 else 3); up = [np.array([g[int(round((z0 - z) / (z0 - z1) * nv)), -1 if s > 0 else 0][0], 0, z]) for z in zs]; hy = [g[int(round((z0 - z) / (z0 - z1) * nv)), 0][1] for z in zs]; q = [[(u[0] - s * .012, h + .025, u[2]), (s * (W + .005), h * .5 + .47, u[2] - .02), (s * W, .94, u[2] - .06)] for u, h in zip(up, hy)]; q[-1][1] = (s * W * .99, q[-1][1][1], -1.28); q[-1][2] = (s * W, .94, -1.32); m.surf(q, K[mat], flip=s > 0, thick=.015 if d < 2 else 0, thick_mat=K['hoodin'], smooth=50)
    return g
def auto(d):
    """d 0: every detail, 1: from 20 m, 2: from 80 m, 3: a few boxes."""
    m = Mesh(); b = m.both
    if d == 3:
        g = [[(x * w, y, z) for x in (-1, 1)] for w, y, z in ((.4, .3, 1.2), (.5, .7, 1.28), (.58, .95, 1.05))]; m.surf(g, K['paint'], flip=True); m.surf([[(x * .57, .95, 1.05) for x in (-1, 1)], [(x * .54, 1.5, .78) for x in (-1, 1)]], K['glass'], flip=True); m.box(-.62, 1.5, -1.25, .62, 1.66, .84, K['hood']); m.box(-.6, .28, -1.3, .6, .95, -.5, K['paint']); m.box(-.6, .28, -.5, .6, .42, 1.0, K['paint']); m.box(-.6, .95, -1.28, .6, 1.5, -.66, K['hood']); m.box(-.3, .42, -.2, .3, 1.35, .15, K['khaki']); m.box(-.62, 0, -1.1, .62, .3, -.75, K['rubber']); m.box(-.07, 0, .8, .07, .36, 1.2, K['rubber']); m.box(-.58, .42, -.5, .58, .9, -.45, K['seat']); m.box(-.55, .62, -1.33, -.42, .8, -1.3, K['tail']); m.box(.42, .62, -1.33, .55, .8, -1.3, K['tail']); m.box(-.1, .6, 1.26, .1, .8, 1.31, K['head']); return m
    nose(m, d); screen(m, d); lamps3(m, d); canopy(m, d)
    if d < 2: bars(m, d); mirrors(m, d)
    # floor and sills
    m.box(-.58, .27, -1.28, .58, .33, .95, K['black']); b(lambda s: m.box(s * .60, .26, -.60, s * .54, .40, .66, K['paint'], .02 if d < 1 else 0))
    b(lambda s: m.surf([[(s * .60, .28, .64), (s * .60, .28, .50)], [(s * .605, .62, .64), (s * .605, .62, .54)], [(s * .60, .95, .66), (s * .60, .95, .58)]], K['paint'], flip=s > 0, thick=.02 if d < 2 else 0))
    # rear quarters with an arch for the wheel, and the back panel
    def side(s):
        n = (14, 8, 4)[d]; arch = [(np.cos(t) * .27 - .93, max(.28, np.sin(t) * .27 + .20)) for t in np.linspace(0, np.pi, n + 1)]; low = [(-.50, .28), *arch, (-1.33, .30)]; up = [(-.50 - .83 * (i / (len(low) - 1)), .95) for i in range(len(low))]; g = [[(s * (.605), y, z), (s * .615, (y + u[1]) / 2 + .06, (z + u[0]) / 2), (s * .61, u[1], u[0])] for (z, y), u in zip(low, up)]; m.surf(g, K['paint'], flip=s < 0, thick=.02 if d < 2 else 0, thick_mat=K['black'], smooth=50)
        if d < 2: m.surf([[(s * .60, y, z), (s * .34, y, z)] for z, y in arch], K['black'], flip=s < 0); m.box(s * .615, .925, -1.30, s * .60, .955, -.50, K['black'])
        m.surf([[(s * .605, .30, -.50), (s * .33, .30, -.50)], [(s * .61, .95, -.50), (s * .33, .95, -.50)]], K['black'], flip=s > 0) if d < 2 else None
    b(side); m.surf([[(-.605, y, -1.33 + .03 * abs(y - .6)), (0, y, -1.37 + .03 * abs(y - .6)), (.605, y, -1.33 + .03 * abs(y - .6))] for y in (.30, .62, .96)], K['paint'], smooth=50, thick=.02 if d < 2 else 0, thick_mat=K['black'])
    if d < 1:
        for k in range(7): m.box(-.24, .43 + k * .045, -1.372, .24, .452 + k * .045, -1.35, K['black'])
        m.tube([(-.55, .30, -1.36), (-.5, .27, -1.42), (.5, .27, -1.42), (.55, .30, -1.36)], .022, K['steel'], 7); m.tube([(.28, .20, -1.0), (.30, .19, -1.38)], .022, K['steel'], 7)
    b(lambda s: (m.box(s * .56, .66, -1.37, s * .44, .74, -1.335, K['tail'], .012 if d < 1 else 0), m.box(s * .56, .75, -1.37, s * .44, .81, -1.335, K['blink'], .012 if d < 1 else 0)))
    if d < 2: plate(m, .84, -1.375, .14); plate(m, .47, 1.312, .13, False); board(m, (.52, 1.015, -1.335), (-.52, 1.015, -1.335), (-.52, 1.275, -1.327), (.52, 1.275, -1.327)); m.quad((.2, 1.30, -1.325), (-.2, 1.30, -1.325), (-.2, 1.40, -1.30), (.2, 1.40, -1.30), K['black'])
    # seats
    r = .05 if d < 1 else 0; m.box(-.57, .40, -1.02, .57, .60, -.50, K['seat'], r); m.box(-.57, .58, -1.14, .57, 1.12, -1.00, K['seat'], r); m.box(-.57, .33, -.98, .57, .42, -.54, K['black']); m.box(-.24, .56, -.10, .24, .66, .26, K['seat2'], r); m.box(-.22, .33, -.08, .22, .57, .22, K['black']); m.box(-.22, .74, -.16, .22, .98, -.11, K['seat2'], .02 if d < 1 else 0)
    if d < 2:
        n = 7 if d < 1 else 4; m.tube([(-.58, .98, -.20), (.58, .98, -.20)], .016, K['steel'], n); b(lambda s: (m.tube([(s * .585, .33, -.20), (s * .585, 1.0, -.20), (s * .565, 1.53, -.20)], .02, K['black'], n), m.tube([(s * .57, 1.53, .80), (s * .575, 1.54, -.70)], .016, K['black'], n), m.tube([(s * .585, .95, -.52), (s * .575, 1.53, -.58)], .018, K['black'], n))); m.box(-.56, .80, -.215, .56, .84, -.195, K['steel'])
        m.box(.36, .98, .60, .50, 1.13, .72, K['meter'], .012 if d < 1 else 0); m.quad((.49, 1.03, .598), (.37, 1.03, .598), (.37, 1.09, .598), (.49, 1.09, .598), K['black']); m.quad((.47, 1.045, .596), (.39, 1.045, .596), (.39, 1.075, .596), (.47, 1.075, .596), K['led']); m.box(-.5, .86, .74, .5, .95, .95, K['dark'], .03 if d < 1 else 0)
    if d < 1:      # what every driver hangs in front: a garland, and lemons with chillies under the lamp
        for i in range(17): t = i / 16; m.lathe([(-.018, 0), (-.012, .015), (.012, .015), (.018, 0)], K['orange' if i % 2 else 'hood'], (-.32 + .64 * t, 1.43 - .10 * np.sin(np.pi * t), .80 + .02), 1, 6)
        m.tube([(.18, .55, 1.315), (.18, .43, 1.325)], .004, K['black'], 4); m.lathe([(-.022, 0), (-.012, .018), (.012, .018), (.022, 0)], K['meter'], (.18, .41, 1.325), 1, 8); [m.tube([(.18 + a, .45, 1.325), (.18 + a * 2.2, .49, 1.33)], [.006, .002], K['bed'], 4) for a in (-.012, .012)]
    # wheels: the front one under its own guard, with the two arms of the fork
    b(lambda s: wheel(m, s * .545, .205, -.93, .205, .115, 3 if s > 0 else 4, d, s)); wheel(m, 0, .205, 1.02, .205, .11, 1, d)
    if d < 2: th = np.linspace(.15, np.pi - .35, 9 if d < 1 else 5); m.surf([[(x, .205 + np.sin(t) * .245, 1.02 + np.cos(t) * .245) for t in th] for x in (-.075, .075)], K['black'], hub=1, flip=True, thick=.008, smooth=60); b(lambda s: m.tube([(s * .075, .205, 1.02), (s * .07, .42, .96)], .016, K['steel'], 5, hub=0))
    if d < 2: person(m, 0, .68, .02, 'khaki', d, hub=5); person(m, .27, .62, -.86, 'shirt', d, hub=6, ahead=0); person(m, -.26, .62, -.86, 'saree', d, hub=6, ahead=0, sari=True)
    if d == 2: m.box(-.19, .60, -.12, .19, 1.18, .14, K['khaki']); m.box(-.09, 1.2, -.05, .09, 1.44, .14, K['hair'])
    return m
AUTO = dict(id='auto', hubs=[[0, .205, 1.02, .205, 1], None, [.545, .205, -.93, .205, 2], [-.545, .205, -.93, .205, 2], [0, .68, 0, 0, 5], [0, .62, -.86, 0, 11]])
def cylinders(m, d, x0, x1, z0, z1, y, mat, r=.15, h=.52):
    nx, nz = int((x1 - x0) / (2 * r + .01)), int((z1 - z0) / (2 * r + .01))
    for i in range(nx):
        for j in range(nz):
            c = (x0 + (x1 - x0) * (i + .5) / nx, y, z0 + (z1 - z0) * (j + .5) / nz); m.lathe([(0, r * .8), (.03, r), (h * .8, r), (h * .93, r * .7), (h, r * .25), (h, 0)], K[mat], c, 1, (12, 7, 4)[d])
            if d < 1: m.lathe([(h - .03, r * .55), (h + .09, r * .55)], K['steel' if mat == 'gas' else mat], c, 1, 9, thick=.004)
def sacks(m, d, x0, x1, z0, z1, y, rows=2, seed=3):
    q = np.random.default_rng(seed)
    for l in range(rows):
        for z in np.arange(z0, z1 - .2, .42):
            for x in np.arange(x0, x1 - .3, .62): j = q.random(3) - .5; m.push(x + .31 + j[0] * .06, y + .11 + l * .2, z + .21 + j[1] * .05, ry=j[2] * .3); m.box(-.32, -.12, -.21, .32, .12, .21, K['sack'], .10 if d < 2 else 0, seg=2 if d < 1 else 1); m.pop()
def bed(m, d, x, y, z0, z1, h, mat='paint', slats=True):
    m.box(-x, y - .06, z0, x, y, z1, K['chassis']); t = .03
    for a in ((-x, z0, -x + t, z1), (x - t, z0, x, z1), (-x, z0, x, z0 + t), (-x, z1 - t, x, z1)): m.box(a[0], y, a[1], a[2], y + h, a[3], K[mat])
    if d < 2 and slats:
        for s in (1, -1):
            for z in np.arange(z0 + .12, z1 - .05, .3): m.box(s * x, y - .02, z, s * (x + .015), y + h, z + .05, K[mat])
        for x1 in np.arange(-x + .1, x - .05, .3): m.box(x1, y - .02, z0 - .015, x1 + .05, y + h, z0, K[mat])
        for a in (-x - .01, x - .04): m.box(a, y + h, z0 - .01, a + .05, y + h + .025, z1, K['black'])
def ape(d):
    """Three wheels, a closed cab and a bed of crates and gas."""
    m = Mesh(); b = m.both
    if d == 3: m.box(-.55, .3, .35, .55, 1.0, 1.25, K['paint']); m.box(-.52, 1.0, .35, .52, 1.5, 1.05, K['glass']); m.box(-.56, 1.5, .33, .56, 1.68, 1.0, K['paint']); m.box(-.70, .55, -1.5, .70, .95, .28, K['paint']); m.box(-.6, .95, -1.4, .6, 1.25, .2, K['gas']); m.box(-.65, 0, -1.15, .65, .5, -.7, K['rubber']); m.box(-.07, 0, .85, .07, .36, 1.2, K['rubber']); m.box(-.12, .6, 1.24, .12, .8, 1.29, K['head']); return m
    nose(m, d, W=.58); screen(m, d, W=.58); lamps3(m, d); n = (10, 6, 4)[d]
    if d < 2: bars(m, d); mirrors(m, d, W=.60)
    g = [[(.58 * np.sign(np.sin(a)) * abs(np.sin(a)) ** .5, 1.49 + .17 * abs(np.cos(a)) ** .6, z) for a in np.linspace(-np.pi / 2, np.pi / 2, n + 1)] for z in (.84, .6, .30)]; m.poly(g[2], K['paint']); m.poly(g[2][::-1], K['black']); m.surf(g, K['paint'], flip=True, thick=.02 if d < 2 else 0, thick_mat=K['hoodin']); m.surf([[(-.58, .3, .30), (.58, .3, .30)], [(-.58, 1.0, .30), (.58, 1.0, .30)]], K['paint'], flip=True, thick=.02 if d < 2 else 0); m.surf([[(-.58, 1.0, .30), (.58, 1.0, .30)], [(-.57, 1.5, .30), (.57, 1.5, .30)]], K['glass'], flip=True, thick=.01 if d < 2 else 0); m.box(-.57, .28, .30, .57, .34, 1.0, K['black'])
    b(lambda s: (m.surf([[(s * .58, .3, .30), (s * .58, .3, .64)], [(s * .59, 1.0, .30), (s * .59, .97, .66)]], K['paint'], flip=s < 0, thick=.02 if d < 2 else 0), m.surf([[(s * .58, 1.0, .33), (s * .58, 1.0, .62), (s * .55, .98, .87)], [(s * .57, 1.49, .33), (s * .57, 1.49, .62), (s * .55, 1.49, .72)]], K['glass'], flip=s < 0), m.tube([(s * .575, 1.0, .32), (s * .565, 1.52, .32)], .022, K['paint'], 4)))
    m.box(-.2, .5, .34, .2, .62, .58, K['seat2'], .03 if d < 1 else 0); bed(m, d, .70, .60, -1.52, .26, .30); m.box(-.3, .30, -1.45, .3, .54, .3, K['chassis']); cylinders(m, d, -.66, .66, -1.46, -.40, .60, 'gas'); m.box(-.62, .60, -.32, .0, 1.02, .18, K['can'], .02 if d < 1 else 0); m.box(.06, .60, -.3, .60, .95, .18, K['sack'], .06 if d < 1 else 0)
    b(lambda s: (m.box(s * .66, .44, -1.55, s * .54, .52, -1.52, K['tail']), m.box(s * .53, .44, -1.55, s * .44, .52, -1.52, K['blink']), wheel(m, s * .60, .215, -.95, .215, .13, 3 if s > 0 else 4, d, s))); wheel(m, 0, .205, 1.02, .205, .11, 1, d)
    if d < 2: plate(m, .47, -1.545, .13); plate(m, .47, 1.312, .13, False); m.box(-.7, .40, -.56, .7, .43, -1.32, K['black']); m.tube([(-.6, .215, -.95), (.6, .215, -.95)], .04, K['chassis'], 6); board(m, (.62, .65, -1.538), (-.62, .65, -1.538), (-.62, .87, -1.538), (.62, .87, -1.538))
    if d < 3: person(m, 0, .64, .44, 'shirt', d, hub=5 if d < 2 else 0)
    return m
APE = dict(id='ape', hubs=[[0, .205, 1.02, .205, 1], None, [.60, .215, -.95, .215, 2], [-.60, .215, -.95, .215, 2], [0, .64, .44, 0, 5]])
def cab(m, d, W, y0, y1, z0, z1, belt, slope=.18, hood=.0, mat='paint', roof=None):
    """A box to sit in: front with a sloping screen, doors with windows, roof with a round edge. z1: its front."""
    n = (6, 3, 1)[d]; r = .09; zt = z1 - slope; prof = [(z1 - .05, y0), (z1, y0 + .12), (z1, belt - .1), (z1 - .03, belt)]; g = [[(-W, y, z - .10), (-W * .86, y, z - .015), (0, y, z + .012), (W * .86, y, z - .015), (W, y, z - .10)] for z, y in prof]; m.surf(g, K[mat], flip=True, smooth=40, thick=.02 if d < 2 else 0, thick_mat=K['black'])
    e = g[-1]; t = [(-W * .95, y1 - .10, zt - .08), (-W * .82, y1 - .10, zt), (0, y1 - .10, zt + .02), (W * .82, y1 - .10, zt), (W * .95, y1 - .10, zt - .08)]; m.surf([e, t], K['glass'], flip=True, smooth=40); rf = [t, [(p[0], y1 - .03, p[2] - .04) for p in t], [(p[0] * .93, y1, p[2] - .14) for p in t], [(p[0] * .93, y1, z0 + .05) for p in t], [(p[0], y1 - .05, z0) for p in t]]; m.surf(rf, K[mat], flip=True, smooth=50, thick=.02 if d < 2 else 0, thick_mat=K['hoodin'])
    for s in (1, -1):
        X = lambda y: s * (W if y <= belt else W * (1 - .05 * (y - belt) / (y1 - .1 - belt))); zf = e[4 if s > 0 else 0][2]; tz = t[4][2]; m.surf([[(X(q), q, z0), (X(q), q, w)] for q, w in ((y0, z1 - .15), (y0 + .12, z1 - .10), (belt - .1, z1 - .10), (belt, zf))], K[mat], flip=s < 0, thick=.02 if d < 2 else 0, thick_mat=K['black']); a, bb = z0 + .16, zf - .05; m.surf([[(X(belt), belt, a), (X(belt), belt, zf)], [(X(y1 - .1), y1 - .10, a), (X(y1 - .1), y1 - .10, tz)]], K['glass'], flip=s < 0); m.surf([[(X(belt), belt, z0), (X(belt), belt, a)], [(X(y1 - .1), y1 - .10, z0), (X(y1 - .1), y1 - .10, a)]], K[mat], flip=s < 0, thick=.02 if d < 2 else 0); m.surf([[(X(y1 - .1), y1 - .1, z0), (X(y1 - .1), y1 - .1, tz)], [(s * W * .95, y1 - .03, z0), (s * W * .95, y1 - .03, tz - .04)], [(s * W * .89, y1, z0 + .05), (s * W * .89, y1, tz - .14)]], K[mat], flip=s < 0, smooth=60)
        m.tube([e[4 if s > 0 else 0], t[4 if s > 0 else 0]], .03, K[mat], 5, cap=False)
        if d < 1: m.surf([[(s * (W + .004), y0 + .05, z0 + .13), (s * (W + .004), y0 + .05, z0 + .14)], [(s * (W + .004), belt, z0 + .13), (s * (W + .004), belt, z0 + .14)]], K['black'], flip=s < 0); m.box(s * (W + .02), belt - .14, z0 + .2, s * W, belt - .11, z0 + .32, K['black'])
        if d < 2: m.tube([(s * W, belt + .05, zf - .02), (s * (W + .16), belt + .16, zf + .06)], .012, K['black'], 4); m.box(s * (W + .10), belt + .10, zf + .03, s * (W + .24), belt + .40, zf + .08, K['black'], .02 if d < 1 else 0); m.quad(*[(s * (W + .17) + a2, belt + .25 + b2, zf + .028) for a2, b2 in ((.055, -.13), (-.055, -.13), (-.055, .13), (.055, .13))], K['mirror'])
    m.surf([[(-W, y0, z0), (W, y0, z0)], [(-W, belt, z0), (W, belt, z0)]], K[mat], flip=True, thick=.02 if d < 2 else 0); m.surf([[(-W * .95, belt, z0), (W * .95, belt, z0)], [(-W * .95, y1 - .05, z0), (W * .95, y1 - .05, z0)]], K['glass' if roof is None else mat], flip=True, thick=.01 if d < 2 else 0); m.box(-W + .03, y0, z0 + .03, W - .03, y0 + .05, z1 - .15, K['black'])
    if d < 2:
        for x in (W * .5, -W * .5): m.box(x - .22, y0 + .3, z0 + .08, x + .22, y0 + .45, z0 + .55, K['seat2'], .04 if d < 1 else 0); m.box(x - .22, y0 + .4, z0 + .05, x + .22, y0 + 1.0, z0 + .15, K['seat2'], .04 if d < 1 else 0)
        m.box(-W + .05, belt - .22, zf - .28, W - .05, belt - .02, zf - .02, K['dark'], .04 if d < 1 else 0); th = np.linspace(0, 2 * np.pi, 15 if d < 1 else 8); c = np.array([W * .48, belt + .05, zf - .36]); m.tube([c + .19 * np.array([np.cos(q), np.sin(q) * .85, -np.sin(q) * .5]) for q in th], .014, K['black'], 5, cap=False)
def ace(d):
    """The small truck of every shop: snub cab, open bed, a family's furniture or a day's vegetables."""
    m = Mesh(); W, z1 = .74, 1.90; b = m.both
    if d == 3: m.box(-W, .4, .75, W, 1.05, z1, K['paint']); m.box(-W * .95, 1.05, .75, W * .95, 1.7, 1.72, K['glass']); m.box(-W * .95, 1.7, .75, W * .95, 1.84, 1.62, K['paint']); m.box(-.76, .72, -1.88, .76, 1.05, .66, K['paint']); m.box(-.7, 1.05, -1.8, .7, 1.35, .6, K['sack']); [m.box(-.7, 0, z - .27, .7, .54, z + .27, K['rubber']) for z in (1.22, -1.0)]; b(lambda s: m.box(s * .65, .66, z1, s * .45, .85, z1 + .02, K['head'])); return m
    cab(m, d, W, .42, 1.84, .75, z1, 1.08, .26); m.box(-W * .98, .30, z1 - .22, W * .98, .50, z1 + .05, K['black'], .04 if d < 1 else 0); bed(m, d, .76, .72, -1.90, .68, .34); m.box(-.32, .42, -1.85, .32, .66, 1.6, K['chassis']); sacks(m, d, -.70, .70, -1.82, -.10, .72, 2); m.box(-.65, .72, .02, .10, 1.42, .60, K['wood'], .01 if d < 1 else 0); m.box(.16, .72, .05, .68, 1.12, .58, K['can'], .03 if d < 1 else 0)
    b(lambda s: (m.box(s * .67, .64, z1 - .06, s * .40, .86, z1 + .012, K['black'], .02 if d < 1 else 0), m.box(s * .65, .66, z1 - .02, s * .46, .84, z1 + .022, K['head'], .03 if d < 1 else 0), m.box(s * .72, .56, z1 - .10, s * .56, .62, z1 + .02, K['blink'], .01 if d < 1 else 0), m.box(s * .72, .54, -1.93, s * .56, .64, -1.90, K['tail']), m.box(s * .55, .54, -1.93, s * .46, .64, -1.90, K['blink'])))
    for z, k in ((1.22, 1), (-1.0, 3)): b(lambda s: wheel(m, s * .64, .27, z, .27, .15, k + (s < 0), d, s)); m.tube([(-.6, .27, z), (.6, .27, z)], .04, K['chassis'], 6) if d < 2 else None
    if d < 2: b(lambda s: m.surf([[(s * (W + .004), .27 + np.sin(t) * .33, 1.22 + np.cos(t) * .33) , (s * (W - .25), .27 + np.sin(t) * .33, 1.22 + np.cos(t) * .33)] for t in np.linspace(.35, np.pi - .35, 10 if d < 1 else 5)], K['black'], flip=s < 0, thick=.02)); plate(m, .42, -1.925, .15); m.box(-.2, .34, -1.92, .2, .50, -1.90, K['black']); plate(m, .40, z1 + .055, .15, False); m.box(-.36, .68, z1 - .01, .36, .82, z1 + .018, K['black']); board(m, (.62, .78, -1.918), (-.62, .78, -1.918), (-.62, 1.02, -1.918), (.62, 1.02, -1.918))
    if d < 3: person(m, .36, .86, 1.0, 'shirt', d, hub=5 if d < 2 else 0)
    return m
ACE = dict(id='ace', hubs=[[s * .64, .27, z, .27, t] for z, t in ((1.22, 1), (-1.0, 2)) for s in (1, -1)] + [[.36, .86, 1.0, 0, 5]])
def lorry(m, d, W=1.10, z1=3.35):
    b = m.both; cab(m, d, W, .75, 2.50, 1.75, z1, 1.55, .12, roof=1); m.box(-W * .99, .48, z1 - .30, W * .99, .74, z1 + .10, K['white'], .04 if d < 1 else 0); m.box(-W * .7, .92, z1 - .02, W * .7, 1.25, z1 + .025, K['black']); m.box(-.42, .55, -3.3, .42, .85, 3.0, K['chassis']); m.box(-W * .8, 2.46, 2.1, W * .8, 2.80, 2.75, K['paint'], .08 if d < 1 else 0)
    b(lambda s: (m.box(s * 1.02, .94, z1 - .04, s * .78, 1.18, z1 + .02, K['head'], .04 if d < 1 else 0), m.box(s * 1.08, 1.22, z1 - .10, s * .86, 1.32, z1 + .01, K['blink'], .02 if d < 1 else 0), m.box(s * 1.0, .74, -3.42, s * .78, .88, -3.38, K['tail']), m.box(s * .76, .74, -3.42, s * .62, .88, -3.38, K['blink'])))
    if d < 1:
        for k in range(4): m.box(-W * .66, .97 + k * .07, z1 + .02, W * .66, .99 + k * .07, z1 + .035, K['steel'])
        for i in range(21): t = i / 20; m.lathe([(-.03, 0), (-.02, .028), (.02, .028), (.03, 0)], K['orange' if i % 2 else 'hood'], (-.8 + 1.6 * t, 1.42 - .16 * np.sin(np.pi * t), z1 + .05), 1, 6)
    for z, k in ((2.30, 1), (-1.75, 3)): b(lambda s: wheel(m, s * (.93 if k == 1 else .90), .46, z, .46, .24 if k == 1 else .42, k + (s < 0), d, s, 'red' if k == 1 else 'red')); m.tube([(-.85, .46, z), (.85, .46, z)], .07, K['chassis'], 6) if d < 2 else None
    if d < 2: b(lambda s: m.surf([[(s * (W + .005), .46 + np.sin(t) * .56, 2.30 + np.cos(t) * .56), (s * .7, .46 + np.sin(t) * .56, 2.30 + np.cos(t) * .56)] for t in np.linspace(.5, np.pi - .5, 11 if d < 1 else 5)], K['black'], flip=s < 0, thick=.02)); b(lambda s: m.surf([[(s * 1.12, .46 + np.sin(t) * .60, -1.75 + np.cos(t) * .60), (s * .62, .46 + np.sin(t) * .60, -1.75 + np.cos(t) * .60)] for t in np.linspace(.1, np.pi - .1, 9 if d < 1 else 5)], K['black'], flip=s < 0, thick=.02)); plate(m, .62, -3.43, .17); plate(m, .61, z1 + .105, .17, False); m.box(-1.0, .48, -3.40, 1.0, .72, -3.30, K['chassis'])
    if d < 3: person(m, .5, 1.42, 2.25, 'shirt', d, hub=5 if d < 2 else 0)
def tanker(d):
    """Water by the lorry: the summer of every apartment block."""
    m = Mesh()
    if d == 3: m.box(-1.1, .75, 1.75, 1.1, 1.55, 3.35, K['paint']); m.box(-1.05, 1.55, 1.75, 1.05, 2.35, 3.2, K['glass']); m.box(-1.05, 2.35, 1.75, 1.05, 2.6, 3.15, K['paint']); m.lathe([(-3.3, 0), (-3.3, .9), (1.55, .9), (1.55, 0)], K['tank'], (0, 1.80, 0), 2, 8); m.box(-.95, 0, 1.85, .95, .9, 2.75, K['rubber']); m.box(-1.05, 0, -2.2, 1.05, .9, -1.3, K['rubber']); m.box(-.9, .74, -3.4, .9, .9, -3.3, K['tail']); return m
    lorry(m, d); n = (26, 14, 8)[d]; e = [(-3.32, 0), (-3.31, .5), (-3.26, .80), (-3.14, .94)]; m.push(0, 1.86, 0, k=(1.13, .92, 1)); m.lathe([*e, (-3.0, .955), (-1.72, .955)], K['tank'], (0, 0, 0), 2, n, smooth=30); m.lathe([(-1.72, .957), (-.12, .957)], K['tankw'], (0, 0, 0), 2, n, smooth=30); m.lathe([(-.12, .955), (1.32, .955), (1.44, .94), (1.56, .80), (1.61, .5), (1.62, 0)], K['tank'], (0, 0, 0), 2, n, smooth=30); m.pop()
    if d < 2:
        for z in (-3.0, -1.72, -.12, 1.32): m.push(0, 1.86, 0, k=(1.13, .92, 1)); m.lathe([(z - .03, .955), (z - .03, .985), (z + .03, .985), (z + .03, .955)], K['steel'], (0, 0, 0), 2, n); m.pop()
        for z in (-2.4, -.9, .7): m.box(-.9, .85, z - .08, .9, 1.12, z + .08, K['chassis'])
        m.lathe([(0, .26), (.14, .26), (.16, .22), (.16, 0)], K['steel'], (0, 2.72, -.6), 1, 14 if d < 1 else 8)
        for s in (1, -1): m.tube([(s * .19, 1.0, -3.36), (s * .19, 2.75, -3.30), (s * .19, 2.82, -2.9)], .02, K['steel'], 5)
        for k in range(6): m.tube([(-.19, 1.1 + k * .27, -3.355), (.19, 1.1 + k * .27, -3.355)], .015, K['steel'], 4)
        m.lathe([(-3.5, .07), (-3.3, .07)], K['steel'], (.45, 1.15, 0), 2, 10); m.tube([(-.6, 1.5, -3.36), (-.75, 1.1, -3.40), (-.6, .85, -3.42), (-.3, .95, -3.42)], .045, K['can'], 7)
        for s in (1, -1): x = s * 1.095; board(m, *([(x, 1.68, -1.50), (x, 1.68, -.34), (x * .985, 2.02, -.34), (x * .985, 2.02, -1.50)] if s < 0 else [(x, 1.68, -.34), (x, 1.68, -1.50), (x * .985, 2.02, -1.50), (x * .985, 2.02, -.34)]))
    return m
TANKER = dict(id='tanker', hubs=[[s * (.93 if t == 1 else .90), .46, z, .46, t] for z, t in ((2.30, 1), (-1.75, 2)) for s in (1, -1)] + [[.5, 1.42, 2.25, 0, 5]])
ALL = [(auto, AUTO), (ape, APE), (ace, ACE), (tanker, TANKER)]
if __name__ == '__main__':
    import sys; from look import draw, sheet
    C = np.array([[((0x2f7d3a if v[1] == 'coat' else v[1] or 0xffffff) >> k & 255) / 255 for k in (16, 8, 0)] for v in S.values()])
    for f, h in ALL:
        if len(sys.argv) > 1 and h['id'] not in sys.argv[1:]: continue
        I = []
        for d in range(4):
            m = f(d); p, n, uv, mt, hb, t = m.arrays(); print(h['id'], d, len(p), len(t), p.min(0).round(2), p.max(0).round(2)); c = C[np.array(mt)[t[:, 0]]]; I += [draw(p, t, c, y, q) for y, q in (((35, 14), (150, 16), (90, 5)) if d == 0 else ((35, 14),))]
        sheet(I, f'/tmp/b_{h["id"]}.png')
