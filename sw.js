/* Service worker di Area Club: l'app si apre anche senza connessione.
   La VERSIONE cambia da sola a ogni nuova pubblicazione (build-sito.py).
   Le richieste a Firebase (googleapis) non passano mai dalla cache. */
const VERSIONE = 'club-c3200b84bf';
const FILE = ['./', './manifest.webmanifest', './icons/icon-192.png', './icons/icon-512.png', './icons/maskable-512.png', './icons/apple-touch-icon.png'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSIONE).then((c) => c.addAll(FILE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys()
    .then((k) => Promise.all(k.filter((n) => n.startsWith('club-') && n !== VERSIONE).map((n) => caches.delete(n))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  // Pagina: prima la rete (ultima versione), senza connessione la copia salvata (attesa massima 3 secondi)
  if (req.mode === 'navigate') {
    e.respondWith(new Promise((ok) => {
      let fatto = false;
      const copia = () => caches.match('./').then((r) => r || caches.match(req));
      const t = setTimeout(() => copia().then((r) => { if (r && !fatto) { fatto = true; ok(r); } }), 3000);
      fetch(req).then((r) => {
        clearTimeout(t);
        if (r.ok) { const c = r.clone(); caches.open(VERSIONE).then((x) => x.put('./', c)); }
        if (!fatto) { fatto = true; ok(r); }
      }).catch(() => { clearTimeout(t); copia().then((r) => { if (!fatto) { fatto = true; ok(r || Response.error()); } }); });
    }));
    return;
  }
  // Caratteri di Google Fonts: salvati la prima volta
  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com') {
    e.respondWith(caches.open(VERSIONE).then((c) => c.match(req).then((salvato) => {
      const rete = fetch(req).then((r) => { if (r.ok || r.type === 'opaque') c.put(req, r.clone()); return r; }).catch(() => salvato);
      return salvato || rete;
    })));
    return;
  }
  // File dell'app: prima la copia salvata
  if (url.origin === location.origin) e.respondWith(caches.match(req).then((s) => s || fetch(req)));
});
