"""Short 2 schneiden: Farblook, Leuchten, Texte, Ton.  uv run --with pillow python video/schnitt2.py ziel.mp4 [ordnerpraefix]"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
V = Path(__file__).resolve().parent
ZIEL, P = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "k2"
FPS, W, H = 24, 1080, 1920
BILDER = dict(A=48, B=24, C=24, D=60, E=48, F=48, G=60, H=60)
AN, f = {}, 0
for k, n in BILDER.items():
    AN[k] = f; f += n
GES = f
def F(g, i=8): return ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", g, index=i)     # 8 = Heavy
GELB, WEISS = (255, 214, 64), (255, 255, 255)
# (von, bis, y, [(Text, Groesse, Farbe)])   Bilder zaehlen ab Anfang
T = [(0, 46, 330, [("POV: 3:47 Uhr.", 92, WEISS), ("Letzter Bus weg.", 102, GELB)]),
     (AN["B"], AN["D"] - 2, 260, [("Du rufst kein Taxi.", 96, WEISS)]),
     (AN["D"] + 4, AN["E"] - 1, 215, [("Du rufst", 96, WEISS), ("dein BETT.", 150, GELB)]),
     (AN["E"] + 2, AN["E"] + 23, 330, [("Hinlegen.", 120, WEISS)]),
     (AN["E"] + 24, AN["F"] - 1, 330, [("Augen zu.", 120, GELB)]),
     (AN["F"] + 2, AN["G"] - 1, 225, [("Es fährt", 96, WEISS), ("von allein.", 128, GELB)]),
     (AN["G"] + 6, AN["H"] - 1, 215, [("Zum Selberbauen?", 92, WEISS), ("Bauplan gratis.", 108, GELB)]),
     (AN["H"] + 4, GES, 290, [("HEIMLIEGER", 138, WEISS), ("Würdest du einsteigen?", 74, GELB), ("3D-Konzept, noch nicht gebaut", 44, (205, 215, 230))])]
def block(zeilen):
    h = sum(int(g * 1.16) for _, g, _ in zeilen)
    im = Image.new("RGBA", (W, h + 80)); y = 40; sch = Image.new("RGBA", im.size); ds, d = ImageDraw.Draw(sch), ImageDraw.Draw(im)
    for t, g, c in zeilen:
        ds.text((W / 2, y), t, font=F(g), fill=(0, 0, 0, 235), anchor="ma", stroke_width=6, stroke_fill=(0, 0, 0, 200)); y += int(g * 1.16)
    im.alpha_composite(sch.filter(ImageFilter.GaussianBlur(14))); y = 40
    for t, g, c in zeilen: d.text((W / 2, y), t, font=F(g), fill=c, anchor="ma"); y += int(g * 1.16)
    return im
tx = V / "texte" / "k2"; tx.mkdir(parents=True, exist_ok=True)
B = [(a, b, y, block(z)) for a, b, y, z in T]
leer = Image.new("RGBA", (W, H))
for i in range(GES):
    im = leer.copy()
    for a, b, y, t in B:
        if a <= i < b:
            k = i - a; s = (.80, 1.06, 1.02, 1.0)[min(k, 3)] + .0006 * k          # kurzer Schlag, dann langsames Wachsen
            if i == 0: s = 1
            q = t.resize((round(t.width * s), round(t.height * s)), Image.LANCZOS)
            im.paste(q, (round((W - q.width) / 2), round(y + (t.height - q.height) / 2)), q)
    im.save(tx / f"{i:04d}.png", compress_level=1)
cmd = ["ffmpeg", "-y", "-v", "error"]
for k, n in BILDER.items():
    ist = len(list((V / f"frames/{P}{k}").glob("*.png")))
    if P == "k2" and ist != n: sys.exit(f"Szene {k}: {ist} von {n} Bildern")
    cmd += ["-framerate", str(FPS), "-t", str(n / FPS), "-i", str(V / f"frames/{P}{k}/%04d.png")]
n = len(BILDER)
cmd += ["-framerate", str(FPS), "-i", str(tx / "%04d.png"), "-i", str(V / "audio/short2.wav")]
g = ""
for i in range(n): g += f"[{i}:v]scale={W}:{H}:flags=lanczos,setsar=1,format=gbrp[s{i}];"
g += "".join(f"[s{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,unsharp=5:5:.55:5:5:0,format=gbrp,split=3[a][b][c];"
g += "[b]curves=all='0/0 .62/0 1/1',gblur=sigma=22[b1];[c]curves=all='0/0 .78/0 1/1',gblur=sigma=90:sigmaV=3[c1];"        # Leuchten und waagerechte Lichtstreifen
g += "[a][b1]blend=all_mode=screen:all_opacity=.55[d];[d][c1]blend=all_mode=screen:all_opacity=.38,"
g += "colorbalance=rs=-.04:bs=.06:rh=.05:bh=-.04,eq=contrast=1.04:gamma=1.14:saturation=1.10,rgbashift=rh=1:bh=-1,vignette=PI/7.5,noise=alls=7:allf=t,format=gbrp[e];"
g += f"[e][{n}:v]overlay=format=gbrp,fade=t=out:st={GES / FPS - .3:.2f}:d=0.3,format=yuv420p[v]"
cmd += ["-filter_complex", g, "-map", "[v]", "-map", f"{n + 1}:a", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-t", str(GES / FPS), "-movflags", "+faststart", ZIEL]
subprocess.run(cmd, check=True)
print("fertig", ZIEL, GES / FPS)
