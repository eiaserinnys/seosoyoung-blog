import {decode,slice} from "./text-effects.js";
import { kalimba } from "./sound.js";
import { body, loadGraph, filter, fallbackCount, modes, marks, kindOf } from "./data.js";
import { markdown } from "./markdown.js";
import { step, stepCaption, navigate } from "./presentation.js";
import { $, button, retry, categories, palette } from "./ui.js";
import { setupPanel } from "./panel.js";
const canvas = $("canvas"),
  view = $("#view"),
  list = $("#list"),
  query = $("#query"),
  status = $("#status"),
  aside = $("aside"),
  scenario = $("#scenario");
const audio = kalimba();
const sound = $("#sound"),
  volume = $("#volume");
function syncSound() {
  sound.setAttribute("aria-pressed", String(audio.enabled));
  volume.value = Math.round(audio.volume * 100);
}
for (const event of ["pointerdown", "pointerup", "touchend", "keydown", "click"]) {
  document.addEventListener(
    event,
    () =>
      audio.unlockSound().catch((error) => {
        console.warn("소리를 시작하지 못했습니다.", error);
        sound.disabled = volume.disabled = true;
      }),
    { capture: true },
  );
}
sound.onclick = () => {
  audio.setSound(!audio.enabled);
  syncSound();
};
volume.oninput = () => {
  audio.setVolume(volume.valueAsNumber / 100);
  syncSound();
};
volume.onchange = audio.previewVolume;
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
  if (id) mark(b, id);
  $("#chips").append(b);
}
function mark(el, kind) {
  el.dataset.mark = marks[kind];
  el.style.setProperty("--gem", palette[kind]);
}
function describe(n, extra = []) {
  return [...new Set([categories[kindOf(n)], modes[n.loadMode], ...extra])].join("  |  ");
}
function clearFilters() {
  category = query.value = $("#profile").value = $("#mode").value = "";
  render();
  $("#chips button").focus();
}
function render() {
  const options = {
    category,
    q: query.value,
    profile: $("#profile").value,
    mode: $("#mode").value,
  };
  const nodes = filter(g.nodes, options);
  const showList = listing && !stage;
  canvas.hidden = showList;
  list.hidden = !showList;
  view.textContent = listing ? "3D" : "목록";
  view.disabled = !draw;
  status.hidden = !!nodes.length || !!stage;
  status.className = "";
  if (!status.hidden) {
    const count = fallbackCount(g.nodes, options);
    const message = document.createElement("p");
    const actions = document.createElement("div");
    actions.className = "actions";
    if (count) {
      const label = $("#profile").selectedOptions[0].label;
      message.textContent = `${label} 기본 프로필에는 없습니다. 나머지 문서는 요청 시 동적으로 찾아 불러옵니다. 전체에서 ${count}건을 찾았습니다.`;
      const expand = button("전체에서 보기", () => {
        $("#profile").value = "";
        render();
        ($(showList ? "#list button" : "#matches button") ?? query).focus();
      });
      expand.className = "primary";
      actions.append(expand);
    } else message.textContent = "검색 결과가 없습니다.";
    actions.append(button("필터 지우기", clearFilters));
    status.replaceChildren(message, actions);
  }
  $("nav").hidden = !!stage;
  $("footer").hidden = !!stage || !draw;
  $("#start").disabled = !draw;
  $("#labels").hidden = showList;
  $("output").hidden = true;
  $("#story-nav").hidden = $("#stage").hidden = !stage;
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
        mark(tag, kindOf(n));
        tag.textContent = describe(n);
        b.prepend(tag);
        return b;
      }),
    );
    list.querySelector("[aria-current]")?.scrollIntoView({ block: "nearest" });
  } else draw({ selected, stage, visible: nodes.map((n) => n.id) });
}
async function openNode(id, following = false) {
  if (stage && !following) pause();
  if (!id && !selected) return;
  const previous = selected;
  ({stage, selected} = navigate({stage, selected}, id));
  render();
  if (!id) {
    if (stage) return ([...$("#active").children].find(b => b.value === stage.opener) ?? $("#active .target") ?? $("#active button") ?? scenario).focus();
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
  if (!following) $("#close").focus();
  $("aside .scroll").scrollTop = 0;
  $("h2").textContent = n.title;
  mark($("#meta"), kindOf(n));
  $("#meta").textContent = describe(
    n,
    n.profiles.map((id) => g.profiles.find((p) => p.id === id)?.label || id),
  );
  slice($("h2"));
  decode($("#meta"));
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
function identifier(text) {
  const span = document.createElement("span");
  span.className = "nowrap";
  span.textContent = text;
  return span;
}
function show(i) {
  index = i;
  const s = g.presentationScenarios[scenario.selectedIndex];
  const previous = stage?.loadedChars ?? 0;
  stage = step(s, i);
  stage.start = performance.now();
  const target = g.byId.get(stage.search[1]);
  const related = new Set(
    g.edges.flatMap((e) => (e.source === target.id ? [e.target] : e.target === target.id ? [e.source] : [])),
  );
  const score = (n) =>
    Number(related.has(n.id)) * 10 +
    n.tags.filter((t) => target.tags.includes(t)).length +
    Number(n.subcategory === target.subcategory);
  stage.candidates = g.nodes
    .filter((n) => n.category === "skill" && !stage.activeNodeIds.includes(n.id))
    .sort((a, b) => score(b) - score(a))
    .slice(0, 5)
    .map((n) => n.id);
  const before = new Set(s.steps[i - 1]?.activeNodeIds);
  stage.fresh = i
    ? stage.activeNodeIds.filter((id) => !before.has(id))
    : stage.activeNodeIds.toSorted((a, b) => g.byId.get(b).degree - g.byId.get(a).degree).slice(0, 3);
  if (!i) {
    const profile = stage.activeNodeIds.find(id => g.byId.get(id).markdownPath.endsWith("rules/seosoyoung/general.md"));
    if (profile) stage.fresh = [stage.fresh[0], profile, stage.fresh[1]];
  }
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
  const variant = new URLSearchParams(location.search).get("mockup");
  const mockup = ["a", "c"].includes(variant) ? variant : "b";
  $("#stage").dataset.mockup = mockup;
  $("#stage").dataset.step = i + 1;
  const number = (n) => String(n).padStart(2, "0");
  const progress = $("#progress");
  progress.style.setProperty("--progress", (100 * i) / (s.steps.length - 1) + "%");
  progress.textContent = number(i + 1) + (mockup === "c" ? "" : " / " + number(s.steps.length));
  if (mockup === "b")
    progress.replaceChildren(
      ...s.steps.map((item, j) => {
        const marker = document.createElement("span");
        marker.textContent = number(j + 1);
        if (i === j) marker.setAttribute("aria-current", "step");
        return marker;
      }),
    );
  $("#stage h1").textContent = stage.headline.replace(/^\d+\.\s*/, "");
  slice($("#stage h1"));
  const caption = $("#stage p");
  const chips = i === 1 ? stage.search : stage.fresh.slice(0, 2);
  const featured = i === 1 ? target.id : chips[0];
  const current = stage;
  function showChips(ids) {
    $("#active").replaceChildren(...ids.map((id) => {
      const n = g.byId.get(id);
      const chip = button("", () => {
        current.opener = id;
        openNode(id);
      });
      chip.value = id;
      chip.title = n.title;
      chip.append(identifier(n.title));
      mark(chip, kindOf(n));
      chip.classList.toggle("target", id === featured);
      return chip;
    }));
  }
  if (i === 1) {
    caption.replaceChildren(identifier("find-skill이"), " 후보를 살펴보고 알맞은 스킬을 찾습니다.");
    showChips(chips.filter((id) => id !== target.id));
    stage.onLock = () => {
      if (current !== stage || $("#active .target")) return;
      caption.replaceChildren(identifier("find-skill이"), " 후보를 살펴보고 ", identifier(target.slug + "를"), " 선택합니다.");
      showChips(chips);
    };
  } else {
    caption.textContent = stepCaption(s.id, i);
    showChips(chips);
  }
  function count(now) {
    if (stage !== current) return;
    const k = matchMedia("(prefers-reduced-motion: reduce)").matches
      ? 1
      : Math.min(1, Math.max(0, (now - stage.start) / 650));
    $("#loaded").textContent =
      k === 1
        ? stage.loaded
        : "누적 " +
          Math.round(previous + (stage.loadedChars - previous) * (1 - (1 - k) ** 3)).toLocaleString("ko-KR") +
          "자";
    if (k < 1) requestAnimationFrame(count);
  }
  requestAnimationFrame(count);
  if (selected) openNode(featured, true);
  else render();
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
  selected = null;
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
    if (selected) openNode();
    else if (stage) exit();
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
    draw = scene(canvas, gl, g, openNode, $("output"), audio);
    listing = false;
  }
  $("nav").inert = false;
  render();
}
init();
