#!/bin/zsh
# First releases for the site. Pass --dry-run to only update products.json and the page.
set -eu
cd "${0:A:h:h}"
d=build/dist
py=(python3 tools/site.py release)
$py bluebell 1.0.0 "$d/Bluebell-1.0.pkg=Installer" "$d/Bluebell-1.0-Mac.zip=Zip with source and Install.command" \
  --notes "First release. Four loopback cables, per-app volume up to 200%, mute, three-band EQ, output routing and recording." --date 2026-12-20 "$@"
$py bluewire 1.1.0 "$d/Bluewire-1.1.pkg=Installer" "$d/Bluewire-1.1-Mac.zip=Zip with source and Install.command" \
  --notes "Room codes and the app icon. Mac app, AU and VST3 with a browser receiver." --date 2026-12-20 "$@"
$py bluedistort 1.1.0 "$d/Porta-Warp-1.1.pkg=Installer (Porta Warp + Blue Room)" "$d/Porta-Warp-1.1-AU.zip=Porta Warp + Blue Room zip" \
  "$d/Brackish-II-AU.zip=Brackish II for Logic (zip)" "$d/Porta-Warp-Demo.mp3=Porta Warp demo, every preset" "$d/Brackish-II-Demo.mp3=Brackish II demo, all 12 presets" \
  --notes "Porta Warp 1.1: the Weather layer, Blue Room grains and a standalone Blue Room AU. Brackish II included." --date 2026-12-20 "$@"
$py blue-room 1.0.0 "$d/Blue-Room-1.0.pkg=Installer" "$d/Blue-Room-1.0-AU.zip=Zip with Install.command" \
  --notes "First standalone release of the Blue Room grain partner." --date 2026-12-20 "$@"
