\# A2 - Web app + DB persistente



\*\*Autore:\*\* Stefano D'Ottavi  

\*\*Codice variante:\*\* A2  

\*\*Famiglia:\*\* A — Docker Compose multi-container  

\*\*Repo:\*\* https://github.com/<TUO-UTENTE>/nv-progettino-A2-dottavi



\## 1. Obiettivo



Il progetto realizza una piccola API Python/Flask che permette di inserire e leggere item salvati in un database Postgres.



L'obiettivo è mostrare la separazione tra il ciclo di vita dei container e il ciclo di vita dei dati: i container possono essere fermati, rimossi e ricreati, mentre i dati rimangono persistenti se salvati in un volume Docker nominato.



\## 2. Architettura



L'architettura è composta da due servizi Docker Compose:



\- `app`: applicazione Flask esposta sull'host sulla porta `8000`;

\- `db`: database Postgres 16, basato sull'immagine `postgres:16-alpine`.



Il database non espone la porta `5432` sull'host. Viene raggiunto solo dall'applicazione tramite la rete interna Docker Compose, usando il nome di servizio `db`.



Schema:



```text

Host / curl

&#x20;   |

&#x20;   | http://localhost:8000/items

&#x20;   v

\[ app - Flask ]

&#x20;   |

&#x20;   | hostname: db, porta 5432

&#x20;   v

\[ db - Postgres ]

&#x20;   |

&#x20;   v

\[ volume Docker nominato: pgdata ]



I dati di Postgres sono salvati nel volume nominato pgdata, montato nel container database in /var/lib/postgresql/data.



3\. Prerequisiti



Il progetto è stato sviluppato e testato su Windows con Docker Desktop e backend WSL2.



Sono richiesti:



Docker Desktop;

Docker Compose v2;

Prompt dei comandi o PowerShell;

curl.



Verifica:



docker version

docker compose version

4\. Struttura del repository

.

├── README.md

├── compose.yaml

├── Dockerfile

├── requirements.txt

├── .env.example

├── .gitignore

├── initdb/

│   └── 01-init.sql

├── src/

│   └── app.py

├── scripts/

│   ├── setup.bat

│   └── teardown.bat

└── screenshots/



Il file .env non è incluso nel repository perché contiene credenziali locali. È incluso .env.example come modello.



5\. Configurazione



Creare il file .env partendo da .env.example:



copy .env.example .env



Contenuto usato localmente:



POSTGRES\_DB=progetto

POSTGRES\_USER=appuser

POSTGRES\_PASSWORD=apppassword

6\. Come riprodurre passo-passo



Avviare lo stack:



docker compose up -d --build



Verificare lo stato dei container:



docker compose ps



Output atteso:



a2-app   Up ... 0.0.0.0:8000->5000/tcp

a2-db    Up ... healthy 5432/tcp



Verificare che l'app riesca a raggiungere il database:



curl http://localhost:8000/health



Output atteso:



{"database":"reachable","result":1,"status":"ok"}

7\. API disponibili

POST /items



Inserisce un item nel database.



curl -X POST http://localhost:8000/items -H "Content-Type: application/json" -d "{\\"name\\":\\"alpha\\"}"



Risposta attesa:



{"created\_at":"...","id":1,"name":"alpha"}

GET /items



Restituisce tutti gli item salvati.



curl http://localhost:8000/items



Risposta attesa:



\[

&#x20; {"created\_at":"...","id":1,"name":"alpha"}

]

8\. Verifica del funzionamento



Inserire tre item:



curl -X POST http://localhost:8000/items -H "Content-Type: application/json" -d "{\\"name\\":\\"alpha\\"}"

curl -X POST http://localhost:8000/items -H "Content-Type: application/json" -d "{\\"name\\":\\"beta\\"}"

curl -X POST http://localhost:8000/items -H "Content-Type: application/json" -d "{\\"name\\":\\"gamma\\"}"



Leggere gli item:



curl http://localhost:8000/items



Verificare le tabelle nel database:



docker compose exec db psql -U appuser -d progetto -c "\\dt"



Verificare i dati salvati:



docker compose exec db psql -U appuser -d progetto -c "SELECT \* FROM items;"

9\. Test di persistenza



Dopo aver inserito gli item, fermare lo stack senza eliminare i volumi:



docker compose down



Riavviare:



docker compose up -d



Leggere di nuovo gli item:



curl http://localhost:8000/items



Gli item alpha, beta e gamma devono essere ancora presenti. Questo dimostra che i dati non dipendono dal ciclo di vita dei container, ma sono salvati nel volume Docker pgdata.



10\. Test distruttivo



Fermare lo stack eliminando anche i volumi:



docker compose down -v



Riavviare:



docker compose up -d



Leggere gli item:



curl http://localhost:8000/items



Output atteso:



\[]



I dati sono persi perché docker compose down -v elimina anche il volume pgdata.



11\. Inizializzazione del database



Lo schema viene inizializzato dal file:



initdb/01-init.sql



Contenuto:



CREATE TABLE IF NOT EXISTS items (

&#x20;   id SERIAL PRIMARY KEY,

&#x20;   name TEXT NOT NULL,

&#x20;   created\_at TIMESTAMP DEFAULT CURRENT\_TIMESTAMP

);



Questo script viene montato in /docker-entrypoint-initdb.d/ ed eseguito da Postgres solo al primo avvio su un volume vuoto.



12\. Screenshot della demo



Gli screenshot sono nella cartella screenshots/:



01-compose-ps.png: stato dei container;

02-post-items.png: inserimento degli item;

03-get-items.png: lettura degli item;

04-tabella-items.png: tabella items;

05-select-items.png: contenuto della tabella;

06-persistenza-down-up.png: dati ancora presenti dopo down e up;

07-down-v-array-vuoto.png: dati rimossi dopo down -v.

13\. Riflessioni e punti aperti



Il punto centrale del progetto è la distinzione tra container e dati persistenti. Il container Postgres può essere rimosso e ricreato, ma i dati restano se sono salvati nel volume nominato pgdata.



Il database non espone la porta 5432 sull'host perché è un componente interno. L'unico servizio accessibile dall'esterno è l'app Flask sulla porta 8000.



Dentro un container, localhost indica il container stesso. Per questo motivo l'app non si collega a Postgres usando localhost, ma usando il nome del servizio Compose db.



Lo script initdb/01-init.sql viene eseguito solo quando Postgres parte su un volume vuoto. Se il volume esiste già, modificare lo script o cambiare credenziali nel file .env non reinizializza automaticamente il database.



In un contesto reale aggiungerei backup periodici, gestione più sicura dei segreti, migrazioni del database e logging applicativo.



14\. Riferimenti

Docker Compose documentation

Docker Volumes documentation

PostgreSQL Docker Official Image documentation

Flask documentation

Materiali del corso di Network Virtualization and Softwarization



Poi cambia solo questa riga:



```markdown

\*\*Repo:\*\* https://github.com/<TUO-UTENTE>/nv-progettino-A2-dottavi



con il tuo username GitHub vero.

