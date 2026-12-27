# Area Club — specifica

App gratuita per **amministrare** un club di Subbuteo (calcio da tavolo): soci e tesseramento FISCT, scadenze del club, costi (pagamenti in entrata, pagamenti ricevuti e cassa), calendario del club, area giocatori, backup. È l'app della **Subbuteo School**: tutti i soci sono della School; chi gioca ufficialmente è in più **tesserato FISCT con F.lli Bari Sporting Club** (una spunta nella scheda del socio).

**Accesso unico**: si apre sempre `club.html`. Con utente e password **del club** si entra nella gestione; con quelli **di un socio** si passa alla sua area (`giocatori.html`), dove vede solo le proprie cose (tessera, pagamenti, calendario) e non modifica niente.
Fa parte della suite Subbuteo (Portale Subbuteo, Regia Live, Schermo, Timer) e ne riprende grafica, icone, manifest e service worker.

## Principi
- **Niente server proprio, niente costi.** I dati stanno sul dispositivo e, cifrati, su Firebase (piano gratuito): quelli del club con la password dell'amministratore, quelli di ogni socio con la sua password.
- **Un file solo**: `club.html` con HTML, CSS e JS dentro, più `manifest-club.webmanifest`, `sw-club.js` e le icone.
- **PWA** installabile e funzionante offline su Android, iPhone e PC.
- **Prima il telefono**: pulsanti grandi (minimo 44 px), barra in basso; su schermi larghi (≥ 900 px) la barra diventa laterale e le schede si affiancano.
- **Italiano**, testi semplici, date nel formato gg/mm/aaaa, importi in euro.
- **L'app registra i pagamenti, non li incassa.**

## Grafica (dalla famiglia)
- Sfondo "stadio di sera" (gradiente azzurro → verde con i fari), card verdi semitrasparenti con angoli di 24 px.
- Colori: testo `#f7f5ec`, testo secondario `#c4ddca`, accento verde `#58e04e` (testo sopra `#06210f`), giallo avviso `#f0cb62`, rosso `#ff7a69`, colore tema `#0a2e18`.
- Font: *Big Shoulders Display* (titoli, numeri grandi) e *Barlow* (testo), da Google Fonts con ripiego di sistema se offline.
- Icone dell'interfaccia: SVG in linea, tratto da 2 px.
- I colori del club (dati del club) compaiono nello stemma, nell'intestazione e nel report; l'accento dell'app resta il verde della suite.

## Navigazione
Barra in basso con 5 voci:

| Voce | Contenuto |
|---|---|
| **Home** | Stagione, riquadri *Club* (tutti i soci) e *Tesserati con F.lli Bari* (FISCT) e categorie; scorciatoie *+ Socio, + Pagamento, + Evento*; "Da sistemare" (tessere FISCT, pagamenti in ritardo, scadenze del club); prossimi impegni; cassa |
| **Soci** | Schede *Tutti / Tesserati FISCT*, ricerca e filtri (categoria, ruolo, situazione), scheda socio, nuovo socio |
| **Calendario** | Mese con serate, tornei, riunioni, eventi e scadenze; scheda dell'evento; nuovo evento |
| **Costi** | In entrata (pagamenti in entrata), Ricevuti, Cassa |
| **Altro** | Dati del club, Scadenze, Area giocatori, Soci archiviati, Accesso ed Esci |

Indirizzi interni con `#/…` (es. `#/soci`, `#/socio/<id>`), così il tasto Indietro del telefono funziona.

## Dati (IndexedDB)
Database `club-subbuteo`, archivio `dati`: una voce per raccolta, tenuta tutta in memoria all'avvio e salvata a ogni modifica. All'avvio l'app chiede al browser l'archiviazione persistente (`navigator.storage.persist`).

### club
`nome, logo (dataURL), colore1, colore2, sede, indirizzo, telefono, email, sito, stagione ("2026/27"), meseInizio (9), federazione ("FISCT"), giorniAvviso (30), categorie[], ruoli[], societaFisct (es. "F.lli Bari Sporting Club"), vociEntrata[], vociUscita[], saldiIniziali{}, demo (dati di esempio), formato (6)`

- **Un solo club** (la Subbuteo School) e una **società FISCT** (F.lli Bari Sporting Club) con cui sono tesserati i soci che giocano ufficialmente. Cassa unica.

- **Stagione**: da **settembre ad agosto** (es. 2026/27 = 1/9/2026 – 31/8/2027).
- **Categorie** predefinite (modificabili): Open, Veteran, Under 20, Under 16, Under 12, Femminile. Un socio può averne più di una (es. Open e Femminile).
- **Ruoli** predefiniti: Presidente, Vicepresidente, Segretario, Tesoriere, Consigliere, Istruttore, Giocatore, Socio.
- **Federazione**: nome mostrato sulle tessere (predefinito FISCT).

### soci[]
`id, nome, cognome, nascita, foto (dataURL 256 px), telefono, email, categorie[], ranking, ruolo, squadre[] (sempre `club`, più `fisct` per i tesserati FISCT), tessera_club / tesseraScadenza_club (tessera School, facoltativa), tessera (numero FISCT), tesseraScadenza, iscrizione, genitoreNome, genitoreTelefono, note, attivo (bool), creato, modificato, accesso?`

**Tessera School facoltativa**: se manca non è un problema (nessun avviso, niente da pagare); si avvisa solo se ha una scadenza ed è scaduta o in scadenza.
**Tessera FISCT solo per chi ha la spunta FISCT**: per gli altri non si chiede, non compare in *Da sistemare*, nei filtri o nell'app giocatori.

**Credenziali automatiche**: appena tesserato un socio, l'app crea utente e password e li mostra con *Invia su WhatsApp* e *Copia*.

Eventi e pagamenti in entrata possono essere per *tutti* o solo per i *tesserati FISCT*.

`accesso` (area giocatori): `utente, password, chiave (AES, base64), id (nome del documento online), creato, pubblicato (ms), impronta (SHA-256 dei dati inviati), errore?`

Niente certificati medici, specialità o arbitri: non servono a questo club.

- **Minore**: età < 18 alla data di oggi. Per i minori i messaggi WhatsApp vanno al genitore/tutore se il suo telefono è indicato.
- **Stato di una scadenza** (tessera, scadenza del club): *mancante* (nessuna data), *scaduto* (data < oggi), *in scadenza* (entro `giorniAvviso` giorni), *valido*.
- **Rinnovo tessera**: dalla scheda, con data proposta a fine stagione (31 agosto); promemoria WhatsApp precompilato.
- I soci non più attivi si **archiviano** (restano nello storico dei pagamenti); l'eliminazione definitiva chiede conferma.

### scadenzeClub[]
`id, titolo, data, ricorrenza ("annuale" | "una volta"), note, fatta (bool), fattaIl`
Affiliazione FISCT, assicurazione, affitto sede, assemblea… Quando una scadenza annuale è segnata come fatta, si crea quella dell'anno dopo.

### Costi (fase 2) ✅
L'app **registra soltanto**: non incassa, niente pagamenti online. Serve da promemoria per chi deve pagare e da registro della cassa. Importi salvati in **centesimi** (interi).

**Nomi**: nell'interfaccia le "quote" si chiamano **pagamenti in entrata**; nel codice e nei dati restano `quote` per compatibilità. Formato dati 4: la voce di cassa "Quote soci" diventa "Pagamenti dei soci".

**quote[]** (pagamenti in entrata) `id, stagione, nome, importo, importi {categoria: centesimi}, perChi ("tutti" | "categorie" | "scelti"), categorie[], soci[], scadenze[] (una per rata, 1–4), voce (voce di entrata in cassa), personali {socioId: centesimi; 0 = esente}, creato`
- Importo dovuto da un socio: importo personale → il più basso tra le categorie del socio → importo base.
- Le rate dividono l'importo in parti uguali; stato del socio: *pagata*, *pagata in parte*, *da pagare*, *in ritardo* (una rata scaduta non coperta), *esente*.
- "Copia i pagamenti in entrata della stagione precedente" (nomi aggiornati, scadenze +12 mesi).

**pagamenti[]** `id, socioId, quotaId, importo, data, metodo ("Contanti" | "Bonifico" | "Altro"), note, movimentoId` — ogni pagamento crea la sua entrata in cassa; modificarlo o cancellarlo aggiorna anche l'entrata.

**movimenti[]** `id, data, tipo ("entrata" | "uscita"), voce, descrizione, importo, metodo, pagamentoId?, scadenzaId?`
- Voci modificabili in Dati del club (`club.vociEntrata`, `club.vociUscita`), predefinite per un club di Subbuteo: Pagamenti dei soci, Tessere FISCT, Iscrizioni ai tornei, Sponsor e contributi, Eventi / Affiliazione FISCT, Tessere FISCT, Iscrizioni ai tornei, Trasferte, Materiali, Affitto sede, Assicurazione, Eventi e premi, Altro.
- Una sola cassa. `club.saldiIniziali {stagione: centesimi}`; se manca, vale il saldo finale della stagione prima.
- Segnando come fatta una scadenza del club si può registrare subito la spesa.
- **Rendiconto** della stagione per voce: stampa / PDF ed esportazione CSV per Excel (separatore `;`, virgola decimale).
- **Promemoria WhatsApp** per chi è in ritardo o deve ancora pagare (per i minori al genitore).

Schermate: **Costi** (barra) con schede In entrata · Ricevuti · Cassa; scheda del pagamento in entrata con soci divisi per stato; riquadro Pagamenti nella scheda del socio; in Home soci in ritardo, saldo e importi da incassare; filtro soci "In ritardo con i pagamenti".

### Calendario (fase 3) ✅
`eventi[]`: `id, tipo ("serata" | "torneo" | "riunione" | "evento"), titolo, data (aaaa-mm-gg), ora, oraFine (hh:mm, facoltative), luogo (di base la sede del club), note, serieId (eventi ripetuti), creato`

- **Tipi** con icona e colore: Serata di gioco (pallone, verde), Torneo (coppa, giallo), Riunione (soci, azzurro), Evento (stella, lilla). Le **scadenze del club** e le **rate dei pagamenti in entrata** compaiono nel calendario in rosso, senza essere copiate negli eventi.
- **Mese**: griglia da lunedì a domenica con un puntino colorato per ogni impegno, frecce per cambiare mese e "Torna a oggi"; toccando un giorno si vede l'elenco di quel giorno con "Aggiungi in questo giorno". Sotto la griglia, l'elenco del mese diviso per giorno.
- **Ripetizione settimanale** (nuovo evento): "Si ripete ogni settimana" fino a una data (di base la fine della stagione, massimo 60 date); è già spuntata per le serate di gioco. Gli eventi della stessa serie hanno lo stesso `serieId`: modificandone uno si può cambiare anche le date successive; eliminandolo si sceglie "Solo questa data" o "Anche le successive".
- **Scheda dell'evento**: tipo, giorno, quanto manca, orario, luogo e note; **Avvisa i soci** con WhatsApp (messaggio già scritto, si sceglie il gruppo del club), "Copia il testo" e "Nel calendario del telefono" (file `.ics`); Duplica, Modifica, Elimina.
- **Home**: card "Prossimi impegni" con i prossimi 4 impegni dei 3 mesi seguenti.
- Nessuna presenza, iscrizione o prenotazione tavoli: il calendario è solo un promemoria.

### Area giocatori (fase 4) ✅
Un solo file, `club.html`, con due app dentro (gestione e area del giocatore): si passa dall'una all'altra ricaricando la pagina, con la scelta salvata in `localStorage` (`club-subbuteo:modo`). I sorgenti stanno in `sorgenti/`: `gestione.html` e `giocatori-src.html`; `build-giocatori.py` e `build-unico.py` producono `club.html`.

**Credenziali**
- **Utente** `nome.cognome` (senza accenti; `nome.cognome2` se esiste già nel club). **Password** casuale di 10 caratteri `xxxxx-xxxxx` (lettere minuscole e cifre senza quelle che si confondono: niente i, l, o, 0, 1). Nella password si ignorano maiuscole, spazi e trattini.
- Da utente e password, con **PBKDF2-SHA-256** (210.000 iterazioni, sale `club-subbuteo/giocatori/1/<utente>`), si ricavano 512 bit: i primi 256 sono la **chiave AES-GCM**, gli altri 256 (in esadecimale) il **nome del documento** online. Senza le credenziali il documento non si trova e non si legge.

**Cosa riceve il giocatore** (JSON cifrato, solo le sue cose)
`{ v, generato, club {nome, logo, colori, sede, indirizzo, telefono, email, sito, stagione, federazione, giorniAvviso}, socio {nome, cognome, foto, categorie, ranking, ruolo, squadre[{nome, fisct}] (la società FISCT, se tesserato), tessere[{nome, numero, scadenza}]}, quote [{nome, dovuto, pagato, scadenze[]}], pagamenti [{data, importo, metodo, quota}], eventi [{tipo, titolo, data, ora, oraFine, luogo, note}] }`
Pagamenti in entrata e ricevuti sono quelli della stagione in corso. Gli eventi vanno da un mese fa a 13 mesi avanti. Non escono mai contatti, data di nascita, note, dati dei genitori, scadenze del club, cassa o dati degli altri soci. Lo stato dei pagamenti (in ritardo, da pagare…) lo calcola l'app del giocatore con la data del giorno.

**Server**: Firebase, piano Spark gratuito. Il progetto è comune alla suite (`SERVER_PREDEFINITO` nei due file) oppure del club (*Altro → Area giocatori → Collegamento*). Si usa via REST, senza librerie:
- *Authentication* Email/Password dell'amministratore (anonima solo per i dati di esempio): l'app ottiene un `uid`, conservato in `D.server.auth` con il refresh token;
- *Firestore* `giocatori/{id}` = `{owner (uid del club), v, iv, dati (cifrati, base64), aggiornato}`.

Regole in `firestore.rules`:
- lettura solo per nome;
- nessun elenco;
- scrittura e cancellazione solo da parte del proprietario.

Istruzioni in `GIOCATORI-FIREBASE.md`.

**Invio automatico**: dopo ogni salvataggio di club, soci, quote, pagamenti o eventi (attesa di 4 s), e all'avvio e al ritorno della rete, l'app ricalcola i dati di ogni socio con accesso. Invia solo quelli con un'impronta diversa. Ogni invio ha un `iv` nuovo.
- Socio **archiviato**: il documento si cancella e si ripubblica se torna attivo.
- **Nuova password**, **Togli l'accesso**, socio **eliminato**, **Cancella tutti i dati**: i documenti vecchi finiscono in `D.server.daCancellare` e si cancellano al prossimo invio.

`server` (raccolta in IndexedDB): `{ config {apiKey, projectId} | null, indirizzo (URL di giocatori.html), auth {progetto, uid, idToken, refresh, scade}, daCancellare[], ultima, errore }`

**App del club**
- Nella scheda del socio c'è la card **Area giocatore**:
  - *Genera le credenziali*;
  - poi utente, password e stato (*Attivo* / *In attesa di invio* / *Non aggiornabile*);
  - **Invia** su WhatsApp (al genitore per i minori), *Copia il messaggio*, *Nuova password*, *Togli l'accesso*.
- In *Altro → Area giocatori*:
  - come funziona;
  - elenco dei soci attivi con lo stato, *Genera per chi non ce l'ha*, *Aggiorna ora*;
  - Collegamento: progetto, chiave, indirizzo dell'app giocatori (di base `giocatori.html` accanto a `club.html`).
- Il messaggio contiene il link `giocatori.html#u=<utente>&p=<projectId>&k=<apiKey>`, l'utente e la password.

**App del giocatore** (`giocatori.html`, stessa grafica)
- **Accesso**: il link precompila l'utente e porta il progetto; si scrive la password; "Mostra la password".
- **Prova**: dal login, *Provala con dati di esempio* apre un profilo finto (Giulia Rossi) per vedere l'app senza server.
- **Home**: saluto con foto e categorie, tessera e suo stato, riepilogo dei pagamenti (in regola / da pagare / scadenza passata), prossimi impegni, contatti del club con *Come arrivare*.
- **Pagamenti**: ogni pagamento in entrata con stato, barra, avviso se in ritardo, rate con *pagata / da pagare / scaduta*; pagamenti fatti. Si paga al club, non dall'app.
- **Calendario**: mese e lista come nell'app del club; ci sono anche le proprie rate non pagate. Scheda dell'evento con *Nel calendario del telefono* (.ics) e *Come arrivare*.
- **Profilo**: utente, data dell'ultimo aggiornamento, *Aggiorna*, *Esci*. Ci possono essere **più profili** sullo stesso telefono, per esempio un genitore con due figli.
- I dati si salvano in `localStorage` (`giocatori-subbuteo`) per vederli anche offline, e si riscaricano all'apertura e al ritorno in primo piano.
- Se il documento non c'è più (password cambiata o accesso tolto), il profilo si cancella dal telefono e si chiede di nuovo l'accesso.

### Possibili aggiunte (non previste ora)
Presenze alle serate (anche segnate dai giocatori), prenotazione tavoli, amichevoli e classifica sociale, campionato a squadre, tornei con iscritti e risultati, Scuola Subbuteo, materiali, comunicazioni a gruppi, report della stagione. Si decideranno più avanti.

## WhatsApp
Link `https://wa.me/<numero>?text=<messaggio>`; i numeri italiani di 9–10 cifre ricevono il prefisso 39. Per gli eventi del calendario l'app prepara il messaggio senza destinatario (`https://wa.me/?text=…`): si sceglie il gruppo WhatsApp del club, oppure si copia il testo. L'app non manda nulla da sola.

## Backup e trasferimento (fase 5)
- **Esporta** tutti i dati in un file `club-subbuteo-<nome>-<data>.json` (con formato e versione), facoltativamente **cifrato con una password** (AES-GCM, chiave PBKDF2).
- **Importa** da file: sostituisce i dati dopo conferma, con anteprima del contenuto.
- **Condividi**: con il menu di condivisione del telefono (WhatsApp, email…) dove disponibile.
- **QR**: sequenza di QR (dati senza foto né logo, compressi) da leggere con la fotocamera dell'altro telefono.
- Promemoria in Home se l'ultimo backup è più vecchio di 30 giorni.

## Accesso dell'amministratore e copia online
- Alla creazione del club si scelgono **utente e password dell'amministratore** (almeno 8 caratteri). Le credenziali si derivano come quelle dei soci (PBKDF2): chiave AES e nome del documento `club/<id>`.
- Firebase *Email/Password*: l'app usa un indirizzo finto `club-<id>@club-subbuteo.app` e una password ricavata dalla chiave; il suo `uid` è proprietario dei documenti del club e dei soci.
- A ogni modifica, oltre ai soci, si invia tutto il club cifrato (diviso in parti da 700 KB se serve). Su un altro dispositivo si entra con le stesse credenziali; all'avvio, se online ci sono dati più recenti, si scaricano.
- **Esci** (in Altro) chiude la sessione; se la copia online è aggiornata si può anche togliere i dati dal dispositivo.

## PWA (fase 5)
- `manifest-club.webmanifest` con `id`/`start_url`/`scope` = `./club.html`, `display: standalone`, colori `#0a2e18`, icone 192, 512, maskable 512, apple-touch 180.
- `sw-club.js`: pagina prima dalla rete con ripiego sulla copia salvata (timeout 3 s), icone e manifest in cache, font e libreria QR cache-first; cancella solo le proprie cache (`club-…`). Aumentare `VERSIONE` a ogni pubblicazione.
- `index.html` che rimanda a `club.html`.
- `manifest-giocatori.webmanifest` e `sw-giocatori.js` per installare anche l'area giocatori ("Il mio club"); il service worker non mette mai in cache le risposte di Firestore.
- Cartella `github-pages/club-subbuteo` pronta da pubblicare.

## Fasi
1. Club, soci, tesseramento FISCT e scadenze del club. ✅
2. Pagamenti in entrata, ricevuti e cassa. ✅
3. Calendario del club. ✅
4. Area giocatori: credenziali e app `giocatori.html`. ✅
5. Backup e trasferimento, PWA installabile (anche per `giocatori.html`) e cartella `github-pages/club-subbuteo`.

## Stile (dicembre 2026)

Stessi colori e caratteri della suite, con più cura:
- **Sfondo**: stadio di sera con due riflettori che respirano piano, strisce del prato tagliato e il disegno del campo (linee, cerchio, aree) in trasparenza.
- **Schede in vetro** (sfocatura, bordo chiaro, ombra morbida); pulsante verde con alone; collegamenti *›* a pillola nei titoli.
- **Animazioni**: schede e righe entrano a cascata, i numeri grandi contano da zero, le barre di avanzamento si riempiono, i conteggi rossi pulsano, l'icona attiva della barra si alza. Tutto spento con *riduci movimento*.
- **Home**: *Da sistemare* = una riga per argomento con i conteggi colorati (rosso scadute, giallo in scadenza, grigio mancanti) e una legenda; *Impegni* (3); soci per categoria a pillole con il numero; costi con due numeri.
- **Testi**: tolti i sottotitoli e le spiegazioni sotto ai campi, alle voci di Altro e agli elenchi; nell'elenco soci solo categorie e tessere da sistemare; negli impegni solo data e ora.
