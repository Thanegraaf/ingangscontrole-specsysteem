"""Routes voor de beheerder: uploaden, extractie, bewerken, activeren,
leveranciers, registratie-overzicht en Excel-export."""

import json
import re
import shutil
from datetime import datetime

from fastapi import APIRouter, Form, Request, UploadFile
from fastapi.responses import RedirectResponse, StreamingResponse

from . import db, extraction
from .templating import templates

router = APIRouter(prefix="/beheer")


# ---------------------------------------------------------------- dashboard

@router.get("")
def dashboard(request: Request, melding: str = "", fout: str = ""):
    with db.connect() as con:
        artikelen = [dict(r) for r in con.execute(
            """SELECT a.*, s.versienummer AS actieve_versie, s.status AS actieve_status
               FROM artikel a LEFT JOIN specversie s ON s.id = a.actieve_specversie_id
               ORDER BY a.artikelnummer"""
        ).fetchall()]
        concepten = [dict(r) for r in con.execute(
            """SELECT s.id, s.artikelnummer, s.versienummer, s.aangemaakt_op, a.interne_artikelnaam
               FROM specversie s JOIN artikel a ON a.artikelnummer = s.artikelnummer
               WHERE s.status = 'concept' ORDER BY s.aangemaakt_op DESC"""
        ).fetchall()]
    return templates.TemplateResponse(request, "beheer/dashboard.html", {
        "artikelen": artikelen, "concepten": concepten, "melding": melding, "fout": fout,
    })


# ------------------------------------------------------- upload + extractie

@router.post("/upload")
async def upload_pdf(request: Request, pdf: UploadFile):
    naam = re.sub(r"[^A-Za-z0-9_.-]", "_", pdf.filename or "specificatie.pdf")
    tijdstempel = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_pad = db.PDF_DIR / f"{tijdstempel}_{naam}"
    with pdf_pad.open("wb") as f:
        shutil.copyfileobj(pdf.file, f)

    # Foto's uit de PDF halen (lokaal, zonder AI)
    tmp_fotomap = db.FOTO_DIR / f"_tmp_{tijdstempel}"
    try:
        foto_paden = extraction.fotos_uit_pdf(pdf_pad, tmp_fotomap)
    except Exception as e:
        shutil.rmtree(tmp_fotomap, ignore_errors=True)
        return RedirectResponse(f"/beheer?fout=PDF kon niet gelezen worden: {e}", status_code=303)

    # Inhoud via de Claude API omzetten naar het datamodel
    try:
        data = extraction.extraheer_specificatie(pdf_pad, foto_paden)
    except Exception as e:
        shutil.rmtree(tmp_fotomap, ignore_errors=True)
        return RedirectResponse(
            f"/beheer?fout=Extractie via de Claude API mislukt: {e}. "
            "Controleer de ANTHROPIC_API_KEY of maak het artikel handmatig aan.",
            status_code=303,
        )

    artikelnummer = (data.get("artikelnummer") or "").strip() or f"ONBEKEND_{tijdstempel}"
    with db.connect() as con:
        con.execute(
            """INSERT INTO artikel (artikelnummer, interne_artikelnaam, diersoort)
               VALUES (?, ?, ?)
               ON CONFLICT(artikelnummer) DO UPDATE SET
                 interne_artikelnaam = CASE WHEN excluded.interne_artikelnaam != ''
                                            THEN excluded.interne_artikelnaam
                                            ELSE artikel.interne_artikelnaam END""",
            (artikelnummer, data.get("interne_artikelnaam") or "", data.get("diersoort") or "overig"),
        )
        cursor = con.execute(
            """INSERT INTO specversie
               (artikelnummer, versienummer, versiedatum, herkomst, claim,
                ingredientendeclaratie, gewicht_afmeting_tolerantie, spekdikte_vettrim,
                kleur, snitomschrijving, temperatuur_eis, tht_dagen_na_slachting,
                verpakkingsvorm, inhoud_per_eenheid, palletopbouw, documenteisen,
                microbiologische_criteria, status, bron_pdf)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'concept', ?)""",
            (
                artikelnummer,
                data.get("versienummer") or "", data.get("versiedatum") or "",
                data.get("herkomst") or "", data.get("claim") or "",
                data.get("ingredientendeclaratie") or "",
                data.get("gewicht_afmeting_tolerantie") or "",
                data.get("spekdikte_vettrim") or "", data.get("kleur") or "",
                json.dumps(data.get("snitomschrijving") or [], ensure_ascii=False),
                data.get("temperatuur_eis") or "", data.get("tht_dagen_na_slachting") or "",
                data.get("verpakkingsvorm") or "", data.get("inhoud_per_eenheid") or "",
                data.get("palletopbouw") or "",
                json.dumps(data.get("documenteisen") or [], ensure_ascii=False),
                json.dumps(data.get("microbiologische_criteria") or [], ensure_ascii=False),
                f"pdfs/{pdf_pad.name}",
            ),
        )
        spec_id = cursor.lastrowid

        # Foto's definitief opslaan, gekoppeld aan de specversie
        fototypes = {f["afbeelding_nummer"]: f["type"] for f in data.get("fotos") or []}
        doelmap = db.FOTO_DIR / str(spec_id)
        doelmap.mkdir(parents=True, exist_ok=True)
        for i, pad in enumerate(foto_paden, start=1):
            fototype = fototypes.get(i, "product")
            if fototype == "overig":
                continue  # logo's e.d. niet bewaren
            doel = doelmap / pad.name
            shutil.move(str(pad), doel)
            con.execute(
                "INSERT INTO foto (specversie_id, type, bestand) VALUES (?, ?, ?)",
                (spec_id, fototype, f"fotos/{spec_id}/{doel.name}"),
            )
        con.commit()
    shutil.rmtree(tmp_fotomap, ignore_errors=True)
    return RedirectResponse(f"/beheer/spec/{spec_id}", status_code=303)


# ------------------------------------------------- handmatig artikel/versie

@router.post("/artikel/nieuw")
def artikel_nieuw(artikelnummer: str = Form(...), interne_artikelnaam: str = Form(""),
                  diersoort: str = Form("overig")):
    artikelnummer = artikelnummer.strip()
    if not artikelnummer:
        return RedirectResponse("/beheer?fout=Vul een artikelnummer in.", status_code=303)
    with db.connect() as con:
        con.execute(
            "INSERT OR IGNORE INTO artikel (artikelnummer, interne_artikelnaam, diersoort) VALUES (?, ?, ?)",
            (artikelnummer, interne_artikelnaam.strip(), diersoort),
        )
        cursor = con.execute(
            "INSERT INTO specversie (artikelnummer, status) VALUES (?, 'concept')",
            (artikelnummer,),
        )
        con.commit()
        spec_id = cursor.lastrowid
    return RedirectResponse(f"/beheer/spec/{spec_id}", status_code=303)


# ------------------------------------------------------------- bewerkscherm

@router.get("/spec/{spec_id}")
def spec_bewerken(request: Request, spec_id: int, melding: str = ""):
    with db.connect() as con:
        spec = db.rij_naar_dict(con.execute("SELECT * FROM specversie WHERE id = ?", (spec_id,)).fetchone())
        if spec is None:
            return RedirectResponse("/beheer?fout=Specificatie niet gevonden.", status_code=303)
        artikel = dict(con.execute(
            "SELECT * FROM artikel WHERE artikelnummer = ?", (spec["artikelnummer"],)
        ).fetchone())
        fotos = [dict(r) for r in con.execute(
            "SELECT * FROM foto WHERE specversie_id = ? ORDER BY id", (spec_id,)
        ).fetchall()]
    return templates.TemplateResponse(request, "beheer/spec_bewerken.html", {
        "spec": spec, "artikel": artikel, "fotos": fotos, "melding": melding,
    })


@router.post("/spec/{spec_id}")
async def spec_opslaan(request: Request, spec_id: int):
    form = await request.form()
    with db.connect() as con:
        spec = con.execute("SELECT * FROM specversie WHERE id = ?", (spec_id,)).fetchone()
        if spec is None:
            return RedirectResponse("/beheer?fout=Specificatie niet gevonden.", status_code=303)

        # Artikelgegevens
        con.execute(
            "UPDATE artikel SET interne_artikelnaam = ?, diersoort = ? WHERE artikelnummer = ?",
            (form.get("interne_artikelnaam", "").strip(), form.get("diersoort", "overig"),
             spec["artikelnummer"]),
        )

        # Tekstvelden
        waarden = {veld: form.get(veld, "").strip() for veld in db.SPEC_TEKSTVELDEN}

        # Lijstvelden: één regel per item
        snit = [r.strip() for r in form.get("snitomschrijving", "").splitlines() if r.strip()]
        documenteisen = [r.strip() for r in form.get("documenteisen", "").splitlines() if r.strip()]

        # Microbiologische criteria: regels met | als scheiding
        micro = []
        for regel in form.get("microbiologische_criteria", "").splitlines():
            if not regel.strip():
                continue
            delen = [d.strip() for d in regel.split("|")]
            delen += [""] * (4 - len(delen))
            micro.append({"analyse": delen[0], "richtwaarde": delen[1],
                          "uiterste_waarde": delen[2], "eenheid": delen[3]})

        # Extra controlepunten: parallelle formvelden
        extra = []
        for blok, tekst in zip(form.getlist("extra_blok"), form.getlist("extra_tekst")):
            if tekst.strip():
                extra.append({"blok": blok, "tekst": tekst.strip()})

        con.execute(
            """UPDATE specversie SET
               versienummer=?, versiedatum=?, herkomst=?, claim=?, ingredientendeclaratie=?,
               gewicht_afmeting_tolerantie=?, spekdikte_vettrim=?, kleur=?,
               temperatuur_eis=?, tht_dagen_na_slachting=?, verpakkingsvorm=?,
               inhoud_per_eenheid=?, palletopbouw=?,
               snitomschrijving=?, documenteisen=?, microbiologische_criteria=?, extra_controlepunten=?
               WHERE id=?""",
            (
                waarden["versienummer"], waarden["versiedatum"], waarden["herkomst"],
                waarden["claim"], waarden["ingredientendeclaratie"],
                waarden["gewicht_afmeting_tolerantie"], waarden["spekdikte_vettrim"],
                waarden["kleur"], waarden["temperatuur_eis"], waarden["tht_dagen_na_slachting"],
                waarden["verpakkingsvorm"], waarden["inhoud_per_eenheid"], waarden["palletopbouw"],
                json.dumps(snit, ensure_ascii=False),
                json.dumps(documenteisen, ensure_ascii=False),
                json.dumps(micro, ensure_ascii=False),
                json.dumps(extra, ensure_ascii=False),
                spec_id,
            ),
        )

        # Fototypes bijwerken / foto's verwijderen
        for foto in con.execute("SELECT id FROM foto WHERE specversie_id = ?", (spec_id,)).fetchall():
            fid = foto["id"]
            if form.get(f"foto_verwijderen_{fid}"):
                rij = con.execute("SELECT bestand FROM foto WHERE id = ?", (fid,)).fetchone()
                (db.DATA_DIR / rij["bestand"]).unlink(missing_ok=True)
                con.execute("DELETE FROM foto WHERE id = ?", (fid,))
            else:
                nieuw_type = form.get(f"foto_type_{fid}")
                if nieuw_type in ("product", "pallet", "referentietabel"):
                    con.execute("UPDATE foto SET type = ? WHERE id = ?", (nieuw_type, fid))
        con.commit()

    if form.get("actie") == "activeren":
        return _activeren(spec_id)
    return RedirectResponse(f"/beheer/spec/{spec_id}?melding=Opgeslagen.", status_code=303)


def _activeren(spec_id: int):
    with db.connect() as con:
        spec = con.execute("SELECT artikelnummer FROM specversie WHERE id = ?", (spec_id,)).fetchone()
        # Oude actieve versie archiveren; registraties blijven ernaar verwijzen
        con.execute(
            """UPDATE specversie SET status = 'gearchiveerd'
               WHERE artikelnummer = ? AND status = 'actief' AND id != ?""",
            (spec["artikelnummer"], spec_id),
        )
        con.execute("UPDATE specversie SET status = 'actief' WHERE id = ?", (spec_id,))
        con.execute(
            "UPDATE artikel SET actieve_specversie_id = ? WHERE artikelnummer = ?",
            (spec_id, spec["artikelnummer"]),
        )
        con.commit()
    return RedirectResponse(f"/beheer/spec/{spec_id}?melding=Specificatie is nu actief.", status_code=303)


@router.post("/spec/{spec_id}/activeren")
def spec_activeren(spec_id: int):
    return _activeren(spec_id)


# ------------------------------------------------------------- leveranciers

@router.get("/leveranciers")
def leveranciers(request: Request):
    with db.connect() as con:
        rijen = [dict(r) for r in con.execute("SELECT * FROM leverancier ORDER BY naam").fetchall()]
    return templates.TemplateResponse(request, "beheer/leveranciers.html", {"leveranciers": rijen})


@router.post("/leveranciers")
def leverancier_toevoegen(naam: str = Form(...)):
    naam = naam.strip()
    if naam:
        with db.connect() as con:
            con.execute("INSERT OR IGNORE INTO leverancier (naam) VALUES (?)", (naam,))
            con.commit()
    return RedirectResponse("/beheer/leveranciers", status_code=303)


@router.post("/leveranciers/{leverancier_id}/verwijderen")
def leverancier_verwijderen(leverancier_id: int):
    with db.connect() as con:
        con.execute("DELETE FROM leverancier WHERE id = ?", (leverancier_id,))
        con.commit()
    return RedirectResponse("/beheer/leveranciers", status_code=303)


# ------------------------------------------------- registraties + export

def _registratie_filter(van: str, tot: str, artikelnummer: str, leverancier: str, eindoordeel: str):
    where, params = [], []
    if van:
        where.append("date(datum_tijd) >= ?"); params.append(van)
    if tot:
        where.append("date(datum_tijd) <= ?"); params.append(tot)
    if artikelnummer:
        where.append("artikelnummer = ?"); params.append(artikelnummer)
    if leverancier:
        where.append("leverancier = ?"); params.append(leverancier)
    if eindoordeel:
        where.append("eindoordeel = ?"); params.append(eindoordeel)
    return ("WHERE " + " AND ".join(where)) if where else "", params


@router.get("/registraties")
def registraties(request: Request, van: str = "", tot: str = "", artikelnummer: str = "",
                 leverancier: str = "", eindoordeel: str = ""):
    where, params = _registratie_filter(van, tot, artikelnummer, leverancier, eindoordeel)
    with db.connect() as con:
        rijen = [dict(r) for r in con.execute(
            f"""SELECT r.*, s.versienummer FROM registratie r
                LEFT JOIN specversie s ON s.id = r.specversie_id
                {where} ORDER BY r.datum_tijd DESC""", params
        ).fetchall()]
        leveranciers = [r["naam"] for r in con.execute("SELECT naam FROM leverancier ORDER BY naam")]
        artikelen = [r["artikelnummer"] for r in con.execute("SELECT artikelnummer FROM artikel ORDER BY artikelnummer")]

    totaal = len(rijen)
    afwijkingen = sum(
        1 for r in rijen
        if "afwijking" in (r["oordeel_product"], r["oordeel_verpakking"], r["oordeel_documenten"])
    )
    # Afkeurpercentage per leverancier over de gekozen periode
    per_leverancier = {}
    for r in rijen:
        naam = r["leverancier"] or "(onbekend)"
        stat = per_leverancier.setdefault(naam, {"totaal": 0, "afgekeurd": 0})
        stat["totaal"] += 1
        if r["eindoordeel"] == "afgekeurd":
            stat["afgekeurd"] += 1
    for stat in per_leverancier.values():
        stat["percentage"] = round(100 * stat["afgekeurd"] / stat["totaal"], 1) if stat["totaal"] else 0.0

    return templates.TemplateResponse(request, "beheer/registraties.html", {
        "rijen": rijen, "leveranciers": leveranciers, "artikelen": artikelen,
        "filters": {"van": van, "tot": tot, "artikelnummer": artikelnummer,
                    "leverancier": leverancier, "eindoordeel": eindoordeel},
        "totaal": totaal, "afwijkingen": afwijkingen,
        "per_leverancier": dict(sorted(per_leverancier.items())),
    })


@router.get("/registraties/export")
def registraties_export(van: str = "", tot: str = "", artikelnummer: str = "",
                        leverancier: str = "", eindoordeel: str = ""):
    from .export import registraties_naar_xlsx
    where, params = _registratie_filter(van, tot, artikelnummer, leverancier, eindoordeel)
    with db.connect() as con:
        rijen = [dict(r) for r in con.execute(
            f"""SELECT r.*, s.versienummer, a.interne_artikelnaam
                FROM registratie r
                LEFT JOIN specversie s ON s.id = r.specversie_id
                LEFT JOIN artikel a ON a.artikelnummer = r.artikelnummer
                {where} ORDER BY r.datum_tijd""", params
        ).fetchall()]
    buffer = registraties_naar_xlsx(rijen)
    bestandsnaam = f"registraties_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{bestandsnaam}"'},
    )
