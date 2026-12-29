export function layout({ nodes, edges }) {
  let seed = 3366;
  const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const points = nodes.map((n) => {
    const angle = (["rule", "skill", "catalog"].indexOf(n.category) * Math.PI * 2) / 3;
    return {
      x: 9 * Math.cos(angle) + 20 * rand() - 10,
      y: 9 * Math.sin(angle) + 20 * rand() - 10,
      z: 18 * rand() - 9,
      size: 0.48 + 0.23 * Math.sqrt(n.degree),
    };
  });
  const ids = new Map(nodes.map((n, i) => [n.id, points[i]]));
  function move(a, b, spring) {
    const x = a.x - b.x,
      y = a.y - b.y,
      z = a.z - b.z,
      d = Math.hypot(x, y, z) || 0.001;
    const force = spring ? (6 - d) * 0.012 : Math.max(0, 3 + a.size + b.size - d) * 0.24;
    const k = force / d;
    a.x += x * k;
    a.y += y * k;
    a.z += z * k;
    b.x -= x * k;
    b.y -= y * k;
    b.z -= z * k;
  }
  for (let t = 0; t < 70; t++) {
    if (t < 60) for (const e of edges) move(ids.get(e.source), ids.get(e.target), true);
    points.forEach((a, i) => {
      for (let j = 0; j < i; j++) move(a, points[j], false);
    });
  }
  return points;
}
