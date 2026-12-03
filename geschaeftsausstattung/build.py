"""
Erzeugt die Geschäftsausstattung PaintFix (Auftrag 2026-10-03) nach out/:
Visitenkarten, Briefpapier für Lexware und Protokollvorlagen, jeweils mit Vorschau.

    python geschaeftsausstattung/build.py            (Abhängigkeiten: requirements.txt)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import brand as b  # noqa: E402
import cards  # noqa: E402
import letterhead  # noqa: E402
import preview  # noqa: E402
import protocols  # noqa: E402

DRAFT = "Entwurf · Platzhalter: Funktion, E-Mail, Web, QR-Code"


def build_cards():
    out = b.OUT / "visitenkarten"
    out.mkdir(parents=True, exist_ok=True)
    for brand, fn in (("automotive", cards.automotive), ("aviation", cards.aviation)):
        pdf = out / f"visitenkarte-{brand}_85x55_beschnitt-2mm_cmyk.pdf"
        fn(pdf)
        pages = [preview.render(pdf, i, dpi=300) for i in (0, 1)]
        preview.sheet(pages, out / f"vorschau-visitenkarte-{brand}.png", f"{DRAFT} · Vorderseite / Rückseite")
        print("✓", pdf.relative_to(b.HERE))


def build_letterheads():
    out = b.OUT / "briefpapier-lexware"
    out.mkdir(parents=True, exist_ok=True)
    tmp = b.BUILD / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    for division in ("automotive", "aviation"):
        pdf = out / f"briefpapier-{division}_a4_lexware.pdf"
        letterhead.letterhead(pdf, division)
        demo = tmp / f"beispiel-{division}.pdf"
        letterhead.sample(demo, division)
        pages = [preview.render(demo, 0, dpi=110, trim=False), preview.render(pdf, 1, dpi=110, trim=False)]
        preview.sheet(
            pages,
            out / f"vorschau-briefpapier-{division}.png",
            "Entwurf · Seite 1 mit Beispielinhalt (grau, setzt Lexware) / Folgeseiten",
        )
        logo = tmp / f"logo-{division}.pdf"
        letterhead.logo_pdf(logo, division)
        page = preview.pymupdf.open(str(logo))[0]
        zoom = 800 / page.rect.width
        pix = page.get_pixmap(matrix=preview.pymupdf.Matrix(zoom, zoom), alpha=True)
        png = out / f"logo-{division}_lexware_800px.png"
        pix.save(str(png))
        print("✓", pdf.relative_to(b.HERE), "+", png.name, f"({pix.width}×{pix.height} px)")


def build_protocols():
    out = b.OUT / "protokolle"
    out.mkdir(parents=True, exist_ok=True)
    for spec in protocols.SPECS:
        pdf = out / f"{spec.slug}_ausfuellbar.pdf"
        protocols.pdf(spec, pdf)
        logo = b.OUT / "briefpapier-lexware" / f"logo-{spec.division}_lexware_800px.png"
        doc = out / f"{spec.slug}.docx"
        protocols.docx(spec, doc, logo)
        n = preview.pymupdf.open(str(pdf)).page_count
        pages = [preview.render(pdf, i, dpi=90, trim=False) for i in range(n)]
        preview.sheet(pages, out / f"vorschau-{spec.slug}.png", "Entwurf · Felder zum Ausfüllen am Bildschirm oder ausgedruckt")
        print("✓", pdf.relative_to(b.HERE), f"({n} S.) +", doc.name)


if __name__ == "__main__":
    build_cards()
    build_letterheads()
    build_protocols()
