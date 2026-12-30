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

export function stepCaption(scenarioId, stepIndex) {
  if (stepIndex === 2) return "선택한 스킬에서 지금 필요한 작업 지침을 불러옵니다.";
  if (stepIndex === 3) return "연결된 스킬과 카탈로그가 켜지면 작업 준비가 끝납니다.";
  if (stepIndex !== 0) return "";
  if (scenarioId === "digest-post")
    return "기본 스킬에는 블로그 글쓰기 스킬이 없습니다. 필수 규칙만 읽고, 필요한 스킬을 찾을 색인을 켭니다.";
  if (scenarioId === "seosoyoung-shorts")
    return "기본 스킬에는 영상 제작 스킬이 없습니다. 필수 규칙만 읽고, 필요한 스킬을 찾을 색인을 켭니다.";
  return "필수 규칙을 먼저 읽고, 필요한 스킬을 찾을 색인을 켭니다.";
}
