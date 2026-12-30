"""Zerlegt je eine Aufnahme fuer KI und Kalle an den 2-s-Pausen und passt die Saetze ins feste Timing ein.
uv run --with numpy python video/stimmen.py ki.mp3 kalle.mp3   -> video/audio/elevenlabs/<id>.wav"""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np
V=Path(__file__).resolve().parent; SR=44100
txt=json.load(open(V/"sprechertext.json")); T=json.load(open(V/"timing.json"))
MARKEN=T["szenen"]["2"]["marken"]
def lade(p,tempo=1.0):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(p),"-af",f"atempo={tempo}","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
def teile(x,pause):
    """Abschnitte mit Ton, getrennt durch Stille von mindestens pause Sekunden."""
    n=SR//100; e=np.array([np.sqrt(np.mean(x[i:i+n]**2)) for i in range(0,len(x)-n,n)]); laut=np.where(e>.012)[0]
    g=np.split(laut,np.where(np.diff(laut)>pause*100)[0]+1)
    return [x[max(0,(s[0]-3)*n):(s[-1]+7)*n].copy() for s in g]
def rand(x):
    k=int(.008*SR); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k); return x
def kleben(ts,pause):
    r=[]
    for i,t in enumerate(ts): r+=[rand(t)]+([np.zeros(int(pause*SR),np.float32)] if i<len(ts)-1 else [])
    return np.concatenate(r)
ziel=V/"audio/elevenlabs"; ziel.mkdir(parents=True,exist_ok=True)
# Kalle leicht schneller, wo gleich danach die KI antwortet
TEMPO={"07_kalle":1.12,"09_kalle":1.2}
for rolle,datei in (("KI",sys.argv[1]),("Kalle",sys.argv[2])):
    ids=[z["id"] for z in txt if z["rolle"]==rolle]; s=teile(lade(datei),1.3)
    if len(s)!=len(ids): sys.exit(f"{rolle}: {len(s)} Abschnitte gefunden, {len(ids)} erwartet")
    for k,(i,x) in enumerate(zip(ids,s)):
        w=teile(x,.24)
        if i=="03_ki":      # jede Aussage auf ihren Schnitt legen
            if len(w)!=5: sys.exit(f"03_ki: {len(w)} Teile statt 5")
            y=np.zeros(int((MARKEN[4]-MARKEN[0])*SR)+len(w[4]),np.float32)
            for m,t in zip(MARKEN,w):
                a=int((m-MARKEN[0])*SR); y[a:a+len(t)]+=rand(t)
        elif rolle=="KI": y=kleben(w,.2 if i=="01_ki" else .28)
        else: y=teile(lade(datei,TEMPO[i]),1.0)[k] if i in TEMPO else x; y=rand(y)
        with wave.open(str(ziel/f"{i}.wav"),"wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y/max(1e-6,abs(y).max())*.9,-1,1)*32767).astype("<i2").tobytes())
        print(i,len(w),"Teile",round(len(y)/SR,2),"s")
