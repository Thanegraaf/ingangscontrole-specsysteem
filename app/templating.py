"""Gedeelde Jinja2-configuratie."""

from pathlib import Path

from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")

EINDOORDEEL_LABELS = {
    "goedgekeurd": "Goedgekeurd",
    "goedgekeurd_met_opmerking": "Goedgekeurd met opmerking",
    "afgekeurd": "Afgekeurd",
}

DIERSOORT_LABELS = {"rund": "Rund", "varken": "Varken", "overig": "Overig"}

BLOK_LABELS = {
    "product": "Controlepunten product",
    "verpakking": "Verpakking en pallet",
    "documenten": "Documentcontrole",
}

templates.env.globals.update(
    eindoordeel_labels=EINDOORDEEL_LABELS,
    diersoort_labels=DIERSOORT_LABELS,
    blok_labels=BLOK_LABELS,
)
