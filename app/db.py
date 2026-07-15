"""Database-laag: SQLite met een dunne helperlaag.

Alle lijstvelden (snitomschrijving, documenteisen, extra_controlepunten,
microbiologische_criteria, registratie-foto's) worden als JSON-tekst
opgeslagen zodat het schema plat en robuust blijft.
"""

import json
import os
import sqlite3
from pathlib import Path

DATA_DIR = Path(os.environ.get("DATA_DIR", Path(__file__).resolve().parent.parent / "data"))
DB_PATH = DATA_DIR / "ingangscontrole.db"
PDF_DIR = DATA_DIR / "pdfs"
FOTO_DIR = DATA_DIR / "fotos"

SCHEMA = """
CREATE TABLE IF NOT EXISTS artikel (
    artikelnummer TEXT PRIMARY KEY,
    interne_artikelnaam TEXT DEFAULT '',
    diersoort TEXT DEFAULT 'overig',
    actieve_specversie_id INTEGER
);

CREATE TABLE IF NOT EXISTS specversie (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    artikelnummer TEXT NOT NULL REFERENCES artikel(artikelnummer),
    versienummer TEXT DEFAULT '',
    versiedatum TEXT DEFAULT '',
    herkomst TEXT DEFAULT '',
    claim TEXT DEFAULT '',
    ingredientendeclaratie TEXT DEFAULT '',
    gewicht_afmeting_tolerantie TEXT DEFAULT '',
    spekdikte_vettrim TEXT DEFAULT '',
    kleur TEXT DEFAULT '',
    snitomschrijving TEXT DEFAULT '[]',
    temperatuur_eis TEXT DEFAULT '',
    tht_dagen_na_slachting TEXT DEFAULT '',
    verpakkingsvorm TEXT DEFAULT '',
    inhoud_per_eenheid TEXT DEFAULT '',
    palletopbouw TEXT DEFAULT '',
    documenteisen TEXT DEFAULT '[]',
    extra_controlepunten TEXT DEFAULT '[]',
    microbiologische_criteria TEXT DEFAULT '[]',
    status TEXT DEFAULT 'concept',
    bron_pdf TEXT DEFAULT '',
    aangemaakt_op TEXT DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS foto (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    specversie_id INTEGER NOT NULL REFERENCES specversie(id),
    type TEXT DEFAULT 'product',
    bestand TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS leverancier (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    naam TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS registratie (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    datum_tijd TEXT NOT NULL,
    artikelnummer TEXT NOT NULL,
    specversie_id INTEGER,
    leverancier TEXT DEFAULT '',
    batch_pakbon TEXT DEFAULT '',
    temperatuur_gemeten REAL,
    tht_slachtdatum TEXT DEFAULT '',
    oordeel_product TEXT DEFAULT '',
    oordeel_verpakking TEXT DEFAULT '',
    oordeel_documenten TEXT DEFAULT '',
    afwijking_omschrijving TEXT DEFAULT '',
    eindoordeel TEXT NOT NULL,
    controleur TEXT DEFAULT '',
    fotos TEXT DEFAULT '[]',
    aangemaakt_op TEXT DEFAULT (datetime('now', 'localtime'))
);
"""

# Velden van specversie die als platte tekst bewerkt worden
SPEC_TEKSTVELDEN = [
    "versienummer", "versiedatum", "herkomst", "claim", "ingredientendeclaratie",
    "gewicht_afmeting_tolerantie", "spekdikte_vettrim", "kleur",
    "temperatuur_eis", "tht_dagen_na_slachting",
    "verpakkingsvorm", "inhoud_per_eenheid", "palletopbouw",
]

# Velden die als JSON-lijst opgeslagen worden
SPEC_LIJSTVELDEN = ["snitomschrijving", "documenteisen", "extra_controlepunten", "microbiologische_criteria"]


def init() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    FOTO_DIR.mkdir(parents=True, exist_ok=True)
    with connect() as con:
        con.executescript(SCHEMA)


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def rij_naar_dict(rij: sqlite3.Row | None) -> dict | None:
    if rij is None:
        return None
    d = dict(rij)
    for veld in SPEC_LIJSTVELDEN + ["fotos"]:
        if veld in d and isinstance(d[veld], str):
            try:
                d[veld] = json.loads(d[veld])
            except (json.JSONDecodeError, TypeError):
                d[veld] = []
    return d
