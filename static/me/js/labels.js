import { Vector3 } from "three";

export function labelLayer(layer, tip, meshes, titles) {
  layer.replaceChildren();
  const tags = meshes.map((mesh) => {
    const el = document.createElement("span"),
      leader = document.createElement("i");
    el.textContent = titles.get(mesh.name).title;
    if (mesh === meshes[0]) el.className = "selected";
    layer.append(leader, el);
    return { mesh, el, leader, width: el.offsetWidth, height: el.offsetHeight };
  });
  return (camera, gems) => {
    if (!tags.length) return;
    const w = layer.clientWidth,
      h = layer.clientHeight;
    const blocked = [];
    const projected = new Map();
    for (const m of gems) {
      if (!m.userData.pickable) continue;
      const p = new Vector3().copy(m.position).project(camera);
      if (p.z > 1 || p.z < -1) continue;
      const x = ((p.x + 1) * w) / 2,
        y = ((1 - p.y) * h) / 2;
      const z = -new Vector3().copy(m.position).applyMatrix4(camera.matrixWorldInverse).z;
      const r = ((m.scale.x * h * camera.projectionMatrix.elements[5]) / (2 * z)) * (m === meshes[0] ? 1.7 : 1.15);
      projected.set(m, { x, y, r });
      blocked.push([x - r, y - r, x + r, y + r]);
    }
    if (!tip.hidden)
      blocked.push([
        tip.offsetLeft - tip.offsetWidth / 2,
        tip.offsetTop,
        tip.offsetLeft + tip.offsetWidth / 2,
        tip.offsetTop + tip.offsetHeight,
      ]);
    for (const { mesh, el, leader, width, height } of tags) {
      const center = projected.get(mesh);
      el.style.visibility = leader.style.visibility = "hidden";
      if (!center) continue;
      const { x, y, r } = center;
      if (x < 0 || x > w || y < 0 || y > h) continue;
      let best,
        score = Infinity;
      for (let top = 6; top + height < h - 5; top += 6) {
        for (let left = 6; left + width < w - 5; left += 8) {
          const dx = left + width / 2 - x,
            dy = top + height / 2 - y;
          const dist = dx * dx + dy * dy;
          if (
            dist >= score ||
            blocked.some(([a, b, c, d]) => left < c + 4 && left + width > a - 4 && top < d + 4 && top + height > b - 4)
          )
            continue;
          best = { left, top, dx, dy };
          score = dist;
        }
      }
      if (!best) continue;
      const { left, top, dx, dy } = best;
      blocked.push([left, top, left + width, top + height]);
      el.style.visibility = leader.style.visibility = "visible";
      el.style.transform = `translate(${left}px,${top}px)`;
      leader.style.width = Math.sqrt(score) - r + "px";
      leader.style.transform = `translate(${x}px,${y}px) rotate(${Math.atan2(dy, dx)}rad) translateX(${r}px)`;
    }
  };
}
