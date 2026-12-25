"""Mahadevapura and KR Puram by hand: Phoenix Marketcity, VR Bengaluru, Tin Factory, the railway station. Outlines and places: the map. Storeys, colours, looks: general knowledge; the fronts of the malls are free guesses in their manner."""
exec(compile(open(os.path.join(HERE, 'places', '_belt.py'), encoding='utf8').read(), '_belt.py', 'exec'))
o = own('Phoenix Marketcity', 12.99640, 77.69655, 'beltmall', [(12.9958, 77.6958), (12.9972, 77.6959), (12.9952, 77.6966)], area=9000, h=20, open=1, look='phoenix', sign=sign('PHOENIX MARKETCITY', 'crown', 'ಫೀನಿಕ್ಸ್ ಮಾರ್ಕೆಟ್ ಸಿಟಿ'), letters=MALLS())
if o:
    f = lambda la, lo: [r2(v) for v in np.array(ll(la, lo)) - [o['x'], o['z']]]; o['vault'] = [[*f(12.99600, 77.69672), *f(12.99705, 77.69690), 5.5]]
own('Phoenix cinema block', 12.99736, 77.69557, 'beltmall', [(12.9969, 77.6957)], area=1500, h=22, open=1, look='phoenix', sign=sign('CINEMAS', 'crown', 'ಸಿನಿಮಾ'), letters=MALLS())
own('VR Bengaluru', 12.99637, 77.69536, 'beltmall', [(12.9953, 77.6952), (12.9966, 77.6962)], area=4000, h=23, look='vr', sign=sign('VR BENGALURU', 'crown', 'ವಿ ಆರ್ ಬೆಂಗಳೂರು'), letters=MALLS())
own('KR Puram railway station', 12.99990, 77.67625, 'raily', [(12.9993, 77.6765)], area=150, h=6.4, sign=sign('KRISHNARAJAPURAM', 'metroyellow', 'ಕೃಷ್ಣರಾಜಪುರಂ'))
own('Gopalan Signature Mall', 12.99289, 77.66162, 'beltmall', [(12.9936, 77.6616), (12.9922, 77.6616)], area=4000, h=24, look='centro', sign=sign('GOPALAN MALL', 'crown', 'ಗೋಪಾಲನ್ ಮಾಲ್'), letters=MALLS())
stacks(12.9985, 77.6722, 260, 12)
crowd('TIN FACTORY', 'ಟಿನ್ ಫ್ಯಾಕ್ಟರಿ', [(12.99795, 77.6712), (12.9969, 77.6688)], [(12.9981, 77.6716), (12.9972, 77.6697)])
crowd('K R PURAM', 'ಕೆ ಆರ್ ಪುರಂ', [(12.99985, 77.6790), (12.9994, 77.6758)], [(13.0000, 77.6782), (12.9996, 77.6770)])
crowd('MAHADEVAPURA', 'ಮಹದೇವಪುರ', [(12.9951, 77.6953)], [(12.9950, 77.6962)])
carry(12.9975, 77.6940)
