/* The famous places of Bangalore on the title page, drawn by hand in the morning haze, and their name boards. A plain script: written into the page before early.js (vite.config.ts), which calls it.
   Metres, y upwards; every place stands on its own middle. Kannada: vidhana, palace, glass and iskcon as OpenStreetMap has them (name:kn); ub is written out by us. */
window.journeyMarks = (function () {
  var L = {
    vidhana: { kn: 'ವಿಧಾನ ಸೌಧ', en: 'Vidhana Soudha', a: 'central', at: [12.97868, 77.59170, 314], half: 104 },
    palace: { kn: 'ಬೆಂಗಳೂರು ಅರಮನೆ', en: 'Bangalore Palace', a: 'malleshwaram', at: [12.9985, 77.5925, 0], half: 44 },
    glass: { kn: 'ಲಾಲ್‌ಬಾಗ್ ಗಾಜಿನ ಮನೆ', en: 'Lalbagh Glass House', a: 'central', at: [12.94942, 77.58744, 298], half: 40 },
    iskcon: { kn: 'ಇಸ್ಕೋನ್ ದೇವಸ್ಥಾನ', en: 'ISKCON Temple', a: 'peenya', at: [13.0098, 77.5511, 0], half: 30 },
    ub: { kn: 'ಯುಬಿ ಸಿಟಿ', en: 'UB City', a: 'central', at: [12.9716, 77.5963, 270], half: 36 }
  };
  /** Where they stand: [place, metres right of the middle, metres above the ground line, scale]; far ones first. */
  var WIDE = [['ub', 170, 5, .86], ['iskcon', -72, 5, 1.1], ['vidhana', 50, 2, .86], ['palace', -262, 0, 1.2], ['glass', -160, 0, 1.3]],
    HIGH = [['vidhana', -33, 134, 1.12], ['ub', 58, 68, .68], ['palace', -108, 68, 1.22], ['iskcon', 52, 0, 1.02], ['glass', -98, 0, 1.3]];
  function draw(g, X, Y, u, high) {
    var ox = 0, oy = 0, s = 1; function c(v) { g.fillStyle = v; } function px(x) { return X(ox + x * s); } function py(y) { return Y(oy + y * s); }
    function box(x, y, w, h, k) { if (k) c(k); g.fillRect(px(x), py(y + h), w * s / u, h * s / u); }
    function poly(k, p) { c(k); g.beginPath(); for (var i = 0; i < p.length; i += 2) i ? g.lineTo(px(p[i]), py(p[i + 1])) : g.moveTo(px(p[0]), py(p[1])); g.closePath(); g.fill(); }
    function dome(x, y, r, h, k) { c(k); g.beginPath(); g.moveTo(px(x - r), py(y)); g.bezierCurveTo(px(x - r * 1.12), py(y + h * .72), px(x - r * .42), py(y + h * .94), px(x), py(y + h)); g.bezierCurveTo(px(x + r * .42), py(y + h * .94), px(x + r * 1.12), py(y + h * .72), px(x + r), py(y)); g.fill(); }
    function arch(x, y, w, h, k) { c(k); g.beginPath(); g.moveTo(px(x - w / 2), py(y)); g.lineTo(px(x - w / 2), py(y + h - w / 2)); g.arc(px(x), py(y + h - w / 2), w * s / 2 / u, Math.PI, 0); g.lineTo(px(x + w / 2), py(y)); g.fill(); }
    function rows(x0, x1, y0, y1, dx, dy, w, h, k, round) { for (var y = y0; y < y1; y += dy) for (var n = Math.floor((x1 - x0) / dx), q = 0; q < n; q++) { var x = x0 + (q + .5) * (x1 - x0) / n; round ? arch(x, y, w, h, k) : box(x - w / 2, y, w, h, k); } }
    function line(k, w, p) { g.strokeStyle = k; g.lineWidth = Math.max(.7, w * s / u); g.beginPath(); for (var i = 0; i < p.length; i += 2) i ? g.lineTo(px(p[i]), py(p[i + 1])) : g.moveTo(px(p[0]), py(p[1])); g.stroke(); }
    var D = {
      vidhana: function () {
        var a = '#d3c09c', b = '#b39c76', d = '#7d6849', e = '#efe2c6', m;
        box(-104, 0, 208, 26, a); box(-104, 0, 208, 5, b); box(-104, 25.6, 208, 1.6, e); box(-104, 14.6, 208, .8, e);
        for (m = -1; m < 2; m += 2) { box(m * 97 - 9, 0, 18, 30, a); box(m * 97 - 10, 29, 20, 1.4, e); rows(m * 97 - 8, m * 97 + 8, 6.4, 28, 4, 7.2, 1.9, 4.6, d, 1); box(m * 97 - 4.4, 30.4, 8.8, 3.6, a); dome(m * 97, 34, 4.6, 5.8, b); box(m * 97 - .3, 39.4, .6, 2.6, d); }
        rows(-87, -35, 6.2, 25, 4.3, 6.6, 2, 4.4, d, 1); rows(35, 87, 6.2, 25, 4.3, 6.6, 2, 4.4, d, 1);
        // the middle: twelve granite columns over the great steps
        box(-35, 0, 70, 31, b); box(-36, 28.4, 72, 3.2, e); box(-33, 8, 66, 20, '#7b674a'); rows(-33, 33, 9, 24, 5.5, 8.4, 2.4, 5.6, '#5f4d35', 1); for (m = 0; m < 12; m++) { box(-32.6 + m * 5.74, 8, 1.9, 20.4, e); box(-32.6 + m * 5.74 + 1.25, 8, .65, 20.4, b); }
        poly('#e6dac5', [-26, 8, 26, 8, 37, 0, -37, 0]); for (m = 1; m < 6; m++) line('#bfae94', .32, [-26 - m * 1.8, 8 - m * 1.35, 26 + m * 1.8, 8 - m * 1.35]);
        box(-15, 31, 30, 5.4, a); rows(-14, 14, 32, 35, 4, 9, 1.7, 3.2, d, 1); box(-16, 36, 32, 1, e); for (m = -1; m < 2; m += 2) dome(m * 13.4, 37, 2.4, 3.6, b); box(-9.6, 37, 19.2, 5.6, a); rows(-9, 9, 37.6, 41, 3, 9, 1.4, 4, d, 1); box(-10.4, 42.4, 20.8, .9, e); dome(0, 43.3, 9.4, 11.4, '#bba57f'); line('#e9dfcb', .5, [-4.2, 44, -3.6, 50.6]); box(-1.7, 54, 3.4, 1.7, e); box(-1.2, 55.7, 2.4, 3, '#b79a54'); box(-.25, 58.6, .5, 5.6, d); poly('#e08a3c', [.2, 64, 5, 63.4, 5, 62.4, .2, 62.9]); poly('#f6f1e4', [.2, 62.9, 5, 62.4, 5, 61.4, .2, 61.8]); poly('#5c8a4a', [.2, 61.8, 5, 61.4, 5, 60.4, .2, 60.7]);
      },
      palace: function () {
        var a = '#b06f58', b = '#96594a', e = '#ecdcc0', d = '#5f3d36', k;
        function tower(x, w, h, on) { box(x - w / 2, 0, w, h, a); box(x + w * .18, 0, w * .32, h, b); for (var y = 6; y < h; y += 6.4) box(x - w / 2, y, w, .55, e); box(x - w / 2 - .5, h, w + 1, 1.5, e); for (var q = 0; q < 5; q++) box(x - w / 2 - .5 + q * (w + 1) / 4.55, h + 1.5, (w + 1) / 8, 1.5, e); rows(x - w / 2 + .4, x + w / 2 - .4, 2, h - 3, Math.max(2.4, w / 2.3), 6.4, 1.2, 3, d, 1); if (on) { box(x - .2, h + 2.5, .4, 6, d); poly('#d8a03c', [x + .2, h + 8.4, x + 3.6, h + 7.4, x + .2, h + 6.4]); } }
        box(-40, 0, 80, 15, a); box(-40, 14.6, 80, .8, e); for (k = 0; k < 27; k++) box(-40 + k * 3, 15.4, 1.5, 1.4, e); rows(-38, 38, 2, 12, 4.6, 6.2, 2.2, 3.6, d, 1); box(-40, 7.4, 80, .5, e);
        tower(-38, 7, 20); tower(38, 7, 20); tower(-20, 9, 24); tower(22, 9, 24); box(-13, 0, 29, 21, a); box(-13, 20.6, 29, 1, e); poly(a, [-7, 21, 9, 21, 1, 29]); line(e, .6, [-7, 21, 1, 29, 9, 21]); rows(-11, 14, 9, 18, 5, 9, 2.8, 7, d, 1); arch(1, 0, 7, 7, '#40312c'); arch(1, 22.6, 2, 3.4, d); tower(-12.5, 4.6, 27, 1); tower(14.5, 4.6, 27, 1);
      },
      glass: function () {
        var f = '#f1f4ea', t = '#a9c4bc', d = '#7f9f98', r = '#c76a4e', m, k;
        box(-38, 0, 76, 9, t); c(t); [[-26, 12, 7], [26, 12, 7]].forEach(function (q) { g.beginPath(); g.moveTo(px(q[0] - q[1]), py(9)); g.quadraticCurveTo(px(q[0]), py(9 + q[2] * 1.9), px(q[0] + q[1]), py(9)); g.fill(); });
        box(-14, 0, 28, 14, t); g.beginPath(); g.moveTo(px(-16), py(14)); g.quadraticCurveTo(px(0), py(34), px(16), py(14)); g.fill(); g.strokeStyle = f; g.lineWidth = Math.max(.8, .7 * s / u);
        [[-26, 12, 7, 9], [26, 12, 7, 9]].forEach(function (q) { for (k = 0; k < 2; k++) { g.beginPath(); g.moveTo(px(q[0] - q[1] * (1 - k * .32)), py(q[3])); g.quadraticCurveTo(px(q[0]), py(q[3] + q[2] * 1.9 * (1 - k * .32)), px(q[0] + q[1] * (1 - k * .32)), py(q[3])); g.stroke(); } }); for (k = 0; k < 3; k++) { g.beginPath(); g.moveTo(px(-16 + k * 4), py(14)); g.quadraticCurveTo(px(0), py(34 - k * 5.4), px(16 - k * 4), py(14)); g.stroke(); }
        for (m = -38; m <= 38; m += 3.8) line(f, .42, [m, 0, m, Math.abs(m) < 14 ? 14 : 9]); line(f, .8, [-38.6, 9, -14, 9]); line(f, .8, [14, 9, 38.6, 9]); line(f, .8, [-16.4, 14, 16.4, 14]); line(f, .4, [-38, 4.6, 38, 4.6]); for (m = -7; m <= 7; m += 3.5) line(f, .34, [m, 14, m * .8, 22 - Math.abs(m) * .3]); box(-38.6, 0, 77.2, 1.1, d); arch(0, 0, 6, 9, '#5f7f79'); box(-1.6, 23.6, 3.2, 2.2, f); dome(0, 25.8, 1.8, 2.8, r); box(-.2, 28, .4, 2.6, d);
        // roses and a clipped hedge in front
        box(-44, -1.4, 88, 2, '#6f8a54'); for (m = -43; m < 44; m += 2.1) box(m, -.2, 1, .9, m * 7 % 3 ? '#d4574a' : '#e9a23b');
      },
      iskcon: function () {
        var a = '#f1e7d6', b = '#d9c9b0', d = '#a08c74', k, m; poly('#93a075', [-52, -3, -36, 7, 36, 7, 52, -3]); poly('#e4d7bf', [-9, 7, 9, 7, 15, -2, -15, -2]); for (k = 1; k < 6; k++) line('#c7b697', .3, [-9 - k, 7 - k * 1.5, 9 + k, 7 - k * 1.5]);
        box(-30, 7, 60, 12, a); box(-30, 18.4, 60, 1, '#d9a94e'); rows(-28, 28, 8.4, 17, 4.6, 12, 2.4, 6.6, d, 1); box(-27, 19, 54, 5, b); rows(-26, 26, 19.8, 23, 3.6, 9, 1.7, 3.2, d, 1);
        function gop(x, w, h, y, n) { for (k = 0; k < n; k++) { var q = 1 - k * .7 / n; box(x - w * q / 2, y + k * h / n, w * q, h / n + .1, k % 2 ? a : b); box(x - w * q / 2 - .4, y + (k + 1) * h / n - .5, w * q + .8, .6, '#d9a94e'); for (m = -1; m < 2; m++) arch(x + m * w * q * .3, y + k * h / n + .3, w * .12, h / n * .66, m ? b : d); } m = w * .36; dome(x, y + h, m / 1.5, m, '#e2b65a'); box(x - .25, y + h + m, .5, 3, '#c28f35'); }
        gop(-22, 10, 13, 24, 4); gop(22, 10, 13, 24, 4); gop(0, 17, 26, 24, 6); poly('#e0762f', [.3, 62.4, 6, 61, .3, 59.6]);
      },
      ub: function () {
        var a = '#d9c3a2', b = '#bfa582', w = '#6d8794', w2 = '#8aa3ac', m;
        function slab(x, wd, h, crown) { box(x - wd / 2, 0, wd, h, a); box(x + wd * .24, 0, wd * .26, h, b); for (m = 0; m < 4; m++) box(x - wd / 2 + wd * (.1 + m * .21), 4, wd * .12, h - 8, m > 2 ? w : w2); for (var y = 7; y < h - 5; y += 3.7) box(x - wd / 2, y, wd, .7, a); if (crown) { box(x - wd * .36, h, wd * .72, 8, a); box(x - wd * .26, h + 1, wd * .1, 6, w); box(x + wd * .12, h + 1, wd * .1, 6, w); box(x - wd * .23, h + 8, wd * .46, 6, b); box(x - wd * .12, h + 14, wd * .24, 5, a); poly(b, [x - wd * .1, h + 19, x + wd * .1, h + 19, x, h + 30]); box(x - .3, h + 28, .6, 9, '#8a7458'); } else { box(x - wd * .4, h, wd * .8, 3, b); box(x - wd * .16, h + 3, wd * .32, 3.4, a); } }
        slab(-24, 17, 62); slab(25, 17, 55); slab(0, 22, 88, 1); box(-40, 0, 80, 11, a); box(-40, 10.4, 80, 1, '#efe0c6'); rows(-38, 38, 1.4, 9, 5, 12, 3, 7.4, '#5d7078', 1);
      }
    };
    /** Rain trees, coconut palms, and the pink and flame-red trees of a Bangalore spring. */
    function tree(x, y, r, k, k2) { ox = x; oy = y; s = 1; box(-.45, 0, .9, r * 1.05, '#7a6a52'); c(k); [[-.72, 1.15, .62], [.72, 1.15, .62], [0, 1.5, .82], [-.34, 1.02, .6], [.36, 1, .6]].forEach(function (q) { g.beginPath(); g.ellipse(px(q[0] * r), py(q[1] * r), q[2] * r / u, q[2] * r * .72 / u, 0, 0, 7); g.fill(); }); c(k2); [[-.5, 1.42, .34], [.16, 1.78, .42], [.78, 1.32, .3]].forEach(function (q) { g.beginPath(); g.ellipse(px(q[0] * r), py(q[1] * r), q[2] * r / u, q[2] * r * .6 / u, 0, 0, 7); g.fill(); }); }
    var GREEN = ['#7f9163', '#98a878'], DEEP = ['#6d8259', '#879a6d'], PINK = ['#d793a4', '#e8b3bf'], FLAME = ['#cf6a45', '#e18d62'];
    var spots = [], list = high ? HIGH : WIDE, mist = function (y, h, a) { var q = g.createLinearGradient(0, Y(y + h), 0, Y(y - 8)); q.addColorStop(0, 'rgba(240,222,194,0)'); q.addColorStop(1, 'rgba(240,222,194,' + a + ')'); g.fillStyle = q; g.fillRect(X(-420), Y(y + h), 900 / u, (h + 8) / u); };
    var trees = high ? { vidhana: [[-152, 129, 9, GREEN], [92, 130, 9, PINK], [-92, 127, 6, DEEP], [24, 126, 6, GREEN]], palace: [[-164, 63, 9, DEEP], [-50, 63, 10, FLAME]], ub: [[14, 63, 8, GREEN], [102, 62, 9, DEEP]], iskcon: [[4, -5, 10, PINK], [104, -6, 11, GREEN]], glass: [[-160, -8, 11, GREEN], [-40, -8, 8, DEEP]] }
      : { iskcon: [[-118, 0, 10, GREEN], [-14, -1, 9, DEEP]], vidhana: [[146, -2, 9, PINK], [-34, -3, 8, GREEN], [8, -5, 5, DEEP], [96, -5, 5, DEEP]], palace: [[-322, -3, 11, GREEN], [-206, -2, 10, FLAME]], glass: [[-102, -4, 10, PINK], [-218, -5, 7, DEEP], [212, -4, 11, GREEN], [118, -8, 7, GREEN]] };
    list.forEach(function (p, n) { ox = p[1]; oy = p[2]; s = p[3]; D[p[0]](); mist(p[2], high ? 20 : 14, high && n < 2 ? .8 : .5); var half = L[p[0]].half * p[3]; (trees[p[0]] || []).forEach(function (t) { tree(t[0], t[1], t[2], t[3][0], t[3][1]); }); spots.push({ id: p[0], x: X(p[1]), y: Y(p[2]), w: 2 * half / u, at: p }); });
    return spots;
  }
  return { places: L, draw: draw };
})();
