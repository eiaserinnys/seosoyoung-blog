import * as THREE from "three";
export function fibers({lineMesh,livePos,depthOf,camera,size,NODES,LESSON,S}){
const LB = { cap: 0, n: 0, A: null, B: null, side: null, end: null, col: null, w: null, dash: null, s: null, fib: null, mode: null };
function lineReserve(segs) {
  if (segs <= LB.cap) return;
  LB.cap = Math.max(segs, LB.cap * 2, 256);
  const v = LB.cap * 4;
  LB.A = new Float32Array(v * 3); LB.B = new Float32Array(v * 3);
  LB.side = new Float32Array(v); LB.end = new Float32Array(v);
  LB.col = new Float32Array(v * 4); LB.w = new Float32Array(v); LB.dash = new Float32Array(v);
  LB.s = new Float32Array(v * 2); LB.fib = new Float32Array(v * 4); LB.mode = new Float32Array(v * 2);
  LB.fx = new Float32Array(v * 4);
  const idx = new Uint32Array(LB.cap * 6);
  for (let s = 0; s < LB.cap; s++) {
    const b = s * 4;
    idx.set([b, b + 1, b + 2, b + 2, b + 1, b + 3], s * 6);
    LB.side.set([-1, 1, -1, 1], b);
    LB.end.set([0, 0, 1, 1], b);
  }
  const g = new THREE.BufferGeometry();
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.setAttribute('position', new THREE.BufferAttribute(LB.A, 3));
  g.setAttribute('aA', new THREE.BufferAttribute(LB.A, 3).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute('aB', new THREE.BufferAttribute(LB.B, 3).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute('aSide', new THREE.BufferAttribute(LB.side, 1));
  g.setAttribute('aEnd', new THREE.BufferAttribute(LB.end, 1));
  g.setAttribute('aCol', new THREE.BufferAttribute(LB.col, 4).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute('aW', new THREE.BufferAttribute(LB.w, 1).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute('aDash', new THREE.BufferAttribute(LB.dash, 1).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute('aS', new THREE.BufferAttribute(LB.s, 2).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute('aFib', new THREE.BufferAttribute(LB.fib, 4).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute('aMode', new THREE.BufferAttribute(LB.mode, 2).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute('aFx', new THREE.BufferAttribute(LB.fx, 4).setUsage(THREE.DynamicDrawUsage));
  lineMesh.geometry.dispose();
  lineMesh.geometry = g;
}
const PLAIN = { sA: 0, sB: 0, len: 0, ra: 0, rb: 0, phase: 0, kind: 0, dir: 1 };
function linePush(a, b, color, alpha, width, dash, f = PLAIN) {
  const s = LB.n++;
  for (let v = 0; v < 4; v++) {
    const o = (s * 4 + v);
    const o3 = o * 3, o4 = o * 4;
    LB.A[o3] = a[0]; LB.A[o3 + 1] = a[1]; LB.A[o3 + 2] = a[2];
    LB.B[o3] = b[0]; LB.B[o3 + 1] = b[1]; LB.B[o3 + 2] = b[2];
    LB.col[o4] = color.r; LB.col[o4 + 1] = color.g; LB.col[o4 + 2] = color.b; LB.col[o4 + 3] = alpha;
    LB.fx[o4] = f.reveal; LB.fx[o4+1] = f.boost;
    LB.fx[o4+2] = f.dir; LB.fx[o4+3] = f.phase;
    LB.w[o] = width;
    LB.dash[o] = dash ? 1 : 0;
    LB.s[o * 2] = f.sA; LB.s[o * 2 + 1] = f.sB;
    LB.fib[o * 4] = f.len; LB.fib[o * 4 + 1] = f.ra; LB.fib[o * 4 + 2] = f.rb; LB.fib[o * 4 + 3] = f.phase;
    LB.mode[o * 2] = f.kind; LB.mode[o * 2 + 1] = f.energy ?? (f.kind ? 1 : 0);
  }
}
const _a = [0, 0, 0], _b = [0, 0, 0], _s = [0, 0, 0];
const P3 = (i, out) => { out[0] = livePos[i * 3]; out[1] = livePos[i * 3 + 1]; out[2] = livePos[i * 3 + 2]; return out; };
const SEG_N = 16;
let lineTopo = [];
const _pts = Array.from({ length: SEG_N + 1 }, () => [0, 0, 0]);
const _arc = new Float32Array(SEG_N + 1);
const _lf = { sA: 0, sB: 0, len: 0, ra: 0, rb: 0, phase: 0, kind: 0, dir: 1 };
const _ab = new THREE.Vector3(), _nrm = new THREE.Vector3();
const _mid = [0, 0, 0], _ctl = [0, 0, 0];
const LINE_ATTRS = ['aA', 'aB', 'aCol', 'aW', 'aDash', 'aS', 'aFib', 'aMode', 'aFx'];
const nodeR = (i) => size[i] * (NODES[i].k === LESSON ? 1.25 : 1);
function writeLines() {
  const P = S.plan;
  LB.n = 0;
  const near = camera.near + 2;
  for (let ti = 0; ti < lineTopo.length; ti++) {
    const t = lineTopo[ti];
    const a = t.a, b = t.b;
    if (depthOf[a] < near || depthOf[b] < near) continue;
    const pa = P3(a, _a), pb = P3(b, _b);
    _lf.reveal = t.reveal; _lf.boost = t.boost;
    _lf.energy = t.energy;
    _lf.kind = t.warm && t.kind ? 3 : t.kind; _lf.dir = t.dir; _lf.phase = t.phase; _lf.ra = nodeR(a); _lf.rb = nodeR(b);
    _ab.set(pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]);
    const len = _ab.length();
    if (!t.bend) {
      _lf.sA = 0; _lf.sB = len; _lf.len = len;
      linePush(pa, pb, t.color, t.alpha, t.width, t.dash, _lf);
      continue;
    }
    const mid = _mid;
    mid[0] = (pa[0] + pb[0]) / 2; mid[1] = (pa[1] + pb[1]) / 2; mid[2] = (pa[2] + pb[2]) / 2;
    if (t.curve === 'away' && P.sel != null) {
      const sel = P3(P.sel, _s);
      _nrm.set(mid[0] - sel[0], mid[1] - sel[1], mid[2] - sel[2]);
    } else {
      _nrm.crossVectors(_ab, t.back).multiplyScalar(t.sgn).addScaledVector(t.back, t.lift * 0.8 * len);
    }
    const nl = (_nrm.length() || 1) / (len * t.bend);
    const c = _ctl;
    c[0] = mid[0] + _nrm.x / nl; c[1] = mid[1] + _nrm.y / nl; c[2] = mid[2] + _nrm.z / nl;
    _arc[0] = 0;
    for (let k = 0; k <= SEG_N; k++) {
      const u = k / SEG_N, q = _pts[k];
      for (let m = 0; m < 3; m++) q[m] = (1 - u) * (1 - u) * pa[m] + 2 * (1 - u) * u * c[m] + u * u * pb[m];
      if (k) _arc[k] = _arc[k - 1] + Math.hypot(q[0] - _pts[k - 1][0], q[1] - _pts[k - 1][1], q[2] - _pts[k - 1][2]);
    }
    _lf.len = _arc[SEG_N];
    for (let k = 1; k <= SEG_N; k++) {
      _lf.sA = _arc[k - 1]; _lf.sB = _arc[k];
      linePush(_pts[k - 1], _pts[k], t.color, t.alpha, t.width, t.dash, _lf);
    }
  }
  lineMesh.geometry.setDrawRange(0, LB.n * 6);
  for (let k = 0; k < LINE_ATTRS.length; k++) lineMesh.geometry.getAttribute(LINE_ATTRS[k]).needsUpdate = true;
}
return {writeLines, setLines(lines){lineTopo=lines;lineReserve(Math.max(1,lines.length*SEG_N))}}}