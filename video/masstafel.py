"""Setzt die Ansichten mit Masslinien zusammen. uv run --with pillow python video/masstafel.py"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
O = Path(__file__).resolve().parent.parent/"docs/images"
F = lambda s,b=True: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf"%(" Bold" if b else ""), s)
S=600; BG=(226,232,240); C=(30,60,110)
W,H=2560,2260; im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
def put(n,x,y): i=Image.open(O/f"roh_{n}.png"); im.paste(i,(x,y),i)
def mh(x0,x1,y,t):
    d.line((x0,y,x1,y),fill=C,width=3)
    for x in (x0,x1): d.line((x,y-14,x,y+14),fill=C,width=3)
    d.text(((x0+x1)/2,y-8),t,font=F(32),fill=C,anchor="mb")
def mv(x,y0,y1,t):
    d.line((x,y0,x,y1),fill=C,width=3)
    for y in (y0,y1): d.line((x-14,y,x+14,y),fill=C,width=3)
    d.text((x+20,(y0+y1)/2),t,font=F(32),fill=C,anchor="lm")
d.text((70,40),"Heimlieger · Ansichten",font=F(56),fill="black"); d.text((70,112),"Maße in mm, Konzeptstand aus Fusion 360",font=F(32,False),fill=(90,90,90))
sx,sy=60,200; put("seite",sx,sy); X=lambda x:sx+720+(x-.02)*S; Z=lambda z:sy+540-(z-.8)*S
mh(X(-1.008),X(1.054),Z(0)+135,"2062"); mh(X(-.68),X(.68),Z(0)+65,"Radstand 1360"); mv(X(1.054)+40,Z(1.605),Z(0),"1605")
fx=1760; put("front",fx,sy); Y=lambda y:fx+330+(y+.03)*S
mh(Y(-.435),Y(.435),Z(0)+135,"870"); mh(Y(-.36),Y(.36),Z(0)+65,"Spur 720")
oy=1440; put("oben",sx,oy); d.text((sx+20,oy-10),"Oben",font=F(36),fill="black")
d.text((sx+20,sy+10),"Seite",font=F(36),fill="black"); d.text((fx+20,sy+10),"Front",font=F(36),fill="black")
# Front mit offenen Tueren, 900 px breit -> Massstab 900/2.2
ox,ow=1600,900; k=ow/2.2; i=Image.open(O/"roh_offen.png").resize((ow,int(1200*ow/1320))); im.paste(i,(ox,1360),i)
d.text((ox+20,1350),"Türen offen",font=F(36),fill="black"); yb=1360+i.height/2+.95*k
mh(ox+ow/2-.892*k,ox+ow/2+.892*k,yb+70,"1784"); 
im.save(O/"ansichten.png",optimize=True)
