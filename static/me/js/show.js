import { Vector3, Quaternion, MathUtils } from "three";
const up = new Vector3(0, 1, 0),
  spin = new Quaternion();
export function show(stage, g, idx, points) {
  const search = stage.id === "search";
  const boot = stage.id === "boot";
  const [finder, target] = stage.search;
  const candidates = search ? stage.candidates : [];
  const links = [...stage.activeEdges];
  if (!boot) links.push({ source: finder, target });
  if (search) for (const id of candidates) links.push({ source: finder, target: id });
  else if (!boot)
    for (const id of stage.fresh)
      if (!links.some((e) => e.source === target && e.target === id)) links.push({ source: target, target: id });
  const ordered = boot
    ? stage.activeNodeIds.toSorted((a, b) => points[idx.get(a)].radius - points[idx.get(b)].radius)
    : stage.fresh;
  const schedule = new Map(ordered.map((id, j) => [id, boot ? (j * 1.5) / ordered.length : j * 0.34]));
  if (search) {
    schedule.set(finder, 0);
    schedule.set(target, 2.1);
    candidates.forEach((id, j) => schedule.set(id, 0.9 + 0.14 * j));
  }
  const hero = search ? finder : boot ? stage.fresh[0] : target;
  const slots = search ? [finder, target, ...candidates] : [hero, ...stage.fresh.filter((id) => id !== hero)];
  const centers = new Map(
    slots.map((id, i) => {
      const angle = (2 * Math.PI * (i - 1)) / (slots.length - 1 || 1);
      return [
        id,
        new Vector3(i ? 15 * Math.cos(angle) : 0, i ? 13 * Math.sin(angle) : 0, i ? 14 + 4 * Math.sin(angle) : 20),
      ];
    }),
  );
  const fade = (x) => MathUtils.smoothstep(x, 0, 1);
  const start = stage.start;
  return {
    links,
    candidates,
    frame(now, meshes, lines, livePos, liveQ, size, reduced, highlight) {
      const t = Math.max(0, (now - start) / 1000);
      const lock = search ? fade((t - 2.1) / 0.85) : 0;
      const main = lock > 0 ? target : hero;
      for (const m of meshes) {
        const i = m.userData.i,
          id = g.nodes[i].id;
        const age = t - (schedule.get(id) ?? -5);
        const preview = candidates.includes(id);
        const level = fade(age / 0.38) * (preview ? 1 - lock : 1);
        const hot = id === main || i === highlight;
        const flash = reduced ? 0 : Math.exp(-((age - 0.24) ** 2) / 0.065);
        const v = centers.get(id);
        if (v) {
          const a = preview ? 1 - lock : 1;
          for (let k = 0; k < 3; k++)
            livePos[3 * i + k] = MathUtils.lerp(
              livePos[3 * i + k],
              v.getComponent(k) + (id === target && k === 0 ? -10 * lock : 0),
              a,
            );
        } else livePos[3 * i + 2] -= 10;
        if (!reduced)
          liveQ[i].multiply(spin.setFromAxisAngle(up, Math.PI * 2 * (fade(age / 0.86) + (hot ? 0.18 * t : 0))));
        size[i] = points[i].size * (hot ? 2.05 : preview ? 1.18 : 1) * (0.25 + 0.75 * level) * (1 + 0.35 * flash);
        const u = m.material.uniforms;
        u.uCoreGain.value = level * (hot ? 5.8 : preview ? 1.6 : 2.4);
        u.uCoreR.value = hot ? 0.48 : 0.32;
        u.uLift.value = 0.08 * level;
        m.userData.flash = flash + Number(hot) * 0.3;
      }
      for (const line of lines) {
        const id = g.nodes[line.b].id;
        const pulse = search && g.nodes[line.a].id === finder;
        const age = t - (schedule.get(id) ?? -5);
        line.alpha = pulse
          ? id === target
            ? 0.22 + 0.77 * lock
            : (0.2 + 0.45 * fade(age / 0.3)) * (1 - lock)
          : 0.7 * fade((age + 0.24) / 0.5);
        line.width = pulse && id === target ? 1.2 + 1.8 * lock : 1.2;
      }
      return lock;
    },
  };
}
