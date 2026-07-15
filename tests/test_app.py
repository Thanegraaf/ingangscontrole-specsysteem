"""Smoke-tests: handmatige specflow, registratie, overzicht en export.

De Claude API wordt hier niet aangeroepen; de upload-extractieflow wordt
apart getest met de voorbeeld-PDF's (vereist ANTHROPIC_API_KEY).
"""

import os
import tempfile

os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="ingangscontrole_test_")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app import db  # noqa: E402

client = TestClient(app)


def _maak_actieve_spec(artikelnummer="30135"):
    r = client.post("/beheer/artikel/nieuw", data={
        "artikelnummer": artikelnummer,
        "interne_artikelnaam": "Blk 2* Carpacciomix PAD",
        "diersoort": "rund",
    }, follow_redirects=False)
    spec_id = int(r.headers["location"].rstrip("/").split("/")[-1])
    client.post(f"/beheer/spec/{spec_id}", data={
        "interne_artikelnaam": "Blk 2* Carpacciomix PAD",
        "diersoort": "rund",
        "versienummer": "1",
        "versiedatum": "3-2-2023",
        "herkomst": "NL-BE-FR-DE",
        "claim": "Beter Leven 2*",
        "ingredientendeclaratie": "100% rundvlees",
        "gewicht_afmeting_tolerantie": "",
        "spekdikte_vettrim": "",
        "kleur": "Friseigen kleur rood/donkerrood",
        "temperatuur_eis": "< 5 °C",
        "tht_dagen_na_slachting": "Niet ouder dan 14 dagen na slachting",
        "verpakkingsvorm": "Vacuüm ca. 10 kg per zak, in schone krat",
        "inhoud_per_eenheid": "Max. 22 kg per krat",
        "palletopbouw": "E2 kratten, max 8 hoog, 32 kratten op H1 pallet",
        "snitomschrijving": "Vast deel, dikke-dunne plaat\nGeheel rondom gevliesd",
        "documenteisen": "EG-vermelding per krat of pallet\nBLK-vermeldingen op label, pakbon en factuur",
        "microbiologische_criteria": "E. coli | 100 | 1.000 | kve/gr.",
        "extra_blok": ["product"],
        "extra_tekst": ["Extra check: geen vriesbrand"],
        "actie": "activeren",
    })
    return spec_id


def test_startscherm():
    r = client.get("/")
    assert r.status_code == 200
    assert "Artikel opzoeken" in r.text


def test_spec_aanmaken_en_weergeven():
    _maak_actieve_spec()
    r = client.get("/artikel/30135")
    assert r.status_code == 200
    assert "Carpacciomix" in r.text
    assert "Productidentificatie" in r.text
    assert "Vast deel" in r.text
    assert "Extra check: geen vriesbrand" in r.text
    assert "E. coli" in r.text


def test_zoeken_redirect_bij_exact_nummer():
    r = client.get("/zoek", params={"q": "30135"}, follow_redirects=False)
    assert r.status_code == 303
    assert r.headers["location"] == "/artikel/30135"


def test_zoeken_op_naam():
    r = client.get("/zoek", params={"q": "carpaccio"})
    assert "30135" in r.text


def test_registratie_validatie_en_opslaan():
    client.post("/beheer/leveranciers", data={"naam": "Vion"})

    # Zonder oordelen -> terug met foutmelding
    r = client.post("/artikel/30135/registreren", data={
        "datum_tijd": "2026-07-15T10:00",
        "eindoordeel": "goedgekeurd",
        "controleur": "TH",
    }, follow_redirects=False)
    assert "fout=" in r.headers["location"]

    # Afwijking zonder omschrijving -> fout
    r = client.post("/artikel/30135/registreren", data={
        "datum_tijd": "2026-07-15T10:00",
        "oordeel_product": "afwijking",
        "oordeel_verpakking": "akkoord",
        "oordeel_documenten": "akkoord",
        "eindoordeel": "afgekeurd",
        "controleur": "TH",
    }, follow_redirects=False)
    assert "fout=" in r.headers["location"]

    # Volledige registratie
    r = client.post("/artikel/30135/registreren", data={
        "datum_tijd": "2026-07-15T10:00",
        "leverancier": "Vion",
        "batch_pakbon": "PB-12345",
        "temperatuur_gemeten": "3,2",
        "tht_slachtdatum": "2026-07-20",
        "oordeel_product": "akkoord",
        "oordeel_verpakking": "akkoord",
        "oordeel_documenten": "afwijking",
        "afwijking_omschrijving": "EG-nummer ontbreekt op pakbon",
        "eindoordeel": "goedgekeurd_met_opmerking",
        "controleur": "TH",
    })
    assert r.status_code == 200
    assert "Registratie opgeslagen" in r.text

    with db.connect() as con:
        rij = con.execute("SELECT * FROM registratie ORDER BY id DESC").fetchone()
    assert rij["temperatuur_gemeten"] == 3.2
    assert rij["specversie_id"] is not None


def test_overzicht_en_statistieken():
    r = client.get("/beheer/registraties")
    assert r.status_code == 200
    assert "Vion" in r.text


def test_export_xlsx():
    r = client.get("/beheer/registraties/export")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("application/vnd.openxmlformats")
    assert len(r.content) > 1000


def test_nieuwe_versie_archiveert_oude():
    oud_id = None
    with db.connect() as con:
        oud_id = con.execute(
            "SELECT actieve_specversie_id FROM artikel WHERE artikelnummer = '30135'"
        ).fetchone()[0]
    nieuw_id = _maak_actieve_spec("30135")
    assert nieuw_id != oud_id
    with db.connect() as con:
        oud = con.execute("SELECT status FROM specversie WHERE id = ?", (oud_id,)).fetchone()
        actief = con.execute(
            "SELECT actieve_specversie_id FROM artikel WHERE artikelnummer = '30135'"
        ).fetchone()[0]
    assert oud["status"] == "gearchiveerd"
    assert actief == nieuw_id
    # Oude registratie blijft naar de oude versie verwijzen
    with db.connect() as con:
        rij = con.execute("SELECT specversie_id FROM registratie ORDER BY id DESC").fetchone()
    assert rij["specversie_id"] == oud_id


def test_fotos_uit_pdf():
    from pathlib import Path
    from app.extraction import fotos_uit_pdf

    voorbeeld = Path(__file__).parent.parent / "examples" / "30135_carpacciomix_v1.pdf"
    doel = Path(os.environ["DATA_DIR"]) / "test_fotos"
    paden = fotos_uit_pdf(voorbeeld, doel)
    assert len(paden) >= 4  # de eenpager bevat 4+ productfoto's
    assert all(p.exists() for p in paden)
