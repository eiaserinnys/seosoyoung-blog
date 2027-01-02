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
  assert.ok(Math.min(...spans) >= 200, spans.join(", "));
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
      const d = Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
      assert.ok(d >= (a.size + b.size) * 1.5 + 2);
      distances[+linked].push(d);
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

test("조감 전경에는 연결이 많은 허브 8개만 둔다", async () => {
  const { overviewHubs } = await import("../../static/me/js/layout.js");
  const hubs = overviewHubs(graph.nodes);
  assert.equal(hubs.size, 8);
  const degrees = graph.nodes.map((n) => n.degree).sort((a, b) => b - a);
  assert.deepEqual(
    graph.nodes
      .filter((n) => hubs.has(n.id))
      .map((n) => n.degree)
      .sort((a, b) => b - a),
    degrees.slice(0, 8),
  );
});
test("누적 점등을 유지하며 탐색, 후보, 선택 순서로 강조한다", async () => {
  const { cue } = await import("../../static/me/js/presentation.js");
  for (const scenario of graph.presentationScenarios) {
    const stages = scenario.steps.map((_, i) => step(scenario, i));
    for (const [i, s] of stages.entries()) {
      if (i) assert.ok(stages[i - 1].activeNodeIds.every((id) => s.activeNodeIds.includes(id)));
    }
    const s = stages[1];
    s.candidates = ["one", "two"];
    assert.deepEqual(
      [0, 0.95, 1.1, 3].map((t) => cue(s, t)),
      [s.search[0], "one", "two", s.search[1]],
    );
    assert.equal(graph.nodes.find((n) => n.id === s.search[0]).slug, "find-skill");
  }
});
test("첫 입력에서 소리를 열고 옵시디언 음색, 음량과 음소거를 반영한다", async () => {
  const { kalimba } = await import("../../static/me/js/sound.js");
  let starts = 0;
  let built = 0,
    tones = 0;
  const param = {
    cancelScheduledValues() {},
    setValueAtTime() {},
    linearRampToValueAtTime() {},
    exponentialRampToValueAtTime() {},
  };
  const node = () => ({
    connect(dest) {
      return dest;
    },
    start() {},
    stop() {},
    ...Object.fromEntries(
      "gain threshold knee ratio attack release frequency delayTime Q pan".split(" ").map((k) => [k, param]),
    ),
  });
  const audio = kalimba(() => ({
    state: "suspended",
    sampleRate: 8000,
    currentTime: 0,
    createDynamicsCompressor() {
      built++;
      return node();
    },
    createBuffer: () => ({ getChannelData: () => new Float32Array(8) }),
    createGain: node,
    createBiquadFilter: node,
    createDelay: node,
    createStereoPanner: node,
    createConvolver: node,
    createBufferSource: node,
    createOscillator() {
      tones++;
      return node();
    },
    async resume() {
      starts++;
      await Promise.resolve();
      this.state = "running";
    },
  }));
  assert.equal(starts, 0);
  const first = audio.unlockSound();
  audio.previewVolume();
  await first;
  await audio.unlockSound();
  assert.equal(built, 1);
  assert.ok(tones > 0);
  assert.equal(starts, 1);
  assert.equal(audio.volume, 0.3);
  assert.equal(audio.timbre.lp, 2600);
  assert.equal(audio.timbre.wet, 0.55);
  audio.setVolume(0.6);
  audio.setSound(false);
  assert.equal(audio.gain, 0);
  audio.setSound(true);
  assert.equal(audio.volume, 0.6);
  assert.ok(audio.gain > 0);
});
test("선택과 해제는 720ms 동안 위치와 크기와 초점을 함께 보간한다", async () => {
  const { startMorph } = await import("../../static/me/js/transition.js");
  const pos = new Float32Array([0, 0, 0]),
    size = new Float32Array([1]),
    coc = new Float32Array([1]),
    overview = { mix: 1 };
  for (const focus of [true, false]) {
    const step = startMorph(100, 720, pos, size, coc, overview, {
      pos: [focus ? 8 : 0, 0, 0],
      size: [focus ? 9 : 1],
      coc: [focus ? 0 : 1],
      mix: focus ? 0 : 1,
    });
    step(100);
    assert.equal(pos[0], focus ? 0 : 8);
    step(460);
    assert.deepEqual([pos[0], size[0], coc[0], overview.mix], focus ? [7, 8, 0.125, 0.125] : [1, 2, 0.875, 0.875]);
    step(820);
    assert.equal(pos[0], focus ? 8 : 0);
  }
});
test("이름표는 경계에서 호흡해도 직전 앵커를 유지한다", async () => {
  const { placeLabel } = await import("../../static/me/js/labels.js");
  const slot = { w: 96, h: 24, last: 1, on: true };
  let prev;
  for (let i = 0; i < 90; i++) {
    const box = placeLabel(slot, { x: 190 + Math.sin(i * 0.4), y: 120, r: 10 }, [0, 1], 390, 300, [], [], []);
    assert.equal(slot.last, 1);
    if (prev) assert.ok(Math.abs(box.x - prev.x) <= 1);
    prev = box;
  }
});

test("시연 선택과 Escape 두 번", async () => {
  const { navigate } = await import("../../static/me/js/presentation.js");
  const stage = step(graph.presentationScenarios[0], 1);
  const selected = stage.search[0];
  const opened = navigate({stage}, selected);
  assert.deepEqual(opened, {stage, selected});
  const closed = navigate(opened);
  assert.deepEqual(closed, {stage, selected: null});
  assert.deepEqual(navigate(closed), {stage: null, selected: null});
});
test("원본 셰이더 30개 포함 세 파일 일치", async () => {
  const { createHash } = await import("node:crypto");
  assert.deepEqual(["shaders","effects","atmosphere"].map(name =>
    createHash("sha256").update(readFileSync(new URL("js/"+name+".js",root))).digest("hex")), [
    "8c57a9071e7f4edb16a6ff2422004deca7f527588a71c0f0f458f4f1ba9afb14",
    "90c6e2ccca93f5b4574f1d87dcbea3440fd3894cb470ccfab36276a7da7431e3",
    "a2917b225602e4036d7584c1f69586a1605b1ecc4e15d05d55eb5e196a9a6c5a",
  ]);
});

async function resolveThree() {
  const { registerHooks } = await import("node:module");
  return registerHooks({ resolve(id, context, next) {
    return next(id === "three" ? new URL("vendor/three.js", root).href : id, context);
  } });
}
test("정체성 별은 여섯 꼭짓점과 옅은 유리 광택을 유지한다", async () => {
  const hooks = await resolveThree();
  try {
    const { makeIdentityCrystal, styleIdentity } = await import("../../static/me/js/crystal.js");
    const { OBSIDIAN } = await import("../../static/me/js/looks.js");
    const { Color } = await import("../../static/me/vendor/three.js");
    const geometry = makeIdentityCrystal();
    geometry.computeBoundingSphere();
    const radius = geometry.boundingSphere.radius;
    assert.ok(radius < 1.95 && radius > 1, "정체성 반경 " + radius);
    const p = geometry.attributes.position;
    const tips = new Set();
    for (let i = 0; i < p.count; i++) {
      if (Math.hypot(p.getX(i), p.getZ(i)) > .7) tips.add([p.getX(i), p.getZ(i)].map(v => Math.round(v * 1000)).join());
    }
    assert.equal(tips.size, 6);
    const u = Object.fromEntries(["uTint", "uCore", "uEdgeCol", "uCoreR", "uCoreGain", "uEdge", "uBody", "uEnv", "uGlint"]
      .map(key => [key, { value: new Color() }]));
    styleIdentity(u, OBSIDIAN, false, true);
    assert.ok(u.uEnv.value >= .85 && u.uGlint.value >= .8 && u.uEdge.value <= .38 && u.uBody.value <= .12);
    const { r, g, b } = new Color(OBSIDIAN.cores[5]);
    assert.ok(r > g && g > b && b > .27);
  } finally {
    hooks.deregister();
  }
});

test("시연 첫 서랍에서 선택한 별의 이름표 대상과 중앙 보석이 일치하고 기존 허브와 떨어진다", async () => {
  const hooks = await resolveThree();
  try {
    const { show } = await import("../../static/me/js/show.js");
    const fresh = ["hub", "star", "other"];
    const nodes = fresh.map(id => ({ id, category: "rule", subcategory: id === "star" ? "seosoyoung" : "common" }));
    const stage = { id: "boot", start: 0, activeNodeIds: fresh, fresh, search: [], activeEdges: [] };
    const index = new Map(fresh.map((id, i) => [id, i]));
    const meshes = nodes.map((_, i) => ({ userData: { i }, material: { uniforms: { uCoreGain: {}, uCoreR: {} } } }));
    const story = show(stage, { nodes }, index, nodes.map(() => ({ size: 2, radius: 1 })), { select() {} }, "star");
    const pos = [], size = [];
    story.frame(4000, meshes, [], pos, [], size, true);
    assert.equal(story.highlight, "star");
    assert.deepEqual(pos.slice(3, 6), [0, 0, 22]);
    const gap = Math.hypot(pos[0] - pos[3], pos[1] - pos[4]);
    assert.ok(gap > size[0] + size[1], "선택한 별과 허브의 화면 평면 거리 " + gap);
  } finally {
    hooks.deregister();
  }
});

import { createHash } from "node:crypto";
test("포커스 라인은 원본 셰이더와 공유 유니폼, 혼합 설정을 유지한다", async () => {
  for (const [file, hash] of Object.entries({
    shaders: "8c57a9071e7f4edb16a6ff2422004deca7f527588a71c0f0f458f4f1ba9afb14",
    effects: "90c6e2ccca93f5b4574f1d87dcbea3440fd3894cb470ccfab36276a7da7431e3",
    atmosphere: "a2917b225602e4036d7584c1f69586a1605b1ecc4e15d05d55eb5e196a9a6c5a",
  })) assert.equal(createHash("sha256").update(readFileSync(new URL('js/'+file+'.js',root))).digest("hex"),hash);
  const hooks = await resolveThree();
  try {
    const { createFocusLineMaterial } = await import("../../static/me/js/focus-lines.js");
    const { ShaderMaterial, CustomBlending, OneFactor } = await import("../../static/me/vendor/three.js");
    const keys = "tDepth tCoc uRes uNear uFar uDpr uTime uFocus uPulse uLight uDual uRayCol uRaySpark uGlow uRaySrc uRayTilt uRayTime uAspect uRaySoft".split(" ");
    const base = new ShaderMaterial({ blending: CustomBlending, blendSrc: OneFactor,
      uniforms: Object.fromEntries(keys.map(k=>[k,{value:0}])) });
    const mat = createFocusLineMaterial(base);
    for (const k of keys) assert.equal(mat.uniforms[k],base.uniforms[k]);
    assert.equal(mat.blending,CustomBlending);
    assert.equal(mat.blendSrc,OneFactor);
    assert.equal(mat.uniforms.uReduced.value,0);
  } finally { hooks.deregister(); }
});
test("조감 호버 진입과 이탈은 선과 배경을 각자의 속도로 바꾼다", async () => {
  const hooks = await resolveThree();
  try {
    const { animateLines } = await import("../../static/me/js/connections.js");
    const plan = {overview:true};
    const lines = [0,2].map(a=>({a,fade:1,b:a+1,baseWidth:1,baseAlpha:.2,phase:.5}));
    const [line,bg] = lines;
    const fast = { ...line, fade:.5 }, fastBg = { ...bg, fade:.5 };
    lines.push(fast,fastBg);
    const frame = (hover,t,reduced=false)=>{
      animateLines(lines,plan,hover,t,reduced);
      assert.ok(lines.every(l=>l.reveal===1));
    };
    const state = ()=>[line.kind,line.alpha,line.width,line.boost,line.energy,bg.alpha];
    const rest = [0,.2,1,0,0,.2];
    const lit = [1,.72,1.85,1,1,.2*.35];
    function midpoint() {
      assert.equal(line.kind,1);
      assert.ok(Math.abs(line.alpha-.4275)<1e-9);
      assert.equal(line.width,1.425);
      assert.equal(line.boost,.5);
      assert.equal(line.energy,.5);
      assert.ok(Math.abs(bg.alpha-.135)<1e-9);
    }
    frame(1,0);
    assert.deepEqual(state(),rest);
    frame(1,500);
    assert.deepEqual([fast.energy,fastBg.alpha],[1,.2*.35]);
    midpoint();
    frame(1,1000);
    assert.deepEqual(state(),lit);
    frame(1,1100);
    assert.deepEqual(state(),lit);
    frame(-1,1600);
    assert.deepEqual([fast.energy,fastBg.alpha],[0,.2]);
    midpoint();
    assert.equal(line.dir,-1);
    frame(-1,2100);
    assert.deepEqual(state(),rest);
    frame(1,2100,true);
    assert.deepEqual(state(),lit);
    frame(-1,2100,true);
    assert.deepEqual(state(),rest);
  } finally { hooks.deregister(); }
});
test("노드 전환은 선 전체의 표시와 방향을 유지하며 교차한다", async () => {
  const hooks = await resolveThree();
  try {
    const { animateLines } = await import("../../static/me/js/connections.js");
    const plan = {overview:true};
    const lines = [0,2].map(a=>({a,fade:a ? 1 : .5,b:a+1,baseWidth:1,baseAlpha:.2,phase:.5}));
    animateLines(lines,plan,1,0,false);
    animateLines(lines,plan,1,1000,false);
    const state = ()=>lines.map(l=>[l.alpha,l.width,l.boost,l.energy]);
    const start = state();
    animateLines(lines,plan,2,1000,false);
    animateLines(lines,plan,2,1250,false);
    assert.ok(lines.every(l=>l.reveal===1));
    assert.equal(lines[0].dir,-1);
    assert.deepEqual(lines.map(l=>l.energy),[.5,.15625]);
    assert.equal(lines[1].dir,1);
    const mid = state();
    animateLines(lines,plan,2,2000,false);
    assert.ok(lines.every(l=>l.reveal===1));
    const end = state();
    assert.deepEqual(end,[start[1],start[0]]);
    for (const [i,values] of mid.entries()) {
      assert.ok(values.every((v,k)=>start[1][k]<v && v<start[0][k]));
      assert.equal(lines[i].kind,i);
    }
  } finally { hooks.deregister(); }
});
test("포커스 이웃 강조는 양방향으로 선마다 다른 속도로 바뀐다", async () => {
  const hooks = await resolveThree();
  try {
    const { animateLines } = await import("../../static/me/js/connections.js");
    const plan = {overview:false,sel:0};
    for (const fade of [.5,1]) {
      const line = {a:0,b:1,kind:1,phase:.5,fade};
      for (const [t,hover,boost] of [[0,-1,.4],[500,1,.7],[1000,1,1],[1500,-1,.7],[2000,-1,.4]]) {
        animateLines([line],plan,hover,t*fade,false);
        assert.ok(Math.abs(line.boost-boost)<1e-9);
        assert.equal(line.energy,1);
      }
      animateLines([line],plan,1,2000,true);
      assert.equal(line.boost,1);
      animateLines([line],plan,-1,2000,true);
      assert.equal(line.boost,.4);
    }
  } finally { hooks.deregister(); }
});
test("전체와 필터 조감에서 호버한 이웃만 점화하고 복원한다", async () => {
  const hooks = await resolveThree();
  try {
    const { connections, animateLines } = await import("../../static/me/js/connections.js");
    const { Quaternion } = await import("../../static/me/vendor/three.js");
    const nodes = ["a","b","c","d"].map((id,i)=>({id,i,category:"skill"}));
    const idx = new Map(nodes.map(n=>[n.id,n.i]));
    const edges = ["ab","bc","ac","bd"].map(([source,target])=>({source,target}));
    const hash = (i,salt)=>((i*7+salt)%16)/16;
    const fades = ()=>connections(edges,[],idx,new Quaternion(),1,nodes,{overview:true,fg:[]},hash).map(l=>l.fade);
    const times = fades();
    assert.deepEqual(times,fades());
    assert.ok(times.every(t=>t>=.5 && t<=1));
    assert.equal(new Set(times).size,edges.length);
    assert.ok(Math.min(...times)<.75 && Math.max(...times)>.75);
    for (const filtered of [false,true]) {
      const plan = {overview:true,filtered,active:new Set("abc"),fg:nodes.slice(0,2)};
      const lines = connections(edges,[],idx,new Quaternion(),1,nodes,plan,()=>.2);
      animateLines(lines,plan,1,0,false);
      animateLines(lines,plan,1,1000,false);
      assert.ok(lines.every(l=>l.reveal===1));
      assert.deepEqual(lines.filter(l=>l.kind && l.boost>0).map(l=>l.dir),filtered?[-1,1]:[-1,1,1]);
      animateLines(lines,plan,-1,2000,false);
      assert.ok(lines.every(l=>!l.kind && !l.boost));
    }
  } finally { hooks.deregister(); }
});
test("선택 전환 때 발사하고 동작 줄이기에서는 즉시 완성한다", async () => {
  const hooks = await resolveThree();
  try {
    const { animateLines } = await import("../../static/me/js/connections.js");
    const lines = [{a:0,b:1,kind:1,phase:.4}];
    for (const reduced of [false,true]) {
      const plan = {overview:false,sel:0};
      animateLines(lines,plan,-1,100,reduced);
      assert.equal(lines[0].reveal===1,reduced);
      animateLines(lines,plan,-1,250,reduced);
      assert.ok(reduced ? lines[0].reveal===1 : lines[0].reveal>0 && lines[0].reveal<1);
      animateLines(lines,plan,-1,520,reduced);
      assert.equal(lines[0].reveal,1);
    }
  } finally { hooks.deregister(); }
});
test("시연 선은 기본 1배와 지정한 픽셀 배율을 따른다", async () => {
  const hooks = await resolveThree();
  try {
    const { show } = await import("../../static/me/js/show.js");
    const nodes = [{id:"a"},{id:"b"}], ids = ["a","b"];
    const story = show({id:"boot",activeNodeIds:ids,fresh:ids,search:[],activeEdges:[]},
      {nodes},new Map([["a",0],["b",1]]),nodes.map(()=>({size:2,radius:1})),{select(){}});
    const lines = [{a:0,b:1}];
    story.frame(4000,[],lines,[],[],[],true);
    assert.equal(lines[0].width,1.2);
    story.frame(4000,[],lines,[],[],[],true,-1,2);
    assert.equal(lines[0].width,2.4);
  } finally { hooks.deregister(); }
});
test("조감 이름표는 폭과 필터에 맞춰 종류를 나누고 요약을 정리한다", async () => {
  const { summaries, cleanSummary } = await import("../../static/me/js/labels.js");
  const nodes = graph.nodes.map((n,i)=>({...n,i}));
  const { kindOf } = await import("../../static/me/js/data.js");
  for (const [w,h,count] of [[1440,900,4],[1024,768,3],[844,390,2],[390,844,2],[360,800,2]]) {
    const ids = summaries(nodes,new Set(nodes.map(n=>n.id)),w,h);
    assert.equal(ids.length,count);
    assert.equal(new Set(ids.map(i=>kindOf(nodes[i]))).size,count);
    assert.deepEqual(summaries(nodes,new Set([nodes[ids[0]].id]),w,h),[ids[0]]);
  }
  assert.equal(cleanSummary({title:"지도",summary:"# 지도\n## 지도\n **연결**   `확인`"}),"연결 확인");
});
test("조감과 필터의 대표 문구에 URL과 제목 반복이 없고 역할이 앞에 나온다", async () => {
  const { cleanSummary, summaryCandidates, summaries } = await import("../../static/me/js/labels.js");
  const { kindOf } = await import("../../static/me/js/data.js");
  assert.equal(cleanSummary({title:"그림",summary:"# 그림\n묶음 그림: https://example.org/a"}),"");
  const nodes = summaryCandidates(graph.nodes.map((n,i)=>({...n,i})));
  for (const n of nodes) {
    assert.doesNotMatch(n.caption,/https?:\/\//i);
    assert.notEqual(n.caption,n.title);
  }
  for (const [title,role] of [["writer",/글쓰기/],["seosoyoung",/개발 지원/],["html-make",/HTML.*제작/]]) {
    assert.match(nodes.find(n=>n.title===title).caption.slice(0,26),role);
  }
  for (const width of [1440,1280,1240,1100,1024,844,834,768,600,390,360]) {
    for (const kind of [null,"skill","rule","catalog","identity"]) {
      const active = new Set(nodes.filter(n=>!kind || kindOf(n)===kind).map(n=>n.id));
      const titles = new Set();
      const ids = summaries(nodes,active,width,width===844?390:800,n=>titles.add(n.title));
      assert.equal(ids.length,titles.size);
      assert.ok(ids.length>0);
    }
  }
});

test("규칙 색인 여섯 장은 적용 조건이나 담당 역할을 설명한다", async () => {
  const { summaryCandidates } = await import("../../static/me/js/labels.js");
  const indexes = graph.nodes.filter(n => /^docs\/rules\/.+\/index\.md$/.test(n.markdownPath));
  assert.equal(indexes.length, 6);
  assert.deepEqual(Object.fromEntries(summaryCandidates(indexes).map(n => [n.title, n.caption])), {
    "rules-scoped": "노드, OS, 백엔드 조건부 규칙 보관소.",
    "codex-specific": "코덱스 백엔드로 도는 세션에만 주입되는 규칙 모음.",
    "rules-extra": "조건부 규칙: 해당 상황에 진입하면 읽는다",
    coding: "코딩 실행 에이전트 규칙 정본이다.",
    writer: "작가 서소영은 서소영의 글쓰기 전문 에이전트다.",
    seosoyoung: "서소영은 다양한 개발 지원 업무를 처리하는 에이전트입니다.",
  });
});
