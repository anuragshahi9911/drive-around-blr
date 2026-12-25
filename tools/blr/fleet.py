"""Bengaluru's fleet: the bodies we keep (raw/cars/sf.bin), brought to the size of Indian cars, and our own (bodies.py) -> public/cars/{cars.bin,atlas.webp,atlas.s.webp}, src/features/cars/sizes.json.
What is written on boards and plates stands the right way round in the picture; paint.ts reads it from right to left, for the world is mirrored."""
import sys, os, json; import numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.abspath(os.path.dirname(__file__) + '/../..'); sys.path[:0] = [R + '/pipeline', os.path.dirname(__file__)]
from common import pack, unpack; from kit import shade; import bodies as B
W, H = 4096, 2048; meta, a = unpack(R + '/raw/cars/sf.bin'); OLD = {c['id']: c for c in meta['cars']}; SIZE = {s['id']: s for s in json.load(open(R + '/raw/cars/sf_sizes.json'))}; at = np.array(Image.open(R + '/raw/cars/sf_atlas.webp').convert('RGBA'))
F = '/home/user/fonts/'; kn = lambda s: ImageFont.truetype(F + 'kn-kannada.ttf', s, layout_engine=ImageFont.Layout.RAQM); LAT = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; la = lambda s, f=LAT: ImageFont.truetype(f, s)
def put(x, y, im, alpha=128): im = np.array(im.convert('RGB')); h, w = im.shape[:2]; at[y:y + h, x:x + w, :3] = im; at[y:y + h, x:x + w, 3] = alpha
# ---- the letters of the plates, the plate itself
meta['glyphs'] = GL = '0123456789ABCDEFGHJKLMNP'
for i, ch in enumerate(GL):
    im = Image.new('L', (64 * 4, 128 * 4), 255); d = ImageDraw.Draw(im); f = la(470); b = d.textbbox((0, 0), ch, font=f); t = Image.new('L', (b[2] - b[0], b[3] - b[1]), 255); ImageDraw.Draw(t).text((-b[0], -b[1]), ch, font=f, fill=18); w = min(212, int(t.width * 1.0)) if ch not in '1' else 110; t = t.resize((w, 440)); im.paste(t, ((256 - w) // 2, 36)); put(3840 + i % 4 * 64, i // 4 * 128, im.resize((64, 128), Image.LANCZOS))
im = Image.new('RGB', (1024, 512), (236, 236, 232)); d = ImageDraw.Draw(im); d.rounded_rectangle((14, 14, 1009, 497), 40, outline=(24, 24, 26), width=14); put(3840, 768, im.resize((256, 128), Image.LANCZOS))
# ---- boards: 2 columns of 384 x 96 in the place of the old taxi (x 0, y 768): 8 routes in lamps, then 16 painted ones
meta['board'] = [0, 768 / H, 384 / W, 96 / H]
def line(im, words, y, size, fill, fonts=None, wide=None):
    """words: [(text, 'k' or 'l')] in one line, centred."""
    d = ImageDraw.Draw(im); f = [(kn if k == 'k' else la)(size if k == 'l' else int(size * 1.02)) for _, k in words]; w = [d.textlength(t, font=g) for (t, _), g in zip(words, f)]; W0 = wide or im.width * .94
    if sum(w) > W0: return line(im, words, y + size * .06, size * .94, fill, fonts, wide)
    x = (im.width - sum(w)) / 2
    for (t, _), g, q in zip(words, f, w): d.text((x, y), t, font=g, fill=fill, anchor='lm'); x += q
ROUTES = [('500D', 'ಹೆಬ್ಬಾಳ', 'HEBBALA'), ('335E', 'ಕಾಡುಗೋಡಿ', 'KADUGODI'), ('201R', 'ಶ್ರೀನಗರ', 'SRINAGARA'), ('500C', 'ಬನಶಂಕರಿ', 'BANASHANKARI'), ('600F', 'ಅತ್ತಿಬೆಲೆ', 'ATTIBELE'), ('411', 'ಐಟಿಪಿಎಲ್', 'ITPL'), ('342F', 'ಸರ್ಜಾಪುರ', 'SARJAPURA'), ('G3', 'ಮೆಜೆಸ್ಟಿಕ್', 'MAJESTIC')]
for i, (n, k, e) in enumerate(ROUTES):
    im = Image.new('RGB', (1536, 384)); d = ImageDraw.Draw(im); f = la(300); d.text((40, 200), n, font=f, fill=(255,) * 3, anchor='lm'); x = 40 + d.textlength(n, font=f) + 60; q = Image.new('RGB', (int(1500 - x), 384)); line(q, [(k, 'k')], 120, 190, (255,) * 3); line(q, [(e, 'l')], 300, 130, (255,) * 3); im.paste(q, (int(x), 0)); g = np.array(im.convert('L').resize((768, 192), Image.LANCZOS)).astype(float)
    o = np.zeros_like(g); yy, xx = np.mgrid[:192, :768]; dot = np.hypot(xx % 4 - 1.5, yy % 4 - 1.5) < 1.9; c = g.reshape(48, 4, 192, 4).mean((1, 3)) > 105; o = np.kron(c, np.ones((4, 4))) * (.45 + .55 * dot) * 255; put(i % 2 * 384, 768 + i // 2 * 96, Image.fromarray(o.astype(np.uint8)).resize((384, 96), Image.LANCZOS))
Y, K_, WH, RD, GN, BL = (244, 196, 32), (22, 20, 18), (240, 238, 230), (178, 24, 20), (22, 96, 44), (24, 60, 140)
PAINTED = [  # behind autos: 8
 (Y, RD, [[('ನಮ್ಮ ಬೆಂಗಳೂರು', 'k')]], None), (K_, Y, [[('Meter? Eke? ', 'l'), ('ಒಂದೂವರೆ', 'k')], [('ONE AND A HALF, SIR', 'l')]], None), (Y, K_, [[("DON'T FOLLOW ME", 'l')], [("I AM ALSO LOST", 'l')]], None), (GN, Y, [[('ನಿಧಾನವೇ ಪ್ರಧಾನ', 'k')], [('SLOW IS FAST', 'l')]], None),
 (Y, BL, [[('ಅಮ್ಮನ ಆಶೀರ್ವಾದ', 'k')], [("MOTHER'S BLESSING", 'l')]], None), (WH, RD, [[('LOVE IS SLOW', 'l')], [('TRAFFIC IS SLOWER', 'l')]], None), (K_, WH, [[('ಅಪ್ಪು', 'k')]] if 0 else [[('U-TURN KING', 'l')]], None), (Y, GN, [[('ಕನ್ನಡ ಗೊತ್ತಿಲ್ಲ', 'k'), ('?', 'l')], [('NO PROBLEM. SIT, SIR', 'l')]], None),
 # goods and water: 8
 (Y, K_, [[('SOUND HORN', 'l')], [('ಹಾರನ್ ಮಾಡಿ', 'k')]], None), (RD, Y, [[('HORN OK PLEASE', 'l')]], None), (BL, WH, [[('ಕುಡಿಯುವ ನೀರು', 'k')], [('DRINKING WATER', 'l')]], None), (WH, BL, [[('ನೀರು ಸರಬರಾಜು', 'k')], [('WATER SUPPLY', 'l')]], None),
 (Y, RD, [[('KEEP DISTANCE', 'l')], [('ಅಂತರ ಕಾಪಾಡಿ', 'k')]], None), (GN, WH, [[('HORN OK PLEASE', 'l')]], None), (WH, RD, [[('BREAK FAILS OFTEN', 'l')], [('PRAY WITH ME', 'l')]] if 0 else [[('NO HURRY', 'l')], [('NO WORRY', 'l')]], None), (BL, Y, [[('ಶುಭ ಪ್ರಯಾಣ', 'k')], [('HAPPY JOURNEY', 'l')]], None)]
for i, (bg, fg, L, _) in enumerate(PAINTED):
    im = Image.new('RGB', (1536, 384), bg); d = ImageDraw.Draw(im); d.rectangle((14, 14, 1521, 369), outline=fg, width=10); n = len(L)
    for j, w in enumerate(L): line(im, w, (200 if n == 1 else 120 + 150 * j), 210 if n == 1 else 140, fg, wide=1410)
    g = np.random.default_rng(i).normal(0, 6, (96, 384, 1)); put(i % 2 * 384, 768 + (4 + i // 2) * 96 if i < 8 else 0, Image.fromarray(np.clip(np.array(im.resize((384, 96), Image.LANCZOS)) + g, 0, 255).astype(np.uint8))) if i < 8 else put(768 + (i - 8) % 2 * 384, 768 + (i - 8) // 2 * 96, Image.fromarray(np.clip(np.array(im.resize((384, 96), Image.LANCZOS)) + g, 0, 255).astype(np.uint8)))
# columns 0, 1: routes in rows 0-3, autos in rows 4-7; columns 2, 3: goods and water in rows 0-3
at[1075:1536, 3584:4096, :3] = 40; at[1075:1536, 3584:4096, 3] = 128      # what is left of San Francisco
# ---- colours for our own bodies: blocks of 16 from (3584, 1088)
SW = {}
def swatch(h):
    if h not in SW: i = len(SW); x, y = 3584 + i % 16 * 16, 1088 + i // 16 * 16; at[y:y + 16, x:x + 16, :3] = [h >> 16 & 255, h >> 8 & 255, h & 255]; at[y:y + 16, x:x + 16, 3] = 128; SW[h] = ((x + 8) / W, (y + 8) / H)
    return SW[h]
at[1072:1088, 3584:3600] = [225, 225, 225, 255]; COAT = (3592 / W, 1080 / H); old_sw = {tuple(np.round([u * W, v * H]).astype(int)): k for k, (u, v) in meta['sw'].items()}
P, N, UV, MT, IX, CARS, sizes = [], [], [], [], [], [], []; nv = ni = 0
def lod(p, n, uv, mt, f, soft=0, col=None):
    global nv, ni; assert abs(p).max() < 8.19, abs(p).max(); P.append(np.round(p * 4000).astype(np.int16)); n = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-9); N.append(np.c_[np.round(n * 127), np.zeros(len(n))].astype(np.int8)); UV.append(np.round(np.clip(uv, 0, 1) * 65535).astype(np.uint16) if col is None else np.ascontiguousarray(col.astype(np.uint8)).view(np.uint16).reshape(-1, 2)); MT.append(mt.astype(np.uint8)); IX.append(f.astype(np.uint16).ravel()); r = [nv, len(p), ni, int(f.size - soft), int(soft)]; nv += len(p); ni += f.size; assert len(p) < 65536; return r
def keep(src, new, k=(1, 1, 1), edit=None, trade=False):
    """A body as it was, other in size: wheels stay round and as wide as before."""
    c = OLD[src]; k = np.array(k, float); s0 = SIZE[src]; hubs = [[h[0] * k[0], h[1] * k[1], h[2] * k[2], h[3] * k[1], *h[4:]] for h in c['hubs']]; L = []
    for q, (v, n, st, hard, soft) in enumerate(c['lods']):
        p = a['pos'][v * 3:(v + n) * 3].reshape(-1, 3) / 4000; nm = a['nrm'][v * 4:(v + n) * 4].reshape(-1, 4)[:, :3] / 127; mt = a['mat'][v * 4:(v + n) * 4].reshape(-1, 4).copy(); f = a['idx'][st:st + hard + soft].reshape(-1, 3); w = mt[:, 0] >> 4; o = p * k; nn = nm / k; hub = q < 2
        if hub:
            for i, h in enumerate(c['hubs']):
                g = w == i + 1
                if h[3] > 0: o[g] = (p[g] - h[:3]) * [1, k[1], k[1]] + hubs[i][:3]; nn[g] = nm[g]
        pl = (mt[:, 0] & 15) == 7; mt[pl, 1] = 200 if trade else 250 if new == 'electric' else 100
        uv = a['uv'][v * 2:(v + n) * 2].reshape(-1, 2) / 65535 if hub else np.zeros((n, 2)); col = None if hub else np.frombuffer(a['uv'][v * 2:(v + n) * 2].tobytes(), np.uint8).reshape(-1, 4).copy()
        if edit: o, nn, uv, mt, col, f, drop = edit(p, o, nn, uv, mt, col, f, q); t = ~drop[f].any(1); s0f = hard // 3; hard, soft = int(t[:s0f].sum() * 3), int(t[s0f:].sum() * 3); f = f[t]
        L.append(lod(o, nn, uv, mt, f, soft, col))
    CARS.append(dict(id=new, hubs=[[round(float(x), 4) for x in h] for h in hubs], size=[], over=0, z=[], lods=L)); z = dict(s0); z.update(id=new, len=round(s0['len'] * k[2], 3), wide=round(s0['wide'] * k[0], 3), high=round(s0['high'] * k[1], 3), front=round(s0['front'] * k[2], 3), rear=round(s0['rear'] * k[2], 3), track=round(s0['track'] * k[0], 3), r=round(s0['r'] * k[1], 4)); sizes.append(z)
def own(build, head, wide):
    L = []; ks = list(B.S.values()); top = 0
    for d in range(4):
        m = build(d); p, n, uv, mt, hb, f = m.arrays(); mt = np.array(mt); sh = shade(p, n, f, cell=.03, far=.6 if p[:, 2].max() < 2.5 else 1.0) if d < 3 else np.clip(.55 + .45 * n[:, 1], .4, 1); kind = np.array([k[0] for k in ks])[mt]; M = np.zeros((len(p), 4)); M[:, 0] = kind | (hb.astype(int) << 4 if d < 2 else 0); M[:, 1] = np.array([k[2] for k in ks])[mt] * 255; M[:, 2] = np.array([k[3] for k in ks])[mt] * 255; M[:, 3] = sh * 255; M[kind == 7, 1] = 200; M[kind == 10, 1] = dict(auto=115, tanker=250).get(head['id'], 200); top = max(top, p[:, 1].max()); col = None
        if d < 2:
            q = np.array([(0, 0) if k[1] is None else COAT if k[1] == 'coat' else swatch(k[1]) for k in ks])[mt]; sp = np.isin(kind, (7, 10)); pl = meta['plate']; q[sp] = uv[sp] * pl[2:] + pl[:2]; uv = q
        else: col = np.array([(225, 225, 225, 255) if k[1] == 'coat' else (200, 200, 200, 0) if k[1] is None else (k[1] >> 16 & 255, k[1] >> 8 & 255, k[1] & 255, 0) for k in ks])[mt]; M[(kind == 10) | (kind == 7), 0] = 0
        soft = 0
        if d == 0: g = np.isin(kind[f], (2, 8)).all(1); f = np.r_[f[~g], f[g]]; soft = int(g.sum() * 3)
        if d == 0: lo, hi = p[:, 2].min(), p[:, 2].max()
        L.append(lod(p, n, uv, M, f, soft, col)); print(' ', head['id'], d, len(p), len(f), soft // 3)
    hubs = [h or [0, 0, 0, 0, 2] for h in head['hubs']]; CARS.append(dict(id=head['id'], hubs=hubs, size=[], over=0, z=[], lods=L)); fr = [h for h in hubs if h[4] == 1][0]; re = [h for h in hubs if h[4] == 2 and h[3]][0]; sizes.append(dict(id=head['id'], len=round(float(hi - lo), 3), wide=wide, high=round(float(top), 3), front=fr[2], rear=re[2], track=round(abs(re[0]) * 2, 3), r=re[3]))
def names(uv, mt): return np.array([old_sw.get(tuple(x), '') for x in np.round(uv * [W, H]).astype(int)])
def bus(p, o, nn, uv, mt, col, f, q):
    """White over blue, or whatever colour the bus has: below its belt it takes its coat. The rack for bicycles goes."""
    drop = (p[:, 2] > 5.42) & (p[:, 1] < 1.2) & (abs(p[:, 0]) < .86) & (np.minimum(1, 1) > 0); pt = (mt[:, 0] & 15) == 1
    if q < 2:
        nm = names(uv, mt); band = nm == '(0.66, 0.16, 0.115)'; print('   bus', q, {k: int((nm == k).sum()) for k in np.unique(nm)}) if q == 0 else 0
        band &= True; pf = (pt & ~band)[f].all(1); hi = p[f][..., 1].mean(1) > 1.25; mix = np.zeros(len(p), int); mix[f[pf & hi]] |= 1; mix[f[pf & ~hi]] |= 2; two = np.flatnonzero(mix == 3); new = np.full(len(p), -1); new[two] = len(p) + np.arange(len(two)); g = pf & hi; w = new[f[g]]; f = f.copy(); f[g] = np.where(w >= 0, w, f[g]); take = np.r_[np.arange(len(p)), two]; p, o, nn, uv, mt = p[take], o[take], nn[take], uv[take], mt[take]; nm = nm[take]; band = band[take]; drop = drop[take]; pt = pt[take]; top = np.r_[(mix == 1), np.ones(len(two), bool)]; top[f[g].ravel()] = True; uv = uv.copy(); uv[top] = swatch(0xe6e8e6); mt[top, 0] = mt[top, 0] & 240; mt[top, 1] = 80; uv[band] = swatch(0xe6e8e6); uv[pt & ~top & ~band] = COAT; steel = (nm == '(0.62, 0.63, 0.65)') & drop; drop = steel
        g = (mt[:, 0] & 15) == 10; k = p[g] if q < 2 else None
        if g.any():      # the sign over the windscreen, as wide as the bus; the one behind; the one beside the door
            z = o[g]; fr = z[:, 2] > 4; z[fr, 0] *= 3.1; z[fr, 1] = np.where(z[fr, 1] > 2.66, 2.81, 2.53); z[fr, 2] += .012; bk = z[:, 2] < -4; z[bk, 0] *= 2.9; z[bk, 1] += np.where(z[bk, 1] > 2.45, .06, 0); sd = abs(z[:, 2] - 3.12) < .3; z[sd, 2] = 3.12 + (z[sd, 2] - 3.12) * 2.1; o = o.copy(); o[g] = z; mt[g, 1] = 40
    else: col = col.copy(); red = (col[:, 0].astype(int) > col[:, 2].astype(int) * 1.6) & (col[:, 0] > 90) & (p[:, 1] > .9) & (p[:, 1] < 1.35); hi = pt & (p[:, 1] > 1.32); mt[hi | red, 0] = 0; col[hi | red] = (230, 232, 230, 0); lo = pt & ~hi & ~red; col[lo] = (225, 225, 225, 255); drop = np.zeros(len(p), bool)
    return o, nn, uv, mt, col, f, drop
def coach(p, o, nn, uv, mt, col, f, q):
    if q < 2: mt[(mt[:, 0] & 15) == 10, 0] &= 240
    return o, nn, uv, mt, col, f, np.zeros(len(p), bool)
keep('hatch', 'hatch', (.95, .985, .92)); keep('fit', 'tall', (.94, 1.09, .90)); keep('hybrid', 'compact', (.95, .995, .875)); keep('sedan', 'sedan', (1.02, 1.07, .985)); keep('electric', 'electric', (.95, 1.03, .92)); keep('cuv', 'cuv', (.965, 1.03, .915)); keep('suv', 'suv', (.89, .93, .86)); keep('minivan', 'muv', (.92, .91, .89)); keep('van', 'traveller', (.95, 1.12, .97), trade=True); keep('truck', 'truck', (.92, .94, .86), trade=True)
own(B.auto, B.AUTO, 1.3); own(B.ape, B.APE, 1.42); own(B.ace, B.ACE, 1.54); own(B.tanker, B.TANKER, 2.3); keep('bus', 'bus', (1, 1, 1), bus, True); keep('coach', 'coach', (1, 1, .92), coach, True)
meta['cars'] = CARS; meta['swatch'] = {hex(k): v for k, v in SW.items()}; n = pack(R + '/public/cars/cars.bin', meta, dict(pos=np.concatenate(P).ravel(), nrm=np.concatenate(N).ravel(), uv=np.concatenate(UV).ravel(), mat=np.concatenate(MT).ravel(), idx=np.concatenate(IX))); json.dump(sizes, open(R + '/src/features/cars/sizes.json', 'w'), separators=(',', ':')); print(n, 'bytes', [(s['id'], s['len'], s['wide'], s['high']) for s in sizes])
im = Image.fromarray(at); im.save(R + '/public/cars/atlas.webp', quality=86, method=5, exact=True); im.resize((2048, 1024), Image.LANCZOS).save(R + '/public/cars/atlas.s.webp', quality=86, method=5, exact=True); Image.fromarray(at[768:1536, :1536, :3]).save('/tmp/boards.png'); Image.fromarray(at[0:896, 3840:4096, :3]).save('/tmp/gl.png')
