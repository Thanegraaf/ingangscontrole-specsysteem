"""PDF-extractie: foto's uit de PDF halen en de inhoud via de Claude API
omzetten naar het gestructureerde datamodel.

De extractie is formaat-onafhankelijk: de volledige PDF gaat als document naar
Claude, samen met de losse foto's (genummerd) zodat Claude per foto het type
kan bepalen. De output wordt afgedwongen met een JSON-schema
(structured outputs, output_config.format).
"""

import base64
import os
from pathlib import Path

import fitz  # PyMuPDF

MODEL = os.environ.get("EXTRACTIE_MODEL", "claude-opus-4-8")

# Afbeeldingen kleiner dan dit worden overgeslagen: iconen, kleine logo's e.d.
# Grotere logo's glippen hier doorheen, maar worden door de AI als "overig"
# geclassificeerd en niet bewaard.
MIN_AFMETING = 60      # kortste zijde in pixels
MIN_OPPERVLAK = 20000  # breedte x hoogte in pixels

SYSTEM_PROMPT = """Je bent een data-extractiesysteem voor Dutch Grill Specialties (DGS).
Je leest productspecificaties voor vlees grondstoffen (PDF) en zet de inhoud om
naar een vast JSON-schema voor de ingangscontrole op de afdeling Ontvangst Vers.

Regels:
- De specificaties bestaan in verschillende formaten (eenpagers met fotoraster en
  genummerde blokken, oudere meerpagina-formaten met secties). Interpreteer de
  inhoud, gebruik geen vaste posities.
- Neem tekst zo letterlijk mogelijk over, in het Nederlands. Verzin niets:
  ontbrekende informatie wordt null of een lege lijst.
- artikelnummer: het interne artikelnummer (bijvoorbeeld "30135").
- diersoort: "rund", "varken" of "overig", afgeleid van de inhoud.
- versienummer en versiedatum: zoals vermeld op het document.
- snitomschrijving: elke regel/eis over de snit, het product zelf, kleur- en
  kwaliteitseisen als aparte regel in de lijst.
- gewicht_afmeting_tolerantie: gewicht of afmetingen met tolerantie, als korte tekst.
- spekdikte_vettrim: eisen over spekdikte of vettrim, indien aanwezig.
- kleur: samenvatting van de kleureis (inclusief verwijzing naar referentietabellen indien genoemd).
- temperatuur_eis: temperatuureis bij ontvangst.
- tht_dagen_na_slachting: THT-eis of maximaal aantal dagen na slachting.
- verpakkingsvorm: vacuüm, krat, kratzak wel/niet toegestaan, e.d.
- inhoud_per_eenheid: stuks of maximaal gewicht per krat/eenheid.
- palletopbouw: kratten hoog, kratten per H1 pallet, pallet gesloten, mixpallet-regels.
- documenteisen: eisen over EG-nummer, traceability, batch/pakbon, verplichte
  BLK-vermeldingen op label, pakbon en factuur, slacht-/productiedatum-vermelding,
  aanleveren op afgesproken datum/tijd, wetgeving. Elke eis als aparte regel.
- microbiologische_criteria: alleen als het document een tabel met microbiologische
  criteria bevat.
- fotos: voor elke meegestuurde, genummerde afbeelding het type:
  "product" (foto van het vlees), "pallet" (foto van pallet/kratten),
  "referentietabel" (marmerings- of kleurreferentietabel), of "overig"
  (logo's, handtekeningen, niet relevant).
Antwoord uitsluitend met JSON volgens het schema."""

JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "artikelnummer": {"type": ["string", "null"]},
        "interne_artikelnaam": {"type": ["string", "null"]},
        "diersoort": {"type": ["string", "null"], "enum": ["rund", "varken", "overig", None]},
        "versienummer": {"type": ["string", "null"]},
        "versiedatum": {"type": ["string", "null"]},
        "herkomst": {"type": ["string", "null"]},
        "claim": {"type": ["string", "null"]},
        "ingredientendeclaratie": {"type": ["string", "null"]},
        "gewicht_afmeting_tolerantie": {"type": ["string", "null"]},
        "spekdikte_vettrim": {"type": ["string", "null"]},
        "kleur": {"type": ["string", "null"]},
        "snitomschrijving": {"type": "array", "items": {"type": "string"}},
        "temperatuur_eis": {"type": ["string", "null"]},
        "tht_dagen_na_slachting": {"type": ["string", "null"]},
        "verpakkingsvorm": {"type": ["string", "null"]},
        "inhoud_per_eenheid": {"type": ["string", "null"]},
        "palletopbouw": {"type": ["string", "null"]},
        "documenteisen": {"type": "array", "items": {"type": "string"}},
        "microbiologische_criteria": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "analyse": {"type": "string"},
                    "richtwaarde": {"type": ["string", "null"]},
                    "uiterste_waarde": {"type": ["string", "null"]},
                    "eenheid": {"type": ["string", "null"]},
                },
                "required": ["analyse", "richtwaarde", "uiterste_waarde", "eenheid"],
                "additionalProperties": False,
            },
        },
        "fotos": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "afbeelding_nummer": {"type": "integer"},
                    "type": {"type": "string", "enum": ["product", "pallet", "referentietabel", "overig"]},
                },
                "required": ["afbeelding_nummer", "type"],
                "additionalProperties": False,
            },
        },
    },
    "required": [
        "artikelnummer", "interne_artikelnaam", "diersoort", "versienummer",
        "versiedatum", "herkomst", "claim", "ingredientendeclaratie",
        "gewicht_afmeting_tolerantie", "spekdikte_vettrim", "kleur",
        "snitomschrijving", "temperatuur_eis", "tht_dagen_na_slachting",
        "verpakkingsvorm", "inhoud_per_eenheid", "palletopbouw",
        "documenteisen", "microbiologische_criteria", "fotos",
    ],
    "additionalProperties": False,
}


def fotos_uit_pdf(pdf_pad: Path, doel_map: Path) -> list[Path]:
    """Haal ingesloten afbeeldingen uit de PDF en sla ze op als PNG.

    Kleine afbeeldingen (logo's, iconen) worden overgeslagen. Geeft de
    bestandspaden terug in documentvolgorde.
    """
    doel_map.mkdir(parents=True, exist_ok=True)
    paden: list[Path] = []
    gezien: set[int] = set()
    with fitz.open(pdf_pad) as doc:
        for pagina in doc:
            for info in pagina.get_images(full=True):
                xref = info[0]
                if xref in gezien:
                    continue
                gezien.add(xref)
                pix = fitz.Pixmap(doc, xref)
                if min(pix.width, pix.height) < MIN_AFMETING or pix.width * pix.height < MIN_OPPERVLAK:
                    continue
                if pix.colorspace and pix.colorspace.n > 3:  # CMYK e.d. -> RGB
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                pad = doel_map / f"foto_{len(paden) + 1}.png"
                pix.save(pad)
                paden.append(pad)
    return paden


def extraheer_specificatie(pdf_pad: Path, foto_paden: list[Path]) -> dict:
    """Stuur de PDF plus genummerde foto's naar de Claude API en geef het
    gestructureerde resultaat terug als dict.
    """
    import anthropic

    client = anthropic.Anthropic()

    content: list[dict] = [
        {
            "type": "document",
            "source": {
                "type": "base64",
                "media_type": "application/pdf",
                "data": base64.standard_b64encode(pdf_pad.read_bytes()).decode(),
            },
        },
    ]
    for i, pad in enumerate(foto_paden, start=1):
        content.append({"type": "text", "text": f"Afbeelding {i}:"})
        content.append({
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": "image/png",
                "data": base64.standard_b64encode(pad.read_bytes()).decode(),
            },
        })
    content.append({
        "type": "text",
        "text": (
            "Extraheer de productspecificatie uit deze PDF volgens het schema. "
            f"Er zijn {len(foto_paden)} losse afbeeldingen meegestuurd (genummerd); "
            "bepaal per afbeelding het type."
        ),
    })

    with client.messages.stream(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM_PROMPT,
        output_config={"format": {"type": "json_schema", "schema": JSON_SCHEMA}},
        messages=[{"role": "user", "content": content}],
    ) as stream:
        response = stream.get_final_message()

    import json
    tekst = next(b.text for b in response.content if b.type == "text")
    return json.loads(tekst)
