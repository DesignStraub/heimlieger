#!/bin/zsh
# Endrender Short 2: zwei Blender gleichzeitig. Fertige Bilder bleiben, zum Neurechnen frames/k2<Szene> loeschen.
cd "$(dirname "$0")"; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
export PROZENT=${PROZENT:-75} SAMPLES=${SAMPLES:-32}
[ $# -eq 0 ] && set -- D E A G F H B C
printf '%s\n' "$@" | xargs -P 2 -I{} zsh -c "$B -b --factory-startup -P kino2.py -- {} anim > frames/k2_{}.log 2>&1; echo {} \$(ls frames/k2{} | wc -l)"
