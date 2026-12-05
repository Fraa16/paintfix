"""
Markenbausteine für die Geschäftsausstattung: Schriften, Farben, Logo als Vektor.

Schriften kommen aus app/fonts der Website (selbst gehostet, freie Lizenzen, app/fonts/LICENSE.md).
Für PDF brauchen wir statische Schnitte; sie entstehen beim ersten Lauf in build/fonts.
Farben entsprechen den Tokens in app/styles/tokens.css; für den Druck gibt es CMYK-Werte
(einfache Umrechnung, Schwarzflächen als Tiefschwarz). Verbindlich ist der Proof der Druckerei.
"""

from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.lib.colors import CMYKColor, HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLFont

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parent
FONTS = ROOT / "app/fonts"
BUILD = HERE / "build"
OUT = HERE / "out"

MONA = "mona-sans-latin-wdth-normal"
MONO = "geist-mono-latin-wght-normal"

# Name in PDF → (Quelldatei, Achsen). Mona Sans heißt intern „PF Sans“ (OFL, reservierter Name).
INSTANCES = {
    "PF-Logo": (MONA, {"wdth": 125, "wght": 700}),
    "PF-SemiBold": (MONA, {"wdth": 100, "wght": 600}),
    "PF-Medium": (MONA, {"wdth": 100, "wght": 500}),
    "PF-Regular": (MONA, {"wdth": 100, "wght": 400}),
    "Mono": (MONO, {"wght": 400}),
    "Mono-Medium": (MONO, {"wght": 500}),
    "Serif": ("instrument-serif-latin-400-normal", None),
    "Serif-Italic": ("instrument-serif-latin-400-italic", None),
}

_registered = False


def font_path(name: str) -> Path:
    return BUILD / "fonts" / f"{name}.ttf"


def register_fonts() -> None:
    """Statische TTF-Schnitte erzeugen (einmalig) und bei reportlab anmelden."""
    global _registered
    if _registered:
        return
    (BUILD / "fonts").mkdir(parents=True, exist_ok=True)
    for name, (src, axes) in INSTANCES.items():
        path = font_path(name)
        if not path.exists():
            font = TTFont(FONTS / f"{src}.woff2")
            if axes:
                font = instantiateVariableFont(font, axes)
            # Eigener Name je Schnitt: Sonst tragen alle Instanzen den Namen der Variablen Schrift,
            # und PDF-Programme verwechseln die eingebetteten Schriften.
            ps = f"PaintFix-{name}"
            for rec in font["name"].names:
                if rec.nameID in (1, 3, 4, 16):
                    rec.string = f"PaintFix {name}"
                elif rec.nameID == 6:
                    rec.string = ps
                elif rec.nameID in (2, 17):
                    rec.string = "Regular"
            font.flavor = None
            font.save(path)
        pdfmetrics.registerFont(RLFont(name, str(path)))
    _registered = True


def cap_height(font: str) -> float:
    """Versalhöhe als Anteil der Schriftgröße."""
    f = TTFont(font_path(font))
    return f["OS/2"].sCapHeight / f["head"].unitsPerEm


def tracked_width(text: str, font: str, size: float, tracking: float) -> float:
    return pdfmetrics.stringWidth(text, font, size) + tracking * max(len(text) - 1, 0)


def mm(v: float) -> float:
    return v * 72 / 25.4


class Color:
    """Token-Farbe mit RGB (Bildschirm, Briefpapier) und CMYK (Druck, Visitenkarten)."""

    def __init__(self, hex_: str, cmyk: tuple[float, float, float, float] | None = None):
        self.hex = hex_
        self.cmyk = cmyk or naive_cmyk(hex_)

    def rgb(self):
        return HexColor(self.hex)

    def print(self):
        return CMYKColor(*(v / 100 for v in self.cmyk))


def naive_cmyk(hex_: str) -> tuple[float, float, float, float]:
    r, g, b = (int(hex_[i : i + 2], 16) / 255 for i in (1, 3, 5))
    k = 1 - max(r, g, b)
    if k >= 1:
        return (0, 0, 0, 100)
    c, m, y = ((1 - v - k) / (1 - k) for v in (r, g, b))
    return tuple(round(v * 100) for v in (c, m, y, k))  # type: ignore[return-value]


# Fahrzeug (Automotive)
CAR_INK = Color("#0c0d0f", (0, 0, 0, 100))  # Text
CAR_INK_RICH = Color("#0c0d0f", (60, 50, 40, 100))  # große Schwarzflächen (Tiefschwarz)
CAR_PANEL = Color("#1a1c1f", (55, 45, 40, 85))  # zweite Schwarzfläche (Vorher/Nachher)
CAR_RED = Color("#c8322a")
CAR_BG = Color("#ffffff", (0, 0, 0, 0))
CAR_TEXT = Color("#4a4e55")
CAR_MUTED = Color("#5e636b")
CAR_LINE = Color("#e1e1de")
CAR_ON_INK = Color("#f2f2f0", (0, 0, 0, 0))  # Text auf Schwarz: Papierweiß im Druck
CAR_ON_INK_MUTED = Color("#b9bdc3")

# Aviation
AV_NAVY = Color("#0d1a2c")
AV_CREAM = Color("#f4efe6")
AV_PAPER = Color("#fbf8f2")
AV_GOLD = Color("#c8ae82")
AV_GOLD_LINE = Color("#9c7f52")
AV_GOLD_TEXT = Color("#7a6340")
AV_MUTED = Color("#4c5666")
AV_ON_NAVY = Color("#d2cabb")
AV_ON_NAVY_MUTED = Color("#b8b2a6")


def mix(a: Color, b: Color, t: float) -> Color:
    """Farbe a mit Anteil t über b (für die 35-%-Trennlinie im Logo ohne Transparenz)."""
    ha = [int(a.hex[i : i + 2], 16) for i in (1, 3, 5)]
    hb = [int(b.hex[i : i + 2], 16) for i in (1, 3, 5)]
    hx = "#" + "".join(f"{round(y + (x - y) * t):02x}" for x, y in zip(ha, hb))
    cm = tuple(round(y + (x - y) * t) for x, y in zip(a.cmyk, b.cmyk))
    return Color(hx, cm)  # type: ignore[arg-type]


DIVISIONS = {
    "automotive": ("Automotive", CAR_RED),
    "aviation": ("Aviation", AV_GOLD),
}

# Druckkontrast (Rückmeldung PaintFix 05.12.2026: kleine Schriften und Linien kräftiger).
# Schreib- und Tabellenlinien statt des hellen Bildschirm-Tokens CAR_LINE, Etiketten in CAR_TEXT.
CAR_RULE = mix(CAR_INK, CAR_BG, 0.42)
AV_RULE = mix(AV_NAVY, AV_GOLD_LINE, 0.25)
RULE_WIDTH = 0.6
LABEL_SIZE = 6.6

# Logogrößen (Versalhöhe-Basis in pt), nach der Rückmeldung etwa ein Fünftel größer.
LOGO_CARD = 8.6
LOGO_LETTER, LOGO_LETTER_NEXT = 12.0, 8.4
LOGO_FORM, LOGO_FORM_NEXT = 10.2, 7.8


def logo_width(size: float, division: str | None) -> float:
    register_fonts()
    w = 1.3 * size + 0.7 * size + tracked_width("PAINTFIX", "PF-Logo", size, 0.07 * size)
    if division:
        small = 0.59 * size
        name = DIVISIONS[division][0].upper()
        w += 0.7 * size + 0.5 + 0.7 * size + tracked_width(name, "PF-Medium", small, 0.3 * small)
    return w


def draw_logo(c, x, y_mid, size, color: Color, bg: Color, division: str | None, cmyk: bool):
    """
    BrandLogo der Website als Vektor: Quadrat mit Akzent-Eck, „PAINTFIX“ (Mona Sans 700, Breite
    125 %, Laufweite 0.07em), Trennlinie (35 % Deckkraft), Bereich (0.59em, Laufweite 0.3em).
    y_mid ist die optische Mitte (Mitte von Quadrat und Versalhöhe). Gibt die Breite zurück.
    """
    register_fonts()
    col = (lambda k: k.print()) if cmyk else (lambda k: k.rgb())
    accent = DIVISIONS[division][1] if division else CAR_RED
    s = 1.3 * size
    corner = 0.53 * size
    c.saveState()
    c.setFillColor(col(color))
    c.rect(x, y_mid - s / 2, s, s, stroke=0, fill=1)
    c.setFillColor(col(accent))
    c.rect(x + s - corner, y_mid - s / 2, corner, corner, stroke=0, fill=1)
    cx = x + s + 0.7 * size
    c.setFillColor(col(color))
    base = y_mid - cap_height("PF-Logo") * size / 2
    c.setFont("PF-Logo", size)
    c.drawString(cx, base, "PAINTFIX", charSpace=0.07 * size)
    cx += tracked_width("PAINTFIX", "PF-Logo", size, 0.07 * size)
    if division:
        cx += 0.7 * size
        c.setStrokeColor(col(mix(color, bg, 0.35)))
        c.setLineWidth(0.5)
        c.line(cx, y_mid - 0.475 * size, cx, y_mid + 0.475 * size)
        cx += 0.5 + 0.7 * size
        small = 0.59 * size
        name = DIVISIONS[division][0].upper()
        c.setFont("PF-Medium", small)
        c.drawString(cx, y_mid - cap_height("PF-Medium") * small / 2, name, charSpace=0.3 * small)
        cx += tracked_width(name, "PF-Medium", small, 0.3 * small)
    c.restoreState()
    return cx - x


def draw_mark(c, x, y, s, color: Color, accent: Color, cmyk: bool):
    """Nur das Zeichen (Quadrat mit Eck), linke untere Ecke bei x, y."""
    col = (lambda k: k.print()) if cmyk else (lambda k: k.rgb())
    corner = s * 0.53 / 1.3
    c.saveState()
    c.setFillColor(col(color))
    c.rect(x, y, s, s, stroke=0, fill=1)
    c.setFillColor(col(accent))
    c.rect(x + s - corner, y, corner, corner, stroke=0, fill=1)
    c.restoreState()


def text(c, x, y, s: str, font: str, size: float, color, tracking: float = 0.0, align: str = "left"):
    """Text mit Laufweite; align left/right. color ist eine reportlab-Farbe."""
    w = tracked_width(s, font, size, tracking)
    if align == "right":
        x -= w
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawString(x, y, s, charSpace=tracking)
    return w


def mono_label(c, x, y, s: str, size: float, color, align="left", font="Mono"):
    """Etikett wie der Mono-Baustein der Website: Versalien, Laufweite 0.06em."""
    return text(c, x, y, s.upper(), font, size, color, tracking=0.06 * size, align=align)
