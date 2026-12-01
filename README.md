# MObike

**Trova la postazione di biciclette più vicina a te, a Modena.**

MObike è una web app gratuita e indipendente pensata per facilitare l'utilizzo del servizio comunale di biciclette condivise **C'entro in Bici**. Consente di consultare le postazioni di ritiro, individuare quelle più vicine e raggiungerle con Google Maps, senza registrazioni, abbonamenti o applicazioni intermedie.

### [Apri MObike](https://antoniocaso.github.io/MObike/)


## Funzionalità

- **Mappa interattiva:** visualizza le postazioni di C'entro in Bici, con nome, coordinate e informazioni disponibili nella fonte originale.
- **Elenco e ricerca:** trova una postazione per nome oppure cerca una strada o un indirizzo di Modena.
- **Tre postazioni più vicine:** confronta le distanze pedonali stimate e la direzione geografica (nord, sud, est, ovest e direzioni intermedie).
- **GPS Mode:** visualizza la tua posizione e aggiorna automaticamente le postazioni più vicine mentre ti sposti, con l'app aperta.
- **Google Maps:** apri la postazione selezionata senza avviare automaticamente la navigazione.
- **Cartografia offline:** consulta la mappa vettoriale di Modena, gli indirizzi e la rete pedonale anche senza connessione, dopo il primo download.
- **Tema giorno e notte:** cambia l'aspetto dell'app tramite il pulsante con la luna o il sole. La preferenza viene conservata sul dispositivo.

## Come si usa

### Consultare le postazioni

Apri MObike e seleziona un segnaposto sulla mappa, oppure una voce nella sezione **Elenco**. Verranno mostrate le informazioni disponibili e il pulsante **Apri in Google Maps**. Per chiudere il riquadro, premi la X oppure tocca al di fuori di esso.

### Cercare le postazioni più vicine

1. Inserisci un indirizzo (es. `Via Borelli 90`) oppure il solo nome della strada (es. `Via Borelli`).
2. Premi **Cerca**. Se indichi soltanto la strada, MObike utilizza il centro approssimativo del tratto stradale mappato. Se il civico non è disponibile, puoi scegliere esplicitamente il centro della via.
3. Consulta le postazioni più vicine, ordinate per distanza pedonale stimata quando la rete dei percorsi è disponibile.

| Segnaposto | Significato |
| --- | --- |
| Giallo con centro nero | Postazione ordinaria |
| Nero con centro giallo | Una delle tre postazioni più vicine |
| Blu | Posizione GPS personale |
| Viola | Posizione inserita manualmente |

Le distanze sono calcolate sul dispositivo utilizzando la rete pedonale OpenStreetMap. Se non è possibile calcolare un percorso, MObike indica esplicitamente che le distanze mostrate sono in linea d'aria. In presenza di pochi percorsi raggiungibili, possono essere mostrate meno di tre postazioni.

### Utilizzare GPS Mode

Premi **GPS Mode** e autorizza la localizzazione soltanto se desideri utilizzare questa funzione. La tua posizione comparirà sulla mappa e la classifica si aggiornerà durante gli spostamenti, senza dover ripetere la ricerca.

| Apertura in Google Maps | GPS Mode disattivata | GPS Mode attivata |
| --- | --- | --- |
| Destinazione | Postazione selezionata | Postazione selezionata |
| Partenza trasmessa da MObike | Nessuna | Posizione GPS recente |
| Modalità pedonale preimpostata | No | Sì |
| Avvio automatico della navigazione | No | No |

La GPS Mode è facoltativa e può essere disattivata in qualsiasi momento. Google Maps può utilizzare autonomamente la posizione secondo le proprie impostazioni e autorizzazioni.

## Installazione su iPhone

MObike è una **Progressive Web App (PWA)**: si può aggiungere alla schermata Home e utilizzare come un'applicazione autonoma, senza scaricarla dall'App Store.

1. Apri [MObike](https://antoniocaso.github.io/MObike/) in Safari.
2. Premi **Condividi** (*Share*).
3. Seleziona **Aggiungi alla schermata Home** (*Add to Home Screen*).
4. Attiva **Apri come app web** (*Open as Web App*), se presente, e conferma con **Aggiungi** (*Add*).

L'icona aprirà direttamente MObike, senza passare da Scriptable o Comandi Rapidi. L'app è utilizzabile anche da un normale browser su PC, tablet e altri smartphone compatibili.

## Funzionamento offline

Al primo utilizzo è necessaria una connessione Internet. Usa **Verifica offline** per controllare che le risorse siano state salvate sul dispositivo e prova poi ad aprire l'app in modalità aereo.

| Funzione | Online | Offline* |
| --- | :---: | :---: |
| Mappa vettoriale di Modena | Sì | Sì |
| Consultazione e ricerca delle postazioni | Sì | Sì |
| Ricerca di strade e civici | Sì | Sì |
| Calcolo delle distanze pedonali | Sì | Sì |
| GPS Mode | Sì | Sì, se il dispositivo riesce a rilevare la posizione |
| Cartografia online OpenStreetMap | Sì | No |
| Aggiornamento dei dati | Sì | No |

\* Dopo il salvataggio completo delle risorse e finché il browser non elimina i dati locali. La cartografia offline è limitata all'area di Modena coperta dall'estratto geografico. La navigazione in Google Maps senza Internet dipende dalle funzionalità offline di Google Maps.

## Privacy e sicurezza

**Nessun account, nessuna profilazione, nessun archivio delle tue posizioni o delle tue ricerche gestito da MObike.**

- Non è richiesto alcun dato anagrafico, indirizzo e-mail, numero di telefono o password.
- MObike non contiene strumenti di analytics, pubblicità o tracciamento comportamentale.
- Gli indirizzi cercati e le coordinate GPS vengono elaborati localmente sul dispositivo: non sono inviati a un server di MObike né conservati in uno storico dall'app.
- La geolocalizzazione viene richiesta solo quando attivi volontariamente GPS Mode. Non è previsto il monitoraggio della posizione in background da parte di MObike.
- Sul dispositivo vengono salvati esclusivamente le risorse necessarie al funzionamento offline (codice, cartografia e dati pubblici delle postazioni) e la preferenza del tema. Non si tratta di un database di dati personali.

MObike è pubblicata su GitHub Pages tramite HTTPS. Come per qualsiasi sito web, i fornitori dei servizi esterni possono trattare dati tecnici di connessione, come l'indirizzo IP. In particolare, la cartografia online comporta richieste ai server OpenStreetMap, mentre il pulsante Google Maps trasmette a Google la destinazione selezionata e, soltanto con GPS Mode attiva e una posizione recente, le coordinate di partenza.

Per ulteriori informazioni: [Privacy GitHub](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement) · [Privacy OpenStreetMap](https://osmfoundation.org/wiki/Privacy_Policy) · [Privacy Google](https://policies.google.com/privacy).

## Costi e disponibilità del servizio

MObike è **completamente gratuita da consultare e utilizzare**: non prevede acquisti in-app, abbonamenti, pubblicità o funzioni a pagamento. L'eventuale consumo di traffico Internet dipende dal proprio piano dati.

MObike non gestisce il noleggio, lo sblocco o la restituzione delle biciclette. L'accesso alle biciclette resta soggetto alle modalità, alle condizioni e agli eventuali costi del servizio comunale C'entro in Bici. L'app non mostra la disponibilità delle biciclette in tempo reale: eventuali quantità indicate nelle schede sono quelle nominali riportate nella fonte.

## Fonti e aggiornamenti

- **Postazioni:** [mappa originale di C'entro in Bici](https://www.google.com/maps/d/viewer?mid=1hWe_ujbRlyyEZcnXs0ZUXZNelgpIhrI2). GitHub Actions è configurato per verificarne periodicamente gli aggiornamenti, conservando gli ultimi dati validi disponibili in caso di mancato recupero.
- **Cartografia e rete pedonale:** © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), dati distribuiti con licenza ODbL 1.0, tramite [Estratti OpenStreetMap Italia](https://osmit-estratti.wmcloud.org/). L'estratto comunale di riferimento è del 30 novembre 2026; può essere aggiornato sostituendo il file PBF nel repository.
- **Tecnologie:** HTML, CSS, JavaScript, Leaflet, Manrope, Service Worker e algoritmo di Dijkstra per il calcolo locale dei percorsi.

## Progetto indipendente e open source

MObike è un progetto indipendente, non un'applicazione ufficiale del Comune di Modena. Il codice sorgente è pubblico e consultabile in questo repository, secondo la licenza GPL-3.0. I dati cartografici e le librerie di terze parti mantengono le rispettive licenze.

Le informazioni e i percorsi sono forniti a titolo indicativo e possono contenere errori o non riflettere modifiche recenti della viabilità. Verifica sempre sul posto l'accessibilità dei percorsi e delle postazioni e rispetta la segnaletica.

Per segnalare un problema, una postazione mancante o proporre una miglioria, apri una [Issue su GitHub](https://github.com/antoniocaso/MObike/issues).
