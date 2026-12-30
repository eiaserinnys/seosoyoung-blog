import * as THREE from "three";
export function optics({canvas,camera,renderer,composer,L,S,E,OV,cam,LV,LU,RU,sky,fxPass,bgPass,bloomPass,lensPass,fxaaPass,causticMesh,dustPts,lineMesh,lessonInst,articleInst,bokehInst,fgActive,halo,haloBg,haloThru,HALO_SCALE,reduceMotion,screen,roleOf,ROLE_FG,ROLE_BG,ROLE_HIDDEN,ROLE_FRONT,C0,R97,depthOf,coc,cocLive,frontA,size,N,NODES,LESSON,livePos,peakK,slimK,glintOf,smooth,lerp,clamp01,writeInstances,writeFg,writeLines}){
const wideView=P=>P.overview;
const OVERVIEW_COC = 0.42;
const X_AXIS = new THREE.Vector3(1, 0, 0), BACK_Z = new THREE.Vector3(0, 0, 1);
const FRONT_NEAR = 14, FRONT_BOKEH = 75;
const _fw = new THREE.Vector3();
function depthPass() {
  const P = S.plan;
  const cp = camera.position;
  _fw.set(0, 0, -1).applyQuaternion(camera.quaternion);
  const fx = _fw.x, fy = _fw.y, fz = _fw.z, ox = cp.x * fx + cp.y * fy + cp.z * fz;
  const focusMode = P.sel != null;
  const ds = S.sel != null ? livePos[S.sel * 3] * fx + livePos[S.sel * 3 + 1] * fy + livePos[S.sel * 3 + 2] * fz - ox : 0;
  const dc = C0[0] * fx + C0[1] * fy + C0[2] * fz - ox;
  const ov = OV.mix;
  for (let i = 0; i < N; i++) {
    let d = livePos[i * 3] * fx + livePos[i * 3 + 1] * fy + livePos[i * 3 + 2] * fz - ox;
    if(!P.overview && !focusMode && roleOf[i]!==ROLE_FG && d<cam.D+42){
      const x=livePos[i*3],y=livePos[i*3+1],z=livePos[i*3+2];
      if(x*x+y*y+z*z-(x*fx+y*fy+z*fz)**2 < (40+size[i]*1.5)**2){
        const shift=cam.D+42-d;
        livePos[i*3]+=fx*shift;livePos[i*3+1]+=fy*shift;livePos[i*3+2]+=fz*shift;d+=shift;
      }
    }
    depthOf[i] = d;
    const r = roleOf[i];
    if (r === ROLE_HIDDEN) continue;
    if (r === ROLE_FG) { cocLive[i] = 0; continue; }
    const behind = d - ds;
    roleOf[i] = focusMode && behind < -FRONT_BOKEH && d > camera.near ? ROLE_FRONT : ROLE_BG;
    frontA[i] = smooth(FRONT_BOKEH, FRONT_BOKEH + 40, -behind) * smooth(6, 30, d);
    const ovc = OVERVIEW_COC * smooth(0.42, 1, Math.abs(d - dc) / R97);
    let fc = coc[i];
    if (focusMode && behind < -FRONT_NEAR) fc = -(0.1 + 0.76 * smooth(FRONT_NEAR, FRONT_BOKEH, -behind));
    else if (fc > 0) {
      if (P.hop[i] >= 5 || P.hop[i] < 0) fc += 0.08 * clamp01((behind - 60) / 140);
      fc += (1 - fc) * 0.22 * smooth(40, 260, Math.abs(behind));
    }
    cocLive[i] = P.filtered ? coc[i] : lerp(fc, ovc, ov);
  }
}
function syncScene() {
  writeInstances();
  writeFg();
  writeLines();
  placeOverlay();
}
const _osel = new THREE.Vector3(), _oback = new THREE.Vector3(), _oinv = new THREE.Matrix4(), _ospot = new THREE.Vector3();
function placeOverlay() {
  const P = S.plan;
  if (!P) return;
  const wide = wideView(P);
  causticMesh.visible = !wide;
  if (wide) return;
  const sel = S.sel == null ? _osel.set(C0[0], C0[1], C0[2]) : _osel.set(livePos[S.sel * 3], livePos[S.sel * 3 + 1], livePos[S.sel * 3 + 2]);
  const back = _oback.copy(BACK_Z).applyQuaternion(cam.Q);
  let reach = 10;
  for (let k = 0; k < P.fg.length; k++) { const i = P.fg[k].i; reach = Math.max(reach, Math.min(160, Math.hypot(livePos[i * 3] - sel.x, livePos[i * 3 + 1] - sel.y, livePos[i * 3 + 2] - sel.z))); }
  const w = reach * 2.9;
  causticMesh.position.copy(sel).addScaledVector(back, -34);
  causticMesh.quaternion.copy(cam.Q);
  causticMesh.scale.set(w, w, 1);
  const u = causticMesh.material.uniforms;
  causticMesh.updateMatrixWorld();
  _oinv.copy(causticMesh.matrixWorld).invert();
  let n = 0;
  for (let k = 0; k < P.fg.length && n < 24; k++) {
    const i = P.fg[k].i;
    if (roleOf[i] !== ROLE_FG) continue;
    const v = _ospot.set(livePos[i * 3] + 3, livePos[i * 3 + 1] - 4, livePos[i * 3 + 2]).applyMatrix4(_oinv);
    u.uSpots.value[n].set(v.x * w, v.y * w, size[i] * (i === S.sel ? 2.7 : 1.9), i === S.sel ? 1.0 : 0.62);
    n++;
  }
  u.uSpotN.value = n;
  u.uSize.value = w;
}
const WIDE_RAY_CUT = 0.53;
const _fr = new THREE.Vector3(), _fb = new THREE.Vector3();
const RING_I = new Int32Array(64), RING_G = new Float32Array(64);
function updateFlare() {
  const on = S.fx;
  fxPass.enabled = on;
  bgPass.raysOn = on;
  dustPts.visible = on;
  const pk = peakK();
  bloomPass.strength = L.bloom * (0.5 + 0.5 * pk) * (1 + (on ? 0.7 * LV.flash * pk : 0));
  if (!on) return;
  const W = canvas.clientWidth, H = canvas.clientHeight;
  const dpr = renderer.getPixelRatio();
  const R = _fr.copy(X_AXIS).applyQuaternion(camera.quaternion), Bk = _fb.copy(BACK_Z).applyQuaternion(camera.quaternion);
  const key = LU.uKey.value;
  const sx = 0.5 + 0.46 * THREE.MathUtils.clamp(key.dot(R) / 0.75, -1, 1);
  const aspect = W / H;
  RU.uAspect.value = aspect;
  RU.uRaySrc.value.set(sx, 1.22);
  RU.uRayTilt.value = Math.atan2((0.5 - sx) * aspect, 1.22 - 0.42) - cam.total;
  RU.uRayTime.value = LV.t;
  RU.uRaySoft.value = OV.mix;
  const ru = bgPass.rays.uniforms;
  const wide = 1 - WIDE_RAY_CUT * OV.mix;
  ru.uRayGain.value = L.fx.rayGain * wide;
  ru.uRayShadow.value = L.fx.rayShadow * wide;
  dustPts.material.uniforms.uRayBoost.value = L.fx.dustRay * wide;
  const backlit = smooth(-0.45, 0.7, -key.dot(Bk));
  LV.lightI = 0.42 + 0.58 * backlit;
  const fu = fxPass.flare.uniforms;
  fu.uDpr.value = dpr;
  fxPass.slim = slimK();
  fu.uSlim.value = fxPass.slim;
  fu.uStreakGain.value = L.fx.streakGain * pk;
  fu.uLight.value.set(sx * W * dpr, 1.16 * H * dpr, LV.lightI, 0);
  fu.uStarRot.value = 0.12 * Math.sin(LV.t * 0.21) + LV.rigYaw * 0.2;
  let n = 0;
  if (S.sel != null && screen[S.sel].on && roleOf[S.sel] === ROLE_FG) {
    const g = glintOf(S.sel);
    const s = screen[S.sel];
    fu.uSrc.value[n].set(s.x * dpr, (H - s.y) * dpr, (0.6 + 1.2 * g + 2.2 * LV.flash) * pk, 1.1 + 0.6 * LV.flash);
    LV.glints[n++] = g;
    fu.uGhostSel.value.set(s.x * dpr, (H - s.y) * dpr, (0.25 * g + 1.2 * LV.flash) * pk, 0);
  } else {
    fu.uGhostSel.value.set(0, 0, 0, 0);
  }
  let rn = 0;
  for (let k = 0; k < fgActive.length && rn < RING_G.length; k++) {
    const m = fgActive[k];
    const i = m.userData.i;
    if (i === S.sel || !m.visible || !screen[i].on || (S.plan.hop[i] !== 1 && !S.plan.overview)) continue;
    RING_I[rn] = i;
    RING_G[rn++] = glintOf(i);
  }
  for (let pick = 0; pick < 4 && n < 6; pick++) {
    let best = -1;
    for (let k = 0; k < rn; k++) if (RING_G[k] >= 0.12 && (best < 0 || RING_G[k] > RING_G[best])) best = k;
    if (best < 0) break;
    const s = screen[RING_I[best]];
    fu.uSrc.value[n].set(s.x * dpr, (H - s.y) * dpr, 0.85 * RING_G[best], 0.6);
    LV.glints[n++] = RING_G[best];
    RING_G[best] = -1;
  }
  LV.glintN = n;
  fu.uSrcN.value = n;
  const du = dustPts.material.uniforms;
  du.uTime.value = LV.t;
  du.uFocus.value = cam.D;
  du.uCenter.value.copy(cam.T).addScaledVector(Bk, cam.D * 0.35);
  du.uBox.value = THREE.MathUtils.clamp(cam.D * 1.6, 380, 1100);
  du.uDpr.value = dpr;
  const hScale = innerWidth > innerHeight ? Math.min(1, canvas.clientHeight / 600) : 1;
  du.uAper.value = 40 * dpr * hScale;
  du.uMaxPx.value = 72 * dpr * hScale;
}
const DOF_R = { strong: 0.03, soft: 0.016, off: 0 };
const _ce = new THREE.Euler();
let previousPlan;
function styleOverview({filtered, active}) {
  const su = sky.material.uniforms;
  su.uGain.value = L.sky.gain * (filtered ? 0.16 : 1);
  su.uNebGain.value = L.sky.nebGain * (filtered ? 0.35 : 1);
  dustPts.material.uniforms.uGain.value = L.fx.dustGain * (filtered ? 0.25 : 1);
  const documents = new Set();
  for (const mesh of [lessonInst, articleInst]) {
    const info = mesh.geometry.getAttribute("aInfo");
    const lesson = mesh === lessonInst;
    mesh.userData.list.forEach((i, slot) => {
      const node = NODES[i];
      const match = filtered && active.has(node.id);
      info.setW(slot, Number(filtered ? match : node.xroad));
      if (match && !lesson && roleOf[i] === ROLE_BG) documents.add(node.category);
    });
    info.needsUpdate = true;
    const u = mesh.material.uniforms;
    u.uGapMode.value = Number(filtered || S.xroad);
    u.uEdge.value = L.bgGlass.edgeGain * (filtered && lesson ? 1.5 : 1);
    u.uCoreGain.value = L.coreGain * (filtered ? (lesson ? 1.35 : 1.25) : 1);
    u.uLessonCore.value = filtered && lesson ? 0.9 : L.lessonCore ?? 0.55;
    let color = L.rel;
    if (filtered && lesson) color = L.cores[1];
    if (filtered && !lesson && documents.size === 1) color = documents.has("catalog") ? L.cores[2] : L.post;
    u.uGapCol.value.set(color);
  }
}
function render() {
  if (previousPlan !== S.plan) {
    styleOverview(S.plan);
    previousPlan = S.plan;
  }
  depthPass();
  syncScene();
  const W = renderer.domElement.width, H = renderer.domElement.height;
  const dpr = renderer.getPixelRatio();
  const r = DOF_R[S.dof];
  bgPass.on = r > 0;
  bgPass.maxR = (canvas.clientHeight / 2) * r;
  const depth = bgPass.rtBg.depthTexture;
  const tanV = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
  const cu = causticMesh.material.uniforms;
  cu.tDepth.value = depth; cu.uRes.value.set(W, H); cu.uNear.value = camera.near; cu.uFar.value = camera.far;
  cu.uTime.value = E.time * 0.55;
  _ce.setFromQuaternion(cam.Q, 'YXZ');
  cu.uShift.value.set(_ce.y * 1.6 + E.time * 0.02 + LV.rigYaw * 0.4, _ce.x * 1.6);
  const su = sky.material.uniforms;
  sky.position.copy(camera.position);
  su.tDepth.value = depth; su.tBlur.value = bgPass.rtPost.texture; su.uBlurOn.value = bgPass.on ? 1 : 0; su.uRes.value.set(W, H);
  su.uTime.value = LV.t; su.uTwinkle.value = S.fx && !reduceMotion.matches ? 1 : 0; su.uPx.value = (2 * tanV) / canvas.clientHeight; su.uDpr.value = dpr;
  const lu = lineMesh.material.uniforms;
  lu.tDepth.value = depth; lu.tCoc.value = bgPass.rtBg.texture; lu.uRes.value.set(W, H); lu.uNear.value = camera.near; lu.uFar.value = camera.far; lu.uDpr.value = dpr;
  const fxOn = S.fx;
  lu.uTime.value = LV.t; lu.uReduced.value = Number(reduceMotion.matches);
  lu.uFocus.value = cam.D;
  lu.uPulse.value = fxOn ? L.fx.pulse : 0;
  lu.uGlow.value = peakK();
  lu.uRaySpark.value = fxOn ? 0.9 * (1 - WIDE_RAY_CUT * OV.mix) : 0;
  for (let k = 0; k < fgActive.length; k++) {
    const u = fgActive[k].material.uniforms;
    u.tBg.value = bgPass.rtDof.texture; u.uRes.value.set(W, H); u.uTanV.value = tanV; u.uAspect.value = W / H;
  }
  bokehInst.material.uniforms.uCap.value = (140 * 2 * tanV) / canvas.clientHeight;
  if (S.plan && S.sel != null && roleOf[S.sel] === ROLE_FG) {
    halo.visible = true;
    halo.position.set(livePos[S.sel * 3], livePos[S.sel * 3 + 1], livePos[S.sel * 3 + 2]);
    halo.quaternion.copy(camera.quaternion);
    halo.scale.setScalar(size[S.sel] * HALO_SCALE);
    haloBg.visible = E.ringBg;
    haloThru.visible = E.ringBg;
    haloThru.position.copy(halo.position);
    haloThru.quaternion.copy(halo.quaternion);
    haloThru.scale.copy(halo.scale);
    haloBg.position.copy(halo.position);
    haloBg.quaternion.copy(halo.quaternion);
    haloBg.scale.copy(halo.scale);
    const hu = haloBg.material.uniforms;
    hu.tDepth.value = depth; hu.tCoc.value = bgPass.rtBg.texture; hu.uRes.value.set(W, H); hu.uNear.value = camera.near; hu.uFar.value = camera.far;
  } else {
    halo.visible = false;
    haloBg.visible = false;
    haloThru.visible = false;
  }
  fxaaPass.material.uniforms.resolution.value.set(1 / W, 1 / H);
  lensPass.mat.uniforms.uSeed.value = reduceMotion.matches ? 0 : (E.frames % 997);
  project();
  updateFlare();
  composer.render();
}
const _vp = new THREE.Matrix4();
const OFF_MARGIN = 0.25;
function project() {
  const W = canvas.clientWidth, H = canvas.clientHeight;
  const tanV = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
  const e = _vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).elements;
  const near = camera.near, lim = 1 + OFF_MARGIN, kR = (H / 2) / tanV;
  for (let i = 0; i < N; i++) {
    const s = screen[i];
    const role = roleOf[i];
    const depth = depthOf[i];
    s.z = depth;
    if ((role !== ROLE_FG && role !== ROLE_BG) || depth <= near) { s.on = false; continue; }
    const x = livePos[i * 3], y = livePos[i * 3 + 1], z = livePos[i * 3 + 2];
    const w = e[3] * x + e[7] * y + e[11] * z + e[15];
    const nx = (e[0] * x + e[4] * y + e[8] * z + e[12]) / w;
    const ny = (e[1] * x + e[5] * y + e[9] * z + e[13]) / w;
    const nz = (e[2] * x + e[6] * y + e[10] * z + e[14]) / w;
    s.x = (nx + 1) / 2 * W;
    s.y = (1 - ny) / 2 * H;
    s.r = (size[i] * (NODES[i].k === LESSON ? 1.25 : 1)) * kR / Math.max(depth, 1);
    s.on = nz < 1 && Math.abs(nx) < lim + s.r / W && Math.abs(ny) < lim + s.r / H;
  }
}
return render;}
