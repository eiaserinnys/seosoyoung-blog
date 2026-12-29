import { body, loadGraph, filter } from "./data.js";
import { markdown } from "./markdown.js";
import { step } from "./presentation.js";
import { $, button, retry, categories, modes, palette } from "./ui.js";
import { setupPanel } from "./panel.js";
const canvas = $("canvas"),
  view = $("#view"),
  list = $("#list"),
  query = $("input"),
  status = $("#status"),
  aside = $("aside"),
  scenario = $("#scenario");
let g,
  draw,
  selected,
  category = "",
  stage,
  index = 0,
  timer,
  listing = true;
const matches = document.createElement("div");
matches.id = "matches";
matches.className = "scroll";
matches.hidden = true;
$(".search").append(matches);
setupPanel(aside, $("#splitter"));
for (const [id, title] of Object.entries({ "": "전체", ...categories })) {
  const b = button(title, () => {
    category = id;
    selected = null;
    render();
  });
  b.value = id;
  if (id)
    for (const [theme, colors] of Object.entries(palette))
      b.style.setProperty("--" + theme, "#" + colors[id].toString(16).padStart(6, "0"));
  $("#chips").append(b);
}
function describe(n, extra = []) {
  return [...new Set([categories[n.category], modes[n.loadMode], ...extra])].join("  |  ");
}
function clearFilters() {
  category = query.value = $("#profile").value = $("#mode").value = "";
  render();
  $("#chips button").focus();
}
function render() {
  const nodes = filter(g.nodes, {
    category,
    q: query.value,
    profile: $("#profile").value,
    mode: $("#mode").value,
  });
  const showList = listing && !stage;
  canvas.hidden = showList;
  list.hidden = !showList;
  view.textContent = listing ? "3D" : "목록";
  view.disabled = !draw;
  status.hidden = !!nodes.length || !!stage;
  status.className = "";
  if (!status.hidden) status.replaceChildren("검색 결과가 없습니다. ", button("필터 지우기", clearFilters));
  $("nav").hidden = !!stage;
  $("footer").hidden = !!stage || !draw;
  $("#start").disabled = !draw;
  $("#labels").hidden = showList;
  $("output").hidden = true;
  $("#stage").hidden = !stage;
  view.hidden = !!stage;
  aside.hidden = !selected;
  for (const b of $("#chips").children) b.setAttribute("aria-pressed", b.value === category);
  matches.hidden = showList || !!stage || !!selected || !query.value.trim() || !nodes.length;
  matches.replaceChildren();
  if (!matches.hidden)
    for (const n of nodes.slice(0, 6)) {
      matches.append(button(n.title, () => openNode(n.id)));
    }
  if (showList) {
    list.replaceChildren(
      ...nodes.map((n) => {
        const b = button("", () => openNode(n.id));
        const title = document.createElement("span");
        title.className = "node-title";
        title.textContent = n.title;
        b.append(title);
        if (n.id === selected) b.setAttribute("aria-current", "true");
        b.dataset.node = n.id;
        const tag = document.createElement("small");
        tag.textContent = describe(n);
        b.prepend(tag);
        return b;
      }),
    );
    list.querySelector("[aria-current]")?.scrollIntoView({ block: "nearest" });
  } else draw({ selected, stage, visible: nodes.map((n) => n.id), theme: $("#theme").value });
}
async function openNode(id) {
  if (!id && !selected) return;
  const previous = selected;
  selected = id;
  render();
  if (!id) {
    const item = listing && [...list.children].find((b) => b.dataset.node === previous);
    if (item) {
      item.scrollIntoView({ block: "nearest" });
      item.focus({ preventScroll: true });
    } else {
      (navigator.maxTouchPoints ? view : query).focus();
    }
    return;
  }
  const n = g.byId.get(id);
  $("#close").focus();
  $("aside .scroll").scrollTop = 0;
  $("h2").textContent = n.title;
  $("#meta").textContent = describe(
    n,
    n.profiles.map((id) => g.profiles.find((p) => p.id === id)?.label || id),
  );
  $("#source").href = n.githubUrl;
  const ids = new Set(
    g.edges.filter((e) => e.source === id || e.target === id).map((e) => (e.source === id ? e.target : e.source)),
  );
  $("#neighbors").replaceChildren(...Array.from(ids, (key) => button(g.byId.get(key).title, () => openNode(key))));
  $("aside > section > h3").hidden = !ids.size;
  const article = $("article");
  article.className = "loading";
  article.textContent = "본문을 불러오는 중";
  try {
    const source = await body(n);
    if (selected !== id) return;
    article.innerHTML = markdown(source, n, g.nodes);
    article.className = "";
  } catch {
    if (selected === id) retry(article, () => openNode(id));
  }
}
$("article").onclick = async (e) => {
  const b = e.target.closest("button,a[data-node]");
  if (b?.dataset.node) {
    e.preventDefault();
    openNode(b.dataset.node);
  }
  if (b?.classList.contains("copy")) {
    try {
      await navigator.clipboard.writeText(b.closest(".code-block").querySelector("code").textContent);
      b.textContent = "복사됨";
    } catch {
      b.textContent = "복사 실패, 다시 시도";
    }
  }
};
function pause() {
  clearInterval(timer);
  timer = null;
  $("#play").textContent = "자동 재생";
}
function show(i) {
  index = i;
  const s = g.presentationScenarios[scenario.selectedIndex];
  stage = step(s, i);
  const before = new Set(s.steps[i - 1]?.activeNodeIds);
  stage.fresh = i
    ? stage.activeNodeIds.filter((id) => !before.has(id))
    : stage.activeNodeIds.toSorted((a, b) => g.byId.get(b).degree - g.byId.get(a).degree).slice(0, 3);
  const prev = $("#prev"),
    next = $("#next");
  const last = i === s.steps.length - 1;
  if (last) {
    pause();
    prev.focus();
  }
  next.disabled = last;
  if (!i && document.activeElement === prev) next.focus();
  prev.disabled = !i;
  $("#stage h1").textContent = stage.headline;
  $("#stage p").textContent = stage.caption;
  $("#loaded").textContent = stage.loadedChars.toLocaleString() + "자 로드";
  $("#stage strong").textContent = stage.saved + "% 절감";
  $("#amount").style.width = (100 * stage.loadedChars) / stage.totalPublicChars + "%";
  render();
}
$("#start").onclick = () => {
  selected = null;
  show(0);
  scenario.focus();
};
scenario.onchange = () => {
  pause();
  show(0);
};
$("#next").onclick = () => show(index + 1);
$("#prev").onclick = () => show(index - 1);
$("#play").onclick = () => {
  if (timer) return pause();
  if ($("#next").disabled) show(0);
  timer = setInterval(() => show(index + 1), 5600);
  $("#play").textContent = "일시정지";
};
function exit() {
  pause();
  stage = null;
  render();
  $("#start").focus();
}
$("#exit").onclick = exit;
$("#close").onclick = () => openNode();
view.onclick = () => {
  selected = null;
  listing = !listing;
  render();
};
$("#theme").onchange = (e) => {
  document.documentElement.dataset.theme = e.target.value;
  if (!$("nav").inert) render();
};
query.oninput = (e) => {
  if (!e.isComposing) {
    selected = null;
    render();
  }
};
query.oncompositionend = query.oninput;
$("#profile").onchange = $("#mode").onchange = () => {
  selected = null;
  render();
};
document.onkeydown = (e) => {
  if (e.isComposing || $("nav").inert) return;
  if (e.key === "Enter" && e.target === query && !matches.hidden) {
    e.preventDefault();
    matches.firstElementChild.click();
  }
  if (e.key === "Escape") {
    if (stage) exit();
    else if (selected) openNode();
    else if (query.value) {
      e.preventDefault();
      query.value = "";
      render();
      query.focus();
    } else if (!listing) render();
  }
  if (e.key === "/" && e.target !== query && !stage) {
    e.preventDefault();
    selected = null;
    render();
    query.focus();
  }
};
canvas.addEventListener("webglcontextlost", (e) => {
  e.preventDefault();
  pause();
  stage = null;
  listing = true;
  render();
  view.disabled = true;
});
canvas.addEventListener("webglcontextrestored", () => {
  listing = false;
  render();
});
async function init() {
  status.className = "loading";
  status.textContent = "지도를 불러오는 중";
  try {
    g = await loadGraph();
  } catch {
    return retry(status, init);
  }
  for (const p of g.profiles) $("#profile").add(new Option(p.label, p.id));
  for (const [key, title] of Object.entries(modes)) $("#mode").add(new Option(title, key));
  for (const s of g.presentationScenarios) scenario.add(new Option(s.title, s.id));
  const gl = canvas.getContext("webgl2", { failIfMajorPerformanceCaveat: true });
  if (gl) {
    const { scene } = await import("./scene.js");
    draw = scene(canvas, gl, g, openNode, $("output"));
    listing = false;
  }
  $("nav").inert = false;
  render();
}
init();
