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
  const g = await loadGraph(async (url) =>
    url === "./data/graph.json" ? Response.json(graph) : Response.error(),
  );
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
    assert.equal(step(s, 3).saved, "96.8");
  }
  for (const query of [{ category: "skill" }, { profile: "b" }, { q: "B" }])
    assert.deepEqual(filter(nodes, query), [nodes[1]]);
});
