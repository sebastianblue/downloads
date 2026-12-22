// After a download starts, bring the "how to open it" steps into view.
document.addEventListener("click", (ev) => {
  const dl = ev.target.closest("[data-open-help]");
  if (dl) setTimeout(() => document.getElementById("open").scrollIntoView({block: "start"}), 400);
  const b = ev.target.closest(".copy-hash");
  if (b) {
    const label = b.textContent;
    navigator.clipboard.writeText(b.dataset.hash).then(() => (b.textContent = "Copied"), () => (b.textContent = b.dataset.hash));
    setTimeout(() => (b.textContent = label), 1500);
  }
});

// Live download counts from GitHub releases.
(async () => {
  const spots = [...document.querySelectorAll(".count[data-product]")];
  if (!spots.length) return;
  try {
    const res = await fetch(`https://api.github.com/repos/${REPO}/releases?per_page=100`);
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
  } catch (_) { /* counts are optional */ }
})();

for (const guide of document.querySelectorAll(".bb-guide")) {
  const buttons = [...guide.querySelectorAll("button")];
  function pose(button, x) {
    const svg = button.querySelector("svg");
    const frame = svg.getAttribute("viewBox").split(" ");
    frame[0] = x;
    svg.setAttribute("viewBox", frame.join(" "));
  }
  for (const button of buttons) {
    const reset = () => pose(button, button.getAttribute("aria-pressed") === "true" ? 722 : 22);
    reset();
    button.addEventListener("pointerenter", () => pose(button, 368));
    button.addEventListener("pointerleave", reset);
    button.addEventListener("click", () => {
      for (const b of buttons) {
        b.setAttribute("aria-pressed", String(b === button));
        pose(b, b === button ? 722 : 22);
      }
      guide.querySelector("p").textContent = button.dataset.tip;
    });
  }
  guide.hidden = false;
}
