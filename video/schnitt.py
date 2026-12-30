"""Untertitel, Texttafeln und Ton zum fertigen Short zusammensetzen.
uv run --with pillow python video/schnitt.py ziel.mp4"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
V=Path(__file__).resolve().parent; T=json.load(open(V/"timing.json")); FPS=24
ziel=sys.argv[1]; tx=V/"texte"; tx.mkdir(exist_ok=True)
SF="/System/Library/Fonts/Supplemental/"
F=lambda s,n="Arial Black.ttf": ImageFont.truetype(SF+n,s)
W,H=1080,1920
def umbruch(d,t,f,b):
    z,a=[],""
    for w in t.split():
        if d.textlength((a+" "+w).strip(),font=f)>b and a: z.append(a); a=w
        else: a=(a+" "+w).strip()
    return z+[a]
def unter(name,t,farbe):
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im); f=F(66); z=umbruch(d,t,f,820)
    y=1330-len(z)*42
    for l in z: d.text((500,y),l,font=f,fill=farbe,anchor="ma",stroke_width=8,stroke_fill=(10,12,20)); y+=84
    im.save(tx/name)
def tafel(name,zeilen,box=False):
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im)
    for t,g,y,c,fn in zeilen: d.text((W/2,y),t,font=F(g,fn),fill=c,anchor="mm",stroke_width=0 if box else 7,stroke_fill=(10,12,20))
    im.save(tx/name)
AB,AR="Arial Black.ttf","Arial Bold.ttf"
ein=[]   # (datei, von, bis)
KI,KA=(120,235,255),(255,214,60)
for s,z in T["szenen"].items():
    if s=="8": continue
    for l in z["zeilen"]:
        a,b=z["beginn"]+l["start"],min(z["beginn"]+l["ende"]+.25,z["beginn"]+z["dauer"])
        if l["id"]=="01_ki": b=min(b,z["beginn"]+z["zeilen"][1]["start"]-.35)   # Kameraschnitt auf Kalle
        teile=[l["text"]]
        if s=="2":
            m=z["marken"]+[l["ende"]+.25]; teile=["Vier Lenkmodule.","Ein Lidar.","Flügeltüren.","Und das Wichtigste:","ein Getränkehalter."]
        else: m=[l["start"],b-z["beginn"]]
        for i,t in enumerate(teile):
            n=f"u_{l['id']}_{i}.png"; unter(n,t,KI if l["rolle"]=="KI" else KA); ein.append((n,z["beginn"]+m[i],z["beginn"]+m[i+1]))
B=lambda s:T["szenen"][s]["beginn"]; D=lambda s:T["szenen"][s]["dauer"]
tafel("t_titel.png",[("Die Liege, die dich",64,300,"white",AB),("nach Hause fährt",64,385,"white",AB)]); ein.append(("t_titel.png",0,2.6))
tafel("t_sechs.png",[("6 Stunden später",74,575,"white",AB)]); ein.append(("t_sechs.png",B("4")+.1,B("4")+1.8))
tafel("t_morgen.png",[("Am nächsten Morgen",68,330,"white",AB)]); ein.append(("t_morgen.png",B("7")+.1,B("7")+1.8))
def rec():
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im); d.ellipse((70,140,102,172),fill=(255,40,40)); d.text((120,156),"REC",font=F(40,"Courier New Bold.ttf"),fill="white",anchor="lm"); d.text((70,205),"KALLE-CAM",font=F(40,"Courier New Bold.ttf"),fill="white",anchor="lm"); im.save(tx/"t_rec.png")
rec()
for s in ("3","4","5","6"): ein.append(("t_rec.png",B(s),B(s)+D(s)))
tafel("t_ende.png",[("HEIMLIEGER",124,250,(255,130,30),AB),("Du liegst. Sie fährt.",58,362,"white",AB),
  ("Konzeptstudie, nicht gebaut",40,442,(200,215,235),AR),("CAD und Making-of auf GitHub",40,496,(200,215,235),AR)]); ein.append(("t_ende.png",B("8")+.15,T["gesamt"]))
liste=V/"frames/liste.txt"; cmd=["ffmpeg","-y","-v","error"]
for s in T["szenen"]:
    soll=round(D(s)*FPS); ist=len(list((V/f"frames/s{s}").glob("*.png")))
    if ist<soll: sys.exit(f"Szene {s}: {ist} von {soll} Bildern")
    cmd+=["-framerate",str(FPS),"-t",str(D(s)),"-i",str(V/f"frames/s{s}/%04d.png")]
n=len(T["szenen"])
for f,_,_ in ein: cmd+=["-i",str(tx/f)]
cmd+=["-i",str(V/"audio/mix.wav")]
KINO="split[a][b];[b]curves=all='0/0 .55/0 1/1',gblur=sigma=26[c];[a][c]blend=all_mode=screen:all_opacity=.55,vignette=PI/5.5,noise=alls=5:allf=t,format=gbrp"
TRASH="scale=540:960:flags=area,eq=saturation=1.3:contrast=1.06,rgbashift=rh=2:bh=-2,noise=alls=12:allf=t,scale=1080:1920:flags=bilinear,format=gbrp"
g=""
for i,s in enumerate(T["szenen"]):
    f=TRASH if s in "3456" else KINO.replace("[a]",f"[a{i}]").replace("[b]",f"[b{i}]").replace("[c]",f"[c{i}]")
    g+=f"[{i}:v]format=gbrp,{f}[k{i}];"
g+="".join(f"[k{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0[v0]"
for i,(f,a,b) in enumerate(ein): g+=f";[v{i}][{n+i}:v]overlay=enable='between(t,{a:.3f},{b:.3f})':eof_action=repeat[v{i+1}]"
g+=f";[v{len(ein)}]fade=t=out:st={T['gesamt']-.35:.3f}:d=0.35,format=yuv420p[v]"
cmd+=["-filter_complex",g,"-map","[v]","-map",f"{n+len(ein)}:a","-c:v","libx264","-crf","18","-preset","medium","-c:a","aac","-b:a","192k","-t",f"{T['gesamt']:.3f}","-movflags","+faststart",ziel]
subprocess.run(cmd,check=True)
def ts(t): return "%02d:%02d:%02d,%03d"%(t//3600,t//60%60,t%60,t%1*1000)
srt=[]; 
for s,z in T["szenen"].items():
    for l in z["zeilen"]: srt.append((z["beginn"]+l["start"],z["beginn"]+l["ende"],l["text"]))
(V/"untertitel.srt").write_text("\n".join(f"{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n" for i,(a,b,t) in enumerate(srt)))
print("fertig",ziel)
