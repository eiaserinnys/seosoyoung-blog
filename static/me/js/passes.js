import {GOD_FS,BRIGHT_FS,STREAK_FS,FLARE_FS} from "./effects.js";
import {VS_QUAD,PRE_FS,GATHER_TAPS,HEX_TAPS,GATHER_FS,POST_FS,COMP_FS,COPY_FS,LENS_FS} from "./shaders.js";
import * as THREE from "three";
import {EffectComposer} from "three/addons/postprocessing/EffectComposer.js";
import {ShaderPass} from "three/addons/postprocessing/ShaderPass.js";
import {UnrealBloomPass} from "three/addons/postprocessing/UnrealBloomPass.js";
import {OutputPass} from "three/addons/postprocessing/OutputPass.js";
import {FXAAShader} from "three/addons/shaders/FXAAShader.js";
import {Pass,FullScreenQuad} from "three/addons/postprocessing/Pass.js";
export function passes({camera,bgScene,fgScene,frontScene,dustScene,dustPts,skyScene,sky,ringScene,haloBg,overlayScene,bgColor,RU}){
class BgPass extends Pass {
  constructor() {
    super();
    this.needsSwap = false;
    this.dpr = 1;
    this.on = true;
    this.maxR = 10;
    this.rtBg = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(1, 1) });
    this.rtDof = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false });
    const mat = (fragmentShader, uniforms) => new THREE.ShaderMaterial({ uniforms, vertexShader: VS_QUAD, fragmentShader, depthTest: false, depthWrite: false });
    this.pre = mat(PRE_FS, { tColor: { value: null }, uSrcTexel: { value: new THREE.Vector2() }, uTap: { value: 0.5 }, uMaxR: { value: 10 } });
    this.gather = mat(GATHER_FS, { tPre: { value: null }, uTexel: { value: new THREE.Vector2() }, uSoft: { value: 0.5 }, uTap: { value: GATHER_TAPS } });
    this.post = mat(POST_FS, { tBlur: { value: null }, tPre: { value: null }, uTexel: { value: new THREE.Vector2() }, uHex: { value: HEX_TAPS } });
    this.comp = mat(COMP_FS, { tColor: { value: null }, tDof: { value: null }, uOn: { value: 1 }, uMaxR: { value: 10 } });
    this.rays = new THREE.ShaderMaterial({
      uniforms: { ...RU, uRayCol: { value: new THREE.Color() }, uRayCol2: { value: new THREE.Color() }, uRayGain: { value: 0.2 }, uRayShadow: { value: 0 } },
      vertexShader: VS_QUAD, fragmentShader: GOD_FS, depthTest: false, depthWrite: false, transparent: true,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    });
    this.raysOn = true;
    this.quad = new FullScreenQuad(this.pre);
    const rt = () => new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false });
    this.rtPre = rt();
    this.rtGather = rt();
    this.rtPost = rt();
    this.full = new THREE.Vector2(1, 1);
  }
  setSize(w, h) {
    this.full.set(w, h);
    this.rtBg.setSize(w, h);
    this.rtDof.setSize(w, h);
    const lw = Math.max(1, Math.round(w / this.dpr / 2)), lh = Math.max(1, Math.round(h / this.dpr / 2));
    [this.rtPre, this.rtGather, this.rtPost].forEach((r) => r.setSize(lw, lh));
    this.pre.uniforms.uSrcTexel.value.set(1 / w, 1 / h);
    this.pre.uniforms.uTap.value = this.dpr / 2;
    this.gather.uniforms.uTexel.value.set(1 / lw, 1 / lh);
    this.post.uniforms.uTexel.value.set(1 / lw, 1 / lh);
  }
  draw(renderer, material, target) {
    this.quad.material = material;
    renderer.setRenderTarget(target);
    this.quad.render(renderer);
  }
  render(renderer) {
    renderer.setRenderTarget(this.rtBg);
    renderer.setClearColor(bgColor, 1);
    renderer.clear();
    const ac = renderer.autoClear;
    renderer.autoClear = false;
    renderer.render(bgScene, camera);
    renderer.autoClear = ac;
    this.pre.uniforms.uMaxR.value = this.maxR;
    this.comp.uniforms.uMaxR.value = this.maxR;
    this.pre.uniforms.tColor.value = this.rtBg.texture;
    this.comp.uniforms.tColor.value = this.rtBg.texture;
    this.comp.uniforms.uOn.value = this.on ? 1 : 0;
    if (this.on) {
      this.draw(renderer, this.pre, this.rtPre);
      this.gather.uniforms.tPre.value = this.rtPre.texture;
      this.draw(renderer, this.gather, this.rtGather);
      this.post.uniforms.tBlur.value = this.rtGather.texture;
      this.post.uniforms.tPre.value = this.rtPre.texture;
      this.draw(renderer, this.post, this.rtPost);
      this.comp.uniforms.tDof.value = this.rtPost.texture;
    }
    this.draw(renderer, this.comp, this.rtDof);
    renderer.autoClear = false;
    if (sky.visible) renderer.render(skyScene, camera);
    if (this.raysOn) this.draw(renderer, this.rays, this.rtDof);
    renderer.setRenderTarget(this.rtDof);
    renderer.render(overlayScene, camera);
    if (haloBg.visible) renderer.render(ringScene, camera);
    renderer.autoClear = ac;
  }
  dispose() {
    [this.rtBg, this.rtDof, this.rtPre, this.rtGather, this.rtPost, this.pre, this.gather, this.post, this.comp, this.rays, this.quad].forEach((d) => d.dispose());
  }
}
class FgPass extends Pass {
  constructor() {
    super();
    this.copy = new THREE.ShaderMaterial({
      uniforms: { tColor: { value: null }, tDepth: { value: null } },
      vertexShader: VS_QUAD, fragmentShader: COPY_FS, depthTest: true, depthWrite: true, depthFunc: THREE.AlwaysDepth,
    });
    this.quad = new FullScreenQuad(this.copy);
  }
  dispose() {
    this.copy.dispose();
    this.quad.dispose();
  }
  render(renderer, writeBuffer) {
    this.copy.uniforms.tColor.value = this.bgPass.rtDof.texture;
    this.copy.uniforms.tDepth.value = this.bgPass.rtBg.depthTexture;
    renderer.setRenderTarget(writeBuffer);
    renderer.setClearColor(bgColor, 1);
    renderer.clear();
    const ac = renderer.autoClear;
    renderer.autoClear = false;
    this.quad.render(renderer);
    renderer.render(fgScene, camera);
    renderer.render(frontScene, camera);
    if (dustPts.visible) renderer.render(dustScene, camera);
    renderer.autoClear = ac;
  }
}
class FxPass extends Pass {
  constructor() {
    super();
    const rt = () => new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false });
    this.rtA = rt();
    this.rtB = rt();
    const mat = (fragmentShader, uniforms) => new THREE.ShaderMaterial({ uniforms, vertexShader: VS_QUAD, fragmentShader, depthTest: false, depthWrite: false });
    this.bright = mat(BRIGHT_FS, { tDiffuse: { value: null }, uTexel: { value: new THREE.Vector2() }, uTh: { value: 1.25 } });
    this.streak = mat(STREAK_FS, { tSrc: { value: null }, uTexel: { value: new THREE.Vector2() }, uStep: { value: 1 } });
    this.flare = mat(FLARE_FS, {
      tDiffuse: { value: null }, tStreak: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uDpr: { value: 1 },
      uSrc: { value: Array.from({ length: 6 }, () => new THREE.Vector4()) }, uSrcN: { value: 0 }, uLight: { value: new THREE.Vector4() }, uGhostSel: { value: new THREE.Vector4() },
      uStreakCol: { value: new THREE.Color() }, uStarCol: { value: new THREE.Color() }, uGhost: { value: Array.from({ length: 4 }, () => new THREE.Color()) }, uRingCol: { value: new THREE.Color() },
      uStarN: { value: 4 }, uStarRot: { value: 0 }, uStreakGain: { value: 4 }, uMix: { value: 0 }, uGain: { value: 1 }, uSlim: { value: 1 },
    });
    this.quad = new FullScreenQuad(this.flare);
    this.slim = 1;
  }
  dispose() {
    [this.rtA, this.rtB, this.bright, this.streak, this.flare, this.quad].forEach(d => d.dispose());
  }
  setSize(w, h) {
    const sw = Math.max(1, w >> 2), sh = Math.max(1, h >> 1);
    this.rtA.setSize(sw, sh);
    this.rtB.setSize(sw, sh);
    this.bright.uniforms.uTexel.value.set(1 / w, 1 / h);
    this.streak.uniforms.uTexel.value.set(1 / sw, 1 / sh);
    this.flare.uniforms.uRes.value.set(w, h);
  }
  draw(renderer, material, target) {
    this.quad.material = material;
    renderer.setRenderTarget(target);
    this.quad.render(renderer);
  }
  render(renderer, writeBuffer, readBuffer) {
    this.bright.uniforms.tDiffuse.value = readBuffer.texture;
    this.draw(renderer, this.bright, this.rtA);
    let src = this.rtA, dst = this.rtB;
    for (const step of [1, 4 * this.slim, 13 * this.slim]) {
      this.streak.uniforms.tSrc.value = src.texture;
      this.streak.uniforms.uStep.value = step;
      this.draw(renderer, this.streak, dst);
      [src, dst] = [dst, src];
    }
    this.flare.uniforms.tDiffuse.value = readBuffer.texture;
    this.flare.uniforms.tStreak.value = src.texture;
    this.draw(renderer, this.flare, this.renderToScreen ? null : writeBuffer);
  }
}
class LensPass extends Pass {
  constructor() {
    super();
    this.mat = new THREE.ShaderMaterial({
      uniforms: { tDiffuse: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uGrain: { value: 0.012 }, uVig: { value: 0.7 }, uEdge: { value: new THREE.Vector3() }, uSeed: { value: 0 } },
      vertexShader: VS_QUAD, fragmentShader: LENS_FS, depthTest: false, depthWrite: false,
    });
    this.quad = new FullScreenQuad(this.mat);
  }
  dispose() {
    this.mat.dispose();
    this.quad.dispose();
  }
  setSize(w, h) { this.mat.uniforms.uRes.value.set(w, h); }
  render(renderer, writeBuffer, readBuffer) {
    this.mat.uniforms.tDiffuse.value = readBuffer.texture;
    renderer.setRenderTarget(this.renderToScreen ? null : writeBuffer);
    this.quad.render(renderer);
  }
}
return {BgPass,FgPass,FxPass,LensPass}}

export function disposeLayers(geometries, layers) {
 const resources=new Set(geometries);
 for(const layer of layers){
  layer.traverse(mesh=>{
   if(mesh.geometry)resources.add(mesh.geometry);
   if(mesh.material)resources.add(mesh.material);
   if(mesh.isInstancedMesh)mesh.dispose();
  });
 }
 resources.forEach(resource=>resource.dispose());
}
