"""
Fahrzeugskizze zum Einzeichnen von Schäden (Rückmeldung PaintFix 05.12.2026): Seite links und
rechts, Draufsicht, Front und Heck als schematische Vektorzeichnung einer Limousine.

Koordinaten der Ansichten sind normiert: Seite und Draufsicht auf Fahrzeuglänge 1 (Front bei
x = 0), Front und Heck auf Fahrzeugbreite 1. Boden bei y = 0.
"""

from reportlab.pdfgen import canvas as rl_canvas

import brand as b

# Fläche der Skizze in mm (volle Inhaltsbreite der Protokolle)
WIDTH, HEIGHT = 174.0, 72.0
SIDE_L = 72.0  # Länge der Seitenansichten
TOP_L = 64.0  # Länge der Draufsicht (hochkant, Front oben)
END_W = 29.0  # Breite von Front- und Heckansicht
LABEL = 4.2  # Raum für das Etikett über jeder Ansicht


def _side(c):
    """Seitenansicht, Front links. Muss in einem Koordinatensystem mit Länge 1 gezeichnet werden."""
    p = c.beginPath()
    p.moveTo(0.035, 0.07)
    p.curveTo(0.01, 0.08, 0.0, 0.11, 0.0, 0.15)
    p.curveTo(0.0, 0.20, 0.01, 0.225, 0.03, 0.235)
    p.lineTo(0.29, 0.275)
    p.lineTo(0.43, 0.40)
    p.curveTo(0.50, 0.425, 0.63, 0.425, 0.70, 0.395)
    p.lineTo(0.86, 0.29)
    p.lineTo(0.975, 0.275)
    p.curveTo(0.995, 0.27, 1.0, 0.23, 1.0, 0.18)
    p.curveTo(1.0, 0.12, 0.995, 0.08, 0.975, 0.07)
    p.lineTo(0.895, 0.07)
    p.arcTo(0.685, -0.02, 0.895, 0.19, startAng=-8, extent=196)
    p.lineTo(0.29, 0.07)
    p.arcTo(0.08, -0.02, 0.29, 0.19, startAng=-8, extent=196)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    # Fensterfläche, Säulen, Türen
    w = c.beginPath()
    w.moveTo(0.305, 0.285)
    w.lineTo(0.435, 0.385)
    w.curveTo(0.52, 0.405, 0.62, 0.405, 0.685, 0.383)
    w.lineTo(0.835, 0.29)
    w.close()
    c.drawPath(w, stroke=1, fill=0)
    c.line(0.56, 0.285, 0.56, 0.398)
    for x1, y1, x2, y2 in ((0.305, 0.285, 0.30, 0.095), (0.56, 0.285, 0.56, 0.095), (0.775, 0.29, 0.765, 0.19)):
        c.line(x1, y1, x2, y2)
    # Scheinwerfer, Rückleuchte
    c.line(0.012, 0.205, 0.065, 0.218)
    c.line(0.962, 0.252, 0.997, 0.247)
    # Räder
    for x in (0.185, 0.79):
        c.circle(x, 0.085, 0.082, stroke=1, fill=0)
        c.circle(x, 0.085, 0.048, stroke=1, fill=0)


def _top(c):
    """Draufsicht, Front bei x = 0, Breite von y = -0.21 bis 0.21."""
    p = c.beginPath()
    p.moveTo(0.07, -0.205)
    p.lineTo(0.94, -0.205)
    p.curveTo(0.985, -0.205, 1.0, -0.17, 1.0, -0.13)
    p.lineTo(1.0, 0.13)
    p.curveTo(1.0, 0.17, 0.985, 0.205, 0.94, 0.205)
    p.lineTo(0.07, 0.205)
    p.curveTo(0.02, 0.205, 0.0, 0.16, 0.0, 0.11)
    p.lineTo(0.0, -0.11)
    p.curveTo(0.0, -0.16, 0.02, -0.205, 0.07, -0.205)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    # Frontscheibe, Dach, Heckscheibe
    g = c.beginPath()
    g.moveTo(0.29, -0.175)
    g.curveTo(0.275, -0.06, 0.275, 0.06, 0.29, 0.175)
    g.lineTo(0.43, 0.15)
    g.lineTo(0.70, 0.15)
    g.lineTo(0.86, 0.165)
    g.curveTo(0.87, 0.06, 0.87, -0.06, 0.86, -0.165)
    g.lineTo(0.70, -0.15)
    g.lineTo(0.43, -0.15)
    g.close()
    c.drawPath(g, stroke=1, fill=0)
    c.line(0.43, -0.15, 0.43, 0.15)
    c.line(0.70, -0.15, 0.70, 0.15)
    # Spiegel
    for s in (-1, 1):
        c.line(0.32, s * 0.205, 0.335, s * 0.245)
        c.line(0.335, s * 0.245, 0.36, s * 0.245)
        c.line(0.36, s * 0.245, 0.355, s * 0.205)


def _end(c, rear: bool):
    """Front- oder Heckansicht, Breite 1, Boden bei y = 0."""
    p = c.beginPath()
    p.moveTo(0.04, 0.08)
    p.lineTo(0.96, 0.08)
    p.curveTo(0.99, 0.08, 1.0, 0.11, 1.0, 0.18)
    p.lineTo(0.985, 0.39)
    p.curveTo(0.98, 0.42, 0.96, 0.43, 0.93, 0.43)
    p.lineTo(0.83, 0.43)
    p.lineTo(0.765, 0.735)
    p.curveTo(0.70, 0.76, 0.30, 0.76, 0.235, 0.735)
    p.lineTo(0.17, 0.43)
    p.lineTo(0.07, 0.43)
    p.curveTo(0.04, 0.43, 0.02, 0.42, 0.015, 0.39)
    p.lineTo(0.0, 0.18)
    p.curveTo(0.0, 0.11, 0.01, 0.08, 0.04, 0.08)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    inset = (0.24, 0.48, 0.71, 0.68) if rear else (0.21, 0.46, 0.73, 0.70)
    x0, y0, x1, y1 = inset
    s = c.beginPath()
    s.moveTo(x0, y0)
    s.lineTo(1 - x0, y0)
    s.lineTo(x1, y1)
    s.lineTo(1 - x1, y1)
    s.close()
    c.drawPath(s, stroke=1, fill=0)
    if rear:
        c.rect(0.04, 0.30, 0.18, 0.07, stroke=1, fill=0)
        c.rect(0.78, 0.30, 0.18, 0.07, stroke=1, fill=0)
        c.rect(0.38, 0.17, 0.24, 0.08, stroke=1, fill=0)
    else:
        c.rect(0.06, 0.30, 0.19, 0.06, stroke=1, fill=0)
        c.rect(0.75, 0.30, 0.19, 0.06, stroke=1, fill=0)
        c.rect(0.35, 0.18, 0.30, 0.12, stroke=1, fill=0)
    # Spiegel und Räder
    for x0_, x1_ in ((0.17, 0.10), (0.83, 0.90)):
        c.line(x0_, 0.47, x1_, 0.47)
        c.line(x1_, 0.47, x1_, 0.50)
    c.rect(0.07, 0.0, 0.13, 0.08, stroke=1, fill=0)
    c.rect(0.80, 0.0, 0.13, 0.08, stroke=1, fill=0)


def draw(c, x, top, ink: b.Color, label: b.Color, y_of, labels=None):
    """
    Skizze mit linker oberer Ecke x, top (mm) zeichnen. y_of rechnet mm von oben in PDF-Koordinaten
    um (je nach Seitenhöhe). Linien in ink, Etiketten in label.
    """
    labels = labels or {"left": "Links", "right": "Rechts", "top": "Oben", "front": "Vorne", "rear": "Hinten"}
    X = b.mm

    def view(fn, ox, base_top, scale, mirror=False, rotate=False, lw=0.7):
        c.saveState()
        c.setStrokeColor(ink.rgb())
        c.setLineJoin(1)
        c.setLineCap(1)
        if rotate:
            # Draufsicht hochkant: Front oben, linke Fahrzeugseite links
            c.translate(X(ox), y_of(base_top))
            c.rotate(-90)
            c.scale(X(scale), X(scale))
        else:
            c.translate(X(ox + (scale if mirror else 0)), y_of(base_top))
            c.scale(X(scale) * (-1 if mirror else 1), X(scale))
        c.setLineWidth(lw / X(scale))
        fn(c)
        c.restoreState()

    def tag(text_, lx, ltop):
        b.mono_label(c, X(lx), y_of(ltop), text_, b.LABEL_SIZE, label.rgb())

    row_h = (HEIGHT - 3.0) / 2
    side_h = 0.43 * SIDE_L
    # Seiten: oben links, unten rechts (Front rechts, gespiegelt)
    for i, (key, mirror) in enumerate((("left", False), ("right", True))):
        t0 = top + i * (row_h + 3.0)
        tag(labels[key], x, t0 + 2.6)
        view(_side, x, t0 + LABEL + side_h, SIDE_L, mirror=mirror)
    # Front und Heck rechts, Draufsicht hochkant mittig dazwischen
    ex = x + WIDTH - END_W
    mid = (x + SIDE_L + ex) / 2
    tag(labels["top"], mid - 0.21 * TOP_L, top + 2.6)
    view(_top, mid, top + LABEL + 1.0, TOP_L, rotate=True)
    end_h = 0.76 * END_W
    for i, (key, rear) in enumerate((("front", False), ("rear", True))):
        t0 = top + i * (row_h + 3.0)
        tag(labels[key], ex, t0 + 2.6)
        view(lambda cc, r=rear: _end(cc, r), ex, t0 + LABEL + end_h, END_W)


def png(path, ink: b.Color, label: b.Color, dpi=300, labels=None):
    """Skizze als PNG (für die Word-Fassung)."""
    import pymupdf

    b.register_fonts()
    pdf_path = path.with_suffix(".pdf")
    w, h = b.mm(WIDTH + 2), b.mm(HEIGHT + 1)
    c = rl_canvas.Canvas(str(pdf_path), pagesize=(w, h))
    draw(c, 1.0, 0.5, ink, label, lambda top: h - b.mm(top), labels)
    c.showPage()
    c.save()
    pix = pymupdf.open(str(pdf_path))[0].get_pixmap(dpi=dpi, alpha=False)
    pix.save(str(path))
    pdf_path.unlink()
