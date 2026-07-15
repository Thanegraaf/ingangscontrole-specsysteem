"""Excel-export van registraties: platte kolommen, geschikt voor draaitabellen."""

import io

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

KOLOMMEN = [
    ("Datum en tijd", "datum_tijd"),
    ("Artikelnummer", "artikelnummer"),
    ("Artikelnaam", "interne_artikelnaam"),
    ("Specversie", "versienummer"),
    ("Leverancier", "leverancier"),
    ("Batch / pakbon", "batch_pakbon"),
    ("Temperatuur (°C)", "temperatuur_gemeten"),
    ("THT / slachtdatum", "tht_slachtdatum"),
    ("Oordeel product", "oordeel_product"),
    ("Oordeel verpakking", "oordeel_verpakking"),
    ("Oordeel documenten", "oordeel_documenten"),
    ("Omschrijving afwijking", "afwijking_omschrijving"),
    ("Eindoordeel", "eindoordeel"),
    ("Controleur", "controleur"),
]

OORDEEL_LABELS = {
    "akkoord": "Akkoord",
    "afwijking": "Afwijking",
    "goedgekeurd": "Goedgekeurd",
    "goedgekeurd_met_opmerking": "Goedgekeurd met opmerking",
    "afgekeurd": "Afgekeurd",
}


def registraties_naar_xlsx(rijen: list[dict]) -> io.BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = "Registraties"

    kop_fill = PatternFill("solid", fgColor="375623")
    kop_font = Font(bold=True, color="FFFFFF")
    for kolom, (label, _) in enumerate(KOLOMMEN, start=1):
        cel = ws.cell(row=1, column=kolom, value=label)
        cel.fill = kop_fill
        cel.font = kop_font

    for rijnr, rij in enumerate(rijen, start=2):
        for kolom, (_, veld) in enumerate(KOLOMMEN, start=1):
            waarde = rij.get(veld)
            if isinstance(waarde, str):
                waarde = OORDEEL_LABELS.get(waarde, waarde)
            ws.cell(row=rijnr, column=kolom, value=waarde)

    for kolom, (label, _) in enumerate(KOLOMMEN, start=1):
        ws.column_dimensions[ws.cell(row=1, column=kolom).column_letter].width = max(14, len(label) + 4)
    ws.freeze_panes = "A2"

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
