#!/bin/zsh
# pkg.sh <out.pkg> <identifier> <version> <title> <postinstall: coreaudio|au|none> <bundle>=<install dir> ...
# Builds a macOS installer package. Bundles are never relocated to copies found elsewhere on disk.
# Unsigned unless SIGN_INSTALLER="Developer ID Installer: …" is set.
# PKG_RESOURCES=<dir from tools/installer.py> adds the background, welcome and finish screens.
set -eu
export COPYFILE_DISABLE=1   # no ._ AppleDouble files in the payload
out=$1 id=$2 ver=$3 title=$4 post=$5; shift 5
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
root="$work/root"; scripts="$work/scripts"; mkdir -p "$root" "$scripts"
for spec in "$@"; do
  src=${spec%%=*} dir=${spec#*=}
  mkdir -p "$root$dir"
  ditto --norsrc --noextattr "$src" "$root$dir/${src:t}"
  codesign --verify --strict --all-architectures "$root$dir/${src:t}"
done
xattr -cr "$root"
case $post in
  coreaudio) printf '#!/bin/sh\nkillall coreaudiod 2>/dev/null\nkillall -9 AudioComponentRegistrar 2>/dev/null\nexit 0\n' > "$scripts/postinstall" ;;
  au)        printf '#!/bin/sh\nkillall -9 AudioComponentRegistrar 2>/dev/null\nexit 0\n' > "$scripts/postinstall" ;;
  none)      ;;
esac
[[ -f "$scripts/postinstall" ]] && chmod +x "$scripts/postinstall"
pkgbuild --analyze --root "$root" "$work/components.plist" >/dev/null
n=$(plutil -convert json -o - "$work/components.plist" | python3 -c 'import json,sys;print(len(json.load(sys.stdin)))')
for ((i=0;i<n;i++)); do
  plutil -replace $i.BundleIsRelocatable -bool NO "$work/components.plist"
  plutil -replace $i.BundleOverwriteAction -string upgrade "$work/components.plist"
done
args=(--root "$root" --component-plist "$work/components.plist" --identifier "$id" --version "$ver" --install-location /)
[[ -f "$scripts/postinstall" ]] && args+=(--scripts "$scripts")
pkgbuild $args "$work/component.pkg" >/dev/null
extra=""
if [[ -n "${PKG_RESOURCES:-}" ]]; then
  extra='  <background file="background.tiff" alignment="bottomleft" scaling="none"/>
  <background-darkAqua file="background-dark.tiff" alignment="bottomleft" scaling="none"/>
  <welcome file="welcome.html" mime-type="text/html"/>
  <conclusion file="conclusion.html" mime-type="text/html"/>'
fi
cat > "$work/dist.xml" <<XML
<?xml version="1.0" encoding="utf-8"?>
<installer-gui-script minSpecVersion="2">
  <title>$title</title>
  <options customize="never" require-scripts="false" hostArchitectures="arm64,x86_64"/>
$extra
  <domains enable_localSystem="true"/>
  <choices-outline><line choice="default"><line choice="$id"/></line></choices-outline>
  <choice id="default"/>
  <choice id="$id" visible="false"><pkg-ref id="$id"/></choice>
  <pkg-ref id="$id" version="$ver" onConclusion="none">component.pkg</pkg-ref>
</installer-gui-script>
XML
sign=(); [[ -n "${SIGN_INSTALLER:-}" ]] && sign=(--sign "$SIGN_INSTALLER")
res=(); [[ -n "${PKG_RESOURCES:-}" ]] && res=(--resources "$PKG_RESOURCES")
productbuild --distribution "$work/dist.xml" --package-path "$work" $res $sign "$out" >/dev/null
echo "built ${out:t} ($(du -h "$out" | cut -f1 | tr -d ' '))"
