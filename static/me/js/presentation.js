export function step(s, i) {
  const current = s.steps[i];
  return { ...current, saved: ((1 - current.loadedChars / current.totalPublicChars) * 100).toFixed(1) };
}
