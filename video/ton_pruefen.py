"""Prueft, ob die Stimme in jeder Zeile klar ueber Musik und Geraeuschen liegt."""
import json,subprocess,numpy as np
from pathlib import Path
V=Path(__file__).resolve().parent;T=json.load(open(V/"timing.json"))
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(V/"audio/mix.wav"),"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
r=lambda a,b:20*np.log10(np.sqrt(np.mean(x[int(a*16000):int(b*16000)]**2))+1e-9)
for z in T["szenen"].values():
    for l in z["zeilen"]:
        a,b=z["beginn"]+l["start"],z["beginn"]+l["ende"]
        print(l["id"],f"Zeile {r(a,b):.1f} dB, davor {r(max(0,a-.5),a-.13):.1f} dB")
