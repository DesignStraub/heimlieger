"""Ton fuer den Heimlieger-Short: Timing aus den Sprecherdateien, Musik und Geraeusche synthetisch.
uv run --with numpy python video/ton.py [platzhalter|elevenlabs] [fest]
"fest" behaelt timing.json: Eine neue Stimme wird in die vorhandenen Fenster eingepasst, nur Bilder mit Sprache muessen neu (Mund, Lichtband)."""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np
V = Path(__file__).resolve().parent
Q = sys.argv[1] if len(sys.argv) > 1 else "platzhalter"
FEST = "fest" in sys.argv
SR, FPS = 44100, 24
rng = np.random.default_rng(3)

def lade(p, tempo=1.0):
    x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(p),"-af",f"atempo={tempo:.4f}","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout, np.float32).copy()
    i = np.where(np.abs(x) > .012*max(1e-6,np.abs(x).max())/.5)[0]
    x = x[max(0,i[0]-600):i[-1]+2500]
    return x/np.sqrt(np.mean(x[np.abs(x)>.02*np.abs(x).max()]**2))*.13

# Vorlauf, Pausen zwischen den Zeilen, Nachlauf (Sekunden)
PLAN = {1:(1.6,[.55],.7), 2:(.3,[],.7), 3:(.9,[],.9), 4:(1.9,[1.0],.9), 9:(1.6,[],1.6), 5:(.7,[.35],3.7), 6:(1.6,[.35],3.2), 7:(2.0,[1.9],2.2), 8:(.6,[],1.5)}
txt = json.load(open(V/"sprechertext.json"))
szenen, stimmen, t0 = {}, [], 0.0
for s,(vor,gaps,nach) in PLAN.items():
    t, zz = vor, []
    zeilen = [z for z in txt if z["szene"]==s]
    for i,z in enumerate(zeilen):
        p = next(p for e in ("wav","mp3") if (p:=V/"audio"/Q/f"{z['id']}.{e}").exists())
        x = lade(p); d = len(x)/SR
        n = SR//FPS
        h = [float(np.sqrt(np.mean(x[k:k+n]**2))) for k in range(0,len(x),n)]
        m = max(h); h = [round(min(1,(v/m)**.7),3) for v in h]
        zz.append({**z,"start":round(t,3),"ende":round(t+d,3),"huelle":h})
        stimmen.append((t0+t,x,z["rolle"]))
        t += d + (gaps[i] if i < len(zeilen)-1 else nach)
    if not zeilen: t = vor+nach
    n = round(t*FPS); szenen[str(s)] = {"beginn":round(t0,4),"dauer":n/FPS,"zeilen":zz}
    if s == 2:
        a,b = zz[0]["start"], zz[0]["ende"]
        szenen["2"]["marken"] = [round(a+(b-a)*q,3) for q in (0,.21,.37,.55,.80)]
    t0 += n/FPS
GES = t0
if FEST:
    alt = json.load(open(V/"timing.json"))
    szenen, GES, stimmen = alt["szenen"], alt["gesamt"], []
    for z in szenen.values():
        for l in z["zeilen"]:
            p = next(p for e in ("wav","mp3") if (p:=V/"audio"/Q/f"{l['id']}.{e}").exists())
            soll, x = l["ende"]-l["start"], lade(p)
            q = len(x)/SR/soll
            if q > 1.5: x = lade(p, 1.35)
            print(l["id"], f"Laenge {len(x)/SR:.2f} s, Fenster {soll:.2f} s")
            stimmen.append((z["beginn"]+l["start"], x, l["rolle"]))
            n = SR//FPS; h = [float(np.sqrt(np.mean(x[k:k+n]**2))) for k in range(0,len(x),n)]; m = max(h)
            l["huelle"] = [round(min(1,(v/m)**.7),3) for v in h]
            l["ende"] = round(max(l["ende"], l["start"]+len(x)/SR),3)
    alt["quelle"] = Q; json.dump(alt, open(V/"timing.json","w"), ensure_ascii=False, indent=1)
else: json.dump({"quelle":Q,"gesamt":GES,"szenen":szenen}, open(V/"timing.json","w"), ensure_ascii=False, indent=1)
for s,z in szenen.items(): print(s, round(z["beginn"],2), round(z["dauer"],2))
print("gesamt", round(GES,2))

# ---------------------------------------------------------------- Synthese
N = int(GES*SR)+SR//10
def env(n,a,d): 
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def ton(f,d,dec,form="sin",a=.004):
    n=int(d*SR); t=np.arange(n)/SR
    w={"sin":np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t*6)+.12*np.sin(6*np.pi*f*t)*np.exp(-t*12),
       "saw":2*((f*t)%1)-1}[form]
    return w*env(n,a,dec)
def add(b,x,t,g=1.0):
    i=int(t*SR)
    if i>=len(b) or i<0: return
    x=x[:len(b)-i]; b[i:i+len(x)]+=x*g
def tp(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(f/fc)**4),len(x))
def rausch(d): return rng.standard_normal(int(d*SR))
def hp(x,fc): return x-tp(x,fc)
B=lambda s:szenen[str(s)]["beginn"]; D=lambda s:szenen[str(s)]["dauer"]; Z=lambda s,i,k="start":szenen[str(s)]["zeilen"][i][k]
midi=lambda m:440*2**((m-69)/12)

mus=np.zeros(N)
def lounge(t,ende,g=1.0):
    """Entspannter Bossa: gezupfte Akkorde, Bass, Shaker."""
    beat=60/112; ch=[(60,64,67,71),(57,60,64,67),(62,65,69,72),(55,59,62,65)]; roots=[36,33,38,31]; mel=[76,79,83,81,79,76,74,72,77,81,79,77,74,71,74,76]
    k=0
    while t<ende-.05:
        c=ch[(k//4)%4]; r=roots[(k//4)%4]
        if k%4 in (0,3): add(mus,ton(midi(r+12),.7,.28),t,.20*g)
        for off in ((0,.5) if k%2 else (.5,)):
            for q,m in enumerate(c): add(mus,ton(midi(m),.5,.16),t+off*beat+q*.006,.045*g)
        add(mus,ton(midi(mel[k%16]),.6,.22),t+(.5*beat if k%3==2 else 0),.075*g)
        for h in (0,.5): add(mus,hp(rausch(.05),6000)*env(int(.05*SR),.002,.015),t+h*beat,.035*g)
        t+=beat; k+=1
lounge(B(5),B(7),.9)
def flaeche(t,d,noten,g=.05,fc=900):
    """Warmer Streicherteppich aus verstimmten Saegezaehnen."""
    n=int(d*SR); tt=np.arange(n)/SR; e=np.minimum(1,np.minimum(tt/1.0,(d-tt)/.9)).clip(0); x=np.zeros(n)
    for m in noten:
        for v in (-.10,-.03,.04,.11): x+=2*((midi(m+v)*tt+rng.random())%1)-1
    add(mus,tp(x,fc)*e/len(noten),t,g*4)
def boom(t,g=.6):
    n=int(2.4*SR); tt=np.arange(n)/SR
    add(mus,(np.sin(2*np.pi*(34*tt+14*(1-np.exp(-tt*9))/2))*np.exp(-tt*1.9)+tp(rng.standard_normal(n),240)*np.exp(-tt*5)*.9),t,g)
def puls(t0,t1,bpm,basis,g=.05):
    b,k,t=60/bpm/2,0,t0; muster=[0,12,7,12,3,12,7,15]
    while t<t1-.05:
        add(mus,tp(ton(midi(basis+muster[k%8]),.3,.10,"saw"),1500),t,g*min(1,(t-t0)/1.2+.3)); t+=b; k+=1
c1=B(1)+Z(1,1)-.35
boom(B(1)+.05,.42); flaeche(B(1),D(1)+.6,(33,40,45,52,57),.05); puls(B(1)+1.2,c1,96,45,.03); boom(c1,.14)
M2=[B(2)+m for m in szenen["2"]["marken"]]
for k,t_ in enumerate((M2[0]-.1,M2[1]-.1,M2[2]-.12,M2[4]-.45)): boom(max(B(2),t_),(.45,.35,.6,.4)[k])
flaeche(B(2),M2[2]-B(2)+.5,(33,45,52,55),.045); flaeche(M2[2]-.1,B(3)-M2[2]+.1,(41,48,53,57,60),.06,1500); puls(B(2),B(3)-.3,96,45,.03)
boom(B(9),.55); flaeche(B(9),D(9)+.1,(38,45,50,53,57),.055,1300); puls(B(9),B(9)+D(9),112,50,.05)
flaeche(B(8),D(8),(36,43,48,52,55,59),.05,1400); boom(B(8)+.02,.13)
# Schlaflied als Spieluhr in Szene 7, Jingle in Szene 8
t=B(7)
for i,m in enumerate([76,76,79,76,76,79,76,79,84,83,81,81,79]):   # Brahms (gemeinfrei)
    add(mus,ton(midi(m+12),1.3,.45),t,.07); t+=[.25,.25,.75,.25,.25,.75,.25,.25,.5,.5,.5,.5,.7][i]*1.15
for i,m in enumerate([60,64,67,72,76,79,84]): add(mus,ton(midi(m),1.8,.6),B(8)+i*.07,.10)
for m in (48,60,64,67,71,76): add(mus,ton(midi(m),2.2,.9),B(8)+D(8)-1.4,.07)

club=np.zeros(N); b=60/126; t=B(3); k=0
while t<B(9):
    n=int(.32*SR); tt=np.arange(n)/SR
    add(club,np.sin(2*np.pi*(48*tt+22*(1-np.exp(-tt*28))/1.0))*np.exp(-tt*9),t,.55)
    add(club,hp(rausch(.09),7000)*env(int(.09*SR),.001,.03),t+b/2,.13)
    if k%2: add(club,hp(rausch(.16),1500)*env(int(.16*SR),.001,.05),t,.12)
    r=[33,33,36,31][(k//4)%4]
    for q in (.25,.5,.75): add(club,tp(ton(midi(r+12),.16,.08,"saw"),700),t+q*b,.26)
    if k%2==0:
        for m in (57,60,64): add(club,tp(ton(midi(m+[0,0,3,-2][(k//4)%4]),.22,.09,"saw"),2600),t+b*.75,.05)
    t+=b; k+=1
i4=int((B(4)+1.6)*SR); dumpf=tp(club,190)
bl=np.clip((np.arange(N)-i4)/(SR*.8),0,1); club=club*(1-bl)*.75+dumpf*bl*1.0
i5=int(B(9)*SR); club[max(0,i5-4000):i5]*=np.linspace(1,0,min(4000,i5))

fx=np.zeros(N)
def summen(t,d,g=.02,f=95):
    n=int(d*SR); tt=np.arange(n)/SR; e=np.minimum(1,np.minimum(tt/.5,(d-tt)/.5)).clip(0)
    add(fx,(np.sin(2*np.pi*f*tt+.6*np.sin(2*np.pi*5*tt))+.5*np.sin(2*np.pi*f*3.01*tt)+.25*np.sin(2*np.pi*f*6.02*tt))*e,t,g)
summen(B(1),D(1),.012); summen(B(9),D(9),.03,120); summen(B(5),D(5)-1.7); summen(B(6),max(.8,Z(6,0)-.1)); summen(B(7),1.1)
def piep(t,f=1320,g=.07): add(fx,ton(f,.12,.05),t,g); add(fx,ton(f*1.5,.16,.06),t+.09,g)
piep(B(1)+Z(1,0)-.3); piep(B(5)+Z(5,1)-.28); piep(B(7)+Z(7,0)-.28); piep(B(4)+Z(4,1)-.3,880); piep(B(7)+Z(7,1)-.3)
# Kameraschwenks in der Technikschau
for m in [q for i,q in enumerate(szenen["2"]["marken"]) if i in (1,2)]+[szenen["2"]["marken"][4]-.3]:
    n=int(.35*SR); w=tp(hp(rausch(.35),500),3500)*np.sin(np.pi*np.arange(n)/n)**2; add(fx,w,B(2)+m-.35,.10)
# Tuerantrieb: leises Surren mit Klick
def tuer(t,auf=True):
    n=int(1.0*SR); tt=np.arange(n)/SR; f=(260+140*tt) if auf else (400-140*tt)
    add(fx,tp(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),900)*np.sin(np.pi*tt/1.0)**.6,t,.022)
    add(fx,tp(rausch(.12),1200)*env(int(.12*SR),.001,.025),t if auf else t+1.0,.30)
tuer(B(2)+szenen["2"]["marken"][2]-.05); tuer(B(7)+1.1); tuer(B(7)+Z(7,1,"ende")+.15,False); tuer(B(8)+.5)
# Aufprall: Rumms und Feder
land=B(4)+Z(4,0)+.9; n=int(.7*SR); tt=np.arange(n)/SR
add(fx,np.sin(2*np.pi*(60*tt))*np.exp(-tt*16),land,.5); add(fx,tp(rausch(.2),900)*env(int(.2*SR),.002,.05),land,.35)
add(fx,np.sin(2*np.pi*(190*tt+9*np.sin(2*np.pi*11*tt)*np.exp(-tt*4)))*np.exp(-tt*6),land+.03,.14)
# Doener: Kassenklingel
for f in (2093,2637): add(fx,ton(f,.8,.3),B(5)+D(5)-1.0,.06)
# Bremse und Igel
n=int(.28*SR); tt=np.arange(n)/SR; add(fx,np.sin(2*np.pi*(1500*tt-900*tt**2))*np.sin(np.pi*tt/.28),B(6)+Z(6,0)-.42,.045)
for i in range(18):
    add(fx,hp(rausch(.02),3000)*env(int(.02*SR),.001,.006),B(6)+.3+i*D(6)/20,.05)
# Grillen im Park
n=int(D(6)*SR); tt=np.arange(n)/SR; add(fx,np.sin(2*np.pi*4300*tt)*(np.sin(2*np.pi*28*tt)>0)*(np.sin(2*np.pi*1.3*tt)>.2),B(6),.007)
# Schnarchen (ein, Pfeifen aus)
t=B(7)+.2
while t<B(8)-1.0:
    n=int(.8*SR); tt=np.arange(n)/SR
    s=tp(rausch(.8),650)*(.55+.45*np.sign(np.sin(2*np.pi*31*tt)))*np.sin(np.pi*tt/.8)**1.5
    add(fx,s,t,.40)
    add(fx,np.sin(2*np.pi*(1050*tt-180*tt**2))*np.sin(np.pi*tt/.8)**2,t+.9,.016); t+=1.8

stm=np.zeros(N); duck=np.ones(N)
for t,x,r in stimmen:
    if r=="KI":   # leichter Lautsprecherklang
        x=.8*x+.2*hp(x,1800); e=np.concatenate([x,np.zeros(4000)]); e[700:700+len(x)]+=.22*x; x=e
    add(stm,x,t,1.0); a,b_=int((t-.12)*SR),int((t+len(x)/SR+.1)*SR); duck[max(0,a):b_]=.38
k=int(.08*SR); duck=np.convolve(duck,np.ones(k)/k,"same")
mix=stm*1.15+(mus*.68+club*.5)*duck+fx
mix[-int(.4*SR):]*=np.linspace(1,0,int(.4*SR)); mix=np.tanh(mix*1.1)*.9
with wave.open(str(V/"audio/mix_roh.wav"),"wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg","-y","-v","error","-i",str(V/"audio/mix_roh.wav"),"-af","loudnorm=I=-14:TP=-1.2:LRA=11","-ar","48000","-ac","2",str(V/"audio/mix.wav")],check=True)
