# downloads.sebastian.blue

Mac audio tools by Sebastian Blue: Bluebell, Bluewire, Bluedistort (Porta Warp, Brackish II), Blue Room, Buffering II and Porta 424.

The files live in [Releases](https://github.com/sebastianblue/downloads/releases). `products.json` is the source of truth for the page.

## Ship a new version

```sh
python3 tools/site.py release bluebell 1.1.0 path/Bluebell-1.1.pkg=Installer path/Bluebell-1.1-Mac.zip="Zip with source" --notes "What changed"
git commit -am "Bluebell 1.1.0" && git push
```

That hashes the files, creates the GitHub release `bluebell-v1.1.0` with a `SHA256SUMS`, makes it the current version on the page, moves the older one under "Older versions" and repoints `/bluebell/latest/`.

- `tools/pkg.sh` builds a macOS installer package from app, plug-in or driver bundles (set `SIGN_INSTALLER` to sign).
- `tools/icons.mm` draws the app icons; `tools/icns.sh` turns a 1024 px PNG into an `.icns`.
- `tools/site.py build` regenerates the page after editing product copy in `products.json`.

Bluebell uses the pixel cat master in `icons/bluebell.png`. Regenerate its app icon with `zsh tools/icns.sh icons/bluebell.png icons/bluebell.icns` and copy the result to `Source/AppIcon.icns` before building the Mac app.
