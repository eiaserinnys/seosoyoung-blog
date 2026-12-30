export function setupPanel(panel, handle) {
  const key = "skill-map-width";
  const stored = localStorage.getItem(key);
  if (stored) panel.style.width = stored;
  const update = () => {
    document.body.style.setProperty("--drawer-width", panel.offsetWidth + "px");
    handle.setAttribute("aria-valuenow", Math.round((panel.offsetWidth / innerWidth) * 100));
  };
  new ResizeObserver(update).observe(panel);
  function resize(width) {
    panel.style.width = width ? Math.max(300, Math.min(width, innerWidth * 0.6)) + "px" : "";
    if (width) localStorage.setItem(key, panel.style.width);
    else localStorage.removeItem(key);
  }
  let start;
  handle.onpointerdown = (e) => {
    start = panel.offsetWidth + e.clientX;
    handle.setPointerCapture(e.pointerId);
  };
  handle.onpointermove = (e) => {
    if (handle.hasPointerCapture(e.pointerId)) resize(start - e.clientX);
  };
  handle.ondblclick = () => resize();
  handle.onkeydown = (e) => {
    if (!["ArrowLeft", "ArrowRight"].includes(e.key)) return;
    e.preventDefault();
    resize(panel.offsetWidth + (e.key === "ArrowLeft" ? 16 : -16));
  };
}
