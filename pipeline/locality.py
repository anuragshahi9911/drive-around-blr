"""What each neighbourhood of Bangalore is like: how its ordinary houses look, which shops line its streets, which trees stand there.
Known places by name (circles, from general knowledge of the city), the rest by what the outlines themselves say (density, size, distance from the middle).
  zone(x, z) -> index in ZONES for metres of this area;  looks(...) -> LOOKS for single buildings (src/features/houses/level.ts counts them the same way);  species(...) for trees;  SHOPS_OF for x_shops.py"""
import numpy as np
from common import *
ZONES = ['builder', 'pete', 'cantonment', 'old', 'dense', 'village', 'works', 'tech', 'fine']
Z = {n: i for i, n in enumerate(ZONES)}
# zone, latitude, longitude, metres. The first that holds a place wins.
KNOWN = [
    # petes and bazaars: deep narrow shop-houses wall to wall, every ground floor a shop
    ('pete', 12.9698, 77.5768, 620), ('pete', 12.9742, 77.5745, 330), ('pete', 12.9655, 77.5767, 480), ('pete', 12.9697, 77.5695, 420), ('pete', 12.9668, 77.5820, 420), ('pete', 12.9612, 77.5785, 330), ('pete', 12.9765, 77.5738, 260),
    ('pete', 12.9857, 77.6043, 470), ('pete', 12.9822, 77.6085, 300), ('pete', 12.9790, 77.6245, 280), ('pete', 12.9965, 77.6145, 200), ('pete', 13.0205, 77.5560, 200), ('pete', 13.1005, 77.5945, 260),
    # industrial estates
    ('works', 13.0320, 77.5190, 1500), ('works', 13.0225, 77.5050, 900), ('works', 13.0130, 77.5185, 650), ('works', 12.8110, 77.6930, 1700), ('works', 12.8300, 77.6850, 700), ('works', 12.9965, 77.5455, 420), ('works', 12.9900, 77.6900, 620), ('works', 12.9945, 77.7030, 560), ('works', 12.8790, 77.6440, 330), ('works', 12.9835, 77.7060, 420), ('works', 12.9560, 77.5230, 300), ('works', 13.0935, 77.5830, 450), ('works', 12.9020, 77.6260, 260), ('works', 12.8800, 77.4480, 600),
    # tech parks and the towers round them
    ('tech', 12.9860, 77.7360, 850), ('tech', 12.9775, 77.7255, 800), ('tech', 12.8450, 77.6640, 1500), ('tech', 12.9350, 77.6910, 620), ('tech', 12.9265, 77.6810, 560), ('tech', 13.0480, 77.6200, 750), ('tech', 12.9795, 77.6640, 420), ('tech', 12.9560, 77.7010, 330), ('tech', 12.9520, 77.6420, 430), ('tech', 12.9440, 77.6955, 350), ('tech', 12.9170, 77.6700, 330),
    # cantonment: bungalows, church compounds, big trees
    ('cantonment', 12.9640, 77.6030, 620), ('cantonment', 12.9575, 77.6020, 420), ('cantonment', 12.9995, 77.6130, 720), ('cantonment', 13.0025, 77.6235, 620), ('cantonment', 12.9950, 77.6260, 450), ('cantonment', 13.0020, 77.5995, 520), ('cantonment', 13.0050, 77.6155, 420), ('cantonment', 12.9700, 77.6070, 430), ('cantonment', 12.9905, 77.5925, 520), ('cantonment', 12.9860, 77.5850, 450), ('cantonment', 12.9697, 77.7510, 420), ('cantonment', 12.9760, 77.6170, 420),
    # crowded popular quarters
    ('dense', 13.0170, 77.6090, 520), ('dense', 13.0200, 77.6180, 480), ('dense', 12.9525, 77.6140, 330), ('dense', 12.9620, 77.5600, 360), ('dense', 12.9590, 77.5535, 420), ('dense', 12.9585, 77.5480, 380), ('dense', 12.9920, 77.5635, 330), ('dense', 13.0110, 77.6250, 330), ('dense', 12.9440, 77.6080, 300), ('dense', 12.9470, 77.5890, 260), ('dense', 12.9420, 77.6260, 260), ('dense', 13.0070, 77.6060, 260), ('dense', 12.9510, 77.5450, 300), ('dense', 12.9380, 77.6010, 220), ('dense', 13.0290, 77.6060, 300),
    # old layouts: Malleshwaram, Basavanagudi and their like
    ('old', 13.0035, 77.5695, 1250), ('old', 12.9890, 77.5745, 480), ('old', 12.9420, 77.5725, 950), ('old', 12.9585, 77.5655, 620), ('old', 12.9545, 77.5735, 430), ('old', 12.9500, 77.5770, 340), ('old', 12.9370, 77.5640, 430), ('old', 12.9850, 77.5640, 330),
    # wide streets with fine houses and glass fronts
    ('fine', 13.0070, 77.5800, 620), ('fine', 12.9720, 77.6410, 1000), ('fine', 12.9620, 77.6400, 500), ('fine', 12.9350, 77.6240, 850), ('fine', 12.9300, 77.6330, 600), ('fine', 12.9290, 77.5830, 900), ('fine', 12.9190, 77.5840, 700), ('fine', 12.9130, 77.6400, 1100), ('fine', 12.9110, 77.5860, 600), ('fine', 12.9075, 77.5850, 500), ('fine', 12.9910, 77.5550, 700), ('fine', 12.9780, 77.5950, 300), ('fine', 13.0290, 77.5790, 500), ('fine', 13.0600, 77.5870, 700)]
def known(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); out = np.full(len(x), -1)
    for n, la, lo, r in KNOWN[::-1]: a, b = project(lo, la); q = np.hypot(x - a, z - b) + 60 * np.sin(x / 47) * np.sin(z / 53); out[q < r] = Z[n]      # no edge as if drawn with a compass
    return out
_field = {}
def field(x, z, area, h):
    """Gets to know the area from its outlines: for cells of 64 m how much is built within 160 m, and how small the houses there are."""
    from scipy.ndimage import gaussian_filter as G; C = 64.; nx, nz = int((I1 - I0 + 2) * T / C), int((J1 - J0 + 2) * T / C); i = np.clip(((np.asarray(x) - (I0 - 1) * T) / C).astype(int), 0, nx - 1); j = np.clip(((np.asarray(z) - (J0 - 1) * T) / C).astype(int), 0, nz - 1); n, a, m, t = (np.zeros((nz, nx)) for _ in range(4)); np.add.at(n, (j, i), 1.); np.add.at(a, (j, i), area); np.add.at(m, (j, i), np.minimum(area, 400)); np.add.at(t, (j, i), h)
    n, a, m, t = (G(v, 1.6) for v in (n, a, m, t)); _field.update(C=C, n=n, built=a / C / C, size=m / np.maximum(n, 1e-6), high=t / np.maximum(n, 1e-6), nx=nx, nz=nz)
def load():
    """The same knowledge for scripts that run after s4_buildings.py."""
    if _field: return
    from s4_buildings import buildings; B = buildings(); c = np.array([[b['g'].centroid.x, b['g'].centroid.y, b['g'].area, b['h']] for b in B if not b['gone'] and not b['part']]); field(*c.T)
def zone(x, z):
    out = known(x, z); load(); x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); f = _field; i = np.clip(((x - (I0 - 1) * T) / f['C']).astype(int), 0, f['nx'] - 1); j = np.clip(((z - (J0 - 1) * T) / f['C']).astype(int), 0, f['nz'] - 1); built, size, high = f['built'][j, i], f['size'][j, i], f['high'][j, i]
    lo, la = unproject(x, z); far = np.hypot((lo - 77.5946) * 108.5, (la - 12.9716) * 110.6); rest = out < 0; g = np.zeros(len(x), int)
    g[(built > .40) & (size < 62)] = Z['dense']; g[(far > 8) & (built < .16)] = Z['village']; g[(far > 12) & (built < .24) & (high < 8)] = Z['village']; out[rest] = g[rest]; return out
# ---------------------------------------------------------------- single houses: how they are drawn (features/houses/blr.ts, `look`)
LOOKS = ['builder', 'pete', 'bungalow', 'old', 'dense', 'village', 'fine']      # 0 is what stood everywhere before
def look(zn, use, h, area, luck):
    """zn: zone; luck(): the house's own dice."""
    n = ZONES[zn]
    if use not in (0, 1, 3): return 0
    if n == 'pete': return 1 if h < 17 else 0
    if n == 'cantonment': return 2 if use == 0 and h < 9 and area > 85 and luck() < .8 else 3 if use == 0 and h < 9 and luck() < .5 else 0
    if n == 'old': return 3 if use != 1 and h < 9.5 and luck() < .62 else 0
    if n == 'dense': return 4 if use != 1 and h < 14 and area < 130 else 0
    if n == 'village' or n == 'works': return 5 if use == 0 and h < 7.5 and luck() < .7 else 4 if use == 0 and area < 60 else 0
    if n in ('fine', 'tech'): return 6 if use in (0, 1) and h > 5 and luck() < .45 else 0
    return 5 if use == 0 and h < 4.4 and luck() < .35 else 6 if h > 9 and luck() < .12 else 0
# ---------------------------------------------------------------- shops: odds that a house on a street has one, and which. Trades as in x_shops.py
STREET_ODDS = dict(pete=(.96, .74), cantonment=(.5, .02), old=(.68, .05), dense=(.86, .22), village=(.6, .04), works=(.5, .05), tech=(.66, .02), fine=(.74, .015), builder=(.72, .03))      # on a main street, on any other
TRADE_P = {      # index of TRADES of s4_buildings.py
    '': ([4, 2, 11, 12, 5, 6, 1, 8, 14, 9, 7], [.18, .16, .2, .1, .1, .1, .05, .04, .04, .02, .01]),
    'pete': ([5, 11, 4, 2, 1, 12, 8, 9, 14, 13], [.44, .33, .06, .05, .02, .03, .02, .02, .01, .02]), 'dense': ([4, 11, 2, 14, 6, 5, 8, 12, 1], [.24, .22, .16, .12, .08, .08, .04, .03, .03]), 'village': ([4, 11, 2, 14, 8, 12, 6, 1], [.30, .22, .14, .13, .05, .06, .05, .05]),
    'works': ([11, 14, 2, 4, 1, 9], [.45, .2, .15, .12, .06, .02]), 'tech': ([2, 1, 4, 12, 6, 5, 9, 11, 13], [.24, .14, .14, .1, .1, .08, .07, .08, .05]), 'fine': ([5, 2, 1, 12, 6, 4, 9, 11, 8, 10], [.24, .17, .11, .1, .11, .08, .06, .07, .04, .02])}
# names of shops that nobody knows, by quarter: (kind, what it says, weight). The kinds are those of x_shops.py
SHOPS_OF = {
    'pete': [('clothes', 'Silks & Sarees', 9), ('clothes', 'Saree Kendra', 6), ('clothes', 'Textiles', 6), ('clothes', 'Readymades Wholesale', 4), ('clothes', 'Cut Piece Centre', 3), ('hardware', 'Hardware & Tools', 7), ('hardware', 'Electricals', 7), ('hardware', 'Pipes & Fittings', 3), ('jewelry', 'Jewellers', 5), ('jewelry', 'Pearls & Bangles', 3), ('general', 'Pooja Stores', 4), ('general', 'Plastics Wholesale', 4), ('general', 'Paper Mart', 4), ('general', 'Vessels Mart', 5), ('grocery', 'Dry Fruits & Spices', 3), ('general', 'Bags & Luggage', 3), ('phone', 'Mobile Accessories', 4), ('restaurant', 'Lunch Home', 2), ('hotel', 'Lodge', 1), ('books', 'Stationery & Books', 3)],
    'dense': [('grocery', 'Provision Store', 8), ('grocery', 'Chicken Center', 5), ('grocery', 'Mutton Stall', 3), ('restaurant', 'Biryani Center', 5), ('restaurant', 'Tiffin Center', 4), ('cafe', 'Tea Stall', 4), ('phone', 'Mobile Repair', 5), ('hardware', 'Electricals', 4), ('clothes', 'Ladies Tailor', 4), ('bike', 'Auto Garage', 4), ('beauty', "Men's Parlour", 4), ('general', 'Scrap Mart', 2), ('general', 'Pan Stores', 4), ('bakery', 'Bakery', 3), ('pharmacy', 'Medicals', 2), ('vacant', '', 3)],
    'village': [('grocery', 'Provision Store', 8), ('general', 'Pan Stores', 4), ('hardware', 'Cement & Steel', 5), ('hardware', 'Hardware & Paints', 5), ('hardware', 'Granites & Tiles', 4), ('bike', 'Puncture Shop', 4), ('bike', 'Garage', 3), ('restaurant', 'Military Hotel', 4), ('restaurant', 'Family Dhaba', 3), ('general', 'Fertilizers & Seeds', 3), ('grocery', 'Milk Point', 3), ('home', 'Wood Works', 4), ('hardware', 'Welding Works', 4), ('pharmacy', 'Medicals', 2), ('vacant', '', 5)],
    'works': [('hardware', 'Engineering Works', 7), ('hardware', 'Bearings & Belts', 4), ('hardware', 'Industrial Tools', 5), ('hardware', 'Steel Traders', 5), ('hardware', 'Welding Works', 4), ('hardware', 'Electricals', 4), ('bike', 'Truck Garage', 3), ('restaurant', 'Canteen', 4), ('cafe', 'Tea Stall', 4), ('general', 'Packing Materials', 4), ('general', 'Paints & Chemicals', 3), ('vacant', '', 4)],
    'old': [('grocery', 'Condiments', 5), ('grocery', 'Provision Stores', 6), ('restaurant', 'Coffee Bar', 5), ('restaurant', 'Tiffin Room', 5), ('general', 'Pooja Stores', 4), ('books', 'Book Stall', 4), ('clothes', 'Silks & Sarees', 5), ('flowers', 'Flower Stall', 3), ('jewelry', 'Jewellers', 3), ('bakery', 'Iyengar Bakery', 4), ('pharmacy', 'Medicals', 3), ('general', 'Gift Centre', 3), ('hardware', 'Electricals', 2), ('bank', 'Co-op Society', 1), ('clothes', 'Tailors', 2)],
    'cantonment': [('bakery', 'Bakery', 5), ('restaurant', 'Kebab Corner', 4), ('restaurant', 'Biryani House', 4), ('cafe', 'Cafe', 4), ('grocery', 'Cold Storage', 5), ('clothes', 'Boutique', 4), ('clothes', 'Tailors & Drapers', 3), ('general', 'Furniture Mart', 3), ('beauty', 'Salon', 4), ('pharmacy', 'Medicals', 3), ('books', 'Book Shop', 2), ('general', 'Opticians', 2)],
    'fine': [('clothes', 'Boutique', 6), ('clothes', 'Ethnic Wear', 5), ('cafe', 'Coffee House', 5), ('restaurant', 'Kitchen & Bar', 5), ('beauty', 'Unisex Salon', 5), ('gym', 'Fitness Studio', 3), ('home', 'Furniture Studio', 4), ('home', 'Kitchens & Wardrobes', 3), ('phone', 'Electronics', 3), ('jewelry', 'Jewels', 3), ('pharmacy', 'Pharmacy', 3), ('bank', 'Bank', 2), ('optician', 'Opticians', 2), ('grocery', 'Super Market', 3)],
    'tech': [('restaurant', 'Food Court', 4), ('restaurant', 'Andhra Mess', 4), ('restaurant', 'Biryani Point', 4), ('cafe', 'Chai Point', 4), ('hotel', 'PG For Gents', 5), ('hotel', 'PG For Ladies', 4), ('grocery', 'Super Market', 5), ('beauty', 'Unisex Salon', 4), ('pharmacy', 'Pharmacy', 3), ('laundry', 'Laundry', 3), ('gym', 'Gym', 2), ('bank', 'Bank', 2), ('phone', 'Mobile Store', 3), ('vacant', '', 2)]}
# ---------------------------------------------------------------- trees: kinds of features/trees. rain tree/hongay 0, mango/neem 1, tabebuia/gulmohar 2, copperpod 3, coconut 5, silver oak 6, young 9, ashoka 11
KINDS_T = [0, 1, 2, 3, 5, 6, 9, 11]
#               street                                         garden, park, open ground
SPECIES = dict(
    builder=   ([.28, .22, .12, .14, .06, .03, .09, .06], [.18, .22, .06, .07, .26, .05, .08, .08]), pete=([.20, .34, .04, .08, .08, .02, .20, .04], [.10, .34, .03, .05, .28, .02, .14, .04]),
    cantonment=([.46, .16, .14, .14, .02, .04, .02, .02], [.40, .22, .10, .08, .08, .08, .02, .02]), old=([.32, .20, .14, .18, .08, .02, .03, .03], [.20, .26, .05, .06, .34, .03, .03, .03]),
    dense=     ([.16, .34, .05, .08, .12, .02, .20, .03], [.08, .30, .03, .04, .38, .02, .13, .02]), village=([.18, .30, .06, .06, .16, .10, .12, .02], [.08, .24, .02, .03, .46, .10, .06, .01]),
    works=     ([.24, .22, .08, .16, .04, .10, .12, .04], [.14, .24, .04, .08, .22, .16, .10, .02]), tech=([.14, .14, .28, .12, .06, .03, .12, .11], [.12, .18, .16, .08, .20, .05, .12, .09]), fine=([.40, .14, .18, .16, .03, .02, .03, .04], [.26, .20, .10, .08, .22, .04, .05, .05]))
_cum = np.array([[np.cumsum(SPECIES[n][k]) / sum(SPECIES[n][k]) for k in (0, 1)] for n in ZONES])
def species(p, street, r):
    """The kind of every tree at p, by the quarter it stands in. street: beside a kerb. r: a die for each."""
    c = _cum[zone(p[:, 0], p[:, 1]), np.where(street, 0, 1)]; return np.array(KINDS_T)[np.minimum((c < np.asarray(r)[:, None]).sum(1), len(KINDS_T) - 1)]
# what a street planted as an avenue is lined with, by quarter: ([first kind, second kind], weight)
AVENUES = dict(fine=[([0, 3], .4), ([2, 0], .25), ([3, 2], .15), ([0, 1], .2)], cantonment=[([0, 2], .5), ([0, 3], .3), ([1, 0], .2)], old=[([0, 3], .35), ([3, 2], .2), ([1, 0], .25), ([5, 1], .1), ([2, 3], .1)], village=[([5, 1], .4), ([1, 9], .3), ([6, 5], .2), ([0, 1], .1)], dense=[([1, 9], .5), ([9, 5], .3), ([0, 1], .2)], tech=[([2, 9], .4), ([11, 2], .3), ([9, 3], .3)])
LUSH = dict(pete=.35, dense=.5, village=.7, works=.8, tech=1.1, cantonment=1.35, old=1.15, fine=1.25)
if __name__ == '__main__':
    import collections; from s4_buildings import buildings; B = [b for b in buildings() if not b['gone']]; zs = zone([b['g'].centroid.x for b in B], [b['g'].centroid.y for b in B]); print(AREA, {ZONES[k]: v for k, v in collections.Counter(zs.tolist()).most_common()}, 'looks', {LOOKS[k]: v for k, v in collections.Counter(b.get('look', 0) for b in B).most_common()})
