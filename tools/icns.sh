#!/bin/zsh
# icns.sh <1024.png> <out.icns>
set -eu
set=$(mktemp -d)/AppIcon.iconset; mkdir -p "$set"
for s in 16 32 128 256 512; do
  sips -z $s $s "$1" --out "$set/icon_${s}x${s}.png" >/dev/null
  sips -z $((s*2)) $((s*2)) "$1" --out "$set/icon_${s}x${s}@2x.png" >/dev/null
done
iconutil -c icns "$set" -o "$2"
