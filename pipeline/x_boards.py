"""Pictures for the street furniture of Bangalore -> public/furniture/boards.webp, decals.webp. Called by x_furniture.py.
boards.webp: every name in Kannada over English, as white letters on nothing; three names share a cell, one in each of red, green and blue (the colour of a board comes from the model). decals.webp: 8 x 8 cells of made-up
hoardings, banners, posters and plates, all drawn here. No real firm, person or party is on them. Fonts: Noto Sans Kannada (OFL) in /tmp/kn, Liberation Sans, Big Shoulders (OFL)."""
import os, re, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from common import ROOT, apath
from x_shops_kn import kannada, rule, REAL
FO = os.path.join(ROOT, 'public', 'furniture'); KN = '/tmp/kn/kn700.ttf'; KB = '/tmp/kn/kn900.ttf'; LB = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; BIG = '/mnt/skills/examples/canvas-design/canvas-fonts/BigShoulders-Bold.ttf'
R = ImageFont.Layout.RAQM; COLS, CW, CH = 8, 256, 64
W = {k: v for k, v in (x.split(':') for x in '''main:ಮುಖ್ಯ cross:ಅಡ್ಡ road:ರಸ್ತೆ rd:ರಸ್ತೆ street:ಬೀದಿ lane:ಲೇನ್ avenue:ಅವೆನ್ಯೂ layout:ಬಡಾವಣೆ outer:ಹೊರ inner:ಒಳ ring:ವರ್ತುಲ sarjapura:ಸರ್ಜಾಪುರ sarjapur:ಸರ್ಜಾಪುರ hosur:ಹೊಸೂರು service:ಸರ್ವೀಸ್ feet:ಅಡಿ haralur:ಹರಳೂರು begur:ಬೇಗೂರು lake:ಕೆರೆ
silk:ಸಿಲ್ಕ್ board:ಬೋರ್ಡ್ silkboard:ಸಿಲ್ಕ್‌ಬೋರ್ಡ್ central:ಕೇಂದ್ರ jail:ಕಾರಾಗೃಹ electronic:ಎಲೆಕ್ಟ್ರಾನಿಕ್ city:ಸಿಟಿ whitefield:ವೈಟ್‌ಫೀಲ್ಡ್ marathahalli:ಮಾರತಹಳ್ಳಿ koramangala:ಕೋರಮಂಗಲ kormangala:ಕೋರಮಂಗಲ koramanagala:ಕೋರಮಂಗಲ bellandur:ಬೆಳ್ಳಂದೂರು bellanduru:ಬೆಳ್ಳಂದೂರು madiwala:ಮಡಿವಾಳ madivala:ಮಡಿವಾಳ
agara:ಅಗರ hsr:ಎಚ್.ಎಸ್.ಆರ್. bda:ಬಿ.ಡಿ.ಎ. complex:ಸಂಕೀರ್ಣ junction:ಜಂಕ್ಷನ್ signal:ಸಿಗ್ನಲ್ gate:ಗೇಟ್ bus:ಬಸ್ stop:ನಿಲ್ದಾಣ stand:ನಿಲ್ದಾಣ depot:ಡಿಪೋ school:ಶಾಲೆ college:ಕಾಲೇಜು hospital:ಆಸ್ಪತ್ರೆ temple:ದೇವಸ್ಥಾನ police:ಪೊಲೀಸ್ station:ಠಾಣೆ railway:ರೈಲ್ವೆ tank:ಕೆರೆ water:ನೀರಿನ bund:ದಂಡೆ post:ಅಂಚೆ office:ಕಚೇರಿ
kr:ಕೆ.ಆರ್. btm:ಬಿ.ಟಿ.ಎಂ. mg:ಎಂ.ಜಿ. puram:ಪುರಂ hebbal:ಹೆಬ್ಬಾಳ bommanahalli:ಬೊಮ್ಮನಹಳ್ಳಿ dommasandra:ದೊಮ್ಮಸಂದ್ರ varthur:ವರ್ತೂರು attibele:ಅತ್ತಿಬೆಲೆ ejipura:ಈಜಿಪುರ srinivagilu:ಶ್ರೀನಿವಾಗಿಲು iblur:ಇಬ್ಬಲೂರು ibblur:ಇಬ್ಬಲೂರು kadubeesanahalli:ಕಾಡುಬೀಸನಹಳ್ಳಿ kadubisanahalli:ಕಾಡುಬೀಸನಹಳ್ಳಿ kadabeesanahalli:ಕಾಡುಬೀಸನಹಳ್ಳಿ
devarabeesanahalli:ದೇವರಬೀಸನಹಳ್ಳಿ panathur:ಪಣತ್ತೂರು kariyammana:ಕರಿಯಮ್ಮನ kariammana:ಕರಿಯಮ್ಮನ kariyamma:ಕರಿಯಮ್ಮನ agrahara:ಅಗ್ರಹಾರ boganahalli:ಬೋಗನಹಳ್ಳಿ bhoganahalli:ಬೋಗನಹಳ್ಳಿ bhogganahalli:ಬೋಗನಹಳ್ಳಿ kudlu:ಕೂಡ್ಲು mangammanapalya:ಮಂಗಮ್ಮನಪಾಳ್ಯ mangammanapalaya:ಮಂಗಮ್ಮನಪಾಳ್ಯ mangammapalaya:ಮಂಗಮ್ಮನಪಾಳ್ಯ somasundarapalya:ಸೋಮಸುಂದರಪಾಳ್ಯ
venkatapura:ವೆಂಕಟಾಪುರ kasavanahalli:ಕಸವನಹಳ್ಳಿ choodasandra:ಚೂಡಸಂದ್ರ hosapalya:ಹೊಸಪಾಳ್ಯ hosa:ಹೊಸ bandepalya:ಬಂಡೇಪಾಳ್ಯ viratnagar:ವಿರಾಟ್‌ನಗರ siddapura:ಸಿದ್ದಾಪುರ kempapura:ಕೆಂಪಾಪುರ junnasandra:ಜುನ್ನಸಂದ್ರ doddakannelli:ದೊಡ್ಡಕನ್ನಲ್ಲಿ chikkanayakanahalli:ಚಿಕ್ಕನಾಯಕನಹಳ್ಳಿ someshwara:ಸೋಮೇಶ್ವರ mahayogi:ಮಹಾಯೋಗಿ vemana:ವೇಮನ
roopena:ರೂಪೇನ kudremukha:ಕುದುರೆಮುಖ colony:ಕಾಲೋನಿ quarters:ವಸತಿಗೃಹ flyover:ಮೇಲ್ಸೇತುವೆ underpass:ಕೆಳಸೇತುವೆ market:ಮಾರುಕಟ್ಟೆ masjid:ಮಸೀದಿ park:ಪಾರ್ಕ್ tech:ಟೆಕ್ gear:ಗೇರ್ dinne:ದಿಣ್ಣೆ anjaneya:ಆಂಜನೇಯ swamy:ಸ್ವಾಮಿ sri:ಶ್ರೀ sai:ಸಾಯಿ balaji:ಬಾಲಾಜಿ old:ಹಳೆ new:ಹೊಸ link:ಲಿಂಕ್ bwssb:ಬಿ.ಡಬ್ಲ್ಯೂ.ಎಸ್.ಎಸ್.ಬಿ.
garden:ಗಾರ್ಡನ್ village:ಗ್ರಾಮ national:ರಾಷ್ಟ್ರೀಯ games:ಕ್ರೀಡಾ devi:ದೇವಿ doddamma:ದೊಡ್ಡಮ್ಮ rama:ರಾಮ sector:ಸೆಕ್ಟರ್ sony:ಸೋನಿ world:ವರ್ಲ್ಡ್ block:ಬ್ಲಾಕ್ carmelaram:ಕಾರ್ಮೆಲಾರಂ sakra:ಸಕ್ರ government:ಸರ್ಕಾರಿ wind:ವಿಂಡ್ tunnel:ಟನಲ್ passport:ಪಾಸ್‌ಪೋರ್ಟ್ towards:ಕಡೆಗೆ'''.split())}
SAY = dict(A='ಎ', B='ಬಿ', C='ಸಿ', D='ಡಿ', E='ಇ', F='ಎಫ್', G='ಜಿ', H='ಎಚ್', I='ಐ', J='ಜೆ', K='ಕೆ', L='ಎಲ್', M='ಎಂ', N='ಎನ್', P='ಪಿ', R='ಆರ್', S='ಎಸ್', T='ಟಿ', V='ವಿ', W='ಡಬ್ಲ್ಯೂ', X='ಎಕ್ಸ್', Y='ವೈ', O='ಓ', Q='ಕ್ಯೂ', U='ಯು', Z='ಝಡ್')
num = lambda d: ''.join(chr(0xce6 + int(c)) for c in d)
def clean(n):
    """As a sign painter writes it: 27th Main Road."""
    n = re.sub(r'\s*\(.*?\)', '', n).strip(); n = re.sub(r'\b[Rr]d\b', 'Road', n); n = re.sub(r'(Main|Cross)$', r'\1 Road', n); return re.sub(r'\b(road|cross|main)\b', lambda m: m[0].capitalize(), n)
def say(n):
    """A street's or a stop's name in Kannada."""
    if re.search('[ಀ-೿]', n): return n
    if n.strip().lower() in REAL: return REAL[n.strip().lower()]
    n = clean(n).replace('.', ' '); out = []
    for w in re.findall(r"[A-Za-z]+|\d+(?:st|nd|rd|th)?(?:\s?[A-J](?=\d?\s))?\d?|&", n):
        if w[0].isdigit(): m = re.match(r'(\d+)(st|nd|rd|th)?\s?([A-J]?)(\d?)', w); out.append(num(m[1]) + ('ನೇ' if m[2] or m[3] else '') + (' ' + SAY[m[3]] if m[3] else '') + (num(m[4]) if m[4] else '')); continue
        if len(w) == 1 and w.isupper() and w in SAY: out.append(SAY[w]); continue
        k = W.get(w.lower()) or kannada(w) or (''.join(SAY[c] + '.' for c in w if c in SAY) if w.isupper() and len(w) < 5 else None) or rule(w); out.append(k or '')
    return ' '.join(o for o in out if o).replace('.', '')
def line(t, px, font, wide, squeeze=.62):
    f = ImageFont.truetype(font, px * 4, layout_engine=R); b = f.getbbox(t); im = Image.new('L', (max(1, b[2] - b[0] + 8), int(px * 5.6)), 0); ImageDraw.Draw(im).text((4 - b[0], px * .5), t, 255, font=f); w = im.width / 4; q = min(1, wide / w); s = 1 if q > squeeze else q / squeeze
    return im.resize((max(1, int(w * q)), max(1, int(im.height / 4 * s))), Image.LANCZOS)
def boards(names):
    """names: (english, kannada or '' for one line) in order."""
    rows = -(-len(names) // (3 * COLS)); out = np.zeros((rows * CH, COLS * CW, 3), np.uint8)
    for i, (en, kn) in enumerate(names):
        im = Image.new('L', (CW, CH), 0)
        def mid(l, y): im.paste(255, ((CW - l.width) // 2, int(y - l.height / 2)), l)
        if kn: mid(line(kn, 27, KN, CW - 14), 21); mid(line(en, 23, LB, CW - 14), 48)
        else: mid(line(en, 40, LB if not re.search('[ಀ-೿]', en) else KN, CW - 14), 33)
        c = i // 3; y, x = divmod(c, COLS); out[y * CH:y * CH + CH, x * CW:x * CW + CW, i % 3] = np.asarray(im)
    q = np.round(out / 255 * 7) * 255 / 7; Image.fromarray(q.astype(np.uint8)).save(apath('furniture', 'boards.webp'), lossless=True, quality=100, method=6); print('boards', out.shape, os.path.getsize(apath('furniture', 'boards.webp'))); return rows

class Pic:
    K = 2
    def __init__(s, w, h, bg): s.w, s.h = w, h; s.i = Image.new('RGB', (w * 2, h * 2), bg); s.d = ImageDraw.Draw(s.i)
    def rect(s, x, y, w, h, c, r=0): s.d.rounded_rectangle([x * 2, y * 2, (x + w) * 2, (y + h) * 2], r * 2, c)
    def oval(s, x, y, a, b, c): s.d.ellipse([(x - a) * 2, (y - b) * 2, (x + a) * 2, (y + b) * 2], c)
    def poly(s, p, c): s.d.polygon([(x * 2, y * 2) for x, y in p], c)
    def line(s, p, c, w): s.d.line([(x * 2, y * 2) for x, y in p], c, int(w * 2), 'curve')
    def text(s, x, y, t, px, c, font=BIG, fit=None, at='m', edge=None):
        f = ImageFont.truetype(font, int(px * 2), layout_engine=R); b = f.getbbox(t); w, h = b[2] - b[0], b[3] - b[1]; pad = 8; m = Image.new('L', (w + pad * 2, h + pad * 2)); ImageDraw.Draw(m).text((pad - b[0], pad - b[1]), t, 255, font=f)
        q = min(1, fit * 2 / w) if fit else 1; m = m.resize((max(1, int(m.width * q)), max(1, int(m.height * (q if q < .7 else 1)))), Image.LANCZOS); X = int(x * 2 - (m.width / 2 if at == 'm' else 0 if at == 'l' else m.width)); Y = int(y * 2 - m.height / 2)
        if edge: e = m.filter(ImageFilter.MaxFilter(9)); s.i.paste(edge, (X, Y), e)
        s.i.paste(c, (X, Y), m)
    def sun(s, x, y, c, n=18, r=700):
        for k in range(n): a, b = k * 2 * np.pi / n, (k + .5) * 2 * np.pi / n; s.poly([(x, y), (x + np.cos(a) * r, y + np.sin(a) * r), (x + np.cos(b) * r, y + np.sin(b) * r)], c)
    def face(s, x, y, r, skin=(166, 112, 76), hair=(24, 18, 16), shirt=(244, 242, 236), glasses=False, tache=True, smile=True, joined=False):
        """A cheerful nobody."""
        s.oval(x, y + r * 2.25, r * 1.75, r * 1.25, shirt); s.rect(x - r * .32, y + r * .6, r * .64, r * .7, tuple(int(v * .86) for v in skin)); s.oval(x, y - r * .22, r * .92, r * .98, hair); s.oval(x - r * .84, y + r * .05, r * .15, r * .24, skin); s.oval(x + r * .84, y + r * .05, r * .15, r * .24, skin); s.oval(x, y + r * .08, r * .8, r * .98, skin); s.poly([(x - r * .8, y - r * .22), (x - r * .55, y - r * .7), (x + r * .3, y - r * .52), (x + r * .82, y - r * .2), (x + r * .7, y - r * .95), (x, y - r * 1.2), (x - r * .72, y - r * .9)], hair)
        for q in (-1, 1): s.oval(x + q * r * .33, y + r * .0, r * .13, r * .1, (250, 248, 240)); s.oval(x + q * r * .33, y + r * .0, r * .07, r * .08, (30, 20, 16)); s.line([(x + q * r * .5, y - r * .2), (x + q * r * .18, y - r * .24)], hair, r * .1)
        if glasses:
            for q in (-1, 1): s.d.ellipse([(x + q * r * .33 - r * .26) * 2, (y - r * .24) * 2, (x + q * r * .33 + r * .26) * 2, (y + r * .24) * 2], outline=(20, 20, 24), width=max(2, int(r * .14)))
        s.line([(x, y + r * .05), (x + r * .08, y + r * .32), (x - r * .04, y + r * .34)], tuple(int(v * .78) for v in skin), r * .06)
        if tache: s.poly([(x - r * .42, y + r * .56), (x, y + r * .4), (x + r * .42, y + r * .56), (x, y + r * .56)], hair)
        if smile: s.poly([(x - r * .34, y + r * .6), (x + r * .34, y + r * .6), (x + r * .16, y + r * .76), (x - r * .16, y + r * .76)], (250, 246, 238))
        if joined: s.poly([(x - r * .3, y + r * 2.5), (x, y + r * 1.35), (x + r * .3, y + r * 2.5)], skin)
def auto(q, x, y, s, c=(248, 190, 24)):
    g, k = (30, 92, 52), (24, 24, 26); f = lambda u, v: (x + u * s, y + v * s); q.poly([f(-1, -.9), f(.55, -.9), f(.95, -.2), f(1, .35), f(-1, .35)], g); q.poly([f(-1.02, -1.02), f(.6, -1.02), f(.72, -.8), f(-1.02, -.8)], c); q.poly([f(.42, -.74), f(.6, -.74), f(.84, -.22), f(.42, -.22)], (190, 214, 220)); q.poly([f(-.62, -.72), f(.22, -.72), f(.22, .1), f(-.62, .1)], (60, 52, 48)); q.rect(x - s, y - .12 * s, 2 * s, .16 * s, c)
    for u in (-.62, .72): q.oval(x + u * s, y + .42 * s, .26 * s, .26 * s, k); q.oval(x + u * s, y + .42 * s, .11 * s, .11 * s, (150, 150, 150))
def marigold(q, x0, x1, y, n=22, d=16):
    for i in range(n): t = i / (n - 1); q.oval(x0 + (x1 - x0) * t, y + d * np.sin(t * np.pi * 4) ** 2, 8, 8, ((242, 134, 24), (250, 200, 40))[i % 2])
def decals():
    C = 256; sheet = Image.new('RGB', (C * 8, C * 8), (120, 120, 116)); rng = np.random.default_rng(8)
    def put(q, cell, w=1, h=1): sheet.paste(q.i.resize((C * w, C * h), Image.LANCZOS), (cell % 8 * C, cell // 8 * C))
    def ad(bg): return Pic(512, 256, bg)
    WH, BK, YE, RE = (252, 250, 244), (22, 22, 26), (252, 206, 40), (208, 38, 34)
    # --- hoardings, two cells wide: 0 2 4 6 | 8 10 12 14 | 16 18 20 22
    q = ad((252, 206, 40)); auto(q, 396, 150, 88, (24, 24, 26)); q.text(24, 60, 'ONE AND A HALF', 66, BK, at='l', fit=280); q.text(24, 122, 'METER?', 66, RE, at='l'); q.text(24, 180, 'Feelings fare. No refunds.', 22, BK, LB, at='l', fit=270); q.text(24, 222, 'ಮೀಟರ್ ಮೇಲೆ ಒಂದೂವರೆ', 24, BK, KB, at='l', fit=270); put(q, 0, 2)
    q = ad((18, 92, 160)); q.sun(420, 128, (30, 112, 184)); q.rect(330, 48, 170, 150, WH, 12); [q.rect(344 + i % 3 * 50, 62 + i // 3 * 42, 42, 32, ((206, 60, 50), (250, 190, 40), (60, 160, 90))[i % 3], 4) for i in range(9)]; q.text(20, 58, '3 BHK', 84, YE, at='l'); q.text(20, 122, '45 minutes from everywhere', 25, WH, LB, at='l', fit=290); q.text(20, 160, '(on Sunday, 4 AM)', 21, (190, 216, 240), LB, at='l'); q.text(20, 214, 'LAKE VIEW* RESIDENCES', 28, WH, at='l', fit=290); q.text(415, 224, '*lake may be traffic', 13, WH, LB, fit=170); put(q, 2, 2)
    q = ad((206, 30, 44)); q.sun(110, 150, (222, 52, 60)); q.oval(110, 146, 74, 74, WH); [q.oval(110 + 40 * np.cos(a), 146 + 40 * np.sin(a), 15, 15, (232, 196, 120)) for a in np.arange(0, 6.2, 1.05)]; q.oval(110, 146, 18, 18, (150, 190, 90)); q.text(350, 62, 'BENNE DOSA', 70, WH, fit=290); q.text(350, 122, 'Queue starts at 6 AM', 26, YE, LB, fit=290); q.text(350, 162, 'Regret starts at noon', 26, YE, LB, fit=290); q.text(350, 214, 'ಬೆಣ್ಣೆ ದೋಸೆ ತಿನ್ನಿ ಬನ್ನಿ', 30, WH, KB, fit=290); put(q, 4, 2)
    q = ad((28, 30, 44)); [q.rect(0, 180 + i * 14, 512, 7, ((240, 76, 60), (250, 160, 50), (250, 216, 80))[i % 3]) for i in range(6)]; q.text(256, 60, 'YOU ARE NOT STUCK IN TRAFFIC', 52, WH, fit=480); q.text(256, 124, 'YOU ARE TRAFFIC', 66, YE, fit=440); q.text(256, 168, 'A public thought by nobody in particular', 16, (180, 184, 200), LB); put(q, 6, 2)
    q = ad((34, 130, 84)); q.face(96, 96, 54, glasses=True, shirt=(120, 170, 220)); q.text(340, 54, 'STARTUP IDEA?', 62, WH, fit=310); q.text(340, 108, 'Your landlord has one too.', 25, YE, LB, fit=310); q.text(340, 152, 'CO-WORK. CO-LIVE. CO-WAIT.', 34, WH, fit=310); q.rect(230, 186, 220, 44, YE, 22); q.text(340, 208, '10th floor, lift on 3rd', 20, BK, LB, fit=200); put(q, 8, 2)
    q = ad(WH); q.rect(0, 0, 512, 72, (120, 40, 130)); q.text(256, 36, 'CRACK EVERY EXAM', 58, WH, fit=470); [q.face(62 + i * 97, 126, 27, shirt=((200, 60, 60), (60, 90, 170), (60, 140, 90), (220, 160, 50), (120, 70, 150))[i], tache=i % 2 == 0, glasses=i % 3 == 0) for i in range(5)]; q.rect(0, 196, 512, 60, YE); q.text(256, 226, 'All toppers are from our centre. Even yours.', 24, BK, LB, fit=480); put(q, 10, 2)
    q = ad((246, 232, 206)); [q.poly([(330 + i * 30, 40 + i * 6), (480, 60 + i * 26), (460, 80 + i * 26), (320 + i * 26, 62 + i * 8)], ((170, 30, 70), (220, 150, 40), (30, 110, 100), (90, 40, 120), (200, 80, 40))[i]) for i in range(5)]; q.text(24, 62, 'NAMMA SILKS', 66, (140, 20, 60), at='l', fit=290); q.text(24, 116, 'ನಮ್ಮ ಸೀರೆ ನಮ್ಮ ಹೆಮ್ಮೆ', 32, (140, 20, 60), KB, at='l', fit=290); q.text(24, 172, 'Just one saree more', 27, BK, LB, at='l', fit=290); q.text(24, 214, 'than the cupboard holds', 27, BK, LB, at='l', fit=290); put(q, 12, 2)
    q = ad((14, 24, 70)); q.sun(256, 300, (24, 40, 100), 26); q.text(256, 56, 'NOW IN THEATRES', 34, YE, at='m'); q.text(256, 122, 'ಸಿಲ್ಕ್ ಬೋರ್ಡ್', 74, WH, KB, fit=420, edge=RE); q.text(256, 192, 'SILK BOARD: THE LONG WAIT', 40, YE, fit=450); q.text(256, 232, '3 hours. No interval. No U-turn.', 20, WH, LB); put(q, 14, 2)
    q = ad((240, 120, 30)); q.rect(326, 30, 160, 196, WH, 16); q.oval(406, 110, 58, 40, (250, 214, 120)); q.oval(406, 104, 50, 30, (236, 180, 70)); [q.oval(380 + i * 26, 100 + i % 2 * 12, 7, 7, (120, 70, 30)) for i in range(3)]; q.text(406, 190, 'BIRYANI', 38, RE); q.text(26, 62, 'DELIVERED IN', 50, WH, at='l'); q.text(26, 122, '10 MINUTES', 74, BK, at='l', fit=280); q.text(26, 176, 'if the rider finds your gate', 22, WH, LB, at='l', fit=280); q.text(26, 214, 'Bhaiya, left from the temple', 22, WH, LB, at='l', fit=280); put(q, 16, 2)
    q = ad((60, 168, 196)); [q.oval(rng.uniform(0, 512), rng.uniform(150, 256), 40, 22, (90, 190, 214)) for _ in range(20)]; q.rect(400, 40, 60, 180, (232, 244, 250), 14); q.rect(414, 22, 32, 24, (30, 90, 180), 4); q.text(24, 60, 'WATER TANKER', 62, WH, at='l', fit=350); q.text(24, 118, 'Call now. Shower Thursday.', 27, (10, 50, 80), LB, at='l', fit=350); q.text(24, 172, 'ನೀರು ಬೇಕಾ ನೀರು', 40, WH, KB, at='l', fit=350); q.text(24, 222, 'Cauvery is a feeling', 22, (10, 50, 80), LB, at='l'); put(q, 18, 2)
    q = ad((250, 244, 230)); q.rect(0, 0, 512, 12, RE); q.rect(0, 244, 512, 12, RE); q.text(256, 70, 'TO LET', 120, RE); q.text(256, 150, 'THIS HOARDING IS EMPTY', 40, BK, fit=470); q.text(256, 206, 'ಈ ಜಾಗ ಬಾಡಿಗೆಗೆ ಇದೆ', 40, BK, KB, fit=440); put(q, 20, 2)
    q = ad((36, 60, 52)); [q.oval(60 + i * 56, 210, 22, 26, (90, 56, 34)) or q.oval(60 + i * 56, 200, 20, 14, (232, 210, 180)) for i in range(8)]; q.text(256, 56, 'FILTER COFFEE', 74, (236, 214, 176), fit=440); q.text(256, 116, 'Because the stand-up is at 9.', 28, WH, LB, fit=440); q.text(256, 156, 'ಒಂದು ಲೋಟ ಕಾಫಿ ಸಾವಿರ ಮಾತು', 28, (236, 214, 176), KB, fit=440); put(q, 22, 2)
    # --- flex banners: 24 26 28 30 | 32 34 36 38
    def flex(a, b, kn, en, sub, n, big=1, cell=24, foot='With love: friends circle, 5th Cross'):
        q = ad(a); q.sun(256, 128, b, 22); marigold(q, 10, 502, 14); q.face(86, 104, 56, shirt=WH, joined=True)
        for i in range(n): x = 206 + i * (272 / max(n - 1, 1)); q.oval(x, 206, 27, 27, WH); q.oval(x, 206, 24, 24, ((240, 200, 90), (190, 220, 240), (240, 190, 180))[i % 3]); q.face(x, 202, 12, tache=i % 3 != 1, glasses=i % 4 == 2, shirt=((220, 60, 50), WH, (60, 100, 180))[i % 3], smile=i % 2 == 0)
        q.text(336, 62, kn, 42, YE, KB, fit=310, edge=(120, 10, 20)); q.text(336, 112, en, 40, WH, fit=310, edge=(60, 10, 40)); q.text(336, 152, sub, 19, WH, LB, fit=300); q.rect(0, 240, 512, 16, (20, 20, 30)); q.text(256, 248, foot, 12, WH, LB); put(q, cell, 2)
    flex((196, 40, 50), (218, 72, 60), 'ಹುಟ್ಟುಹಬ್ಬದ ಶುಭಾಶಯಗಳು', 'HAPPY BIRTHDAY ANNA', 'Whole road blocked for cake cutting', 6, cell=24); flex((30, 90, 170), (56, 120, 200), 'ಕನ್ನಡ ರಾಜ್ಯೋತ್ಸವ', 'HAPPY RAJYOTSAVA', 'DJ from 6 PM to complaint', 6, cell=26); flex((230, 130, 30), (244, 160, 60), 'ಗಣೇಶ ಹಬ್ಬದ ಶುಭಾಶಯಗಳು', 'GANESHA FESTIVAL', 'Donation book is coming to your door', 5, cell=28)
    flex((40, 130, 80), (70, 156, 100), 'ಧನ್ಯವಾದಗಳು', 'THANK YOU FOR THE ROAD', 'Third inauguration of the same pothole', 7, cell=30, foot='Your humble servant, name withheld'); flex((120, 40, 130), (150, 66, 160), 'ಮದುವೆಯ ಶುಭಾಶಯ', 'LOVE WEDS ARRANGED', 'Hall behind this banner. Parking: good luck', 4, cell=32); flex((180, 30, 90), (206, 60, 116), 'ಕ್ರಿಕೆಟ್ ಪಂದ್ಯಾವಳಿ', 'TENNIS BALL CRICKET', '1st prize: a cup and a goat', 5, cell=34)
    q = ad(YE); q.rect(8, 8, 496, 240, RE); q.rect(16, 16, 480, 224, YE); q.text(256, 60, 'ದಾರಿ ಬದಲಾವಣೆ', 54, BK, KB); q.text(256, 124, 'TAKE DIVERSION', 74, BK, fit=440); q.text(256, 186, 'Work in progress since 2017', 28, RE, LB); q.text(256, 220, 'Inconvenience is regretted, daily', 20, BK, LB); put(q, 36, 2)
    q = ad((36, 100, 190)); q.rect(0, 178, 512, 78, WH); q.text(256, 50, 'ಮೆಟ್ರೋ ಕಾಮಗಾರಿ ಪ್ರಗತಿಯಲ್ಲಿದೆ', 36, WH, KB, fit=470); q.text(256, 114, 'TODAY\'S PAIN, NEXT DECADE\'S GAIN', 44, YE, fit=480); q.text(256, 216, 'METRO WORK AHEAD  •  GO SLOW', 34, (36, 100, 190), fit=470); put(q, 38, 2)
    # --- posters: 40..47
    def post(cell, bg, rows):
        q = Pic(256, 256, bg)
        for i, (y, t, px, c, f) in enumerate(rows): q.text(128, y - (6 if i == 0 and px < 80 else 0) + (2 if i == 1 and f == BIG else 0), t, px * (.76 if f == BIG and i < 2 and px < 84 else 1), c, f, fit=236)
        put(q, cell)
    post(40, WH, [(58, 'TO-LET', 84, RE, BIG), (118, '2 BHK, 3rd floor', 30, BK, LB), (156, 'Veg. No bachelors.', 26, BK, LB), (190, 'No cats. No questions.', 24, BK, LB), (228, 'ಮನೆ ಬಾಡಿಗೆಗೆ ಇದೆ', 26, RE, KB)]); post(41, YE, [(40, 'PG FOR', 60, BK, BIG), (92, 'GENTS', 80, RE, BIG), (142, '3 sharing, 4 in reality', 24, BK, LB), (180, 'Wi-Fi on terrace', 24, BK, LB), (222, 'ಊಟ ಉಂಟು', 34, RE, KB)]); post(42, (40, 110, 190), [(40, 'SPEAK', 50, WH, BIG), (92, 'ENGLISH', 72, YE, BIG), (144, 'in 30 days', 30, WH, LB), (184, 'Kannada in 3000', 26, WH, LB), (222, 'ಸ್ಪೋಕನ್ ಇಂಗ್ಲಿಷ್', 26, YE, KB)])
    post(43, (246, 244, 236), [(36, 'LOST', 66, BK, BIG), (90, 'My parking spot', 30, BK, LB), (126, 'Last seen: morning', 24, BK, LB), (160, 'White SUV in it now', 24, BK, LB), (212, 'REWARD: 1 COFFEE', 36, RE, BIG)]); post(44, (30, 140, 90), [(40, 'PACKERS', 58, WH, BIG), (92, '& MOVERS', 58, WH, BIG), (142, 'Fridge: 60% survival', 24, YE, LB), (180, 'Sofa by rope, no lift', 22, WH, LB), (222, 'ಮನೆ ಸಾಗಣೆ', 34, YE, KB)]); post(45, (212, 50, 44), [(38, 'BOREWELL', 58, WH, BIG), (92, '1,400 FT', 72, YE, BIG), (144, 'Water: maybe', 30, WH, LB), (184, 'Bill: surely', 28, WH, LB), (222, 'ಬೋರ್‌ವೆಲ್', 34, YE, KB)])
    post(46, (250, 236, 200), [(36, 'WORK FROM', 46, BK, BIG), (84, 'HOME', 78, RE, BIG), (136, 'Earn 50,000 a day*', 25, BK, LB), (174, '*day on Jupiter', 22, BK, LB), (222, 'ಮನೆಯಿಂದಲೇ ಕೆಲಸ', 26, RE, KB)]); post(47, (96, 44, 120), [(36, 'TUITIONS', 60, WH, BIG), (88, 'Class 1 to PhD', 30, YE, LB), (128, 'Same teacher', 28, WH, LB), (168, 'Same room', 28, WH, LB), (216, 'ಮನೆ ಪಾಠ', 38, YE, KB)])
    # --- plates: 48 barricade (two wide), 50 up, 51 bend one way, 52 the other, 53 danger, 54 bus, 55 no parking
    q = ad((244, 196, 24)); q.text(256, 74, 'ಸಂಚಾರ ಪೊಲೀಸ್', 84, BK, KB, fit=470); q.text(256, 184, 'TRAFFIC POLICE', 92, BK, fit=470); put(q, 48, 2); GR = (10, 96, 62)
    q = Pic(256, 256, GR); q.poly([(128, 24), (206, 112), (152, 112), (152, 232), (104, 232), (104, 112), (50, 112)], WH); put(q, 50)
    for c, s in ((51, 1), (52, -1)): q = Pic(256, 256, GR); f = lambda x: 128 + (x - 128) * s; q.poly([(f(232), 92), (f(146), 24), (f(146), 66), (f(96), 66), (f(48), 114), (f(48), 232), (f(98), 232), (f(98), 130), (f(114), 116), (f(146), 116), (f(146), 160)], WH); put(q, c)
    q = Pic(256, 256, WH); q.rect(6, 6, 244, 244, RE); q.rect(16, 16, 224, 224, WH); q.text(128, 48, 'ಅಪಾಯ', 48, RE, KB); q.oval(128, 118, 34, 32, BK); q.rect(108, 134, 40, 26, BK); [q.oval(128 + s * 13, 118, 9, 10, WH) for s in (-1, 1)]; [q.rect(112 + i * 9, 148, 5, 12, WH) for i in range(4)]; q.line([(78, 164), (178, 188)], BK, 8); q.line([(178, 164), (78, 188)], BK, 8); q.text(128, 216, 'DANGER 440 V', 38, RE, fit=210); put(q, 53)
    q = Pic(256, 256, (24, 88, 160)); q.rect(46, 40, 164, 150, WH, 18); q.rect(60, 58, 136, 60, (24, 88, 160), 6); [q.oval(78 + i * 100, 152, 12, 12, (24, 88, 160)) for i in (0, 1)]; q.rect(62, 186, 28, 24, WH, 6); q.rect(166, 186, 28, 24, WH, 6); q.text(128, 230, 'ಬಸ್ ನಿಲ್ದಾಣ', 30, WH, KB); put(q, 54)
    q = Pic(256, 256, WH); q.oval(128, 92, 78, 78, RE); q.oval(128, 92, 60, 60, (30, 70, 160)); q.line([(84, 48), (172, 136)], RE, 18); q.text(128, 202, 'NO PARKING', 46, RE, fit=230); q.text(128, 238, 'ಇಲ್ಲಿ ಗಾಡಿ ನಿಲ್ಲಿಸಬೇಡಿ', 24, BK, KB, fit=236); put(q, 55)
    # --- fronts of carts and stalls: 56..63
    def front(cell, bg, fg, kn, en, sub, ink=BK): q = Pic(256, 256, bg); q.rect(8, 8, 240, 240, fg, 10); q.rect(15, 15, 226, 226, bg, 8); q.text(128, 74, kn, 62, fg, KB, fit=210); q.text(128, 150, en, 66, fg, fit=212); q.text(128, 212, sub, 23, fg, LB, fit=212); put(q, cell)
    front(56, (24, 120, 60), WH, 'ಎಳನೀರು', 'TENDER COCONUT', 'Straw free'); front(57, (200, 40, 36), YE, 'ಬಿಸಿ ಟೀ', 'TEA  COFFEE', 'Gossip: complimentary'); front(58, YE, RE, 'ಚಾಟ್ಸ್', 'PANI PURI', 'One extra puri, always'); front(59, (244, 238, 224), (170, 30, 90), 'ಹೂವು', 'FLOWERS', 'By the arm-length'); front(60, (70, 150, 60), WH, 'ಹಣ್ಣುಗಳು', 'FRESH FRUITS', 'Do not squeeze'); front(61, (30, 70, 150), WH, 'ಇಸ್ತ್ರಿ', 'IRONING', 'Ready by tomorrow, promise'); front(62, (240, 130, 30), WH, 'ಕಬ್ಬಿನ ಹಾಲು', 'SUGARCANE JUICE', 'Bees also like'); front(63, (130, 80, 40), YE, 'ಬಜ್ಜಿ ಬೋಂಡಾ', 'HOT BAJJI', 'Rain special')
    # years of sun, dust and rain
    a = np.asarray(sheet).astype(np.float32); n = np.asarray(Image.fromarray((rng.random((44, 44)) * 255).astype(np.uint8)).resize((C * 8, C * 8), Image.BICUBIC)).astype(np.float32) / 255; g = rng.random((C * 8, C * 8), np.float32); a = a * (.9 + .1 * n[..., None]) + 6 * (1 - n[..., None]) + (g[..., None] - .5) * 5
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im.save(os.path.join(FO, 'decals.webp'), quality=84, method=6); im.resize((C * 4, C * 4), Image.LANCZOS).save(os.path.join(FO, 'decals.s.webp'), quality=82, method=6); print('decals', os.path.getsize(os.path.join(FO, 'decals.webp')))
if __name__ == '__main__': decals(); boards([(clean(n), say(n)) for n in sys.argv[1:]]) if len(sys.argv) > 1 else None
