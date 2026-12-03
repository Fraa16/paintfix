"""Vorschaubilder (PNG) aus den PDFs: auf Endformat beschnitten, nebeneinander, als Entwurf markiert."""

import pymupdf
from PIL import Image, ImageDraw, ImageFont

import brand as b


def render(pdf, page_no, dpi=300, trim=True, alpha=False):
    doc = pymupdf.open(str(pdf))
    page = doc[page_no]
    if trim:
        page.set_cropbox(page.trimbox)
    pix = page.get_pixmap(dpi=dpi, alpha=alpha)
    mode = "RGBA" if alpha else "RGB"
    return Image.frombytes(mode, (pix.width, pix.height), pix.samples)


def sheet(pages, out, note, gap=60, pad=80, bg="#e9e8e4", shadow=True):
    """Seiten nebeneinander auf neutralem Grund, darunter eine Zeile in Mono."""
    b.register_fonts()
    w = sum(p.width for p in pages) + gap * (len(pages) - 1) + 2 * pad
    h = max(p.height for p in pages) + 2 * pad + 70
    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)
    x = pad
    for p in pages:
        if shadow:
            draw.rectangle([x + 6, pad + 6, x + p.width + 6, pad + p.height + 6], fill="#d4d2cc")
        img.paste(p, (x, pad))
        x += p.width + gap
    font = ImageFont.truetype(str(b.font_path("Mono")), 26)
    draw.text((pad, h - pad + 10), note.upper(), font=font, fill="#5e636b")
    img.save(out, optimize=True)
