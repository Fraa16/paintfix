"""
Briefpapier für Lexware Office (Auftrag 2026-10-03), je Marke eine zweiseitige A4-PDF in RGB:
Seite 1 ist der Hintergrund der ersten Belegseite, Seite 2 der aller Folgeseiten (so verwendet
Lexware das hochgeladene PDF, Hilfe-Artikel „Rechnungsvorlage: Firmenlogo und Briefpapier anpassen“).

Auf dem Briefpapier stehen nur Gestaltungselemente: Logo, Kontaktzeilen, Linie, Falz- und
Lochmarken nach DIN 5008 Form B. Bankverbindung, Steuernummer und Fußzeile gehören in die Felder von
Lexware, weil Angaben, die nur auf dem Briefpapier stehen, nicht in den Daten der E-Rechnung landen.
Absenderzeile, Anschrift und Infoblock setzt Lexware selbst; die Flächen bleiben frei.

Außerdem: Logo-PNGs für Layouts ohne Briefpapier (Lexware: PNG oder JPEG, max. 800 × 230 px,
max. 2 MB) und eine Vorschau mit Beispielinhalt, damit sichtbar ist, wo Lexware schreibt.
"""

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

import brand as b
import daten as d

PW, PH = 210.0, 297.0
LEFT, RIGHT = 25.0, 190.0  # Textkante links (DIN 5008) und rechts


def _y(top_mm):
    """Abstand von oben in mm → PDF-Koordinate."""
    return b.mm(PH - top_mm)


STYLE = {
    "automotive": {
        "ink": b.CAR_INK,
        "text": b.CAR_TEXT,
        "muted": b.CAR_MUTED,
        "line": b.CAR_LINE,
        "bg": b.CAR_BG,
        "email": d.EMAIL_AUTO,
        "web": d.WEB_AUTO,
        "name": "PaintFix",
    },
    "aviation": {
        "ink": b.AV_NAVY,
        "text": b.AV_MUTED,
        "muted": b.AV_MUTED,
        "line": b.AV_GOLD_LINE,
        "bg": b.CAR_BG,
        "email": d.EMAIL_AV,
        "web": d.WEB_AV,
        "name": "PaintFix Aviation",
    },
}


def _fold_marks(c, color: b.Color):
    c.saveState()
    c.setStrokeColor(color.rgb())
    c.setLineWidth(0.4)
    for top, length in ((105.0, 5.0), (148.5, 7.0), (210.0, 5.0)):
        c.line(b.mm(3), _y(top), b.mm(3 + length), _y(top))
    c.restoreState()


def _rule(c, top, color: b.Color, width=0.5):
    c.saveState()
    c.setStrokeColor(color.rgb())
    c.setLineWidth(width)
    c.line(b.mm(LEFT), _y(top), b.mm(RIGHT), _y(top))
    c.restoreState()


def _first_page(c, division):
    s = STYLE[division]
    b.draw_logo(c, b.mm(LEFT), _y(20.0), 10.0, s["ink"], s["bg"], division, cmyk=False)
    lines = [
        f"{d.STRASSE} · {d.ORT}",
        d.TELEFON,
        f"{s['email']} · {s['web']}",
    ]
    top = 15.8
    if division == "aviation":
        # Leitsatz in Instrument Serif, Kursiv nur als Akzent (Designregel 3).
        first, accent = d.CLAIM_AV
        w2 = b.tracked_width(accent, "Serif-Italic", 11, 0)
        b.text(c, b.mm(RIGHT) - w2, _y(top), accent, "Serif-Italic", 11, s["ink"].rgb())
        b.text(c, b.mm(RIGHT) - w2 - 3, _y(top), first, "Serif", 11, s["ink"].rgb(), align="right")
        top += 5.2
    for line in lines:
        b.text(c, b.mm(RIGHT), _y(top), line, "PF-Regular", 7.6, s["text"].rgb(), align="right")
        top += 3.9
    _rule(c, 36.0, s["line"])
    _fold_marks(c, s["line"] if division == "aviation" else b.CAR_MUTED)


def _next_page(c, division):
    s = STYLE[division]
    b.draw_logo(c, b.mm(LEFT), _y(14.0), 7.0, s["ink"], s["bg"], division, cmyk=False)
    _rule(c, 22.0, s["line"])


def letterhead(path, division):
    b.register_fonts()
    c = canvas.Canvas(str(path), pagesize=A4, initialFontName="PF-Regular")
    c.setTitle(f"{STYLE[division]['name']} · Briefpapier für Lexware (Entwurf)")
    c.setAuthor("Chatifa")
    _first_page(c, division)
    c.showPage()
    _next_page(c, division)
    c.showPage()
    c.save()


def _sample_content(c, division):
    """Beispielinhalt in Grau, nur für die Vorschau: wo Lexware Anschrift, Infoblock, Text schreibt."""
    s = STYLE[division]
    grey = b.Color("#8a8f96").rgb()
    dark = b.Color("#2a2d31").rgb()

    def t(x, top, txt, size=9.0, col=dark, font="PF-Regular", align="left"):
        b.text(c, b.mm(x), _y(top), txt, font, size, col, align=align)

    # DIN 5008 Form B: Anschriftfeld ab 45 mm von oben, 20 mm von links; Text ab 25 mm.
    t(LEFT, 50.0, f"{s['name']} · {d.STRASSE} · {d.ORT}", 6.5, grey)
    for i, line in enumerate(["Musterkunde GmbH", "Frau Erika Mustermann", "Musterstraße 1", "48143 Münster"]):
        t(LEFT, 62.0 + i * 4.6, line)
    for i, (k, v) in enumerate([("Rechnungsnr.", "RE-2026-0001"), ("Datum", "03.12.2026"), ("Kundennr.", "10001")]):
        t(125.0, 55.0 + i * 4.6, k, 8.0, grey)
        t(RIGHT, 55.0 + i * 4.6, v, 8.0, dark, align="right")
    t(LEFT, 103.0, "Rechnung", 15.0, dark, "PF-SemiBold")
    t(LEFT, 112.0, "Vielen Dank für Ihren Auftrag. Wir stellen Ihnen folgende Leistungen in Rechnung:", 9.0)
    rows = {
        "automotive": [
            ("Lackkorrektur, Limousine & Kombi", "299,00 €"),
            ("Innenaufbereitung, Limousine & Kombi", "139,00 €"),
        ],
        "aviation": [
            ("Trockenwäsche außen, Challenger 350", "000,00 €"),
            ("Kabinen-Grundreinigung, 8 Sitze", "000,00 €"),
        ],
    }[division]
    total = "438,00 €" if division == "automotive" else "000,00 €"
    _rule(c, 120.0, s["line"], 0.4)
    t(LEFT, 125.0, "Leistung", 8.0, grey)
    t(RIGHT, 125.0, "Betrag", 8.0, grey, align="right")
    _rule(c, 128.0, s["line"], 0.4)
    for i, (k, v) in enumerate(rows):
        t(LEFT, 134.0 + i * 6.0, k)
        t(RIGHT, 134.0 + i * 6.0, v, align="right")
    _rule(c, 144.0, s["line"], 0.4)
    t(LEFT, 150.0, "Gesamtbetrag", 9.0, dark, "PF-SemiBold")
    t(RIGHT, 150.0, total, 9.0, dark, "PF-SemiBold", align="right")
    t(LEFT, 160.0, "Gemäß § 19 UStG wird keine Umsatzsteuer berechnet.", 8.5, grey)
    # Fußzeile aus den Lexware-Feldern (Firmendaten, Bank, Steuer)
    cols = [
        [s["name"], f"Inh. {d.NAME}", f"{d.STRASSE}, {d.ORT}"],
        [d.TELEFON, s["email"], s["web"]],
        ["Bank: folgt", "IBAN: folgt", "Steuernummer: folgt"],
    ]
    for ci, col in enumerate(cols):
        for li, line in enumerate(col):
            t(LEFT + ci * 58.0, 276.0 + li * 3.6, line, 6.8, grey)


def sample(path, division):
    b.register_fonts()
    c = canvas.Canvas(str(path), pagesize=A4, initialFontName="PF-Regular")
    _first_page(c, division)
    _sample_content(c, division)
    c.showPage()
    _next_page(c, division)
    c.showPage()
    c.save()


def logo_pdf(path, division):
    """Logo allein (für das PNG zum Hochladen in Lexware)."""
    b.register_fonts()
    size = 20.0
    w = b.logo_width(size, division)
    h = 1.3 * size
    c = canvas.Canvas(str(path), pagesize=(w, h), initialFontName="PF-Regular")
    s = STYLE[division]
    b.draw_logo(c, 0, h / 2, size, s["ink"], s["bg"], division, cmyk=False)
    c.showPage()
    c.save()
