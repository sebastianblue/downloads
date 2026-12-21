// Live download counts from GitHub releases, and copy-to-clipboard for checksums.
(async () => {
  const spots = [...document.querySelectorAll(".count[data-product]")];
  if (!spots.length) return;
  try {
    const res = await fetch(`https://api.github.com/repos/${REPO}/releases?per_page=100`, {headers: {Accept: "application/vnd.github+json"}});
    if (!res.ok) return;
    const totals = {};
    for (const rel of await res.json()) {
      const product = rel.tag_name.replace(/-v[\d.]+$/, "");
      for (const a of rel.assets) if (a.name !== "SHA256SUMS") totals[product] = (totals[product] || 0) + a.download_count;
    }
    for (const el of spots) {
      const n = totals[el.dataset.product];
      if (n) el.textContent = `${n.toLocaleString()} download${n === 1 ? "" : "s"}`;
    }
  } catch (_) { /* counts are a nice-to-have */ }
})();

document.addEventListener("click", async (ev) => {
  const b = ev.target.closest(".copy-hash");
  if (!b) return;
  try { await navigator.clipboard.writeText(b.dataset.hash); b.textContent = "Copied"; }
  catch (_) { b.textContent = "Select it"; }
  setTimeout(() => (b.textContent = "Copy"), 1500);
});
