import { marks, kindOf } from "./data.js";
import { categories, palette } from "./ui.js";
import { MathUtils } from "three";
export function controls(
  canvas,
  screen,
  gems,
  g,
  tip,
  select,
  pointers,
  vel,
  orbit,
  noteInput,
  zoom,
  setHover,
  storyClick,
  getPlan,
) {
  let tap, down;
  const samples = [];
  const events = new AbortController();
  const on = (type, fn) => canvas.addEventListener(type, fn, { signal: events.signal });
  for (const type of ["pointerdown", "pointermove", "pointerup", "wheel", "keydown"])
    window.addEventListener(type, noteInput, { capture: true, passive: true, signal: events.signal });
  window.addEventListener(
    "pagehide",
    (e) => {
      if (!e.persisted) events.abort();
    },
    { signal: events.signal },
  );
  function hit(e) {
    const r = canvas.getBoundingClientRect();
    const wide = getPlan().overview;
    let best = Infinity,
      index = -1,
      near = -1,
      nearest = wide ? 18 : 12;
    screen.forEach((s, i) => {
      if (!s.on || !gems[i].userData.pickable) return;
      const d = Math.hypot(e.clientX - r.left - s.x, e.clientY - r.top - s.y);
      const reach = gems[i].userData.front ? Math.max(s.r + 4, wide ? 18 : 0) : Math.min(s.r, 22) + 2;
      if (d < nearest) {
        nearest = d;
        near = i;
      }
      if (d <= reach && s.z < best) {
        index = i;
        best = s.z;
      }
    });
    return index < 0 ? near : index;
  }
  const gap = () => {
    const [a, b] = pointers.values();
    return Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
  };
  const area = canvas.parentElement;
  function onMap(type, fn) {
    area.addEventListener(type, e => {
      const card = e.target.closest("#labels .overview");
      if (e.target === canvas || card) fn(e, card);
    }, { signal: events.signal });
  }
  let pressed;
  onMap("wheel", (e) => {
    e.preventDefault();
    zoom(Math.exp(e.deltaY * 0.001));
  });
  onMap("pointerdown", (e, card) => {
    pressed = card?.dataset.nodeId;
    vel.set(0, 0);
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, e);
    tap = pointers.size === 1;
    down = e;
    samples.length = 0;
    tip.hidden = true;
  });
  on("pointermove", (e) => {
    const old = pointers.get(e.pointerId);
    if (!old) {
      const hover = hit(e);
      setHover(hover);
      tip.hidden = hover < 0;
      canvas.style.cursor = hover < 0 ? "grab" : "pointer";
      if (hover >= 0) {
        const n = g.nodes[hover],
          p = getPlan(),
          h = p.hop[hover];
        const kind = kindOf(n);
        tip.dataset.mark = marks[kind];
        tip.style.setProperty("--gem", palette[kind]);
        const badge = categories[kind];
        tip.textContent = badge + "  " + n.title + (p.sel == null ? "" : h < 0 ? "  4홉+" : "  " + h + "홉");
        const half = tip.offsetWidth / 2 + 8;
        tip.style.left = MathUtils.clamp(e.offsetX, half, canvas.clientWidth - half) + "px";
        tip.style.top = (e.offsetY > tip.offsetHeight + 16 ? e.offsetY - tip.offsetHeight - 12 : e.offsetY + 12) + "px";
      }
      return;
    }
    const dx = e.clientX - old.clientX,
      dy = e.clientY - old.clientY,
      d = Math.hypot(dx, dy);
    const pinch = pointers.size === 2 ? gap() : 0;
    pointers.set(e.pointerId, e);
    if (Math.hypot(e.clientX - down.clientX, e.clientY - down.clientY) > 5) tap = false;
    if (
      d > 140 ||
      (samples.length >= 5 && d > Math.max(32, samples.toSorted((a, b) => a - b)[Math.floor(samples.length / 2)] * 7))
    )
      return;
    samples.push(d);
    if (samples.length > 9) samples.shift();
    if (pinch) {
      if (gap()) zoom(pinch / gap());
      return;
    }
    if (!tap) {
      orbit(dx, dy);
      vel.set(dx, dy);
    }
  });
  function release(e) {
    if (!pointers.delete(e.pointerId) || pointers.size) return;
    if (tap && e.type === "pointerup") {
      vel.set(0, 0);
      if (pressed) return select(pressed);
      const i = hit(e);
      if (!storyClick(i) && i !== getPlan().sel) select(gems[i]?.name);
    } else if (performance.now() - down.timeStamp > 600) vel.multiplyScalar(0.5);
  }
  on("pointerup", release);
  on("pointercancel", release);
  on("pointerleave", () => {
    tip.hidden = true;
    setHover(-1);
  });
  on("keydown", (e) => {
    const step = { ArrowLeft: [-24, 0], ArrowRight: [24, 0], ArrowUp: [0, -24], ArrowDown: [0, 24] }[e.key];
    if (step) {
      e.preventDefault();
      orbit(...step);
    }
    if (["+", "=", "-"].includes(e.key)) zoom(e.key === "-" ? 1.1 : 0.9);
  });
}
