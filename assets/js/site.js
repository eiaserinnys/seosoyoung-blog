import * as params from "@params";

const root = document.documentElement;
const themeButton = document.querySelector(".theme-control");
const siteTop = document.querySelector(".site-top");

if (siteTop) {
  function updateSiteTopScrollState() {
    if (window.scrollY > 0) {
      siteTop.dataset.scrolled = "true";
    } else {
      delete siteTop.dataset.scrolled;
    }
  }

  window.addEventListener("scroll", () => requestAnimationFrame(updateSiteTopScrollState), { passive: true });
  updateSiteTopScrollState();
}

function updateThemePressed() {
  const dark = root.dataset.theme
    ? root.dataset.theme === "dark"
    : window.matchMedia("(prefers-color-scheme: dark)").matches;
  themeButton.setAttribute("aria-pressed", String(dark));
}

if (themeButton) {
  updateThemePressed();
  themeButton.addEventListener("click", () => {
    const current = root.dataset.theme || (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    root.dataset.theme = current === "dark" ? "light" : "dark";
    localStorage.setItem("pref-theme", root.dataset.theme);
    updateThemePressed();
  });
}

const MATH_DELIMITERS = [
  { left: "$$", right: "$$", display: true },
  { left: "$", right: "$", display: false },
];
let katexReady = null;

function loadScript(src) {
  return new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = src;
    script.onload = resolve;
    script.onerror = () => reject(new Error(`Failed to load ${src}`));
    document.head.append(script);
  });
}

function loadStylesheet(href) {
  return new Promise((resolve, reject) => {
    const existing = document.querySelector(`link[rel="stylesheet"][href="${href}"]`);
    if (existing?.sheet) {
      resolve();
      return;
    }
    const link = existing ?? document.createElement("link");
    link.addEventListener("load", resolve, { once: true });
    link.addEventListener(
      "error",
      () => {
        link.remove();
        reject(new Error(`Failed to load ${href}`));
      },
      { once: true },
    );
    if (!existing) {
      link.rel = "stylesheet";
      link.href = href;
      document.head.append(link);
    }
  });
}

function loadKatexScripts() {
  if (window.renderMathInElement) return Promise.resolve();
  return loadScript(`${params.katexBase}katex.min.js`).then(() =>
    loadScript(`${params.katexBase}contrib/auto-render.min.js`),
  );
}

function loadKatex() {
  if (!katexReady) {
    katexReady = Promise.all([
      loadStylesheet(`${params.katexBase}katex.min.css`),
      loadKatexScripts(),
    ]).catch(error => {
      katexReady = null;
      throw error;
    });
  }
  return katexReady;
}

async function renderMathWhenAvailable(element) {
  try {
    await loadKatex();
    window.renderMathInElement(element, { delimiters: MATH_DELIMITERS, throwOnError: false });
  } catch {}
}

async function renderPeek(panel, payload) {
  if (!payload.math) {
    panel.innerHTML = payload.html;
    return;
  }
  const holder = document.createElement("div");
  holder.innerHTML = payload.html;
  await renderMathWhenAvailable(holder);
  panel.replaceChildren(...holder.childNodes);
}

function peekSummary(...children) {
  const summary = document.createElement("div");
  summary.className = "peek-summary";
  summary.append(...children);
  return summary;
}

function peekNote(text) {
  const line = document.createElement("div");
  const label = document.createElement("span");
  label.className = "lbl";
  label.textContent = text;
  line.append(label);
  return line;
}

document.querySelectorAll(".pk[aria-controls]").forEach(button => {
  const row = button.closest(".row, .lrow");
  const panel = row.nextElementSibling;
  button.addEventListener("click", async () => {
    const expanded = button.getAttribute("aria-expanded") === "true";
    button.setAttribute("aria-expanded", String(!expanded));
    panel.hidden = expanded;

    if (expanded || panel.dataset.loaded || panel.dataset.loading) return;

    panel.replaceChildren(peekSummary(peekNote("불러오는 중")));
    panel.dataset.loading = "true";
    panel.setAttribute("aria-busy", "true");

    try {
      if (!button.dataset.peek) throw new Error("Missing peek URL");
      const response = await fetch(button.dataset.peek);
      if (!response.ok) throw new Error(`Peek request failed: ${response.status}`);
      const payload = await response.json();
      await renderPeek(panel, payload);
      panel.dataset.loaded = "true";
    } catch {
      const link = document.createElement("a");
      link.className = "go";
      link.href = row.querySelector(".t a").href;
      link.textContent = "전문 읽기";
      panel.replaceChildren(peekSummary(peekNote("요약을 불러오지 못했습니다"), link));
    } finally {
      delete panel.dataset.loading;
      panel.removeAttribute("aria-busy");
    }
  });
});
