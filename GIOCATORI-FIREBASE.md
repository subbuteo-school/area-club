# Area Club — collegamento a Firebase (una volta sola)

L'app ha bisogno di un posto online per due cose, sempre **cifrate**:
- i **dati del club**, cifrati con la password dell'amministratore: così entri come amministratore da qualsiasi dispositivo;
- i **dati di ogni socio**, cifrati con la sua password: così il socio entra nella sua area.

Si usa **Firebase** di Google, piano **Spark gratuito**: non serve carta di credito, e senza carta non può arrivare nessun costo (se si superano i limiti gratuiti il servizio si ferma fino al giorno dopo, non si paga).
Limiti gratuiti di Firestore: 1 GB di dati, 50.000 letture e 20.000 scritture al giorno. Un socio occupa pochi kilobyte, un club intero di solito meno di 1 MB.

## 1. Crea il progetto
1. Vai su <https://console.firebase.google.com> con un account Google (meglio uno del club, non personale).
2. **Crea un progetto** → nome, per esempio `club-subbuteo` → Google Analytics: **disattivato** → Crea.
3. Resta sul piano **Spark** (gratuito). Non aggiungere metodi di pagamento.

## 2. Aggiungi l'app web e copia le chiavi
1. Nella pagina del progetto premi l'icona **`</>`** (Web) → nome `Club Subbuteo` → *Registra app* (Hosting non serve).
2. Ti mostra un blocco `firebaseConfig`. Servono solo due valori:
   - `apiKey` (inizia con `AIza…`)
   - `projectId` (per esempio `club-subbuteo-1a2b3`)

   La `apiKey` di Firebase non è un segreto: identifica il progetto, la protezione la fanno le regole del punto 4.

## 3. Attiva l'accesso
*Build → Authentication → Inizia → Sign-in method*:
- **Email/password** → Abilita → Salva. *(Obbligatorio: è l'accesso dell'amministratore. L'app crea da sola un account con un indirizzo finto ricavato dalle credenziali del club, non serve nessuna email vera.)*
- **Anonimo** → Abilita → Salva. *(Facoltativo: serve solo per provare l'area giocatori con i dati di esempio.)*

## 4. Crea il database e incolla le regole
1. *Build → Firestore Database → Crea database* → località **europe-west** (o `eur3`) → modalità **produzione**.
2. Scheda **Regole** → cancella tutto, incolla il contenuto del file **`firestore.rules`** → **Pubblica**.

Le regole fanno sì che:
- nessuno possa elencare i documenti;
- ognuno legga un documento solo se ne conosce il nome, che si ricava da utente e password;
- solo l'amministratore che ha creato un documento possa modificarlo o cancellarlo.

## 5. Inserisci le chiavi nell'app
Apri `club.html` con un editor di testo, cerca `SERVER_PREDEFINITO` e scrivi i due valori:
```js
const SERVER_PREDEFINITO = { apiKey: 'AIza…', projectId: 'club-subbuteo-1a2b3' };
```
È importante farlo **nel file**: su un dispositivo nuovo l'app deve già sapere dove cercare i dati del club prima che tu entri.
(In alternativa, solo per prove: *Altro → Area giocatori → Collegamento*.)

## 6. (Consigliato) Limita la chiave al tuo sito
Su <https://console.cloud.google.com/apis/credentials> (stesso progetto) apri la chiave *Browser key* → *Restrizioni per le applicazioni: Referrer HTTP* → aggiungi l'indirizzo del sito, per esempio `https://NOME.github.io/*`. Così la chiave funziona solo dalle tue pagine.

## Come si usa dopo
- C'è **un solo file**: `club.html`. Con utente e password del club si entra nella gestione; con quelle di un socio si entra nella sua area.
- Quando tesseri un socio l'app crea subito **utente e password** e ti propone di mandarli su WhatsApp.
- Se perdi la password dell'amministratore i dati online non si possono più leggere (nemmeno da Google): tieni anche un backup.

## Cosa resta su Google
Solo documenti con un nome casuale e un contenuto cifrato (AES-GCM, chiave ricavata dalla password con PBKDF2). Né Google né chi amministra il progetto possono leggere nomi, pagamenti o tessere. Restano visibili solo il numero di documenti e l'ora dell'ultimo aggiornamento.
