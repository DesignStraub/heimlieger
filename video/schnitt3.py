"""Short 3 schneiden: Zoomstoesse, Wackler, Texte, Akku-Anzeige, Ton.  uv run --with pillow --with numpy python video/schnitt3.py ziel.mp4"""
import math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
V = Path(__file__).resolve().parent
ZIEL = sys.argv[1]
FPS, W, H = 24, 1080, 1920
BILDER = dict(A=36, B=36, C=84, D=36, E=48, F=72, G=72, H=96)
AN, f = {}, 0
for k, n in BILDER.items():
    AN[k] = f; f += n
GES = f
def F(g, i=8): return ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", g, index=i)
GELB, WEISS, ROT, GRUEN = (255, 214, 64), (255, 255, 255), (255, 72, 60), (92, 230, 110)
T = [("A", 2, 36, 190, [("Feierabend.", 130, WEISS)]),
     ("B", 2, 20, 190, [("Bett gerufen.", 120, WEISS)]), ("B", 21, 36, 190, [("Bett DA.", 170, GELB)]),
     ("C", 4, 33, 190, [("Reinsetzen.", 136, WEISS)]), ("C", 34, 66, 190, [("Umfallen.", 150, WEISS)]), ("C", 67, 84, 190, [("Fertig.", 170, GELB)]),
     ("D", 17, 36, 1420, [("FEIERABEND-", 128, WEISS), ("MODUS: AN", 150, GELB)]),
     ("E", 2, 48, 190, [("Es fährt.", 120, WEISS), ("Du schnarchst.", 116, GELB)]),
     ("F", 2, 24, 190, [("Und wenn", 110, WEISS), ("was kommt?", 128, WEISS)]), ("F", 26, 43, 190, [("Bremst selbst.", 130, GELB)]), ("F", 44, 72, 190, [("Ente hat Vorfahrt.", 92, WEISS)]),
     ("G", 2, 24, 190, [("Angekommen.", 112, WEISS)]), ("G", 25, 72, 190, [("Aufstehen. Raus.", 100, WEISS)]),
     ("H", 6, 50, 190, [("Wie neu.", 160, GELB)]), ("H", 54, 73, 190, [("Ey.", 210, WEISS)]),
     ("H", 75, 96, 170, [("HEIMLIEGER", 138, WEISS), ("Die Ente braucht ihn mehr.", 70, GELB), ("3D-Konzept, noch nicht gebaut", 44, WEISS)])]
def block(zeilen):
    h = sum(int(g * 1.16) for _, g, _ in zeilen)
    im = Image.new("RGBA", (W, h + 80)); sch = Image.new("RGBA", im.size); ds, d = ImageDraw.Draw(sch), ImageDraw.Draw(im)
    y = 40
    for t, g, c in zeilen: ds.text((W / 2, y + 6), t, font=F(g), fill=(0, 0, 0, 230), anchor="ma", stroke_width=9, stroke_fill=(0, 0, 0, 230)); y += int(g * 1.16)
    im.alpha_composite(sch.filter(ImageFilter.GaussianBlur(9))); y = 40
    for t, g, c in zeilen: d.text((W / 2, y), t, font=F(g), fill=c, anchor="ma", stroke_width=5, stroke_fill=(16, 18, 24)); y += int(g * 1.16)
    return im
TX = [(AN[s] + a, AN[s] + b, y, block(z)) for s, a, b, y, z in T]
def akku(im, p, x, y, g=1.):
    """Akkuanzeige wie am Handy."""
    d = ImageDraw.Draw(im); b, h = 300 * g, 130 * g; c = ROT if p < 20 else GRUEN
    d.rounded_rectangle((x - 8, y - 8, x + b + 8, y + h + 8), 34 * g, fill=(16, 18, 24)); d.rounded_rectangle((x, y, x + b, y + h), 28 * g, outline=WEISS, width=round(10 * g), fill=(30, 33, 40))
    d.rounded_rectangle((x + b + 8, y + h * .3, x + b + 26 * g, y + h * .7), 8 * g, fill=WEISS)
    i = 20 * g; d.rounded_rectangle((x + i, y + i, x + i + max(16 * g, (b - 2 * i) * p / 100), y + h - i), 12 * g, fill=c)
    d.text((x + b / 2, y + h / 2), f"{p} %", font=F(round(66 * g)), fill=WEISS, anchor="mm", stroke_width=4, stroke_fill=(16, 18, 24))
# Zoomstoesse: (Bild, Staerke, Abklingen)   Wackler: (Bild, Pixel)
STOSS = [(AN["B"] + 21, .07), (AN["C"] + 70, .09), (AN["D"] + 16, .22), (AN["D"] + 28, .12), (AN["F"] + 26, .07), (AN["F"] + 44, .12), (AN["H"] + 8, .10), (AN["H"] + 54, .16), (AN["H"] + 75, .08)] + [(AN[s], .04) for s in "CEFGH"]
WACK = [(AN["B"] + 20, 16), (AN["C"] + 70, 14), (AN["D"] + 16, 42), (AN["D"] + 28, 26), (AN["F"] + 44, 18), (AN["H"] + 54, 12)]
VIG = None
def bild(i):
    s = max(k for k in BILDER if AN[k] <= i); k = i - AN[s]
    im = Image.open(V / f"frames/k3{s}/{k + 1:04d}.png").convert("RGB")
    z = 1 + sum(a * math.exp(-(i - t) / 2.6) for t, a in STOSS if t <= i < t + 14); dx = dy = 0
    for t, a in WACK:
        if t <= i < t + 10: e = a * math.exp(-(i - t) / 3); dx += e * math.sin(i * 2.9); dy += e * math.cos(i * 3.7)
    if any(t <= i < t + 10 for t, _ in WACK): z += .03
    w, h = im.size; bw, bh = w / z, h / z; u = w / W
    l = min(max(0, (w - bw) / 2 + dx * u), w - bw); o = min(max(0, (h - bh) * .46 + dy * u), h - bh)
    im = im.resize((W, H), Image.LANCZOS, box=(l, o, l + bw, o + bh)).filter(ImageFilter.UnsharpMask(2, 70, 2))
    a = np.asarray(im, np.float32) / 255
    gl = np.asarray(Image.fromarray((np.clip((a - .72) / .28, 0, 1) * 255).astype("uint8")).resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(9)).resize((W, H)), np.float32) / 255
    a = 1 - (1 - a) * (1 - .30 * gl)
    gr = a.mean(2, keepdims=True); a = gr + (a - gr) * 1.28                                  # kraeftige Farben, warm
    a = np.clip(a * (1.07, 1.01, .93), 0, 1); a = a + .32 * (a - .46) * 4 * a * (1 - a)
    frit = (16 <= k < 19 or 28 <= k < 30) and s == "D"
    if frit:                                                                                  # ueberfrittierter Meme-Moment
        a = np.clip((a - .45) * 1.9 + .6, 0, 1) * (1.15, .95, .6); a[:, :, 0] = np.roll(a[:, :, 0], 14, 1); a[:, :, 2] = np.roll(a[:, :, 2], -14, 1)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).convert("RGBA")
    for a0, b0, y, t in TX:
        if a0 <= i < b0:
            q = i - a0; g = 1. if i == a0 and a0 == 2 else (.72, 1.12, .98, 1.0)[min(q, 3)] + .0008 * q
            r = t.resize((round(t.width * g), round(t.height * g)), Image.LANCZOS).rotate(2.2 * math.sin(a0) * (q > 0), Image.BICUBIC, expand=False)
            im.alpha_composite(r.crop((max(0, (r.width - W) // 2), 0, max(0, (r.width - W) // 2) + min(W, r.width), r.height)), (max(0, (W - r.width) // 2), max(0, round(y + (t.height - r.height) / 2))))
    if s == "A": akku(im, 1, 390, 1560) if k % 8 < 6 else akku(im, 0, 390, 1560)
    if s == "E":
        akku(im, 1 + round(58 * k / 47), 390, 1560)
        for j in range(4):                                                                    # Zzz steigt auf
            q = ((k + j * 9) % 36) / 36; g = round(60 + 110 * q)
            lay = Image.new("RGBA", (260, 260)); ImageDraw.Draw(lay).text((130, 130), "Z", font=F(g), fill=(255, 255, 255, round(255 * min(1, 5 * q, 3 * (1 - q)))), anchor="mm", stroke_width=5, stroke_fill=(30, 40, 70, round(255 * min(1, 5 * q, 3 * (1 - q)))))
            im.alpha_composite(lay.rotate(16 * math.sin(q * 7 + j)), (round(360 + 330 * q + 40 * math.sin(q * 9)), round(700 - 330 * q)))
    if s == "H" and 6 <= k < 50: akku(im, min(100, 60 + 4 * (k - 6)), 390, 1640)
    return im.convert("RGB")
if __name__ == "__main__":
    for k, n in BILDER.items():
        ist = len(list((V / f"frames/k3{k}").glob("*.png")))
        if ist != n: sys.exit(f"Szene {k}: {ist} von {n} Bildern")
    from concurrent.futures import ProcessPoolExecutor
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(V / "audio/short3.wav"), "-map", "0:v", "-map", "1:a",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-b:v", "10M", "-maxrate", "14M", "-bufsize", "20M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                          "-c:a", "aac", "-b:a", "256k", "-t", str(GES / FPS), "-movflags", "+faststart", ZIEL], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(6) as ex:
        for im in ex.map(bild, range(GES), chunksize=6): p.stdin.write(im.tobytes())
    p.stdin.close(); print("fertig", ZIEL, GES / FPS, "Code", p.wait())
