#!/bin/zsh
# icns.sh <1024.png> <out.icns>
set -eu
set=$(mktemp -d)/AppIcon.iconset; mkdir -p "$set"
for s in 16 32 128 256 512; do
  sips -z $s $s "$1" --out "$set/icon_${s}x${s}.png" >/dev/null
  sips -z $((s*2)) $((s*2)) "$1" --out "$set/icon_${s}x${s}@2x.png" >/dev/null
done
if ! iconutil -c icns "$set" -o "$2"; then
  # Pack the existing PNG representations as standard ICNS chunks.
  node - "$set" "$2" <<'JS'
const fs = require("node:fs");
const [, , dir, dest] = process.argv;
function chunk(id, bytes) {
  const header = Buffer.alloc(8);
  header.write(id,0,4,"ascii");
  header.writeUInt32BE(bytes.length+8,4);
  return Buffer.concat([header, bytes]);
}
const sizes=[[16,"icp4","ic11"],[32,"icp5","ic12"],[128,"ic07","ic13"],[256,"ic08","ic14"],[512,"ic09","ic10"]];
const parts=[];
for (const [size,base,retina] of sizes) {
  for(const [suffix,id,scale] of [["",base,1],["@2x",retina,2]]) {
    const png=fs.readFileSync(dir+"/icon_"+size+"x"+size+suffix+".png");
    if(png.readUInt32BE(16)!==size*scale || png.readUInt32BE(20)!==size*scale) throw Error(id);
    parts.push(chunk(id,png));
  }
}
fs.writeFileSync(dest,chunk("icns",Buffer.concat(parts)));
JS
fi
