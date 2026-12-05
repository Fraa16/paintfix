"""
Protokollvorlagen (Auftrag 2026-10-03: „Paket mit 3 Protokollvorlagen, als ausfüllbares PDF oder
Word-Dokument“), überarbeitet nach der Rückmeldung von PaintFix vom 05.12.2026. Eine Beschreibung
je Protokoll (SPECS) erzeugt beide Formate:

- ausfüllbares PDF: Textfelder, anklickbare Kontrollkästchen, Unterschriftsfelder (Signaturfelder,
  dazu eine Linie für die Unterschrift von Hand), Markenschriften
- Word (.docx) zum Anpassen: anklickbare Kontrollkästchen und Bildfelder für Unterschriften
  (Inhaltssteuerelemente), Arial (Markenschriften sind auf fremden Rechnern nicht installiert)

Leistungsnamen kommen aus content/ der Website (fahrzeug.json, aviation.json), damit Protokoll und
Website dieselben Begriffe verwenden. Inhalte und Felder sind ein Vorschlag von Chatifa, bis
PaintFix sie freigibt (Mitwirkungspflicht „Protokolle“).
"""

import json
import re
from dataclasses import dataclass, field

import pymupdf
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from PIL import Image
from reportlab.lib.colors import white
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

import brand as b
import daten as d
import skizze

CAR = json.loads((b.ROOT / "content/fahrzeug.json").read_text(encoding="utf-8"))
AV = json.loads((b.ROOT / "content/aviation.json").read_text(encoding="utf-8"))
VERSION = 2

# ---------------------------------------------------------------- Beschreibungssprache


@dataclass
class Text:
    label: str
    width: float  # Anteil der Zeilenbreite
    comb: int = 0  # > 0: Kästchenfeld mit fester Zeichenzahl (FIN)


@dataclass
class Checks:
    """Ankreuzfelder in einer Zeile, mit Etikett davor."""

    label: str
    options: list[str]
    width: float = 1.0


@dataclass
class Area:
    label: str
    lines: int = 3


@dataclass
class Note:
    text: str  # Absätze mit \n getrennt
    boxed: bool = False


@dataclass
class Grid:
    """Ankreuzliste in Spalten."""

    options: list[str]
    cols: int = 3


@dataclass
class Table:
    """Tabelle: Spalten (Titel, Breitenanteil, Art: text | check | fixed), feste Zeilen oder Anzahl."""

    cols: list[tuple[str, float, str]]
    rows: int | list = 6  # Anzahl leerer Zeilen oder Werte der festen Spalten (str oder Tupel)
    legend: str = ""


@dataclass
class Sketch:
    """Fahrzeugskizze (Seiten, Draufsicht, Front, Heck) mit Hinweis darunter."""

    legend: str


@dataclass
class Sign:
    """Unterschriften zweier Parteien: Ort und Datum, Unterschriftsfeld."""

    title: str
    parties: tuple[str, str]


@dataclass
class Section:
    title: str
    items: list = field(default_factory=list)
    page_break: bool = False


@dataclass
class Spec:
    slug: str
    title: str
    subtitle: str
    division: str
    sections: list[Section]
    accent_title: str = ""  # zweite Sprache (Aviation), kursiv als Akzent


def _row(*fields):
    return list(fields)


def _car_services():
    names = {s["id"]: s["name"] for s in CAR["services"]}
    names.update({s["id"]: s["name"] for s in CAR["inspect"]})
    order = ["smart-repair", "politur", "leasing", "aussen", "innen", "keramik"]
    return [names[i] for i in order]


def _bi(de, en):
    return f"{de} / {en}"


def _av_rows():
    """(Bereich, Leistung) je Zeile, Bereich nur in der ersten Zeile seiner Gruppe."""
    rows = []
    for tab in range(3):
        area = _bi(AV["de"]["tabs"][tab], AV["en"]["tabs"][tab])
        de, en = AV["de"]["svc"][tab], AV["en"]["svc"][tab]
        services = [_bi(a["t"], b_["t"]) for a, b_ in zip(de, en)]
        # Pflegeintervalle sind Vertragsinhalt, kein Arbeitsschritt eines Einsatzes.
        services = [x for x in services if not x.startswith("Pflegeintervalle")]
        rows += [(area if i == 0 else "", x) for i, x in enumerate(services)]
    return rows


CODES = "K Kratzer · S Steinschlag · D Delle · L Lackschaden · F Fleck · G Gebrauchsspur"
SKETCH_NOTE = (
    "Schäden in der Skizze einkreisen und nummerieren, unter derselben Nummer in der Tabelle "
    "beschreiben. Am Bildschirm mit dem Zeichen- oder Kommentarwerkzeug der PDF-App."
)


def _vehicle_rows():
    """Fahrzeugdaten für Annahme und Leasing-Check (FIN, Tank/Akku, Kontrollleuchten: 05.12.2026)."""
    return [
        _row(Text("Marke und Modell", 0.34), Text("Kennzeichen", 0.2), Text("Farbe", 0.2), Text("Kilometerstand", 0.26)),
        _row(Text("FIN (Fahrzeug-Identifizierungsnummer)", 0.6, comb=17), Text("Erstzulassung", 0.2), Text("Schlüssel (Anzahl)", 0.2)),
        _row(
            Checks("Tank-/Akkustand", ["Reserve", "¼", "½", "¾", "Voll"], 0.5),
            Checks("Kontrollleuchten", ["Keine", "Leuchten, siehe Befunde"], 0.5),
        ),
    ]


SPECS = [
    Spec(
        slug="protokoll-fahrzeugannahme-uebergabe",
        title="Fahrzeugannahme und Übergabe",
        subtitle="Auftrag, Zustand, Übergabe",
        division="automotive",
        sections=[
            Section(
                "Auftrag",
                [_row(Text("Auftragsnr.", 0.25), Text("Datum Annahme", 0.25), Text("Uhrzeit", 0.2), Text("Fertig voraussichtlich", 0.3))],
            ),
            Section("Kunde", [_row(Text("Name", 0.4), Text("Telefon", 0.3), Text("E-Mail", 0.3))]),
            Section(
                "Fahrzeug",
                [*_vehicle_rows(), _row(Checks("Fahrzeugklasse", [c["label"] for c in CAR["vehicleClasses"]]))],
            ),
            Section(
                "Leistungen",
                [
                    Grid(_car_services(), cols=3),
                    Grid([x["name"] for x in CAR["extras"]], cols=2),
                    _row(Text("Details (z. B. Stufen der Politur, Standzeit der Keramik)", 0.66), Text("Festpreis inkl. MwSt. (€)", 0.34)),
                    Grid(["Festpreis vor Beginn mit dem Kunden vereinbart"], cols=1),
                ],
            ),
            Section("Kundenwünsche", [Area("Wünsche und Hinweise des Kunden", 5)]),
            Section(
                "Zustand bei Annahme",
                [
                    Sketch(SKETCH_NOTE),
                    Table(
                        [
                            ("Nr.", 0.06, "fixed"),
                            ("Bauteil", 0.24, "text"),
                            ("Befund", 0.12, "text"),
                            ("Beschreibung", 0.42, "text"),
                            ("Foto-Nr.", 0.16, "text"),
                        ],
                        rows=[str(i) for i in range(1, 11)],
                        legend=f"Befund: {CODES}",
                    ),
                ],
                page_break=True,
            ),
            Section(
                "Fotoprotokoll und Annahme",
                [
                    _row(Text("Fotos (Anzahl)", 0.2), Text("Ablage (Ordner, Dateiname)", 0.4), Text("Gegenstände im Fahrzeug", 0.4)),
                    Sign("Annahme", ("Kunde", "PaintFix")),
                ],
            ),
            Section(
                "Übergabe",
                [
                    _row(Text("Datum Übergabe", 0.25), Text("Uhrzeit", 0.2), Text("Fotos bei Übergabe (Anzahl)", 0.25), Text("Ablage", 0.3)),
                    Area("Durchgeführte Arbeiten", 4),
                    Area("Abweichungen vom Auftrag", 3),
                    Area("Beanstandungen des Kunden", 4),
                    _row(Text("Endbetrag inkl. MwSt. (€)", 0.34)),
                    Grid(["Mehrkosten vor Ausführung vom Kunden freigegeben", "Fahrzeug ohne Beanstandung übernommen"], cols=1),
                    Area("Pflegehinweise für den Kunden", 3),
                ],
                page_break=True,
            ),
            Section("Übergabe bestätigt", [Sign("Übergabe", ("Kunde", "PaintFix"))]),
        ],
    ),
    Spec(
        slug="protokoll-leasing-check",
        title="Leasing-Check und Zustandsbericht",
        subtitle="Vor der Leasingrückgabe",
        division="automotive",
        sections=[
            Section("Kunde und Fahrzeug", [_row(Text("Name", 0.4), Text("Telefon", 0.3), Text("E-Mail", 0.3)), *_vehicle_rows()]),
            Section(
                "Leasing",
                [
                    _row(Text("Leasinggeber", 0.4), Text("Vertragsnr.", 0.3), Text("Rückgabetermin", 0.3)),
                    Grid(["Schadenkatalog des Leasinggebers liegt vor"], cols=1),
                ],
            ),
            Section("Zustand", [Sketch(SKETCH_NOTE)]),
            Section("Kundenwünsche", [Area("Wünsche und Hinweise des Kunden", 4)]),
            Section(
                "Befunde",
                [
                    Table(
                        [
                            ("Nr.", 0.06, "fixed"),
                            ("Bauteil", 0.18, "text"),
                            ("Befund", 0.24, "text"),
                            ("Gebrauchs­spur", 0.13, "check"),
                            ("Schaden", 0.09, "check"),
                            ("Beheben", 0.09, "check"),
                            ("Festpreis €", 0.12, "text"),
                            ("Foto", 0.09, "text"),
                        ],
                        rows=[str(i) for i in range(1, 17)],
                        legend=f"Befund: {CODES}",
                    ),
                    Note(
                        "Festpreise inklusive MwSt. Die Einstufung richtet sich nach dem Schadenkatalog des "
                        "Leasinggebers. Verbindlich bewertet der Gutachter bei der Rückgabe."
                    ),
                ],
                page_break=True,
            ),
            Section(
                "Freigabe durch den Kunden",
                [
                    _row(Text("Freigegebene Positionen (Nr.)", 0.42), Text("Summe Festpreis inkl. MwSt. (€)", 0.33), Text("Fertig bis", 0.25)),
                    _row(Text("Fotos (Anzahl)", 0.3), Text("Ablage (Ordner, Dateiname)", 0.7)),
                ],
            ),
            Section("Bestätigung", [Sign("Leasing-Check", ("Kunde", "PaintFix"))]),
        ],
    ),
    Spec(
        slug="protokoll-aviation-arbeitsbericht",
        title="Arbeitsbericht",
        accent_title="Work report",
        subtitle="PaintFix Aviation",
        division="aviation",
        sections=[
            Section(
                _bi("Auftrag", "Order"),
                [
                    _row(
                        Text(_bi("Bericht-Nr.", "Report no."), 0.23),
                        Text(_bi("Auftrags-Nr.", "Order no."), 0.23),
                        Text(_bi("Datum", "Date"), 0.16),
                        Text(_bi("Auftraggeber", "Customer"), 0.38),
                    ),
                    _row(Text(_bi("Betreiber", "Operator"), 0.5), Text(_bi("Ansprechpartner Ops", "Ops contact"), 0.5)),
                ],
            ),
            Section(
                _bi("Luftfahrzeug", "Aircraft"),
                [
                    _row(
                        Text(_bi("Muster", "Type"), 0.22),
                        Text(_bi("Kennzeichen", "Registration"), 0.28),
                        Text(_bi("Seriennr.", "MSN"), 0.22),
                        Text(_bi("Ort (ICAO)", "Location"), 0.28),
                    ),
                    _row(
                        Text(_bi("Position", "Stand"), 0.3),
                        Text(_bi("Beginn (UTC)", "Start (UTC)"), 0.35),
                        Text(_bi("Ende geplant (UTC)", "Planned end (UTC)"), 0.35),
                    ),
                ],
            ),
            Section(
                _bi("Zustand vor Beginn", "Condition before work"),
                [
                    Grid([_bi("Keine Vorschäden", "No pre-existing damage"), _bi("Vorschäden festgestellt", "Pre-existing damage found")], cols=2),
                    Area(_bi("Vorschäden: Beschreibung, Foto-Nr., gemeldet an", "Pre-existing damage: description, photo no., reported to"), 2),
                ],
            ),
            Section(
                _bi("Checkliste", "Checklist"),
                [
                    Table(
                        [
                            ("OK", 0.05, "check"),
                            (_bi("Bereich", "Area"), 0.17, "fixed"),
                            (_bi("Leistung", "Service"), 0.44, "fixed"),
                            ("UTC", 0.1, "text"),
                            (_bi("Bemerkung", "Note"), 0.24, "text"),
                        ],
                        rows=_av_rows(),
                    )
                ],
            ),
            Section(
                _bi("Personal und Arbeitszeit", "Staff and working hours"),
                [
                    Table(
                        [
                            ("Name", 0.32, "text"),
                            (_bi("Funktion", "Role"), 0.2, "text"),
                            (_bi("Von", "From") + " UTC", 0.16, "text"),
                            (_bi("Bis", "To") + " UTC", 0.16, "text"),
                            (_bi("Stunden", "Hours"), 0.16, "text"),
                        ],
                        rows=4,
                    )
                ],
            ),
            Section(
                _bi("Material", "Materials"),
                [
                    Table(
                        [
                            (_bi("Produkt", "Product"), 0.26, "text"),
                            (_bi("Hersteller", "Manufacturer"), 0.24, "text"),
                            (_bi("Art.-Nr.", "Item no."), 0.18, "text"),
                            (_bi("Charge", "Batch no."), 0.18, "text"),
                            (_bi("Menge", "Qty"), 0.14, "text"),
                        ],
                        rows=4,
                    )
                ],
            ),
            Section(_bi("Befunde", "Findings"), [Area(_bi("Befunde, an Technik gemeldet", "Findings reported to maintenance"), 3)]),
            Section(
                _bi("Abschluss", "Completion"),
                [
                    Grid(
                        [
                            _bi("FOD-Kontrolle durchgeführt, Arbeitsbereich frei", "FOD check done, work area clear"),
                            _bi("Werkzeug und Material vollständig", "All tools and materials accounted for"),
                            _bi("Endkontrolle durchgeführt", "Final quality check done"),
                        ],
                        cols=1,
                    ),
                    _row(Text(_bi("Endkontrolle durch", "Checked by"), 0.5), Text(_bi("Abschluss der Arbeiten (UTC)", "Work completion time (UTC)"), 0.5)),
                    _row(Text(_bi("Fotos", "Photos"), 0.16), Text(_bi("Ablage", "Storage"), 0.42), Text(_bi("Gemeldet an", "Reported to"), 0.42)),
                    Note(
                        "Dieser Bericht bestätigt die ausgeführten Reinigungs- und Pflegearbeiten. Er ist keine "
                        "technische Freigabe des Luftfahrzeugs und ersetzt keine Freigabebescheinigung (CRS).\n"
                        "This report confirms the cleaning and care work carried out. It is not a technical release "
                        "of the aircraft and does not replace a Certificate of Release to Service (CRS).",
                        boxed=True,
                    ),
                    Sign(_bi("Bestätigung", "Acknowledgement"), ("PaintFix Aviation", "Crew / Ops")),
                ],
            ),
        ],
    ),
]

# ---------------------------------------------------------------- PDF

ML, MR, MT, MB = 18.0, 18.0, 16.0, 20.0
CW = 210.0 - ML - MR
GAP = 3.0


def _colors(division):
    """Schrift, Linie, Etikett, Akzent. Linien und Etiketten kräftiger als am Bildschirm (Druck)."""
    if division == "aviation":
        return b.AV_NAVY, b.AV_RULE, b.AV_MUTED, b.AV_GOLD
    return b.CAR_INK, b.CAR_RULE, b.CAR_TEXT, b.CAR_RED


def _fit(text, size, width_mm, font="Mono", min_size=5.6):
    """Größte Schriftgröße bis size, bei der das Etikett (Versalien, Laufweite) in die Breite passt."""
    s = size
    while s > min_size and b.tracked_width(text.upper(), font, s, 0.06 * s) > b.mm(width_mm):
        s -= 0.1
    if s < 6.0:
        print(f"  Hinweis: Etikett „{text}“ nur {s:.1f} pt, Feld breiter machen oder kürzen")
    return s


def _wrap(text, font, size, width_mm):
    words, line, lines = text.split(), "", []
    for w_ in words:
        test = f"{line} {w_}".strip()
        if b.tracked_width(test, font, size, 0) > b.mm(width_mm) and line:
            lines.append(line)
            line = w_
        else:
            line = test
    lines.append(line)
    return lines


class _Pdf:
    def __init__(self, spec: Spec, path):
        b.register_fonts()
        self.s = spec
        self.av = spec.division == "aviation"
        self.ink, self.line, self.label_color, self.accent = _colors(spec.division)
        self.path = path
        self.c = canvas.Canvas(str(path), pagesize=A4, initialFontName="PF-Regular")
        self.c.setTitle(f"PaintFix · {spec.title}")
        self.c.setAuthor("Chatifa")
        self.page = 0
        self.names: dict[str, int] = {}
        self.sigs: list[tuple] = []
        self._new_page(first=True)

    # Koordinaten: y in mm von oben
    def Y(self, top):
        return b.mm(297.0 - top)

    def X(self, left):
        return b.mm(left)

    def _name(self, label):
        base = re.sub(r"[^a-z0-9]+", "_", label.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")).strip("_")[:40]
        n = self.names.get(base, 0) + 1
        self.names[base] = n
        return base if n == 1 else f"{base}_{n}"

    def _label(self, text, x, top, width):
        size = _fit(text, b.LABEL_SIZE, width)
        b.mono_label(self.c, self.X(x), self.Y(top), text, size, self.label_color.rgb())

    def _new_page(self, first=False):
        c = self.c
        if not first:
            self._footer()
            c.showPage()
        self.page += 1
        if first:
            b.draw_logo(c, self.X(ML), self.Y(MT + 3), b.LOGO_FORM, self.ink, b.CAR_BG, self.s.division, cmyk=False)
            b.mono_label(c, self.X(210 - MR), self.Y(MT + 4.4), f"Protokoll · Version {VERSION}", 6.6, self.label_color.rgb(), align="right")
            if self.av:
                w = b.text(c, self.X(ML), self.Y(MT + 21), self.s.title, "Serif", 24, self.ink.rgb())
                b.text(c, self.X(ML) + w + 8, self.Y(MT + 21), self.s.accent_title, "Serif-Italic", 24, self.ink.rgb())
            else:
                b.text(c, self.X(ML), self.Y(MT + 21), self.s.title, "PF-SemiBold", 20, self.ink.rgb(), tracking=-0.3)
            b.mono_label(c, self.X(ML), self.Y(MT + 27.5), self.s.subtitle, 7.0, self.label_color.rgb())
            self.y = MT + 32
        else:
            b.draw_logo(c, self.X(ML), self.Y(MT + 2), b.LOGO_FORM_NEXT, self.ink, b.CAR_BG, self.s.division, cmyk=False)
            b.mono_label(c, self.X(210 - MR), self.Y(MT + 3.2), self.s.title, 6.6, self.label_color.rgb(), align="right")
            self.y = MT + 12

    def _footer(self):
        name = "PaintFix Aviation" if self.av else "PaintFix"
        b.mono_label(self.c, self.X(ML), self.Y(297 - 10), f"{name} · {d.STRASSE} · {d.ORT} · {d.TELEFON}", 6.4, self.label_color.rgb())
        b.mono_label(self.c, self.X(210 - MR), self.Y(297 - 10), f"Seite {self.page}", 6.4, self.label_color.rgb(), align="right")

    def _need(self, h):
        if self.y + h > 297 - MB:
            self._new_page()

    def _hline(self, x1, x2, top, color=None, w=None):
        c = self.c
        c.setStrokeColor((color or self.line).rgb())
        c.setLineWidth(w or b.RULE_WIDTH)
        c.line(self.X(x1), self.Y(top), self.X(x2), self.Y(top))

    def _textfield(self, label, x, top, w, h=6.0, multiline=False, comb=0):
        flags = "multiline" if multiline else ("comb" if comb else "")
        self.c.acroForm.textfield(
            name=self._name(label),
            tooltip=label.replace("­", ""),
            x=self.X(x),
            y=self.Y(top + h),
            width=b.mm(w),
            height=b.mm(h),
            fontName="Helvetica",
            fontSize=9,
            borderWidth=0,
            fillColor=None,  # durchsichtig: Schreiblinien und FIN-Kästchen bleiben sichtbar
            textColor=self.ink.rgb(),
            fieldFlags=flags,
            maxlen=comb or None,
        )

    def _checkbox(self, label, x, top, size=3.8):
        self.c.acroForm.checkbox(
            name=self._name(label),
            tooltip=label.replace("­", ""),
            x=self.X(x),
            y=self.Y(top + size),
            size=b.mm(size),
            buttonStyle="check",
            borderColor=self.label_color.rgb(),
            fillColor=white,
            textColor=self.ink.rgb(),
            borderWidth=0.8,
            forceBorder=True,
        )

    def section(self, sec: Section):
        if sec.page_break and self.y > MT + 40:
            self._new_page()
        self._need(16)
        self.y += 3.5
        c = self.c
        c.setFillColor(self.accent.rgb())
        c.rect(self.X(ML), self.Y(self.y + 0.5), b.mm(1.8), b.mm(1.8), stroke=0, fill=1)
        b.mono_label(c, self.X(ML + 3.4), self.Y(self.y + 0.5), sec.title, 7.6, self.ink.rgb(), font="Mono-Medium")
        self._hline(ML, 210 - MR, self.y + 2.6, self.ink, 0.7)
        self.y += 5.8
        for item in sec.items:
            if isinstance(item, list):
                self.row(item)
            elif isinstance(item, Area):
                self.area(item)
            elif isinstance(item, Grid):
                self.grid(item)
            elif isinstance(item, Table):
                self.table(item)
            elif isinstance(item, Sign):
                self.sign(item)
            elif isinstance(item, Note):
                self.note(item)
            elif isinstance(item, Sketch):
                self.sketch(item)

    def row(self, fields):
        self._need(12)
        x = ML
        for f in fields:
            w = f.width * CW - (GAP if f is not fields[-1] else 0)
            if isinstance(f, Text):
                self._label(f.label, x, self.y + 2.6, w)
                self._textfield(f.label, x, self.y + 3.2, w, comb=f.comb)
                self._hline(x, x + w, self.y + 9.2)
                if f.comb:
                    # Kästchen je Zeichen: kurze Striche über der Linie
                    cell = w / f.comb
                    self.c.setStrokeColor(self.line.rgb())
                    self.c.setLineWidth(b.RULE_WIDTH)
                    for i in range(1, f.comb):
                        self.c.line(self.X(x + i * cell), self.Y(self.y + 7.4), self.X(x + i * cell), self.Y(self.y + 9.2))
            elif isinstance(f, Checks):
                self._label(f.label, x, self.y + 2.6, w)
                ox = x
                for opt in f.options:
                    self._checkbox(f"{f.label} {opt}", ox, self.y + 4.4)
                    b.text(self.c, self.X(ox + 5.4), self.Y(self.y + 7.6), opt, "PF-Regular", 8.8, self.ink.rgb())
                    ox += 5.4 + b.tracked_width(opt, "PF-Regular", 8.8, 0) / b.mm(1) + 6.0
            x += w + GAP
        self.y += 11.4

    def area(self, a: Area):
        h = 3.2 + a.lines * 6.0
        self._need(h + 2)
        self._label(a.label, ML, self.y + 2.6, CW)
        self._textfield(a.label, ML, self.y + 3.2, CW, h=a.lines * 6.0, multiline=True)
        for i in range(1, a.lines + 1):
            self._hline(ML, 210 - MR, self.y + 3.2 + i * 6.0)
        self.y += h + 3

    def grid(self, g: Grid):
        rows = (len(g.options) + g.cols - 1) // g.cols
        self._need(rows * 6.2 + 2)
        colw = CW / g.cols
        for i, opt in enumerate(g.options):
            r, col = divmod(i, g.cols)
            x = ML + col * colw
            top = self.y + r * 6.2
            self._checkbox(opt, x, top + 0.5)
            b.text(self.c, self.X(x + 5.4), self.Y(top + 3.7), opt, "PF-Regular", 8.8, self.ink.rgb())
        self.y += rows * 6.2 + 2.0

    def table(self, t: Table):
        rows = t.rows if isinstance(t.rows, list) else [""] * t.rows
        rh, hh = 6.6, 7.0
        self._need(hh + rh * min(len(rows), 4))

        def header():
            x = ML
            for title, frac, _ in t.cols:
                w = frac * CW
                label = title.replace("­", "")
                self._label(label, x + 1.2, self.y + 4.6, w - 2.0)
                x += w
            self._hline(ML, 210 - MR, self.y + hh, self.ink, 0.7)
            self.y += hh

        header()
        for ri, row in enumerate(rows):
            if self.y + rh > 297 - MB:
                self._new_page()
                header()
            values = iter(row if isinstance(row, tuple) else (row,))
            fixed = row[-1] if isinstance(row, tuple) else row
            x = ML
            for ci, (title, frac, kind) in enumerate(t.cols):
                w = frac * CW
                if kind == "fixed":
                    b.text(self.c, self.X(x + 1.2), self.Y(self.y + 4.4), next(values), "PF-Regular", 8.4, self.ink.rgb())
                elif kind == "check":
                    self._checkbox(f"{title} {fixed or ri + 1}", x + w / 2 - 1.9, self.y + 1.4)
                else:
                    self._textfield(f"{title} {fixed or ri + 1}", x + 0.6, self.y + 0.4, w - 1.2, h=rh - 0.8)
                if ci > 0:
                    self.c.setStrokeColor(self.line.rgb())
                    self.c.setLineWidth(0.5)
                    self.c.line(self.X(x), self.Y(self.y), self.X(x), self.Y(self.y + rh))
                x += w
            self._hline(ML, 210 - MR, self.y + rh)
            self.y += rh
        if t.legend:
            self.y += 2
            b.text(self.c, self.X(ML), self.Y(self.y + 2.6), t.legend, "PF-Regular", 7.8, self.label_color.rgb())
            self.y += 4
        self.y += 2.5

    def note(self, n: Note):
        size, lh = 8.0, 3.8
        pad = 2.6 if n.boxed else 0.0
        fonts = ["PF-Medium" if (n.boxed and i == 0) else "PF-Regular" for i in range(n.text.count("\n") + 1)]
        paras = [_wrap(p, f, size, CW - 2 * pad - 1) for p, f in zip(n.text.split("\n"), fonts)]
        h = sum(len(p) for p in paras) * lh + (len(paras) - 1) * 1.4 + 2 * pad
        self._need(h + 4)
        top = self.y + 1
        y = top + pad + 2.8
        for lines, font in zip(paras, fonts):
            for ln in lines:
                b.text(self.c, self.X(ML + pad), self.Y(y), ln, font, size, self.ink.rgb() if n.boxed else self.label_color.rgb())
                y += lh
            y += 1.4
        if n.boxed:
            self.c.setStrokeColor(self.line.rgb())
            self.c.setLineWidth(b.RULE_WIDTH)
            self.c.rect(self.X(ML), self.Y(top + h), b.mm(CW), b.mm(h), stroke=1, fill=0)
        self.y = top + h + 3

    def sketch(self, s: Sketch):
        self._need(skizze.HEIGHT + 10)
        skizze.draw(self.c, ML, self.y + 1, self.label_color, self.label_color, self.Y)
        self.y += skizze.HEIGHT + 3
        for ln in _wrap(s.legend, "PF-Regular", 7.8, CW):
            b.text(self.c, self.X(ML), self.Y(self.y + 2.6), ln, "PF-Regular", 7.8, self.label_color.rgb())
            self.y += 3.6
        self.y += 3

    def sign(self, s: Sign):
        """Je Partei: Name darüber, Ort/Datum (Textfeld) und Unterschrift (Signaturfeld) auf Linien."""
        self._need(24)
        colw = (CW - 10) / 2
        dw = colw * (0.46 if self.av else 0.4)  # zweisprachige Etiketten brauchen mehr Platz
        date_label = _bi("Ort, Datum", "Place, date") if self.av else "Ort, Datum"
        sign_label = _bi("Unterschrift", "Signature") if self.av else "Unterschrift"
        for i, party in enumerate(s.parties):
            x = ML + i * (colw + 10)
            sx, sw = x + dw + 4, colw - dw - 4
            b.text(self.c, self.X(x), self.Y(self.y + 3.0), party, "PF-Medium", 8.8, self.ink.rgb())
            self._textfield(f"{s.title} {party} Ort Datum", x, self.y + 9.4, dw)
            self._hline(x, x + dw, self.y + 15.6)
            self._hline(sx, sx + sw, self.y + 15.6)
            self.sigs.append((self.page - 1, self._name(f"Unterschrift {s.title} {party}"), f"{sign_label} {party}", sx, self.y + 4.2, sw, 11.2))
            self._label(date_label, x, self.y + 19.0, dw)
            self._label(sign_label, sx, self.y + 19.0, sw)
        self.y += 22

    def save(self):
        for sec in self.s.sections:
            self.section(sec)
        self._footer()
        self.c.showPage()
        self.c.save()
        _add_signature_fields(self.path, self.sigs)


def _add_signature_fields(path, sigs):
    """Signaturfelder (/FT /Sig) ergänzen: reportlab legt keine an, pymupdf schon."""
    doc = pymupdf.open(str(path))
    for page_no, name, tooltip, x, top, w, h in sigs:
        wd = pymupdf.Widget()
        wd.field_type = pymupdf.PDF_WIDGET_TYPE_SIGNATURE
        wd.field_name = name
        wd.field_label = tooltip
        wd.rect = pymupdf.Rect(b.mm(x), b.mm(top), b.mm(x + w), b.mm(top + h))
        doc[page_no].add_widget(wd)
        # MuPDF zeichnet in leere Signaturfelder ein oranges „SIGN“-Etikett, das jede App zeigen
        # und mitdrucken würde. Leere Darstellung statt dessen; die Linie steht auf der Seite.
        kind, ref = doc.xref_get_key(wd.xref, "AP/N")
        if kind == "xref":
            doc.update_stream(int(ref.split()[0]), b" ")
    tmp = path.with_suffix(".tmp.pdf")
    doc.save(str(tmp), garbage=3, deflate=True)
    doc.close()
    tmp.replace(path)


def pdf(spec: Spec, path):
    _Pdf(spec, path).save()


# ---------------------------------------------------------------- Word


def _rgb(color: b.Color):
    h = color.hex
    return RGBColor(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def _border(cell, **edges):
    """Zellränder setzen, z. B. bottom=("single", 4, "E1E1DE")."""
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        val, sz, color = edges.get(edge, ("nil", 0, "auto"))
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:color"), color)
        borders.append(el)


def _widths(table, widths_mm):
    """Spaltenbreiten fest setzen: Tabellenraster (LibreOffice) und Zellbreiten (Word)."""
    table.autofit = False
    tbl = table._tbl
    tblPr = tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    grid = tbl.tblGrid
    for gc in list(grid):
        grid.remove(gc)
    for w in widths_mm:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(Mm(w).twips)))
        grid.append(gc)
    for row in table.rows:
        for cell, w in zip(row.cells, widths_mm):
            cell.width = Mm(w)


def _run(par, text, size=9, bold=False, color=None, caps=False):
    r = par.add_run(text)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.all_caps = caps
    if color is not None:
        r.font.color.rgb = color
    return r


def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), v)
    return e


def _checkbox(par, name, size=11):
    """Anklickbares Kontrollkästchen (Inhaltssteuerelement, Word 2010+, LibreOffice 7.5+)."""
    def rpr():
        r = _el("w:rPr")
        r.append(_el("w:rFonts", **{"w:ascii": "MS Gothic", "w:eastAsia": "MS Gothic", "w:hAnsi": "MS Gothic", "w:cs": "MS Gothic"}))
        r.append(_el("w:sz", **{"w:val": str(size * 2)}))
        return r

    sdt = _el("w:sdt")
    pr = _el("w:sdtPr")
    pr.append(rpr())
    pr.append(_el("w:alias", **{"w:val": name[:60]}))
    pr.append(_el("w:tag", **{"w:val": name[:60]}))
    box = _el("w14:checkbox")
    box.append(_el("w14:checked", **{"w14:val": "0"}))
    box.append(_el("w14:checkedState", **{"w14:val": "2612", "w14:font": "MS Gothic"}))
    box.append(_el("w14:uncheckedState", **{"w14:val": "2610", "w14:font": "MS Gothic"}))
    pr.append(box)
    content = _el("w:sdtContent")
    r = _el("w:r")
    r.append(rpr())
    t = _el("w:t")
    t.text = "☐"
    r.append(t)
    content.append(r)
    sdt.append(pr)
    sdt.append(content)
    par._p.append(sdt)


def _picture_control(par, png, w_mm, h_mm, name):
    """Bildfeld für eine Unterschrift: anklicken und Bild der Unterschrift einfügen."""
    run = par.add_run()
    run.add_picture(str(png), width=Mm(w_mm), height=Mm(h_mm))
    r = run._r
    par._p.remove(r)
    sdt = _el("w:sdt")
    pr = _el("w:sdtPr")
    pr.append(_el("w:alias", **{"w:val": name}))
    pr.append(_el("w:tag", **{"w:val": name}))
    pr.append(_el("w:showingPlcHdr"))
    pr.append(_el("w:picture"))
    content = _el("w:sdtContent")
    content.append(r)
    sdt.append(pr)
    sdt.append(content)
    par._p.append(sdt)


def docx(spec: Spec, path, logo_png, tmp):
    ink, line, label, accent = _colors(spec.division)
    av = spec.division == "aviation"
    lc = line.hex[1:]
    tmp.mkdir(parents=True, exist_ok=True)
    blank = tmp / "unterschrift-leer.png"
    Image.new("RGBA", (300, 70), (255, 255, 255, 0)).save(blank)
    sketch_png = tmp / f"skizze-{spec.division}.png"
    if any(isinstance(i, Sketch) for s in spec.sections for i in s.items):
        skizze.png(sketch_png, label, label)

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(18)
    sec.top_margin, sec.bottom_margin = Mm(14), Mm(16)
    st = doc.styles["Normal"]
    st.font.name = "Arial"
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    st.font.size = Pt(9)
    st.paragraph_format.space_after = Pt(0)

    doc.add_picture(str(logo_png), width=Mm(66))
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    _run(p, spec.title, 18, True, _rgb(ink))
    if spec.accent_title:
        r = _run(p, f"  {spec.accent_title}", 18, False, _rgb(ink))
        r.font.italic = True
    p = doc.add_paragraph()
    _run(p, spec.subtitle, 8, False, _rgb(label), caps=True)

    def heading(title):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        _run(h, "■ ", 7.5, False, _rgb(accent))
        _run(h, title, 8.5, True, _rgb(ink), caps=True)

    def label_cell(cell, text):
        cp = cell.paragraphs[0]
        _run(cp, text, 7, False, _rgb(label), caps=True)  # weicher Trennstrich bleibt für Word

    def check_line(par, opt, name, gap="    "):
        _checkbox(par, name)
        _run(par, f" {opt}{gap}", 9)

    width = 174.0
    for section in spec.sections:
        if section.page_break:
            doc.add_page_break()
        heading(section.title)
        for item in section.items:
            if isinstance(item, list):
                t = doc.add_table(rows=2, cols=len(item))
                t.alignment = WD_TABLE_ALIGNMENT.LEFT
                _widths(t, [width * f.width for f in item])
                for i, f in enumerate(item):
                    label_cell(t.cell(0, i), f.label)
                    if isinstance(f, Text):
                        t.rows[1].height = Mm(7)
                        _border(t.cell(1, i), bottom=("single", 6, lc))
                    else:
                        cp = t.cell(1, i).paragraphs[0]
                        for opt in f.options:
                            check_line(cp, opt, f"{f.label} {opt}")
            elif isinstance(item, Area):
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(4)
                _run(p, item.label, 7, False, _rgb(label), caps=True)
                t = doc.add_table(rows=item.lines, cols=1)
                _widths(t, [width])
                for r in range(item.lines):
                    t.rows[r].height = Mm(6.5)
                    _border(t.cell(r, 0), bottom=("single", 6, lc))
            elif isinstance(item, Grid):
                rows = (len(item.options) + item.cols - 1) // item.cols
                t = doc.add_table(rows=rows, cols=item.cols)
                _widths(t, [width / item.cols] * item.cols)
                for i, opt in enumerate(item.options):
                    r, cidx = divmod(i, item.cols)
                    check_line(t.cell(r, cidx).paragraphs[0], opt, opt, gap="")
            elif isinstance(item, Table):
                rows = item.rows if isinstance(item.rows, list) else [""] * item.rows
                t = doc.add_table(rows=len(rows) + 1, cols=len(item.cols))
                _widths(t, [width * col[1] for col in item.cols])
                fixed_cols = [i for i, col in enumerate(item.cols) if col[2] == "fixed"]
                for ci, (title, frac, kind) in enumerate(item.cols):
                    label_cell(t.cell(0, ci), title)
                    _border(t.cell(0, ci), bottom=("single", 8, ink.hex[1:]))
                    for ri, row in enumerate(rows, start=1):
                        vals = row if isinstance(row, tuple) else (row,)
                        fixed = vals[fixed_cols.index(ci)] if ci in fixed_cols else ""
                        cell = t.cell(ri, ci)
                        t.rows[ri].height = Mm(6.5)
                        edges = {"bottom": ("single", 6, lc)}
                        if ci > 0:
                            edges["left"] = ("single", 6, lc)
                        _border(cell, **edges)
                        if kind == "fixed":
                            _run(cell.paragraphs[0], fixed, 8.5)
                        elif kind == "check":
                            cp = cell.paragraphs[0]
                            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                            _checkbox(cp, f"{title.replace(chr(173), '')} {ri}")
                # Kopfzeile wiederholen; kurze Tabellen nicht über einen Seitenwechsel teilen
                t.rows[0]._tr.get_or_add_trPr().append(_el("w:tblHeader"))
                for ri, tr in enumerate(t.rows):
                    tr._tr.get_or_add_trPr().append(_el("w:cantSplit"))
                    if len(rows) <= 10 and ri < len(rows):
                        for cell in tr.cells:
                            cell.paragraphs[0].paragraph_format.keep_with_next = True
                if item.legend:
                    p = doc.add_paragraph()
                    p.paragraph_format.space_before = Pt(3)
                    _run(p, item.legend, 8, False, _rgb(label))
            elif isinstance(item, Note):
                if item.boxed:
                    t = doc.add_table(rows=1, cols=1)
                    _widths(t, [width])
                    cell = t.cell(0, 0)
                    edge = ("single", 6, lc)
                    _border(cell, top=edge, left=edge, bottom=edge, right=edge)
                    for i, para in enumerate(item.text.split("\n")):
                        cp = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
                        cp.paragraph_format.space_before = Pt(3)
                        cp.paragraph_format.space_after = Pt(3)
                        _run(cp, para, 8, i == 0, _rgb(ink))
                else:
                    p = doc.add_paragraph()
                    p.paragraph_format.space_before = Pt(3)
                    _run(p, item.text, 8, False, _rgb(label))
            elif isinstance(item, Sketch):
                doc.add_picture(str(sketch_png), width=Mm(width))
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(4)
                _run(p, item.legend, 8, False, _rgb(label))
            elif isinstance(item, Sign):
                # je Partei: Ort/Datum, Abstand, Unterschrift (Bildfeld); dazwischen 10 mm
                doc.add_paragraph().paragraph_format.space_before = Pt(4)
                widths = [37, 4, 41, 10, 37, 4, 41] if av else [32, 4, 46, 10, 32, 4, 46]
                t = doc.add_table(rows=3, cols=7)
                _widths(t, widths)
                t.rows[1].height = Mm(15)
                date_label = _bi("Ort, Datum", "Place, date") if av else "Ort, Datum"
                sign_label = _bi("Unterschrift", "Signature") if av else "Unterschrift"
                for start, party in zip((0, 4), item.parties):
                    _run(t.cell(0, start).paragraphs[0], party, 9, True, _rgb(ink))
                    for ci in (start, start + 2):
                        _border(t.cell(1, ci), bottom=("single", 6, lc))
                    _picture_control(t.cell(1, start + 2).paragraphs[0], blank, widths[2] - 2, 11, f"Unterschrift {party}")
                    label_cell(t.cell(2, start), date_label)
                    label_cell(t.cell(2, start + 2), sign_label)

    name = "PaintFix Aviation" if av else "PaintFix"
    fp = sec.footer.paragraphs[0]
    _run(fp, f"{name} · {d.STRASSE} · {d.ORT} · {d.TELEFON}", 7, False, _rgb(label), caps=True)
    doc.core_properties.title = f"PaintFix · {spec.title}"
    doc.core_properties.author = "Chatifa"
    doc.save(str(path))
