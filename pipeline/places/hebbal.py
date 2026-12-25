"""Hebbal and Nagawara by hand (src/features/places3d/more/north*.ts, office.ts, east.ts). Run by x_places3d.py in the middle of its own names. From the map: where, outlines, storeys, most Kannada names. From general knowledge: colours, looks (see the builders)."""
exec(compile(open(os.path.join(HERE, 'places', 'north_lib.py'), encoding='utf8').read(), 'north_lib.py', 'exec'))
mono('Esteem Mall', [at(13.04908, 77.59339)], 'northmall', 296.7, 23, look='esteem', door=[(0, 48), (10, 48)], sign=sign('ESTEEM MALL', 'crown', 'ಎಸ್ಟೀಮ್ ಮಾಲ್'))
i = at(13.05096, 77.59387); b_ = built('Manipal Hospital Hebbal', i, 'eastcare', look='tower', h=26, room=9., sign=sign('MANIPAL HOSPITAL', 'crown', 'ಮಣಿಪಾಲ್ ಆಸ್ಪತ್ರೆ'))
MTP = sign('MANYATA TECH PARK', 'crown', 'ಮಾನ್ಯತ ಟೆಕ್ ಪಾರ್ಕ್')
for n, la, lo, look, h in [('Jacaranda', 13.04462, 77.62006, 'curtain', 34), ('Eucalyptus', 13.04644, 77.62155, 'grid', 34), ('Cedar', 13.04577, 77.62028, 'bands', 34), ('Banyan', 13.04386, 77.61836, 'fins', 40), ('Willow', 13.04442, 77.61845, 'fins', 40), ('Hazel', 13.04506, 77.61859, 'fins', 40), ('Gulmohar', 13.04611, 77.61908, 'curtain', 44), ('Mfar', 13.04482, 77.62162, 'grid', 30), ('Innovation Campus', 13.04390, 77.62145, 'bands', 34), ('Green Heart', 13.04547, 77.62155, 'curtain', 34), ('Rosewood', 13.04253, 77.62150, 'curtain', 38), ('NXT Tower 1', 13.04261, 77.61950, 'curtain', 60), ('Hub 4', 13.04637, 77.61731, 'curtain', 60)]:
    i = at(la, lo)
    if i in HAND or B[i]['g'].area < 900: print('Manyata: not there', n, round(B[i]['g'].area)); continue
    built('Manyata ' + n, i, 'tech', look=look, h=h, tol=.8, sign=MTP)
def gate(name, la, lo, sg):      # over the way into the park, where the ramps have come down
    p = Point(ll(la, lo)); j = min((k for k in RT.query(p.buffer(40))), key=lambda k: RL[k].distance(p)); l = RL[j]; t = l.project(p); a, m, b = l.interpolate(max(0, t - 4)), l.interpolate(t), l.interpolate(min(l.length, t + 4)); d = np.array([b.x - a.x, b.y - a.y]); d /= np.hypot(*d); n_ = np.array([-d[1], d[0]]); lo_, hi_ = 0., 0.
    for k in RT.query(m.buffer(22)):      # the lanes beside it are under the same roof
        q = RL[k].intersection(LineString([np.array([m.x, m.y]) - n_ * 20, np.array([m.x, m.y]) + n_ * 20]))
        for g in getattr(q, 'geoms', [q]):
            if g.geom_type == 'Point': u = (np.array([g.x, g.y]) - [m.x, m.y]) @ n_; w = max(RD[k]['wl'], RD[k]['wr']); lo_, hi_ = min(lo_, u - w), max(hi_, u + w)
    c = np.array([m.x, m.y]) + n_ * (lo_ + hi_) / 2; h = (hi_ - lo_) / 2 + .9; print(name, 'half', round(h, 1)); f = d if d[1] > 0 else -d; spot(name, 'parkarch', *c, towards(*f), r2(h + 4), 11, half=r2(h), sign=sg)
gate('Manyata gate', 13.0432, 77.62071, MTP)
stand('Hebbal lake name', 'stonesign', 13.0476, 77.5911, 75, 6, 3, 2.5, w=8, hh=2, sign=sign('HEBBAL LAKE', 'relief', 'ಹೆಬ್ಬಾಳ ಕೆರೆ'))
