"""Places on the map and the small stories -> public/journey/places.json, finds.json; the scooters one can take -> scooters.bin; and the paper under the map.   python3 -W ignore tools/journey/blr.py [paper]"""
import os, sys, glob, json, re
import numpy as np, shapely
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'pipeline'))
from common import *
import s2_streets as S
from s1_read import osm
JO = os.path.join(OUTA, 'journey'); os.makedirs(JO, exist_ok=True); P, E, _ = S.graph(); R = [e for e in E if not e['bridge']]; tree = shapely.STRtree([shapely.LineString(e['p']) for e in R])
def corner(a, b, *near):
    A, B = ({n for e in E if e['name'] == q for n in (e['a'], e['b'])} for q in (a, b)); C = [P[n] for n in A & B]
    if not C: print('NO CORNER', a, b); return None
    c = np.array(near and project(*near) or C[0]); return min(C, key=lambda p: np.hypot(*(p - c)))
def named(n):
    for _, g, t in osm()[2]:
        if t.get('name') == n: return np.array(g.centroid.coords[0])
    for lon, lat, t in osm()[0]:
        if t.get('name') == n: return np.array(project(lon, lat))
    print('NO PLACE', n)
def spot(w): return None if w[0] == 'c' and len(w) > 3 and not here(project(*w[3:])) else corner(*w[1:]) if w[0] == 'c' else named(w[1]) if w[0] == 'n' else np.array(project(*w[1:]))
here = lambda p: I0 * T + 40 < p[0] < I1 * T - 40 and J0 * T + 40 < p[1] < J1 * T - 40      # what stands in another area is none of this one's
def street(p, big=False):
    q = shapely.Point(p); I = tree.query(q, 'dwithin', 1500); I = [i for i in I if not big or R[i]['c'] in (1, 2, 3, 4)] or list(I); i = min(I, key=lambda i: tree.geometries[i].distance(q)); l = tree.geometries[i]; o = l.interpolate(l.project(q)); return np.array([o.x, o.y]), R[i]['name'], l.distance(q)
PLACES = [('HSR BDA Complex', ('n', 'HSR Layout BDA Complex'), 1), ('27th Main, HSR', ('c', '27th Main Road', '17th Cross Road', 77.6515, 12.912), 0), ('19th Main, HSR', ('c', '19th Main Road', '17th Cross Road', 77.64, 12.912), 0), ('24th Main, HSR', ('c', '24th Main Road', '17th Cross Road', 77.645, 12.91), 0), ('Agara Lake', ('n', 'Agara Lake Park'), 1), ('Agara junction', ('p', 77.6506, 12.9243), 1), ('Iblur junction', ('n', 'Iblur Junction'), 1), ('Iblur Lake', ('n', 'Iblur Lake'), 0),
    ('Bellandur Gate', ('p', 77.6694, 12.9187), 1), ('Green Glen Layout', ('p', 77.6702, 12.9269), 0), ('Bellandur village', ('p', 77.6755, 12.9299), 0), ('Bellandur Lake', ('p', 77.6776, 12.9325), 0), ('Ecospace', ('p', 77.6811, 12.9281), 1), ('Kaikondrahalli Lake', ('n', 'Kaikondrahalli Lake'), 0), ('Kasavanahalli Lake', ('n', 'Kasavanahalli Lake'), 0), ('Haralur Lake', ('n', 'Haralur Lake'), 0), ('Haralur junction', ('n', 'Haralur Junction'), 0), ('Somasundarapalya', ('p', 77.6525, 12.8994), 0), ('Koramangala 1st Block', ('p', 77.6328, 12.9277), 0), ('Devarabisanahalli', ('p', 77.6895, 12.9269), 0), ('Prestige Tech Park', ('n', 'Prestige Tech Park'), 0), ('Kadubeesanahalli', ('p', 77.6968, 12.9395), 0), ('Yemalur', ('p', 77.6815, 12.9463), 0), ('Sarjapur Road', ('c', 'Sarjapura Road', 'Haralur Road'), 1),
    # Indiranagar, HAL, Marathahalli
    ('100 Feet Road and 12th Main', ('p', 77.6413, 12.9699), 1), ('CMH Road', ('p', 77.6385, 12.9783), 1), ('Indiranagar metro', ('p', 77.6387, 12.9783), 0), ('Defence Colony', ('p', 77.6445, 12.9763), 0), ('Indiranagar Club', ('p', 77.6438, 12.9721), 0), ('Domlur flyover', ('p', 77.6417, 12.9630), 1), ('Domlur', ('p', 77.6387, 12.9612), 0), ('The Leela Palace', ('p', 77.6486, 12.9610), 1), ('Murugeshpalya', ('p', 77.6581, 12.9592), 0), ('HAL main gate', ('p', 77.6660, 12.9584), 0), ('HAL golf course', ('p', 77.6591, 12.9854), 0), ('Kaggadasapura Lake', ('n', 'Kaggadasapura Lake'), 0), ('C.V. Raman Nagar', ('p', 77.6640, 12.9850), 0), ('Marathahalli bridge', ('p', 77.7016, 12.9566), 1), ('Marathahalli market', ('p', 77.6949, 12.9564), 0), ('Kundalahalli Gate', ('p', 77.7150, 12.9558), 0), ('Brookefield', ('p', 77.7147, 12.9668), 0)]
# small things that anybody who has lived here knows. Nobody's shop, nobody by name.
FINDS = [
 ('Party of Two, Bill of Eight', 'He said just one drink, near the hundred feet road. That was in 2016. The table has been extended twice.', ('p', 77.6413, 12.9690)),
 ('Craft Everything', 'Craft beer, craft coffee, craft ice cream. The footpath outside is also handmade, by several departments.', ('p', 77.6400, 12.9707)),
 ('Runway View', 'For sixty years the planes came in right over this road and everybody stopped talking for ten seconds. Some people still pause.', ('p', 77.6640, 12.9588)),
 ('The Bungalow That Said No', 'Red oxide floor, a jackfruit tree, a swing. Fourteen builders have asked. She offers them coffee and says no.', ('p', 77.6455, 12.9750)),
 ('Metro Below, Metro Above', 'From up there it takes two minutes to the next station. From down here it takes a playlist.', ('p', 77.6392, 12.9785)),
 ('Marathahalli, All Change', 'Under this bridge you can get a bus to anywhere, a phone cover, a masala puri and a second-hand opinion about the best route.', ('p', 77.7005, 12.9562)),
 ('Factory Outlet', 'Everything here is sixty per cent off. It has been sixty per cent off since the shop opened.', ('p', 77.6965, 12.9565)),
 ('Flyover With a Kink', 'It bends in the middle of the air because two offices measured from two ends. By now it is a landmark.', ('p', 77.6416, 12.9640)),
 ('Second Shift', 'At two the siren goes at the aircraft factory and four thousand cycles, scooters and lunch boxes change places.', ('p', 77.6690, 12.9586)),
 ('PG, Hot Water 6 to 8', 'Four to a room, one plug point. Between them they run half the apps on your phone.', ('p', 77.6985, 12.9600)),
 ('Lane of a Thousand Startups', 'The board says dental clinic. The first floor is a unicorn. The dentist was here first.', ('p', 77.6432, 12.9665)),
 ('Meter Potta?', 'The meter is a decoration. The fare is a conversation. It starts at double and ends at "one and half, final".', ('c', '14th Main Road', '17th Cross Road', 77.638, 12.912)),
 ('One Way, More or Less', 'The arrow on the board is a suggestion. The scooter coming at you has read it, thought about it, and disagreed.', ('c', '27th Main Road', '17th Cross Road', 77.6515, 12.912)),
 ('Six in the Evening', 'Every evening the ring road becomes the longest car park in the country. People have finished podcasts here. Whole seasons of them.', ('p', 77.6765, 12.9258)),
 ('Two Minutes Away', '"Just two minutes, sir, near the signal." He has been near the signal since lunch. It is a different signal.', ('n', 'Iblur Junction')),
 ('By-Two Coffee', 'One filter coffee, two tumblers, forty minutes, three startup ideas. The bill is split by phone.', ('c', '19th Main Road', '17th Cross Road', 77.64, 12.912)),
 ('Ecosystem', 'Within a stone\'s throw of here are nine founders, eleven advisors and one person who can fix the Wi-Fi.', ('p', 77.6500, 12.9128)),
 ('The Pothole', 'It was filled in March. It was dug again in April for the cable. In May came the other cable. Now it has a name.', ('p', 77.6455, 12.9105)),
 ('Footpath, Express Lane', 'Built for walking. Used by scooters in a hurry, parked cars that are not, and one very calm dog.', ('c', '24th Main Road', '17th Cross Road', 77.645, 12.91)),
 ('The Dog of This Street', 'He belongs to nobody and everybody. By day he sleeps on the warmest car. At 2 a.m. he has opinions.', ('p', 77.6432, 12.9135)),
 ('Power Cut', 'The fans stop. Somebody says "current hoytu". Ten seconds later forty generators cough, and it is a normal evening again.', ('p', 77.6405, 12.9095)),
 ('Water Tanker', 'It leaves a trail of water all the way to the building that has none. Overtaking it is a blessing and a shower.', ('p', 77.6652, 12.9045)),
 ('Lake View', 'The brochure said lake view. It is true, from the roof, on a clear day, if you stand on the tank.', ('n', 'Iblur Lake')),
 ('Agara, Six in the Morning', 'Walkers clockwise, runners the other way, and three uncles who have come for the bench. The birds were here first.', ('n', 'Agara Lake Park')),
 ('The Lake That Foamed', 'For some years Bellandur Lake made its own foam and sent it over the road. A few times it even caught fire. People are still trying to give it back its quiet.', ('p', 77.6660, 12.9310)),
 ('Metro, Coming Soon', 'The blue barricades have been here so long that some of them have become landmarks. "Turn left after the barricade" is an address.', ('p', 77.6625, 12.9215)),
 ('Adjust Maadi', 'Two words that fit five people on a seat for three, an SUV into a gap for a scooter, and most of life into this city.', ('p', 77.6700, 12.9190)),
 ('Ten Minute Delivery', 'The onions left the dark store four minutes ago. The rider is doing his best. So is everybody in his way.', ('p', 77.6705, 12.9275)),
 ('Speed Hump, Unannounced', 'It has no paint, no sign and no permission. The street built it one night. Everybody\'s back knows exactly where it is.', ('p', 77.6385, 12.9150)),
 ('Security Uncle', 'Name, flat number, purpose, phone number, signature. Then he waves the next one through because he likes his hat.', ('p', 77.6725, 12.9285)),
 ('PG for Gents', 'Food included, Wi-Fi included, gate closed at ten thirty. The wall behind the bikes knows how that ends.', ('p', 77.6490, 12.9085)),
 ('Coconut Time', '"Ganji or water?" Three cuts of the knife, one straw, and the traffic is somebody else\'s problem.', ('p', 77.6365, 12.9125)),
 ('Work From Car', 'Camera off, mic on mute, hand on the horn. "Sorry, some disturbance on my side." There are four hundred sides here.', ('p', 77.6835, 12.9300)),
 ('Google Says Left', 'The map says left. The left is a wall with a tulsi plant on it. A boy on a cycle has made a small business of saying so.', ('p', 77.6755, 12.9080)),
 ('Weather Report', 'Morning, sweater. Noon, regret. Four o\'clock, one cloud. Five o\'clock, boat.', ('p', 77.6350, 12.9165)),
 ('House Full of Horns', 'One for hello, one for move, one for "I exist". The long one is for the signal, which turned green half a second ago.', ('p', 77.6240, 12.9170)),
 ('The Last Mango Tree', 'There was an orchard. There is an apartment named after it. This one tree would like a word with the brochure.', ('p', 77.6825, 12.9130)),
 ('Silk Board Is That Way', 'You can feel it from here. The birds fly around it.', ('p', 77.6263, 12.9172)),
 ('Double Parking, Triple Meaning', 'Hazard lights on means "I am not here". The driver is inside, choosing sweets.', ('c', '27th Main Road', '19th Cross Road', 77.6515, 12.910)),
 ('Idli Before Eight', 'Everybody stands. The chutney is unlimited, the parking is not. By nine the same corner sells phone covers.', ('p', 77.6470, 12.9155)),
 ('Home Is Where the U-Turn Is', 'Your gate is right there, forty metres away, across the divider. See you in two kilometres.', ('p', 77.6890, 12.9345)),
]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import city; PLACES += city.PLACES; FINDS += city.FINDS      # the rest of the city
def finds():
    out = []
    for t, s, w in FINDS:
        p = spot(w)
        if p is None or not here(p): continue
        q, n, d = street(p); r = 30
        while any(np.hypot(*(q - (o['x'], o['z']))) < o['r'] + r - 4 for o in out): p = p + (23, 17); q, n, d = street(p)
        if d > 60: print('FAR', round(d), t, n)
        if len(s) > 190: print('LONG', len(s), t)
        out.append(dict(t=t, s=s, x=round(float(q[0])), z=round(float(q[1])), r=r))
    open(os.path.join(JO, 'finds.json'), 'w').write(json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('},{', '},\n{')); print(len(out), 'finds')
def places():
    out = []
    for n, w, big in PLACES:
        p = spot(w)
        if p is None or not here(p): continue
        q, st, d = street(p, bool(big)); print('%-24s %-28s %3.0f m' % (n, st, d)); o = dict(n=n, x=round(float(q[0])), z=round(float(q[1])))
        if d > 25: v = p - q; o['look'] = round(float(np.degrees(np.arctan2(v[0], -v[1]))) % 360)
        out.append(o)
    json.dump(out, open(os.path.join(JO, 'places.json'), 'w'), ensure_ascii=False); print(len(out), 'places')
def scooters():
    K = json.load(open(os.path.join(OUT, 'index.json')))['props'].index('scooter'); L = []
    for f in glob.glob(os.path.join(OUT, 'tiles', '*.bin')):
        i, j = map(int, os.path.basename(f)[:-4].split('_')); _, a = unpack(f)
        if 'p_kind' in a: m = a['p_kind'] == K; L.append(np.array([i, j]) * 256 + a['p_pos'].reshape(-1, 2)[m] / 50)
    L = np.concatenate(L); c = np.floor(L / 210).astype(int); L = L[np.unique(c[:, 0] * 10000 + c[:, 1], return_index=True)[1]]      # one for every few blocks is enough on the map: every kerb is full of them
    L = L[np.argsort(L[:, 0], kind='stable')]; np.round(L * 4).astype(np.int16).tofile(os.path.join(JO, 'scooters.bin')); print(len(L), 'scooters')
if __name__ == '__main__': finds(); places(); scooters() if '--world' in sys.argv else None
