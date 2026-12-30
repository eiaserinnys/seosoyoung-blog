import { OBSIDIAN } from "./looks.js";
export const $ = (selector) => document.querySelector(selector);
export function button(label, action) {
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = label;
  b.onclick = action;
  return b;
}
export function retry(el, action) {
  el.classList.remove("loading");
  el.replaceChildren("불러오지 못했습니다. ", button("다시 시도", action));
}
export const categories = { rule: "규칙", skill: "스킬", catalog: "카탈로그", identity: "정체성" };
export const modes = { always: "필수", scoped: "프로필별", on_demand: "요청 시", catalog: "카탈로그", identity: "정체성" };
export const palette = { rule: OBSIDIAN.cores[1], skill: OBSIDIAN.post, catalog: OBSIDIAN.cores[2], identity: OBSIDIAN.cores[5] };
