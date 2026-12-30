export function layout({ nodes, edges }) {
  let seed = 3366;
  const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const max = Math.max(2, ...nodes.map((n) => n.degree));
  const KIND_BASE = { rule: 1.55, skill: 1.62, catalog: 1.5 };
  const SPREAD = 1.885;
  const points = nodes.map((n) => {
    const z = rand() * 2 - 1,
      a = rand() * 2 * Math.PI,
      r = 20 * Math.cbrt(rand()),
      xy = r * Math.sqrt(1 - z * z);
    const degScale = 1 + 1.4 * (Math.max(0, n.degree - 1) / (max - 1)) ** 0.62;
    return { x: xy * Math.cos(a), y: xy * Math.sin(a), z: r * z, size: KIND_BASE[n.category] * degScale };
  });
  const index = new Map(nodes.map((n, i) => [n.id, i]));
  const links = nodes.map(() => new Set());
  for (const { source, target } of edges) {
    const i = index.get(source),
      j = index.get(target);
    links[i].add(j);
    links[j].add(i);
  }
  const affinity = nodes.map((a, i) =>
    nodes.slice(0, i).map((b, j) => {
      if (links[i].has(j)) return 0.035;
      const tags = a.tags?.filter((t) => b.tags?.includes(t)).length || 0;
      const profiles = a.profiles.filter((p) => b.profiles.includes(p)).length;
      return (a.subcategory && a.subcategory === b.subcategory ? 0.00045 : 0) + tags * 0.00025 + profiles * 0.000022;
    }),
  );
  for (let t = 0; t < 188; t++) {
    const settle = t >= 180;
    for (const p of points) {
      const scale = t === 180 ? SPREAD : settle ? 1 : 0.993;
      p.x *= scale;
      p.y *= scale;
      p.z *= scale;
    }
    points.forEach((a, i) => {
      for (let j = 0; j < i; j++) {
        const b = points[j],
          x = a.x - b.x,
          y = a.y - b.y,
          z = a.z - b.z;
        const d2 = x * x + y * y + z * z,
          d = Math.sqrt(d2) || 0.001;
        const gap = (1.5 * (a.size + b.size) + 2) / (settle ? 1 : SPREAD);
        const k =
          Math.max(0, gap - d) / (2 * d) + (settle ? 0 : 0.38 / (d2 + 1) / d - affinity[i][j] * Math.max(0, 1 - 4 / d));
        a.x += x * k;
        a.y += y * k;
        a.z += z * k;
        b.x -= x * k;
        b.y -= y * k;
        b.z -= z * k;
      }
    });
  }
  const span = ["x", "y", "z"].map((axis) => {
    const values = points.map((p) => p[axis]);
    return Math.max(...values) - Math.min(...values);
  });
  const scale = 360 / Math.max(1, ...span);
  for (const point of points) {
    point.x *= scale;
    point.y *= scale;
    point.z *= scale;
  }
  return points;
}

export function overviewHubs(nodes) {
  return new Set(
    nodes
      .toSorted((a, b) => b.degree - a.degree)
      .slice(0, 8)
      .map((n) => n.id),
  );
}

export function planLines(edges, idx, hop) {
  const links = [];
  const seen = new Set();
  for (let depth = 1; depth <= 3; depth++) {
    for (const { source, target, type } of edges) {
      let a = idx.get(source),
        b = idx.get(target);
      if (hop[b] === depth - 1) [a, b] = [b, a];
      if (hop[a] !== depth - 1 || (hop[b] !== -1 && hop[b] !== depth) || (depth === 3 && hop[b] === 3)) continue;
      const key = a + ":" + b;
      if (seen.has(key)) continue;
      seen.add(key);
      hop[b] = depth;
      links.push({ a, b, depth, type });
    }
  }
  return links;
}
