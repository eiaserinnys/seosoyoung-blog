export function navigate({stage, selected}, id) {
  return {stage: id || selected ? stage : null, selected: id ?? null};
}

export function step(s, i) {
  const { id, headline, caption, activeNodeIds, activeEdges, loadedChars } = s.steps[i];
  const initial = new Set(s.steps[0].activeNodeIds);
  const search = s.steps[1].activeNodeIds.filter((id) => !initial.has(id));
  return {
    search,
    id,
    headline,
    caption,
    activeNodeIds,
    activeEdges,
    loadedChars,
    loaded: "누적 " + loadedChars.toLocaleString("ko-KR") + "자",
  };
}

export const scanStart = (index) => 0.9 + index * 0.14;
export const lockStart = 2.1;
export function cue(stage, t) {
  if (stage.id !== "search") return stage.fresh[0];
  if (t >= lockStart) return stage.search[1];
  return stage.candidates.findLast((id, i) => t >= scanStart(i)) ?? stage.search[0];
}
