# Unisce la gestione del club e l'area giocatore in un solo file HTML.
# uso: python3 build-unico.py gestione.html giocatori.html club.html
import json, sys, base64, os
_qui = os.path.dirname(os.path.abspath(__file__))
cartella = next(c for c in [os.path.join(_qui, '..', 'icone'), os.path.join(_qui, 'icone')] if os.path.isdir(c))
def uri(n): return 'data:image/png;base64,' + base64.b64encode(open(os.path.join(cartella, n), 'rb').read()).decode()
gest = open(sys.argv[1], encoding='utf-8').read()
gioc = open(sys.argv[2], encoding='utf-8').read()
def js(t):
    return json.dumps(t, ensure_ascii=False).replace('</', '<\\/').replace('<!--', '<\\!--').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
out = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
@@ICONE@@
<script>
/* Area Club: un solo file con due app.
   - la gestione del club (amministratore), con la pagina di accesso unica;
   - l'area del giocatore, che si apre dopo l'accesso con le credenziali di un socio.
   La scelta è salvata in localStorage ('club-subbuteo:modo'). */
(function () {
  var GESTIONE = """ + js(gest) + """;
  var GIOCATORE = """ + js(gioc) + """;
  var g = false;
  try {
    if (!/^#u=/.test(location.hash) && localStorage.getItem('club-subbuteo:modo') === 'giocatore') {
      var v = JSON.parse(localStorage.getItem('giocatori-subbuteo') || 'null');
      g = !!(v && v.profili && v.profili.length);
    }
  } catch (e) { g = false; }
  if (/^https?:$/.test(location.protocol)) {
    document.write('<link rel="manifest" href="manifest.webmanifest">');
    if ('serviceWorker' in navigator) window.addEventListener('load', function () { navigator.serviceWorker.register('sw.js').catch(function () {}); });
  }
  window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); window.richiestaInstalla = e; });
  document.write(g ? GIOCATORE : GESTIONE);
})();
</script>
"""
out = out.replace('@@ICONE@@', '<link rel="icon" type="image/png" href="' + uri('icona-64.png') + '">\n<link rel="apple-touch-icon" href="' + uri('apple-touch-icon.png') + '">')
open(sys.argv[3], 'w', encoding='utf-8').write(out)
print('scritto', sys.argv[3], len(out) // 1024, 'KB')
