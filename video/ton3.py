"""Ton fuer Short 3, komplett synthetisch: traurige Troete, Bett-Beat, Schnarchen, Quaken.  uv run --with numpy python video/ton3.py
Instrumente kommen aus ton2.py."""
from pathlib import Path
V = Path(__file__).resolve().parent
q = open(V / "ton2.py").read()
q = q[:q.index("BEAT = .5")]
a_ = q.index("BILDER = dict("); q = q[:a_] + "BILDER = dict(A=36, B=36, C=84, D=36, E=48, F=72, G=72, H=96)\n" + q[q.index("\n", a_) + 1:]
q = q.replace("resolve().parent", "resolve().parent")
exec(compile(q, "ton2.py", "exec"))
F_ = lambda s, f: T[s] + f / FPS

def huelle(x, an=.005, ab=.05):
    a = np.arange(len(x)) / SR; return x * np.minimum(1, a / an) * np.minimum(1, (len(x) / SR - a) / ab)
def troete(m, d, fall=0, g=1.):                       # Posaune: Saegezahn mit Vibrato
    a = tt(d); f = mid(m) * 2 ** (fall / 12 * np.clip(a / d, 0, 1) ** 2) * (1 + .012 * np.sin(2 * np.pi * 6 * a) * np.clip(a / .2, 0, 1))
    p = np.cumsum(f) / SR; return huelle(filt(2 * (p % 1) - 1, 80, 1500), .03, .08) * g
def quak(d=.2, f0=420, g=1.):
    a = tt(d); f = f0 * (1.25 - .55 * a / d); p = np.cumsum(f) / SR
    x = np.sign(np.sin(2 * np.pi * p)) * .5 + (2 * (p % 1) - 1); x *= .6 + .4 * np.sin(2 * np.pi * 62 * a)
    X, fr = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR); X *= np.exp(-((fr - 1150) / 420) ** 2) + .5 * np.exp(-((fr - 2500) / 500) ** 2)
    x = np.fft.irfft(X, len(x)); return huelle(x / np.abs(x).max(), .008, .07) * g
def schnarch(ein=True, d=.5):
    a = tt(d); f = 27 if ein else 20
    imp = np.maximum(0, np.sin(2 * np.pi * f * a * (1 + .2 * a))) ** 6
    x = filt(R(d), 120, 1100 if ein else 500) * imp * 2 + filt(R(d), 400, 2600) * .25
    return huelle(x, .12, .16)
def boing(d=.5):
    a = tt(d); return np.sin(2 * np.pi * np.cumsum(190 + 130 * np.exp(-a * 5) * np.cos(2 * np.pi * 11 * a)) / SR) * np.exp(-a * 7)
def dumpf(t, g=1.):
    a = tt(1.1); add("fx", np.tanh(3 * np.sin(2 * np.pi * (41 * a + 90 / 20 * (1 - np.exp(-a * 20))))) * np.exp(-a * 3.2) + filt(R(1.1), 0, 900) * np.exp(-a * 26), t, g)
def wusch(t, d=.5, g=.25):
    a = tt(d); add("fx", filt(R(d), 300, 5000) * np.sin(np.pi * a / d) ** 2.5, t - d / 2, g)
def reifen(t, d, g=.1):
    a = tt(d); f = 900 - 260 * a / d; p = 2 * np.pi * np.cumsum(f * (1 + .015 * np.sin(2 * np.pi * 31 * a))) / SR
    add("fx", huelle((np.sin(p) + .5 * np.sin(2.01 * p)) * (.7 + .3 * filt(R(d), 0, 60)) + filt(R(d), 1500, 5000) * .4, .03, .09), t, g)
def motor(t, d, f0, f1, g):
    a = tt(d); p = 2 * np.pi * np.cumsum(np.linspace(f0, f1, len(a))) / SR
    add("fx", huelle(np.sin(p) + .4 * np.sin(2.01 * p) + .25 * np.sin(5.02 * p), .2, .2), t, g); add("fx", huelle(filt(R(d), 300, 2200), .2, .2), t, g * 1.2)
def tuer(t, d=.55):
    a = tt(d); add("fx", huelle(np.sin(2 * np.pi * np.cumsum(190 + 260 * a) / SR) * .4 + filt(R(d), 1500, 6000) * .5, .05, .1), t, .09)
def klack(t, g=.5):
    a = tt(.16); add("fx", np.sin(2 * np.pi * 95 * a) * np.exp(-a * 25) + filt(R(.16), 800, 4000) * np.exp(-a * 60) * .6, t, g)
def glocke(m, d=1.2):
    a = tt(d); return sum(np.sin(2 * np.pi * mid(m) * k * a) * g * np.exp(-a * (3 + 2 * k)) for k, g in ((1, 1), (2.76, .5), (5.4, .25)))

# ---- A: traurig, B: Bett rauscht an
for i, (m, fall) in enumerate(((58, 0), (57, 0), (56, -3))): add("musik", troete(m, (.3, .3, .78)[i], fall), .08 + i * .36, .55)
add("fx", schnarch(False, .5), F_("A", 18), .35)
motor(F_("B", 0), .95, 620, 190, .07); reifen(F_("B", 11), .5, .13); wusch(F_("B", 12), .9, .35)
a = tt(.16); [add("fx", huelle(np.sign(np.sin(2 * np.pi * 415 * a)) * .5 + np.sign(np.sin(2 * np.pi * 523 * a)) * .5, .01, .03), F_("B", f), .13) for f in (3, 8)]      # Hupe
klack(F_("B", 21), .5); tuer(F_("B", 22))
# ---- Groove: hell, huepfend, Dur
AKK = [(60, 64, 67, 71), (57, 60, 64, 67), (53, 57, 60, 64), (55, 59, 62, 65)]; GR = [36, 33, 29, 31]
def groove(t0, t1, dicht=1., start=0):
    k = 0
    while t0 + k * .125 < t1 - .01:
        t = t0 + k * .125; s = k % 16; takt = ((k + start) // 16) % 4; sw = .018 * (k % 2)
        if s in (0, 7, 10): add("drums", kick(), t, .8 * dicht)
        if s in (4, 12): add("drums", clap(), t, .5 * dicht)
        if k % 2 == 0: add("drums", hat(.04 if s % 4 else .09), t + sw, .16 * dicht, .2)
        elif dicht >= 1: add("drums", hat(.02), t + sw, .08, -.2)
        if s in (0, 3, 6, 10, 12): add("bass", bass808(GR[takt] + (12 if s in (6,) else 0), .2), t, .55)
        if s in (2, 6, 9, 14):
            for j, m in enumerate(AKK[takt]): add("musik", pluck(m + 12, .22), t + sw, .11, -.4 + .27 * j)
        k += 1
def melo(t0, noten, oct_=24, g=.2):
    for b, m in noten: add("musik", pluck(m + oct_, .4) + .3 * glocke(m + oct_, .4), t0 + b * .25, g, .15)
M1 = ((0, 55), (1, 60), (2, 64), (3, 62), (4.5, 64), (6, 67), (7, 64))
M2 = ((0, 57), (1, 60), (2, 64), (3, 69), (4.5, 67), (6, 64), (7, 60))
groove(T["C"], T["D"] - .0, 1); melo(T["C"], M1); melo(T["C"] + 2, M2[:5])
# C: hinsetzen, fallen lassen
add("fx", boing(.35), F_("C", 27), .22); wusch(F_("C", 47), .5, .2); a = tt(.9); add("fx", huelle(filt(R(.9), 200, 2600), .05, .6) * np.exp(-a * 2), F_("C", 63), .22); add("fx", boing(.5), F_("C", 70), .25)
# D: Brille, kurze Stille davor, dann Schlag
for b in ("drums", "bass", "musik"): i = int(T["D"] * SR); L[b][i:int(F_("D", 16) * SR)] *= np.exp(-np.arange(int(F_("D", 16) * SR) - i) / SR * 9)[:, None]
a = tt(.66); add("fx", np.sin(2 * np.pi * np.cumsum(1500 - 1250 * a / .66) / SR) * .5 * np.minimum(1, (.66 - a) / .02), T["D"], .16)            # fallendes Pfeifen
dumpf(F_("D", 16), 1.0); dumpf(F_("D", 28), .55)
for i, m in enumerate((36, 36, 39, 36, 34)): add("bass", bass808(m, .2), F_("D", 16) + i * .166, .6)
# E: Fahrt, Wiegenlied und Schnarchen
for b, m in enumerate((67, 64, 67, 72, 71, 67, 64, 60)): add("musik", glocke(m + 12, .9), T["E"] + b * .25, .13, .4 * (-1) ** b)
for c, x in enumerate(saege((48, 55, 60, 64), 2.05, 900)): i = int(T["E"] * SR); L["musik"][i:i + len(x), c] += huelle(x, .05, .2) * .4
for i in range(2): add("fx", schnarch(True, .52), F_("E", 2 + 24 * i), .9); add("fx", schnarch(False, .45), F_("E", 15 + 24 * i), .55)
motor(T["E"], 2.1, 300, 330, .03)
# F: Bremsen, Enten
motor(T["F"], 1.0, 330, 90, .04); reifen(F_("F", 12), .42, .09)
groove(F_("F", 0), F_("F", 38), .55)
t = F_("F", 26)
for i in range(6):
    if F_("F", 26) + i * .25 < F_("F", 38): add("fx", quak(.11, 760 + 60 * (i % 3)), t + i * .25, .20, .5)
dumpf(F_("F", 43), .5); add("fx", quak(.42, 360), F_("F", 45), .75, 0)
groove(F_("F", 56), T["G"], .55)
for i in range(4): add("fx", quak(.1, 800 + 70 * (i % 2)), F_("F", 57) + i * .16, .2, .5)
# G: Wecker und raus, H: Kraft
for i in range(3): add("fx", huelle(np.sign(np.sin(2 * np.pi * 1760 * tt(.06))), .002, .01), F_("G", 1) + i * .1, .10)
groove(T["G"], F_("H", 50), 1, 32); melo(F_("G", 12), M1); melo(F_("G", 60), M2)
add("fx", boing(.35), F_("G", 46), .2)
for i, m in enumerate((60, 64, 67, 72, 76, 79, 84)): add("musik", glocke(m, 1.4), F_("H", 2) + i * .05, .16, -.5 + .16 * i)
wusch(F_("H", 8), .5, .3); klack(F_("H", 46), .6); tuer(F_("H", 30), .6)
# Musik reisst ab, Ente haut ab
for b in ("drums", "bass", "musik"): L[b][int(F_("H", 52) * SR):int(F_("H", 74) * SR)] *= 0
a = tt(.35); add("fx", filt(R(.35), 600, 5000) * np.sin(2 * np.pi * np.cumsum(900 - 2300 * a) / SR) * np.exp(-a * 4), F_("H", 51), .5)                # Plattenkratzer
add("fx", quak(.16, 430), F_("H", 54), .8, -.3); add("fx", quak(.30, 380), F_("H", 60), .8, 0)
motor(F_("H", 53), 1.6, 160, 760, .07); reifen(F_("H", 53), .3, .07); wusch(F_("H", 74), .7, .3)
dumpf(F_("H", 74), .7); groove(F_("H", 74), T["H"] + 4.0, .8)
add("fx", quak(.13, 520), F_("H", 90), .35, .8)
mix = .9 * L["drums"] + .8 * L["bass"] + .8 * L["musik"] + 1.0 * L["fx"]
h = np.stack([R(.7), R(.7)], 1) * np.exp(-tt(.7) * 8)[:, None]; h /= np.sqrt((h ** 2).sum(0))
send = .45 * L["musik"] + .25 * L["fx"]; n = len(send) + len(h)
for c in (0, 1): mix[:, c] += .25 * np.fft.irfft(np.fft.rfft(filt(send[:, c], 250), n) * np.fft.rfft(h[:, c], n), n)[:len(mix)]
mix = mix[:N]; mix = np.tanh(mix / np.percentile(np.abs(mix), 99.9) * 1.5); mix *= .84 / np.abs(mix).max()
f = int(.15 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
with wave.open(str(V / "audio/short3.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("Laenge", GES, "RMS", {k: round(float(np.sqrt((mix[int(T[k] * SR):int((T[k] + BILDER[k] / 24) * SR)] ** 2).mean())), 3) for k in T})
