#!/usr/bin/env python3
"""downloads.sebastian.blue: release manager and static site builder.

  tools/site.py build
      Regenerate index.html and the stable /<product>/latest/ links from products.json.

  tools/site.py release <product> <version> <file>[=Label] ... --notes "What changed" [--dry-run]
      Hash the files, create the GitHub release <product>-v<version> with the files and a
      SHA256SUMS, record it in products.json as the newest version, and rebuild the site.

  tools/site.py replace <product> <file> ...
      Re-upload rebuilt files into the product's current release, refresh sizes and checksums.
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
            f' <span class="meta">{size(a["size"])}</span></li>')


def bluebell_guide():
    rows = [
        ("Record", "Hit Rec beside an app to save a 24-bit WAV in Music → Bluebell.", 24, 327),
        ("Route", "Send Firefox to Bluebell A. In Logic, choose Bluebell A as your input and arm a stereo track.", 351, 266),
        ("Listen", "Sending music to another app? Tick Hear to keep listening on your own speakers.", 617, 264),
        ("Remember", "In Output FX, choose Ask every time to get a small prompt when your Mac switches to these speakers.", 881, 269),
        ("Shape", "Add a stereo Audio Unit in Output FX. Use the arrows to move it up or down the effects chain.", 1150, 290),
    ]
    buttons = ""
    for i, (label, tip, y, h) in enumerate(rows):
        buttons += f'<button type="button" aria-pressed="{str(i==1).lower()}" data-tip="{e(tip)}"><svg aria-hidden="true" viewBox="22 {y} 338 {h}"><image href="icons/bb-Creatures.png" width="1086" height="1448"/></svg>{label}</button>'
    return f'<div class="bb-guide" hidden><div role="group" aria-label="Bluebell tips">{buttons}</div><p aria-live="polite">{e(rows[1][1])}</p></div>'


def card_html(repo, p):
    cur = p["releases"][0]
    main = cur["assets"][0]
    pid = e(p["id"])
    icon = f'<img class="icon" src="{e(p["icon"])}" alt="" width="88" height="88">'
    if pid == "bluebell":
        icon = '<svg class="icon bb-cat" aria-hidden="true" viewBox="86 428 800 383"><image href="icons/bb-Brand.png" width="1536" height="1024"/></svg>'
    return f"""
  <article class="card">
    {icon}
    <h2>{e(p["name"])}</h2>
    <p class="tagline">{e(p["tagline"])}</p>
    <p class="kind">{e(p["kind"])}</p>
    <a class="download" href="{e(url(repo, cur, main))}" data-open-help>Download <span>{e(cur["version"])} · {size(main["size"])}</span></a>
    <p class="card-foot"><a class="more" href="#{pid}">Details</a><span class="count" data-product="{pid}"></span></p>
  </article>"""


def detail_html(repo, p):
    rels = p["releases"]
    cur = rels[0]
    main = cur["assets"][0]
    extras = cur["assets"] if p.get("showInstallerInDetails") else cur["assets"][1:]
    pid = e(p["id"])
    features = "".join(f"<li>{e(x)}</li>" for x in p["features"])
    others = "".join(asset_row(repo, cur, a) for a in extras)
    older = ""
    if len(rels) > 1:
        items = "".join(
            f'<li><strong>{e(r["version"])}</strong> <span class="meta">{date(r["date"])}</span>'
            f'<ul>{"".join(asset_row(repo, r, a) for a in r["assets"])}</ul></li>' for r in rels[1:])
        older = f'<details><summary>Older versions</summary><ol class="older">{items}</ol></details>'
    src = (f'<a href="{e(p["source"])}">GitHub</a>' if p.get("source") else "In the zip")
    return f"""
<section class="detail" id="{pid}">
  <div class="text">
    <h2><img src="{e("icons/bluebell-132.png" if pid=="bluebell" else p["icon"])}" alt="" width="44" height="44">{e(p["name"])} <small>is a <i>{e(p.get("word", ""))}</i></small></h2>
    <p class="summary">{e(p["summary"])}</p>
    <ul class="features">{features}</ul>
{'    <p>Got a code? <a href="https://wire.sebastian.blue/">Join a listening room</a> in your browser.</p>'+chr(10) if pid=="bluewire" else ""}    <p class="requires">{e(p["requires"])}</p>
    {f'<ul class="others">{others}</ul>' if others else ''}
    <dl class="facts">
      <div><dt>Version</dt><dd>{e(cur["version"])}</dd></div>
      <div><dt>Released</dt><dd>{date(cur["date"])}</dd></div>
      <div><dt>Source</dt><dd>{src}</dd></div>
      <div><dt>SHA-256</dt><dd><button class="copy-hash" data-hash="{e(main["sha256"])}" type="button">{e(main["sha256"][:12])}… Copy</button></dd></div>
    </dl>
    <p class="notes"><strong>New in {e(cur["version"])}:</strong> {e(cur.get("notes", ""))}
      <a href="https://github.com/{repo}/releases/tag/{e(cur["tag"])}">Release page</a></p>
{("    " + older) if older else ""}
  </div>
  <figure><img src="{e(p["shot"])}" alt="{e(p["name"])} running on a Mac" loading="lazy">{bluebell_guide() if pid=="bluebell" else ""}</figure>
</section>"""


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Downloads · Sebastian Blue</title>
<meta name="description" content="Free Mac audio tools by Sebastian Blue: {names}.">
<meta name="theme-color" content="#ffd000">
<link rel="icon" href="icons/bluebell-132.png">
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<link rel="stylesheet" href="https://use.typekit.net/gay0edb.css">
<link rel="stylesheet" href="site.css">
</head>
<body>
<header class="hero">
  <nav class="top wrap"><a href="#open">How to open</a><a href="https://github.com/{repo}/releases">All releases</a></nav>
  <a class="sb" href="https://sebastian.blue" aria-label="sebastian.blue">SB</a>
  <h1>Sebastian Blue<br>Downloads</h1>
  <p class="sub">Free Mac audio tools &bull; Routing &bull; Streaming &bull; Wrecking</p>
  <span class="scrawl l" aria-hidden="true">plug-ins<em>(free!)</em></span>
  <span class="scrawl r" aria-hidden="true">apps too<em>(new!)</em></span>
</header>

<section class="band navy">
  <div class="wrap">
    <p class="squig">~~ take one ~~</p>
    <div class="cards">{cards}
    </div>
  </div>
</section>

<section class="band rust open" id="open">
  <div class="wrap">
    <p class="eyebrow">Read this before you open it</p>
    <h2>macOS will block it the first time. Here's how to open it.</h2>
    <p class="why">These are free tools without Apple's paid notarization, so your Mac asks you to approve them once. It takes 20 seconds.</p>
    <ol class="big-steps">
      <li><strong>Open the installer.</strong> When macOS says it can't verify it, click <kbd>Done</kbd>.<span>Not "Move to Trash."</span></li>
      <li><strong>Open System Settings → Privacy &amp; Security.</strong><a class="settings-button" href="x-apple.systempreferences:com.apple.settings.PrivacySecurity.extension">Open Privacy &amp; Security</a></li>
      <li><strong>Scroll down and click <kbd>Open Anyway</kbd>.</strong> Then enter your Mac password.<span>The installer starts. You only do this once.</span></li>
    </ol>
    <div class="mock" aria-hidden="true">
      <div class="mock-title">Privacy &amp; Security</div>
      <div class="mock-label">Security</div>
      <div class="mock-row"><span>"Bluebell-1.3.2.pkg" was blocked to protect your Mac.</span><b>Open Anyway</b></div>
    </div>
    <p class="older-mac">On macOS 14 or earlier you can instead right-click the installer and choose <strong>Open</strong>.</p>
  </div>
</section>

<section class="band pale">
  <div class="wrap">{details}
  </div>
</section>

<footer class="band ink">
  <div class="wrap">
    <h2>Checking a download</h2>
    <p>Run <code>shasum -a 256</code> on the file in Terminal and compare it with the SHA-256 above. Every version, with notes and checksums, is on the <a href="https://github.com/{repo}/releases">releases page</a>.</p>
    <p class="home"><a href="https://sebastian.blue">&larr; sebastian.blue</a></p>
  </div>
</footer>
<script>const REPO={repo_json};</script>
<script src="site.js" defer></script>
</body>
</html>
"""

REDIRECT = """<!doctype html>
<meta charset="utf-8">
<title>{name} {version}</title>
<meta http-equiv="refresh" content="0; url={href}">
<link rel="canonical" href="{href}">
<p>Downloading {name} {version}… <a href="{href}">Click here</a> if nothing happens.
Blocked by macOS? <a href="/#open">Here's how to open it.</a></p>
"""


def build(data):
    repo = data["repo"]
    live = [p for p in data["products"] if p["releases"]]
    page = PAGE.format(names=e(", ".join(p["name"] for p in live)),
                       cards="".join(card_html(repo, p) for p in live),
                       details="".join(detail_html(repo, p) for p in live),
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


def replace(data, args):
    """Swap files in a product's current release (same version, rebuilt package)."""
    p = next(x for x in data["products"] if x["id"] == args.product)
    cur = p["releases"][0]
    for path in args.files:
        name = os.path.basename(path)
        a = next((x for x in cur["assets"] if x["name"] == name), None)
        if not a:
            sys.exit(f"{name} is not in {cur['tag']}")
        a["size"] = os.path.getsize(path)
        a["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if not args.dry_run:
            subprocess.run(["gh", "release", "upload", cur["tag"], path, "--clobber", "--repo", data["repo"]], check=True)
    sums = os.path.join(tempfile.mkdtemp(), "SHA256SUMS")
    with open(sums, "w") as f:
        f.writelines(f"{a['sha256']}  {a['name']}\n" for a in cur["assets"])
    if not args.dry_run:
        subprocess.run(["gh", "release", "upload", cur["tag"], sums, "--clobber", "--repo", data["repo"]], check=True)
        body = cur.get("notes", "") + "\n\n```\n" + open(sums).read() + "```\n"
        subprocess.run(["gh", "release", "edit", cur["tag"], "--notes", body, "--repo", data["repo"]], check=True)
    save(data)
    build(data)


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
    rp = sub.add_parser("replace")
    rp.add_argument("product")
    rp.add_argument("files", nargs="+")
    rp.add_argument("--dry-run", action="store_true")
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
    elif args.cmd == "replace":
        replace(data, args)
    else:
        release(data, args)


if __name__ == "__main__":
    main()
