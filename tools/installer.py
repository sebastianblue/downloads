#!/usr/bin/env python3
"""installer.py <product-id> <out-dir>
Writes the Installer resources for one product: background (light/dark, 1x/2x TIFF),
welcome.html, conclusion.html and the icon. pkg.sh picks them up via PKG_RESOURCES."""
import html, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = html.escape

STYLE = """<style>
:root{color-scheme:light dark}
body{font:13px/1.45 -apple-system,"Helvetica Neue",sans-serif;margin:0;padding:2px 2px;color:#142436}
@media (prefers-color-scheme:dark){body{color:#f5f1e7} .dim,h2,small{color:#a2b3c6!important}}
table.head{border-collapse:collapse;margin:0 0 10px}
table.head td{padding:0;vertical-align:middle}
h1{font:700 26px/1.1 "Helvetica Neue",sans-serif;letter-spacing:-.02em;margin:0 0 2px}
.tag{font-size:15px;margin:0 0 6px}
.dim{color:#5d6878}
h2{font:600 10px Menlo,monospace;text-transform:uppercase;letter-spacing:.06em;color:#5d6878;margin:12px 0 4px}
ul,ol{margin:0;padding-left:18px} li{margin:2px 0}
small{color:#5d6878;font:10.5px Menlo,monospace}
p{margin:0}
</style>"""


def page(body):
    return f"<!doctype html><html><head><meta charset='utf-8'>{STYLE}</head><body>{body}</body></html>\n"


def main():
    pid, out = sys.argv[1], sys.argv[2]
    data = json.load(open(os.path.join(ROOT, "products.json")))
    p = next(x for x in data["products"] if x["id"] == pid)
    ins = p["installer"]
    os.makedirs(out, exist_ok=True)

    # Background art
    tool = os.path.join(tempfile.mkdtemp(), "art")
    subprocess.run(["clang++", "-fobjc-arc", os.path.join(ROOT, "tools/installer-art.mm"), "-framework", "Cocoa", "-o", tool], check=True)
    subprocess.run([tool, os.path.join(ROOT, p["icon"]), out], check=True)
    for name in ("bg", "bg-dark"):
        subprocess.run(["tiffutil", "-cathidpicheck", f"{out}/{name}.png", f"{out}/{name}@2x.png",
                        "-out", f"{out}/{'background' if name == 'bg' else 'background-dark'}.tiff"],
                       check=True, capture_output=True)
        os.remove(f"{out}/{name}.png"); os.remove(f"{out}/{name}@2x.png")

    # Installer renders HTML as styled text (no images), so the icon lives in the background art.
    head = f"<h1>{e(ins['title'])}</h1><p class='tag'>{e(p['tagline'])}</p>"
    where = "".join(f"<li>{e(name)} &nbsp;<small>{e(path)}</small></li>" for name, path in ins["installs"])
    welcome = (head + f"<h2>This installs</h2><ul>{where}</ul>"
               f"<h2>Needs</h2><p>{e(p['requires'])}</p>")
    if ins.get("welcomeNote"):
        welcome += f"<h2>Before you continue</h2><p>{e(ins['welcomeNote'])}</p>"
    steps = "".join(f"<li>{e(s)}</li>" for s in ins["after"])
    done = (head + f"<p><strong>{e(ins['title'])} is installed.</strong></p>"
            f"<h2>Next</h2><ol>{steps}</ol>"
            f"<h2>More</h2><p class='dim'>Updates and other tools at downloads.sebastian.blue</p>")
    open(os.path.join(out, "welcome.html"), "w").write(page(welcome))
    open(os.path.join(out, "conclusion.html"), "w").write(page(done))
    print(f"installer resources for {pid} in {out}")


if __name__ == "__main__":
    main()
