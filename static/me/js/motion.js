import * as THREE from "three";
export function motion({NODES,N,E,S,reduceMotion,LU,LV,pos,livePos,liveQ,qNode,hashUnit,approach,LESSON,DIGEST,POST,camera,FACETS,peakK}){
const easeInOutQuint = (t) => (t < 0.5 ? 16 * t ** 5 : 1 - (-2 * t + 2) ** 5 / 2);
const TAU = Math.PI * 2;
const PH = NODES.map((n) => {
  const u = (k) => hashUnit(n.i, 41 + k);
  const basis = new THREE.Quaternion().setFromEuler(new THREE.Euler(u(0) * TAU, u(1) * TAU, u(2) * TAU));
  return {
    dir: [new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1)].map((v) => v.applyQuaternion(basis)),
    f: [0.07 + 0.09 * u(3), 0.08 + 0.1 * u(4), 0.06 + 0.08 * u(5)],
    p: [u(6) * TAU, u(7) * TAU, u(8) * TAU],
    a: [0.35 + 0.55 * u(9), 0.35 + 0.55 * u(10), 0.35 + 0.55 * u(11)],
    fr: [0.06 + 0.08 * u(12), 0.05 + 0.07 * u(13), 0.07 + 0.08 * u(14)],
    pr: [u(15) * TAU, u(16) * TAU, u(17) * TAU],
    fy: 0.11 + 0.09 * u(18),
  };
});
function nodeDrift(i, t, f, amp, out) {
  const h = PH[i];
  let ox = 0, oy = 0, oz = 0;
  for (let k = 0; k < 3; k++) {
    const w = t * h.f[k] * TAU * f;
    const m = (Math.sin(w + h.p[k]) + 0.35 * Math.sin(w * 2.13 + h.p[k] * 1.7)) / 1.35 * h.a[k] * amp;
    const d = h.dir[k];
    ox += d.x * m; oy += d.y * m; oz += d.z * m;
  }
  out[i * 3] = ox; out[i * 3 + 1] = oy; out[i * 3 + 2] = oz;
}
const WOBBLE = [0.08, 0.05, 0.12];
const WOBBLE_SEL = [0.14, 0.09, 0.2];
const liveOff = new Float32Array(N * 3);
const KEY0 = new THREE.Vector3(0.35, 0.85, 0.45).normalize();
const RIMA0 = new THREE.Vector3(-0.82, 0.3, -0.5).normalize();
const RIMB0 = new THREE.Vector3(0.78, -0.15, -0.62).normalize();
const liveActive = () => E.ready && !E.lost && !document.hidden && !reduceMotion.matches;
const _e = new THREE.Euler();
const _qs = new THREE.Quaternion();
const _m4b = new THREE.Matrix4();
const Y_AXIS = new THREE.Vector3(0, 1, 0);
const _wv = new THREE.Vector3();
function wob(out, v, t, a, b, c) {
  return out.copy(v).add(_wv.set(0.06 * Math.sin(a * t), 0.04 * Math.sin(b * t + 1.3), 0.06 * Math.cos(c * t))).normalize().applyQuaternion(LV.rig);
}
function updateRig(t) {
  LV.rigYaw = 0.075 * t;
  LV.rig.setFromEuler(_e.set(0.16 * Math.sin(0.043 * t), LV.rigYaw, 0.06 * Math.sin(0.031 * t), 'YXZ'));
  wob(LU.uKey.value, KEY0, t, 0.37, 0.29, 0.33);
  wob(LU.uRimA.value, RIMA0, t, 0.23, 0.41, 0.19);
  wob(LU.uRimB.value, RIMB0, t, 0.31, 0.17, 0.27);
  _m4b.makeRotationFromQuaternion(LV.rig);
  LU.uEnvRot.value.setFromMatrix4(_m4b).transpose();
}
function updateSpin(dt) {
  if (S.sel !== LV.spinSel) {
    LV.spinSel = S.sel;
    LV.spin = null;
    LV.flash = 0;
    LV.nextSpin = LV.t + 4.5 + 2.5 * Math.random();
  }
  if (S.sel == null || LV.amp < 0.5) { LV.flash = 0; return; }
  if (!LV.spin && LV.t >= LV.nextSpin) {
    LV.spin = { t0: LV.t, dur: 1.2 + 0.2 * Math.random(), turn: Math.PI * 2 * (1 + Math.random()) };

  }
  if (!LV.spin) { LV.flash = 0; LV.spinAngle = LV.spinBase; return; }
  const k = (LV.t - LV.spin.t0) / LV.spin.dur;
  if (k >= 1) {
    LV.spinBase = (LV.spinBase + LV.spin.turn) % (Math.PI * 2);
    LV.spinAngle = LV.spinBase;
    LV.spin = null;
    LV.spins++;
    LV.flash = 0;
    LV.nextSpin = LV.t + 4.5 + 2.5 * Math.random();
    return;
  }
  LV.spinAngle = LV.spinBase + LV.spin.turn * easeInOutQuint(k);
  LV.flash = k < 0.5 ? 16 * k ** 4 : 16 * (1 - k) ** 4;
}
function updateLive(dt) {
  const on = liveActive();
  if (on && !LV.hold) LV.t += dt / 1000;
  LV.amp = reduceMotion.matches ? 0 : approach(LV.amp, on ? 1 : 0, dt / 600);
  updateRig(LV.t);
  updateSpin(dt);
  const t = LV.t, A = LV.amp;
  for (let i = 0; i < N; i++) {
    const h = PH[i];
    const sel = i === S.sel;
    const f = sel ? 2.0 : 1;
    const amp = (sel ? 1.2 : 1) * A;
    nodeDrift(i, t, f, amp, liveOff);
    const ox = liveOff[i * 3], oy = liveOff[i * 3 + 1], oz = liveOff[i * 3 + 2];
    livePos[i * 3] = pos[i * 3] + ox;
    livePos[i * 3 + 1] = pos[i * 3 + 1] + oy;
    livePos[i * 3 + 2] = pos[i * 3 + 2] + oz;
    const wb = sel ? WOBBLE_SEL : WOBBLE;
    const rx = Math.sin(t * h.fr[0] * TAU * f + h.pr[0]) * wb[0] * A;
    const ry = Math.sin(t * h.fr[1] * TAU * f + h.pr[1]) * wb[1] * A;
    const rz = Math.sin(t * h.fr[2] * TAU * f + h.pr[2]) * wb[2] * A;
    liveQ[i].copy(qNode[i]).multiply(_qs.setFromEuler(_e.set(rx, ry, rz)));
    if (sel && LV.spinAngle) liveQ[i].multiply(_qs.setFromAxisAngle(Y_AXIS, LV.spinAngle));
  }
}
const _n = new THREE.Vector3(), _h1 = new THREE.Vector3(), _h2 = new THREE.Vector3(), _tc = new THREE.Vector3();
function glintOf(i) {
  const k = NODES[i].k;
  _tc.set(camera.position.x - livePos[i * 3], camera.position.y - livePos[i * 3 + 1], camera.position.z - livePos[i * 3 + 2]).normalize();
  _h1.copy(LU.uKey.value).add(_tc).normalize();
  _h2.copy(LU.uRimA.value).add(_tc).normalize();
  if (!FACETS[k]) return 0.1 + 0.45 * Math.pow(0.5 + 0.5 * Math.sin(LV.t * (1.1 + PH[i].fy * 4) + PH[i].p[0]), 6);
  let best = 0;
  const facets = FACETS[k];
  for (let q = 0; q < facets.length; q++) {
    _n.copy(facets[q]).applyQuaternion(liveQ[i]);
    best = Math.max(best, Math.pow(Math.max(0, _n.dot(_h1)), 48), 0.6 * Math.pow(Math.max(0, _n.dot(_h2)), 48));
  }
  return best;
}
return {updateLive,glintOf,PH}}