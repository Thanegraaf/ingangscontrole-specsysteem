const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
  BorderStyle, ShadingType, LevelFormat, Table, TableRow, TableCell, WidthType,
} = require("docx");

// Huisstijl DGS
const GROEN = "375623";
const KORAAL = "E8654A";
const CREME = "F5EFE6";
const GRIJS = "55604A";

const FONT = "Segoe UI";

function titel(tekst, sub) {
  return [
    new Paragraph({
      shading: { type: ShadingType.CLEAR, fill: GROEN },
      spacing: { before: 0, after: 0 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 24, color: KORAAL } },
      children: [ new TextRun({ text: tekst, bold: true, allCaps: true, color: "FFFFFF", size: 44, font: FONT }) ],
    }),
    new Paragraph({
      shading: { type: ShadingType.CLEAR, fill: GROEN },
      spacing: { before: 0, after: 240 },
      children: [ new TextRun({ text: sub, color: KORAAL, bold: true, size: 24, font: FONT, allCaps: true }) ],
    }),
  ];
}

function h1(tekst) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 320, after: 120 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 12, color: KORAAL } },
    children: [ new TextRun({ text: tekst, bold: true, allCaps: true, color: GROEN, size: 30, font: FONT }) ],
  });
}

function chip(tekst) {
  return new Paragraph({
    spacing: { before: 240, after: 140 },
    shading: { type: ShadingType.CLEAR, fill: KORAAL },
    children: [ new TextRun({ text: "  " + tekst + "  ", bold: true, allCaps: true, color: "FFFFFF", size: 24, font: FONT }) ],
  });
}

function h2(tekst) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    spacing: { before: 200, after: 60 },
    children: [ new TextRun({ text: tekst, bold: true, color: KORAAL, size: 24, font: FONT }) ],
  });
}

function p(runs) {
  const kinderen = Array.isArray(runs) ? runs : [ new TextRun({ text: runs, size: 22, font: FONT, color: "26301C" }) ];
  return new Paragraph({ spacing: { after: 120, line: 276 }, children: kinderen });
}
function t(text, opts = {}) { return new TextRun({ text, size: 22, font: FONT, color: "26301C", ...opts }); }

function bullet(runs, level = 0) {
  const kinderen = Array.isArray(runs) ? runs : [ t(runs) ];
  return new Paragraph({ numbering: { reference: "opsomming", level }, spacing: { after: 60, line: 264 }, children: kinderen });
}
function nummer(runs) {
  const kinderen = Array.isArray(runs) ? runs : [ t(runs) ];
  return new Paragraph({ numbering: { reference: "stappen", level: 0 }, spacing: { after: 60, line: 264 }, children: kinderen });
}

// Snel-tabel
function cel(text, opts = {}) {
  return new TableCell({
    width: { size: opts.w, type: WidthType.DXA },
    shading: opts.head ? { type: ShadingType.CLEAR, fill: GROEN } : (opts.alt ? { type: ShadingType.CLEAR, fill: CREME } : undefined),
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: [ new Paragraph({ children: [ new TextRun({ text, bold: !!opts.head, color: opts.head ? "FFFFFF" : "26301C", size: 20, font: FONT }) ] }) ],
  });
}
function rij(cells) { return new TableRow({ children: cells }); }

const doc = new Document({
  creator: "Dutch Grill Specialties",
  title: "Handleiding Ingangscontrole",
  numbering: {
    config: [
      { reference: "opsomming", levels: [
        { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { run: { color: KORAAL }, paragraph: { indent: { left: 360, hanging: 220 } } } },
        { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { run: { color: KORAAL }, paragraph: { indent: { left: 720, hanging: 220 } } } },
      ]},
      { reference: "stappen", levels: [
        { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { run: { bold: true, color: GROEN }, paragraph: { indent: { left: 360, hanging: 260 } } } },
      ]},
    ],
  },
  styles: {
    default: { document: { run: { font: FONT, size: 22, color: "26301C" } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT } },
    ],
  },
  sections: [{
    properties: { page: { margin: { top: 900, bottom: 900, left: 1000, right: 1000 } } },
    children: [
      ...titel("Handleiding Ingangscontrole", "Specificatiesysteem · Ontvangst Vers · DGS"),
      p([ t("Dit systeem maakt productspecificaties digitaal beschikbaar en registreert de ingangscontrole van vlees grondstoffen. Er zijn twee rollen: de "), t("Controleur", { bold: true }), t(" (controleert leveringen) en de "), t("Beheerder", { bold: true }), t(" (onderhoudt de specificaties).") ]),

      h1("1 · Openen en inloggen"),
      bullet([ t("Open het bestand "), t("index.html", { bold: true }), t(" (dubbelklikken opent het in de browser).") ]),
      bullet([ t("Badge rechtsboven: "), t("Supabase", { bold: true }), t(" = centrale opslag (aanbevolen), "), t("Lokale opslag", { bold: true }), t(" = alleen op deze computer.") ]),
      bullet([ t("Het startscherm is het Controleur-scherm.") ]),
      bullet([ t("Beheer openen: klik rechtsboven op "), t("Beheer", { bold: true }), t(" en voer de code "), t("0000", { bold: true }), t(" in. De toegang blijft open zolang het tabblad open staat.") ]),

      chip("Voor de Controleur"),
      h2("Een artikel opzoeken"),
      nummer([ t("Typ het "), t("artikelnummer", { bold: true }), t(" in het zoekveld, of kies een artikel uit de lijst.") ]),
      nummer([ t("De specificatie opent in vijf blokken: Productidentificatie · Referentiefoto's · Controlepunten product · Verpakking en pallet · Documentcontrole.") ]),

      h2("Een levering registreren"),
      nummer([ t("Klik op "), t("Levering registreren", { bold: true }), t(". Het formulier verschijnt onder de spec, zodat de afspraken zichtbaar blijven.") ]),
      nummer([ t("Vul in — datum en tijd (24-uurs, bijv. 14:30), leverancier, batch/pakbon:") ]),
      bullet([ t("Temperatuur bij ontvangst", { bold: true }), t(" — onder het veld staan de interne norm (spec) en de wettelijke norm (< 7 °C). Bij overschrijding verschijnt automatisch de actie-procedure.") ], 1),
      bullet([ t("THT en Slachtdatum", { bold: true }), t(" — het systeem berekent automatisch de dagen na slachting en toont of dit binnen de norm (groen) of te oud (rood) is.") ], 1),
      bullet([ t("Beoordeling per onderdeel", { bold: true }), t(" (Product / Verpakking en pallet / Documenten): Akkoord of Afwijking. Bij Afwijking verschijnt een omschrijvingsveld voor dát onderdeel (verplicht).") ], 1),
      bullet([ t("Foto's van de afwijking", { bold: true }), t(" (optioneel): één of meer foto's toevoegen; ze worden verkleind, als miniatuur getoond en komen in de PDF en bij de melding-mail. (Worden vooralsnog niet in het systeem opgeslagen.)") ], 1),
      bullet([ t("Eindoordeel", { bold: true }), t(": Goedgekeurd / Geaccepteerd met tekortkoming / Afgekeurd; en het batchnummer van de controleur (niet de batch/pakbon van de levering).") ], 1),
      nummer([ t("Klik op "), t("Opslaan", { bold: true }), t(". Je ziet een schoon bevestigingsscherm met het eindoordeel — en bij een melding de mail. Bij een afwijking kun je de registratie ook "), t("Downloaden als PDF", { bold: true }), t(" (inclusief foto's) om te archiveren.") ]),

      h2("Temperatuur — actie bij normoverschrijding"),
      bullet([ t("Boven de interne norm", { bold: true }), t(": partij blokkeren, temperatuur in Reflex vermelden, melden bij productieleiding en KAM.") ]),
      bullet([ t("Boven de wettelijke norm (> 7 °C)", { bold: true }), t(": Kwaliteitsdienst en bedrijfsleiding waarschuwen, partij weigeren en retour (chauffeur aanwezig) of blokkeren volgens PRO 510, klacht binnen 1 week volgens PRO 600, kwaliteitsdienst noteert in het dashboard. Het eindoordeel gaat dan automatisch op Afgekeurd.") ]),

      h2("Melding-mail"),
      p([ t("Bij elke registratie die géén schone goedkeuring is (afwijking, Afgekeurd of Geaccepteerd met tekortkoming) maakt het systeem automatisch een mail aan Kwaliteit, Inkoop vlees en Bedrijfsbureau:") ]),
      bullet([ t("Openen in Outlook", { bold: true }), t(" — opent een concept-mail.") ]),
      bullet([ t("Kopiëren", { bold: true }), t(" — zet de mailtekst op het klembord.") ]),
      bullet([ t("Foto's", { bold: true }), t(" van de afwijking worden onder de knoppen getoond. Een e-mail kan foto's niet automatisch meesturen; sla ze op of stuur de PDF als bijlage mee.") ]),
      p([ t("Het eindoordeel staat duidelijk in het onderwerp tussen blokhaken ("), t("[AFGEKEURD]", { bold: true }), t(" of "), t("[GEACCEPTEERD MET TEKORTKOMING]", { bold: true }), t(") en bovenaan de mail, en op het scherm als gekleurde badge. De mail bevat verder de leveringsgegevens, de afwijking per onderdeel, de gemeten temperatuur met normen, en of de levering is geaccepteerd (alleen melden aan de leverancier) of niet aangenomen (moet gecommuniceerd worden).") ]),

      chip("Voor de Beheerder"),
      p([ t("Beheer openen: "), t("Beheer", { bold: true }), t(" → code "), t("0000", { bold: true }), t(". Navigatie: Specificaties · Registraties · Leveranciers · Controleur.") ]),
      h2("Specificatie toevoegen via PDF (met AI)"),
      nummer([ t("Bij Specificatie uploaden: kies een PDF en klik Uploaden en uitlezen.") ]),
      nummer([ t("Het systeem haalt de foto's eruit en leest, als AI beschikbaar is, de gegevens automatisch uit. (AI werkt binnen claude.ai; lokaal is een Supabase Edge Function nodig. Zonder AI verschijnt de ruwe PDF-tekst als hulp.)") ]),
      nummer([ t("Controleer en corrigeer in het bewerkscherm, stel fototypes bij en voeg eventueel eigen controlepunten toe.") ]),
      nummer([ t("Klik "), t("Opslaan en activeren", { bold: true }), t(". Pas dan ziet de controleur de specificatie.") ]),
      h2("Belangrijk voor de automatische controles"),
      bullet([ t("Temperatuureis", { bold: true }), t(" → de interne temperatuurnorm (bijv. < 5 °C). Leeg laten als de spec geen temperatuur noemt; dan geldt alleen < 7 °C.") ]),
      bullet([ t("THT / max. dagen na slachting", { bold: true }), t(" → bijv. “max 4 dagen na slachting”. Hieruit berekent het systeem of een levering te oud is.") ]),
      h2("Registraties bekijken — dashboard"),
      p([ t("Het Registraties-scherm heeft een dashboard met twee grafieken die meebewegen met de ingestelde filters:") ]),
      bullet([ t("Kwaliteit in de tijd", { bold: true }), t(" — gestapelde kolommen per dag (of per week bij een langere periode), gesplitst op eindoordeel (groen = Goedgekeurd, geel = Geaccepteerd met tekortkoming, koraal = Afgekeurd).") ]),
      bullet([ t("Afwijkingen per type", { bold: true }), t(" — Product / Verpakking en pallet / Documenten, plus Temperatuur (meting boven de interne of wettelijke norm) en THT / slachtdatum (levering ouder dan de spec toestaat). Deze laatste twee worden automatisch afgeleid uit de meetwaarden en de norm in de spec.") ]),

      h2("Versiebeheer"),
      p([ t("Klik in het Specificaties-scherm bij een artikel op "), t("Versies", { bold: true }), t(" voor het versie-overzicht (versienummer, versiedatum en status: Actief / Concept / Gearchiveerd).") ]),
      bullet([ t("Nieuwe versie maken", { bold: true }), t(": maakt een kopie van de actieve versie als concept. Werk die bij en klik op Opslaan en activeren; de vorige versie wordt automatisch gearchiveerd.") ]),
      bullet([ t("Activeren", { bold: true }), t(": een oudere of concept-versie weer actief maken. Verwijderen en Bewerken kan per versie.") ]),
      p([ t("Oude versies blijven bewaard. Registraties blijven verwijzen naar de versie die op het moment van registreren actief was.") ]),

      h2("Overige beheertaken"),
      bullet([ t("Verwijderen", { bold: true }), t(": artikelen/specificaties per rij of op het bewerkscherm; registraties in het overzicht. Eerdere registraties blijven bewaard.") ]),
      bullet([ t("Leveranciers", { bold: true }), t(": toevoegen/verwijderen; de controleur kiest hieruit.") ]),
      bullet([ t("Registraties", { bold: true }), t(": filteren op periode/artikel/leverancier/eindoordeel, tellers en afkeurpercentage, en Exporteren naar Excel.") ]),

      h2("Back-up downloaden en terugzetten"),
      p([ t("Onderaan het Specificaties-scherm staat het blok "), t("Back-up", { bold: true }), t(":") ]),
      bullet([ t("Back-up downloaden", { bold: true }), t(" — slaat alle gegevens op in één bestand: artikelen, specificaties met foto's en alle versies, leveranciers en registraties. Tip: doe dit maandelijks en bewaar het bestand op de netwerkschijf.") ]),
      bullet([ t("Back-up terugzetten", { bold: true }), t(" — kies een back-up van dit systeem (.json) of een database-back-up uit Supabase (.backup of .gz) en klik Terugzetten. De gegevens worden toegevoegd aan de huidige database; zet een back-up dus maar één keer terug, bij voorkeur in een lege database.") ]),
      p([ t("Hiermee verhuis je het systeem ook naar een ander Supabase-project.") ]),

      h2("Melding “Geen verbinding met de database”"),
      p([ t("Het systeem kan Supabase niet bereiken. Meestal is het Supabase-project gepauzeerd: gratis projecten worden na ongeveer "), t("een week zonder gebruik", { bold: true }), t(" automatisch gepauzeerd. Log in op supabase.com, open het project en klik op "), t("Restore project", { bold: true }), t("; na een paar minuten werkt het systeem weer (klik Opnieuw proberen). Is het project langer dan 90 dagen gepauzeerd, download dan de database-back-up, maak een nieuw project aan en zet de back-up terug.") ]),
      p([ t("Heartbeat", { bold: true }), t(": om pauzeren te voorkomen roept een geplande taak op GitHub (Supabase heartbeat, tabblad Actions van de repository) elke dag de database aan. Daarvoor staan bij GitHub → Settings → Secrets and variables → Actions twee geheimen: SUPABASE_URL en SUPABASE_PUBLISHABLE_KEY. Verhuist het systeem naar een ander Supabase-project, werk die twee dan bij. Een rood kruis bij een run betekent dat de database niet bereikbaar was.") ]),

      h1("Kort stappenschema"),
      new Table({
        width: { size: 9360, type: WidthType.DXA },
        columnWidths: [4680, 4680],
        rows: [
          rij([ cel("Controleur — bij elke levering", { w: 4680, head: true }), cel("Beheerder — bij een nieuwe/gewijzigde spec", { w: 4680, head: true }) ]),
          rij([ cel("1. Artikelnummer opzoeken.", { w: 4680 }), cel("1. PDF uploaden (of handmatig aanmaken).", { w: 4680, alt: true }) ]),
          rij([ cel("2. Registreren: datum/tijd, leverancier, batch, temperatuur, THT + slachtdatum.", { w: 4680 }), cel("2. Gegevens controleren (let op temperatuureis en dagen na slachting).", { w: 4680, alt: true }) ]),
          rij([ cel("3. Let op de kleuren: groen = binnen norm, rood = actie nodig.", { w: 4680 }), cel("3. Opslaan en activeren.", { w: 4680, alt: true }) ]),
          rij([ cel("4. Per onderdeel Akkoord/Afwijking (+ foto's) + eindoordeel + batchnummer controleur → Opslaan.", { w: 4680 }), cel("", { w: 4680, alt: true }) ]),
          rij([ cel("5. Bij een melding: mail openen/kopiëren en versturen; registratie eventueel als PDF opslaan voor het archief.", { w: 4680 }), cel("", { w: 4680, alt: true }) ]),
        ],
      }),
    ],
  }],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(require("path").join(__dirname, "Handleiding_Ingangscontrole_DGS.docx"), buf);
  console.log("geschreven");
});
