#!/bin/zsh
# Kontaktbogen: bogen.sh ziel.png breite bild...
z=$1; w=$2; shift 2; n=$#; a=(); f=""; i=0
for p in "$@"; do a+=(-i "$p"); f+="[$i]scale=$w:-2[v$i];"; ((i++)); done
for ((k=0;k<n;k++)); do f+="[v$k]"; done
ffmpeg -y -v error "${a[@]}" -filter_complex "${f}hstack=inputs=$n" -frames:v 1 "$z"
