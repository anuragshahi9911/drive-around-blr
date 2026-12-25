"""Rajajinagar, Yeshwanthpur and Peenya by hand (src/features/places3d/more/north*.ts). Run by x_places3d.py in the middle of its own names. From the map: where, outlines, most Kannada names. From general knowledge: storeys, colours, looks (see the builders)."""
exec(compile(open(os.path.join(HERE, 'places', 'north_lib.py'), encoding='utf8').read(), 'north_lib.py', 'exec'))
mono('ISKCON Temple', [at(13.00996, 77.55110)], 'iskcon', 180, 52, sign=sign('SRI RADHA KRISHNA TEMPLE', 'temple', 'ಶ್ರೀ ರಾಧಾ ಕೃಷ್ಣಚಂದ್ರ ದೇವಾಲಯ'))
mono('Orion Mall', [at(13.01099, 77.55512)], 'northmall', 89, 29, look='orion', door=[(-8, 48), (-25, -48), (25, -48)], sign=sign('ORION MALL', 'crown', 'ಓರಿಯನ್ ಮಾಲ್'))
mono('World Trade Center', [at(13.01231, 77.55621)], 'wtcblr', 25, 142, door=[(-2, 36), (-30, 30), (25, 34)], sign=sign('WORLD TRADE CENTER', 'crown', 'ವರ್ಲ್ಡ್ ಟ್ರೇಡ್ ಸೆಂಟರ್'))
built('Sheraton Grand', at(13.01261, 77.55515), 'tech', look='grid', h=46, sign=sign('SHERATON GRAND', 'crown', 'ಶೆರಟನ್ ಗ್ರ್ಯಾಂಡ್'))
mono('Yeshwanthpur Junction', [at(13.02282, 77.55167)], 'northhalt', 241, 20, look='yesh',  body=[[-7.6, 47.4], [78, 47.4], [78, 27], [-7.6, 27]], sign=sign('YESVANTPUR JN', 'board0', 'ಯಶವಂತಪುರ ಜಂಕ್ಷನ್'))
OUT[-1]['drop'] = 3.6      # its forecourt lies three metres below the tracks
mono('Mysore Sandal Soap Factory', [at(13.01454, 77.55310)], 'soapworks', 106, 31, door=[(0, 48)], sign=sign('SANDAL SOAP FACTORY', 'relief', 'ಸಾಬೂನು ಕಾರ್ಖಾನೆ'))
