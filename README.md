# Specificatiesysteem Ingangscontrole — Dutch Grill Specialties

Digitaal systeem voor de ingangscontrole van vlees grondstoffen op de afdeling
Ontvangst Vers. Specificatie-PDF's worden via de Claude API omgezet naar een
gestructureerd datamodel; medewerkers controleren leveringen tegen de
specificatie en registreren het resultaat.

## Onderdelen

- **Beheerder** (`/beheer`): uploadt specificatie-PDF's, controleert en corrigeert
  de automatisch uitgelezen gegevens, activeert specversies, beheert de
  leverancierslijst en bekijkt/exporteert registraties.
- **Ingangscontroleur** (`/`): zoekt een artikelnummer op, ziet de specificatie
  met referentiefoto's in vijf blokken en registreert de controleresultaten van
  een levering.

## Installatie

Vereist: Python 3.11 of nieuwer.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Configuratie

Alleen de PDF-extractie gebruikt de Claude API. Zet hiervoor een API-sleutel:

```bash
export ANTHROPIC_API_KEY=sk-ant-...     # Windows: set ANTHROPIC_API_KEY=...
```

Optioneel:

- `EXTRACTIE_MODEL` — Claude-model voor de extractie (standaard `claude-opus-4-8`).
- `DATA_DIR` — map voor database, PDF's en foto's (standaard `./data`).

Alle overige functies (opzoeken, registreren, export) werken lokaal zonder
internetverbinding. Zonder API-sleutel kunnen artikelen handmatig worden
aangemaakt via het beheerscherm.

## Starten

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- Controleur: http://127.0.0.1:8000/
- Beheer: http://127.0.0.1:8000/beheer

## Werkwijze

1. **Uploaden**: beheerder uploadt een PDF via het beheerscherm. Het systeem
   haalt de foto's uit de PDF en zet de inhoud via de Claude API om naar het
   datamodel. De extractie is formaat-onafhankelijk (geen vaste templates).
2. **Controleren**: na de extractie opent het bewerkscherm. De beheerder
   corrigeert AI-fouten, vult ontbrekende gegevens aan, stelt fototypes bij en
   kan eigen controlepunten toevoegen.
3. **Activeren**: pas na "Opslaan en activeren" ziet de controleur de spec.
   Bij een nieuwe versie wordt de oude versie gearchiveerd maar bewaard;
   registraties blijven verwijzen naar de versie die destijds actief was.
4. **Registreren**: de controleur zoekt het artikelnummer op, controleert de
   levering tegen de vijf blokken en slaat het resultaat op (Akkoord/Afwijking
   per blok, eindoordeel, controleur).
5. **Overzicht en export**: beheerder filtert registraties op periode, artikel,
   leverancier en eindoordeel, ziet afkeurpercentages per leverancier en
   exporteert naar Excel (platte kolommen, geschikt voor draaitabellen).

## Gegevensopslag

SQLite-database plus bestandsopslag in de map `data/`:

```
data/
  ingangscontrole.db   # artikelen, specversies, foto's, leveranciers, registraties
  pdfs/                # originele bron-PDF's
  fotos/<specversie>/  # uit de PDF gehaalde foto's
```

Maak periodiek een back-up van de map `data/`.

## Tests

```bash
pip install pytest httpx
pytest
```

De drie voorbeeldspecificaties staan in `examples/` (30135 carpacciomix,
20372 varkensbuik, 30020 vastdeel bovenbil) en kunnen als test worden geüpload.
