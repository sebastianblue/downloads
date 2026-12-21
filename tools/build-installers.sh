#!/bin/zsh
# Builds the four branded installers into build/dist from the staged bundles in build/.
set -eu
cd "${0:A:h:h}/build"
C=/Library/Audio/Plug-Ins/Components X=stage/x/Sebastian-Blue-Plugins
mk(){ local id=$1; shift; python3 ../tools/installer.py $id res/$id >/dev/null; PKG_RESOURCES=res/$id ../tools/pkg.sh "$@" 2>&1 | grep -v '^write: Permission denied'; }
mk bluebell    dist/Bluebell-1.0.pkg   blue.sebastian.bluebell.pkg     1.0.0 "Bluebell 1.0" coreaudio stage/Bluebell/Bluebell.app=/Applications stage/Bluebell/Bluebell.driver=/Library/Audio/Plug-Ins/HAL
mk bluewire    dist/Bluewire-1.1.pkg   blue.sebastian.bluewire.pkg     1.1.0 "Bluewire 1.1" au bw/Bluewire/Bluewire.app=/Applications bw/Bluewire/Bluewire.component=$C bw/Bluewire/Bluewire.vst3=/Library/Audio/Plug-Ins/VST3
mk bluedistort dist/Porta-Warp-1.1.pkg com.sebastianblue.portawarp.pkg 1.1.0 "Porta Warp 1.1" au "$X/Porta Warp.component=$C" "$X/Blue Room.component=$C"
mk blue-room   dist/Blue-Room-1.0.pkg  com.sebastianblue.blueroom.pkg  1.0.0 "Blue Room 1.0" au "$X/Blue Room.component=$C"
