"""
Briefpapier für Lexware Office (Auftrag 2026-10-03), je Marke eine zweiseitige A4-PDF in RGB:
Seite 1 ist der Hintergrund der ersten Belegseite, Seite 2 der aller Folgeseiten (so verwendet
Lexware das hochgeladene PDF, Hilfe-Artikel „Rechnungsvorlage: Firmenlogo und Briefpapier anpassen“).

Auf dem Briefpapier stehen nur Gestaltungselemente: Logo, Kontaktzeilen, Linie, Falz- und
Lochmarken nach DIN 5008 Form B. Bankverbindung, Steuernummer und Fußzeile gehören in die Felder von
Lexware, weil Angaben, die nur auf dem Briefpapier stehen, nicht in den Daten der E-Rechnung landen.
Absenderzeile, Anschrift und Infoblock setzt Lexware selbst; die Flächen bleiben frei.

Außerdem: Logo-PNGs für Layouts ohne Briefpapier (Lexware: PNG oder JPEG, max. 800 × 230 px,
max. 2 MB) und je Marke ein Rechnungsmuster: Es zeigt, wo Lexware schreibt und welche Angaben eine
Rechnung mit Umsatzsteuer braucht (Netto, MwSt., Brutto, Leistungsdatum, Zahlungsziel, Steuernummer).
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
        "line": b.CAR_RULE,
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
    b.draw_logo(c, b.mm(LEFT), _y(20.0), b.LOGO_LETTER, s["ink"], s["bg"], division, cmyk=False)
    lines = [
        f"{d.STRASSE} · {d.ORT}",
        d.TELEFON,
        f"{s['email']} · {s['web']}",
    ]
    # Kein Leitsatz: Das Briefpapier steht auf jeder Rechnung, der Aviation-Leitsatz ist offen.
    top = 15.8
    for line in lines:
        b.text(c, b.mm(RIGHT), _y(top), line, "PF-Regular", 7.6, s["text"].rgb(), align="right")
        top += 3.9
    _rule(c, 36.0, s["line"])
    _fold_marks(c, s["line"] if division == "aviation" else b.CAR_MUTED)


def _next_page(c, division):
    s = STYLE[division]
    b.draw_logo(c, b.mm(LEFT), _y(14.0), b.LOGO_LETTER_NEXT, s["ink"], s["bg"], division, cmyk=False)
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


def _eur(v: float) -> str:
    """Betrag im deutschen Format: 1.234,56 €."""
    return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + "\u00a0€"


def _car_lines():
    """Beispielpositionen mit den Website-Preisen (brutto, inkl. MwSt.) für Limousine & Kombi."""
    import json

    car = json.loads((b.ROOT / "content/fahrzeug.json").read_text(encoding="utf-8"))
    svc = {s["id"]: s for s in car["services"]}
    cls = car["vehicleClasses"][1]["label"]
    gross = [
        (f"Lackkorrektur einstufig, {cls}", svc["politur"]["p"][1]),
        (f"Innenaufbereitung, {cls}", svc["innen"]["p"][1]),
    ]
    return [(name, round(g / (1 + d.MWST / 100), 2)) for name, g in gross]


INVOICE = {
    "automotive": {
        "recipient": ["Erika Mustermann", "Musterstraße 1", "48143 Münster"],
        "info": [
            ("Rechnungsnr.", d.RECHNUNGSNR["automotive"]),
            ("Rechnungsdatum", "15.12.2026"),
            ("Leistungsdatum", "12.12.2026"),
            ("Kundennr.", "10001"),
        ],
        "title": f"Rechnung {d.RECHNUNGSNR['automotive']}",
        "intro": ["Vielen Dank für Ihren Auftrag. Wir berechnen folgende Leistungen:"],
        "head": ("Pos.", "Leistung", "Menge", "Einzelpreis", "Gesamt"),
        "sums": ("Nettobetrag", f"zzgl. {d.MWST} % MwSt.", "Gesamtbetrag"),
        "pay": [
            f"Zahlbar ohne Abzug innerhalb von {d.ZAHLUNGSZIEL_TAGE} Tagen, bis zum 29.12.2026.",
            "Bitte geben Sie bei der Überweisung die Rechnungsnummer an.",
        ],
    },
    "aviation": {
        "recipient": ["Muster Aviation GmbH", "Flugbetrieb", "Flughafenstraße 1", "40474 Düsseldorf"],
        "info": [
            ("Rechnungsnr. / Invoice no.", d.RECHNUNGSNR["aviation"]),
            ("Rechnungsdatum / Invoice date", "15.12.2026"),
            ("Leistungsdatum / Date of service", "10.12.2026"),
            ("Kundennr. / Customer no.", "20001"),
        ],
        "title": f"Rechnung / Invoice {d.RECHNUNGSNR['aviation']}",
        "intro": [
            "Für die Arbeiten an D-ABCD (Challenger 350) laut Arbeitsbericht 2026-014 berechnen wir:",
            "For the work on D-ABCD (Challenger 350) as per work report 2026-014 we invoice:",
        ],
        "head": ("Pos.", "Leistung / Service", "Menge / Qty", "Einzelpreis / Unit", "Gesamt / Total"),
        "sums": ("Nettobetrag / Net amount", f"zzgl. {d.MWST} % MwSt. / VAT {d.MWST} %", "Gesamtbetrag / Total"),
        "pay": [
            f"Zahlbar ohne Abzug innerhalb von {d.ZAHLUNGSZIEL_TAGE} Tagen, bis zum 29.12.2026.",
            f"Payable without deduction within {d.ZAHLUNGSZIEL_TAGE} days, by 29 December 2026.",
        ],
    },
}


def _sample_content(c, division):
    """
    Rechnungsmuster in Grau, nur zur Ansicht: zeigt, wo Lexware Anschrift, Infoblock, Positionen und
    Fußzeile schreibt und welche Pflichtangaben eine Rechnung mit Umsatzsteuer braucht (§ 14 UStG).
    Aviation zweisprachig. Beträge Aviation sind Platzhalter (die Website nennt keine Preise).
    """
    s = STYLE[division]
    inv = INVOICE[division]
    grey = b.Color("#6b7079").rgb()
    dark = b.Color("#2a2d31").rgb()

    def t(x, top, txt, size=9.0, col=dark, font="PF-Regular", align="left"):
        b.text(c, b.mm(x), _y(top), txt, font, size, col, align=align)

    # DIN 5008 Form B: Anschriftfeld ab 45 mm von oben, 20 mm von links; Text ab 25 mm.
    t(LEFT, 50.0, f"{s['name']} · Inh. {d.NAME} · {d.STRASSE} · {d.ORT}", 6.5, grey)
    for i, line in enumerate(inv["recipient"]):
        t(LEFT, 62.0 + i * 4.6, line)
    small = 7.6 if division == "aviation" else 8.0
    for i, (k, v) in enumerate(inv["info"]):
        t(122.0 if division == "aviation" else 130.0, 55.0 + i * 4.6, k, small, grey)
        t(RIGHT, 55.0 + i * 4.6, v, small, dark, align="right")
    t(LEFT, 103.0, inv["title"], 14.0, dark, "PF-SemiBold")
    for i, line in enumerate(inv["intro"]):
        t(LEFT, 111.0 + i * 4.4, line, 8.6)

    if division == "automotive":
        lines = [(name, 1, net) for name, net in _car_lines()]
    else:
        names = [("Trockenwäsche außen / Exterior dry wash", 1), ("Kabinen-Grundreinigung / Deep cabin clean", 1)]
        lines = [(n, q, None) for n, q in names]
    top = 120.0 + 4.4 * (len(inv["intro"]) - 1)
    _rule(c, top, s["line"], 0.4)
    head = inv["head"]
    cols = [(LEFT, "left"), (LEFT + 9.0, "left"), (132.0, "right"), (160.0, "right"), (RIGHT, "right")]
    for (x, al), h in zip(cols, head):
        t(x, top + 5.0, h, 7.2, grey, align=al)
    _rule(c, top + 8.0, s["line"], 0.4)
    y = top + 14.0
    for i, (name, qty, net) in enumerate(lines, start=1):
        price = _eur(net) if net is not None else "0.000,00\u00a0€"
        total = _eur(net * qty) if net is not None else "0.000,00\u00a0€"
        for (x, al), v in zip(cols, (str(i), name, str(qty), price, total)):
            t(x, y, v, 8.6, dark, align=al)
        y += 6.0
    _rule(c, y - 2.0, s["line"], 0.4)

    if division == "automotive":
        net = round(sum(n * q for _, q, n in lines), 2)
        vat = round(net * d.MWST / 100, 2)
        amounts = [_eur(net), _eur(vat), _eur(net + vat)]
    else:
        amounts = ["0.000,00\u00a0€"] * 3
    y += 4.0
    for i, (k, v) in enumerate(zip(inv["sums"], amounts)):
        bold = i == 2
        font = "PF-SemiBold" if bold else "PF-Regular"
        t(160.0, y, k, 8.6, dark, font, align="right")
        t(RIGHT, y, v, 8.6, dark, font, align="right")
        y += 5.2
    y += 4.0
    for line in inv["pay"]:
        t(LEFT, y, line, 8.6)
        y += 4.4

    # Fußzeile aus den Lexware-Feldern (Firmendaten, Bank, Steuer). Pflicht: Steuernummer oder USt-IdNr.
    cols = [
        [s["name"], f"Inh. {d.NAME}", d.RECHTSFORM, f"{d.STRASSE}, {d.ORT}"],
        [d.TELEFON, s["email"], s["web"]],
        [f"Bank: {d.BANK}", f"IBAN: {d.IBAN}", f"BIC: {d.BIC}"],
        [f"Steuernummer: {d.STEUERNUMMER}", f"USt-IdNr.: {d.UST_ID}"],
    ]
    for ci, col in enumerate(cols):
        for li, line in enumerate(col):
            t(LEFT + ci * 42.0, 274.0 + li * 3.6, line, 6.6, grey)


def sample(path, division):
    """Briefpapier mit Rechnungsmuster (Seite 1) und Folgeseite (Seite 2)."""
    b.register_fonts()
    c = canvas.Canvas(str(path), pagesize=A4, initialFontName="PF-Regular")
    c.setTitle(f"{STYLE[division]['name']} · Rechnungsmuster (Entwurf)")
    c.setAuthor("Chatifa")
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
