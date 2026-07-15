// Supabase Edge Function: veilige AI-extractie van specificatie-PDF's.
//
// Waarom een serverfunctie? De Claude API-sleutel mag NIET in het HTML-bestand
// staan (iedereen die het bestand opent kan hem dan lezen). Deze functie draait
// bij Supabase, bewaart de sleutel als secret en is de enige die Claude aanroept.
//
// Installeren zonder iets op je computer te downloaden:
//   1. Supabase → Edge Functions → "Deploy a new function" → naam: extract
//   2. Plak deze code in de online editor.
//   3. Supabase → Project Settings → Edge Functions → Secrets:
//        ANTHROPIC_API_KEY = sk-ant-...
//   4. Zet de functie-URL in index.html bij CONFIG.EXTRACT_ENDPOINT, bv:
//        https://<project>.functions.supabase.co/extract
//
// De browser stuurt: { pdf_base64: "...", images: ["data:image/jpeg;base64,..."] }
// De functie geeft terug: het gestructureerde JSON-datamodel.

const MODEL = "claude-opus-4-8";

const SYSTEM_PROMPT = `Je bent een data-extractiesysteem voor Dutch Grill Specialties (DGS).
Je leest productspecificaties voor vlees grondstoffen (PDF) en zet de inhoud om
naar een vast JSON-schema voor de ingangscontrole op de afdeling Ontvangst Vers.

Regels:
- De specificaties bestaan in verschillende formaten. Interpreteer de inhoud, gebruik geen vaste posities.
- Neem tekst zo letterlijk mogelijk over, in het Nederlands. Verzin niets: ontbrekende informatie wordt null of een lege lijst.
- artikelnummer: het interne artikelnummer (bijvoorbeeld "30135").
- diersoort: "rund", "varken" of "overig".
- snitomschrijving: elke eis over de snit, het product, kleur- en kwaliteitseisen als aparte regel.
- gewicht_afmeting_tolerantie, spekdikte_vettrim, kleur, temperatuur_eis, tht_dagen_na_slachting: korte tekst indien aanwezig.
- verpakkingsvorm, inhoud_per_eenheid, palletopbouw: verpakkings- en palleteisen.
- documenteisen: EG-nummer, traceability, batch/pakbon, verplichte BLK-vermeldingen, datum-vermelding, wetgeving. Elke eis apart.
- microbiologische_criteria: alleen als het document een tabel met microbiologische criteria bevat.
- fotos: voor elke meegestuurde genummerde afbeelding het type: "product", "pallet", "referentietabel" of "overig".
Antwoord uitsluitend met JSON volgens het schema.`;

const JSON_SCHEMA = {
  type: "object",
  properties: {
    artikelnummer: { type: ["string", "null"] },
    interne_artikelnaam: { type: ["string", "null"] },
    diersoort: { type: ["string", "null"], enum: ["rund", "varken", "overig", null] },
    versienummer: { type: ["string", "null"] },
    versiedatum: { type: ["string", "null"] },
    herkomst: { type: ["string", "null"] },
    claim: { type: ["string", "null"] },
    ingredientendeclaratie: { type: ["string", "null"] },
    gewicht_afmeting_tolerantie: { type: ["string", "null"] },
    spekdikte_vettrim: { type: ["string", "null"] },
    kleur: { type: ["string", "null"] },
    snitomschrijving: { type: "array", items: { type: "string" } },
    temperatuur_eis: { type: ["string", "null"] },
    tht_dagen_na_slachting: { type: ["string", "null"] },
    verpakkingsvorm: { type: ["string", "null"] },
    inhoud_per_eenheid: { type: ["string", "null"] },
    palletopbouw: { type: ["string", "null"] },
    documenteisen: { type: "array", items: { type: "string" } },
    microbiologische_criteria: {
      type: "array",
      items: {
        type: "object",
        properties: {
          analyse: { type: "string" },
          richtwaarde: { type: ["string", "null"] },
          uiterste_waarde: { type: ["string", "null"] },
          eenheid: { type: ["string", "null"] },
        },
        required: ["analyse", "richtwaarde", "uiterste_waarde", "eenheid"],
        additionalProperties: false,
      },
    },
    fotos: {
      type: "array",
      items: {
        type: "object",
        properties: {
          afbeelding_nummer: { type: "integer" },
          type: { type: "string", enum: ["product", "pallet", "referentietabel", "overig"] },
        },
        required: ["afbeelding_nummer", "type"],
        additionalProperties: false,
      },
    },
  },
  required: [
    "artikelnummer", "interne_artikelnaam", "diersoort", "versienummer", "versiedatum",
    "herkomst", "claim", "ingredientendeclaratie", "gewicht_afmeting_tolerantie",
    "spekdikte_vettrim", "kleur", "snitomschrijving", "temperatuur_eis", "tht_dagen_na_slachting",
    "verpakkingsvorm", "inhoud_per_eenheid", "palletopbouw", "documenteisen",
    "microbiologische_criteria", "fotos",
  ],
  additionalProperties: false,
};

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  try {
    const { pdf_base64, images = [] } = await req.json();
    if (!pdf_base64) throw new Error("pdf_base64 ontbreekt");

    const content: unknown[] = [
      { type: "document", source: { type: "base64", media_type: "application/pdf", data: pdf_base64 } },
    ];
    images.forEach((dataUrl: string, i: number) => {
      const komma = dataUrl.indexOf(",");
      const data = komma >= 0 ? dataUrl.slice(komma + 1) : dataUrl;
      content.push({ type: "text", text: `Afbeelding ${i + 1}:` });
      content.push({ type: "image", source: { type: "base64", media_type: "image/jpeg", data } });
    });
    content.push({
      type: "text",
      text: `Extraheer de productspecificatie volgens het schema. Er zijn ${images.length} genummerde afbeeldingen meegestuurd; bepaal per afbeelding het type.`,
    });

    const resp = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: {
        "content-type": "application/json",
        "x-api-key": Deno.env.get("ANTHROPIC_API_KEY") ?? "",
        "anthropic-version": "2023-06-01",
      },
      body: JSON.stringify({
        model: MODEL,
        max_tokens: 16000,
        system: SYSTEM_PROMPT,
        output_config: { format: { type: "json_schema", schema: JSON_SCHEMA } },
        messages: [{ role: "user", content }],
      }),
    });

    if (!resp.ok) {
      const tekst = await resp.text();
      return new Response(JSON.stringify({ error: "Claude API-fout", detail: tekst }), {
        status: 502, headers: { ...CORS, "content-type": "application/json" },
      });
    }

    const body = await resp.json();
    const tekstblok = (body.content || []).find((b: { type: string }) => b.type === "text");
    const data = JSON.parse(tekstblok.text);
    return new Response(JSON.stringify(data), { headers: { ...CORS, "content-type": "application/json" } });
  } catch (e) {
    return new Response(JSON.stringify({ error: String((e as Error).message) }), {
      status: 400, headers: { ...CORS, "content-type": "application/json" },
    });
  }
});
