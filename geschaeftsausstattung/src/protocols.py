"""
Protokollvorlagen (Auftrag 2026-10-03: „Paket mit 3 Protokollvorlagen, als ausfüllbares PDF oder
Word-Dokument“). Eine Beschreibung je Protokoll (SPECS) erzeugt beide Formate:

- ausfüllbares PDF (AcroForm-Felder, am Bildschirm oder ausgedruckt nutzbar), Markenschriften
- Word (.docx) zum Anpassen, Arial (Markenschriften sind auf fremden Rechnern nicht installiert)

Leistungsnamen kommen aus content/ der Website (fahrzeug.json, aviation.json), damit Protokoll und
Website dieselben Begriffe verwenden. Inhalte und Felder sind ein Vorschlag von Chatifa, bis
PaintFix sie freigibt (Mitwirkungspflicht „Protokolle“).
"""

import json
import re
from dataclasses import dataclass, field

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from reportlab.lib.colors import white
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

import brand as b
import daten as d

CAR = json.loads((b.ROOT / "content/fahrzeug.json").read_text(encoding="utf-8"))
AV = json.loads((b.ROOT / "content/aviation.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- Beschreibungssprache


@dataclass
class Text:
    label: str
    width: float  # Anteil der Zeilenbreite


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
    text: str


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
class Sign:
    """Unterschriftenzeile mit zwei Parteien."""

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


SPECS = [
    Spec(
        slug="protokoll-fahrzeugannahme-uebergabe",
        title="Fahrzeugannahme und Übergabe",
        subtitle="Mit Fotoprotokoll",
        division="automotive",
        sections=[
            Section(
                "Auftrag",
                [_row(Text("Auftragsnr.", 0.25), Text("Datum Annahme", 0.25), Text("Uhrzeit", 0.2), Text("Fertig voraussichtlich", 0.3))],
            ),
            Section("Kunde", [_row(Text("Name", 0.4), Text("Telefon", 0.3), Text("E-Mail", 0.3))]),
            Section(
                "Fahrzeug",
                [
                    _row(Text("Marke und Modell", 0.4), Text("Kennzeichen", 0.2), Text("Farbe", 0.2), Text("Kilometerstand", 0.2)),
                    _row(Checks("Fahrzeugklasse", [c["label"] for c in CAR["vehicleClasses"]])),
                ],
            ),
            Section(
                "Leistungen",
                [
                    Grid(_car_services(), cols=3),
                    Grid([x["name"] for x in CAR["extras"]], cols=2),
                    _row(Text("Details (z. B. Stufen der Politur, Standzeit der Keramik)", 0.7), Text("Festpreis (€)", 0.3)),
                    Grid(["Festpreis vor Beginn mit dem Kunden vereinbart"], cols=1),
                ],
            ),
            Section(
                "Zustand bei Annahme",
                [
                    Table(
                        [("Bauteil", 0.3, "text"), ("Befund", 0.52, "text"), ("Foto-Nr.", 0.18, "text")],
                        rows=5,
                        legend="Befund: K Kratzer · S Steinschlag · D Delle · L Lackschaden · F Fleck · G Gebrauchsspur",
                    )
                ],
            ),
            Section(
                "Fotoprotokoll und Annahme",
                [
                    _row(
                        Text("Fotos (Anzahl)", 0.17),
                        Text("Ablage (Ordner, Dateiname)", 0.33),
                        Text("Schlüssel", 0.13),
                        Text("Gegenstände im Fahrzeug", 0.37),
                    ),
                    Sign("Annahme", ("Kunde", "PaintFix")),
                ],
            ),
            Section(
                "Übergabe",
                [
                    _row(Text("Datum Übergabe", 0.25), Text("Uhrzeit", 0.2), Text("Fotos bei Übergabe (Anzahl)", 0.25), Text("Ablage", 0.3)),
                    Area("Durchgeführte Arbeiten", 4),
                    Area("Abweichungen vom Auftrag", 3),
                    _row(Text("Endbetrag (€)", 0.3)),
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
            Section(
                "Kunde und Fahrzeug",
                [
                    _row(Text("Name", 0.4), Text("Telefon", 0.3), Text("E-Mail", 0.3)),
                    _row(Text("Marke und Modell", 0.35), Text("Kennzeichen", 0.2), Text("Kilometerstand", 0.2), Text("Erstzulassung", 0.25)),
                ],
            ),
            Section(
                "Leasing",
                [
                    _row(Text("Leasinggeber", 0.4), Text("Vertragsnr.", 0.3), Text("Rückgabetermin", 0.3)),
                    Grid(["Schadenkatalog des Leasinggebers liegt vor"], cols=1),
                ],
            ),
            Section(
                "Befunde",
                [
                    Table(
                        [
                            ("Nr.", 0.06, "fixed"),
                            ("Bauteil", 0.19, "text"),
                            ("Befund", 0.25, "text"),
                            ("Gebrauchs\u00adspur", 0.13, "check"),
                            ("Schaden", 0.09, "check"),
                            ("Beheben", 0.09, "check"),
                            ("Festpreis €", 0.11, "text"),
                            ("Foto", 0.08, "text"),
                        ],
                        rows=[str(i) for i in range(1, 13)],
                    ),
                    Note(
                        "Die Einstufung richtet sich nach dem Schadenkatalog des Leasinggebers. Verbindlich "
                        "bewertet der Gutachter bei der Rückgabe."
                    ),
                ],
            ),
            Section(
                "Freigabe",
                [
                    _row(Text("Freigegebene Positionen (Nr.)", 0.45), Text("Summe Festpreis (€)", 0.25), Text("Fertig bis", 0.3)),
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
                [_row(Text(_bi("Bericht-Nr.", "Report no."), 0.25), Text(_bi("Datum", "Date"), 0.25), Text(_bi("Auftraggeber", "Customer"), 0.5))],
            ),
            Section(
                _bi("Luftfahrzeug", "Aircraft"),
                [
                    _row(Text(_bi("Muster", "Type"), 0.3), Text(_bi("Kennzeichen", "Registration"), 0.25), Text(_bi("Ort (ICAO)", "Location"), 0.2), Text(_bi("Position", "Stand"), 0.25)),
                    _row(Text(_bi("Beginn (UTC)", "Start"), 0.25), Text(_bi("Ende (UTC)", "End"), 0.25), Text(_bi("Ansprechpartner Ops", "Ops contact"), 0.5)),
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
                _bi("Material und Befunde", "Materials and findings"),
                [
                    _row(Text(_bi("Eingesetzte Produkte", "Products used"), 1.0)),
                    Area(_bi("Befunde, an Technik gemeldet", "Findings reported to maintenance"), 2),
                ],
            ),
            Section(
                _bi("Dokumentation und Freigabe", "Documentation and sign-off"),
                [
                    _row(
                        Text(_bi("Fotos", "Photos"), 0.14),
                        Text(_bi("Ablage", "Storage"), 0.28),
                        Text(_bi("Fertigmeldung UTC", "Release UTC"), 0.3),
                        Text(_bi("An", "To"), 0.28),
                    ),
                    Sign(_bi("Freigabe", "Sign-off"), ("PaintFix Aviation", "Crew / Ops")),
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
    if division == "aviation":
        return b.AV_NAVY, b.AV_GOLD_LINE, b.AV_MUTED, b.AV_GOLD
    return b.CAR_INK, b.CAR_LINE, b.CAR_MUTED, b.CAR_RED


class _Pdf:
    def __init__(self, spec: Spec, path):
        b.register_fonts()
        self.s = spec
        self.ink, self.line, self.muted, self.accent = _colors(spec.division)
        self.c = canvas.Canvas(str(path), pagesize=A4, initialFontName="PF-Regular")
        self.c.setTitle(f"PaintFix · {spec.title}")
        self.c.setAuthor("Chatifa")
        self.page = 0
        self.names: dict[str, int] = {}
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

    def _new_page(self, first=False):
        c = self.c
        if not first:
            self._footer()
            c.showPage()
        self.page += 1
        if first:
            b.draw_logo(c, self.X(ML), self.Y(MT + 3), 8.5, self.ink, b.CAR_BG, self.s.division, cmyk=False)
            b.mono_label(c, self.X(210 - MR), self.Y(MT + 4.2), "Protokoll · Version 1", 6.2, self.muted.rgb(), align="right")
            if self.s.division == "aviation":
                w = b.text(c, self.X(ML), self.Y(MT + 20), self.s.title, "Serif", 24, self.ink.rgb())
                b.text(c, self.X(ML) + w + 8, self.Y(MT + 20), self.s.accent_title, "Serif-Italic", 24, self.ink.rgb())
            else:
                b.text(c, self.X(ML), self.Y(MT + 20), self.s.title, "PF-SemiBold", 20, self.ink.rgb(), tracking=-0.3)
            b.mono_label(c, self.X(ML), self.Y(MT + 26.5), self.s.subtitle, 6.5, self.muted.rgb())
            self.y = MT + 31
        else:
            b.draw_logo(c, self.X(ML), self.Y(MT + 2), 6.5, self.ink, b.CAR_BG, self.s.division, cmyk=False)
            b.mono_label(c, self.X(210 - MR), self.Y(MT + 3), self.s.title, 6.2, self.muted.rgb(), align="right")
            self.y = MT + 12

    def _footer(self):
        name = "PaintFix Aviation" if self.s.division == "aviation" else "PaintFix"
        b.mono_label(self.c, self.X(ML), self.Y(297 - 10), f"{name} · {d.STRASSE} · {d.ORT} · {d.TELEFON}", 5.6, self.muted.rgb())
        b.mono_label(self.c, self.X(210 - MR), self.Y(297 - 10), f"Seite {self.page}", 5.6, self.muted.rgb(), align="right")

    def _need(self, h):
        if self.y + h > 297 - MB:
            self._new_page()

    def _hline(self, x1, x2, top, color=None, w=0.5):
        c = self.c
        c.setStrokeColor((color or self.line).rgb())
        c.setLineWidth(w)
        c.line(self.X(x1), self.Y(top), self.X(x2), self.Y(top))

    def _textfield(self, label, x, top, w, h=6.0, multiline=False):
        self.c.acroForm.textfield(
            name=self._name(label),
            tooltip=label.replace("\u00ad", ""),
            x=self.X(x),
            y=self.Y(top + h),
            width=b.mm(w),
            height=b.mm(h),
            fontName="Helvetica",
            fontSize=9 if not multiline else 9,
            borderWidth=0,
            fillColor=white,
            textColor=self.ink.rgb(),
            fieldFlags="multiline" if multiline else "",
        )

    def _checkbox(self, label, x, top, size=3.6):
        self.c.acroForm.checkbox(
            name=self._name(label),
            tooltip=label.replace("\u00ad", ""),
            x=self.X(x),
            y=self.Y(top + size),
            size=b.mm(size),
            buttonStyle="check",
            borderColor=self.muted.rgb(),
            fillColor=white,
            textColor=self.ink.rgb(),
            borderWidth=0.6,
            forceBorder=True,
        )

    def section(self, sec: Section):
        if sec.page_break and self.y > MT + 40:
            self._new_page()
        self._need(16)
        self.y += 3.5
        c = self.c
        c.setFillColor(self.accent.rgb())
        c.rect(self.X(ML), self.Y(self.y + 0.4), b.mm(1.6), b.mm(1.6), stroke=0, fill=1)
        b.mono_label(c, self.X(ML + 3.2), self.Y(self.y + 0.4), sec.title, 7.0, self.ink.rgb(), font="Mono-Medium")
        self._hline(ML, 210 - MR, self.y + 2.4, self.line, 0.6)
        self.y += 5.5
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

    def row(self, fields):
        self._need(12)
        x = ML
        for f in fields:
            w = f.width * CW - (GAP if f is not fields[-1] else 0)
            if isinstance(f, Text):
                b.mono_label(self.c, self.X(x), self.Y(self.y + 2.4), f.label, 5.8, self.muted.rgb())
                self._textfield(f.label, x, self.y + 3.2, w)
                self._hline(x, x + w, self.y + 9.2)
            elif isinstance(f, Checks):
                b.mono_label(self.c, self.X(x), self.Y(self.y + 2.4), f.label, 5.8, self.muted.rgb())
                ox = x
                for opt in f.options:
                    self._checkbox(f"{f.label} {opt}", ox, self.y + 4.6)
                    b.text(self.c, self.X(ox + 5.2), self.Y(self.y + 7.6), opt, "PF-Regular", 8.6, self.ink.rgb())
                    ox += 5.2 + b.tracked_width(opt, "PF-Regular", 8.6, 0) / b.mm(1) + 8
            x += w + GAP
        self.y += 11.2

    def area(self, a: Area):
        h = 3.2 + a.lines * 6.0
        self._need(h + 2)
        b.mono_label(self.c, self.X(ML), self.Y(self.y + 2.4), a.label, 5.8, self.muted.rgb())
        self._textfield(a.label, ML, self.y + 3.2, CW, h=a.lines * 6.0, multiline=True)
        for i in range(1, a.lines + 1):
            self._hline(ML, 210 - MR, self.y + 3.2 + i * 6.0)
        self.y += h + 3

    def grid(self, g: Grid):
        rows = (len(g.options) + g.cols - 1) // g.cols
        self._need(rows * 6.0 + 2)
        colw = CW / g.cols
        for i, opt in enumerate(g.options):
            r, col = divmod(i, g.cols)
            x = ML + col * colw
            top = self.y + r * 6.0
            self._checkbox(opt, x, top + 0.6)
            b.text(self.c, self.X(x + 5.2), self.Y(top + 3.6), opt, "PF-Regular", 8.6, self.ink.rgb())
        self.y += rows * 6.0 + 2.0

    def table(self, t: Table):
        rows = t.rows if isinstance(t.rows, list) else [""] * t.rows
        rh, hh = 6.6, 7.0
        self._need(hh + rh * min(len(rows), 4))

        def header():
            x = ML
            for title, frac, _ in t.cols:
                w = frac * CW
                label = title.replace("\u00ad", "")
                b.mono_label(self.c, self.X(x + 1.2), self.Y(self.y + 4.6), label, 5.6, self.muted.rgb())
                x += w
            self._hline(ML, 210 - MR, self.y + hh, self.ink, 0.6)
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
                    b.text(self.c, self.X(x + 1.2), self.Y(self.y + 4.4), next(values), "PF-Regular", 8.0, self.ink.rgb())
                elif kind == "check":
                    self._checkbox(f"{title} {fixed or ri + 1}", x + w / 2 - 1.8, self.y + 1.5)
                else:
                    self._textfield(f"{title} {fixed or ri + 1}", x + 0.6, self.y + 0.4, w - 1.2, h=rh - 0.8)
                if ci > 0:
                    self.c.setStrokeColor(self.line.rgb())
                    self.c.setLineWidth(0.4)
                    self.c.line(self.X(x), self.Y(self.y), self.X(x), self.Y(self.y + rh))
                x += w
            self._hline(ML, 210 - MR, self.y + rh)
            self.y += rh
        if t.legend:
            self.y += 2
            b.text(self.c, self.X(ML), self.Y(self.y + 2.6), t.legend, "PF-Regular", 7.2, self.muted.rgb())
            self.y += 4
        self.y += 2.5

    def note(self, n: Note):
        self._need(9)
        words, line, lines = n.text.split(), "", []
        for w_ in words:
            test = f"{line} {w_}".strip()
            if b.tracked_width(test, "PF-Regular", 7.6, 0) > b.mm(CW):
                lines.append(line)
                line = w_
            else:
                line = test
        lines.append(line)
        for i, ln in enumerate(lines):
            b.text(self.c, self.X(ML), self.Y(self.y + 3 + i * 3.6), ln, "PF-Regular", 7.6, self.muted.rgb())
        self.y += 3 + len(lines) * 3.6 + 1

    def sign(self, s: Sign):
        self._need(20)
        self.y += 1
        colw = (CW - 10) / 2
        for i, party in enumerate(s.parties):
            x = ML + i * (colw + 10)
            self._textfield(f"{s.title} {party} Ort Datum", x, self.y + 2, colw * 0.45)
            self._hline(x, x + colw, self.y + 13)
            b.mono_label(self.c, self.X(x), self.Y(self.y + 16.2), f"Ort, Datum · Unterschrift {party}", 5.8, self.muted.rgb())
        self.y += 19

    def save(self):
        for sec in self.s.sections:
            self.section(sec)
        self._footer()
        self.c.showPage()
        self.c.save()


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


def docx(spec: Spec, path, logo_png):
    ink, line, muted, accent = _colors(spec.division)
    lc = line.hex[1:]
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

    doc.add_picture(str(logo_png), width=Mm(55))
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    _run(p, spec.title, 18, True, _rgb(ink))
    if spec.accent_title:
        r = _run(p, f"  {spec.accent_title}", 18, False, _rgb(ink))
        r.font.italic = True
    p = doc.add_paragraph()
    _run(p, spec.subtitle, 7.5, False, _rgb(muted), caps=True)

    def heading(title):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(4)
        _run(h, "■ ", 7, False, _rgb(accent))
        _run(h, title, 8, True, _rgb(ink), caps=True)

    def label_cell(cell, text):
        cp = cell.paragraphs[0]
        _run(cp, text, 6.5, False, _rgb(muted), caps=True)  # weicher Trennstrich bleibt für Word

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
                    if isinstance(f, Text):
                        label_cell(t.cell(0, i), f.label)
                        t.rows[1].height = Mm(7)
                        _border(t.cell(1, i), bottom=("single", 4, lc))
                    else:
                        label_cell(t.cell(0, i), f.label)
                        cp = t.cell(1, i).paragraphs[0]
                        _run(cp, "   ".join(f"☐ {o}" for o in f.options), 9)
            elif isinstance(item, Area):
                p = doc.add_paragraph()
                _run(p, item.label, 6.5, False, _rgb(muted), caps=True)
                t = doc.add_table(rows=item.lines, cols=1)
                _widths(t, [width])
                for r in range(item.lines):
                    t.rows[r].height = Mm(6.5)
                    _border(t.cell(r, 0), bottom=("single", 4, lc))
            elif isinstance(item, Grid):
                rows = (len(item.options) + item.cols - 1) // item.cols
                t = doc.add_table(rows=rows, cols=item.cols)
                _widths(t, [width / item.cols] * item.cols)
                for i, opt in enumerate(item.options):
                    r, cidx = divmod(i, item.cols)
                    _run(t.cell(r, cidx).paragraphs[0], f"☐  {opt}", 9)
            elif isinstance(item, Table):
                rows = item.rows if isinstance(item.rows, list) else [""] * item.rows
                t = doc.add_table(rows=len(rows) + 1, cols=len(item.cols))
                _widths(t, [width * col[1] for col in item.cols])
                for ci, (title, frac, kind) in enumerate(item.cols):
                    label_cell(t.cell(0, ci), title)
                    _border(t.cell(0, ci), bottom=("single", 6, ink.hex[1:]))
                    fixed_cols = [i for i, col in enumerate(item.cols) if col[2] == "fixed"]
                    for ri, row in enumerate(rows, start=1):
                        vals = row if isinstance(row, tuple) else (row,)
                        fixed = vals[fixed_cols.index(ci)] if ci in fixed_cols else ""
                        cell = t.cell(ri, ci)
                        t.rows[ri].height = Mm(6.5)
                        edges = {"bottom": ("single", 4, lc)}
                        if ci > 0:
                            edges["left"] = ("single", 4, lc)
                        _border(cell, **edges)
                        if kind == "fixed":
                            _run(cell.paragraphs[0], fixed, 8.5)
                        elif kind == "check":
                            cp = cell.paragraphs[0]
                            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                            _run(cp, "☐", 9)
                if item.legend:
                    p = doc.add_paragraph()
                    p.paragraph_format.space_before = Pt(3)
                    _run(p, item.legend, 7.5, False, _rgb(muted))
            elif isinstance(item, Note):
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(3)
                _run(p, item.text, 7.5, False, _rgb(muted))
            elif isinstance(item, Sign):
                t = doc.add_table(rows=2, cols=3)
                _widths(t, [82, 10, 82])
                for i, party in zip((0, 2), item.parties):
                    t.rows[0].height = Mm(14)
                    _border(t.cell(0, i), bottom=("single", 4, lc))
                    label_cell(t.cell(1, i), f"Ort, Datum · Unterschrift {party}")

    name = "PaintFix Aviation" if spec.division == "aviation" else "PaintFix"
    fp = sec.footer.paragraphs[0]
    _run(fp, f"{name} · {d.STRASSE} · {d.ORT} · {d.TELEFON}", 6.5, False, _rgb(muted), caps=True)
    doc.core_properties.title = f"PaintFix · {spec.title}"
    doc.core_properties.author = "Chatifa"
    doc.save(str(path))
