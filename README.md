# Area Club

Gestione del club di Subbuteo (soci, tessere FISCT, club e sotto club, pagamenti, cassa, calendario) e area dei giocatori, in **un solo file**: `index.html`.

- **App:** <https://subbuteo-school.github.io/area-club/>
- Con utente e password **del club** si entra nella gestione; con quelli **di un socio** nella sua area.
- Si installa come app dal telefono (Android: menu ⋮ → *Installa app*; iPhone: Safari → Condividi → *Aggiungi alla schermata Home*).
- I dati stanno sul dispositivo e, **cifrati**, su Firebase (piano gratuito): vedi `GIOCATORI-FIREBASE.md` e `firestore.rules`.
- L'app registra i pagamenti, non li incassa.

## Aggiornare
I sorgenti sono in `sorgenti/` (`gestione.html` e `giocatori-src.html`). Dopo una modifica:

```bash
cd sorgenti && python3 build-sito.py
```

`build-sito.py` rigenera `index.html`, le icone, il manifest e il service worker (la versione cambia da sola).
