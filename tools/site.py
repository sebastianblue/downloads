#!/usr/bin/env python3
"""downloads.sebastian.blue: release manager and static site builder.

  tools/site.py build
      Regenerate index.html and the stable /<product>/latest/ links from products.json.

  tools/site.py release <product> <version> <file>[=Label] ... --notes "What changed" [--dry-run]
      Hash the files, create the GitHub release <product>-v<version> with the files and a
      SHA256SUMS, record it in products.json as the newest version, and rebuild the site.
      The first file is the main download. Commit and push afterwards to update the page.
"""
import argparse, datetime, hashlib, html, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "products.json")
e = html.escape


def load():
    with open(MANIFEST) as f:
        return json.load(f)


def save(data):
    with open(MANIFEST, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def url(repo, rel, asset):
    return f"https://github.com/{repo}/releases/download/{rel['tag']}/{asset['name']}"


def size(n):
    for unit in ("bytes", "KB", "MB", "GB"):
        if n < 1000 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "bytes" else f"{n:.1f} {unit}".replace(".0 ", " ")
        n /= 1000


def date(s):
    d = datetime.date.fromisoformat(s)
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def asset_row(repo, rel, a):
    return (f'<li><a href="{e(url(repo, rel, a))}">{e(a.get("label") or a["name"])}</a>'
            f'<span class="meta">{e(a["name"])} · {size(a["size"])}</span></li>')


def product_html(repo, p):
    rels = p["releases"]
    if not rels:
        return ""
    cur = rels[0]
    main, extras = cur["assets"][0], cur["assets"][1:]
    pid = e(p["id"])
    features = "".join(f"<li>{e(x)}</li>" for x in p["features"])
    steps = "".join(f"<li>{e(x)}</li>" for x in p["install"])
    extra = ""
    if extras:
        extra = '<ul class="extras">' + "".join(asset_row(repo, cur, a) for a in extras) + "</ul>"
    older = ""
    if len(rels) > 1:
        items = "".join(
            f'<li><strong>{e(r["version"])}</strong> <span class="meta">{date(r["date"])}</span>'
            f'<p>{e(r.get("notes", ""))}</p><ul>{"".join(asset_row(repo, r, a) for a in r["assets"])}</ul></li>'
            for r in rels[1:])
        older = f'<details class="older"><summary>Older versions</summary><ol>{items}</ol></details>'
    src = (f'<a href="{e(p["source"])}">{e(p["sourceNote"])}</a>' if p.get("source") else e(p.get("sourceNote", "")))
    return f'''
<section class="product" id="{pid}">
  <div class="intro">
    <img class="icon" src="{e(p["icon"])}" alt="" width="112" height="112">
    <div>
      <h2>{e(p["name"])} <span class="version">{e(cur["version"])}</span></h2>
      <p class="tagline">{e(p["tagline"])}</p>
      <p class="kind">{e(p["kind"])} &nbsp;/&nbsp; {e(p["requires"])}</p>
    </div>
  </div>
  <div class="body">
    <div class="copy">
      <p class="summary">{e(p["summary"])}</p>
      <div class="get">
        <a class="download" href="{e(url(repo, cur, main))}">Download {e(p["name"])} <span>{size(main["size"])}</span></a>
        <span class="count" data-tag="{e(cur["tag"])}" data-product="{pid}"></span>
      </div>
      {extra}
      <ul class="features">{features}</ul>
      <h3>Install</h3>
      <ol class="steps">{steps}</ol>
      <dl class="facts">
        <dt>Released</dt><dd>{date(cur["date"])}</dd>
        <dt>What's new</dt><dd>{e(cur.get("notes", ""))}</dd>
        <dt>SHA-256</dt><dd><code title="{e(main["sha256"])}">{e(main["sha256"][:16])}…</code>
          <button class="copy-hash" data-hash="{e(main["sha256"])}" type="button">Copy</button>
          <a href="https://github.com/{repo}/releases/download/{e(cur["tag"])}/SHA256SUMS">All checksums</a></dd>
        <dt>Source</dt><dd>{src}</dd>
        <dt>Stable link</dt><dd><a href="{pid}/latest/">downloads.sebastian.blue/{pid}/latest</a></dd>
      </dl>
      {older}
    </div>
    <figure class="shot"><img src="{e(p["shot"])}" alt="{e(p["name"])} on a Mac" loading="lazy"></figure>
  </div>
</section>'''


PAGE = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Downloads · Sebastian Blue</title>
<meta name="description" content="Free Mac audio tools by Sebastian Blue: {names}.">
<meta name="theme-color" content="#f5f1e7">
<link rel="icon" href="icons/bluebell.png">
<link rel="stylesheet" href="site.css">
</head>
<body>
<header class="top">
  <a class="mark" href="https://sebastian.blue">Sebastian Blue</a>
  <nav>{nav}</nav>
</header>
<main>
  <div class="hero">
    <h1>Downloads</h1>
    <p>Mac audio tools for routing, streaming and wrecking sound. Free, with source.</p>
  </div>
  {products}
  <section class="help" id="help">
    <h2>Opening these on a Mac</h2>
    <p>Everything here is built from source and ad hoc signed, without Apple notarization. The first time, macOS may say it can't check the app.</p>
    <ol>
      <li>Unzip the download and right-click <code>Install.command</code> → <strong>Open</strong> → <strong>Open</strong>.</li>
      <li>If macOS still refuses, open System Settings → Privacy &amp; Security and click <strong>Open Anyway</strong>.</li>
      <li>To check a download, run <code>shasum -a 256 file.zip</code> in Terminal and compare it with the SHA-256 shown here.</li>
    </ol>
    <p>Every version, with notes and checksums, is on the <a href="https://github.com/{repo}/releases">releases page</a>.</p>
  </section>
</main>
<footer><a href="https://sebastian.blue">sebastian.blue</a></footer>
<script>const REPO={repo_json};</script>
<script src="site.js" defer></script>
</body>
</html>
'''

REDIRECT = '''<!doctype html>
<meta charset="utf-8">
<title>{name} {version}</title>
<meta http-equiv="refresh" content="0; url={href}">
<link rel="canonical" href="{href}">
<p>Downloading {name} {version}… <a href="{href}">Click here</a> if nothing happens.</p>
'''


def build(data):
    repo = data["repo"]
    live = [p for p in data["products"] if p["releases"]]
    nav = "".join(f'<a href="#{e(p["id"])}">{e(p["name"])}</a>' for p in live) + '<a href="#help">Help</a>'
    page = PAGE.format(names=e(", ".join(p["name"] for p in live)), nav=nav,
                       products="".join(product_html(repo, p) for p in live),
                       repo=e(repo), repo_json=json.dumps(repo))
    with open(os.path.join(ROOT, "index.html"), "w") as f:
        f.write(page)
    for p in live:
        cur = p["releases"][0]
        d = os.path.join(ROOT, p["id"], "latest")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w") as f:
            f.write(REDIRECT.format(name=e(p["name"]), version=e(cur["version"]), href=e(url(repo, cur, cur["assets"][0]))))
    print(f"built index.html with {len(live)} products")


def release(data, args):
    p = next((x for x in data["products"] if x["id"] == args.product), None)
    if not p:
        sys.exit(f"unknown product {args.product}; add it to products.json first")
    tag = f"{p['id']}-v{args.version}"
    if any(r["tag"] == tag for r in p["releases"]):
        sys.exit(f"{tag} is already released")
    assets, paths = [], []
    for spec in args.files:
        path, _, label = spec.partition("=")
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        assets.append({"name": os.path.basename(path), "label": label or None,
                       "size": os.path.getsize(path), "sha256": h})
        paths.append(path)
    sums = os.path.join(tempfile.mkdtemp(), "SHA256SUMS")
    with open(sums, "w") as f:
        f.writelines(f"{a['sha256']}  {a['name']}\n" for a in assets)
    body = args.notes + "\n\n```\n" + open(sums).read() + "```\n"
    cmd = ["gh", "release", "create", tag, *paths, sums, "--repo", data["repo"],
           "--title", f"{p['name']} {args.version}", "--notes", body]
    print(" ".join(cmd[:4]), "…")
    if not args.dry_run:
        subprocess.run(cmd, check=True)
    p["releases"].insert(0, {"version": args.version, "tag": tag,
                             "date": args.date or datetime.date.today().isoformat(),
                             "notes": args.notes, "assets": assets})
    save(data)
    build(data)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    r = sub.add_parser("release")
    r.add_argument("product")
    r.add_argument("version")
    r.add_argument("files", nargs="+")
    r.add_argument("--notes", required=True)
    r.add_argument("--date")
    r.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    data = load()
    if args.cmd == "build":
        build(data)
    else:
        release(data, args)


if __name__ == "__main__":
    main()
