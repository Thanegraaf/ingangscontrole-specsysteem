# Webversie — één HTML-bestand, direct te openen

Deze map bevat een versie van het specificatiesysteem als **één HTML-bestand**
dat je op je eigen computer kunt dubbelklikken. Geen Python, geen installatie.

## Direct testen (zonder iets in te stellen)

1. Download `index.html` (via de pull request of de groene **Code → Download ZIP**
   knop op GitHub).
2. Dubbelklik het bestand — het opent in je browser.
3. Alles werkt meteen. De opslag zit in je browser (localStorage).

**Snel iets te zien?** Open de browserconsole (F12) en typ `_laadDemo()` — dan
staat er een voorbeeldartikel 30135 in dat je als controleur kunt opzoeken.

> Internet is wel nodig: de app laadt PDF.js en de Excel-bibliotheek van een CDN.

### Wat werkt in deze modus
- Artikelen handmatig aanmaken, bewerken, activeren (met versiebeheer).
- PDF uploaden → foto's worden er automatisch uitgehaald; de ruwe tekst komt
  in het bewerkscherm als hulp bij het invullen.
- Opzoeken, specweergave in vijf blokken, leveringen registreren.
- Overzicht met filters, tellers en **Excel-export**.

### Wat nog niet werkt in deze modus
- **Delen tussen computers**: localStorage staat alleen in die ene browser op
  die ene computer. Voor centrale opslag → Supabase.

### AI: automatisch uitlezen van PDF's
De app kan de gegevens uit een PDF automatisch invullen. Er zijn twee manieren,
en de app kiest zelf:
1. **Ingebouwde Claude-assistent** — werkt automatisch wanneer de pagina binnen
   claude.ai draait (Artifacts/Claude Design). Dan hoef je niets in te stellen.
2. **Supabase Edge Function** — nodig wanneer je het bestand lokaal opent
   (dubbelklikken) of ergens anders host. Zie stap 2 hieronder.

Is geen van beide beschikbaar, dan werkt de upload nog steeds: de foto's worden
eruit gehaald en de ruwe PDF-tekst verschijnt in het bewerkscherm als hulp bij
handmatig invullen. De badge op het uploadscherm vermeldt "met AI" alleen als AI
daadwerkelijk beschikbaar is.

## Uitbreiden met Supabase (centrale opslag + AI-extractie)

### 1. Database
- Maak een gratis project op [supabase.com](https://supabase.com) (kies een EU-regio).
- Laat bij het aanmaken **Enable Data API** aangevinkt. "Grant API access to new tables
  automatically" mag uit blijven: het schema geeft de rechten zelf.
- Open **SQL Editor**, plak `supabase_schema.sql`, klik **Run**. Optioneel daarna
  `supabase_seed_leveranciers.sql` voor de vaste leverancierslijst.
- Kopieer de **Project URL** (Project Settings → Data API) en de **Publishable key**
  (Project Settings → API Keys, begint met `sb_publishable_`).
- Zet die twee bovenin `index.html` bij `CONFIG.SUPABASE_URL` en `CONFIG.SUPABASE_ANON_KEY`.
- Gegevens van een oud project meenemen: Beheer → **Back-up** (zie `HANDLEIDING.md` §3.8).
- Let op: gratis projecten pauzeren na ongeveer een week zonder gebruik. De workflow
  `.github/workflows/supabase-heartbeat.yml` voorkomt dat door elke dag de database aan te
  roepen; zet daarvoor de repository-secrets `SUPABASE_URL` en `SUPABASE_PUBLISHABLE_KEY`
  (zie `HANDLEIDING.md` §4.1).

De app schakelt dan automatisch over van browser-opslag naar Supabase (te zien
aan het badge "Supabase" rechtsboven).

### 2. AI-extractie (optioneel)
- Ga naar **Edge Functions → Deploy a new function**, naam `extract`.
- Plak de inhoud van `edge-function-extract.ts` in de online editor en deploy.
- Zet bij **Edge Functions → Secrets** je `ANTHROPIC_API_KEY`.
- Zet de functie-URL in `index.html` bij `CONFIG.EXTRACT_ENDPOINT`, bijvoorbeeld
  `https://<project>.functions.supabase.co/extract`.

Vanaf dan leest een PDF-upload de gegevens automatisch uit, precies zoals de
Python-versie.

## Wat verandert er t.o.v. de Python-versie / projectbeschrijving?

| Onderwerp | Python-versie | Deze webversie |
|---|---|---|
| Draaien | Server op één computer, volledig lokaal | HTML-bestand + (optioneel) Supabase-cloud |
| Data blijft binnen DGS | Ja, lokaal | Alleen met localStorage; met Supabase staat data in de cloud (EU-regio) |
| AI-extractie | Server met verborgen API-sleutel | Supabase Edge Function (sleutel veilig) — anders handmatig |
| Foto's uit PDF | PyMuPDF (ingesloten afbeeldingen) | PDF.js in de browser; valt terug op paginabeelden |
| Rolscheiding beheer/controle | Aparte URL, geen inlog | Aparte schermen, geen inlog (net als v1) |
| Opslaglimiet | SQLite, ruim | localStorage ~5 MB (foto's worden verkleind); Supabase ruim |

Kortom: voor **direct testen** is dit ideaal. Voor **productiegebruik op meerdere
plekken of met AI-extractie** is de Supabase-uitbreiding nodig.
