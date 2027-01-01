"""Vorschaubild Short 2.  uv run --with pillow python video/thumb2.py <bild.png> <ziel.jpg>"""
import sys
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
W, H = 1080, 1920
im = Image.open(sys.argv[1]).convert("RGB").resize((W, H), Image.LANCZOS)
hell = im.point(lambda v: max(0, int((v - 150) * 2.4)))
im = ImageChops.screen(im, hell.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * .6)))
im = im.point(lambda v: int(255 * (v / 255) ** .80))
im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.10)).enhance(1.32).filter(ImageFilter.UnsharpMask(3, 70, 2))
v = Image.new("L", (W, H)); d = ImageDraw.Draw(v)
for y in range(H): d.line((0, y, W, y), fill=int(150 * max(0, 1 - y / 640)))
im.paste(Image.new("RGB", (W, H), (3, 5, 16)), (0, 0), v)
F = lambda g: ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", g, index=8)
Z = [("LETZTER BUS", 138, (255, 255, 255)), ("WEG?", 230, (255, 214, 64))]
sch = Image.new("RGBA", (W, H)); s = ImageDraw.Draw(sch); y = 150
for t, g, _ in Z: s.text((W / 2, y), t, font=F(g), fill=(0, 0, 0, 255), anchor="ma", stroke_width=12, stroke_fill=(0, 0, 0, 255)); y += int(g * 1.02)
im = im.convert("RGBA"); im.alpha_composite(sch.filter(ImageFilter.GaussianBlur(16))); d = ImageDraw.Draw(im); y = 150
for t, g, c in Z: d.text((W / 2, y), t, font=F(g), fill=c, anchor="ma", stroke_width=5, stroke_fill=(8, 10, 20)); y += int(g * 1.02)
im.convert("RGB").save(sys.argv[2], quality=90)
