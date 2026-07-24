"""Routes voor de ingangscontroleur: opzoeken, specweergave, levering registreren."""

from datetime import datetime

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse

from . import db
from .templating import templates

router = APIRouter()


def _artikel_met_actieve_spec(con, artikelnummer: str):
    artikel = con.execute(
        "SELECT * FROM artikel WHERE artikelnummer = ?", (artikelnummer,)
    ).fetchone()
    if artikel is None or artikel["actieve_specversie_id"] is None:
        return None, None, []
    spec = db.rij_naar_dict(con.execute(
        "SELECT * FROM specversie WHERE id = ?", (artikel["actieve_specversie_id"],)
    ).fetchone())
    fotos = [dict(r) for r in con.execute(
        "SELECT * FROM foto WHERE specversie_id = ? ORDER BY id", (spec["id"],)
    ).fetchall()]
    return dict(artikel), spec, fotos


@router.get("/")
def start(request: Request, melding: str = ""):
    return templates.TemplateResponse(request, "start.html", {"melding": melding})


@router.get("/zoek")
def zoek(request: Request, q: str = ""):
    q = q.strip()
    if not q:
        return RedirectResponse("/", status_code=303)
    with db.connect() as con:
        # Exact artikelnummer met actieve spec -> direct naar de specweergave
        exact = con.execute(
            "SELECT artikelnummer, actieve_specversie_id FROM artikel WHERE artikelnummer = ?",
            (q,),
        ).fetchone()
        if exact and exact["actieve_specversie_id"]:
            return RedirectResponse(f"/artikel/{exact['artikelnummer']}", status_code=303)
        resultaten = [dict(r) for r in con.execute(
            """SELECT artikelnummer, interne_artikelnaam, diersoort, actieve_specversie_id
               FROM artikel
               WHERE artikelnummer LIKE ? OR interne_artikelnaam LIKE ?
               ORDER BY artikelnummer""",
            (f"%{q}%", f"%{q}%"),
        ).fetchall()]
    return templates.TemplateResponse(request, "zoekresultaten.html", {"q": q, "resultaten": resultaten})


@router.get("/artikel/{artikelnummer}")
def specweergave(request: Request, artikelnummer: str):
    with db.connect() as con:
        artikel, spec, fotos = _artikel_met_actieve_spec(con, artikelnummer)
    if spec is None:
        return templates.TemplateResponse(
            request, "start.html",
            {"melding": f"Geen actieve specificatie gevonden voor artikel {artikelnummer}."},
        )
    productfotos = [f for f in fotos if f["type"] == "product"]
    palletfotos = [f for f in fotos if f["type"] == "pallet"]
    referentietabellen = [f for f in fotos if f["type"] == "referentietabel"]
    extra = {"product": [], "verpakking": [], "documenten": []}
    for punt in spec.get("extra_controlepunten", []):
        extra.setdefault(punt.get("blok", "product"), []).append(punt.get("tekst", ""))
    return templates.TemplateResponse(request, "spec.html", {
        "artikel": artikel, "spec": spec,
        "productfotos": productfotos, "palletfotos": palletfotos,
        "referentietabellen": referentietabellen, "extra": extra,
    })


@router.get("/artikel/{artikelnummer}/registreren")
def registratieformulier(request: Request, artikelnummer: str, fout: str = ""):
    with db.connect() as con:
        artikel, spec, _ = _artikel_met_actieve_spec(con, artikelnummer)
        leveranciers = [r["naam"] for r in con.execute(
            "SELECT naam FROM leverancier ORDER BY naam"
        ).fetchall()]
    if spec is None:
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse(request, "registreren.html", {
        "artikel": artikel, "spec": spec, "leveranciers": leveranciers,
        "nu": datetime.now().strftime("%Y-%m-%dT%H:%M"), "fout": fout,
    })


@router.post("/artikel/{artikelnummer}/registreren")
def registratie_opslaan(
    request: Request,
    artikelnummer: str,
    datum_tijd: str = Form(...),
    leverancier: str = Form(""),
    batch_pakbon: str = Form(""),
    temperatuur_gemeten: str = Form(""),
    tht_slachtdatum: str = Form(""),
    oordeel_product: str = Form(""),
    oordeel_verpakking: str = Form(""),
    oordeel_documenten: str = Form(""),
    afwijking_omschrijving: str = Form(""),
    eindoordeel: str = Form(""),
    controleur: str = Form(""),
):
    oordelen = (oordeel_product, oordeel_verpakking, oordeel_documenten)
    fout = ""
    if not all(o in ("akkoord", "afwijking") for o in oordelen):
        fout = "Kies bij elk controleblok Akkoord of Afwijking."
    elif "afwijking" in oordelen and not afwijking_omschrijving.strip():
        fout = "Vul een korte omschrijving van de afwijking in."
    elif eindoordeel not in ("goedgekeurd", "goedgekeurd_met_opmerking", "afgekeurd"):
        fout = "Kies een eindoordeel."
    elif not controleur.strip():
        fout = "Vul de naam of initialen van de controleur in."
    if fout:
        return RedirectResponse(
            f"/artikel/{artikelnummer}/registreren?fout={fout}", status_code=303
        )

    with db.connect() as con:
        artikel = con.execute(
            "SELECT actieve_specversie_id FROM artikel WHERE artikelnummer = ?",
            (artikelnummer,),
        ).fetchone()
        specversie_id = artikel["actieve_specversie_id"] if artikel else None
        con.execute(
            """INSERT INTO registratie
               (datum_tijd, artikelnummer, specversie_id, leverancier, batch_pakbon,
                temperatuur_gemeten, tht_slachtdatum, oordeel_product, oordeel_verpakking,
                oordeel_documenten, afwijking_omschrijving, eindoordeel, controleur)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                datum_tijd.replace("T", " "), artikelnummer, specversie_id,
                leverancier.strip(), batch_pakbon.strip(),
                float(temperatuur_gemeten.replace(",", ".")) if temperatuur_gemeten.strip() else None,
                tht_slachtdatum, oordeel_product, oordeel_verpakking, oordeel_documenten,
                afwijking_omschrijving.strip(), eindoordeel, controleur.strip(),
            ),
        )
        con.commit()
    return templates.TemplateResponse(request, "bevestiging.html", {"artikelnummer": artikelnummer})
