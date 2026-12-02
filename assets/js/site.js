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

function loadKatex() {
  if (window.renderMathInElement) return Promise.resolve();
  if (!katexReady) {
    const css = `${params.katexBase}katex.min.css`;
    if (!document.querySelector(`link[href="${css}"]`)) {
      const link = document.createElement("link");
      link.rel = "stylesheet";
      link.href = css;
      document.head.append(link);
    }
    katexReady = loadScript(`${params.katexBase}katex.min.js`)
      .then(() => loadScript(`${params.katexBase}contrib/auto-render.min.js`))
      .catch(error => {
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

document.querySelectorAll(".pk[aria-controls]").forEach(button => {
  const row = button.closest(".row, .lrow");
  const panel = row.nextElementSibling;
  button.addEventListener("click", async () => {
    const expanded = button.getAttribute("aria-expanded") === "true";
    button.setAttribute("aria-expanded", String(!expanded));
    panel.hidden = expanded;

    if (expanded || panel.dataset.loaded || panel.dataset.loading) return;

    const loading = document.createElement("span");
    loading.className = "lbl";
    loading.textContent = "불러오는 중";
    panel.replaceChildren(loading);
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
      panel.replaceChildren(link);
    } finally {
      delete panel.dataset.loading;
      panel.removeAttribute("aria-busy");
    }
  });
});
