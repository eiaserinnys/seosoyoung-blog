import { readFileSync, readdirSync } from "node:fs";
import test from "node:test";
import assert from "node:assert/strict";
import { loadGraph, body, filter } from "../static/me/js/data.js";
import { layout } from "../static/me/js/layout.js";
import { markdown } from "../static/me/js/markdown.js";
import { step } from "../static/me/js/presentation.js";
const rawUrl = "https://example.org/%ED%95%9C.md";
const nodes = ["a", "b", "c"].map((id, i) => ({
  id,
  title: id,
  degree: i,
  profiles: [id],
  category: ["rule", "skill", "catalog"][i],
  markdownPath: i ? "x/" + id + ".md" : "x/한.md",
  rawUrl,
  githubUrl: rawUrl,
}));
const presentationScenarios = ["digest-post", "seosoyoung-shorts"].map((id) => ({
  id,
  steps: ["boot", "search", "dynamic_load", "chain_expand"].map((id) => ({
    id,
    loadedChars: 32,
    totalPublicChars: 1000,
    activeNodeIds: ["a"],
    activeEdges: [],
  })),
}));
const graph = { schemaVersion: "1.1", nodes, edges: [], presentationScenarios };
test("snapshot and raw path", async () => {
  const g = await loadGraph(async (url) => (url === "./data/graph.json" ? Response.json(graph) : Response.error()));
  assert.equal(g.byId.get("a").title, "a");
  assert.equal(await body(nodes[0], async (url) => new Response(url)), rawUrl);
});
test("layout", () => {
  const p = layout(graph);
  assert.deepEqual(p, layout(graph));
  assert.ok(p.every((n) => [n.x, n.y, n.z].every(Number.isFinite)));
  assert.ok(p[2].size > p[0].size);
});
test("markdown", () => {
  const html = markdown(
    "---\nsecret\n---\n<script>\n\n|a|b|\n|---|---|\n|1|2|\n\n- [한](./%ED%95%9C.md)\n\n```\nx\n```",
    nodes[1],
    nodes,
  );
  assert.doesNotMatch(html, /secret|<script>/);
  for (const token of ["&lt;script&gt;", "<table", "<pre", "<li", 'data-node="a"'])
    assert.ok(html.includes(token), token);
});
test("steps and filters", () => {
  for (const s of presentationScenarios) {
    assert.deepEqual(
      s.steps.map((_, i) => step(s, i).id),
      ["boot", "search", "dynamic_load", "chain_expand"],
    );
    assert.equal(step(s, 3).loaded, "누적 32자");
    assert.ok(!("saved" in step(s, 3)));
  }
  for (const query of [{ category: "skill" }, { profile: "b" }, { q: "B" }])
    assert.deepEqual(filter(nodes, query), [nodes[1]]);
});
test("검색은 제목 일치, 시작, 포함, 본문 순으로 정렬한다", () => {
  const docs = ["other", "my-digest", "digest-post", "digest"].map((title) => ({ title, summary: "digest" }));
  assert.deepEqual(filter(docs, { q: " DIGEST " }), docs.toReversed());
});

test("첫 제목만 중복 제거하고 문장 링크, 표와 강조를 보존한다", () => {
  const html = markdown("# b\n\n앞 **강조** [참고](./c.md) 뒤\n\n|항목|\n|---|\n|내용|\n\n# 다음", nodes[1], nodes);
  assert.doesNotMatch(html, /<h1>b<\/h1>/);
  assert.match(html, /<p>앞 <strong>강조<\/strong> <a [^>]*data-node="c"[^>]*>참고<\/a> 뒤<\/p>/);
  assert.match(html, /<table>/);
  assert.match(html, /<h1>다음<\/h1>/);
});

test("라이브 뷰어 명칭, 저장소와 소리 조절", () => {
  const root = new URL("../static/me/", import.meta.url);
  const html = readFileSync(new URL("index.html", root), "utf8");
  for (const path of readdirSync(root, { recursive: true })) {
    if (!path.startsWith("vendor/") && /[.](html|css|js|json)$/.test(path))
      assert.ok(!readFileSync(new URL(path, root), "utf8").includes("보석"), path);
  }
  assert.match(html, /라이브 뷰어/);
  const repo = html.match(/<a [^>]*href="https:\/\/github.com\/eiaserinnys\/seosoyoung"[^>]*>/)?.[0];
  assert.match(repo, /target="_blank"/);
  assert.match(repo, /rel="noopener noreferrer"/);
  assert.match(html, /<button [^>]*id="sound"/);
  assert.match(html, /<input [^>]*id="volume"[^>]*type="range"/);
});

test("Index 단일 화면에는 테마 선택기가 없다", () => {
  const html = readFileSync(new URL("../static/me/index.html", import.meta.url), "utf8");
  assert.doesNotMatch(html, /id="theme"|data-theme=/);
});
test("Index 색상과 직각 모서리를 사용한다", () => {
  const css = ["styles", "map"]
    .map((name) => readFileSync(new URL("../static/me/" + name + ".css", import.meta.url), "utf8"))
    .join("\n");
  assert.ok(/--bg:\s*#0c0d0c/i.test(css));
  assert.match(css, /--zero:\s*0px/);
  for (const [, radius] of css.matchAll(/border-radius:\s*([^;]+)/g)) assert.match(radius, /^(0(px)?|var\(--zero\))$/);
});

test("정체성 다섯 문서도 규칙 필터에 남는다", async () => {
  const { isIdentityNode } = await import("../static/me/js/data.js");
  const { nodes } = JSON.parse(readFileSync(new URL("../static/me/data/graph.json", import.meta.url)));
  const rules = filter(nodes, { category: "rule" });
  assert.equal(rules.length, 55);
  const identities = filter(nodes, { category: "identity" });
  assert.equal(identities.length, 5);
  assert.deepEqual(identities, rules.filter(isIdentityNode));
  assert.deepEqual(identities.map(n => n.markdownPath.split("rules/").at(-1)).sort(),
    ["seosoyoung/general.md", "seosoyoung/index.md", "seosoyoung/response-general.md", "writer/general.md", "writer/index.md"]);
});

test("공유 카드 PNG와 Open Graph, Twitter 메타데이터", () => {
  const root = new URL("../static/me/", import.meta.url);
  const png = readFileSync(new URL("og.png", root));
  assert.equal(png.subarray(0, 8).toString("hex"), "89504e470d0a1a0a");
  assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)], [1200, 630]);
  const html = readFileSync(new URL("index.html", root), "utf8");
  assert.doesNotMatch(html, /보석/);
  const url = html.match(/<link rel="canonical" href="(https:[^"]+\/me\/)"/)?.[1];
  assert.ok(url);
  const meta = Object.fromEntries([...html.matchAll(/<meta (?:property|name)="([^"]+)" content="([^"]+)"/g)]
    .map(([, key, value]) => [key, value]));
  for (const key of ["description", "og:site_name", "og:title", "og:image:alt", "twitter:site"]) assert.ok(meta[key], key);
  for (const [key, value] of Object.entries({
    "theme-color": "#0c0d0c", "og:url": url, "og:type": "website", "og:locale": "ko_KR",
    "og:description": meta.description, "og:image": url + "og.png", "og:image:type": "image/png",
    "og:image:width": "1200", "og:image:height": "630", "twitter:card": "summary_large_image",
    "twitter:title": meta["og:title"], "twitter:description": meta.description,
    "twitter:image": meta["og:image"], "twitter:image:alt": meta["og:image:alt"],
  })) assert.equal(meta[key], value, key);
});

test("로드 방식 선택지마다 실제 문서가 있다", async () => {
  const { modes } = await import("../static/me/js/data.js");
  const { nodes } = JSON.parse(readFileSync(new URL("../static/me/data/graph.json", import.meta.url)));
  assert.deepEqual(new Set(Object.keys(modes)), new Set(nodes.map(n => n.loadMode)));
  for (const mode of Object.keys(modes)) assert.ok(filter(nodes, {mode}).length > 0, mode);
});

test("공유 카드 렌더링 문안과 메타 설명에 중간 점이 없다", () => {
  const card = readFileSync(new URL("../static/me/og.png", import.meta.url));
  const offset = card.indexOf("iTXtDescription");
  assert.ok(offset > 4);
  const text = card.toString("utf8", offset + 20, offset + 4 + card.readUInt32BE(offset - 4));
  assert.ok(text?.includes("AGENT SEOSOYOUNG / SKILL GRAPH"));
  assert.match(text, /전체 288개 문서 중 3\.2%만 먼저 읽고\s+필요한 스킬을 찾아 여는 3D 라이브 뷰어/);
  assert.doesNotMatch(text, /[·]|보석/);
  const html = readFileSync(new URL("../static/me/index.html", import.meta.url), "utf8");
  assert.doesNotMatch(html, /<meta [^>]*·/);
  assert.match(html, /필요한 스킬만 동적으로 불러오는 과정/);
});

const snapshot = JSON.parse(readFileSync(new URL("../static/me/data/graph.json", import.meta.url))).nodes;
test("서소영 기본 문서 87개와 전체 검색을 구분한다", () => {
  const fixed = filter(snapshot, { profile: "seosoyoung" });
  assert.equal(fixed.length, 87);
  assert.equal(fixed.filter(n => n.category === "rule").length, 51);
  assert.equal(fixed.filter(n => n.category === "skill").length, 36);
  assert.equal(filter(fixed, { q: "digest-post" }).length, 0);
  assert.equal(filter(snapshot, { q: "digest-post" })[0].title, "digest-post");
});

test("프로필 밖 결과 수와 시연 시작 문구", async () => {
  const { fallbackInfo } = await import("../static/me/js/data.js");
  const { stepCaption } = await import("../static/me/js/presentation.js");
  const opts = { profile: "seosoyoung", q: "digest-post" };
  assert.equal(fallbackInfo(snapshot, opts, "서소영").count, filter(snapshot, { q: opts.q }).length);
  assert.equal(fallbackInfo(snapshot, { ...opts, category: "rule" }, "서소영").count, 0);
  for (const [id, expected] of [
    ["digest-post", "기본 스킬에는 블로그 글쓰기 스킬이 없습니다. 필수 규칙만 읽고, 필요한 스킬을 찾을 색인을 켭니다."],
    ["seosoyoung-shorts", "기본 스킬에는 영상 제작 스킬이 없습니다. 필수 규칙만 읽고, 필요한 스킬을 찾을 색인을 켭니다."],
    ["other", "필수 규칙을 먼저 읽고, 필요한 스킬을 찾을 색인을 켭니다."],
  ]) {
    assert.equal(stepCaption(id, 0), expected);
    assert.doesNotMatch(stepCaption(id, 0), /·|보석/);
  }
});

test("전체 결과의 로드 방식에 맞춰 빈 검색을 안내한다", async () => {
  const { fallbackInfo } = await import("../static/me/js/data.js");
  assert.equal(fallbackInfo(snapshot, { profile: "common", category: "identity" }, "공통").message,
    "공통 기본 프로필에는 없습니다. 전체에서 5건을 찾았습니다.");
  assert.equal(fallbackInfo(snapshot, { profile: "seosoyoung", q: "digest-post" }, "서소영").message,
    "서소영 기본 프로필에는 없습니다. 나머지 문서는 요청 시 동적으로 찾아 불러옵니다. 전체에서 5건을 찾았습니다.");
  assert.equal(fallbackInfo(snapshot, { profile: "seosoyoung", q: "없는검색어123" }, "서소영").message,
    "검색 결과가 없습니다.");
});
