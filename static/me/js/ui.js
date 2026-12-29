export const $ = (selector) => document.querySelector(selector);
export function button(label, action) {
  const b = document.createElement("button");
  b.textContent = label;
  b.onclick = action;
  return b;
}
export function retry(el, action) {
  el.classList.remove("loading");
  el.replaceChildren("불러오지 못했습니다. ", button("다시 시도", action));
}
export const categories = { rule: "규칙", skill: "스킬", catalog: "카탈로그" };
export const modes = { always: "필수", scoped: "프로필별", on_demand: "요청 시", catalog: "카탈로그" };
export const palette = {
  obsidian: { rule: 0x4fd69c, skill: 0x86ddff, catalog: 0xe6bb68 },
  ice: { rule: 0x0b7a4b, skill: 0x126ba0, catalog: 0xab6c18 },
  amber: { rule: 0xff984c, skill: 0xe6ca83, catalog: 0x66cec5 },
};
