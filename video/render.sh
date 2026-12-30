#!/bin/zsh
# Rendert Kino- und Trash-Szenen nacheinander (parallel lagert ein 16-GB-Mac aus). Vorhandene Bilder bleiben: Zum Neurendern frames/sN loeschen.
# render.sh            alles
# render.sh 4 5        nur diese Szenen
cd "$(dirname "$0")"; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
r(){ for s in "$@"; do
  case $s in 8) d=kino.py; m=CYCLES; q=${SAMPLES:-32};; [1279]) d=kino.py; m=EEVEE; q=${SAMPLES:-18};; *) d=szene.py; m=EEVEE; q=${SAMPLES:-32};; esac
  mkdir -p frames/s$s
  MASCHINE=$m SAMPLES=$q $B -b --factory-startup -P $d -- $s anim > frames/log_s$s.txt 2>&1 || echo "Szene $s FEHLER"
  echo "Szene $s: $(ls frames/s$s | wc -l) Bilder"; done }
if [ $# -gt 0 ]; then r "$@"; else r 2 1 9 7 3 4 5 6 8; fi
