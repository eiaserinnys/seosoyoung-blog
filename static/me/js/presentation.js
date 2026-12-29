export function step(s, i) {
  const { id, headline, caption, activeNodeIds, activeEdges, loadedChars } = s.steps[i];
  return {
    id,
    headline,
    caption,
    activeNodeIds,
    activeEdges,
    loadedChars,
    loaded: "누적 " + loadedChars.toLocaleString("ko-KR") + "자",
  };
}
