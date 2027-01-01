"""Vorschaubild Short 3: oben die Ente, unten Kalle mit Brille.  uv run --with pillow python video/thumb3.py <ente.png> <kalle.png> <ziel.jpg>"""
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
W, H = 1080, 1920
def motiv(p, kasten, gross, gamma):
    im = Image.open(p).convert("RGB"); w, h = im.size
    im = im.crop([int(a * b) for a, b in zip(kasten, (w, h, w, h))]).resize(gross, Image.LANCZOS).point(lambda v: int(255 * (v / 255) ** gamma))
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.14)).enhance(1.4).filter(ImageFilter.UnsharpMask(3, 80, 2))
# Ausschnitte im Verhaeltnis der Zielflaeche: 9:16-Bild, Breite b -> Hoehe b*9/16*Ziel_h/Ziel_w
def kasten(x, y, b, gross): return (x, y, x + b, y + b * 9 / 16 * gross[1] / gross[0])
GO, GU = (W, 1120), (W, 1020)
im = Image.new("RGB", (W, H)); im.paste(motiv(sys.argv[1], kasten(.16, .295, .80, GO), GO, .85), (0, 0))
unten = Image.new("RGB", (W, H)); unten.paste(motiv(sys.argv[2], kasten(.08, .37, .86, GU), GU, .62), (0, H - GU[1]))
l, r = 1090, 930
m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon([(0, l), (W, r), (W, H), (0, H)], fill=255)
im.paste(unten, (0, 0), m); d = ImageDraw.Draw(im); d.line((-20, l, W + 20, r), fill=(255, 214, 64), width=20)
F = lambda g: ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", g, index=8)
Z = [("FEIERABEND?", 138, (255, 255, 255)), ("BETT KOMMT.", 130, (255, 214, 64))]
sch = Image.new("RGBA", (W, H)); s = ImageDraw.Draw(sch); y = 110
for t, g, _ in Z: s.text((W / 2, y), t, font=F(g), fill=(0, 0, 0, 255), anchor="ma", stroke_width=14, stroke_fill=(0, 0, 0, 255)); y += int(g * 1.05)
im = im.convert("RGBA"); im.alpha_composite(sch.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im); y = 110
for t, g, c in Z: d.text((W / 2, y), t, font=F(g), fill=c, anchor="ma", stroke_width=7, stroke_fill=(8, 10, 20)); y += int(g * 1.05)
im.convert("RGB").save(sys.argv[3], quality=90)
