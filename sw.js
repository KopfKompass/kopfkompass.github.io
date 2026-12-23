// KopfKompass offline. Wird erst eingerichtet, wenn jemand auf „Offline speichern“ tippt (assets/app.js), und verschwindet mit dem letzten entfernten Blatt.
// Speicher: kk-huelle (Aussehen, Schriften, Übersicht) und je Blatt kk-blatt-<sprache>-<slug>. Dieses Skript legt nichts Neues an, es liest nur und frischt Vorhandenes auf.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));

async function auffrischen(req, res) {   // nur Seiten ersetzen, die schon gespeichert sind
  if (!res.ok || res.redirected) return;
  for (const n of await caches.keys()) { if (!n.startsWith('kk-')) continue; const c = await caches.open(n); if (await c.match(req.url)) await c.put(req.url, res.clone()); }
}
async function seite(e) {   // Seiten und PDFs: erst Internet, bei Funkloch nach 5 Sekunden die gespeicherte Fassung
  const url = e.request.url.split('#')[0], da = await caches.match(url);
  const netz = fetch(e.request).then(r => { if (da) e.waitUntil(auffrischen({ url }, r.clone())); return r; });
  if (da) { netz.catch(() => {}); try { const r = await Promise.race([netz, new Promise((_, f) => setTimeout(f, 5000))]); return r.ok ? r : da; } catch (x) { return da; } }
  try { return await netz; } catch (x) { const o = e.request.mode === 'navigate' && await caches.match(new URL('offline/', self.registration.scope).href); return o || Response.error(); }
}
async function datei(e) {   // Bilder, Schriften, Aussehen: gespeicherte Fassung zuerst (Adressen tragen eine Version)
  const da = await caches.match(e.request.url); return da || fetch(e.request);
}
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== self.location.origin) return;
  e.respondWith(e.request.mode === 'navigate' || u.pathname.endsWith('.pdf') ? seite(e) : datei(e));
});
