/* The first half second: a title over a morning drawn by hand, before anything else has loaded. A plain script on purpose.
   index.html loads it in <head> with <script src="journey/early.js" defer></script>, and the finished build writes it into the page itself (vite.config.ts); without either the journey feature loads it, about a second later.
   window.journeyTitle: progress(0..1) and leave() for the picture; `pressed` (when the start button was pressed, ms) and `ac` (the page's one AudioContext, made inside that press, because browsers allow sound only there);
   `hush()` (ends the wind of the dive);
   `wait(part)`, `got(part, error)`, `clear(all)`, `here()` and `fail(error)` tell how the loading goes (core/begin.ts): if it gets stuck or breaks, a card offers to try again; on a slow line (`alive(bytes, all)`) it says how far it is. No title when the address asks for a picture or a place. Robots start by themselves; `?gate` makes them press like anybody else. */
(function () {
  if (window.journeyTitle) return;
  var q = new URLSearchParams(location.search), base = document.currentScript && document.currentScript.src ? new URL('.', document.currentScript.src).href : 'journey/', calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var AREAS = window.journeyAreas || {}, ID = q.get('a') || Object.keys(AREAS)[0], N = AREAS[ID] || ['Bangalore', 'Bangalore', 'Bangalore'];
  var robot = navigator.webdriver && !q.has('gate'), hither = q.has('from') && (q.has('at') || q.has('ll')), none = q.has('shot') || q.has('at') || q.has('ll'), D = document, E = D.documentElement, standing = !none, asked = false, full = false, sharing = 0;
  // ---- Safari on an iPhone ends the page while the city loads: more memory than iOS allows it. There the title offers Chrome, where it runs, and nothing of the city is loaded (main.ts, vite.config.ts). `?here` loads it all the same
  var U = navigator.userAgent, away = !robot && /iPhone|iPod/.test(U) && !/CriOS|FxiOS|EdgiOS/.test(U) && !q.has('here') && !q.has('shot'); if (away) { none = hither = false; standing = true; }
  /** The same address for Chrome: it answers to googlechrome:// and googlechromes:// (chromium, docs/ios/opening_links.md). */
  function chrome(u) { return new URL(u, location.href).href.replace(/^http/, 'googlechrome'); }
  // ---- phones play the way they are held: upright or sideways, and may be turned at any moment (main.ts `fit`)
  var phone = !robot && matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 600;
  /** Fills the screen where a page may do that (Android). It never turns it. Only inside a tap. */
  function wide() { if (D.fullscreenEnabled && E.requestFullscreen) E.requestFullscreen({ navigationUI: 'hide' }).catch(function () { /* then in the page */ }); }
  var begun, T = window.journeyTitle = { /** Settled at once: the big files are fetched, unpacked and given to the graphics card behind the title, and the bar below the button says how far that is. */ go: null, progress: function () {}, leave: function () {}, away: away, hush: null, none: none, pressed: 0, ac: null };
  // ---- a start that gets stuck or breaks: says so, offers to try again. It stands here because this runs before any of the game's code, which may itself be what never comes
  /** Seconds without anything new; the same when all is loaded and only the flight goes on; seconds of loading in all. Only while somebody is looking. */
  var STILL = 20, FLYING = 60, LONG = 90, parts = { code: 1 }, idle = 0, sum = 0, files = 0, beat = performance.now(), told = {}, card = null, broken = null, failed = false, loaded = false, over = false, gone = false;
  /** The line: bytes that have come so far of how many in all, and when the last ones came (the page's own fetcher tells, vite.config.ts). A big file on a slow line is no standstill, and trying again would throw away what has come of it. */
  var had = 0, whole = 0, came = -1e9, seen = -1e9;
  T.alive = function (n, all) { came = performance.now(); had += n; whole = all; if (T.bar) T.bar(); };
  function share() { return Math.min(95, Math.round(had / whole * 100)); }
  function open() { return Object.keys(parts).filter(function (n) { return parts[n] > 0; }).sort(); }
  /** Nothing is reported to anybody. */
  function tell() {}
  /** still: nothing to press, it is on its way. */
  function say(head, text, still) {
    if (!card) {
      var c = D.createElement('style'); c.textContent = '#ja{position:fixed;z-index:70;left:50%;bottom:max(18px,calc(env(safe-area-inset-bottom) + 10px));transform:translateX(-50%);box-sizing:border-box;width:min(540px,calc(100vw - 28px));display:flex;align-items:center;gap:12px 20px;padding:15px 16px 15px 20px;border-radius:14px;color:#17292c;background:#fffaf0;box-shadow:0 14px 40px -12px rgba(23,41,44,.55);font:500 15px/1.4 Commissioner,system-ui,sans-serif;pointer-events:auto;touch-action:manipulation}#ja p{margin:0;flex:1}#ja b{display:block;font-size:17px;font-weight:800;letter-spacing:-.01em}#ja button{flex:none;margin:0;border:0;border-radius:10px;padding:14px 18px 13px;background:#a83420;color:#fffaf0;font:700 16px/1 Commissioner,system-ui,sans-serif;cursor:pointer;touch-action:manipulation}#ja button:focus-visible{outline:3px solid #17292c;outline-offset:3px}#ja button[hidden]{display:none}#jt.stop .st,#jt.stop .late{visibility:hidden}'; D.head.appendChild(c);
      card = D.createElement('div'); card.id = 'ja'; card.setAttribute('role', 'alert'); card.innerHTML = '<p><b></b><span></span></p><button type="button">Try again</button>'; card.querySelector('button').onclick = again;
    }
    card.querySelector('b').textContent = head; card.querySelector('span').textContent = text; card.querySelector('button').hidden = !!still; card.setAttribute('role', still ? 'status' : 'alert'); if (!card.parentNode) (D.body || E).appendChild(card); E.classList.add('ja');
  }
  function hush() { if (card && card.parentNode && !failed) { card.parentNode.removeChild(card); E.classList.remove('ja'); } }
  /** From the beginning; what has arrived is in the browser's cache. Where the graphics card was what did not answer, the older way of drawing gets its turn (main.ts). */
  function again() { try { if (parts.card > 0 || broken === 'card') sessionStorage.setItem('drivearoundblr-webgl', '1'); } catch (e) { /* private windows */ } tell('try_again', {}, true); location.reload(); }
  /** The game's very first file did not come, and nobody has pressed yet: the page asks once more by itself. */
  function once() { try { if (T.pressed || sessionStorage.getItem('drivearoundblr-code')) return false; sessionStorage.setItem('drivearoundblr-code', '1'); } catch (e) { return false; } setTimeout(function () { location.reload(); }, 1500); return true; }
  T.wait = function (n) { if (over || loaded && n !== 'landing') return; parts[n] = (parts[n] || 0) + 1; idle = 0; };
  T.got = function (n, e) { if (over) return; if (parts[n] > 0) { parts[n]--; idle = 0; } if (e) { broken = broken || n; setTimeout(function () { if (!gone) tell('problem:failed_loading_' + n, { what: String(e.message || e).replace(/\w+:\/\/\S+/g, '').slice(0, 140) }); }, 500); } }; addEventListener('pagehide', function () { gone = true; });   // whoever leaves breaks off what is still on its way: that is no failure
  T.clear = function (all) { idle = sum = 0; if (all) { loaded = true; parts = { landing: parts.landing || 0 }; } hush(); };
  T.here = function () { over = true; clearInterval(watch); hush(); };
  T.fail = function (e) { if (over || failed) return; if (!broken) T.got('start', e || 'unknown'); say('The city did not load', 'Something broke on the way here. Please try again.'); failed = true; clearInterval(watch); if (T.el) T.el.classList.add('stop'); };
  var watch = robot || away ? 0 : setInterval(function () {
    var now = performance.now(), dt = Math.min(2, (now - beat) / 1000), all = open(), flying = all.length === 1 && all[0] === 'landing', got = performance.getEntriesByType('resource').filter(function (r) { return !!r.name; }).length; beat = now;
    if (D.hidden || !all.length || flying && (window.scoot && window.scoot.ctx.paused)) return; if (got !== files) { files = got; if (!flying) idle = 0; } if (came > seen) { seen = came; if (!flying && !(parts.card > 0)) idle = 0; } idle += dt; sum += dt; var stuck = idle > (flying ? FLYING : STILL), names = flying ? all : all.filter(function (n) { return n !== 'landing'; }), coming = !stuck && !flying && whole > 0 && share() < 95 && now - came < 6000;
    if (!stuck && (flying || sum < LONG)) return;
    if (!coming) say('This is taking longer than usual', 'It may still arrive. You can also try again.'); tell('problem:' + (stuck ? 'stuck' : 'slow') + '_loading_' + (names.length > 3 ? 'many' : names.join('_')), {});
  }, 1000);
  addEventListener('error', function (e) { var s = e.target; if (s && s.tagName === 'SCRIPT' && s.type === 'module') { if (once()) return; T.got('code', 'the file did not come'); T.fail(); } else if (parts.code > 0 && e.error && !(e.error instanceof SyntaxError) && String(e.filename).indexOf(location.origin) === 0) { T.got('code', e.error); T.fail(); } }, true);
  if (hither) veil(); T.go = new Promise(function (ok) { begun = ok; }); begun(); if (none) return;
  /** Over from another area of the city: fog from the first moment, until the ride goes on (features/journey/cross.ts). */
  function veil() { var x = D.createElement('div'), s = x.style; x.id = 'jx'; x.textContent = 'Entering ' + ((q.get('name') || '').slice(0, 60) || N[0]); s.cssText = 'position:fixed;inset:0;z-index:55;pointer-events:none;display:grid;place-content:center;text-align:center;color:#17292c;font:700 clamp(20px,2.4vw,30px)/1.2 Commissioner,system-ui,sans-serif;letter-spacing:-.015em;background:radial-gradient(ellipse at 50% 60%,#efe9de,#cfd5d3)'; (D.body || E).appendChild(x); T.leave = function () { x.remove(); T.leave = function () {}; }; }
  // ---- the start: the button, Enter or Space. Once the city is prepared the picture dives into the fog, with the wind in one's ears: that needs nothing from the net and nothing from the game, and it is moved by the graphics card alone, however busy the page is
  function press() {
    if (away) { location.href = chrome(''); return; }
    if (T.pressed) return;
    if (!asked) { asked = true; if (!robot) { sound(); try { T.ac.resume().catch(function () { /* nothing to play it with just now */ }); } catch (e) { /* no sound here */ } if (phone) wide(); } }
    if (!full) { if (T.el) { T.el.classList.add('wait'); T.el.querySelector('.st button').firstChild.data = 'Got it, starting soon'; T.el.querySelector('.pb span').textContent = 'Starts by itself at 100%'; T.el.querySelector('button path').setAttribute('d', 'M21 12a9 9 0 1 1-6.2-8.56'); } return; }   // pressed too early: remembered, and the ride begins by itself
    T.pressed = performance.now(); if (T.el) { T.el.classList.add('dive'); T.el.querySelector('.st button').disabled = true; } if (!robot) try { blow(T.ac); } catch (e) { /* no sound here */ }
  }
  /** Takes a tenth of a second on some machines: so with the mouse already when the button goes down. */
  function sound() { var C = window.AudioContext || window.webkitAudioContext; try { T.ac = T.ac || new C({ latencyHint: 'interactive' }); } catch (e) { /* no sound here */ } }
  /** The wind of the dive, until the flight has its own (air.ts); as loud as the player likes it. */
  function blow(ac) {
    var v = .8; try { var k = JSON.parse(localStorage.getItem('drivearoundblr') || '{}').volume; if (k !== undefined) v = k; } catch (e) { /* private windows */ } if (!(v > 0)) return;
    var t = ac.currentTime, b = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate), x = b.getChannelData(0), s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); for (var i = 0; i < x.length; i++) x[i] = Math.random() * 2 - 1;
    s.buffer = b; s.loop = true; f.type = 'bandpass'; f.Q.value = .5; f.frequency.setValueAtTime(260, t); f.frequency.exponentialRampToValueAtTime(1500, t + .9); f.frequency.exponentialRampToValueAtTime(620, t + 2.4); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.3 * v, t + .5); g.gain.linearRampToValueAtTime(.17 * v, t + 2.2); s.connect(f); f.connect(g); g.connect(ac.destination); s.start();
    T.hush = function () { T.hush = null; var n = ac.currentTime; g.gain.cancelScheduledValues(n); g.gain.setTargetAtTime(0, n, .35); s.stop(n + 2.5); };
  }
  addEventListener('keydown', function (e) { if (standing && !e.repeat && !e.metaKey && !e.ctrlKey && !e.altKey && (e.key === 'Enter' || e.key === ' ')) press(); }, true);
  var css = document.createElement('style'); css.textContent =
    '@font-face{font-family:Commissioner;src:url(' + base + 'commissioner.woff2) format("woff2");font-weight:300 800;font-display:block}' +
    '#jt{position:fixed;inset:0;z-index:50;overflow:hidden;color:#17292c;font-family:Commissioner,system-ui,sans-serif;pointer-events:none}' +
    '#jt .sky{position:absolute;inset:0;background:linear-gradient(#8fa9b4 0%,#b9c4c2 30%,#e6d5bd 56%,#f3dcb9 68%,#eee3d2 100%);transition:opacity 1.6s ease}' +
    '#jt .sun{position:absolute;left:64%;top:71%;width:46vmin;height:46vmin;margin:-23vmin;border-radius:50%;background:radial-gradient(circle,#fff6df 0 17%,rgba(255,236,196,.62) 18.5%,rgba(255,226,176,.28) 40%,rgba(255,226,176,0) 70%);transition:transform 2.6s cubic-bezier(.2,.7,.2,1)}' +
    '#jt canvas{position:absolute;left:-10%;top:0;width:120%;height:100%}' +
    '#jt .f1{animation:jtd 60s ease-in-out infinite alternate}#jt .f2{animation:jtd 38s ease-in-out infinite alternate-reverse}' +
    '@keyframes jtd{from{transform:translate3d(-3.5%,0,0)}to{transform:translate3d(3.5%,1.2%,0)}}' +
    '#jt .in{position:absolute;left:max(7vw,calc(env(safe-area-inset-left) + 24px));top:max(11vh,calc(env(safe-area-inset-top) + 28px))}' +
    '#jt h1{margin:0;font-weight:300;font-size:clamp(40px,7.4vw,112px);line-height:.94;letter-spacing:-.025em;transition:opacity 1.4s ease .9s}' +
    '#jt h1 b{display:block;font-weight:800;letter-spacing:-.035em}' +
    '#jt .sub{margin:.7em 0 0;font-size:clamp(17px,1.7vw,25px);font-weight:500;transition:opacity .3s}#jt.dive .sub,#jt.go .sub{opacity:0}' +
    '#jt .st{display:flex;flex-wrap:wrap;align-items:center;gap:12px 20px;margin-top:clamp(18px,4.4vh,40px);font-size:clamp(18px,1.5vw,22px);transition:opacity .3s}' +
    '#jt button{pointer-events:auto;cursor:pointer;touch-action:manipulation;-webkit-user-select:none;user-select:none;display:inline-flex;align-items:center;gap:.6em;margin:0;border:0;border-radius:12px;padding:.9em 1.15em .84em 1.35em;background:#a83420;color:#fffaf0;font:700 1em/1 Commissioner,system-ui,sans-serif;letter-spacing:-.005em;box-shadow:0 12px 28px -10px rgba(110,34,18,.6);transition:background .2s,transform .2s}' +
    '#jt button:hover{background:#bd3d27}#jt button:active{transform:translateY(1px)}#jt button:focus-visible{outline:3px solid #17292c;outline-offset:3px}#jt button svg{width:1.1em;height:1.1em;fill:none;stroke:currentColor;stroke-width:3;stroke-linecap:round;stroke-linejoin:round;animation:jtb 1.5s ease-in-out infinite alternate}@keyframes jtb{from{transform:translateY(-.13em)}to{transform:translateY(.13em)}}' +
    '#jt .pb{width:min(340px,74vw);margin-top:clamp(14px,2.6vh,24px);font-size:15px;font-weight:600;transition:opacity .3s}#jt .pb p{display:flex;justify-content:space-between;gap:12px;margin:0 0 7px}#jt .pb b{font-weight:800;font-variant-numeric:tabular-nums}#jt .pb i{display:block;height:8px;border-radius:4px;overflow:hidden;background:rgba(23,41,44,.2)}#jt .pb u{display:block;height:100%;border-radius:4px;background:#1d5a45;transform:translateX(-100%);transition:transform .6s ease-out}#jt.dive .pb,#jt.go .pb,#jt.stop .pb{opacity:0}#jt button:not(.nb).tap{transform:scale(.96);background:#8a2817;transition-duration:.05s}#jt.wait button:not(.nb){background:#1d5a45;box-shadow:none}#jt.wait button:not(.nb) svg{animation:jts .9s linear infinite}@keyframes jts{to{transform:rotate(1turn)}}' +
    '#jt .st span{font-size:.8em;font-weight:500;opacity:.82}' +
    // the dive: everything comes nearer, the near fog first; then only fog, with heaps of it flying past without end
    '#jt.dive .st{opacity:0;transition-duration:.18s}#jt.dive button{pointer-events:none}#jt.dive h1{opacity:0;scale:1.5;transition:opacity .5s ease-in,scale .9s cubic-bezier(.5,0,.9,.6)}#jt h1{transform-origin:0 100%}' +
    '#jt.dive .sun{scale:3.4;transition:scale 1.5s cubic-bezier(.45,0,.8,.6)}#jt.dive .back{scale:7;opacity:0;transition:scale 1.4s cubic-bezier(.45,0,.85,.55),opacity .35s ease .72s}#jt.dive .f1{scale:5;opacity:0;transition:scale 1.25s cubic-bezier(.4,0,.8,.6),opacity .4s ease .7s}#jt.dive .f2{scale:7;opacity:0;transition:scale 1s cubic-bezier(.35,0,.75,.6),opacity .35s ease .5s}' +
    '@font-face{font-family:JKn;src:url(' + base + 'kannada.woff2) format("woff2");font-weight:700;font-display:swap}#jt [lang=kn]{font-family:JKn,"Noto Sans Kannada","Kannada Sangam MN","Nirmala UI",sans-serif;font-weight:700;letter-spacing:0}#jt h1 i{font-style:normal;font-size:.56em;color:#a83420;margin-left:.12em;white-space:nowrap}#jt .sub span{display:block;font-size:.94em;margin-top:.28em}' +
    '#jt .names{position:absolute;inset:0;transition:opacity .3s}#jt.dive .names,#jt.go .names,#jt.dive .osm,#jt.go .osm{opacity:0;pointer-events:none}#jt .nb,#jt button.nb{position:absolute;transform:translate(-50%,3px);display:block;padding:5px 10px 5px;border-radius:5px;background:#1d5a45;color:#fffaf0;text-align:center;white-space:nowrap;box-shadow:inset 0 0 0 1.5px rgba(255,250,240,.75),0 0 0 2px #1d5a45,0 6px 14px -5px rgba(23,41,44,.5);font:600 12px/1.15 Commissioner,system-ui,sans-serif;letter-spacing:0}#jt button.nb:hover{background:#25705a}#jt button.nb:active{transform:translate(-50%,4px)}#jt .nb b{display:block;font-size:15px;line-height:1.62;padding-top:1px}#jt .nb::before{content:"";position:absolute;inset:-8px -4px}#jt.dive .nb{pointer-events:none}' +
    '#jt .osm{position:absolute;right:max(12px,env(safe-area-inset-right));bottom:max(8px,env(safe-area-inset-bottom));margin:0;font-size:11.5px;font-weight:500;opacity:.72;transition:opacity .3s}' +
    '#jt .fog{position:absolute;inset:0;overflow:hidden;opacity:0;background:radial-gradient(circle at 58% 46%,#fff4de 0%,#f4e6cf 26%,#ddd6c9 62%,#c2c8c8 100%)}#jt.dive .fog{opacity:1;transition:opacity .6s ease .22s}#jt .fog i{position:absolute;width:76vmax;height:60vmax;margin:-30vmax -38vmax;opacity:0;will-change:transform,opacity}#jt.dive .fog i{animation:jtp 1.44s linear infinite}' +
    '@keyframes jtp{0%{transform:translate3d(0,0,0) scale(.2);opacity:0}30%{opacity:.75}45%{transform:translate3d(calc(var(--a)*.2),calc(var(--b)*.2),0) scale(.7)}72%{opacity:.95}100%{transform:translate3d(var(--a),var(--b),0) scale(3.4);opacity:0}}' +
    '#jt .ch{display:flex;flex-wrap:wrap;gap:4px 20px;margin-top:clamp(8px,1.6vh,16px);font-size:15px;font-weight:600}#jt .ch a{pointer-events:auto;touch-action:manipulation;padding:8px 0;color:inherit;text-underline-offset:3px}#jt .ch a:focus-visible{outline:3px solid #17292c;outline-offset:3px}' +
    '#jt .late{position:absolute;left:0;right:0;bottom:13vh;text-align:center;font-weight:700;font-size:clamp(17px,1.4vw,21px);opacity:0;transition:opacity .3s}#jt.dive .late{animation:jtl .8s ease 3.2s both}@keyframes jtl{from{opacity:0}to{opacity:1}}' +
    '@media (max-aspect-ratio:3/4){#jt h1{font-size:14.2vw}#jt .in{top:14vh}#jt .sun{left:78%}}@media (max-aspect-ratio:3/4){#jt h1 i{display:block;margin:.42em 0 0;font-size:.5em;line-height:1.25}#jt .in{top:9vh}#jt .st{margin-top:2.4vh}#jt .nb{padding:3px 7px 3px;font-size:10.5px}#jt .nb b{font-size:12.5px}}@media (max-height:480px){#jt .nb{padding:2px 6px;font-size:9.5px}#jt .nb b{font-size:11px}#jt h1{font-size:15vh}#jt .in{top:max(8vh,env(safe-area-inset-top))}#jt .st{margin-top:3.6vh}#jt button{padding:.82em 1.1em .76em 1.25em}}' +
    '#jt.go .sky{opacity:0}#jt.go h1{opacity:0}#jt.go .st{opacity:0}#jt.go button{pointer-events:none}#jt.dive.go .sky{visibility:hidden}#jt.dive.go .fog{opacity:0;transition:opacity 1s cubic-bezier(.3,0,.6,1)}#jt.dive.go .late{visibility:hidden}' + (calm ? '#jt *{animation:none!important}#jt.dive h1,#jt.dive .sun,#jt.dive canvas{scale:none!important}#jt.dive .late{opacity:1}' : '');
  document.head.appendChild(css);
  var el = document.createElement('div'); el.id = 'jt'; el.innerHTML = '<div class="sky"><div class="sun"></div><canvas class="back"></canvas><canvas class="f1"></canvas><canvas class="f2"></canvas><div class="names"></div></div><div class="fog"></div><div class="in"><h1><b>Drive Around</b> BLR <i lang="kn">ಬೆಂಗಳೂರು</i></h1><p class="sub">Ride all of Bangalore on a scooter<span lang="kn">ಬನ್ನಿ, ಒಂದು ರೌಂಡ್ ಹೋಗೋಣ</span></p><div class="st"><button type="button">Drop me in ' + N[1] + '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v15M5.5 12.5 12 19l6.5-6.5"/></svg></button><span>Better with the sound on</span></div><div class="pb" role="progressbar" aria-label="Preparing the city" aria-valuemin="0" aria-valuemax="100"><p><span>Preparing the streets</span><b>0%</b></p><i><u></u></i></div></div><div class="late">The haze is lifting</div><p class="osm">Map \u00a9 OpenStreetMap contributors, Overture Maps</p>'; el.querySelector('button').onclick = press; el.querySelector('button').onpointerdown = function (e) { var b = this; b.classList.add('tap'); setTimeout(function () { b.classList.remove('tap'); }, 220); if (e.pointerType === 'mouse' && !e.button && !robot) sound(); }; T.el = el;
  (document.body || document.documentElement).appendChild(el);
  var sun = el.querySelector('.sun'), cv = el.querySelectorAll('.sky canvas');
  /** Draws the picture for the shape the window has now; again when a phone has been turned. */
  function paint() {
  var W = innerWidth * 1.2, H = innerHeight, seed = 7, rnd = function () { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  function pen(c, s) { c.width = W * s; c.height = H * s; var g = c.getContext('2d'); g.scale(s, s); return g; }
  // the city in the haze: far towers and flats with water tanks, before them the famous places (marks.js), in front the metro on its columns with the road beside it. Heights in metres, u metres to the pixel
  var g = pen(cv[0], Math.min(devicePixelRatio || 1, 2)), high = H > W * .9, u = (high ? 330 : 620) / W, sea = H * (high ? .855 : .8), mid = W * .6, X = function (m) { return mid + m / u; }, Y = function (m) { return sea - m / u; }; for (var k = 0; k < 3; k++) cv[k].style.transformOrigin = mid / W * 100 + '% ' + Y(24) / H * 100 + '%';
  function box(x, y, w, h, c) { g.fillStyle = c; g.fillRect(X(x), Y(y + h), w / u, h / u); }
  function row(c, lo, hi, w0, w1, gap, win, y0) { for (var x = -520; x < 520;) { var w = w0 + rnd() * (w1 - w0), h = y0 + lo + Math.pow(rnd(), 1.7) * (hi - lo); box(x, y0 - 30, w, h - y0 + 30, c); if (win) { g.fillStyle = win; for (var y = y0 + 2.2; y < h - 2; y += 3.3) for (var q = 1.6; q < w - 2.4; q += 3.4) if (rnd() < .8) g.fillRect(X(x + q), Y(y + 1.5), 1.5 / u, 1.4 / u); g.fillStyle = c; } if (rnd() < .55) { var t = x + w * (.2 + rnd() * .5); g.fillRect(X(t), Y(h + 2.6), 2.2 / u, 2.7 / u); g.fillRect(X(t - .5), Y(h + 2.9), 3.2 / u, .5 / u); } x += w + gap * rnd(); } }
  var back = high ? 130 : 0; row('rgba(158,166,168,.42)', 26, 84, 14, 34, 30, '', back); row('rgba(146,150,148,.5)', 14, 40, 12, 26, 16, 'rgba(236,216,186,.4)', back);
  var hz = g.createLinearGradient(0, Y(back + 60), 0, Y(back - 10)); g.globalCompositeOperation = 'source-atop'; hz.addColorStop(0, 'rgba(240,222,196,0)'); hz.addColorStop(1, 'rgba(240,224,200,.92)'); g.fillStyle = hz; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'source-over';
  var spots = window.journeyMarks ? journeyMarks.draw(g, X, Y, u, high) : [];
  // a morning veil over all of it, thin above, thicker towards the ground
  g.globalCompositeOperation = 'source-atop'; hz = g.createLinearGradient(0, Y(high ? 210 : 90), 0, Y(-10)); hz.addColorStop(0, 'rgba(226,214,196,.34)'); hz.addColorStop(1, 'rgba(243,226,200,.2)'); g.fillStyle = hz; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'source-over';
  // the metro on its columns, below it the road with an auto, a city bus and scooters
  var deck = -Math.max(27, 62 * u), D2 = deck - 11, tw = high ? 1.35 : 1; g.fillStyle = '#efdcbd'; g.fillRect(0, Y(D2 - 1), W, H);
  box(-600, D2 - 2, 1300, 1.6, '#a8988a'); for (var m = -430; m < 330; m += 34) { box(m - 1.3, D2 - 1, 2.6, deck - D2 - 1, '#b5a491'); box(m - 4.6, deck - 2.4, 9.2, 1.5, '#a59380'); } box(-600, deck - 1, 1300, 2.3, '#bfae99'); box(-600, deck + 1, 1300, .5, '#d8c9b4');
  function train(x) { for (var q = 0; q < 6; q++) { var a = x + q * 15.4 * tw; box(a, deck + 1.6, 15 * tw, 4 * tw, '#e9e6e2'); box(a, deck + 1.6, 15 * tw, 1.1 * tw, '#7d3f8c'); for (var v = 0; v < 6; v++) box(a + (1 + v * 2.35) * tw, deck + 1.6 + 1.7 * tw, 1.5 * tw, 1.4 * tw, '#5a6b75'); } box(x - .9 * tw, deck + 1.6, 1 * tw, 3.3 * tw, '#7d3f8c'); }
  train(high ? -118 : 86);
  function auto(x, y, z) { g.fillStyle = '#4e7d4a'; g.fillRect(X(x), Y(y + 1.15 * z), 2.7 * z / u, .8 * z / u); g.fillStyle = '#e2b13c'; g.beginPath(); g.moveTo(X(x + .1 * z), Y(y + 1.1 * z)); g.lineTo(X(x + .25 * z), Y(y + 1.95 * z)); g.lineTo(X(x + 2.1 * z), Y(y + 1.95 * z)); g.lineTo(X(x + 2.6 * z), Y(y + 1.1 * z)); g.fill(); g.fillStyle = '#3a3a3a'; [.5, 2.2].forEach(function (q) { g.beginPath(); g.arc(X(x + q * z), Y(y + .3 * z), .34 * z / u, 0, 7); g.fill(); }); }
  function rider(x, y, z, k) { g.strokeStyle = '#4a4540'; g.lineWidth = .5 * z / u; [0, 1.6].forEach(function (q) { g.beginPath(); g.arc(X(x + q * z), Y(y + .35 * z), .3 * z / u, 0, 7); g.stroke(); }); g.fillStyle = k; g.fillRect(X(x + .2 * z), Y(y + 1.05 * z), 1.3 * z / u, .5 * z / u); g.fillRect(X(x + .5 * z), Y(y + 1.9 * z), .6 * z / u, 1 * z / u); g.fillStyle = '#33302c'; g.beginPath(); g.arc(X(x + .95 * z), Y(y + 2.1 * z), .32 * z / u, 0, 7); g.fill(); }
  var z = 2 * tw; [-292, -140, -36, 122].forEach(function (x) { auto(x, D2, z); }); [[-236, '#c8513b'], [-96, '#3f6f8f'], [-12, '#d08a2e'], [60, '#4f7a54'], [178, '#8a4f7d']].forEach(function (q) { rider(q[0], D2, z, q[1]); });
  [-188, 30].forEach(function (x) { box(x, D2 + .4 * z, 11 * z / 1.5, 3 * z / 1.2, '#3f78ab'); box(x + .8, D2 + 1.5 * z, 10 * z / 1.5, 1 * z, '#dfe8ea'); g.fillStyle = '#3a3a3a'; [2, 12].forEach(function (q) { g.beginPath(); g.arc(X(x + q), Y(D2 + .4 * z), .5 * z / u, 0, 7); g.fill(); }); });
  boards(spots, W);
  // fog: banks of soft puffs that swell and dip, thick below, rolling over the deck
  function fog(c, n, top, swell, big, a, tone, lit) {
    var g = pen(c, .5), len = W * u, crest = function (m) { return top + swell * (Math.sin(m / 90 + top) * .5 + Math.sin(m / 38 + 1.7 * top) * .3 + Math.sin(m / 17) * .2); };
    for (var k = 0; k < n; k++) { var m = (rnd() * 1.1 - .05) * len, d = Math.pow(rnd(), 1.6) * 70, x = m / u, r = big * (.35 + rnd() * .65 + d / 120) / u, y = Y(crest(m) - d) + r * .3, t = d < 16 && rnd() < .5 ? lit : tone, p = g.createRadialGradient(x, y, 0, x, y, r); p.addColorStop(0, 'rgba(' + t + ',' + a + ')'); p.addColorStop(.45, 'rgba(' + t + ',' + a * .55 + ')'); p.addColorStop(1, 'rgba(' + t + ',0)'); g.fillStyle = p; g.save(); g.translate(0, y); g.scale(1, .58); g.translate(0, -y); g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore(); }
    var q = g.createLinearGradient(0, Y(top - 14), 0, Y(top - 60)); q.addColorStop(0, 'rgba(' + tone + ',0)'); q.addColorStop(1, 'rgba(' + tone + ',1)'); g.fillStyle = q; g.fillRect(0, 0, W, H);
  }
  fog(cv[1], 300, D2 - 2, 4, 26, .13, '236,220,196', '251,236,208'); fog(cv[2], 260, D2 - 10, 5, 34, .22, '241,230,211', '255,246,226');
  }
  /** The name boards under the famous places: press one to begin there. Only those whose part of the city is here can be pressed. */
  function boards(spots, W) {
    var box = el.querySelector('.names'), foot = el.querySelector('.pb,.ch'); box.innerHTML = ''; spots.forEach(function (p) {
      var m = journeyMarks.places[p.id], x = p.x - innerWidth * .1, on = !!AREAS[m.a], b = D.createElement(on ? 'button' : 'div'); if (x < 20 || x > innerWidth - 20 || innerHeight < 480 && x < innerWidth * .46) return; b.className = 'nb'; b.style.left = x + 'px'; b.style.top = p.y + 'px';
      b.innerHTML = '<b lang="kn">' + m.kn + '</b><span>' + m.en + '</span>'; if (on) { b.type = 'button'; b.setAttribute('aria-label', 'Start at ' + m.en); b.onclick = function () { there(m); }; } box.appendChild(b); var w = b.offsetWidth / 2 + 8; if (w > 8) b.style.left = Math.max(w, Math.min(innerWidth - w, x)) + 'px';
      var r = b.getBoundingClientRect(), f = foot.getBoundingClientRect(); if (r.top < f.bottom + 6 && r.bottom > f.top && r.left < f.right) b.style.top = p.y + f.bottom + 6 - r.top + 'px';   // a low screen: under the bar, not on it
    });
  }
  function there(m) { var u = '?a=' + m.a + '&from=title&ll=' + m.at.join() + '&name=' + encodeURIComponent(m.en); try { location.href = away ? chrome(u) : u; } catch (e) { /* a frame that may not: the start button is still there */ } }
  /** The heaps of fog that fly past: [across, up, where to], light ones and ones in shade by turns. Soft lumps drawn by the browser itself: a small picture made this large shows its grain. */
  function heaps() {
    var box = el.querySelector('.fog'), seed = 11, rnd = function () { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    [[-9, 4, -92, 30], [10, -5, 96, -44], [3, 7, 22, 84], [-6, -7, -76, -66], [11, 6, 100, 52], [-3, -8, -18, -88], [-11, 1, -108, -6], [8, 3, 90, 12], [1, 6, -38, 78]].forEach(function (v, k) {
      var c = D.createElement('i'), q = c.style, l = []; for (var n = 0; n < 9; n++) { var a = rnd() * 6.283, d = Math.sqrt(rnd()), y = 50 + Math.sin(a) * d * 17, r = 11 + (1 - d) * 9 * rnd(), up = y < 50, t = k % 2 ? up ? '222,222,217' : '184,193,196' : up ? '255,250,238' : '238,227,209'; l.push('radial-gradient(circle at ' + (50 + Math.cos(a) * d * 22).toFixed(1) + '% ' + y.toFixed(1) + '%,rgba(' + t + ',.5) 0,rgba(' + t + ',.36) ' + (r * .32).toFixed(1) + 'vmax,rgba(' + t + ',.13) ' + (r * .66).toFixed(1) + 'vmax,rgba(' + t + ',0) ' + r.toFixed(1) + 'vmax)'); }
      q.background = l.join(','); q.left = 58 + v[0] + '%'; q.top = 46 + v[1] + '%'; q.setProperty('--a', v[2] + 'vmax'); q.setProperty('--b', v[3] * .8 + 'vmax'); q.animationDelay = .1 + k * .16 + 's'; box.appendChild(c); });
  }
  if (away) {
    var ch = el.querySelector('.pb');
    el.querySelector('.st button').firstChild.data = 'Open in Chrome'; el.querySelector('button path').setAttribute('d', 'M7 17 17 7M8.5 7H17v8.5'); el.querySelector('.st span').textContent = 'Best experience on iPhone is in Chrome'; ch.className = 'ch'; ['role', 'aria-label', 'aria-valuemin', 'aria-valuemax'].forEach(function (n) { ch.removeAttribute(n); });
    ch.innerHTML = '<a href="https://apps.apple.com/app/google-chrome/id535886823">Get Chrome</a><a href="#">Copy link</a><a>Try it here anyway</a>'; var l = ch.children, on = new URLSearchParams(location.search); on.set('here', '1'); l[2].href = '?' + on;
    l[1].onclick = function (e) { e.preventDefault(); (navigator.clipboard ? navigator.clipboard.writeText(location.href) : Promise.reject()).then(function () { l[1].textContent = 'Copied'; }, function () { l[1].textContent = location.host; }); };
  }
  paint(); if (!calm && !phone) heaps();   // a phone: only the fog's own colours. iOS keeps each heap as a picture of its largest size, and all nine took some 400 MB before the game had begun
  var soon = 0; addEventListener('resize', function () { clearTimeout(soon); if (standing) soon = setTimeout(function () { if (standing) paint(); }, 120); });
  /** How far the start is: a good half of it is the line, the rest the game's own work (features/journey), which alone may say that all is done. */
  var at = 0, bar = el.querySelector('.pb'); T.bar = away ? null : function () {
    var p = full ? 1 : Math.min(.99, whole > 0 ? .55 * Math.min(1, had / whole) + .45 * sharing : sharing); if (p <= at) return; var n = Math.floor(p * 100 + 1e-6), was = Math.floor(at * 100 + 1e-6); at = p; if (n === was) return;
    sun.style.transform = 'translateY(' + -34 * p + 'vh)'; bar.setAttribute('aria-valuenow', n); bar.querySelector('b').textContent = n + '%'; bar.querySelector('u').style.transform = 'translateX(' + (n - 100) + '%)'; if (full && !asked) bar.querySelector('span').textContent = 'Ready to ride';
  };
  T.progress = function (p) { if (p <= sharing) return; sharing = p; if (p >= 1) full = true; T.bar(); if (full && asked) press(); };
  T.leave = function (quick) { standing = false; if (quick) { el.style.transition = 'opacity .5s'; el.style.opacity = 0; } el.classList.add('go'); setTimeout(function () { el.remove(); }, quick ? 600 : 1300); };
  if (robot) press();
})();
