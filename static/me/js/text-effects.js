const reduced = matchMedia("(prefers-reduced-motion: reduce)");
export function decode(el) {
  const text = el.textContent,
    glyphs = "#%&*+=/<>[]01XZ",
    start = performance.now();
  cancelAnimationFrame(el.frame);
  if (reduced.matches) return;
  function tick(now) {
    const k = Math.min(1, (now - start) / 220);
    el.textContent = text.replace(/[0-9A-Za-z]/g, (ch, i) =>
      i < Math.floor(k * k * text.length) ? ch : glyphs[Math.floor(Math.random() * glyphs.length)],
    );
    if (k < 1) el.frame = requestAnimationFrame(tick);
  }
  el.frame = requestAnimationFrame(tick);
}
export function slice(el) {
  if (reduced.matches) return;
  el.animate(
    [
      { clipPath: "inset(0 0 70%)", translate: "2px" },
      { clipPath: "inset(38% 0 28%)", translate: "-2px" },
      { clipPath: "inset(0)", translate: "0px" },
    ],
    160,
  );
}
document.addEventListener("pointerover", (e) => {
  const el = e.target.closest("button, #labels .is-on");
  if (el && !el.contains(e.relatedTarget) && !reduced.matches)
    el.animate([{ opacity: 1 }, { opacity: 0.65 }, { opacity: 1 }], 80);
});
