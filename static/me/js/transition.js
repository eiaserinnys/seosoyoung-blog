export const easeOut = (t) => 1 - (1 - t) ** 3;
export function startMorph(start, ms, pos, size, coc, overview, to) {
  const tracks = [
    [pos, to.pos],
    [size, to.size],
    [coc, to.coc],
  ].map(([live, end]) => ({ live, end, from: live.slice() }));
  const initial = overview.mix;
  return (now) => {
    const k = ms ? Math.min(1, Math.max(0, (now - start) / ms)) : 1;
    const e = easeOut(k);
    for (const { live, end, from } of tracks)
      for (let i = 0; i < live.length; i++) live[i] = from[i] + (end[i] - from[i]) * e;
    overview.mix = initial + (to.mix - initial) * e;
    return k < 1;
  };
}
