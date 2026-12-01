# Handleiding — Specificatiesysteem Ingangscontrole (DGS, Ontvangst Vers)

Dit systeem maakt productspecificaties digitaal beschikbaar en registreert de
ingangscontrole van vlees grondstoffen. Er zijn twee rollen: de **Controleur**
(controleert leveringen) en de **Beheerder** (onderhoudt de specificaties).

---

## 1. Openen en inloggen

- Open het bestand **`index.html`** (dubbelklikken opent het in de browser).
- Rechtsboven staat een badge: **Supabase** = centrale opslag (aanbevolen),
  **Lokale opslag** = alleen op deze computer.
- Het startscherm is het **Controleur**-scherm.
- Beheer openen: klik rechtsboven op **Beheer** en voer de code **`0000`** in.
  De toegang blijft open zolang het tabblad open staat.

---

## 2. Voor de Controleur

De controleur heeft twee schermen: opzoeken en de specificatie met registratie.

### 2.1 Een artikel opzoeken
1. Typ het **artikelnummer** in het zoekveld, of scroll door de lijst **Alle
   artikelen** en klik op het juiste artikel.
2. De specificatie opent met vijf blokken:
   - **1 Productidentificatie** — artikelnummer, naam, diersoort, versie, herkomst, claim, ingrediënten.
   - **2 Referentiefoto's** — klik op een foto om te vergroten.
   - **3 Controlepunten product** — gewicht/afmeting, kleur, temperatuureis, dagen na slachting, snitomschrijving.
   - **4 Verpakking en pallet**.
   - **5 Documentcontrole**.

### 2.2 Een levering registreren
1. Klik op **Levering registreren**. Het formulier verschijnt onder de spec,
   zodat de afspraken zichtbaar blijven tijdens het invullen.
2. Vul in:
   - **Datum** en **Tijd** (24-uurs, bijv. `14:30`) — staan al voorgevuld.
   - **Leverancier** (keuzelijst) en **Batch/pakbon**.
   - **Temperatuur bij ontvangst (°C)**:
     - Onder het veld staat de **interne norm** uit de spec en de **wettelijke norm (< 7 °C)**.
     - Bij overschrijding verschijnt automatisch de **actie-procedure** (zie 2.3).
   - **THT** en **Slachtdatum** (beide kunnen worden ingevuld):
     - Het systeem berekent automatisch het aantal **dagen na slachting** en toont
       of dit **binnen de norm** (groen) of **te oud** (rood) is volgens de spec.
   - **Beoordeling per onderdeel** (Product / Verpakking en pallet / Documenten):
     kies **Akkoord** of **Afwijking**. Bij Afwijking verschijnt een
     **omschrijvingsveld voor dat specifieke onderdeel** (verplicht).
   - **Foto's van de afwijking** (optioneel): voeg één of meer foto's toe. Ze
     worden automatisch verkleind en verschijnen als miniatuur (klik = vergroten,
     × = verwijderen). De foto's komen in de **PDF** en worden getoond bij de
     **melding-mail**. *(Ze worden vooralsnog niet in het systeem opgeslagen; die
     optie kan later worden toegevoegd.)*
   - **Eindoordeel**: Goedgekeurd / Geaccepteerd met tekortkoming / Afgekeurd.
   - **Batchnummer controleur** (het batchnummer van de controleur, niet de
     batch/pakbon van de levering).
3. Klik op **Opslaan**.
4. Na opslaan zie je een **bevestigingsscherm** met het eindoordeel — en bij een
   afwijking, afkeuring of acceptatie met tekortkoming de **melding-mail** (zie 2.4).
   De specificatie verdwijnt zodat het overzichtelijk blijft. Kies:
   - **Downloaden als PDF (voor opslag)** — opent de printdialoog; kies *Opslaan
     als PDF* voor een net registratieblad (inclusief foto's) om te archiveren bij
     de leveringsdocumenten.
   - **Nog een levering registreren** of **Naar startscherm**.

### 2.3 Temperatuur: actie bij normoverschrijding
Het systeem toont automatisch de juiste procedure:

- **Boven de interne norm** (spec) → *partij blokkeren, temperatuur in Reflex
  vermelden, melden bij productieleiding en KAM.*
- **Boven de wettelijke norm (> 7 °C)** → *Kwaliteitsdienst en bedrijfsleiding
  waarschuwen, partij weigeren en retour (chauffeur aanwezig) of blokkeren volgens
  PRO 510, klacht binnen 1 week volgens PRO 600, kwaliteitsdienst noteert in het
  dashboard.* **Het eindoordeel wordt dan automatisch op "Afgekeurd" gezet.**

### 2.4 Melding-mail
Bij elke registratie die **niet** een schone goedkeuring is — dus bij een
afwijking, bij "Afgekeurd", of bij "Geaccepteerd met tekortkoming" — maakt het
systeem automatisch een mail:
- **Openen in Outlook** — opent een concept-mail aan Kwaliteit, Inkoop vlees en Bedrijfsbureau.
- **Kopiëren** — zet de mailtekst op het klembord.
- **Foto's** van de afwijking worden onder de knoppen getoond. Een e-mail kan foto's
  niet automatisch meesturen; sla ze op of stuur de **PDF** als bijlage mee.
Het **eindoordeel staat duidelijk in het onderwerp** tussen blokhaken
(`[AFGEKEURD]` of `[GEACCEPTEERD MET TEKORTKOMING]`) en bovenaan de mail, zodat in
één oogopslag zichtbaar is of de levering wél of niet is aangenomen. Op het scherm
staat het eindoordeel ook als gekleurde badge in de mailkaart. De mail bevat verder
de leveringsgegevens, de afwijking per onderdeel, de gemeten temperatuur met normen,
en of de levering is **geaccepteerd** (alleen melden aan de leverancier) of **niet
aangenomen** (moet gecommuniceerd worden).

---

## 3. Voor de Beheerder

Beheer openen: **Beheer** → code **`0000`**. De navigatie toont:
**Specificaties · Registraties · Leveranciers · Controleur**.

### 3.1 Specificatie toevoegen via PDF (met AI)
1. Bij **Specificatie uploaden**: kies een PDF en klik **Uploaden en uitlezen**.
2. Het systeem haalt de foto's uit de PDF. Als AI beschikbaar is, leest het ook
   de gegevens automatisch uit (artikelnummer, naam, temperatuureis, dagen na
   slachting, snitomschrijving, documenteisen, enz.).
   - *AI werkt automatisch binnen claude.ai; voor de lokale versie is een
     Supabase Edge Function nodig. Zonder AI verschijnt de ruwe PDF-tekst als hulp.*
3. Het **bewerkscherm** opent. Controleer en corrigeer alle velden, stel de
   fototypes bij (product / pallet / referentietabel) en voeg eventueel eigen
   controlepunten toe.
4. Klik **Opslaan en activeren**. Pas dan ziet de controleur de specificatie.

### 3.2 Specificatie handmatig aanmaken
Gebruik **Artikel handmatig aanmaken** als er geen PDF is. Vul artikelnummer,
naam en diersoort in, en werk daarna het bewerkscherm bij.

### 3.3 Versiebeheer
Elke specificatie kan meerdere versies hebben. Klik in het **Specificaties**-scherm
bij een artikel op **Versies** voor het versie-overzicht:
- Alle versies met **versienummer, versiedatum en status** (Actief / Concept /
  Gearchiveerd).
- **Nieuwe versie maken** — maakt een **kopie van de actieve versie als concept**.
  Werk die bij en klik op **Opslaan en activeren**; de vorige versie wordt dan
  automatisch **gearchiveerd**.
- **Bewerken**, **Activeren** (een oudere of concept-versie weer actief maken) en
  **Verwijderen** per versie.

De oude versie blijft altijd bewaard. **Registraties blijven verwijzen naar de
versie die op het moment van registreren actief was**, ook na een nieuwe versie.

### 3.4 Belangrijke velden voor de automatische controles
Vul deze in de spec goed in, want de controleur-controles gebruiken ze:
- **Temperatuureis** → de interne temperatuurnorm (bijv. `< 5 °C`). Leeg laten
  als de spec geen temperatuur noemt; dan geldt alleen de wettelijke norm (< 7 °C).
- **THT / max. dagen na slachting** → bijv. `max 4 dagen na slachting`. Hieruit
  berekent het systeem automatisch of een levering te oud is.

### 3.5 Specificaties / artikelen verwijderen
- **Specificaties**-scherm: knop **Verwijderen** per artikel (verwijdert het
  artikel en al zijn versies) of per concept. Eerdere registraties blijven bewaard.
- Op het bewerkscherm: **Specificatie verwijderen**.

### 3.6 Leveranciers
**Leveranciers**-scherm: leveranciers toevoegen of verwijderen. De controleur
kiest hieruit bij het registreren.

### 3.7 Registraties bekijken, filteren en exporteren
**Registraties**-scherm:
- Filter op periode, artikel, leverancier en eindoordeel.
- Tellers: aantal registraties, aantal met afwijking en aantal afgekeurd.
- **Dashboard** met twee interactieve grafieken (bewegen mee met de filters):
  - **Kwaliteit in de tijd** — gestapelde kolommen per dag (of per week bij een
    langere periode), gesplitst op eindoordeel (groen = Goedgekeurd, geel =
    Geaccepteerd met tekortkoming, koraal = Afgekeurd). Beweeg met de muis over een
    kolomdeel voor de aantallen.
  - **Afwijkingen per type** — staafdiagram dat toont waar de tekortkomingen
    zitten: Product / Verpakking en pallet / Documenten (uit de beoordeling per
    onderdeel) plus **Temperatuur** (meting boven de interne of wettelijke norm)
    en **THT / slachtdatum** (levering ouder dan de spec toestaat). Deze laatste
    twee worden automatisch afgeleid uit de meetwaarden en de norm in de spec.
- **Afkeur per leverancier** — tabel met afkeurpercentage per leverancier.
- **Exporteren (Excel)** — alle registraties in platte kolommen, geschikt voor draaitabellen.
- **Verwijderen** per registratie.

### 3.8 Back-up downloaden en terugzetten
Onderaan het **Specificaties**-scherm staat het blok **Back-up**:
- **Back-up downloaden** — slaat alle gegevens op in één bestand
  (`dgs-ingangscontrole-backup-JJJJ-MM-DD.json`): artikelen, specificaties met
  foto's en alle versies, leveranciers en registraties. *Tip: doe dit maandelijks
  en bewaar het bestand op de netwerkschijf.*
- **Back-up terugzetten** — kies een back-up en klik **Terugzetten**. Dit werkt met:
  - een back-up van dit systeem (`.json`), of
  - een database-back-up die je in Supabase hebt gedownload (`.backup` of `.gz`).

  De gegevens worden **toegevoegd** aan de huidige database. Zet een back-up dus
  maar één keer terug, bij voorkeur in een lege database. Specificatieversies krijgen
  nieuwe nummers; de koppelingen (actieve versie, registraties) worden automatisch
  meegenomen.

Hiermee verhuis je het systeem ook naar een ander Supabase-project.

---

## 4. Instellingen (voor de beheerder/ICT)

Bovenin `index.html`, in het blok **CONFIG**, staan:
- **BEHEER_CODE** — de toegangscode voor beheer (standaard `0000`).
- **MAIL_KWALITEIT / MAIL_INKOOP / MAIL_BEDRIJFSBUREAU** — de e-mailadressen voor
  de afwijkingsmail. *Vul hier de echte adressen in.*
- **SUPABASE_URL / SUPABASE_ANON_KEY** — de koppeling met de centrale database.
- **EXTRACT_ENDPOINT** — (optioneel) de Supabase Edge Function voor AI-extractie
  op de lokale versie.

**Let op:** het bestand met ingevulde sleutels is intern; zet het niet op een
openbare locatie.

### 4.1 Melding "Geen verbinding met de database"
Het systeem kan Supabase niet bereiken. Meestal is het **Supabase-project
gepauzeerd**: gratis projecten worden na ongeveer **een week zonder gebruik**
automatisch gepauzeerd. Oplossing: log in op supabase.com, open het project en klik
op **Restore project**; na een paar minuten werkt het systeem weer (klik **Opnieuw
proberen**). Een project dat langer dan 90 dagen gepauzeerd is, kan niet meer
worden hersteld. Download dan in Supabase de database-back-up, maak een nieuw
project aan en zet de back-up terug (zie 3.8).

**Heartbeat:** om pauzeren te voorkomen roept een geplande taak op GitHub
(*Supabase heartbeat*, tabblad **Actions** van de repository) elke dag de database
aan. Daarvoor staan bij GitHub → Settings → Secrets and variables → Actions twee
geheimen: `SUPABASE_URL` en `SUPABASE_PUBLISHABLE_KEY`. Verhuist het systeem naar
een ander Supabase-project, werk die twee dan bij. Een rood kruis bij een run
betekent dat de database niet bereikbaar was.

---

## 5. Kort stappenschema (ophangen bij Ontvangst Vers)

**Controleur — bij elke levering:**
1. Artikelnummer opzoeken.
2. Levering registreren: datum/tijd, leverancier, batch, **temperatuur**, **THT + slachtdatum**.
3. Let op de kleuren: **groen = binnen norm**, **rood = actie nodig** (volg de procedure op het scherm).
4. Per onderdeel Akkoord/Afwijking (+ eventueel **foto's**) + eindoordeel +
   **batchnummer controleur** → **Opslaan**.
5. Bij een afwijking: **mail openen/kopiëren** en versturen, en eventueel de
   registratie **als PDF opslaan** voor het archief.

**Beheerder — bij een nieuwe of gewijzigde spec:**
1. PDF uploaden (of handmatig aanmaken).
2. Gegevens controleren in het bewerkscherm (let op temperatuureis en dagen na slachting).
3. **Opslaan en activeren**.
