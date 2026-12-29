export function layout({ nodes, edges }) {
  let seed = 3366;
  const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const centers = { rule: [26, 6], skill: [-22, 4], catalog: [4, -16] };
  const points = nodes.map((n) => {
    const [x, y] = centers[n.category];
    return {
      x: x + 36 * rand() - 18,
      y: y + 30 * rand() - 15,
      z: 22 * rand() - 11,
      size: 0.73 + 0.235 * Math.sqrt(n.degree),
    };
  });
  const ids = new Map(nodes.map((n, i) => [n.id, points[i]]));
  const links = edges.map((e) => [ids.get(e.source), ids.get(e.target)]);
  for (let t = 0; t < 220; t++) {
    if (t < 200) {
      for (const [a, b] of links) {
        const x = a.x - b.x,
          y = a.y - b.y,
          z = a.z - b.z;
        const k = 0.002 * (1 - 12 / (Math.hypot(x, y, z) || 1));
        a.x -= x * k;
        a.y -= y * k;
        a.z -= z * k;
        b.x += x * k;
        b.y += y * k;
        b.z += z * k;
      }
      points.forEach((a, i) => {
        const [x, y] = centers[nodes[i].category];
        a.x += (x - a.x) * 0.009;
        a.y += (y - a.y) * 0.006;
      });
    }
    points.forEach((a, i) => {
      for (let j = 0; j < i; j++) {
        const b = points[j],
          x = a.x - b.x,
          y = a.y - b.y;
        const gap = 2.1 + 1.55 * (a.size + b.size);
        const d = Math.sqrt(x * x + y * y);
        if (d >= gap || !d) continue;
        const k = (0.35 * (gap - d)) / d;
        a.x += x * k;
        a.y += y * k;
        b.x -= x * k;
        b.y -= y * k;
      }
    });
  }
  return points;
}
