# Prepara il sito per GitHub Pages in ../github-pages/area-club
# uso (dalla cartella sorgenti):  python3 build-sito.py
import hashlib, json, os, shutil, subprocess, sys
from PIL import Image

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
SITO = os.path.join(BASE, 'github-pages', 'area-club')
os.chdir(QUI)
subprocess.run([sys.executable, 'build-giocatori.py', 'gestione.html', 'giocatori-src.html', 'giocatori.html'], check=True)
subprocess.run([sys.executable, 'build-unico.py', 'gestione.html', 'giocatori.html', os.path.join(BASE, 'club.html')], check=True)

os.makedirs(os.path.join(SITO, 'icons'), exist_ok=True)
pagina = open(os.path.join(BASE, 'club.html'), encoding='utf-8').read()
open(os.path.join(SITO, 'index.html'), 'w', encoding='utf-8').write(pagina)

# Icone
orig = Image.open(os.path.join(BASE, 'icone', 'icona-originale.png')).convert('RGBA')
for n in (192, 512):
    orig.resize((n, n), Image.LANCZOS).save(os.path.join(SITO, 'icons', f'icon-{n}.png'), optimize=True)
fondo = Image.new('RGBA', (512, 512), (10, 46, 24, 255))     # maskable: l'icona nella zona sicura
pic = orig.resize((410, 410), Image.LANCZOS)
fondo.alpha_composite(pic, (51, 51))
fondo.convert('RGB').save(os.path.join(SITO, 'icons', 'maskable-512.png'), optimize=True)
shutil.copy(os.path.join(BASE, 'icone', 'apple-touch-icon.png'), os.path.join(SITO, 'icons', 'apple-touch-icon.png'))

manifest = {
    'id': './', 'name': 'Area Club', 'short_name': 'Area Club',
    'description': 'Gestione del club di Subbuteo e area dei giocatori: soci, tessere, pagamenti e calendario.',
    'lang': 'it', 'start_url': './', 'scope': './', 'display': 'standalone', 'orientation': 'portrait',
    'background_color': '#0a2e18', 'theme_color': '#0a2e18',
    'icons': [
        {'src': 'icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
        {'src': 'icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
        {'src': 'icons/maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}
    ]
}
open(os.path.join(SITO, 'manifest.webmanifest'), 'w', encoding='utf-8').write(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')

versione = 'club-' + hashlib.sha256(pagina.encode()).hexdigest()[:10]
sw = """/* Service worker di Area Club: l'app si apre anche senza connessione.
   La VERSIONE cambia da sola a ogni nuova pubblicazione (build-sito.py).
   Le richieste a Firebase (googleapis) non passano mai dalla cache. */
const VERSIONE = '%s';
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
""" % versione
open(os.path.join(SITO, 'sw.js'), 'w', encoding='utf-8').write(sw)

for f in ['firestore.rules', 'GIOCATORI-FIREBASE.md', 'SPEC-CLUB.md']:
    shutil.copy(os.path.join(BASE, f), os.path.join(SITO, f))
dest = os.path.join(SITO, 'sorgenti')
os.makedirs(dest, exist_ok=True)
for f in ['gestione.html', 'giocatori-src.html', 'build-giocatori.py', 'build-unico.py', 'build-sito.py']:
    shutil.copy(os.path.join(QUI, f), os.path.join(dest, f))
os.makedirs(os.path.join(dest, 'icone'), exist_ok=True)
for f in os.listdir(os.path.join(BASE, 'icone')):
    shutil.copy(os.path.join(BASE, 'icone', f), os.path.join(dest, 'icone', f))
open(os.path.join(SITO, '.nojekyll'), 'w').close()
print('sito pronto in', SITO, versione)
