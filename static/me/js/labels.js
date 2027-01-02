import { marks, kindOf } from "./data.js";
const LABEL_LINE_MAX = 15;
const WIDE = /[\p{Script=Hangul}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Han}！-～]/u;
const HANGUL = /\p{Script=Hangul}/u;
const glyphW = (ch) => (WIDE.test(ch) ? 1 : 0.55);
const textW = (s) => Array.from(s).reduce((w, ch) => w + glyphW(ch), 0);
function labelUnits(text) {
  const units = [];
  for (const word of text.split(/\s+/).filter(Boolean)) {
    const chars = Array.from(word);
    const kanji = chars.filter((ch) => WIDE.test(ch) && !HANGUL.test(ch)).length;
    if (kanji > chars.length / 2 && textW(word) > LABEL_LINE_MAX / 2)
      chars.forEach((ch, k) => units.push({ s: ch, w: glyphW(ch), gap: k === 0 }));
    else units.push({ s: word, w: textW(word), gap: true });
  }
  return units;
}
function joinUnits(units, a, b) {
  let s = "",
    w = 0;
  for (let k = a; k < b; k++) {
    if (k > a && units[k].gap) {
      s += " ";
      w += 0.55;
    }
    s += units[k].s;
    w += units[k].w;
  }
  return { s, w };
}
function splitBalanced(units, lines) {
  const n = units.length;
  let best = null;
  const consider = (cuts) => {
    const parts = [0, ...cuts, n].slice(1).map((b, k, arr) => joinUnits(units, k ? arr[k - 1] : 0, b));
    const ws = parts.map((p) => p.w);
    const cost = Math.max(...ws) - Math.min(...ws);
    if (!best || cost < best.cost - 1e-6 || (Math.abs(cost - best.cost) < 1e-6 && ws[0] > best.ws[0]))
      best = { cost, ws, parts };
  };
  if (lines === 2) for (let a = 1; a < n; a++) consider([a]);
  else for (let a = 1; a < n - 1; a++) for (let b = a + 1; b < n; b++) consider([a, b]);
  return best.parts.map((p) => p.s);
}
function balanceLabelLines(text) {
  const t = text.trim().replace(/\s+/g, " ");
  const len = Array.from(t).length;
  const want = len <= 11 ? 1 : len <= 24 ? 2 : 3;
  let units = labelUnits(t);
  let cut = false;
  if (want === 3) {
    while (units.length > 3 && joinUnits(units, 0, units.length).w > LABEL_LINE_MAX * 3 - 1) {
      units = units.slice(0, -1);
      cut = true;
    }
  }
  const lines = Math.min(want === 3 && units.length < 5 ? 2 : want, units.length);
  const out = lines <= 1 ? [joinUnits(units, 0, units.length).s] : splitBalanced(units, lines);
  if (cut) out[out.length - 1] = `${out[out.length - 1].replace(/[\s,.:;]+$/, "")}…`;
  return out;
}
const PREF_SEL = [3, 2, 0, 1],
  PREF_R = [0, 4, 5, 8, 9],
  PREF_L = [1, 6, 7, 10, 11],
  PREF_D = [3, 5, 7],
  PREF_U = [2, 4, 6];
const order = Array.from({ length: 12 }, (_, i) => i);
const overlaps = (a, b, g) => a.x < b.x + b.w + g && a.x + a.w > b.x - g && a.y < b.y + b.h + g && a.y + a.h > b.y - g;

function labelRight(width) {
  return width - (width <= 420 ? 16 : 4);
}

function distance(s, b) {
  return Math.hypot(Math.max(b.x - s.x, 0, s.x - b.x - b.w), Math.max(b.y - s.y, 0, s.y - b.y - b.h));
}

function crossesBox({ x1, y1, x2, y2 }, b) {
  const cx = b.x + b.w / 2, cy = b.y + b.h / 2;
  const dx = x2 - x1, dy = y2 - y1;
  const strokeAndRounding = 1;
  const w = b.w + 2 * strokeAndRounding, h = b.h + 2 * strokeAndRounding;
  if (Math.abs(x1 + x2 - 2 * cx) > w + Math.abs(dx) ||
      Math.abs(y1 + y2 - 2 * cy) > h + Math.abs(dy)) return false;
  return Math.abs((cx - x1) * dy - (cy - y1) * dx) * 2 <= w * Math.abs(dy) + h * Math.abs(dx);
}

function connector(s, radius, b, others, placed) {
  const right = b.x + b.w - 1, bottom = b.y + b.h;
  const x = Math.max(b.x, Math.min(right, s.x)), y = Math.max(b.y, Math.min(bottom, s.y));
  const ends = [[x, y]];
  if (s.y !== y) ends.push([b.x, y], [right, y], [(b.x + right) / 2, y]);
  if (s.x !== x) ends.push([x, b.y], [x, bottom], [x, (b.y + bottom) / 2]);
  for (const [x2, y2] of ends) {
    const len = Math.hypot(x2 - s.x, y2 - s.y);
    if (len <= radius + 3) continue;
    const dx = (x2 - s.x) / len, dy = (y2 - s.y) / len;
    const line = { x1: s.x + dx * (radius + 3), y1: s.y + dy * (radius + 3), x2, y2 };
    if (placed.some((box) => crossesBox(line, box))) continue;
    if (others.some((p) => {
      const px = p.x - s.x, py = p.y - s.y;
      const t = Math.min(len, Math.max(radius + 3, px * dx + py * dy));
      return Math.hypot(px - t * dx, py - t * dy) <= p.r + 1;
    })) continue;
    return line;
  }
}

export function placeLabel(sl, s, pref, W, H, chrome, placed, discs) {
  const right = labelRight(W);
  const { w, h } = sl;
  const r = Math.max(4, s.r) + 6;
  const c = [
    [s.x + r, s.y - h / 2],
    [s.x - r - w, s.y - h / 2],
    [s.x - w / 2, s.y - r - h],
    [s.x - w / 2, s.y + r],
    [s.x + r * 0.7, s.y - r * 0.7 - h],
    [s.x + r * 0.7, s.y + r * 0.7],
    [s.x - r * 0.7 - w, s.y - r * 0.7 - h],
    [s.x - r * 0.7 - w, s.y + r * 0.7],
    [s.x + r + 12, s.y - h * 1.5],
    [s.x + r + 12, s.y + h * 0.5],
    [s.x - r - 12 - w, s.y - h * 1.5],
    [s.x - r - 12 - w, s.y + h * 0.5],
  ];
  const others = discs.filter((p) => p.id !== sl.id);
  const radius = sl.selected ? s.r / 2.05 : s.r;
  let fallback, best = Infinity;
  function candidate(x, y, gap, kept, slot) {
    const b = { x, y, w, h };
    if (x < 4 || y < 4 || x + w > right || y + h > H - 4) return;
    const own = distance(s, b);
    const padding = kept ? 1 : 2;
    if (own < s.r + padding || chrome.some((o) => overlaps(b, o, kept ? 0 : 3))) return;
    if (placed.some((o) => overlaps(b, o, gap) || (o.line && crossesBox(o.line, b)))) return;
    let nearest = Infinity, clearance = Infinity;
    for (const p of others) {
      const d = distance(p, b);
      if (d < p.r + padding) return;
      nearest = Math.min(nearest, d);
      clearance = Math.min(clearance, d - p.r);
    }
    const crowded = sl.story && clearance < (kept ? 10 : 16);
    const near = own + 2 < nearest && !crowded;
    const score = own + (sl.story ? 6 * Math.max(0, 24 - clearance) : 0);
    if (!near && score >= best) return;
    if (!near || own > Math.max(4, radius) + 14) {
      b.line = connector(s, radius, b, others, placed);
      if (!b.line) return;
    }
    b.slot = slot;
    if (near || (kept && !crowded)) return b;
    best = score;
    fallback = b;
  }
  function accept(b) {
    sl.last = b.slot;
    sl.dx = b.x - s.x;
    sl.dy = b.y - s.y;
    return b;
  }
  if (sl.on && Math.hypot(s.x - sl.anchorX, s.y - sl.anchorY) <= 3) {
    const x = Math.round(s.x + sl.dx), y = Math.round(s.y + sl.dy);
    const kept = candidate(x, y, 2, true, sl.last);
    if (kept) return kept;
    for (let step = 1; step <= 3; step++) {
      for (const [dx, dy] of [[0, step], [0, -step], [step, 0], [-step, 0]]) {
        const b = candidate(x + dx, y + dy, 2, true, -2);
        if (b) return accept(b);
      }
    }
  }
  if (sl.last === -2 && sl.on) {
    const b = candidate(Math.round(s.x + sl.dx), Math.round(s.y + sl.dy), 3, true, -2);
    if (b) return b;
  }
  const keys = new Set([sl.last, ...pref, ...order]);
  for (let pass = 0; pass < 2; pass++) {
    for (const k of keys) {
      if (k < 0) continue;
      const kept = sl.on && k === sl.last;
      let x = Math.round(c[k][0]), y = Math.round(c[k][1]);
      if (pass || kept) {
        x = Math.min(Math.max(4, x), Math.floor(right - w));
        y = Math.min(Math.max(4, y), Math.floor(H - h - 4));
      }
      const gap = W <= 420 || (pass && W <= 500) ? 3 : kept ? 13 : 15;
      const b = candidate(x, y, gap, kept, k);
      if (b) return accept(b);
    }
  }
  if (sl.primary) {
    const left = Math.round(s.x - w / 2), top = Math.round(s.y - h / 2);
    const range = Math.max(W, H);
    for (let d = 8; d <= range; d += 8) {
      if (fallback && d > w / 2 + r + 2 * h) break;
      for (let v = -d; v <= d; v += 8) {
        for (const [dx, dy] of [[v, d], [v, -d], [d, v], [-d, v]]) {
          const b = candidate(left + dx, top + dy, 3, false, -2);
          if (b) return accept(b);
        }
      }
    }
  }
  if (fallback) return accept(fallback);
}
function hide(sl) {
  if (!sl.on) return;
  sl.on = false;
  sl.line.remove();
  sl.el.classList.remove("is-on");
  sl.el.hidden = true;
}
function show(sl, { x, y, line }, lines) {
  if (line) {
    for (const key of ["x1", "y1", "x2", "y2"]) sl.line.setAttribute(key, line[key]);
    if (!sl.line.isConnected) lines.append(sl.line);
  } else sl.line.remove();
  if (x !== sl.x || y !== sl.y) {
    sl.x = x;
    sl.y = y;
    sl.el.style.transform = `translate3d(${x}px, ${y}px, 0) scale(var(--ls))`;
  }
  if (sl.on) return;
  sl.on = true;
  sl.el.hidden = false;
  requestAnimationFrame(() => {
    if (sl.on) sl.el.classList.add("is-on");
  });
}
export function cleanSummary({title, summary, markdownPath}) {
  const lines = (summary || "").replace(/[*`]+/g, "").split(/\n/)
    .map(s => s.trim().replace(/^[-+>]\s+/, "").replace(/\s+/g, " "))
    .filter(s => s && s.replace(/^#+\s*/, "") !== title);
  const heading = lines[0]?.match(/^# (.+)/)?.[1];
  const body = lines.find(s => !s.startsWith("#")) || "";
  const description = heading?.match(/^[\w-]+\s+\((.+)\)$/)?.[1];
  let text = description || (heading && /[가-힣]/.test(heading) ? heading : body);
  if (markdownPath?.startsWith("docs/rules/") && markdownPath.endsWith("/index.md") && body) {
    const role = lines.find(s=>s.includes("업무를 처리하는 에이전트") || s.includes("글쓰기 전문 분화 인스턴스")) || text;
    text = role.split(/(?<=\.) /)[0].replace("글쓰기 전문 분화 인스턴스다.", "글쓰기 전문 에이전트다.");
  }
  if (body.startsWith("당신은 ") && lines[1]) text = lines[1];
  if (body.includes("프리셋으로 보고서, 대시보드, 랜딩 페이지") && body.includes("HTML을 제작한다.")) {
    text = "HTML로 보고서와 대시보드 등을 제작한다.";
  }
  const cleaned = text.replace(/\[([^\]]+)\]\([^)]+\)/g,"$1").replace(/\s*\([^()]{8,}\)/g, "")
    .replace(/\s+/g, " ").trim();
  const first = cleaned.split(/(?<=다\.) /, 1)[0];
  const caption = first.length >= 20 ? first : cleaned;
  return /https?:\/\//i.test(caption) || caption === title ? "" : caption;
}

export function summaryCandidates(nodes) {
  return nodes.map(n => {
    const path = n.markdownPath.split("/");
    const title = /^(CATALOG|SKILL)\.md$|^rules$/.test(n.title) ? path.at(-2) : n.title;
    return {...n, title, caption:cleanSummary({...n,title})};
  }).filter(n => n.caption && /[가-힣]/.test(n.caption.slice(0,30)) && !/^(Checked:|---|[|<])/.test(n.caption))
    .sort((a,b) => b.degree-a.degree);
}

export function summaries(nodes, active, width, height, place = () => true, chosen = []) {
  const count = width < 800 || height < 500 ? 2 : width < 1100 ? 3 : 4;
  const names = new Set(nodes.filter(n=>chosen.includes(n.i)).map(n=>n.title));
  const kinds = ["skill", "rule", "identity", "catalog"].filter(k=>!nodes.some(n=>chosen.includes(n.i) && kindOf(n)===k));
  for (const kind of [...kinds, ...Array(count).fill(null)]) {
    if (chosen.length === count) break;
    const pick = nodes.find(n => active.has(n.id) && (!kind || kindOf(n) === kind) &&
      !names.has(n.title) && (n.caption || cleanSummary(n)) && place(n));
    if (pick) { chosen.push(pick.i); names.add(pick.title); }
  }
  return chosen;
}

function beside(s, w, h, W, H, discs, boxes, previous, compact) {
  if (!s.on || s.x < 0 || s.x > W || s.y < 0 || s.y > H) return;
  const offset = previous?.offset ?? (compact ? 4 : 8);
  const gap = Math.ceil(s.r + offset);
  const positions = previous == null ? [0,1,2,3].flatMap(side =>
    (compact ? [.5,.25,.75,0,1,.125,.875] : [.5,.2,.8,.05,.95]).map(fraction=>({side,fraction,offset}))) : [previous];
  for (const position of positions) {
    const {side,fraction} = position;
    const midX = Math.max(5, Math.min(W-w-5, s.x-w*fraction));
    const midY = Math.max(5, Math.min(H-h-5, s.y-h*fraction));
    const x = Math.round(side===0 ? s.x+gap : side===1 ? s.x-gap-w : midX);
    const y = Math.round(side===2 ? s.y-gap-h : side===3 ? s.y+gap : midY);
    const b = {x,y,w,h,position};
    if (x<4 || y<4 || x+w>W-4 || y+h>H-4 || boxes.some(o=>overlaps(b,o,8))) continue;
    const own = distance(s,b);
    if (own > s.r+16) continue;
    const clearance = own-s.r+(previous==null?1:0);
    if (discs.some(p=>p!==s && p.x>x-clearance-p.r && p.x<x+w+clearance+p.r &&
      p.y>y-clearance-p.r && p.y<y+h+clearance+p.r && distance(p,b)-p.r<clearance)) continue;
    const x2 = Math.max(x, Math.min(x+w-1,s.x)), y2 = Math.max(y, Math.min(y+h-1,s.y));
    const t = (s.r+2)/Math.hypot(x2-s.x,y2-s.y);
    b.line = {x1:s.x+t*(x2-s.x),y1:s.y+t*(y2-s.y),x2,y2};
    return b;
  }
}

export function labelLayer(layer, nodes, screen, select, palette, setHover) {
  const lines = layer.querySelector("#label-lines");
  const slots = Array.from({ length: 36 }, () => {
    const el = document.createElement("span");
    el.hidden = true;
    layer.append(el);
    const line = document.createElementNS(lines.namespaceURI, "line");
    const sl = { el, line, on: false, last: -1 };
    el.addEventListener("pointerenter", e => {
      if (sl.on && e.pointerType === "mouse") setHover(sl.id);
    });
    el.addEventListener("pointerleave", () => setHover(-1));
    el.addEventListener("pointerdown", (e) => {
      if (sl.on && !sl.overview && e.button === 0) {
        e.preventDefault();
        select(nodes[sl.id].id);
      }
    });
    return sl;
  });
  let active = [], protectedIds = [], overview, chromeCache, W, H;
  const chrome = [...document.querySelectorAll("header,nav,aside,footer,#stage,#story-nav")];
  const dimensions = new Map();
  function measureSlot(sl) {
    const { el } = sl;
    el.hidden = false;
    el.style.minWidth = "";
    sl.w = Math.ceil(parseFloat(getComputedStyle(el).width));
    el.style.minWidth = sl.w + "px";
    sl.h = el.offsetHeight;
    el.hidden = !sl.on;
  }
  function measure() {
    dimensions.clear();
    const frame = layer.getBoundingClientRect();
    ({ width: W, height: H } = frame);
    chromeCache = chrome
      .map((el) => el.getBoundingClientRect())
      .filter((b) => b.width && b.bottom > frame.top && b.top < frame.bottom)
      .map((b) => ({ x: b.left - frame.left, y: b.top - frame.top, w: b.width, h: b.height }));
    for (const sl of active) measureSlot(sl);
  }
  const candidates = summaryCandidates(nodes);
  const matches = document.querySelector("#matches");
  function fillOverview(sl,n) {
    sl.id = n.i;
    sl.el.title = sl.el.textContent = n.title;
    sl.el.dataset.nodeId = sl.line.dataset.node = n.id;
    sl.el.dataset.mark = marks[kindOf(n)];
    sl.el.style.setProperty("--gem",palette[kindOf(n)]);
    const summary = document.createElement("small");
    summary.textContent = n.caption;
    sl.el.append(summary);
  }
  function placeOverview() {
    const visible = candidates.filter(n=>overview.has(n.id));
    const discs = nodes.filter(n=>overview.has(n.id)).map(n=>screen[n.i]).filter(s=>s.on);
    const boxes = chromeCache.slice(), used = [], titles = new Set();
    function add(n, previous, compact = false) {
      if (titles.has(n.title) || !matches.hidden) return false;
      const sl = previous || slots.find(slot=>!slot.on);
      let size = previous || dimensions.get(n.i);
      if (!size) {
        fillOverview(sl,n);
        measureSlot(sl);
        size = {w:sl.w,h:sl.h};
        dimensions.set(n.i,size);
      }
      const b = beside(screen[n.i],size.w,size.h,W,H,discs,boxes,previous?.position,compact);
      if (!b) return false;
      if (sl.id !== n.i) fillOverview(sl,n);
      if (!previous) sl.el.style.minWidth = size.w + "px";
      Object.assign(sl, { w: size.w, h: size.h, position: b.position });
      used.push(sl);
      titles.add(n.title);
      boxes.push(b);
      show(sl,b,lines);
      return true;
    }
    const kept = new Set();
    for (const sl of active) {
      const n = visible.find(n=>n.i===sl.id);
      if (n && add(n,sl)) kept.add(n.i);
      else { hide(sl); sl.id=null; }
    }
    if (matches.hidden) {
      const picked = summaries(visible,overview,innerWidth,innerHeight,n=>add(n),[...kept]);
      summaries(visible,overview,innerWidth,innerHeight,n=>add(n,null,true),picked);
    }
    active = used;
  }
  const observer = new ResizeObserver(measure);
  for (const el of [layer, ...chrome]) observer.observe(el);
  document.fonts.addEventListener("loadingdone", measure);
  return {
    bind(ids, plan, links) {
      if (overview || plan.overview) {
        for (const sl of slots) {
          hide(sl);
          sl.id = null;
          sl.overview = plan.overview;
          sl.el.className = plan.overview ? "overview" : "";
          delete sl.el.dataset.hop;
        }
        active = [];
      }
      overview = plan.overview && plan.active;
      if (overview) {
        measure();
        return;
      }
      const focus = plan.sel != null;
      protectedIds = focus ? nodes.filter(({ i }) => [0, 1].includes(plan.hop[i])).map(({ i }) => i) : plan.fg.map(({ i }) => i);
      const mobile = innerWidth <= 767;
      const wanted = focus ? ids.slice(0, mobile ? 4 : 14) : ids.slice(0, slots.length);
      if (focus && !mobile) {
        for (const h of [2, 3]) {
          const far = nodes.filter((n) => plan.hop[n.i] === h).sort((a, b) => b.degree - a.degree);
          wanted.push(...far.slice(0, h === 2 ? 6 : 4).map((n) => n.i));
        }
      }
      for (const sl of active)
        if (!wanted.includes(sl.id)) {
          hide(sl);
          sl.id = null;
          sl.el.classList.remove("selected");
        }
      active = wanted.map((id, i) => {
        let sl = slots.find((s) => s.id === id);
        if (!sl) {
          sl = slots.find((s) => s.id == null && s.el.hidden) || slots.find((s) => s.id == null);
          sl.id = id;
          sl.last = -1;
          sl.el.textContent = balanceLabelLines((kindOf(nodes[id]) === "identity" ? "정체성 " : "") + nodes[id].title).join("\n");
          sl.el.title = nodes[id].title;
          sl.el.dataset.nodeId = sl.line.dataset.node = nodes[id].id;
        }
        sl.primary = !focus || i < 7;
        sl.story = !focus;
        sl.selected = focus && i === 0;
        const hop = focus ? plan.hop[id] : 0;
        sl.el.dataset.hop = hop;
        sl.el.classList.toggle("far", hop >= 2);
        const rel = hop === 1 && links.find((e) => e.b === id);
        sl.el.style.setProperty("--gem", palette[kindOf(nodes[id])]);
        const mark = marks[kindOf(nodes[id])];
        sl.el.dataset.mark = rel
          ? { skill_call: "호출", catalog_use: "참조", reference: "연결", hierarchy: "하위" }[rel.type]
          : mark;
        sl.el.classList.toggle("relation", !!rel);
        sl.el.classList.toggle("selected", sl.selected);
        return sl;
      });
      measure();
    },
    place(highlight) {
      if (overview) return placeOverview();
      if (!active.length) return;
      const placed = [],
        discs = [];
      for (const id of protectedIds) {
        const s = screen[id];
        if (!s.on) continue;
        const selected = active[0].selected && active[0].id === id;
        discs.push({ id, x: s.x, y: s.y, r: s.r * (selected ? 2.05 : 1) });
      }
      const center = screen[active[0].id];
      for (const sl of active) {
        const s = screen[sl.id];
        const dx = s.x - center.x,
          dy = s.y - center.y;
        const pref = sl.selected
          ? PREF_SEL
          : Math.abs(dx) > Math.abs(dy) * 0.6
            ? dx > 0
              ? PREF_R
              : PREF_L
            : dy > 0
              ? PREF_D
              : PREF_U;
        const anchor = sl.selected ? { ...s, r: s.r * 2.05 } : s;
        const last = sl.last;
        const b = s.on && placeLabel(sl, anchor, pref, W, H, chromeCache, placed, discs);
        sl.anchorX = s.x;
        sl.anchorY = s.y;
        if (!b) {
          hide(sl);
          continue;
        }
        if (active[0].selected && sl.on && (last !== sl.last || last === -2) && Math.hypot(sl.x - b.x, sl.y - b.y) > 8)
          hide(sl);
        placed.push(b);
        sl.el.classList.toggle("lit", nodes[sl.id].id === highlight);
        show(sl, b, lines);
      }
    },
  };
}
