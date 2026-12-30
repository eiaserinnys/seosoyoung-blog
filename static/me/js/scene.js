import { isIdentityNode } from "./data.js";
import {atmosphere} from "./atmosphere.js";
import {facetNormals,buildEnvironment,styleIdentity,makeIdentityCrystal,makeGem,makeFacetBall,solidBary} from "./crystal.js";
import {startMorph} from "./transition.js";
import {show} from "./show.js";
import {controller} from "./camera.js";
import {CRYSTAL_VS,FG_FS,BG_FS,BOKEH_VS,BOKEH_FS} from "./shaders.js";
import {OBSIDIAN as L,srgbToLinear,hexRgb,backgroundFor} from "./looks.js";
import * as THREE from "three";
import {EffectComposer} from "three/addons/postprocessing/EffectComposer.js";
import {ShaderPass} from "three/addons/postprocessing/ShaderPass.js";
import {UnrealBloomPass} from "three/addons/postprocessing/UnrealBloomPass.js";
import {OutputPass} from "three/addons/postprocessing/OutputPass.js";
import {FXAAShader} from "three/addons/shaders/FXAAShader.js";
import {layout,overviewHubs,planLines} from "./layout.js";
import {connections,animateLines} from "./connections.js";
import {createFocusLineMaterial} from "./focus-lines.js";
import {labelLayer} from "./labels.js";
import {palette} from "./ui.js";
import {passes,disposeLayers} from "./passes.js";
import {motion} from "./motion.js";
import {fibers} from "./fibers.js";
import {optics} from "./optics.js";
export function scene(canvas,context,g,select,tip,audio){
const POST=0,DIGEST=1,LESSON=2;
const NODES=g.nodes.map((n,i)=>({...n,i,k:{rule:LESSON,skill:POST,catalog:DIGEST}[n.category],c:isIdentityNode(n)?5:{rule:1,skill:4,catalog:2}[n.category]})),N=NODES.length;
const idx=new Map(NODES.map(n=>[n.id,n.i]));
const groups=NODES.map(n=>new Set([n.category]));
for(const {source,target} of g.edges){
 const a=idx.get(source),b=idx.get(target);
 groups[a].add(NODES[b].category);groups[b].add(NODES[a].category);
}
for(const n of NODES)n.xroad=groups[n.i].size>1||n.degree>=8;
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
const mobileQuery = matchMedia('(max-width: 767px)');
const isMobile = () => mobileQuery.matches;
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const approach = (v, to, step) => (v < to ? Math.min(to, v + step) : Math.max(to, v - step));
function hashUnit(i, salt) { const s = Math.sin(i * 127.1 + salt * 311.7) * 43758.5453; return s - Math.floor(s); }
const MOBILE_PEAK = 0.72;
function peakK() { return Math.min(L.fx.peak, isMobile() ? MOBILE_PEAK : 1); }
function slimK() { return THREE.MathUtils.clamp(canvas.clientWidth / 1000, 0.45, 1); }
const S = {
  sel: null, dropped: null, layout: 'focus', xroad: false, dof: 'strong',
  day: null, folded: false, plan: null, fx: true, listPref: null, detailPref: null,
};
const E = { ready: false, raf: 0, awakeUntil: 0, frames: 0, lost: false, time: 0, ringBg: true };
let renderer, camera, composer, pmrem, envRT = null;
let bgScene, fgScene, frontScene, overlayScene, ringScene, skyScene, sky;
let lessonInst, articleInst, bokehInst, lineMesh, causticMesh, halo, haloBg, haloThru, dustScene, dustPts;
const HALO_SCALE = 2.05, HALO_TUBE = 0.016;
let bgPass, fgPass, bloomPass, outputPass, fxaaPass, lensPass, fxPass;
const FXAA_SUBPIX = 'float _SubpixelBlending = 1.0;';
if (!FXAAShader.fragmentShader.includes(FXAA_SUBPIX)) throw new Error('FXAA 셰이더에서 _SubpixelBlending 줄을 찾지 못했다');
const FXAA_KEEP_POINTS = { ...FXAAShader, fragmentShader: FXAAShader.fragmentShader.replace(FXAA_SUBPIX, 'float _SubpixelBlending = 0.0;') };
let bgColor = new THREE.Color();
const geo = {};
const pos = new Float32Array(N * 3);
const coc = new Float32Array(N);
const size = new Float32Array(N);
const dim = new Float32Array(N).fill(1);
const roleOf = new Uint8Array(N);
const ROLE_BG = 0, ROLE_FG = 1, ROLE_FRONT = 2, ROLE_HIDDEN = 3;
const instSlot = new Int32Array(N);
const UP0 = new THREE.Vector3(0, 1, 0);
function randomUp(i) {
  const v = new THREE.Vector3();
  for (let k = 0; k < 8; k++) {
    const y = hashUnit(i, 3 + k * 11) * 2 - 1, a = hashUnit(i, 4 + k * 11) * Math.PI * 2, r = Math.sqrt(1 - y * y);
    v.set(r * Math.cos(a), y, r * Math.sin(a));
    if (Math.abs(y) < 0.94) break;
  }
  return v;
}
const qNode = NODES.map((n) => new THREE.Quaternion().setFromUnitVectors(UP0, randomUp(n.i)).multiply(new THREE.Quaternion().setFromAxisAngle(UP0, hashUnit(n.i, 5) * Math.PI * 2)));
const screen = NODES.map(() => ({ x: 0, y: 0, r: 0, z: 0, on: false }));
const livePos = new Float32Array(N * 3);
const liveQ = NODES.map(() => new THREE.Quaternion());
const cocLive = new Float32Array(N);
const depthOf = new Float32Array(N);
const frontA = new Float32Array(N);
function initEngine() {
  renderer = new THREE.WebGLRenderer({ canvas, context, antialias: false, powerPreference: 'high-performance', alpha: false });
  renderer.setPixelRatio(pixelRatio());
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.autoClear = true;
  pmrem = new THREE.PMREMGenerator(renderer);
  camera = new THREE.PerspectiveCamera(32, 1, 2, 2000);
  bgScene = new THREE.Scene();
  fgScene = new THREE.Scene();
  frontScene = new THREE.Scene();
  overlayScene = new THREE.Scene();
  ringScene = new THREE.Scene();
  skyScene = new THREE.Scene();
  geo.identity = makeIdentityCrystal();
  geo.gem = makeGem();
  geo.post = makeFacetBall(1);
  geo.digest = solidBary(new THREE.SphereGeometry(1, 48, 32));
  geo.article = solidBary(new THREE.IcosahedronGeometry(1, 2));
  geo.halo = new THREE.TorusGeometry(1, HALO_TUBE, 8, 180);
  buildInstances();
  ({dustScene,dustPts,causticMesh,lineMesh,halo,haloBg,haloThru,sky}=atmosphere({renderer,geo,fgScene,ringScene,overlayScene,skyScene,RU,HALO_TUBE,HALO_SCALE,hashUnit,isMobile}));
  const baseMat=lineMesh.material; lineMesh.material=createFocusLineMaterial(baseMat); baseMat.dispose();
  const {BgPass,FgPass,FxPass,LensPass}=passes({camera,bgScene,fgScene,frontScene,dustScene,dustPts,skyScene,sky,ringScene,haloBg,overlayScene,bgColor,RU});
  bgPass = new BgPass();
  fgPass = new FgPass(); fgPass.bgPass=bgPass;
  bloomPass = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.3, 0.42, 0.85);
  fxPass = new FxPass();
  outputPass = new OutputPass();
  fxaaPass = new ShaderPass(FXAA_KEEP_POINTS);
  lensPass = new LensPass();
  const target = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4 });
  composer = new EffectComposer(renderer, target);
  [bgPass, fgPass, bloomPass, fxPass, outputPass, fxaaPass, lensPass].forEach((p) => composer.addPass(p));
  FACETS[LESSON] = facetNormals(geo.gem);
  FACETS[POST] = facetNormals(geo.post);
}
const LU = {
  uEnvRot: { value: new THREE.Matrix3() }, uKey: { value: new THREE.Vector3(0.35, 0.85, 0.45).normalize() },
  uRimA: { value: new THREE.Vector3(-0.8, 0.3, -0.5).normalize() }, uRimB: { value: new THREE.Vector3(0.78, -0.15, -0.6).normalize() },
  uRimColA: { value: new THREE.Color() }, uRimColB: { value: new THREE.Color() },
};
const RU = { uRaySrc: { value: new THREE.Vector2(0.6, 1.2) }, uRayTilt: { value: 0 }, uRayTime: { value: 0 }, uAspect: { value: 1 }, uRaySoft: { value: 0 } };
const FACETS = {};
function envUniform() { return { value: envRT ? envRT.texture : null }; }
function bindEnv(m) {
  m.envMap = envRT.texture;
  m.uniforms.envMap.value = envRT.texture;
  m.needsUpdate = true;
}
function bgMaterial(lesson) {
  return new THREE.ShaderMaterial({
    uniforms: {
      envMap: envUniform(), uTint: { value: new THREE.Color() }, uEnv: { value: 1 }, uThrough: { value: 0.55 }, uBgCol: { value: new THREE.Color() },
      uEdgeCol: { value: new THREE.Color() }, uEdge: { value: 0.3 }, uPost: { value: new THREE.Color() }, uCores: { value: Array.from({ length: 6 }, () => new THREE.Color()) },
      uCoreGain: { value: 2 }, uGapMode: { value: 0 }, uGapCol: { value: new THREE.Color() }, uLight: { value: 0 }, uDisp: { value: 0.07 }, uLesson: { value: lesson ? 1 : 0 }, uLessonCore: { value: 0.55 },
      uSpark: { value: 0.8 }, ...LU,
    },
    vertexShader: CRYSTAL_VS, fragmentShader: BG_FS,
  });
}
function buildInstances() {
  const lessons = NODES.filter((n) => n.k === LESSON);
  const arts = NODES.filter((n) => n.k !== LESSON);
  const make = (geometry, list, lesson) => {
    const mesh = new THREE.InstancedMesh(geometry, bgMaterial(lesson), list.length);
    mesh.frustumCulled = false;
    const info = new Float32Array(list.length * 4);
    list.forEach((n, k) => {
      instSlot[n.i] = k;
      info.set([n.k, n.c, hashUnit(n.i, 7)], k * 4);
    });
    mesh.geometry = geometry.clone();
    mesh.geometry.setAttribute('aInfo', new THREE.InstancedBufferAttribute(info, 4));
    mesh.geometry.setAttribute('aCoc', new THREE.InstancedBufferAttribute(new Float32Array(list.length), 1).setUsage(THREE.DynamicDrawUsage));
    mesh.geometry.setAttribute('aDim', new THREE.InstancedBufferAttribute(new Float32Array(list.length).fill(1), 1).setUsage(THREE.DynamicDrawUsage));
    mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    mesh.userData.list = list.map((n) => n.i);
    bgScene.add(mesh);
    return mesh;
  };
  lessonInst = make(geo.gem, lessons, true);
  articleInst = make(geo.article, arts, false);
  const front = new THREE.InstancedMesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    uniforms: { uCol: { value: new THREE.Color() }, uAlpha: { value: 0.2 }, uCap: { value: 1 } },
    vertexShader: BOKEH_VS, fragmentShader: BOKEH_FS, transparent: true, depthTest: false, depthWrite: false,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
  }), FRONT_MAX);
  front.frustumCulled = false;
  front.geometry.setAttribute('aA', new THREE.InstancedBufferAttribute(new Float32Array(FRONT_MAX), 1).setUsage(THREE.DynamicDrawUsage));
  front.count = 0;
  bokehInst = front;
  frontScene.add(front);
}
const _m4 = new THREE.Matrix4();
const _v3 = new THREE.Vector3();
const _s3 = new THREE.Vector3();
const ZERO_M4 = new THREE.Matrix4().makeScale(0, 0, 0);
const FRONT_MAX = 256;
function writeInstances() {
  for (const mesh of [lessonInst, articleInst]) {
    const list = mesh.userData.list;
    const cocAttr = mesh.geometry.getAttribute('aCoc');
    const dimAttr = mesh.geometry.getAttribute('aDim');
    for (let k = 0; k < list.length; k++) {
      const i = list[k];
      if (roleOf[i] !== ROLE_BG) {
        mesh.setMatrixAt(k, ZERO_M4);
      } else {
        _v3.set(livePos[i * 3], livePos[i * 3 + 1], livePos[i * 3 + 2]);
        _s3.setScalar(size[i]);
        _m4.compose(_v3, liveQ[i], _s3);
        mesh.setMatrixAt(k, _m4);
      }
      cocAttr.array[k] = cocLive[i];
      dimAttr.array[k] = dim[i];
    }
    mesh.instanceMatrix.needsUpdate = true;
    cocAttr.needsUpdate = true;
    dimAttr.needsUpdate = true;
  }
  let c = 0;
  const aA = bokehInst.geometry.getAttribute('aA');
  for (let i = 0; i < N && c < FRONT_MAX; i++) {
    if (roleOf[i] !== ROLE_FRONT) continue;
    _v3.set(livePos[i * 3], livePos[i * 3 + 1], livePos[i * 3 + 2]);
    _s3.setScalar(size[i] * 1.7);
    _m4.compose(_v3, qNode[0], _s3);
    bokehInst.setMatrixAt(c, _m4);
    aA.array[c] = (0.55 + 0.45 * hashUnit(i, 11)) * dim[i] * frontA[i];
    c++;
  }
  bokehInst.count = c;
  bokehInst.instanceMatrix.needsUpdate = true;
  aA.needsUpdate = true;
}
function fgMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: {
      envMap: envUniform(), tBg: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uTanV: { value: 0.3 }, uAspect: { value: 1 },
      uTint: { value: new THREE.Color() }, uCore: { value: new THREE.Color() }, uCoreR: { value: 0 }, uCoreGain: { value: 2 },
      uRefr: { value: 1 }, uDisp: { value: 0.07 }, uEnv: { value: 1 }, uEdgeCol: { value: new THREE.Color() }, uEdge: { value: 0.4 },
      uGlint: { value: 1 }, uBody: { value: 0.1 }, uSmooth: { value: 0 }, uSeed: { value: 0 }, uLight: { value: 0 }, uLift: { value: 0 }, uRimDark: { value: 0 },
      uFlash: { value: 0 }, uKnee: { value: 0 }, ...LU,
    },
    vertexShader: CRYSTAL_VS, fragmentShader: FG_FS,
  });
}
const fgPool = { identity: [], [LESSON]: [], [POST]: [], [DIGEST]: [] };
const fgActive = [];
function fgMesh(kind, k) {
  const pool = fgPool[kind];
  if (!pool[k]) {
    const g = kind === "identity" ? geo.identity : kind === LESSON ? geo.gem : kind === POST ? geo.post : geo.digest;
    const m = new THREE.Mesh(g, fgMaterial());
    m.frustumCulled = false;
    if (envRT) bindEnv(m.material);
    fgScene.add(m);
    pool[k] = m;
  }
  return pool[k];
}
function assignFg() {
  const used = { identity: 0, [LESSON]: 0, [POST]: 0, [DIGEST]: 0 };
  fgActive.length = 0;
  for (const it of S.plan.fg) {
    if (roleOf[it.i] !== ROLE_FG) continue;
    const kind = NODES[it.i].c===5 ? "identity" : NODES[it.i].k;
    const m = fgMesh(kind, used[kind]++);
    m.visible = true;
    m.userData.i = it.i;
    fgActive.push(m);
  }
  for (const kind of ["identity", LESSON, POST, DIGEST]) fgPool[kind].slice(used[kind]).forEach((m) => { m.visible = false; m.userData.i = -1; });
  styleFg();
}
function styleFg() {
  for (const m of fgActive) {
    const i = m.userData.i;
    const n = NODES[i];
    const u = m.material.uniforms;
    const sel = i === S.sel;
    u.uTint.value.set(L.glass.tint);
    u.uRefr.value = L.glass.refr * (sel ? 1.15 : 1);
    u.uDisp.value = L.glass.disp;
    u.uEnv.value = L.glass.env;
    u.uEdgeCol.value.set(L.glass.edge);
    u.uEdge.value = n.k === DIGEST ? 0 : L.glass.edgeGain * (sel ? 1.15 : 1);
    u.uGlint.value = L.glass.glint;
    u.uBody.value = L.glass.body;
    u.uSmooth.value = n.k === DIGEST ? 1 : 0;
    u.uRimDark.value = n.k === DIGEST ? L.glass.rimDark ?? 0 : 0;
    u.uSeed.value = hashUnit(i, 13) * 17;
    u.uLight.value = 0;
    u.uLift.value = 0;
    if (n.k === POST) { u.uCore.value.set(L.post); u.uCoreR.value = 0.38; u.uCoreGain.value = L.coreGain * (sel ? 1.25 * peakK() : 1); }
    else if (n.k === LESSON) { u.uCore.value.set(S.xroad && n.xroad ? L.rel : L.cores[n.c]); u.uCoreR.value = 0.24; u.uCoreGain.value = L.coreGain * (sel ? 0.95 * peakK() : 0.6); }
    else { u.uCore.value.set(L.cores[n.c]); u.uCoreR.value = 0.16; u.uCoreGain.value = L.coreGain * 0.35; }
    if (n.c === 5) {
      styleIdentity(u, L, sel, S.plan.overview && !S.plan.filtered && (isMobile() || height<350));
    } else if (S.plan.filtered) {
      u.uCoreGain.value = L.coreGain * (n.k === DIGEST ? 1.05 : n.k === LESSON ? 0.95 : 1.15);
      if (n.k === DIGEST) { u.uCoreR.value = 0.32; u.uLift.value = 0.03; }
      if (n.k === LESSON) u.uCoreR.value = 0.30;
    }
  }
}
const SEL_KNEE = 1.1;
const SEL_KNEE_MOBILE = 0.9;
function writeFg() {
  for (const m of fgActive) {
    const i = m.userData.i;
    m.position.set(livePos[i * 3], livePos[i * 3 + 1], livePos[i * 3 + 2]);
    m.quaternion.copy(liveQ[i]);
    m.scale.setScalar(size[i]);
    m.visible = roleOf[i] === ROLE_FG;
    m.material.uniforms.uFlash.value = story?m.userData.flash:i === S.sel && S.fx ? LV.flash * peakK() : 0;
    m.material.uniforms.uKnee.value = story ? 0.85 : i === S.sel && peakK() < 1 ? (isMobile()?SEL_KNEE_MOBILE:SEL_KNEE) : 0;
  }
}
function applyLook() {
  envRT = buildEnvironment(L,pmrem);
  fgScene.environment = envRT.texture;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  bgColor.copy(backgroundFor(L.bg, renderer.toneMappingExposure));
  const bgLum = bgColor.r * 0.2126 + bgColor.g * 0.7152 + bgColor.b * 0.0722;
  bloomPass.threshold = Math.max(0.8, bgLum * 1.6);
  bloomPass.strength = L.bloom;
  bloomPass.radius = 0.42;
  const edge = hexRgb(L.edge).map(srgbToLinear);
  lensPass.mat.uniforms.uEdge.value.set(edge[0], edge[1], edge[2]);
  lensPass.mat.uniforms.uVig.value = L.vig;
  lensPass.mat.uniforms.uGrain.value = reduceMotion.matches ? L.grain * 0.6 : L.grain;
  bgPass.gather.uniforms.uSoft.value = L.soft;
  for (const mesh of [lessonInst, articleInst]) {
    const u = mesh.material.uniforms;
    bindEnv(mesh.material);
    u.uTint.value.set(L.bgGlass.tint);
    u.uEnv.value = L.bgGlass.env;
    u.uThrough.value = L.bgGlass.through;
    u.uBgCol.value.copy(bgColor);
    u.uEdgeCol.value.set(L.glass.edge);
    u.uPost.value.set(L.post);
    L.cores.forEach((c, k) => u.uCores.value[k].set(c));
    u.uLight.value = 0;
    u.uDisp.value = L.glass.disp;
    u.uSpark.value = L.fx.spark;
  }
  const bm = bokehInst.material;
  bm.uniforms.uCol.value.set(L.bokeh.color);
  bm.uniforms.uAlpha.value = L.bokeh.alpha;
  bm.blendDst = THREE.OneFactor;
  bm.needsUpdate = true;
  const cu = causticMesh.material.uniforms;
  cu.uCol.value.set(L.caustic.color);
  cu.uShadow.value.set(L.caustic.shadow || L.bg);
  cu.uGain.value = L.caustic.gain;
  cu.uShade.value = L.caustic.mode === 'shade' ? 1 : 0;
  halo.material.color.set(L.halo);
  halo.material.color.multiplyScalar(1.5);
  haloBg.material.uniforms.uCol.value.copy(halo.material.color);
  haloThru.material.color.copy(halo.material.color).lerp(new THREE.Color(L.glass.tint), 0.25);
  const su = sky.material.uniforms;
  su.uC1.value.set(L.sky.c[0]); su.uC2.value.set(L.sky.c[1]); su.uC3.value.set(L.sky.c[2]);
  su.uNeb.value.set(L.sky.neb); su.uLight.value = L.sky.light;
  su.uBg.value.copy(bgColor);
  const lu = lineMesh.material.uniforms;
  lu.uLight.value = 0;
  lu.uDual.value.set(L.fx.dual);
  lu.uRayCol.value.set(L.fx.ray);
  const fx = L.fx;
  LU.uRimColA.value.set(fx.rimA);
  LU.uRimColB.value.set(fx.rimB);
  const ru = bgPass.rays.uniforms;
  ru.uRayCol.value.set(fx.ray);
  ru.uRayCol2.value.set(fx.ray2);
  const du = dustPts.material.uniforms;
  du.uDust.value.set(fx.dust);
  du.uDustHot.value.set(fx.dustHot);
  dustPts.material.blending = fx.mix ? THREE.NormalBlending : THREE.AdditiveBlending;
  dustPts.material.needsUpdate = true;
  const fu = fxPass.flare.uniforms;
  fu.uStreakCol.value.set(fx.streak);
  fu.uStarCol.value.set(fx.star);
  fx.ghost.forEach((c, k) => fu.uGhost.value[k].set(c));
  fu.uRingCol.value.set(fx.ring);
  fu.uStarN.value = fx.starN;
  fu.uMix.value = fx.mix;
  fu.uGain.value = fx.flare;
  fxPass.bright.uniforms.uTh.value = fx.th;
}
const pixelRatio = () => Math.min(devicePixelRatio || 1, 2);
function resize() {
  const W = canvas.clientWidth, H = canvas.clientHeight, dpr = pixelRatio();
  bgPass.dpr = dpr;
  if (renderer.getPixelRatio() !== dpr) {
    renderer.setPixelRatio(dpr);
    composer.setPixelRatio(dpr);
  }
  if (width === W && height === H) return;
  width = W;
  height = H;
  renderer.setSize(W, H, false);
  composer.setSize(W, H);
  camera.aspect = W / H;
  camera.fov = W < H ? 44 : 32;
  camera.updateProjectionMatrix();
}
const LV = {
  t: 0, hold: false, amp: 1, spin: null, spinBase: 0, spinAngle: 0, nextSpin: 4.5, spinSel: -2, flash: 0, spins: 0,
  rig: new THREE.Quaternion(), rigYaw: 0, glints: new Float32Array(6), glintN: 0, lightI: 0,
};
initEngine();
applyLook();
E.ready=true;
audio.connect(NODES,screen);
const points=layout(g);
const gems=points.map(({x,y,z},i)=>{
 pos.set([x,y,z],3*i);
 const m=new THREE.Object3D();
 m.name=NODES[i].id;
 m.position.set(x,y,z);
 return m;
});
const C0=[0,0,0],R97=Math.max(...gems.map(m=>m.position.length()));
const OV={mix:1};
const cam={D:0,T:new THREE.Vector3(),Q:new THREE.Quaternion(),off:new THREE.Vector2(),roll:0};
const {updateLive,glintOf,PH}=motion({NODES,N,E,S,reduceMotion,LU,LV,pos,livePos,liveQ,qNode,hashUnit,approach,LESSON,DIGEST,POST,camera,FACETS,peakK});
const {setLines,writeLines}=fibers({lineMesh,livePos,depthOf,camera,size,NODES,LESSON,S});
const render=optics({canvas,camera,renderer,composer,L,S,E,OV,cam,LV,LU,RU,sky,fxPass,bgPass,bloomPass,lensPass,fxaaPass,causticMesh,dustPts,lineMesh,lessonInst,articleInst,bokehInst,fgActive,halo,haloBg,haloThru,HALO_SCALE,reduceMotion,screen,roleOf,ROLE_FG,ROLE_BG,ROLE_HIDDEN,ROLE_FRONT,C0,R97,depthOf,coc,cocLive,frontA,size,N,NODES,LESSON,livePos,peakK,slimK,glintOf,smooth,lerp,clamp01,writeInstances,writeFg,writeLines});
const orbit=controller(canvas,cam,screen,gems,g,tip,select,reduceMotion,camera,LV,approach,hashUnit,R97);
const labels=labelLayer(document.querySelector("#labels"),NODES,screen,select,palette,orbit.setHover,points);
const basePos=pos.slice();
let stepMorph,width,height,current,last=0,story,lines;
for(const p of points)p.radius=Math.hypot(p.x,p.y,p.z);
function update(state){
 const changed=current!==state;
 current=state;
 const {selected,stage,visible}=state;
 if(!canvas.clientWidth||!canvas.clientHeight)return;
 resize();
 const previous=S.sel;
 S.sel=idx.get(selected)??null;
 if(previous!==S.sel)audio.select(S.sel);
 const focus=!stage&&S.sel!==null;
 story=stage&&show(stage,g,idx,points,audio,selected,ids=>labels.bind(ids.map(id=>idx.get(id)),S.plan,[]));
 const hop=new Int8Array(N).fill(-1);
 if(focus)hop[S.sel]=0;
 const edges=focus?planLines(g.edges,idx,hop):story?.links.map(({source,target})=>({a:idx.get(source),b:idx.get(target),depth:1}))??[];
 const active=new Set(stage?.activeNodeIds??visible);
 if(stage&&selected)active.add(selected);
 for(const id of story?.candidates??[])active.add(id);
 const overview=!focus&&!stage;
 const filtered=overview&&active.size<N;
 const hubs=overview&&(!filtered||active.size>20)?overviewHubs(NODES.filter(n=>active.has(n.id))):null;
 const fg=[];
 const to={pos:basePos.slice(),size:new Float32Array(N),coc:new Float32Array(N),mix:overview?1:0};
 gems.forEach((m,i)=>{
   const h=hop[i];
   const on=focus?h===0||h===1:active.has(m.name);
   const front=hubs?hubs.has(m.name)||(on&&NODES[i].c===5):on;
   m.position.fromArray(basePos,3*i);
   m.userData.pickable=on||focus;
   m.userData.front=front;
   const bs=points[i].size*(isMobile()&&front ? .86 : 1);
   if(filtered) to.size[i]=!on?bs*.55:active.size<=20?Math.max(bs*1.85,5.2):bs*(front?1.45:1.3);
   else to.size[i]=overview?bs*(front?1.35:1):i===S.sel?Math.max(bs*1.75,5.2):front?bs*1.15:bs;
   if(on&&NODES[i].c===5)to.size[i]*=overview&&!filtered ? (height<350 ? 2.14 : 1.38) : 1.05;
   m.scale.setScalar(to.size[i]);
   roleOf[i]=front?ROLE_FG:ROLE_BG;
   dim[i]=filtered?(on?1:.11):overview ? .9:on||h===2?1:h===3 ? .86:.62;
   to.coc[i]=filtered&&!on?(active.size ? .68 : .72):on||overview?0:h===2 ? .08 : h===3 ? .28 : .78;
   if(front)fg.push({i});
 });
 S.plan={fg,hop,overview,filtered,active,drawer:!!(stage&&selected),sel:stage?null:S.sel};
 assignFg();
 const neighbors=fg.map(({i})=>i).filter(i=>i!==S.sel);
 if(focus)neighbors.sort((a,b)=>gems[a].position.distanceTo(gems[S.sel].position)-gems[b].position.distanceTo(gems[S.sel].position));
 const t0=performance.now(),ms=!reduceMotion.matches&&cam.D&&changed?720:0;
 const fitted=filtered&&!active.size?gems:gems.filter(m=>focus?m.userData.front:m.userData.pickable);
 const view=orbit.fit(fitted,S.plan,stage,to,t0,ms);
 stepMorph=startMorph(t0,ms,pos,size,coc,OV,to);
 if(stage?.id!=="search")labels.bind(focus?[S.sel,...neighbors]:Array.from(new Set([...(stage&&selected?[selected]:[]),...stage?.fresh??[]]),id=>idx.get(id)),S.plan,edges);
 lines=connections(g.edges,edges,idx,view,renderer.getPixelRatio(),NODES,S.plan,hashUnit);
 setLines(lines);
}
const observer=new ResizeObserver(()=>{if(current&&(width!==canvas.clientWidth||height!==canvas.clientHeight))update(current)});
observer.observe(canvas);
window.addEventListener('pagehide',event=>{
 if(event.persisted)return;
 observer.disconnect(); renderer.setAnimationLoop(null);
 composer.passes.forEach(pass=>pass.dispose?.());
 composer.dispose();
 pmrem.dispose(); envRT?.dispose();
 disposeLayers(Object.values(geo),[bgScene,fgScene,frontScene,overlayScene,ringScene,skyScene,dustScene]);
 renderer.dispose();
 context.getExtension('WEBGL_lose_context')?.loseContext();
});
renderer.setAnimationLoop(now=>{
 if(!current||!S.plan||!canvas.clientWidth||context.isContextLost())return;
 if(renderer.getPixelRatio()!==pixelRatio())update(current);
 const dt=Math.min(60,now-last);last=now;
 if(stepMorph&&!stepMorph(now))stepMorph=null;
 updateLive(dt);
 E.frames++;E.time=LV.t;
 const lock=story?.frame(now,fgActive,lines,livePos,liveQ,size,reduceMotion.matches,orbit.highlight,renderer.getPixelRatio());
 animateLines(lines,S.plan,orbit.highlight,now,reduceMotion.matches);
 orbit.advance(now,dt,lock);
 render();
 gems.forEach((m,i)=>{m.position.fromArray(livePos,3*i);m.scale.setScalar(size[i])});
 labels.place(story?.highlight);
 if(!reduceMotion.matches)audio.frame(now,cam.Q,orbit.automatic,!!LV.spin,S.plan.fg,PH,LV);
});
return update;
}
