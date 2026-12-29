import { Vector3, Quaternion, Euler, MathUtils } from "three";
export function controller(canvas, cam, screen, gems, g, tip, select, reduced) {
  const target = new Vector3(),
    q = new Quaternion(),
    turn = new Quaternion(),
    pointers = new Map(),
    samples = [];
  let distance = 150,
    idle = 0,
    start = 0,
    stage,
    down,
    tap,
    hover = -1,
    clicked = -1;
  const events = new AbortController();
  const on = (type, fn) => canvas.addEventListener(type, fn, { signal: events.signal });
  window.addEventListener(
    "pagehide",
    (e) => {
      if (!e.persisted) events.abort();
    },
    { signal: events.signal },
  );
  function hit(e) {
    const r = canvas.getBoundingClientRect();
    let best = Infinity,
      index = -1;
    screen.forEach((s, i) => {
      if (!s.on || !gems[i].userData.pickable) return;
      const d = Math.hypot(e.clientX - r.left - s.x, e.clientY - r.top - s.y);
      if (d < Math.max(s.r, 9) && d < best) {
        index = i;
        best = d;
      }
    });
    return index;
  }
  const gap = () => {
    const [a, b] = pointers.values();
    return Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
  };
  const zoom = (k) => {
    distance = MathUtils.clamp(distance * k, 24, 1900);
    idle = performance.now() + 3000;
  };
  on("wheel", (e) => {
    e.preventDefault();
    zoom(Math.exp(e.deltaY * 0.001));
  });
  on("pointerdown", (e) => {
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
      hover = hit(e);
      tip.hidden = hover < 0;
      canvas.style.cursor = hover < 0 ? "grab" : "pointer";
      if (hover >= 0) {
        tip.textContent = g.nodes[hover].title;
        const half = tip.offsetWidth / 2 + 8;
        tip.style.left = MathUtils.clamp(e.offsetX, half, canvas.clientWidth - half) + "px";
        tip.style.top = (e.offsetY > tip.offsetHeight + 16 ? e.offsetY - tip.offsetHeight - 12 : e.offsetY + 12) + "px";
        idle = performance.now() + 2000;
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
    q.multiply(turn.setFromEuler(new Euler(-dy * 0.006, -dx * 0.006, 0, "YXZ")));
  });
  function release(e) {
    pointers.delete(e.pointerId);
    idle = performance.now() + 2500;
    if (tap && e.type === "pointerup") {
      const i = hit(e);
      if (stage) {
        clicked = i;
        if (i >= 0) target.lerp(gems[i].position, 0.35);
      } else select(gems[i]?.name);
    }
  }
  on("pointerup", release);
  on("pointercancel", release);
  on("pointerleave", () => {
    tip.hidden = true;
    hover = -1;
  });
  return {
    get automatic() {
      return !pointers.size && performance.now() > idle && !reduced.matches;
    },
    get highlight() {
      return hover < 0 ? clicked : hover;
    },
    fit(items, focus, story) {
      stage = story;
      clicked = hover = -1;
      start = performance.now();
      target.set(0, 0, 0);
      if (focus) target.copy(items[0].position);
      else if (items.length && !stage) {
        for (const m of items) target.add(m.position);
        target.divideScalar(items.length);
      }
      const ratio = canvas.clientWidth / canvas.clientHeight;
      const radius = Math.max(9, ...items.map((m) => m.position.distanceTo(target) + m.scale.x));
      const halfAngle = Math.tan(MathUtils.degToRad(ratio < 1 ? 22 : 16));
      const width = Math.min(1, ratio * (stage ? 0.58 : 1));
      const extent = stage ? 32 : focus ? 34 : radius * 1.06;
      distance = Math.hypot(extent, extent / (halfAngle * width));
      if (stage && ratio < 1) distance = 24 + 29 / (halfAngle * ratio);
      if (focus || stage) cam.T.copy(target);
      if (!cam.D || focus || stage) cam.D = distance;
      q.identity();
      idle = start + 750;
    },
    advance(now, dt, lock) {
      const k = reduced.matches ? 1 : 1 - Math.exp(-dt / 145);
      if (this.automatic)
        q.multiply(
          turn.setFromEuler(
            new Euler(
              0.000008 * Math.cos(now * 0.0005) * dt,
              dt * (stage?.id === "chain_expand" ? 0.00013 : 0.000035),
              0,
            ),
          ),
        );
      cam.roll = reduced.matches ? 0 : 0.085 * Math.sin(Math.PI * MathUtils.clamp((now - start) / 850, 0, 1));
      cam.Q.slerp(turn.setFromAxisAngle(new Vector3(0, 0, 1), cam.roll).premultiply(q), k);
      cam.T.lerp(target, k);
      cam.D += (distance * (lock ? 0.88 : 1) - cam.D) * k;
    },
  };
}
