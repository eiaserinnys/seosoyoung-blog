import { Color, Vector3 } from "three";
import { OBSIDIAN as L } from "./looks.js";
export function connections(edges, links, idx, Q, dpr, nodes, plan, hashUnit) {
  const back = new Vector3(0, 0, 1).applyQuaternion(Q);
  const out = [],
    fiber = new Color(L.fiber),
    rel = new Color(L.rel);
  function add(a, b, color, alpha, width, kind, bend, curve = "arc", dash = false) {
    out.push({
      a,
      b,
      color,
      alpha,
      width: width * dpr,
      kind,
      bend,
      curve,
      dash,
      back,
      dir: kind === 1 && nodes[a].category === "rule" ? -1 : 1,
      phase: hashUnit(a * 7 + b * 13, 81),
      sgn: hashUnit(a * 3 + b, 82) < 0.5 ? -1 : 1,
      lift: hashUnit(a + b * 5, 83) - 0.5,
    });
  }
  const hubs = new Set(plan.fg.map((n) => n.i));
  const paired = new Set();
  for (const { source, target, type } of edges) {
    const a = idx.get(source),
      b = idx.get(target);
    const relation = type === "reference" || type === "catalog_use";
    if (plan.overview) {
      if (plan.filtered && !(plan.active.has(source) && plan.active.has(target))) continue;
      if (plan.filtered || !hubs.has(a) || !hubs.has(b)) add(a, b, relation ? rel : fiber, L.farA * 0.55, 0.8, 0, 0);
    } else if (plan.hop[a] === 1 && plan.hop[b] === 1) {
      const key = Math.min(a, b) + ":" + Math.max(a, b);
      if (paired.has(key)) continue;
      paired.add(key);
      const cross = nodes[a].category !== nodes[b].category;
      add(a, b, cross ? rel : fiber, L.relA * 0.55, 1.1, cross ? 3 : 2, 0.16, "away", cross);
    }
  }
  for (const { a, b, depth, type } of links) {
    const cross = nodes[a].category !== nodes[b].category;
    const kind = cross ? 3 : type === "reference" || type === "catalog_use" ? 2 : 1;
    if (depth === 3) add(a, b, fiber, L.farA * 0.6, 0.8, 0, 0);
    else if (depth === 2) add(a, b, kind === 1 ? fiber : rel, Math.min(0.62, L.farA * 2.6), 1.15, kind, 0.1);
    else if (kind === 1) add(a, b, fiber, L.fiberA, 1.5, 1, 0.12);
    else add(a, b, rel, L.relA, 1.8, kind, 0.12, "arc", cross);
  }
  return out;
}
