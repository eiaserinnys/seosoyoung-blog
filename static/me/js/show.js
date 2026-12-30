import { isIdentityNode } from "./data.js";
import { cue, scanStart, lockStart } from "./presentation.js";
import { Vector3, Quaternion, MathUtils } from "three";
const up = new Vector3(0, 1, 0),
  spin = new Quaternion();
export function show(stage, g, idx, points, audio, selected, bindSearch) {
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
    schedule.set(target, lockStart);
    candidates.forEach((id, j) => schedule.set(id, scanStart(j)));
  }
  const hero = search ? finder : stage.fresh[0];
  const slots = search ? [finder, target, ...candidates] : [hero, ...stage.fresh.filter((id) => id !== hero)];
  const centers = new Map(
    slots.map((id, i) => {
      const angle = (2 * Math.PI * (i - 1)) / (slots.length - 1 || 1);
      return [
        id,
        new Vector3(i ? 18 * Math.cos(angle) : 0, i ? 16 * Math.sin(angle) : 0, i ? 10 + 4 * Math.sin(angle) : 20),
      ];
    }),
  );
  const loaded = stage.activeNodeIds.filter((id) => !centers.has(id));
  loaded.forEach((id, i) => {
    const angle = i * 2.399963;
    const radius = 26 + (i % 3) * 6;
    centers.set(id, new Vector3(radius * Math.cos(angle), radius * Math.sin(angle), -12 - (i % 5) * 6));
  });
  if (selected) {
    if (boot && selected !== hero && centers.has(selected)) centers.set(hero, centers.get(selected));
    centers.set(selected, new Vector3(0, 0, 22));
  }
  const hotMix = new Float32Array(g.nodes.length);
  const extraAngle = new Float32Array(g.nodes.length);
  let sounding, previous = stage.start;
  const fade = (x) => MathUtils.smoothstep(x, 0, 1);
  const start = stage.start;
  return {
    get highlight() {
      return selected ?? sounding;
    },
    links,
    candidates,
    frame(now, meshes, lines, livePos, liveQ, size, reduced, highlight, dpr = 1) {
      const dt = Math.max(0, (now - previous) / 1000);
      previous = now;
      const t = reduced ? 4 : Math.max(0, (now - start) / 1000);
      const lock = search ? fade((t - lockStart) / 0.72) : 0;
      const main = cue(stage, t);
      if (main !== sounding) {
        sounding = main;
        if (search && main === target) stage.onLock();
        if (search) bindSearch([...new Set([selected, finder, main].filter(Boolean))]);
        if (candidates.includes(main)) audio.scan(idx.get(main));
        else audio.select(idx.get(main));
      }
      for (const m of meshes) {
        const i = m.userData.i,
          id = g.nodes[i].id;
        const age = t - (schedule.get(id) ?? -5);
        const preview = id !== selected && candidates.includes(id);
        const hot = id === (selected ?? main) || i === highlight;
        const rule = g.nodes[i].category === "rule";
        const mix = hotMix[i] = reduced ? Number(hot) : MathUtils.damp(hotMix[i], Number(hot), 10, dt);
        const level = id === selected ? 1 : fade(age / 0.34) * (preview ? 1 - lock : 1);
        const flash = reduced ? 0 : 0.12 * Math.exp(-((age - 0.24) ** 2) / 0.065);
        const v = centers.get(id);
        const shift = id !== selected && (id === finder || id === target) ? 14 * lock : 0;
        livePos[3 * i] = v.x - shift;
        livePos[3 * i + 1] = v.y;
        livePos[3 * i + 2] = v.z + (id !== selected && id === target ? 12 * lock : 0);
        if (!reduced) {
          extraAngle[i] += dt * mix * 0.18 * Math.PI * 2;
          liveQ[i].multiply(spin.setFromAxisAngle(up, Math.PI * 2 * fade(age / 0.86) + extraAngle[i]));
        }
        const base = preview ? 1.07 : slots.includes(id) ? 1.4 : 0.78;
        const scale = MathUtils.lerp(base, preview ? 1.55 : rule ? 1.78 : 2.05, mix);
        size[i] = points[i].size * scale * (0.22 + 0.78 * level) * (1 + flash);
        const u = m.material.uniforms;
        m.userData.flash = flash;
        if (isIdentityNode(g.nodes[i])) { size[i] *= 1.05; continue; }
        const gain = MathUtils.lerp(preview ? 0.95 : 1.65, 2.18, mix);
        u.uCoreGain.value = level * gain * (rule ? 0.55 : 1);
        u.uCoreR.value = rule ? 0.24 : 0.32 + 0.1 * mix;
      }
      for (const line of lines) {
        const id = g.nodes[line.b].id;
        const pulse = search && g.nodes[line.a].id === finder;
        const age = t - (schedule.get(id) ?? -5);
        line.delay = Math.max(0, (schedule.get(id) ?? 0) - .12);
        line.alpha = pulse
          ? id === target
            ? 0.08 + 0.72 * lock
            : (id === main ? 0.8 : 0.35 * fade(age / 0.3)) * (1 - lock)
          : 0.32 * fade((age + 0.24) / 0.5);
        line.width = (pulse && id === target ? 1.2 + 1.8 * lock : 1.2) * dpr;
      }
      return lock;
    },
  };
}
