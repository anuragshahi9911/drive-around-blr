"""The lines of Namma Metro and the railways round Bangalore: which tracks of the open map belong to which line, the stations with their names, and how high the railway lies. Used by x_places3d.py (viaducts, stations),
x_rail.py (the railway and all trains) and x_tidy.py (what may not stand on a track).
Tracks and most stations: Overture. The stations of the lines still being built that the map does not have are set by hand (GUESS) and laid onto the line."""
import functools, pickle, re, numpy as np, shapely, pyarrow.parquet as pq
from shapely.geometry import LineString, Point, box
from shapely.ops import substring
from shapely import STRtree
from common import *
BOX = box(I0 * T, J0 * T, (I1 + 1) * T, (J1 + 1) * T)
OPEN = {'purple': True, 'green': True, 'yellow': True, 'pink': False, 'blue': False}
# line, name, Kannada, lat, lon, 1 above the street or 0 below it, 1 = place only known roughly
STATIONS = [('green', *s.split('|')) for s in '''Madavara|ಮಾದಾವರ|13.05742|77.47281|1
Chikkabidarakallu|ಚಿಕ್ಕಬಿದರಕಲ್ಲು|13.05236|77.48792|1
Manjunathanagara|ಮಂಜುನಾಥನಗರ|13.05009|77.49445|1
Nagasandra|ನಾಗಸಂದ್ರ|13.04795|77.50014|1
Dasarahalli|ದಾಸರಹಳ್ಳಿ|13.04326|77.51255|1
Jalahalli|ಜಾಲಹಳ್ಳಿ|13.03941|77.51974|1
Peenya Industry|ಪೀಣ್ಯ ಕೈಗಾರಿಕಾ ಪ್ರದೇಶ|13.03632|77.52549|1
Peenya|ಪೀಣ್ಯ|13.03302|77.5332|1
Goraguntepalya|ಗೊರಗುಂಟೆಪಾಳ್ಯ|13.02838|77.54085|1
Yeshwanthpur|ಯಶವಂತಪುರ|13.02327|77.54988|1
Sandal Soap Factory|ಸ್ಯಾಂಡಲ್ ಸೋಪ್ ಫ್ಯಾಕ್ಟರಿ|13.01465|77.55398|1
Mahalakshmi|ಮಹಾಲಕ್ಷ್ಮಿ|13.00805|77.54881|1
Rajajinagar|ರಾಜಾಜಿನಗರ|13.00052|77.54966|1
Mahakavi Kuvempu Road|ಮಹಾಕವಿ ಕುವೆಂಪು ರಸ್ತೆ|12.99853|77.5569|1
Srirampura|ಶ್ರೀರಾಂಪುರ|12.99653|77.5632|1
Mantri Square Sampige Road|ಮಂತ್ರಿ ಸ್ಕ್ವೇರ್ ಸಂಪಿಗೆ ರಸ್ತೆ|12.99046|77.57073|1
Majestic|ನಾಡಪ್ರಭು ಕೆಂಪೇಗೌಡ ನಿಲ್ದಾಣ, ಮೆಜೆಸ್ಟಿಕ್|12.97571|77.57288|0
Chickpete|ಚಿಕ್ಕಪೇಟೆ|12.9669|77.57456|0
Krishna Rajendra Market|ಕೃಷ್ಣ ರಾಜೇಂದ್ರ ಮಾರುಕಟ್ಟೆ|12.96088|77.57466|0
National College|ನ್ಯಾಷನಲ್ ಕಾಲೇಜು|12.95053|77.57369|1
Lalbagh|ಲಾಲ್‌ಬಾಗ್|12.94653|77.58002|1
South End Circle|ಸೌತ್ ಎಂಡ್ ವೃತ್ತ|12.93826|77.58006|1
Jayanagar|ಜಯನಗರ|12.92951|77.58014|1
Rashtreeya Vidyalaya Road|ರಾಷ್ಟ್ರೀಯ ವಿದ್ಯಾಲಯ ರಸ್ತೆ|12.92158|77.5802|1
Banashankari|ಬನಶಂಕರಿ|12.91522|77.5736|1
Jaya Prakash Nagar|ಜಯಪ್ರಕಾಶ ನಗರ|12.90747|77.57313|1
Yelachenahalli|ಯಲಚೇನಹಳ್ಳಿ|12.89605|77.57012|1
Konanakunte Cross|ಕೋಣನಕುಂಟೆ ಕ್ರಾಸ್|12.88897|77.56267|1
Doddakallasandra|ದೊಡ್ಡಕಲ್ಲಸಂದ್ರ|12.88464|77.55275|1
Vajarahalli|ವಾಜರಹಳ್ಳಿ|12.87744|77.54474|1
Thalaghattapura|ತಲಘಟ್ಟಪುರ|12.87141|77.5384|1
Silk Institute|ರೇಷ್ಮೆ ಸಂಸ್ಥೆ|12.86173|77.52995|1'''.split('\n')] + [('purple', *s.split('|')) for s in '''Challaghatta|ಚಲ್ಲಘಟ್ಟ|12.89735|77.46129|1
Kengeri|ಕೆಂಗೇರಿ|12.90791|77.47658|1
Kengeri Bus Terminal|ಕೆಂಗೇರಿ ಬಸ್ ಟರ್ಮಿನಲ್|12.91479|77.48777|1
Pattanagere|ಪಟ್ಟಣಗೆರೆ|12.9243|77.49828|1
Jnanabharathi|ಜ್ಞಾನಭಾರತಿ|12.93542|77.51218|1
Rajarajeshwari Nagar|ರಾಜರಾಜೇಶ್ವರಿ ನಗರ|12.9366|77.51968|1
Pantharapalya Nayandahalli|ಪಂತರಪಾಳ್ಯ ನಾಯಂಡಹಳ್ಳಿ|12.94167|77.52512|1
Mysuru Road|ಮೈಸೂರು ರಸ್ತೆ|12.94672|77.53016|1
Deepanjali Nagar|ದೀಪಾಂಜಲಿ ನಗರ|12.95206|77.53701|1
Attiguppe|ಅತ್ತಿಗುಪ್ಪೆ|12.96189|77.53358|1
Vijayanagar|ವಿಜಯನಗರ|12.97096|77.5374|1
Hosahalli|ಹೊಸಹಳ್ಳಿ|12.97429|77.54562|1
Magadi Road|ಮಾಗಡಿ ರಸ್ತೆ|12.97563|77.55535|1
City Railway Station|ನಗರ ರೈಲು ನಿಲ್ದಾಣ|12.97588|77.56538|0
Sir M. Visvesvaraya Central College|ಸರ್ ಎಂ. ವಿಶ್ವೇಶ್ವರಯ್ಯ ಸೆಂಟ್ರಲ್ ಕಾಲೇಜು|12.97452|77.58422|0
Dr. B.R. Ambedkar Vidhana Soudha|ಡಾ. ಬಿ.ಆರ್. ಅಂಬೇಡ್ಕರ್ ವಿಧಾನ ಸೌಧ|12.97874|77.59164|0
Cubbon Park|ಕಬ್ಬನ್ ಪಾರ್ಕ್|12.98096|77.59758|0
Mahatma Gandhi Road|ಮಹಾತ್ಮ ಗಾಂಧಿ ರಸ್ತೆ|12.97553|77.60679|1
Trinity|ಟ್ರಿನಿಟಿ|12.97302|77.61702|1
Halasuru|ಹಲಸೂರು|12.9765|77.62669|1
Indiranagar|ಇಂದಿರಾನಗರ|12.97833|77.63866|1
Swami Vivekananda Road|ಸ್ವಾಮಿ ವಿವೇಕಾನಂದ ರಸ್ತೆ|12.98593|77.6449|1
Baiyappanahalli|ಬೈಯಪ್ಪನಹಳ್ಳಿ|12.99076|77.65236|1
Benniganahalli|ಬೆನ್ನಿಗಾನಹಳ್ಳಿ|12.99652|77.66846|1
Krishnarajapura|ಕೃಷ್ಣರಾಜಪುರ|12.9999|77.67767|1
Singayyanapalya|ಸಿಂಗಯ್ಯನಪಾಳ್ಯ|12.99654|77.69272|1
Garudacharpalya|ಗರುಡಾಚಾರ್‌ಪಾಳ್ಯ|12.99345|77.70368|1
Hoodi|ಹೂಡಿ|12.9888|77.71133|1
Seetharampalya|ಸೀತಾರಾಮಪಾಳ್ಯ|12.98086|77.70879|1
Kundalahalli|ಕುಂದಲಹಳ್ಳಿ|12.97759|77.71556|1
Nallurahalli|ನಲ್ಲೂರಹಳ್ಳಿ|12.97664|77.72488|1
Sri Sathya Sai Hospital|ಶ್ರೀ ಸತ್ಯ ಸಾಯಿ ಆಸ್ಪತ್ರೆ|12.98119|77.72754|1
Pattandur Agrahara|ಪಟ್ಟಂದೂರು ಅಗ್ರಹಾರ|12.98764|77.73777|1
Kadugodi Tree Park|ಕಾಡುಗೋಡಿ ಟ್ರೀ ಪಾರ್ಕ್|12.98565|77.74701|1
Hopefarm Channasandra|ಹೋಪ್‌ಫಾರ್ಮ್ ಚನ್ನಸಂದ್ರ|12.9873|77.75388|1
Whitefield (Kadugodi)|ವೈಟ್‌ಫೀಲ್ಡ್ (ಕಾಡುಗೋಡಿ)|12.99574|77.75795|1'''.split('\n')] + [('yellow', *s.split('|')) for s in '''Rashtreeya Vidyalaya Road|ರಾಷ್ಟ್ರೀಯ ವಿದ್ಯಾಲಯ ರಸ್ತೆ|12.9215|77.5803|1
Ragigudda|ರಾಗಿಗುಡ್ಡ|12.91708|77.5883|1
Jayadeva Hospital|ಜಯದೇವ ಆಸ್ಪತ್ರೆ|12.91673|77.59997|1
BTM Layout|ಬಿಟಿಎಂ ಬಡಾವಣೆ|12.91659|77.60812|1
Central Silk Board|ಸೆಂಟ್ರಲ್ ಸಿಲ್ಕ್ ಬೋರ್ಡ್|12.91658|77.62057|1
Bommanahalli|ಬೊಮ್ಮನಹಳ್ಳಿ|12.91062|77.62648|1
Hongasandra|ಹೊಂಗಸಂದ್ರ|12.9017|77.63199|1
Kudlu Gate|ಕೂಡ್ಲು ಗೇಟ್|12.88993|77.63922|1
Singasandra|ಸಿಂಗಸಂದ್ರ|12.88082|77.64485|1
Hosa Road|ಹೊಸ ರೋಡ್|12.87075|77.65245|1
Beratena Agrahara|ಬೆರಟೇನ ಅಗ್ರಹಾರ|12.86388|77.6579|1
Electronic City|ಎಲೆಕ್ಟ್ರಾನಿಕ್ ಸಿಟಿ|12.85651|77.66352|1
Konappana Agrahara|ಕೋನಪ್ಪನ ಅಗ್ರಹಾರ|12.84644|77.67119|1
Huskur Road|ಹುಸ್ಕೂರು ರಸ್ತೆ|12.83916|77.67737|1
Hebbagodi|ಹೆಬ್ಬಗೋಡಿ|12.82903|77.68137|1
Bommasandra|ಬೊಮ್ಮಸಂದ್ರ|12.81939|77.68835|1'''.split('\n')] + [('pink', *s.split('|')) for s in '''Kalena Agrahara|ಕಾಳೇನ ಅಗ್ರಹಾರ|12.87158|77.59373|1
Hulimavu|ಹುಳಿಮಾವು|12.88083|77.59586|1
IIM Bangalore|ಐಐಎಂ ಬೆಂಗಳೂರು|12.89572|77.59959|1
JP Nagar 4th Phase|ಜೆ.ಪಿ. ನಗರ 4ನೇ ಹಂತ|12.90977|77.60014|1
Jayadeva Hospital|ಜಯದೇವ ಆಸ್ಪತ್ರೆ|12.9168|77.60004|1
Tavarekere|ತಾವರೆಕೆರೆ|12.9295|77.60054|1
Dairy Circle|ಡೇರಿ ವೃತ್ತ|12.9385|77.6010|0|1
Lakkasandra|ಲಕ್ಕಸಂದ್ರ|12.9470|77.6040|0|1
Langford Town|ಲ್ಯಾಂಗ್‌ಫೋರ್ಡ್ ಟೌನ್|12.9575|77.6060|0|1
Rashtriya Military School|ರಾಷ್ಟ್ರೀಯ ಮಿಲಿಟರಿ ಶಾಲೆ|12.9665|77.6062|0|1
Mahatma Gandhi Road|ಮಹಾತ್ಮ ಗಾಂಧಿ ರಸ್ತೆ|12.9750|77.6068|0|1
Shivajinagar|ಶಿವಾಜಿನಗರ|12.9860|77.6040|0|1
Cantonment|ದಂಡು ರೈಲು ನಿಲ್ದಾಣ|12.9935|77.6010|0|1
Pottery Town|ಪಾಟರಿ ಟೌನ್|13.0005|77.6035|0|1
Tannery Road|ಟ್ಯಾನರಿ ರಸ್ತೆ|13.0110|77.6120|0|1
Venkateshpura|ವೆಂಕಟೇಶಪುರ|13.0210|77.6180|0|1
Kadugondanahalli|ಕಾಡುಗೊಂಡನಹಳ್ಳಿ|13.0310|77.6220|0|1
Nagawara|ನಾಗವಾರ|13.0415|77.6255|0|1'''.split('\n')] + [('blue', *s.split('|')) for s in '''HSR Layout|ಹೆಚ್.ಎಸ್.ಆರ್. ಬಡಾವಣೆ|12.91646|77.63327|1
Agara|ಅಗರ|12.92054|77.64403|1
Ibblur|ಇಬ್ಬಲೂರು|12.92077|77.66293|1
Bellandur|ಬೆಳ್ಳಂದೂರು|12.92783|77.68044|1
Kadubeesanahalli|ಕಾಡುಬೀಸನಹಳ್ಳಿ|12.93242|77.68779|1
Kodibeesanahalli|ಕೋಡಿಬೀಸನಹಳ್ಳಿ|12.9400|77.6950|1|1
Marathahalli|ಮಾರತಹಳ್ಳಿ|12.9555|77.6985|1|1
ISRO|ಇಸ್ರೋ|12.9640|77.7005|1|1
Doddanekundi|ದೊಡ್ಡನೆಕ್ಕುಂದಿ|12.9720|77.6985|1|1
DRDO Sports Complex|ಡಿಆರ್‌ಡಿಒ ಕ್ರೀಡಾ ಸಂಕೀರ್ಣ|12.9810|77.6935|1|1
Saraswathi Nagara|ಸರಸ್ವತಿ ನಗರ|12.9890|77.6860|1|1
Krishnarajapura|ಕೃಷ್ಣರಾಜಪುರ|12.9975|77.6780|1|1
Kasturi Nagar|ಕಸ್ತೂರಿ ನಗರ|13.0060|77.6605|1|1
Horamavu|ಹೊರಮಾವು|13.0165|77.6540|1|1
HRBR Layout|ಹೆಚ್.ಆರ್.ಬಿ.ಆರ್. ಬಡಾವಣೆ|13.0225|77.6420|1|1
Kalyan Nagar|ಕಲ್ಯಾಣ ನಗರ|13.0270|77.6345|1|1
HBR Layout|ಹೆಚ್.ಬಿ.ಆರ್. ಬಡಾವಣೆ|13.0360|77.6265|1|1
Nagawara|ನಾಗವಾರ|13.0425|77.6200|1|1
Veerannapalya|ವೀರಣ್ಣಪಾಳ್ಯ|13.0415|77.6110|1|1
Kempapura|ಕೆಂಪಾಪುರ|13.0410|77.6015|1|1
Hebbal|ಹೆಬ್ಬಾಳ|13.0450|77.5935|1|1
Kodigehalli|ಕೊಡಿಗೇಹಳ್ಳಿ|13.0600|77.5930|1|1
Jakkur Cross|ಜಕ್ಕೂರು ಕ್ರಾಸ್|13.0790|77.5945|1|1
Yelahanka|ಯಲಹಂಕ|13.0945|77.5975|1|1
Bagalur Cross|ಬಾಗಲೂರು ಕ್ರಾಸ್|13.1290|77.6145|1|1'''.split('\n')]
plain = lambda t: ' '.join(re.sub(r'[.,()]', ' ', t).replace('4', '೪').split())      # the Kannada font has letters only
STATIONS = [dict(line=s[0], name=s[1], kn=plain(s[2]), la=float(s[3]), lo=float(s[4]), up=s[5] == '1', guess=len(s) > 6) for s in STATIONS]
# railway stations: name on the board in English, Kannada, Hindi; lat, lon; big = platforms with long roofs, many tracks
RAILWAY = [dict(zip(('name', 'kn', 'hi', 'la', 'lo', 'big'), (*s.split('|')[:3], *map(float, s.split('|')[3:5]), int(s.split('|')[5])))) for s in '''KSR BENGALURU|ಕ್ರಾಂತಿವೀರ ಸಂಗೊಳ್ಳಿ ರಾಯಣ್ಣ ಬೆಂಗಳೂರು|क्रांतिवीर संगोल्लि रायण्णा बेंगलुरु|12.97817|77.56956|2
BENGALURU CANTONMENT|ಬೆಂಗಳೂರು ದಂಡು|बेंगलुरु छावनी|12.99369|77.598|2
SIR M. VISVESVARAYA TERMINAL|ಸರ್ ಎಂ. ವಿಶ್ವೇಶ್ವರಯ್ಯ ಟರ್ಮಿನಲ್|सर एम. विश्वेश्वरय्या टर्मिनल|12.99966|77.64115|2
YESVANTPUR JN.|ಯಶವಂತಪುರ ಜಂ.|यशवंतपुर जं.|13.02377|77.55077|2
KRISHNARAJAPURAM|ಕೃಷ್ಣರಾಜಪುರಂ|कृष्णराजपुरम|13.00055|77.67546|1
BENGALURU EAST|ಬೆಂಗಳೂರು ಪೂರ್ವ|बेंगलुरु पूर्व|13.00115|77.61835|0
BAIYYAPPANAHALLI|ಬೈಯಪ್ಪನಹಳ್ಳಿ|बैय्यप्पनहल्ली|12.99121|77.65171|1
WHITEFIELD|ವೈಟ್‌ಫೀಲ್ಡ್|व्हाइटफील्ड|12.9964|77.76142|1
HOODI HALT|ಹೂಡಿ ಹಾಲ್ಟ್|हूडी हॉल्ट|12.99592|77.71928|0
MALLESWARAM|ಮಲ್ಲೇಶ್ವರಂ|मल्लेश्वरम|13.00063|77.56348|0
YELAHANKA JN.|ಯಲಹಂಕ ಜಂ.|यलहंका जं.|13.10501|77.59189|1
KENGERI|ಕೆಂಗೇರಿ|केंगेरी|12.91766|77.48376|1
JNANA BHARATHI|ಜ್ಞಾನಭಾರತಿ|ज्ञान भारती|12.93507|77.51097|0
NAYANDAHALLI|ನಾಯಂಡಹಳ್ಳಿ|नायंडहल्ली|12.94133|77.52121|0
KRISHNADEVARAYA|ಕೃಷ್ಣದೇವರಾಯ|कृष्णदेवराय|12.95759|77.53871|0
BANASWADI|ಬಾಣಸವಾಡಿ|बाणसवाडी|13.00584|77.62813|1
CHANNASANDRA|ಚನ್ನಸಂದ್ರ|चन्नसंद्रा|13.01186|77.66281|0
HEBBAL|ಹೆಬ್ಬಾಳ|हेब्बाल|13.04255|77.58625|0
LOTTEGOLLAHALLI|ಲೊಟ್ಟೆಗೊಲ್ಲಹಳ್ಳಿ|लोट्टेगोल्लहल्ली|13.04347|77.56308|0
KODIGEHALLI|ಕೊಡಿಗೇಹಳ್ಳಿ|कोडिगेहल्ली|13.06306|77.57584|0
BELLANDUR ROAD|ಬೆಳ್ಳಂದೂರು ರಸ್ತೆ|बेल्लंदूर रोड|12.93856|77.70714|0
CARMELARAM|ಕಾರ್ಮೆಲರಾಂ|कार्मेलराम|12.90738|77.70583|0
HUSKUR|ಹುಸ್ಕೂರು|हुस्कूर|12.85988|77.71046|0
HEELALIGE|ಹೀಲಲಿಗೆ|हीललिगे|12.81329|77.71107|1
CHIKBANAVAR JN.|ಚಿಕ್ಕಬಾಣಾವರ ಜಂ.|चिक्कबाणावर जं.|13.07468|77.50564|1
SOLDEVANAHALLI|ಸೋಲದೇವನಹಳ್ಳಿ|सोलदेवनहल्ली|13.09135|77.48983|0'''.split('\n')]
for s_ in RAILWAY: s_['kn'] = plain(s_['kn'])
flat = lambda w: shapely.transform(shapely.from_wkb(w), lambda c: np.stack(project(c[:, 0], c[:, 1]), 1))
@functools.cache
def segs():
    out = []
    for x in pq.read_table(os.path.join(RAWA, 'blr', 'rail_wide.pq')).to_pylist():
        n = ((x['names'] or {}).get('primary') or '') if x['names'] else ''
        if x['subtype'] == 'rail': out.append((x['class'], n, flat(x['geometry']), [(r['value'], *(r['between'] or (0., 1.))) for r in x['level_rules'] or []]))
    return out
def level(rules, t):
    """The level the map gives at a share t of the way, None = says nothing (on the ground, or a ramp)."""
    return next((v for v, a, b in rules if a <= t <= b), None)
def whose(n, c):
    if c not in ('subway', 'unknown'): return ''
    if 'Yellow' in n: return 'yellow'
    if 'Pink' in n: return 'pink'
    if 'Phase 2A' in n or 'Phase 2B' in n: return 'blue'
    return 'metro' if c == 'subway' and re.search(r'ಮೆಟ್ರ|Reach', n) and 'Test' not in n else ''
def metro():
    """Every line of the metro that touches this area: dict(line, open, g: one track all along, other: the other tracks, levels per 5 m)."""
    out = []; S = {}
    for c, n, g, r in segs():
        if (k := whose(n, c)): S.setdefault(k, []).append((g, r))
    def of(g):      # the two old lines carry one name in the map: told apart by their stations
        P = [Point(*map(float, project(s['lo'], s['la']))) for s in STATIONS if s['line'] in ('purple', 'green')]; N = [s['line'] for s in STATIONS if s['line'] in ('purple', 'green')]; h = [N[i] for i, p in enumerate(P) if g.distance(p) < 60]
        return max(set(h), key=h.count) if h else 'purple' if Point(g.centroid).distance(Point(*map(float, project(77.60, 12.94)))) > 0 and any(g.distance(q) < 30 for q in [p for p, n in zip(P, N) if n == 'purple']) else 'green'
    for g, r in S.pop('metro', []): S.setdefault(of(g), []).append((g, r))
    for line in ('purple', 'green', 'yellow', 'pink', 'blue'):
        L = sorted(S.get(line, []), key=lambda q: -q[0].length); chosen = []
        for g, r in L:      # each stretch once: what runs beside something longer is its other track
            if g.length < 700: continue
            t = [g.interpolate(q, normalized=True) for q in np.linspace(.03, .97, 25)]; free = np.mean([min([c[0].distance(p) for c in chosen] or [99.]) > 16 for p in t])
            if free > .5: chosen.append((g, r))
        used = [c[0] for c in chosen]; oth = [g for g, _ in L if not any(g is u for u in used)]; pts = lambda g, r: [(*g.interpolate(s).coords[0], level(r, s / g.length)) for s in np.r_[np.arange(0, g.length, 5.), g.length]]
        ways = [pts(g, r) for g, r in chosen]
        while len(ways) > 1:      # end to end
            best = None
            for i in range(len(ways)):
                for j in range(i):
                    for a in (0, 1):
                        for b in (0, 1): d = np.hypot(*(np.array(ways[i][-a][:2]) - ways[j][-b][:2])); best = min(best or (1e9,), (d, i, j, a, b))
            d, i, j, a, b = best
            if d > 420: break
            p, q = ways[i], ways[j]; p = p if a else p[::-1]; q = q[::-1] if b else q; near = lambda w, e: min(range(len(w)), key=lambda k: np.hypot(w[k][0] - e[0], w[k][1] - e[1])); 
            ways = [w for k, w in enumerate(ways) if k not in (i, j)] + [p + q]
        for w in ways:
            A = np.array([v[:2] for v in w]); keep = np.r_[True, np.hypot(*np.diff(A, axis=0).T) > .5]; A = A[keep]; lv = [v[2] for v, k in zip(w, keep) if k]; g = LineString(A)
            if g.length > 700 and g.intersects(BOX): out.append(dict(line=line, open=OPEN[line], g=g, s=np.r_[0, np.cumsum(np.hypot(*np.diff(A, axis=0).T))], level=lv, other=oth))
    return out
def depot():
    """Tracks of the metro that have no name and lie on the ground: its yards."""
    M = [m['g'] for m in metro()]; return [g for c, n, g, r in segs() if c == 'subway' and not n and not r and g.length > 60 and g.intersects(BOX) and np.mean([min([m.distance(g.interpolate(t, normalized=True)) for m in M] or [99]) for t in (.2, .5, .8)]) > 12]
def tracks():
    """The railway: [(line, stretches of it on a bridge [(from, to)], name)], clipped to the area and a little more."""
    B = BOX.buffer(300); out = []
    for c, n, g, r in segs():
        if c != 'standard_gauge' or not g.intersects(B): continue
        for v, a, b in r:
            if v < 0 and (b - a) * g.length > 400: print('railway tunnel left out', round((b - a) * g.length))
        q = g.intersection(B)
        for h in getattr(q, 'geoms', [q]):
            if h.geom_type != 'LineString' or h.length < 25: continue
            o = g.project(Point(h.coords[0])); up = [(max(0, a * g.length - o), min(h.length, b * g.length - o)) for v, a, b in r if v > 0 and b * g.length > o and a * g.length < o + h.length]; out.append((h, up, n))
    return out
_made = {}
def profile(E, H):
    """How high the railway lies, for all who have to pass over or under it: (tracks with their heights every 8 m, level crossings, how to read the surface, the surface). E: the streets, H: the land."""
    if 'p' in _made: return _made['p']
    import collections; from scipy.ndimage import gaussian_filter, map_coordinates; from s1_read import H_at
    G = lambda p: H_at(H, np.asarray(p, float)[:, 0], np.asarray(p, float)[:, 1]); STEP = 8.; FL = [e for e in E if e['wheels'] and not e['tunnel'] and e['c'] not in (9, 10, 11, 12) and not e['bridge']]; FT = STRtree([LineString(e['p']) for e in FL])
    TR = [dict(g=g, up=u, name=n, m=False) for g, u, n in tracks()] + [dict(g=g, up=[], name='', m=True) for g in depot()]
    for t in TR: n = max(1, round(t['g'].length / STEP)); t['s'] = np.linspace(0, t['g'].length, n + 1); t['p'] = shapely.get_coordinates(shapely.line_interpolate_point(t['g'], t['s'])); t['gr'] = G(t['p']); t['br'] = np.any([(t['s'] >= a - 5) & (t['s'] <= b + 5) for a, b in t['up']] or [np.zeros(n + 1, bool)], axis=0)
    def heights():
        """One smooth surface for all tracks, so that neighbours lie level."""
        x0, z0, x1, z1 = BOX.buffer(330).bounds; w, h = int((x1 - x0) / 8) + 1, int((z1 - z0) / 8) + 1; X, Z = np.meshgrid(x0 + np.arange(w) * 8, z0 + np.arange(h) * 8); base = gaussian_filter(H_at(H, X.ravel(), Z.ravel()).reshape(h, w), 5.) + .8; f = lambda F, p: map_coordinates(F, [(p[:, 1] - z0) / 8, (p[:, 0] - x0) / 8], order=1, mode='nearest')
        ups, downs, cross = np.zeros((h, w)), np.zeros((h, w)), []
        def put(F, p, v):
            if len(p): np.maximum.at(F, (np.clip(np.round((p[:, 1] - z0) / 8).astype(int), 0, h - 1), np.clip(np.round((p[:, 0] - x0) / 8).astype(int), 0, w - 1)), v)
        def spread(F, slope):
            for _ in range(int(F.max() / slope / 8) + 1):
                K = F.copy(); K[1:] = np.maximum(K[1:], F[:-1] - slope * 8); K[:-1] = np.maximum(K[:-1], F[1:] - slope * 8); K[:, 1:] = np.maximum(K[:, 1:], F[:, :-1] - slope * 8); K[:, :-1] = np.maximum(K[:, :-1], F[:, 1:] - slope * 8)
                for a, b, c, d in ((slice(1, None), slice(None, -1), slice(1, None), slice(None, -1)), (slice(1, None), slice(None, -1), slice(None, -1), slice(1, None)), (slice(None, -1), slice(1, None), slice(1, None), slice(None, -1)), (slice(None, -1), slice(1, None), slice(None, -1), slice(1, None))): K[a, c] = np.maximum(K[a, c], F[b, d] - slope * 11.3)
                if (K == F).all(): break
                F = K
            return F
        n = collections.Counter()
        for t in TR:
            put(ups, t['p'], t['gr'] + .75 - f(base, t['p'])); g = t['g']
            for j in FT.query(g):
                x = g.intersection(FT.geometries[j]); e = FL[j]
                for q in getattr(x, 'geoms', [x]):
                    if q.is_empty or q.geom_type != 'Point' or t['m']: continue
                    s = g.project(q); p = np.array([[q.x, q.y]]); lie = f(base, p)[0]; road = G(p)[0]
                    if any(a - 12 <= s <= b + 12 for a, b in t['up']):
                        n['rail bridge over a street'] += 1; put(ups, np.array([[q.x, q.y]]), road + 6.3 - lie); t['br'] |= np.abs(t['s'] - s) < max(e['wl'], e['wr']) + 6
                        m = np.abs(t['s'] - s) < 14; put(ups, t['p'][m], road + 6.3 - f(base, t['p'][m]))
                    else:
                        k = LineString(e['p']); u = k.project(q); a, b = k.interpolate(max(0, u - 2)), k.interpolate(min(k.length, u + 2)); d = np.array([b.x - a.x, b.y - a.y]); d /= max(np.hypot(*d), .1); cross.append((q.x, q.y, *d, max(e['wl'], e['wr']), e['c'])); put(downs, p, lie - road - .16)
        U = gaussian_filter(spread(ups, .016), 2.5); D = gaussian_filter(spread(downs, .012), 2.5); D[U > 1.5] = 0; F = base + U - D; keep = []
        for c in cross:
            if f(U, np.array([c[:2]]))[0] < 1.2: keep.append(c)
            else: n['street under a raised track that the map calls no bridge'] += 1
        K = np.array([c[:2] for c in keep]).reshape(-1, 2)
        for t in TR: least = .62 if not len(K) else np.minimum(.62, .16 + .03 * np.min(np.hypot(*(t['p'][:, None] - K[None]).transpose(2, 0, 1)), axis=1)); t['y'] = np.maximum(f(F, t['p']), t['gr'] + least); t['y'] = np.maximum(np.convolve(np.pad(t['y'], 2, mode='edge'), np.ones(5) / 5, 'valid'), t['gr'] + least)
        n['level crossings (tracks)'] = len(keep); print(dict(n)); return keep, f, F
    _made['p'] = (TR, *(heights() if TR else ([], None, None))); return _made['p']
@functools.cache
def bed():
    """Tree over all tracks on the ground (railway and yards of the metro); .geometries are the tracks."""
    return STRtree([t[0] for t in tracks()] + depot())
@functools.cache
def built():
    """Platforms and station houses, as x_rail.py has set them; none before it has run."""
    f = os.path.join(OUTA, 'rail', 'rail.json'); out = []
    if os.path.exists(f):
        for c in json.load(open(f))['cells']:
            for p in c.get('plat', []): a = np.array(p['axis']); out += [LineString([u[:2], v[:2]]).buffer(max(u[3], v[3]) / 2 + .3) for u, v in zip(a[:-1], a[1:])]
            for h in c.get('house', []): out.append(Point(h['x'], h['z']).buffer(h['w'] / 2 + 1))
    return STRtree(out)
def on(p, d):
    """Which of the points lie within d metres of the middle of a track, or on a platform."""
    m = np.zeros(len(p), bool)
    if not len(p): return m
    q = shapely.points(np.asarray(p, float))
    if len(bed().geometries): m[bed().query(q, 'dwithin', d)[0]] = True
    if len(built().geometries): m[built().query(q, 'intersects')[0]] = True
    return m
if __name__ == '__main__':
    for m in metro(): print(m['line'], 'open' if m['open'] else 'being built', round(m['g'].length), 'm; levels', {v: m['level'].count(v) * 5 for v in set(m['level'])}, 'other tracks', len(m['other']))
    t = tracks(); print('railway', len(t), 'tracks', round(sum(g.length for g, *_ in t) / 1000, 1), 'km, on bridges', round(sum(b - a for _, u, _ in t for a, b in u)), 'm; yards of the metro', len(depot()))
