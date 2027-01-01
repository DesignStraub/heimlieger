#!/bin/zsh
# Endrender Short 3: drei Blender gleichzeitig. Fertige Bilder bleiben, zum Neurechnen frames/k3<Szene> loeschen.
cd "$(dirname "$0")"; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
export PROZENT=${PROZENT:-75} SAMPLES=${SAMPLES:-18}
[ $# -eq 0 ] && set -- C G H F A B D E
printf '%s\n' "$@" | xargs -P 3 -I{} zsh -c "$B -b --factory-startup -P kino3.py -- {} anim > frames/k3_{}.log 2>&1; echo {} \$(ls frames/k3{} | wc -l)"
