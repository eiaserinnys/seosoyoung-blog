import * as THREE from "three";
import {GLSL_UTIL} from "./shaders.js";
export const RAY_GLSL = `
  uniform vec2 uRaySrc; uniform float uRayTilt; uniform float uRayTime; uniform float uAspect; uniform float uRaySoft;
  float rh(float n) { return fract(sin(n * 91.345) * 47453.53); }
  float vnoise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float n = i.x + i.y * 57.0;
    return mix(mix(rh(n), rh(n + 1.0), f.x), mix(rh(n + 57.0), rh(n + 58.0), f.x), f.y);
  }
  float fbm(vec2 p) { return 0.55 * vnoise(p) + 0.3 * vnoise(p * 2.03 + 1.7) + 0.15 * vnoise(p * 4.01 + 3.1); }
  float rayField(vec2 uv) {
    vec2 d = (uv - uRaySrc) * vec2(uAspect, 1.0);
    float dist = length(d);
    float ang = atan(d.x, -d.y) - uRayTilt;
    float acc = 0.0;
    for (int k = 0; k < 7; k++) {
      float fk = float(k);
      float a0 = (fk - 3.0) * 0.15 + 0.05 * sin(uRayTime * 0.11 + fk * 1.9);
      float w = (0.02 + 0.032 * rh(fk + 2.0) + 0.008 * sin(uRayTime * 0.23 + fk)) * (1.0 + 0.8 * uRaySoft);
      float x = abs(ang - a0) / w;
      float sharp = 1.0 - smoothstep(0.0, 1.0, x);
      float band = mix(sharp * sharp, exp(-x * x * 4.0), uRaySoft);
      acc += band * (0.45 + 0.55 * rh(fk + 7.0));
    }
    float n1 = fbm(vec2(ang * 7.0 + uRayTime * 0.035, dist * 2.2 - uRayTime * 0.09));
    float n2 = fbm(vec2(ang * 19.0 - uRayTime * 0.05, dist * 5.0 - uRayTime * 0.16));
    float wave = 0.5 + 0.5 * sin(ang * 36.0 + uRayTime * 0.6 + dist * 4.0);
    acc *= (0.35 + 0.9 * n1) * (0.7 + 0.3 * n2) * (0.85 + 0.15 * wave);
    return acc * smoothstep(0.02, 0.45, dist) * exp(-dist * 0.7);
  }`;
export const LINE_VS = `
  attribute vec3 aA; attribute vec3 aB; attribute float aSide; attribute float aEnd; attribute vec4 aCol; attribute float aW; attribute float aDash;
  attribute vec2 aS; attribute vec4 aFib; attribute vec2 aMode;
  uniform vec2 uRes;
  varying vec4 vCol; varying float vD; varying float vHalf; varying float vZ; varying float vT; varying float vDash;
  varying float vS; varying vec4 vFib; varying vec2 vMode;
  void main() {
    vec4 ca = projectionMatrix * modelViewMatrix * vec4(aA, 1.0);
    vec4 cb = projectionMatrix * modelViewMatrix * vec4(aB, 1.0);
    vec4 c = aEnd < 0.5 ? ca : cb;
    vec2 sa = ca.xy / max(ca.w, 1e-3) * uRes * 0.5;
    vec2 sb = cb.xy / max(cb.w, 1e-3) * uRes * 0.5;
    vec2 dir = sb - sa;
    float len = length(dir);
    dir = len > 1e-4 ? dir / len : vec2(1.0, 0.0);
    vec2 nrm = vec2(-dir.y, dir.x);
    float hw = aMode.x > 0.5 ? aW * 3.2 + 2.0 : aW * 0.5 + 1.0;
    c.xy += nrm * aSide * hw / (uRes * 0.5) * c.w;
    vD = aSide * hw;
    vHalf = aW * 0.5;
    vCol = aCol;
    vT = aEnd * len;
    vDash = aDash;
    vS = aEnd < 0.5 ? aS.x : aS.y;
    vFib = aFib;
    vMode = aMode;
    vec4 mv = modelViewMatrix * vec4(aEnd < 0.5 ? aA : aB, 1.0);
    vZ = -mv.z;
    gl_Position = c;
  }`;
export const LINE_FS = `
  #include <packing>
  uniform sampler2D tDepth; uniform sampler2D tCoc; uniform vec2 uRes; uniform float uNear; uniform float uFar; uniform float uDpr;
  uniform float uTime; uniform float uFocus; uniform float uPulse; uniform float uLight; uniform vec3 uDual; uniform vec3 uRayCol; uniform float uRaySpark; uniform float uGlow;
  varying vec4 vCol; varying float vD; varying float vHalf; varying float vZ; varying float vT; varying float vDash;
  varying float vS; varying vec4 vFib; varying vec2 vMode;
  ${RAY_GLSL}
  float bead(float x, float w) { return exp(-x * x / (w * w)); }
  float comet(float s, float dir, float v, float ph, float sp) {
    float u = fract((uTime * v - s * dir) / sp - ph) * sp;
    return exp(-u / 7.0) * smoothstep(0.0, 1.4, u);
  }
  void main() {
    vec2 suv = gl_FragCoord.xy / uRes;
    float sceneZ = -perspectiveDepthToViewZ(texture2D(tDepth, suv).x, uNear, uFar);
    float through = 1.0;
    if (vZ > sceneZ + 0.8) {
      float k = texture2D(tCoc, suv).a;
      if (k > -0.05) discard;
      through = mix(1.0, 0.55, smoothstep(0.05, 0.35, -k));
    }
    float d = abs(vD);
    float dash = vDash > 0.5 ? smoothstep(0.32, 0.42, abs(fract(vT / (9.0 * uDpr)) - 0.5) * 2.0) * 0.85 + 0.15 : 1.0;
    if (vMode.x < 0.5) {
      float a = clamp(vHalf + 0.5 - d, 0.0, 1.0) * dash * vCol.a;
      a *= 1.0 - 0.62 * smoothstep(uFocus + 40.0, uFocus + 460.0, vZ);
      float spark = 0.0;
      if (uRaySpark > 0.0) {
        float tw = 0.5 + 0.5 * sin(uTime * 2.3 + vT * 0.11 + vZ * 0.07);
        spark = rayField(suv) * uRaySpark * (0.35 + 0.95 * tw * tw);
      }
      vec3 col = uLight > 0.5 ? mix(vCol.rgb, uRayCol, clamp(spark * 1.6, 0.0, 0.8)) : vCol.rgb + uRayCol * spark * 2.4;
      a = min(1.0, a * (1.0 + spark * 1.2)) * through;
      gl_FragColor = vec4(col * a, a);
      return;
    }
    float L = vFib.x, s = vS;
    float core = bead(d, 0.85 * vHalf + 0.35 * uDpr);
    float glow = bead(d, 3.0 * vHalf + 1.2 * uDpr) * (uLight > 0.5 ? 0.28 : 0.42) * uGlow * uGlow;
    float inside = smoothstep(vFib.y * 0.72, vFib.y, s) * smoothstep(vFib.z * 0.72, vFib.z, L - s);
    float tip = (bead(s - vFib.y, 2.4) + bead(L - vFib.z - s, 2.4)) * uGlow;
    float sp = 44.0, v = 18.0 * uPulse;
    float pa = 0.0, pb = 0.0;
    if (vMode.x < 1.5) {
      pa = comet(s, vMode.y, v, vFib.w, sp);
    } else if (vMode.x < 2.5) {
      float br = 0.55 + 0.45 * sin(uTime * 1.6 + vFib.w * 6.2831);
      pa = (comet(s, 1.0, v * 0.6, vFib.w, sp) + comet(s, -1.0, v * 0.6, vFib.w + 0.5, sp)) * br;
    } else {
      pa = comet(s, 1.0, v * 0.8, vFib.w, sp);
      pb = comet(s, -1.0, v * 0.8, vFib.w + 0.5, sp);
    }
    pa *= uPulse * inside * uGlow; pb *= uPulse * inside * uGlow;
    float coreD = core * mix(0.35, 1.0, dash);
    float body = (coreD * 0.95 + glow) * inside;
    float pulse = core * 1.7 + glow * 1.5;
    vec3 hotA = uLight > 0.5 ? vCol.rgb : mix(vCol.rgb, vec3(1.0), 0.3);
    vec3 rgb = vCol.rgb * (body + tip * (core * 0.6 + glow * 0.5)) + (hotA * pa + uDual * pb) * pulse;
    float a = clamp(coreD * inside + tip * core * 0.6 + glow * inside * (uLight > 0.5 ? 0.9 : 0.25) + (pa + pb) * core * (uLight > 0.5 ? 1.0 : 0.4), 0.0, 1.0);
    gl_FragColor = vec4(rgb * vCol.a * through, a * vCol.a * through);
  }`;
export const RING_VS = `
  varying float vZ;
  void main() { vec4 mv = modelViewMatrix * vec4(position, 1.0); vZ = -mv.z; gl_Position = projectionMatrix * mv; }`;
export const RING_FS = `
  #include <packing>
  uniform sampler2D tDepth; uniform sampler2D tCoc; uniform vec2 uRes; uniform float uNear; uniform float uFar; uniform vec3 uCol; uniform float uAlpha;
  varying float vZ;
  void main() {
    vec2 suv = gl_FragCoord.xy / uRes;
    float sceneZ = -perspectiveDepthToViewZ(texture2D(tDepth, suv).x, uNear, uFar);
    float a = uAlpha;
    if (vZ > sceneZ + 0.8) {
      float k = texture2D(tCoc, suv).a;
      if (k > -0.05) discard;
      a *= mix(1.0, 0.55, smoothstep(0.05, 0.35, -k));
    }
    gl_FragColor = vec4(uCol * a, a);
  }`;
export const GOD_FS = `
  uniform vec3 uRayCol; uniform vec3 uRayCol2; uniform float uRayGain; uniform float uRayShadow;
  varying vec2 vUv;
  ${RAY_GLSL}
  void main() {
    float r = rayField(vUv);
    vec3 col = mix(uRayCol2, uRayCol, smoothstep(0.1, 0.95, vUv.y));
    float haze = exp(-length((vUv - uRaySrc) * vec2(uAspect, 1.0)) * 1.6) * 0.35;
    gl_FragColor = vec4(col * (r + haze) * uRayGain, uRayShadow * (1.0 - clamp(r * 1.4, 0.0, 1.0)) * smoothstep(0.0, 0.6, vUv.y));
  }`;
export const DUST_VS = `
  attribute vec4 aSeed;
  uniform float uTime; uniform vec3 uCenter; uniform float uBox; uniform float uFocus; uniform float uAper; uniform float uDpr; uniform float uMaxPx;
  varying float vA; varying float vRay; varying float vBig;
  ${RAY_GLSL}
  void main() {
    vec3 s = aSeed.xyz;
    vec3 drift = vec3(sin(uTime * (0.05 + 0.05 * aSeed.w) + s.x * 40.0) * 7.0, uTime * (0.7 + 1.4 * aSeed.w), cos(uTime * (0.04 + 0.05 * s.y) + s.z * 30.0) * 7.0);
    vec3 local = mod(s * uBox + drift - uCenter + 0.5 * uBox, uBox) - 0.5 * uBox;
    vec4 mv = viewMatrix * vec4(uCenter + local, 1.0);
    float depth = -mv.z;
    vec4 clip = projectionMatrix * mv;
    gl_Position = clip;
    float base = (1.5 + 2.2 * aSeed.w * aSeed.w) * uDpr;
    float size = clamp(base + uAper * abs(depth - uFocus) / max(depth, 1.0), base, uMaxPx);
    gl_PointSize = size;
    float edge = max(max(abs(local.x), abs(local.y)), abs(local.z)) / uBox;
    vA = (1.0 - smoothstep(0.36, 0.5, edge)) * smoothstep(8.0, 46.0, depth) * clamp(base * base * 2.4 / (size * size), 0.05, 1.0);
    vA *= 0.72 + 0.28 * sin(uTime * (0.9 + 2.2 * aSeed.w) + s.x * 50.0);
    vRay = rayField(clip.xy / clip.w * 0.5 + 0.5);
    vBig = smoothstep(base * 2.0, base * 6.0, size);
  }`;
export const DUST_FS = `
  uniform vec3 uDust; uniform vec3 uDustHot; uniform float uGain; uniform float uRayBoost;
  varying float vA; varying float vRay; varying float vBig;
  void main() {
    vec2 q = gl_PointCoord * 2.0 - 1.0;
    float r = length(q);
    if (r > 1.0) discard;
    float soft = exp(-r * r * 3.2);
    float disc = smoothstep(1.0, 0.84, r) * (0.5 + 0.5 * smoothstep(0.5, 0.95, r));
    float hot = clamp(vRay * uRayBoost, 0.0, 2.5);
    vec3 col = mix(uDust, uDustHot, clamp(hot, 0.0, 1.0)) * (1.0 + 0.8 * hot);
    gl_FragColor = vec4(col, mix(soft, disc, vBig) * vA * uGain * (1.0 + 0.6 * hot));
  }`;
export const BRIGHT_FS = `
  uniform sampler2D tDiffuse; uniform vec2 uTexel; uniform float uTh;
  varying vec2 vUv;
  void main() {
    vec3 c = texture2D(tDiffuse, vUv + uTexel * vec2(-1.0, -0.5)).rgb + texture2D(tDiffuse, vUv + uTexel * vec2(1.0, -0.5)).rgb
      + texture2D(tDiffuse, vUv + uTexel * vec2(-1.0, 0.5)).rgb + texture2D(tDiffuse, vUv + uTexel * vec2(1.0, 0.5)).rgb;
    c *= 0.25;
    float l = max(max(c.r, c.g), c.b);
    gl_FragColor = vec4(c * smoothstep(uTh, uTh * 1.8, l), 1.0);
  }`;
export const STREAK_FS = `
  uniform sampler2D tSrc; uniform vec2 uTexel; uniform float uStep;
  varying vec2 vUv;
  void main() {
    vec3 acc = texture2D(tSrc, vUv).rgb;
    float ws = 1.0;
    for (int k = 1; k <= 6; k++) {
      float w = pow(0.8, float(k));
      vec2 o = vec2(float(k) * uStep * uTexel.x, 0.0);
      acc += (texture2D(tSrc, vUv + o).rgb + texture2D(tSrc, vUv - o).rgb) * w;
      ws += 2.0 * w;
    }
    gl_FragColor = vec4(acc / ws, 1.0);
  }`;
export const FLARE_FS = `
  uniform sampler2D tDiffuse; uniform sampler2D tStreak; uniform vec2 uRes; uniform float uDpr;
  uniform vec4 uSrc[6]; uniform int uSrcN; uniform vec4 uLight; uniform vec4 uGhostSel;
  uniform vec3 uStreakCol; uniform vec3 uStarCol; uniform vec3 uGhost[4]; uniform vec3 uRingCol;
  uniform float uStarN; uniform float uStarRot; uniform float uStreakGain; uniform float uMix; uniform float uGain; uniform float uSlim;
  varying vec2 vUv;
  float hexd(vec2 p, float r) { p = abs(p); return max(dot(p, vec2(0.8660254, 0.5)), p.y) - r; }
  vec3 ghostSet(vec2 px, vec2 src, float inten) {
    if (inten <= 0.001) return vec3(0.0);
    vec2 c = uRes * 0.5;
    float H = uRes.y;
    vec3 acc = vec3(0.0);
    for (int k = 0; k < 5; k++) {
      float t = k == 0 ? -0.34 : k == 1 ? -0.72 : k == 2 ? 0.46 : k == 3 ? -1.18 : 0.18;
      float r = H * (k == 0 ? 0.055 : k == 1 ? 0.1 : k == 2 ? 0.035 : k == 3 ? 0.15 : 0.022);
      vec2 q = px - (c + (src - c) * t);
      q = mat2(0.966, -0.259, 0.259, 0.966) * q;
      float d = hexd(q, r);
      float fill = 1.0 - smoothstep(-r * 0.5, 1.5 * uDpr, d);
      float edge = 1.0 - smoothstep(0.0, 2.2 * uDpr, abs(d + 1.5 * uDpr));
      vec3 g = k == 0 ? uGhost[0] : k == 1 ? uGhost[1] : k == 2 ? uGhost[2] : k == 3 ? uGhost[3] : uGhost[0];
      acc += g * (fill * 0.5 + edge * 0.5) * (k == 3 ? 0.55 : 1.0);
    }
    return acc * inten * 0.16;
  }
  vec3 glint(vec2 p, float inten, float scale) {
    float len = 95.0 * uDpr * scale;
    float w = 0.8 * uDpr;
    float s = 0.0;
    for (int m = 0; m < 6; m++) {
      if (float(m) >= uStarN) break;
      float a = uStarRot + 3.14159265 * float(m) / uStarN;
      vec2 d = vec2(cos(a), sin(a));
      s += exp(-abs(dot(p, vec2(-d.y, d.x))) / w) * exp(-abs(dot(p, d)) / len);
    }
    float streak = exp(-abs(p.y) / (1.1 * uDpr)) * exp(-abs(p.x) / (230.0 * uDpr * scale * uSlim));
    float wide = exp(-abs(p.y) / ((1.5 + 3.5 * uSlim) * uDpr)) * exp(-abs(p.x) / (120.0 * uDpr * scale * uSlim));
    float core = exp(-dot(p, p) / (30.0 * uDpr * uDpr * scale * scale));
    return (uStarCol * (s * 0.55 + core * 0.9) + uStreakCol * (streak * 0.95 + wide * 0.18)) * inten;
  }
  void main() {
    vec3 c = texture2D(tDiffuse, vUv).rgb;
    vec2 px = vUv * uRes;
    float sl = dot(texture2D(tStreak, vUv).rgb, vec3(0.3, 0.5, 0.2));
    vec3 add = uStreakCol * sl * uStreakGain;
    for (int k = 0; k < 6; k++) {
      if (k >= uSrcN) break;
      add += glint(px - uSrc[k].xy, uSrc[k].z, uSrc[k].w);
    }
    float H = uRes.y;
    vec2 lp = px - uLight.xy;
    float ld = length(lp) / H;
    add += uStreakCol * (exp(-ld * 5.5) * 0.35 + exp(-abs(lp.y) / ((1.2 + 1.8 * uSlim) * uDpr)) * exp(-abs(lp.x) / (0.55 * H * uSlim)) * 0.22) * uLight.z;
    add += ghostSet(px, uLight.xy, uLight.z) + ghostSet(px, uGhostSel.xy, uGhostSel.z);
    vec3 ring = vec3(exp(-pow((ld - 0.475) / 0.011, 2.0)), exp(-pow((ld - 0.462) / 0.011, 2.0)), exp(-pow((ld - 0.449) / 0.011, 2.0)));
    add += ring * uRingCol * uLight.z * 0.07;
    add *= uGain;
    if (uMix > 0.5) {
      float a = clamp(max(add.r, max(add.g, add.b)), 0.0, 0.85);
      c = mix(c, add / max(a, 1e-4) * 0.92, a * 0.62);
    } else {
      c += add;
    }
    gl_FragColor = vec4(c, 1.0);
  }`;
export const SKY_VS = `
  varying vec3 vDir;
  void main() {
    vDir = position;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }`;
export const SKY_FS = `
  uniform sampler2D tDepth; uniform sampler2D tBlur; uniform vec2 uRes; uniform float uBlurOn; uniform vec3 uBg;
  uniform vec3 uC1; uniform vec3 uC2; uniform vec3 uC3; uniform vec3 uNeb; uniform sampler2D tNeb;
  uniform float uGain; uniform float uNebGain; uniform float uTime; uniform float uTwinkle; uniform float uPx; uniform float uDpr; uniform float uLight;
  varying vec3 vDir;
  vec3 h3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
  vec3 faceUV(vec3 d) {
    vec3 a = abs(d);
    if (a.x >= a.y && a.x >= a.z) return vec3(d.yz / a.x, d.x > 0.0 ? 0.0 : 1.0);
    if (a.y >= a.z) return vec3(d.xz / a.y, d.y > 0.0 ? 2.0 : 3.0);
    return vec3(d.xy / a.z, d.z > 0.0 ? 4.0 : 5.0);
  }
  float cdf(float z) { return 1.0 / (1.0 + exp(-1.702 * z)); }
  float pixelCover(float d, float s) { return cdf((d + 0.5) / s) - cdf((d - 0.5) / s); }
  vec4 star(vec2 g, vec2 c, vec3 fu, float density, vec2 flux, float shape, float sigma, float seed, float devPx, float margin) {
    vec3 h = h3(vec3(c, fu.z * 131.0 + seed));
    if (h.x > density) return vec4(0.0);
    vec3 h2 = h3(vec3(c + 17.3, fu.z * 17.0 + seed * 3.1));
    vec2 o = (g - c - margin - (1.0 - 2.0 * margin) * h2.xy) * devPx;
    float s = sigma * uDpr;
    if (max(abs(o.x), abs(o.y)) > 0.5 + 3.0 * s) return vec4(0.0);
    float lum = (flux.x + flux.y * pow(h.y, shape)) * pixelCover(o.x, s) * pixelCover(o.y, s);
    lum *= 1.0 - uTwinkle * 0.38 * (0.5 + 0.5 * sin(uTime * (1.3 + 3.1 * h.x) + h.z * 6.2831));
    vec3 col = h.z < 0.4 ? uC1 : (h.z < 0.75 ? uC2 : uC3);
    return vec4(col * lum, lum);
  }
  float cellDevPx(vec3 fu, float cells) { return (2.0 / cells) / (1.0 + 0.5 * dot(fu.xy, fu.xy)) / uPx * uDpr; }
  vec4 starsDense(vec3 fu, float cells, float density, vec2 flux, float shape, float sigma, float seed) {
    vec2 g = (fu.xy * 0.5 + 0.5) * cells;
    float px = cellDevPx(fu, cells);
    vec2 b = floor(g - 0.5);
    return star(g, b, fu, density, flux, shape, sigma, seed, px, 0.0) + star(g, b + vec2(1.0, 0.0), fu, density, flux, shape, sigma, seed, px, 0.0)
         + star(g, b + vec2(0.0, 1.0), fu, density, flux, shape, sigma, seed, px, 0.0) + star(g, b + vec2(1.0, 1.0), fu, density, flux, shape, sigma, seed, px, 0.0);
  }
  vec4 starsSparse(vec3 fu, float cells, float density, vec2 flux, float shape, float sigma, float seed) {
    vec2 g = (fu.xy * 0.5 + 0.5) * cells;
    return star(g, floor(g), fu, density, flux, shape, sigma, seed, cellDevPx(fu, cells), 0.15);
  }
  void main() {
    vec2 uv = gl_FragCoord.xy / uRes;
    if (texture2D(tDepth, uv).x < 0.99999) discard;
    vec3 d = normalize(vDir);
    vec3 fu = faceUV(d);
    vec4 st = starsDense(fu, 340.0, 0.68, vec2(0.11, 0.24), 3.0, 0.3, 1.0)
            + starsSparse(fu, 130.0, 0.5, vec2(0.22, 0.5), 4.0, 0.36, 2.0)
            + starsSparse(fu, 38.0, 0.3, vec2(0.6, 1.0), 2.0, 0.55, 3.0);
    float neb = texture2D(tNeb, vec2(atan(d.x, d.z) * 0.15915494 + 0.5, asin(clamp(d.y, -1.0, 1.0)) * 0.31830989 + 0.5)).r;
    float cover = uBlurOn > 0.5 ? clamp(length(texture2D(tBlur, uv).rgb - uBg) * 7.0, 0.0, 1.0) : 0.0;
    float keep = 1.0 - 0.85 * cover;
    if (uLight > 0.5) {
      float a = clamp(st.a * uGain + neb * uNebGain, 0.0, 0.6) * keep;
      vec3 tint = st.a > 0.0001 ? mix(uNeb, st.rgb / st.a, clamp(st.a * uGain / max(a, 1e-4), 0.0, 1.0)) : uNeb;
      gl_FragColor = vec4(tint * a, a);
    } else {
      gl_FragColor = vec4((st.rgb * uGain + uNeb * neb * uNebGain) * keep, 0.0);
    }
  }`;
export const NEB_VS = `
  varying vec2 vUv;
  void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
export const NEB_FS = `
  uniform vec3 uBandN;
  varying vec2 vUv;
  float h1(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
  float vnoise(vec3 p) {
    vec3 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(h1(i), h1(i + vec3(1, 0, 0)), f.x), mix(h1(i + vec3(0, 1, 0)), h1(i + vec3(1, 1, 0)), f.x), f.y),
               mix(mix(h1(i + vec3(0, 0, 1)), h1(i + vec3(1, 0, 1)), f.x), mix(h1(i + vec3(0, 1, 1)), h1(i + vec3(1, 1, 1)), f.x), f.y), f.z);
  }
  float fbm(vec3 p) { float a = 0.5, s = 0.0; for (int k = 0; k < 4; k++) { s += a * vnoise(p); p = p * 2.03 + 7.1; a *= 0.5; } return s; }
  void main() {
    float lon = (vUv.x * 2.0 - 1.0) * 3.14159265, lat = (vUv.y - 0.5) * 3.14159265;
    vec3 d = vec3(cos(lat) * sin(lon), sin(lat), cos(lat) * cos(lon));
    float l = dot(d, uBandN);
    float neb = exp(-l * l * 7.5) * fbm(d * 2.6) * (0.55 + 0.45 * fbm(d * 7.3 + 3.7));
    gl_FragColor = vec4(neb, 0.0, 0.0, 1.0);
  }`;
