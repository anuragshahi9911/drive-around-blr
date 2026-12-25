/** Where Bengaluru is stuck, and when. Longitude, latitude, metres, how bad in the morning and in the evening (0..1). The places are the junctions everybody here swears at; their positions were checked against the bus stops and the big roads of OpenStreetMap. No three.js in here. */
import { AREA, xz } from '../../core/area';
export const PLACES: [lon: number, lat: number, r: number, am: number, pm: number][] = [
  [77.6228, 12.9172, 420, 1, 1], // Silk Board
  [77.6102, 12.9166, 300, 0.7, 0.8], // BTM Layout ORR
  [77.7010, 12.9562, 420, 1, 1], // Marathahalli bridge
  [77.7150, 12.9560, 300, 0.95, 1], // Kundalahalli gate
  [77.6691, 12.9967, 380, 1, 1], // Tin Factory
  [77.6780, 13.0010, 380, 1, 1], // KR Puram bridge
  [77.6882, 12.9901, 350, 0.9, 1], // Mahadevapura ORR
  [77.5900, 13.0420, 420, 1, 0.95], // Hebbal flyover
  [77.6242, 13.0400, 260, 0.75, 0.8], // Nagawara
  [77.6377, 13.0263, 260, 0.75, 0.8], // Kalyan Nagar ORR
  [77.6659, 12.9211, 330, 0.95, 1], // Iblur
  [77.6736, 12.9246, 420, 0.9, 1], // Bellandur ORR
  [77.6812, 12.9281, 380, 0.95, 1], // Ecospace
  [77.6950, 12.9393, 380, 0.9, 1], // Kadubeesanahalli
  [77.5770, 12.9640, 320, 0.9, 0.9], // KR Market
  [77.5709, 12.9775, 330, 0.8, 0.9], // Majestic
  [77.6060, 12.9756, 280, 0.65, 0.95], // MG Road
  [77.6070, 12.9719, 220, 0.5, 1], // Brigade Road
  [77.5967, 12.9642, 260, 0.75, 0.8], // Richmond Circle
  [77.5918, 12.9547, 260, 0.75, 0.8], // Shanthinagar
  [77.5890, 12.9680, 260, 0.75, 0.8], // Hudson Circle
  [77.5850, 12.9639, 260, 0.75, 0.8], // Town Hall
  [77.6269, 12.9371, 280, 0.75, 1], // Sony World
  [77.6214, 12.9288, 260, 0.75, 0.8], // Koramangala Water Tank
  [77.6107, 12.9341, 260, 0.75, 0.8], // Forum Koramangala
  [77.6017, 12.9376, 260, 0.75, 0.8], // Dairy Circle
  [77.5835, 12.9287, 260, 0.75, 0.8], // Jayanagar 4th Block
  [77.5736, 12.9155, 260, 0.75, 0.8], // Banashankari
  [77.5995, 12.9167, 260, 0.75, 0.8], // Jayadeva
  [77.5258, 12.9425, 300, 0.9, 0.95], // Nayandahalli
  [77.5586, 13.0182, 300, 0.9, 0.9], // Yeshwanthpur
  [77.5408, 13.0286, 330, 1, 1], // Goraguntepalya
  [77.5840, 13.0140, 280, 0.95, 0.85], // Mekhri Circle
  [77.5842, 12.9992, 260, 0.75, 0.8], // Palace Guttahalli
  [77.6408, 12.9784, 300, 0.6, 1], // Indiranagar 100 Feet
  [77.6387, 12.9610, 260, 0.75, 0.8], // Domlur
  [77.6170, 12.9730, 260, 0.75, 0.8], // Trinity
  [77.6270, 12.9770, 260, 0.75, 0.8], // Ulsoor
  [77.7500, 12.9845, 300, 0.9, 1], // Hope Farm
  [77.7370, 12.9875, 300, 0.95, 1], // ITPL
  [77.7445, 12.9557, 260, 0.75, 0.8], // Varthur Kodi
  [77.7474, 12.9398, 260, 0.75, 0.8], // Varthur
  [77.7104, 12.9782, 260, 0.75, 0.8], // Graphite India
  [77.6703, 12.8482, 330, 0.9, 0.95], // Electronic City toll
  [77.6278, 12.9087, 330, 0.95, 0.95], // Bommanahalli
  [77.6400, 12.8890, 260, 0.75, 0.8], // Kudlu Gate
  [77.6527, 12.8706, 260, 0.75, 0.8], // Hosa Road
  [77.6776, 12.9140, 260, 0.75, 0.8], // Sarjapur Road Wipro
  [77.7526, 12.8831, 260, 0.75, 0.8], // Dommasandra
  [77.5975, 12.8892, 260, 0.75, 0.8], // Bannerghatta Arekere
  [77.5959, 12.8806, 260, 0.75, 0.8], // Hulimavu
  [77.5887, 12.8549, 260, 0.75, 0.8], // Gottigere
  [77.4811, 12.9135, 260, 0.75, 0.8], // Kengeri
  [77.4986, 12.9245, 260, 0.75, 0.8], // RV College
  [77.5500, 12.9879, 260, 0.75, 0.8], // Rajajinagar
  [77.5503, 12.9977, 260, 0.75, 0.8], // Navrang
  [77.5713, 13.0000, 260, 0.75, 0.8], // Malleshwaram Sampige
  [77.6018, 12.9795, 260, 0.75, 0.8], // Shivajinagar
  [77.5980, 12.9929, 260, 0.75, 0.8], // Cantonment
  [77.5373, 12.9709, 260, 0.75, 0.8], // Vijayanagar
  [77.5550, 12.9757, 260, 0.75, 0.8], // Magadi Road toll
  [77.5182, 13.0357, 260, 0.75, 0.8], // Peenya
  [77.5181, 13.0401, 260, 0.75, 0.8], // Jalahalli Cross
  [77.5973, 13.0992, 260, 0.75, 0.8], // Yelahanka
  [77.6007, 13.1041, 260, 0.75, 0.8], // Kogilu Cross
  [77.6333, 13.0287, 260, 0.75, 0.8], // Hennur Cross
  [77.6498, 13.0152, 260, 0.75, 0.8], // Banaswadi
  [77.6705, 13.0116, 260, 0.75, 0.8], // Ramamurthy Nagar
  [77.6638, 12.9857, 260, 0.75, 0.8], // Old Madras Rd CV Raman
  [77.5643, 12.8881, 260, 0.75, 0.8], // Konanakunte Cross
  [77.5859, 12.9064, 260, 0.75, 0.8], // JP Nagar Delmia
  [77.5508, 12.9249, 260, 0.75, 0.8], // Kathriguppe
  [77.5737, 12.9450, 260, 0.75, 0.8], // Basavanagudi Gandhi Bazaar
  [77.6420, 12.9235, 260, 0.75, 0.8], // Agara
  [77.6518, 12.9130, 260, 0.75, 0.8], // HSR 27th Main
  [77.5697, 12.9836, 260, 0.75, 0.8], // Okalipuram
];
const { exp, max, min, hypot } = Math, hill = (h: number, at: number, wide: number) => exp(-(((h - at) / wide) ** 2));
/** How much is on the road at an hour: a peak from half past eight to eleven, a worse one from half past five to nine, little in the dead of night. 1 = an ordinary afternoon. */
export const flow = (h: number) => { h = (h % 24 + 24) % 24; const day = max(0, min(1, (h - 5) / 2.6)) * max(0, min(1, (24.6 - h) / 3)); return .1 + .86 * day + .38 * hill(h, 9.6, 1.5) + .46 * hill(h, 19.1, 1.9) + (h < 2 ? .1 * (2 - h) : 0); };
/** 0..1: how deep in the morning's and the evening's rush, with what is left of them at noon. */
const am = (h: number) => max(hill(h, 9.7, 1.45), .38 * hill(h, 13, 2.6)), pm = (h: number) => max(hill(h, 19.2, 1.75), .45 * hill(h, 16, 1.6));
let near: { x: number; z: number; r: number; am: number; pm: number }[] | null = null;
/** How stuck a place is, 0 free .. 1 nothing moves but scooters. x, z: metres in this area. */
export function jam(x: number, z: number, hour: number): number {
  if (!near) near = AREA ? PLACES.map(p => { const [x, z] = xz(p[0], p[1]); return { x, z, r: p[2], am: p[3], pm: p[4] }; }).filter(p => hypot(p.x, p.z) < 9000) : []; let j = 0;
  for (const p of near) { const dx = x - p.x, dz = z - p.z, d2 = dx * dx + dz * dz; if (d2 > p.r * p.r * 4) continue; const d = Math.sqrt(d2) / p.r, by = d < 1 ? 1 : max(0, 1 - (d - 1)); j = max(j, by * max(p.am * am(hour), p.pm * pm(hour))); } return j;
}
/** How much slower the big roads are for everybody at that hour, junction or not. */
export const heavy = (h: number) => max(.8 * am(h), pm(h));
