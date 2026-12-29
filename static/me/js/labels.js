import { Vector3 } from "three";

const intersectsBox = (x, y, u, v, [a, b, c, d]) => {
  let lo = 0,
    hi = 1;
  for (const [p, q, s, e] of [
    [x, u - x, a, c],
    [y, v - y, b, d],
  ]) {
    if (!q) {
      if (p < s || p > e) return false;
      continue;
    }
    const i = (s - p) / q,
      j = (e - p) / q;
    lo = Math.max(lo, Math.min(i, j));
    hi = Math.min(hi, Math.max(i, j));
  }
  return lo <= hi;
};
export function labelLayer(layer, tip, meshes, titles, focused) {
  layer.replaceChildren();
  const tags = meshes.map((mesh) => {
    const el = document.createElement("span"),
      leader = document.createElement("i");
    el.textContent = titles.get(mesh.name).title;
    if (focused && mesh === meshes[0]) el.className = "selected";
    layer.append(leader, el);
    return { mesh, el, leader, width: el.offsetWidth, height: el.offsetHeight };
  });
  const obstacles = document.querySelectorAll("#stage, #story-nav, header");
  return (camera, gems, highlight) => {
    if (!tags.length) return;
    const w = layer.clientWidth,
      h = layer.clientHeight;
    const blocked = [],
      placed = [],
      lines = [];
    const frame = layer.getBoundingClientRect();
    for (const el of obstacles) {
      const rect = el.getBoundingClientRect();
      if (rect.width && rect.bottom > frame.top)
        blocked.push([rect.left - frame.left, rect.top - frame.top, rect.right - frame.left, rect.bottom - frame.top]);
    }
    const projected = new Map();
    for (const m of gems) {
      if (!m.userData.pickable) continue;
      const p = new Vector3().copy(m.position).project(camera);
      if (p.z > 1 || p.z < -1) continue;
      const x = ((p.x + 1) * w) / 2,
        y = ((1 - p.y) * h) / 2;
      const z = -new Vector3().copy(m.position).applyMatrix4(camera.matrixWorldInverse).z;
      const r =
        ((m.scale.x * h * camera.projectionMatrix.elements[5]) / (2 * z)) * (focused && m === meshes[0] ? 1.7 : 1.15);
      projected.set(m, { x, y, r });
      if (meshes.includes(m)) blocked.push([x - r, y - r, x + r, y + r]);
    }
    if (!tip.hidden)
      blocked.push([
        tip.offsetLeft - tip.offsetWidth / 2,
        tip.offsetTop,
        tip.offsetLeft + tip.offsetWidth / 2,
        tip.offsetTop + tip.offsetHeight,
      ]);
    for (const tag of tags) {
      const { mesh, el, leader, width, height } = tag;
      el.classList.toggle("lit", mesh.name === highlight);
      const center = projected.get(mesh);
      el.style.visibility = leader.style.visibility = "hidden";
      if (!center) continue;
      const { x, y, r } = center;
      const hero = focused && mesh !== meshes[0] && projected.get(meshes[0]);
      const core = hero && hero.r / 1.7;
      const walls =
        hero && Math.hypot(x - hero.x, y - hero.y) > core
          ? [...placed, [hero.x - core * 0.75, hero.y - core * 0.75, hero.x + core * 0.75, hero.y + core * 0.75]]
          : placed;

      if (x < 0 || x > w || y < 0 || y > h) continue;
      let best,
        score = Infinity;
      for (let top = 6; top + height < h - 5; top += 6) {
        for (let left = 6; left + width < w - 5; left += 8) {
          const dx = left + width / 2 - x,
            dy = top + height / 2 - y;
          const distance = Math.hypot(dx, dy);
          const previous = tag.left === left && tag.top === top;
          const dist = distance - (previous ? 32 : 0);
          const padding = previous ? 2 : 7;
          if (
            dist >= score ||
            blocked.some(
              ([a, b, c, d]) =>
                left < c + padding && left + width > a - padding && top < d + padding && top + height > b - padding,
            )
          )
            continue;
          const box = [left, top, left + width, top + height];
          if (
            walls.some((b) => intersectsBox(x, y, left + width / 2, top + height / 2, b)) ||
            lines.some((l) => intersectsBox(...l, box))
          )
            continue;
          best = { left, top, dx, dy };
          score = dist;
        }
      }
      if (!best) continue;
      const { left, top, dx, dy } = best;
      tag.left = left;
      tag.top = top;
      const rect = [left, top, left + width, top + height];
      blocked.push(rect);
      placed.push(rect);
      lines.push([x, y, left + width / 2, top + height / 2]);
      el.style.visibility = leader.style.visibility = "visible";
      el.style.transform = `translate(${left}px,${top}px)`;
      leader.style.width = Math.hypot(dx, dy) - r + "px";
      leader.style.transform = `translate(${x}px,${y}px) rotate(${Math.atan2(dy, dx)}rad) translateX(${r}px)`;
    }
  };
}
