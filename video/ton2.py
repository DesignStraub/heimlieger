"""Ton fuer Short 2, komplett synthetisch (keine Stimme, keine fremde Musik). 120 BPM, Schnitte liegen auf dem Takt.
uv run --with numpy python video/ton2.py"""
import wave
from pathlib import Path
import numpy as np
V = Path(__file__).resolve().parent
SR, FPS = 48000, 24
BILDER = dict(A=48, B=24, C=24, D=60, E=48, F=48, G=60, H=60)
T, t = {}, 0
for k, n in BILDER.items():
    T[k] = t / FPS; t += n
GES = t / FPS
N = int(GES * SR)
rng = np.random.default_rng(5)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo=0, hi=None):
    X, f = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X /= 1 + (f / hi) ** 4
    if lo: X *= (f / lo) ** 4 / (1 + (f / lo) ** 4)
    return np.fft.irfft(X, len(x))
R = lambda d: rng.standard_normal(int(d * SR))
L = {k: np.zeros((N + SR * 4, 2)) for k in ("drums", "bass", "musik", "fx")}
def add(b, x, t, g=1., pan=0.):
    i = int(t * SR)
    if i < 0: x, i = x[-i:], 0
    x = x[:len(L[b]) - i]
    L[b][i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.41
    L[b][i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.41
# ---- Instrumente
def kick():
    a = tt(.45); return np.tanh(2.2 * np.sin(2 * np.pi * (46 * a + 150 / 38 * (1 - np.exp(-a * 38)))) * np.exp(-a * 7)) + filt(R(.45), 2500) * np.exp(-a * 300) * .25
def clap():
    a = tt(.35); e = sum(np.exp(-np.clip(a - d, 0, 9) * 160) * (a >= d) for d in (0, .011, .022)) * .5 + np.exp(-a * 17) * .6
    return filt(R(.35), 900, 7500) * e
def hat(d=.05): a = tt(d); return filt(R(d), 7500) * np.exp(-a * 4.5 / d)
def bass808(m, d, glide=None):
    a = tt(d); f = np.full(len(a), mid(m))
    if glide: f = mid(m) * (mid(glide) / mid(m)) ** np.clip((a - d * .55) / (d * .3), 0, 1)
    p = 2 * np.pi * np.cumsum(f) / SR
    return np.tanh(1.9 * np.sin(p) + .25 * np.sin(2 * p)) * np.minimum(1, a / .004) * np.minimum(1, (d - a) / .05) * np.exp(-a * 1.1)
def saege(ms, d, fc, det=.12):
    a = tt(d); x = [np.zeros(len(a)), np.zeros(len(a))]
    for m in ms:
        for v in (-det, -det / 3, det / 3, det):
            for c in (0, 1): x[c] += 2 * ((mid(m + v * (1 + .2 * c)) * a + rng.random()) % 1) - 1
    return [filt(q, 0, fc) / (len(ms) * 2.5) for q in x]
def pluck(m, d=.5):
    a = tt(d); return sum(np.sin(2 * np.pi * mid(m) * k * a) / k * np.exp(-a * (5 + 4 * k)) for k in (1, 2, 3, 5)) * np.minimum(1, a / .002)
BEAT = .5
AKK = [(57, 60, 64, 67), (53, 57, 60, 64), (48, 55, 60, 64), (55, 59, 62, 66)]   # Am7 F C G
GR = [33, 29, 36, 31]
DROP = T["D"]
# Anfang: Flaeche, Herzschlag, Puls
for c, x in enumerate(saege((45, 52, 57, 60, 64), DROP + .1, 700)):
    e = np.minimum(1, tt(DROP + .1)[:len(x)] / .6) * .5 + .5 * np.linspace(0, 1, len(x)) ** 2
    L["musik"][:len(x), c] += x * e * .5
for k in range(int(DROP / .25)):
    add("musik", pluck([69, 76, 72, 79, 76, 72][k % 6], .4), k * .25, .05 + .09 * k / 16, .5 * (-1) ** k)
for k in range(4): add("drums", kick() * .6, k * 1.0, .5)
for k in range(8): add("drums", hat(.03), DROP - 1 + k * .125, .05 + .02 * k)
for k in range(4): add("drums", clap(), DROP - .5 + k * .125, .12 + .07 * k)
a = tt(1.5); add("fx", filt(R(1.5), 500, 9000) * (a / 1.5) ** 3, DROP - 1.5, .30)          # Anlauf
L["drums"][int((DROP - .07) * SR):int(DROP * SR)] = 0                                    # kurze Luft vor dem Einsatz
# Hauptteil
def boom(t, g=1.):
    a = tt(2.4); add("fx", np.sin(2 * np.pi * (36 * a + 60 / 7 * (1 - np.exp(-a * 7)))) * np.exp(-a * 1.8) + filt(R(2.4), 0, 400) * np.exp(-a * 5) * .7, t, g)
    add("fx", filt(R(2.4), 3500) * np.exp(-a * 2.6), t, .10 * g)
boom(0, .55); boom(DROP, 1.0); boom(T["G"], .6)
k = 0
while DROP + k * .25 < T["H"] + 1.9:
    t = DROP + k * .25; q = k % 16; takt = (k // 8) % 4
    if q in (0, 6, 8, 11): add("drums", kick(), t, .85)
    if q % 8 == 4: add("drums", clap(), t, .55)
    add("drums", hat(), t, .13 if k % 2 == 0 else .20, .25)
    if q in (7, 15): add("drums", hat(.03), t + .0833, .12, -.3); add("drums", hat(.03), t + .1667, .12, -.3)
    if q == 10: add("drums", hat(.25), t, .12, -.2)
    if q % 8 == 0: add("bass", bass808(GR[takt], .8), t, .62)
    if q % 8 == 3: add("bass", bass808(GR[takt], .5), t, .5)
    if q % 8 == 6: add("bass", bass808(GR[takt], .48, GR[(takt + 1) % 4]), t, .52)
    add("musik", pluck(AKK[takt][[0, 2, 1, 3, 2, 3, 1, 2][k % 8]] + 24, .5), t, .11, .6 * np.sin(k))
    k += 1
for j in range(5):
    t0 = DROP + j * 2; d = min(2.1, GES + .5 - t0)
    if d <= .2: break
    for c, x in enumerate(saege([m + 12 for m in AKK[j % 4]], d, 2600)):
        e = np.minimum(1, tt(d)[:len(x)] / .02) * np.minimum(1, (d - tt(d)[:len(x)]) / .08)
        i = int(t0 * SR); L["musik"][i:i + len(x), c] += x * e * .55
# Seitenkette: Musik duckt sich unter dem Kick
duck = np.ones(len(L["musik"]))
k = 0
while DROP + k * .25 < GES:
    if k % 16 in (0, 6, 8, 11):
        i = int((DROP + k * .25) * SR); m = tt(.22); duck[i:i + len(m)] = np.minimum(duck[i:i + len(m)], .35 + .65 * m / .22)
    k += 1
L["musik"] *= duck[:, None]; L["bass"] *= (.45 + .55 * duck)[:, None]
# ---- Geraeusche
reg = np.stack([filt(R(GES + 4), 700, 9000), filt(R(GES + 4), 700, 9000)], 1)
innen = np.stack([filt(reg[:, 0], 0, 900), filt(reg[:, 1], 0, 900)], 1) * 1.6
x = np.arange(len(reg)) / SR
q = ((x >= T["E"]) & (x < T["F"])).astype(float); q = np.convolve(q, np.ones(960) / 960, "same")[:, None]
lau = np.where(x < DROP, .060, .030)[:, None]
L["fx"] += reg * lau * (1 - q) + innen * lau * 1.6 * q
for _ in range(26): a = tt(.02); add("fx", np.sin(2 * np.pi * rng.uniform(900, 2400) * a) * np.exp(-a * 260), T["E"] + rng.uniform(0, 2.2), rng.uniform(.03, .09), rng.uniform(-.8, .8))
def motor(t, d, f0, f1, g):
    a = tt(d); f = np.linspace(f0, f1, len(a)); p = 2 * np.pi * np.cumsum(f) / SR
    e = np.minimum(1, np.minimum(a / .25, (d - a) / .25)); add("fx", (np.sin(p) + .4 * np.sin(2.01 * p) + .25 * np.sin(5.02 * p)) * e, t, g); add("fx", filt(R(d), 300, 2200) * e, t, g * 1.3)
motor(0, 2.0, 210, 300, .035); motor(2.0, 1.0, 260, 60, .04); motor(T["F"], 2.0, 330, 390, .04); motor(T["H"], 2.5, 150, 520, .05)
def wusch(t, d=.5, g=.25):
    a = tt(d); add("fx", filt(R(d), 300, 5000) * np.sin(np.pi * a / d) ** 2.5, t - d / 2, g)
for s in "BCEFG": wusch(T[s], .36, .16)
a = tt(.05); [add("fx", np.sin(2 * np.pi * 1700 * a) * np.exp(-a * 120) + filt(R(.05), 3000) * np.exp(-a * 200), T["C"] + f / 24, .3) for f in (6, 10)]      # Licht an
a = tt(.16); add("fx", np.sin(2 * np.pi * (90 * a)) * np.exp(-a * 25) + filt(R(.16), 800, 4000) * np.exp(-a * 60) * .6, DROP + .14, .5)                       # Schloss
a = tt(1.5); add("fx", (np.sin(2 * np.pi * np.cumsum(180 + 90 * a) / SR) * .3 + filt(R(1.5), 1500, 6000) * .5) * np.sin(np.pi * a / 1.5) ** .7, DROP + .2, .07) # Tuerantrieb
for j in range(6): a = tt(.06); add("fx", np.sin(2 * np.pi * (520 + 90 * j) * a) * np.exp(-a * 70) + filt(R(.06), 2500) * np.exp(-a * 110) * .6, T["G"] + .16 + j * .125, .20, -.5 + .2 * j)
mix = .95 * L["drums"] + .9 * L["bass"] + .62 * L["musik"] + 1.0 * L["fx"]
# kurzer Hall auf Musik und Geraeusche
h = np.stack([R(1.1), R(1.1)], 1) * np.exp(-tt(1.1) * 5.5)[:, None]; h /= np.sqrt((h ** 2).sum(0))
send = .5 * L["musik"] + .35 * L["fx"]; n = len(send) + len(h)
for c in (0, 1): mix[:, c] += .28 * np.fft.irfft(np.fft.rfft(filt(send[:, c], 250), n) * np.fft.rfft(h[:, c], n), n)[:len(mix)]
mix = mix[:N]; mix = np.tanh(mix / np.abs(mix).max() * 2.1) * .89
f = int(.5 * SR); mix[-f:] *= (np.linspace(1, 0, f) ** 1.2)[:, None]
(V / "audio").mkdir(exist_ok=True)
with wave.open(str(V / "audio/short2.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("Laenge", GES, {k: round(v, 2) for k, v in T.items()}, "RMS je Szene", {k: round(float(np.sqrt((mix[int(T[k] * SR):int((T[k] + BILDER[k] / 24) * SR)] ** 2).mean())), 3) for k in T})
