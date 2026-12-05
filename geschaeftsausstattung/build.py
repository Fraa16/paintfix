"""
Erzeugt die Geschäftsausstattung PaintFix (Auftrag 2026-10-03) nach out/:
Visitenkarten, Briefpapier für Lexware mit Rechnungsmustern, Protokollvorlagen (jeweils mit
Vorschau) und bearbeitbare Originale (SVG, Logos, Schriften).

    python geschaeftsausstattung/build.py            (Abhängigkeiten: requirements.txt)
"""

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import brand as b  # noqa: E402
import cards  # noqa: E402
import letterhead  # noqa: E402
import preview  # noqa: E402
import protocols  # noqa: E402


def build_cards():
    out = b.OUT / "visitenkarten"
    out.mkdir(parents=True, exist_ok=True)
    for brand, fn in (("automotive", cards.automotive), ("aviation", cards.aviation)):
        pdf = out / f"visitenkarte-{brand}_85x55_beschnitt-2mm_cmyk.pdf"
        fn(pdf)
        pages = [preview.render(pdf, i, dpi=300) for i in (0, 1)]
        preview.sheet(pages, out / f"vorschau-visitenkarte-{brand}.png")
        print("✓", pdf.relative_to(b.HERE))


def build_letterheads():
    out = b.OUT / "briefpapier-lexware"
    out.mkdir(parents=True, exist_ok=True)
    tmp = b.BUILD / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    for division in ("automotive", "aviation"):
        pdf = out / f"briefpapier-{division}_a4_lexware.pdf"
        letterhead.letterhead(pdf, division)
        demo = out / f"rechnungsmuster-{division}.pdf"
        letterhead.sample(demo, division)
        pages = [preview.render(demo, 0, dpi=110, trim=False), preview.render(pdf, 1, dpi=110, trim=False)]
        preview.sheet(pages, out / f"vorschau-briefpapier-{division}.png")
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
        protocols.docx(spec, doc, logo, b.BUILD / "tmp")
        n = preview.pymupdf.open(str(pdf)).page_count
        pages = [preview.render(pdf, i, dpi=90, trim=False) for i in range(n)]
        preview.sheet(pages, out / f"vorschau-{spec.slug}.png")
        print("✓", pdf.relative_to(b.HERE), f"({n} S.) +", doc.name)


def _svg(pdf, page_no, out, outline=False):
    """PDF-Seite als SVG: Text bleibt Text (Schriften aus originale/schriften installieren)."""
    page = preview.pymupdf.open(str(pdf))[page_no]
    out.write_text(page.get_svg_image(text_as_path=outline), encoding="utf-8")


def _logo(path, division, color, bg):
    from reportlab.pdfgen import canvas

    size = 20.0
    w, h = b.logo_width(size, division), 1.3 * size
    c = canvas.Canvas(str(path), pagesize=(w, h))
    b.draw_logo(c, 0, h / 2, size, color, bg, division, cmyk=False)
    c.showPage()
    c.save()


def build_originals():
    """Bearbeitbare Originale (Rückmeldung 05.12.2026). Die Word-Protokolle liegen in protokolle/."""
    out = b.OUT / "originale"
    for sub in ("visitenkarten", "briefpapier", "logo", "schriften"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    for brand in ("automotive", "aviation"):
        pdf = b.OUT / "visitenkarten" / f"visitenkarte-{brand}_85x55_beschnitt-2mm_cmyk.pdf"
        for i, side in enumerate(("vorderseite", "rueckseite")):
            _svg(pdf, i, out / "visitenkarten" / f"visitenkarte-{brand}-{side}.svg")
        pdf = b.OUT / "briefpapier-lexware" / f"briefpapier-{brand}_a4_lexware.pdf"
        for i, side in enumerate(("erste-seite", "folgeseiten")):
            _svg(pdf, i, out / "briefpapier" / f"briefpapier-{brand}-{side}.svg")
        ink = b.CAR_INK if brand == "automotive" else b.AV_NAVY
        light = b.CAR_ON_INK if brand == "automotive" else b.AV_CREAM
        for variant, color, bg in (("auf-hell", ink, b.CAR_BG), ("auf-dunkel", light, ink)):
            tmp = b.BUILD / "tmp" / f"logo-{brand}-{variant}.pdf"
            _logo(tmp, brand, color, bg)
            _svg(tmp, 0, out / "logo" / f"logo-{brand}-{variant}.svg", outline=True)
            shutil.copy(tmp, out / "logo" / f"logo-{brand}-{variant}.pdf")
    for font in sorted((b.BUILD / "fonts").glob("*.ttf")):
        shutil.copy(font, out / "schriften" / f"PaintFix-{font.name}")
    for lic in sorted((b.HERE / "src" / "lizenzen").glob("*.txt")):
        shutil.copy(lic, out / "schriften" / lic.name)
    print("✓", out.relative_to(b.HERE), "(SVG, Logos, Schriften)")


if __name__ == "__main__":
    build_cards()
    build_letterheads()
    build_protocols()
    build_originals()
