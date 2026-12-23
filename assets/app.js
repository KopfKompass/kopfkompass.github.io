// KopfKompass: Teilen, Sprache des Geräts anbieten, Seiten wischen, große Ansicht mit Zoom, offline speichern.
// Auf dem Gerät gespeichert wird nur, wenn jemand auf „Offline speichern“ tippt.
window.KK = (function () {
  var q = function (s, r) { return (r || document).querySelector(s); }, qa = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function toast(msg, ms) { var t = q('.toast'); if (!t) return; t.textContent = msg; t.classList.add('show'); setTimeout(function () { t.classList.remove('show'); }, ms || 2200); }

  // ---- Teilen: Menü des Handys, sonst Link kopieren
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-share]'); if (!b) return;
    var url = b.getAttribute('data-share');
    function kopieren() { if (navigator.clipboard) navigator.clipboard.writeText(url).then(function () { toast(b.getAttribute('data-copied')); }, function () { toast(url); }); else toast(url); }
    if (navigator.share) navigator.share({ title: b.getAttribute('data-title'), url: url }).catch(function (f) { if (f.name !== 'AbortError') kopieren(); }); else kopieren();
  });

  // ---- Große Ansicht
  var v, im, car, n = 0, m = 1, s = 1, x = 0, y = 0, W = 1, H = 1, f = null, tip = 0, geste = false, rtl = false, vonHier = false, pc = false, s0 = 1, rand = 0, zeit = 0;
  var maus_ = window.matchMedia('(hover:hover) and (pointer:fine)');   // Maus: scrollen statt wischen, Seite gleich in Lesebreite
  var zuerst = function (a, b, c) { return Math.max(b, Math.min(c, a)); };
  function setz(weich) { im.style.transition = weich ? 'transform .22s' : 'none'; im.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')'; q('.vm', v).disabled = s <= 1.01; q('.vp', v).disabled = s >= 5.9; }
  function oben() { return pc ? 76 : 0; } function unten() { return pc ? 22 : 0; }
  function grenze() { var w = W * s, h = H * s, a = v.clientWidth, o = oben(), b = v.clientHeight - unten(); x = w <= a ? (a - w) / 2 : zuerst(x, a - w, 0); y = h <= b - o ? o + (b - o - h) / 2 : zuerst(y, b - h, o); }
  function zoom(z, cx, cy) { z = zuerst(z, 1, 6); x = cx - (cx - x) * z / s; y = cy - (cy - y) * z / s; s = z; }
  function mitte(z) { zoom(z, v.clientWidth / 2, v.clientHeight / 2); grenze(); setz(true); }
  function mass() { var i = car.children[n].querySelector('img'), r = i.getAttribute('height') / i.getAttribute('width'), a = v.clientWidth, b = v.clientHeight - oben() - unten(); W = Math.min(a, b / r); H = W * r; s0 = pc ? Math.max(1, Math.min(a - 200, r < 1 ? 1300 : 900) / W) : 1; im.style.width = W + 'px'; im.style.height = H + 'px'; }
  function lade(ende) {
    var i = car.children[n].querySelector('img'); im.src = i.src; im.alt = i.alt; q('.vz', v).textContent = i.alt;
    var links = q('.vl', v), rechts = q('.vr', v); links.disabled = rtl ? n === m - 1 : n === 0; rechts.disabled = rtl ? n === 0 : n === m - 1;
    pc = maus_.matches; v.classList.toggle('pc', pc); mass(); s = s0; x = 0; y = ende ? -1e6 : oben(); rand = 0; grenze(); setz(); if (car.children[n + 1]) new Image().src = car.children[n + 1].querySelector('img').src;
  }
  function blaettern(d, ende) { var z = n + d; if (z >= 0 && z < m) { n = z; lade(ende); } }
  function auf(i) { n = i; v.hidden = false; document.documentElement.style.overflow = 'hidden'; lade(); if (location.hash !== '#lesen') { vonHier = true; location.hash = 'lesen'; } var h = q('.hi', v); if (!geste) { geste = true; h.style.opacity = 1; setTimeout(function () { h.style.opacity = 0; }, maus_.matches ? 3400 : 2600); } v.focus({ preventScroll: true }); }
  function zu() { v.hidden = true; f = null; document.documentElement.style.overflow = ''; var c = car.children[n]; c.scrollIntoView({ inline: 'center', block: 'nearest' }); c.focus({ preventScroll: true }); if (car.scrollWidth <= car.clientWidth + 2) n = 0; }
  function schliessen() { if (vonHier) { vonHier = false; history.back(); } else { history.replaceState(null, '', location.pathname + location.search); zu(); } }
  var offen = function () { return v && !v.hidden; };
  function lage(t) { var a = t[0], b = t[1] || a; return { x: (a.clientX + b.clientX) / 2, y: (a.clientY + b.clientY) / 2, w: Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY) }; }

  // Zwei Finger auf der Vorschau öffnen die große Ansicht, dieselbe Bewegung zoomt dort weiter.
  document.addEventListener('touchstart', function (e) {
    var k = e.touches.length, S = e.target.closest && e.target.closest('.s');
    if (!offen()) { if (!v || !S || k !== 2) return; e.preventDefault(); geste = true; auf(car ? Array.prototype.indexOf.call(car.children, S) : 0); }
    else if (e.target.closest && e.target.closest('.v button') && k < 2) return;
    if (k > 1) q('.hi', v).style.opacity = 0;
    var l = lage(e.touches); f = { x: l.x, y: l.y, w: l.w, n: k, s: s, sx: l.x, sy: l.y, weit: false, zwei: k > 1 || !!(f && f.zwei) };
  }, { passive: false });
  document.addEventListener('touchmove', function (e) {
    if (!offen() || !f) return; e.preventDefault(); if (e.touches.length !== f.n) return;
    var l = lage(e.touches); if (f.n > 1) zoom(f.s * l.w / Math.max(20, f.w), f.x, f.y);
    x += l.x - f.x; y += l.y - f.y; f.x = l.x; f.y = l.y; if (Math.hypot(l.x - f.sx, l.y - f.sy) > 9) f.weit = true;
    if (s > 1) grenze(); else if (f.n < 2) y = (v.clientHeight - H) / 2; setz();
  }, { passive: false });
  document.addEventListener('touchend', function (e) {
    if (!offen() || !f) return; var k = e.touches.length;
    if (k) { var l = lage(e.touches); f = { x: l.x, y: l.y, w: l.w, n: k, s: s, sx: l.x, sy: l.y, weit: true, zwei: true }; return; }
    var g = f; f = null; if (!g.zwei && s <= 1 && Math.abs(g.x - g.sx) > 50) blaettern((g.x < g.sx ? 1 : -1) * (rtl ? -1 : 1));
    else if (!g.zwei && !g.weit) { if (e.timeStamp - tip < 320) { tip = 0; zoom(s > 1.2 ? 1 : 2.6, g.x, g.y); } else tip = e.timeStamp; }
    grenze(); setz(true);
  });
  document.addEventListener('touchcancel', function () { f = null; });
  document.addEventListener('gesturestart', function (e) { if (offen()) e.preventDefault(); });
  document.addEventListener('wheel', function (e) { if (!offen()) return; e.preventDefault(); q('.hi', v).style.opacity = 0;
    var k = e.deltaMode === 1 ? 32 : e.deltaMode === 2 ? v.clientHeight * .85 : 1, dx = e.deltaX * k, dy = e.deltaY * k;
    if (e.ctrlKey || e.metaKey) { zoom(s * Math.exp(-zuerst(dy, -60, 60) * .008), e.clientX, e.clientY); grenze(); setz(); return; }   // Strg + Mausrad oder zwei Finger auf dem Touchpad
    if (e.shiftKey && !dx) { dx = dy; dy = 0; } rollen(dx, dy, e.timeStamp); }, { passive: false });
  function rollen(dx, dy, t) {   // am Seitenende weiterdrehen: nächste Seite
    var y0 = y; x -= dx; y -= dy; grenze(); setz();
    if (Math.abs(y - y0) > .5 || !dy) { rand = 0; zeit = t; return; }
    if (t - zeit < 260) return; rand += dy; if (Math.abs(rand) > 150) { var d = rand > 0 ? 1 : -1; rand = 0; zeit = t + 300; blaettern(d, d < 0); }
  }
  var maus = null, gezogen = false;
  document.addEventListener('pointerdown', function (e) { if (offen() && e.pointerType === 'mouse' && !e.target.closest('button')) { maus = [e.clientX, e.clientY]; gezogen = false; v.classList.add('zieh'); e.preventDefault(); } });
  document.addEventListener('pointermove', function (e) { if (maus && offen()) { if (Math.abs(e.clientX - maus[0]) + Math.abs(e.clientY - maus[1]) > 2) gezogen = true; x += e.clientX - maus[0]; y += e.clientY - maus[1]; maus = [e.clientX, e.clientY]; grenze(); setz(); } });
  document.addEventListener('pointerup', function () { maus = null; if (v) v.classList.remove('zieh'); });
  document.addEventListener('dblclick', function (e) { if (!offen() || !pc || e.target.closest('button')) return; zoom(s > s0 * 1.2 ? s0 : s0 * 1.8, e.clientX, e.clientY); grenze(); setz(true); });
  document.addEventListener('click', function (e) { if (!offen() || !pc || gezogen || e.target !== v) return; var r = im.getBoundingClientRect(); if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) schliessen(); });   // Klick neben das Blatt schließt
  document.addEventListener('keydown', function (e) {
    if (!offen()) return; var r = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (e.key === 'Escape') schliessen(); else if (r) blaettern(r * (rtl ? -1 : 1)); else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); y += e.key === 'ArrowUp' ? 80 : -80; grenze(); setz(); }
    else if (e.key === 'PageDown' || e.key === 'PageUp' || (e.key === ' ' && document.activeElement === v)) { e.preventDefault(); zeit = 0; rand = e.key === 'PageUp' ? -151 : 151; var r1 = rand, y1 = y; y -= (r1 > 0 ? 1 : -1) * (v.clientHeight - 140); grenze(); setz(true); if (Math.abs(y - y1) < 1) blaettern(r1 > 0 ? 1 : -1, r1 < 0); }
    else if (e.key === '+') mitte(s * 1.6); else if (e.key === '-') mitte(s / 1.6);
    else if (e.key === 'Tab') { var B = qa('button:not(:disabled)', v), i = B.indexOf(document.activeElement); e.preventDefault(); B[(i + (e.shiftKey ? B.length - 1 : 1)) % B.length].focus(); }
  });
  window.addEventListener('resize', function () { if (offen()) lade(); });
  window.addEventListener('hashchange', function () { if (!v) return; if (location.hash === '#lesen') { if (v.hidden) auf(n); } else if (offen()) zu(); });

  // ---- Offline speichern (je Blatt, freiwillig)
  var ROOT = new URL('../', document.currentScript.src).href;
  var abs = function (u) { return new URL(u, location.href).href.split('#')[0]; };
  function fuelle(c, urls, frisch) {   // fehlende Dateien holen; frisch = in jedem Fall neu
    return Promise.all(urls.map(function (u) { return (frisch ? Promise.resolve() : c.match(u)).then(function (da) { if (da) return; return fetch(u, { cache: frisch ? 'reload' : 'default' }).then(function (r) { if (!r.ok) throw new Error(u); return c.put(u, r); }); }); }));
  }
  function ablegen(name) {
    var lang = document.documentElement.lang, blatt = qa('.car img').map(function (i) { return abs(i.getAttribute('src')); }).concat([abs(q('.ban>img').getAttribute('src')), abs(q('.car a').getAttribute('href'))]);
    var huelle = [q('link[rel=stylesheet]').href, q('link[rel=icon]').href, ROOT + 'assets/bilder/kompass-frei.webp', ROOT + 'assets/bilder/linien.svg']
      .concat(qa('script[src]').map(function (x) { return x.src; }), qa('.mehr img').map(function (i) { return abs(i.getAttribute('src')); }), [ROOT + 'assets/bilder/' + q('.off').getAttribute('data-slug') + '-k.webp'],
        performance.getEntriesByType('resource').map(function (r) { return r.name; }).filter(function (u) { return /\/fonts\/[^/]+\.woff2$/.test(u); }));
    huelle = huelle.filter(function (u, i) { return u.indexOf(location.origin) === 0 && huelle.indexOf(u) === i; });
    return Promise.all([caches.open(name), caches.open('kk-huelle')]).then(function (C) {
      return Promise.all([fuelle(C[0], blatt), fuelle(C[1], huelle), fuelle(C[1], [ROOT + lang + '/', ROOT + 'offline/'], true)])
        .then(function () { return fuelle(C[0], [abs('./')], true); })   // die Seite selbst zuletzt: sie gilt als Zeichen „vollständig“
        .then(function () { return C[0].keys(); }).then(function (K) { return Promise.all(K.map(function (k) { if (blatt.indexOf(k.url) < 0 && k.url !== abs('./')) return C[0].delete(k); })); });
    });
  }
  function offline() {
    var o = q('.off'); if (!o || !('serviceWorker' in navigator) || !('caches' in window) || !window.isSecureContext) return;
    var b = q('.offs', o), t = q('span', b), w = q('.offw', o), name = 'kk-blatt-' + document.documentElement.lang + '-' + o.getAttribute('data-slug'), D = function (k) { return o.getAttribute('data-' + k); };
    function zeige(z) { o.setAttribute('data-z', z); t.textContent = D(z); b.disabled = z !== 'save'; w.hidden = z !== 'done'; }
    caches.has(name).then(function (da) { return da && caches.open(name).then(function (c) { return c.match(abs('./')); }); }).then(function (da) { zeige(da ? 'done' : 'save'); o.hidden = false; if (da && navigator.onLine) ablegen(name).catch(function () {}); }, function () {});
    b.onclick = function () {
      zeige('busy');
      navigator.serviceWorker.register(ROOT + 'sw.js').then(function () { return ablegen(name); }).then(function () {
        if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(function () {});
        zeige('done'); toast(D('ok'), 4500);
      }).catch(function () { caches.delete(name).then(aufraeumen); zeige('save'); toast(D('fail'), 4500); });
    };
    w.onclick = function () { caches.delete(name).then(aufraeumen).then(function () { zeige('save'); b.focus(); toast(D('removed')); }); };
  }
  function aufraeumen() {   // kein Blatt mehr gespeichert: alles vom Gerät nehmen
    return caches.keys().then(function (K) { if (K.some(function (k) { return k.indexOf('kk-blatt-') === 0; })) return;
      return caches.delete('kk-huelle').then(function () { return navigator.serviceWorker.getRegistration(ROOT); }).then(function (r) { return r && r.unregister(); }); });
  }

  function start() {
    var pref = (navigator.languages || [navigator.language || '']).map(function (l) { return (l || '').slice(0, 2).toLowerCase(); });
    rtl = document.documentElement.dir === 'rtl';
    // Startseite: Sprache des Geräts groß nach oben
    for (var i = 0; i < pref.length; i++) { var h = q('.lang[data-code="' + pref[i] + '"]'); if (h) { h.classList.add('hint'); h.parentNode.prepend(h); break; } }
    // Unterseiten: Fassung in der Sprache des Geräts anbieten (nur, wenn die Seite eine andere Sprache hat)
    var a = q('.anders');
    if (a) for (var j = 0; j < pref.length; j++) { if (pref[j] === document.documentElement.lang) break; var l = q('a[lang="' + pref[j] + '"]', a); if (l) { l.hidden = false; a.hidden = false; break; } }
    offline();
    // Blattseite
    car = q('.car'); v = q('.v'); if (!car || !v) { v = null; return; }
    im = q('img', v); m = car.children.length; n = 0; var P = qa('.pkt i');
    car.addEventListener('scroll', function () { var r = car.getBoundingClientRect(), z = r.left + r.width / 2, b = 0, bd = 1e9; Array.prototype.forEach.call(car.children, function (c, i) { var k = c.getBoundingClientRect(), d = Math.abs(k.left + k.width / 2 - z); if (d < bd) { bd = d; b = i; } }); if (car.scrollWidth <= car.clientWidth + 2) return; if (!offen()) n = b; P.forEach(function (p, i) { p.classList.toggle('on', i === b); }); }, { passive: true });
    car.addEventListener('click', function (e) { var S = e.target.closest('.s'); if (!S || e.ctrlKey || e.metaKey) return; e.preventDefault(); if (!offen()) auf(Array.prototype.indexOf.call(car.children, S)); });
    qa('.lesen').forEach(function (b) { b.onclick = function () { auf(n); }; });
    q('.vx', v).onclick = schliessen; q('.vl', v).onclick = function () { blaettern(rtl ? 1 : -1); }; q('.vr', v).onclick = function () { blaettern(rtl ? -1 : 1); };
    q('.vp', v).onclick = function () { mitte(s * 1.6); }; q('.vm', v).onclick = function () { mitte(s / 1.6); };
    if (location.hash === '#lesen') auf(0);
  }
  start();
  return { start: start };
})();
