"""
Visitenkarten (Auftrag 2026-10-03): 85 × 55 mm, 2 mm Beschnitt rundum, CMYK, Vorder- und Rückseite
als zwei Seiten einer PDF je Marke. TrimBox und BleedBox sind gesetzt. Sicherheitsabstand 4 mm.

Automotive: Vorderseite Tiefschwarz mit der Lichtkante der Website (Haarlinie bei 70 %, rechts eine
zweite Schwarzfläche wie Vorher/Nachher), Leitsatz und Logo; Rückseite Weiß mit Kontakt.
Aviation: Vorderseite Navy mit Leitsatz in Instrument Serif (Kursiv nur als Akzentzeile) und Logo;
Rückseite Creme mit Kontakt. Der QR-Code kommt nach der Domain-Entscheidung auf die Rückseite,
bis dahin ist die Fläche markiert.
"""

from reportlab.pdfgen import canvas

import brand as b
import daten as d

W, H, BLEED, SAFE = 85.0, 55.0, 2.0, 4.0


def _page(c):
    c.setPageSize((b.mm(W + 2 * BLEED), b.mm(H + 2 * BLEED)))
    o = b.mm(BLEED)
    c.setTrimBox((o, o, o + b.mm(W), o + b.mm(H)))
    c.setBleedBox((0, 0, b.mm(W + 2 * BLEED), b.mm(H + 2 * BLEED)))


def _xy(x, y):
    """Koordinaten in mm ab linker unterer Ecke des Endformats."""
    return b.mm(BLEED + x), b.mm(BLEED + y)


def _fill(c, color: b.Color, x=-BLEED, y=-BLEED, w=W + 2 * BLEED, h=H + 2 * BLEED):
    c.setFillColor(color.print())
    px, py = _xy(x, y)
    c.rect(px, py, b.mm(w), b.mm(h), stroke=0, fill=1)


def _qr_placeholder(c, x, y, size, line: b.Color, label: b.Color):
    """Markierte Fläche für den QR-Code (folgt mit der Domain)."""
    px, py = _xy(x, y)
    c.saveState()
    c.setStrokeColor(line.print())
    c.setLineWidth(0.4)
    c.setDash(1.2, 1.2)
    c.rect(px, py, b.mm(size), b.mm(size), stroke=1, fill=0)
    c.restoreState()
    b.mono_label(c, px + b.mm(size) / 2 - 9, py + b.mm(size) / 2 - 2, "QR-Code", 4.6, label.print())


def _contact(c, x, y_top, rows, label: b.Color, value: b.Color, value_font="PF-Regular"):
    """Kontaktzeilen: Etikett in Mono, Wert darunter."""
    y = y_top
    for k, v in rows:
        px, py = _xy(x, y)
        b.mono_label(c, px, py, k, 5.8, label.print())
        b.text(c, px, py - b.mm(3.0), v, value_font, 7.0, value.print())
        y -= 7.0


def automotive(path):
    b.register_fonts()
    c = canvas.Canvas(str(path), initialFontName="PF-Regular")
    c.setTitle("PaintFix Automotive · Visitenkarte (Entwurf)")
    c.setAuthor("Chatifa")

    # Vorderseite
    _page(c)
    _fill(c, b.CAR_INK_RICH)
    edge = W * 0.7
    _fill(c, b.CAR_PANEL, x=edge, w=W - edge + BLEED)
    c.setStrokeColor(b.CAR_ON_INK.print())
    c.setLineWidth(0.35)
    ex, _ = _xy(edge, 0)
    c.line(ex, 0, ex, b.mm(H + 2 * BLEED))
    hx, hy = _xy(edge - 0.7, H * 0.62)
    c.setFillColor(b.CAR_ON_INK.print())
    c.rect(hx, hy, b.mm(1.4), b.mm(1.4), stroke=0, fill=1)

    px, py = _xy(SAFE, H - SAFE - 2.0)
    b.mono_label(c, px, py, d.UNTERZEILE_AUTO, 5.8, b.CAR_ON_INK_MUTED.print())
    for i, line in enumerate(d.CLAIM_AUTO):
        px, py = _xy(SAFE, 30.0 - i * 6.4)
        b.text(c, px, py, line, "PF-SemiBold", 17, b.CAR_ON_INK.print(), tracking=-0.4)
    lx, ly = _xy(SAFE, SAFE + 2.2)
    b.draw_logo(c, lx, ly, b.LOGO_CARD, b.CAR_ON_INK, b.CAR_INK, "automotive", cmyk=True)
    c.showPage()

    # Rückseite
    _page(c)
    _fill(c, b.CAR_BG)
    px, py = _xy(SAFE, H - SAFE - 4.2)
    b.text(c, px, py, d.NAME, "PF-SemiBold", 11.5, b.CAR_INK.print(), tracking=-0.15)
    px, py = _xy(SAFE, H - SAFE - 8.6)
    b.mono_label(c, px, py, d.FUNKTION_AUTO, 5.8, b.CAR_MUTED.print())
    _contact(
        c,
        SAFE,
        31.0,
        [("Telefon", d.TELEFON), ("E-Mail", d.EMAIL_AUTO), ("Web", d.WEB_AUTO)],
        b.CAR_MUTED,
        b.CAR_INK,
    )
    px, py = _xy(SAFE, SAFE)
    b.text(c, px, py, f"PaintFix · {d.STRASSE} · {d.ORT}", "PF-Regular", 6.4, b.CAR_TEXT.print())
    mx, my = _xy(W - SAFE - 4.0, H - SAFE - 4.0)
    b.draw_mark(c, mx, my, b.mm(4.0), b.CAR_INK, b.CAR_RED, cmyk=True)
    _qr_placeholder(c, W - SAFE - 18.0, SAFE, 18.0, b.CAR_MUTED, b.CAR_MUTED)
    c.showPage()
    c.save()


def aviation(path):
    b.register_fonts()
    c = canvas.Canvas(str(path), initialFontName="PF-Regular")
    c.setTitle("PaintFix Aviation · Visitenkarte (Entwurf)")
    c.setAuthor("Chatifa")

    # Vorderseite
    _page(c)
    _fill(c, b.AV_NAVY)
    px, py = _xy(SAFE, H - SAFE - 2.0)
    b.mono_label(c, px, py, d.UNTERZEILE_AV, 5.8, b.AV_GOLD.print())
    first, accent = d.CLAIM_AV
    px, py = _xy(SAFE, 30.0)
    b.text(c, px, py, first, "Serif", 18, b.AV_CREAM.print())
    px, py = _xy(SAFE, 23.2)
    b.text(c, px, py, accent, "Serif-Italic", 18, b.AV_CREAM.print())
    c.setStrokeColor(b.AV_GOLD.print())
    c.setLineWidth(0.35)
    x1, y1 = _xy(SAFE, 13.0)
    x2, _ = _xy(W - SAFE, 13.0)
    c.line(x1, y1, x2, y1)
    lx, ly = _xy(SAFE, SAFE + 2.2)
    b.draw_logo(c, lx, ly, b.LOGO_CARD, b.AV_CREAM, b.AV_NAVY, "aviation", cmyk=True)
    c.showPage()

    # Rückseite
    _page(c)
    _fill(c, b.AV_CREAM)
    px, py = _xy(SAFE, H - SAFE - 4.6)
    b.text(c, px, py, d.NAME, "Serif", 14, b.AV_NAVY.print())
    px, py = _xy(SAFE, H - SAFE - 8.8)
    b.mono_label(c, px, py, d.FUNKTION_AV, 5.8, b.AV_GOLD_TEXT.print())
    _contact(
        c,
        SAFE,
        31.0,
        [("Ops", d.TELEFON), ("E-Mail", d.EMAIL_AV), ("Web", d.WEB_AV)],
        b.AV_MUTED,
        b.AV_NAVY,
    )
    px, py = _xy(SAFE, SAFE)
    b.text(c, px, py, f"PaintFix Aviation · {d.STRASSE} · {d.ORT}", "PF-Regular", 6.4, b.AV_MUTED.print())
    mx, my = _xy(W - SAFE - 4.0, H - SAFE - 4.0)
    b.draw_mark(c, mx, my, b.mm(4.0), b.AV_NAVY, b.AV_GOLD, cmyk=True)
    _qr_placeholder(c, W - SAFE - 18.0, SAFE, 18.0, b.AV_GOLD_LINE, b.AV_MUTED)
    c.showPage()
    c.save()
