#!/bin/zsh
# Builds the branded installers into build/dist from the staged bundles in build/.
set -eu
cd "${0:A:h:h}/build"
# ONLY="bluedistort blue-room" builds just those
C=/Library/Audio/Plug-Ins/Components X=stage/x/Sebastian-Blue-Plugins
mk(){ local id=$1; shift; if [ $# -gt 0 ] && [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $id "* ]]; then return 0; fi; python3 ../tools/installer.py $id res/$id >/dev/null; PKG_RESOURCES=res/$id ../tools/pkg.sh "$@" 2>&1 | grep -v '^write: Permission denied'; }
mk bluebell    dist/Bluebell-1.3.1.pkg   blue.sebastian.bluebell.pkg     1.3.1 "Bluebell 1.3.1" coreaudio stage/Bluebell/Bluebell.app=/Applications stage/Bluebell/Bluebell.driver=/Library/Audio/Plug-Ins/HAL
mk bluewire    dist/Bluewire-1.1.pkg   blue.sebastian.bluewire.pkg     1.1.0 "Bluewire 1.1" au bw/Bluewire/Bluewire.app=/Applications bw/Bluewire/Bluewire.component=$C bw/Bluewire/Bluewire.vst3=/Library/Audio/Plug-Ins/VST3
mk bluedistort dist/Porta-Warp-1.1.1.pkg com.sebastianblue.portawarp.pkg 1.1.1 "Porta Warp 1.1.1" au "$X/Porta Warp.component=$C" "$X/Blue Room.component=$C"
mk blue-room   dist/Blue-Room-1.0.1.pkg com.sebastianblue.blueroom.pkg  1.0.1 "Blue Room 1.0.1" au "$X/Blue Room.component=$C"
if [[ -d buffering-ii || "${ONLY:-}" == "buffering-ii" ]]; then
  mk buffering-ii dist/Buffering-II-2.1.pkg com.sebastianblue.bufferingii.pkg 2.1.0 "Buffering II 2.1" none "buffering-ii/Buffering II.component=$C" "buffering-ii/Buffering II.vst3=/Library/Audio/Plug-Ins/VST3"
fi
