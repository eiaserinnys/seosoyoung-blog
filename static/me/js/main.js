import { body, loadGraph, filter } from "./data.js";
import { markdown } from "./markdown.js";
import { step } from "./presentation.js";
import { $, button, retry, categories, modes } from "./ui.js";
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
  opener,
  listing = true;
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
  status.textContent = "검색 결과가 없습니다.";
  $("nav").hidden = !!stage;
  $("footer").hidden = !!stage || !draw;
  $("#stage").hidden = !stage;
  view.hidden = !!stage;
  aside.hidden = !selected;
  for (const b of $("#chips").children) b.setAttribute("aria-pressed", b.value === category);
  if (showList)
    list.replaceChildren(
      ...nodes.map((n) => {
        const b = button(n.title, () => openNode(n.id));
        b.dataset.node = n.id;
        const tag = document.createElement("small");
        tag.textContent = categories[n.category] + " / " + modes[n.loadMode];
        b.prepend(tag);
        return b;
      }),
    );
  else draw({ selected, stage, visible: nodes.map((n) => n.id), theme: $("#theme").value });
}
async function openNode(id) {
  if (!selected) opener = document.activeElement;
  selected = id;
  render();
  if (!id) {
    const target = opener?.dataset.node
      ? [...list.children].find((b) => b.dataset.node === opener.dataset.node)
      : opener;
    (target && target !== document.body ? target : query).focus();
    return;
  }
  const n = g.byId.get(id);
  $("#close").focus();
  $("aside .scroll").scrollTop = 0;
  $("h2").textContent = n.title;
  $("#meta").textContent = [categories[n.category], modes[n.loadMode], ...n.profiles].join(" / ");
  $("#source").href = n.githubUrl;
  const ids = new Set(
    g.edges.filter((e) => e.source === id || e.target === id).map((e) => (e.source === id ? e.target : e.source)),
  );
  $("#neighbors").replaceChildren(...Array.from(ids, (key) => button(g.byId.get(key).title, () => openNode(key))));
  $("aside h3").hidden = !ids.size;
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
  const b = e.target.closest("button");
  if (b?.dataset.node) openNode(b.dataset.node);
  if (b?.classList.contains("copy")) {
    try {
      await navigator.clipboard.writeText(b.nextElementSibling.textContent);
      b.textContent = "복사됨";
    } catch {
      b.textContent = "복사 실패 · 재시도";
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
  $("#prev").disabled = i === 0;
  $("#next").disabled = i === s.steps.length - 1;
  if ($("#next").disabled) pause();
  $("h1").textContent = stage.headline;
  $("#stage p").textContent = stage.caption;
  $("strong").textContent = stage.loadedChars.toLocaleString() + "자 로드  /  " + stage.saved + "% 절감";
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
  if (g) render();
};
query.oninput = (e) => {
  if (!e.isComposing) {
    listing = true;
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
  if (e.isComposing || !g) return;
  if (e.key === "Escape") {
    if (stage) exit();
    else if (selected) openNode();
    else if (!listing) render();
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
  for (const [id, title] of Object.entries({ "": "전체", ...categories })) {
    const b = button(title, () => {
      category = id;
      selected = null;
      render();
    });
    b.value = id;
    $("#chips").append(b);
  }
  for (const p of new Set(g.nodes.flatMap((n) => n.profiles))) $("#profile").add(new Option(p, p));
  for (const [key, title] of Object.entries(modes)) $("#mode").add(new Option(title, key));
  for (const s of g.presentationScenarios) scenario.add(new Option(s.title, s.id));
  const gl = canvas.getContext("webgl2", { failIfMajorPerformanceCaveat: true });
  if (gl) {
    const { scene } = await import("./scene.js");
    draw = scene(canvas, gl, g, openNode, $("output"));
    listing = false;
  }
  render();
}
init();
