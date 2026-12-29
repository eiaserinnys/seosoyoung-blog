import {LINE_VS,LINE_FS,RING_VS,RING_FS,DUST_VS,DUST_FS,SKY_VS,SKY_FS,NEB_VS,NEB_FS} from "./effects.js";
import {CRYSTAL_VS,FG_FS,BG_FS,BOKEH_VS,BOKEH_FS,OVERLAY_VS,OVERLAY_FS} from "./shaders.js";
import {FullScreenQuad} from "three/addons/postprocessing/Pass.js";
import * as THREE from "three";
export function atmosphere({renderer,geo,fgScene,ringScene,overlayScene,skyScene,RU,HALO_TUBE,HALO_SCALE,hashUnit,isMobile}){let dustScene,dustPts,causticMesh,lineMesh,halo,haloBg,haloThru,sky;
function buildDust() {
 const DUST_N=()=>isMobile()?650:820;
  dustScene = new THREE.Scene();
  const n = DUST_N();
  const seed = new Float32Array(n * 4);
  for (let k = 0; k < n * 4; k++) seed[k] = hashUnit(k, 61);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute('aSeed', new THREE.BufferAttribute(seed, 4));
  dustPts = new THREE.Points(g, new THREE.ShaderMaterial({
    uniforms: {
      ...RU, uTime: { value: 0 }, uCenter: { value: new THREE.Vector3() }, uBox: { value: 600 }, uFocus: { value: 200 }, uAper: { value: 30 }, uDpr: { value: 1 }, uMaxPx: { value: 60 },
      uDust: { value: new THREE.Color() }, uDustHot: { value: new THREE.Color() }, uGain: { value: 0.6 }, uRayBoost: { value: 3 },
    },
    vertexShader: DUST_VS, fragmentShader: DUST_FS, transparent: true, depthTest: true, depthWrite: false, blending: THREE.AdditiveBlending,
  }));
  dustPts.frustumCulled = false;
  dustScene.add(dustPts);
}
function overlayMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: {
      tDepth: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uNear: { value: 1 }, uFar: { value: 1000 },
      uSpots: { value: Array.from({ length: 24 }, () => new THREE.Vector4()) }, uSpotN: { value: 0 }, uShift: { value: new THREE.Vector2() }, uTime: { value: 0 },
      uCol: { value: new THREE.Color() }, uShadow: { value: new THREE.Color() }, uGain: { value: 0.5 }, uShade: { value: 0 }, uSize: { value: 100 },
    },
    vertexShader: OVERLAY_VS, fragmentShader: OVERLAY_FS, transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
  });
}
function buildOverlay() {
  causticMesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), overlayMaterial());
  causticMesh.frustumCulled = false;
  causticMesh.renderOrder = 1;
  overlayScene.add(causticMesh);
  const g = new THREE.BufferGeometry();
  lineMesh = new THREE.Mesh(g, new THREE.ShaderMaterial({
    uniforms: {
      ...depthUniforms(), ...RU, uDpr: { value: 1 }, uTime: { value: 0 }, uFocus: { value: 200 }, uPulse: { value: 1 }, uLight: { value: 0 },
      uDual: { value: new THREE.Color() }, uRayCol: { value: new THREE.Color() }, uRaySpark: { value: 0 }, uGlow: { value: 1 },
    },
    vertexShader: LINE_VS, fragmentShader: LINE_FS, transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
  }));
  lineMesh.frustumCulled = false;
  lineMesh.renderOrder = 5;
  overlayScene.add(lineMesh);
  halo = new THREE.Mesh(geo.halo, new THREE.MeshBasicMaterial({ color: '#FFFFFF', transparent: true, opacity: HALO_A, depthWrite: false }));
  halo.frustumCulled = false;
  fgScene.add(halo);
  haloThru = new THREE.Mesh(geo.halo, new THREE.MeshBasicMaterial({ color: '#FFFFFF', transparent: true, opacity: HALO_THRU, depthWrite: false, depthFunc: THREE.GreaterDepth }));
  haloThru.frustumCulled = false;
  fgScene.add(haloThru);
  haloBg = new THREE.Mesh(geo.halo, new THREE.ShaderMaterial({
    uniforms: { ...depthUniforms(), uCol: { value: new THREE.Color() }, uAlpha: { value: HALO_A } },
    vertexShader: RING_VS, fragmentShader: RING_FS, transparent: true, depthTest: false, depthWrite: false,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
  }));
  haloBg.frustumCulled = false;
  haloBg.visible = false;
  ringScene.add(haloBg);
}
const HALO_A = 0.9;
const HALO_THRU = 0.5;
const depthUniforms = () => ({ tDepth: { value: null }, tCoc: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uNear: { value: 1 }, uFar: { value: 1000 } });
const SKY_R = 1500;
const NEB_W = 1024;
function bakeNebula() {
  const rt = new THREE.WebGLRenderTarget(NEB_W, NEB_W / 2, { depthBuffer: false, wrapS: THREE.RepeatWrapping, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
  const mat = new THREE.ShaderMaterial({ uniforms: { uBandN: { value: new THREE.Vector3(0.32, 0.88, 0.35).normalize() } }, vertexShader: NEB_VS, fragmentShader: NEB_FS, depthTest: false, depthWrite: false });
  const quad = new FullScreenQuad(mat);
  const prev = renderer.getRenderTarget();
  renderer.setRenderTarget(rt);
  quad.render(renderer);
  renderer.setRenderTarget(prev);
  quad.dispose();
  mat.dispose();
  return rt;
}
function buildSky() {
  const nebula = bakeNebula();
  sky = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), new THREE.ShaderMaterial({
    uniforms: {
      tDepth: { value: null }, tBlur: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uBlurOn: { value: 0 }, uBg: { value: new THREE.Color() },
      uC1: { value: new THREE.Color() }, uC2: { value: new THREE.Color() }, uC3: { value: new THREE.Color() }, uNeb: { value: new THREE.Color() },
      tNeb: { value: nebula.texture }, uGain: { value: 1 }, uNebGain: { value: 0.1 }, uTime: { value: 0 },
      uTwinkle: { value: 1 }, uPx: { value: 0.001 }, uDpr: { value: 1 }, uLight: { value: 0 },
    },
    vertexShader: SKY_VS, fragmentShader: SKY_FS, side: THREE.BackSide, transparent: true, depthTest: false, depthWrite: false,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
  }));
  sky.material.addEventListener('dispose', () => nebula.dispose());
  sky.frustumCulled = false;
  sky.scale.setScalar(SKY_R);
  skyScene.add(sky);
}
buildDust();buildOverlay();buildSky();return {dustScene,dustPts,causticMesh,lineMesh,halo,haloBg,haloThru,sky}}
