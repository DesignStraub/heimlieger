#!/bin/zsh
# Probebilder: probe3.sh <ziel.jpg> A:.05,.7 B:.8 ...   (3 Blender gleichzeitig)
cd "$(dirname "$0")"; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; z=$1; shift
rm -f frames/k3_?_???.png
printf '%s\n' "$@" | xargs -P 3 -I{} zsh -c 'a={}; s=${a%%:*}; PROZENT=${PROZENT:-50} SAMPLES=${SAMPLES:-24} '$B' -b --factory-startup -P kino3.py -- $s still ${(s:,:)${a#*:}} 2>&1 | grep -E "DAUER|Error|line [0-9]"'
uv run -q --with pillow python - "$z" <<'P'
import glob,sys
from PIL import Image
L=sorted(glob.glob("frames/k3_?_???.png")); n=min(5,len(L)); k=Image.new("RGB",(n*400,-(-len(L)//n)*711))
for i,x in enumerate(L): k.paste(Image.open(x).convert("RGB").resize((400,711)),((i%n)*400,(i//n)*711))
k.save(sys.argv[1]); print(L)
P
