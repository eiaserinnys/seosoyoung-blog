import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { layout } from "../../static/me/js/layout.js";
import { step } from "../../static/me/js/presentation.js";

const root = new URL("../../static/me/", import.meta.url);
const graph = JSON.parse(readFileSync(new URL("data/graph.json", root)));
const points = layout(graph);
test("세 축의 분포가 균형을 이룬다", () => {
  const spans = ["x", "y", "z"].map((key) => {
    const values = points.map((p) => p[key]);
    return Math.max(...values) - Math.min(...values);
  });
  const ratio = Math.min(...spans) / Math.max(...spans);
  assert.ok(ratio >= 0.55, "최소/최대 축 비율 " + ratio);
});
test("연결된 문서는 평균 거리가 30% 이상 짧다", () => {
  const pair = (a, b) => [a, b].sort().join(":");
  const links = new Set(graph.edges.map((e) => pair(e.source, e.target)));
  const distances = [[], []];
  points.forEach((a, i) => {
    for (let j = 0; j < i; j++) {
      const b = points[j];
      const linked = links.has(pair(graph.nodes[i].id, graph.nodes[j].id));
      distances[+linked].push(Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z));
    }
  });
  const [far, near] = distances.map((ds) => ds.reduce((a, b) => a + b, 0) / ds.length);
  assert.ok(near < far * 0.7, near + " / " + far);
});
test("시연에는 누적 적재량만 표시한다", () => {
  for (const scenario of graph.presentationScenarios)
    scenario.steps.forEach((s, i) => {
      const model = step(scenario, i);
      assert.equal(model.loaded, "누적 " + s.loadedChars.toLocaleString("ko-KR") + "자");
      assert.doesNotMatch(JSON.stringify(model), /saved|절감|절약/);
    });
  for (const path of ["index.html", "js/main.js"])
    assert.doesNotMatch(readFileSync(new URL(path, root), "utf8"), /절감|절약|#amount/);
});
