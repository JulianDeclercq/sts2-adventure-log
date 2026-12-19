"""Steam Workshop thumbnail concepts for Adventure Log (E = the one in use, workshop/preview.png).

Made with the workshop-assets skill from C:\\Repositories\\project-zomboid-mods
(.claude/skills/workshop-assets/scripts/art.py). Adventure Log is a UI mod, so there is no 3D render:
the hero is the real log panel cut from a gameplay screenshot (src/neurosurge.jpg), plus a redrawn
"big text" log that stays readable at the 140 px browse-grid size.

    python -I -B workshop/preview.py <outdir>   -> <outdir>/preview_A..F.png (512 px)

Inputs in workshop/src/: neurosurge.jpg (1718x1368 combat screenshot with the log open),
coop.jpg (3440x1440 co-op boss fight), banner.jpg (1300x372 page banner), Kreon.ttf
(Google Fonts, OFL; the Slay the Spire style serif).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
PZ = r"C:\Repositories\project-zomboid-mods"
sys.path.insert(0, os.path.join(PZ, ".claude", "skills", "workshop-assets", "scripts"))
from art import *   # gradient, glow, sunburst, outlined_text, save_concepts, ... (workshop-assets skill)

KREON = os.path.join(SRC, "Kreon.ttf")
PANEL_BG = (12, 13, 19, 255)
BORDER = (122, 120, 150, 255)
DMG = (236, 72, 64, 255); DEBUFF = (206, 92, 226, 255); BUFF = (120, 222, 96, 255); CARD = (240, 236, 226, 255)
STS_RED = (150, 28, 30); STS_GOLD = (232, 180, 64)


def kreon(size, weight="Bold"):
    return font(KREON, size, weight)


def panel(scale=1.0, rows=None):
    """The real log panel: rows cut from the screenshot, on a clean redrawn frame (RGBA)."""
    shot = Image.open(os.path.join(SRC, "neurosurge.jpg")).convert("RGBA")
    ox, oy = 1180, 150                                  # c2 crop origin used while measuring
    body = shot.crop((ox + 166, oy + 140, ox + 516, oy + (rows or 508)))
    foot = shot.crop((ox + 260, oy + 668, ox + 430, oy + 694))
    ImageDraw.Draw(body).rectangle((230, 0, 350, 32), fill=PANEL_BG)   # game version text behind the panel
    w, h = body.width + 24, body.height + 16 + 40
    p = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 10, fill=PANEL_BG, outline=BORDER, width=2)
    p.paste(body, (12, 10))
    d.line((12, h - 38, w - 12, h - 38), fill=(70, 70, 90, 255), width=1)
    p.paste(foot, ((w - foot.width) // 2, h - 33))
    m = Image.new("L", p.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 10, fill=255)
    p.putalpha(m)
    return p.resize((round(w * scale), round(h * scale)), Image.LANCZOS) if scale != 1 else p


def paste_shadowed(c, layer, xy, off=(6, 12), blur=12, alpha=180):
    sh = Image.new("RGBA", c.size); a = Image.new("L", c.size, 0)
    a.paste(layer.split()[3].point(lambda v: alpha if v > 128 else 0), (xy[0] + off[0], xy[1] + off[1]))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(blur))); c.alpha_composite(sh); c.alpha_composite(layer, xy)


def big_log(width=430):
    """Redrawn log with huge rows: readable at 140 px. Mirrors the mod's colours and arrows."""
    rows = [("Strike", CARD, None), ("→ Effigy  -9 HP", DMG, 1), ("Defy", CARD, None),
            ("→ +1 Weak", DEBUFF, 1), ("Invoke+", CARD, None), ("+3 Energy", BUFF, 1)]
    f_card, f_sub = kreon(46), kreon(42)
    lh = 52; h = 28 + len(rows) * lh + 16
    p = Image.new("RGBA", (width, h)); d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, width - 1, h - 1), 14, fill=PANEL_BG[:3] + (240,), outline=BORDER, width=3)
    y = 22
    for text, col, indent in rows:
        x = 22 + (34 if indent else 0)
        if not indent:   # card icon like the mod's: little purple card
            d.rounded_rectangle((x, y + 8, x + 24, y + 40), 4, fill=(180, 80, 200, 255), outline=(250, 230, 170, 255), width=2)
            x += 36
        if text.startswith("→ "):   # Kreon has no arrow glyph
            d.text((x, y + 26), "→", font=font(r"C:\Windows\Fonts\segoeuib.ttf", 38), fill=(170, 165, 150, 255), anchor="lm")
            x += 44; text = text[2:]
        d.text((x, y + 24), text, font=f_card if not indent else f_sub, fill=col, anchor="lm")
        y += lh
    return p


def title2(c, top="ADVENTURE", bottom="LOG", y0=58, y1=None, f=None, col_b=GOLD, col_t=WHITE):
    f = f or font(IMPACT, 84)
    outlined_text(c, (S // 2, y0), top, f, col_t, 8)
    if bottom: outlined_text(c, (S // 2, y1 or S - 52), bottom, f, col_b, 8)


# ---------- concepts ----------

def A():
    """Dark + two-line title: real panel centred on a night gradient."""
    c = gradient((44, 40, 62), (12, 12, 18)); glow(c, (S // 2, 270), 190, (120, 100, 200), 120)
    p = panel(); p = p.resize((round(p.width * 300 / p.height), 300), Image.LANCZOS)
    paste_shadowed(c, p, ((S - p.width) // 2, 112))
    c = vignette(c, 0.35); title2(c, y0=58, y1=462); return c


def B():
    """Action: the co-op boss fight behind, real panel big on the right, title over the fight."""
    bg = Image.open(os.path.join(SRC, "coop.jpg")).convert("RGBA").crop((300, 80, 1740, 1440 - 0))
    bg = bg.resize((S, round(bg.height * S / bg.width)), Image.LANCZOS).crop((0, 0, S, S))
    if bg.height < S:
        full = Image.open(os.path.join(SRC, "coop.jpg")).convert("RGBA").crop((500, 0, 1940, 1440)); bg = full.resize((S, S), Image.LANCZOS)
    c = bg; c.alpha_composite(Image.new("RGBA", (S, S), (0, 0, 0, 90)))
    p = panel(); p = p.resize((round(p.width * 330 / p.height), 330), Image.LANCZOS)
    paste_shadowed(c, p, (S - p.width - 18, 150))
    c = vignette(c, 0.3)
    f = kreon(78); outlined_text(c, (S // 2, 50), "Adventure", f, GOLD, 7); outlined_text(c, (150, 300), "Log", kreon(96), GOLD, 8)
    return c


def C():
    """In-world: the actual screenshot zoomed to the log + tooltip, title band on top."""
    shot = Image.open(os.path.join(SRC, "neurosurge.jpg")).convert("RGBA").crop((1060, 220, 1718, 878))
    c = shot.resize((S, S), Image.LANCZOS)
    band = gradient((20, 18, 26), (20, 18, 26), (S, 120)); band.putalpha(Image.linear_gradient("L").rotate(180).resize((S, 120)).point(lambda v: min(255, v * 2)))
    c.alpha_composite(band, (0, 0))
    outlined_text(c, (S // 2, 56), "ADVENTURE LOG", font(IMPACT, 70), WHITE, 7)
    return c


def D():
    """Loud: Slay the Spire red/gold sunburst, real panel centred, big white title."""
    c = sunburst([STS_RED + (255,), (110, 18, 22, 255)], (S // 2, 280), n=24)
    glow(c, (S // 2, 280), 170, STS_GOLD, 140)
    p = panel(); p = p.resize((round(p.width * 290 / p.height), 290), Image.LANCZOS)
    paste_shadowed(c, p, ((S - p.width) // 2, 125), (8, 14), 14, 200)
    c = vignette(c, 0.3); title2(c, y0=60, y1=462, col_b=GOLD); return c


def E():
    """The mod's own visual: the log redrawn with huge rows, readable at grid size."""
    c = gradient((40, 36, 56), (10, 10, 16)); glow(c, (S // 2, 290), 200, (150, 70, 190), 110)
    p = big_log(440); p = p.resize((round(p.width * 0.93), round(p.height * 0.93)), Image.LANCZOS)
    paste_shadowed(c, p, ((S - p.width) // 2, 106))
    c = vignette(c, 0.3)
    outlined_text(c, (S // 2, 58), "ADVENTURE LOG", font(IMPACT, 74), WHITE, 7)
    outlined_text(c, (S // 2, 482), "EVERY CARD AND EVERY HIT", bahn(34), GOLD, 5)
    return c


def F():
    """Wildcard: the page banner's creature art with the log panel held up like a journal page."""
    bn = Image.open(os.path.join(SRC, "banner.jpg")).convert("RGBA").crop((560, 0, 932, 372)).resize((S, S), Image.LANCZOS)
    c = bn; c.alpha_composite(Image.new("RGBA", (S, S), (0, 0, 0, 70)))
    p = big_log(370); p = p.resize((round(p.width * 0.85), round(p.height * 0.85)), Image.LANCZOS).rotate(-6, expand=True, resample=Image.BICUBIC)
    paste_shadowed(c, p, (S - p.width - 6, S - p.height - 10))
    f = kreon(84); outlined_text(c, (24, 60), "Adventure", f, GOLD, 8, anchor="lm"); outlined_text(c, (24, 148), "Log", kreon(96), GOLD, 8, anchor="lm")
    return vignette(c, 0.25)


CONCEPTS = {"A": A, "B": B, "C": C, "D": D, "E": E, "F": F}

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for k, v in save_concepts(out, CONCEPTS).items(): print(k, v, "KB")
