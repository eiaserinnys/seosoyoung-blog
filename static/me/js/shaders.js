import * as THREE from "three";
export const VS_QUAD = `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
export const PRE_FS = `
  uniform sampler2D tColor; uniform vec2 uSrcTexel; uniform float uTap; uniform float uMaxR;
  varying vec2 vUv;
  float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
  void main() {
    vec2 o = uSrcTexel * uTap;
    vec4 s0 = texture2D(tColor, vUv + vec2(-o.x, -o.y)), s1 = texture2D(tColor, vUv + vec2(o.x, -o.y));
    vec4 s2 = texture2D(tColor, vUv + vec2(-o.x, o.y)), s3 = texture2D(tColor, vUv + vec2(o.x, o.y));
    float k0 = s0.a * uMaxR, k1 = s1.a * uMaxR, k2 = s2.a * uMaxR, k3 = s3.a * uMaxR;
    float w0 = (abs(k0) + 0.2) / (1.0 + luma(s0.rgb)), w1 = (abs(k1) + 0.2) / (1.0 + luma(s1.rgb));
    float w2 = (abs(k2) + 0.2) / (1.0 + luma(s2.rgb)), w3 = (abs(k3) + 0.2) / (1.0 + luma(s3.rgb));
    vec3 avg = (s0.rgb * w0 + s1.rgb * w1 + s2.rgb * w2 + s3.rgb * w3) / (w0 + w1 + w2 + w3);
    float kmin = min(min(k0, k1), min(k2, k3)), kmax = max(max(k0, k1), max(k2, k3));
    gl_FragColor = vec4(avg, -kmin > kmax ? kmin : kmax);
  }`;
export const GATHER_TAPS = (() => {
  const out = [];
  for (let ring = 1; ring <= 3; ring++) {
    for (let k = 0; k < 6 * ring; k++) {
      const a = (Math.PI * 2 * (k + 0.5 * (ring - 1))) / (6 * ring);
      out.push(new THREE.Vector3(Math.cos(a), Math.sin(a), ring));
    }
  }
  return out;
})();
export const HEX_TAPS = Array.from({ length: 6 }, (_, i) => new THREE.Vector2(Math.cos(i * Math.PI / 3 + Math.PI / 6), Math.sin(i * Math.PI / 3 + Math.PI / 6)));
export const GATHER_FS = `
  uniform sampler2D tPre; uniform vec2 uTexel; uniform float uSoft; uniform vec3 uTap[36];
  varying vec2 vUv;
  float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
  void main() {
    vec4 s0 = texture2D(tPre, vUv);
    float r0 = abs(s0.a);
    if (r0 < 0.5) { gl_FragColor = vec4(0.0); return; }
    float w0 = 1.0 / (1.0 + uSoft * luma(s0.rgb));
    vec3 acc = s0.rgb * w0;
    float wsum = w0;
    float rings = r0 < 1.5 ? 1.0 : (r0 < 3.0 ? 2.0 : 3.0);
    int count = r0 < 1.5 ? 6 : (r0 < 3.0 ? 18 : 36);
    for (int i = 0; i < 36; i++) {
      if (i >= count) break;
      vec3 tap = uTap[i];
      float dist = tap.z / rings * r0;
      vec4 s = texture2D(tPre, vUv + tap.xy * dist * uTexel);
      float cover = s.a < s0.a ? abs(s.a) : min(abs(s.a), r0);
      float w = clamp(cover - dist + 1.0, 0.0, 1.0) / (1.0 + uSoft * luma(s.rgb));
      acc += s.rgb * w;
      wsum += w;
    }
    gl_FragColor = vec4(acc / wsum, 1.0);
  }`;
export const POST_FS = `
  uniform sampler2D tBlur; uniform sampler2D tPre; uniform vec2 uTexel; uniform vec2 uHex[6];
  varying vec2 vUv;
  void main() {
    float d = clamp(abs(texture2D(tPre, vUv).a) * 0.3, 0.75, 3.0);
    vec4 acc = texture2D(tBlur, vUv) * 2.0;
    for (int i = 0; i < 6; i++) acc += texture2D(tBlur, vUv + uHex[i] * d * uTexel);
    gl_FragColor = acc / 8.0;
  }`;
export const COMP_FS = `
  uniform sampler2D tColor; uniform sampler2D tDof; uniform float uOn; uniform float uMaxR;
  varying vec2 vUv;
  void main() {
    vec4 s = texture2D(tColor, vUv);
    if (uOn < 0.5) { gl_FragColor = vec4(s.rgb, 1.0); return; }
    vec4 blur = texture2D(tDof, vUv);
    float f = smoothstep(0.4, 1.4, abs(s.a * uMaxR)) * clamp(blur.a * 1.5, 0.0, 1.0);
    vec3 b = blur.a > 0.001 ? blur.rgb / blur.a : s.rgb;
    gl_FragColor = vec4(mix(s.rgb, b, f), 1.0);
  }`;
export const COPY_FS = `
  uniform sampler2D tColor; uniform sampler2D tDepth;
  varying vec2 vUv;
  void main() {
    gl_FragColor = vec4(texture2D(tColor, vUv).rgb, 1.0);
    gl_FragDepth = texture2D(tDepth, vUv).x;
  }`;
export const LENS_FS = `
  uniform sampler2D tDiffuse; uniform vec2 uRes; uniform float uGrain; uniform float uVig; uniform vec3 uEdge; uniform float uSeed;
  varying vec2 vUv;
  void main() {
    vec3 c = texture2D(tDiffuse, vUv).rgb;
    vec2 d = vUv - 0.5;
    float aspect = uRes.x / uRes.y;
    float r = length(vec2(d.x * aspect, d.y)) / length(vec2(0.5 * aspect, 0.5));
    c = mix(c, uEdge, smoothstep(0.32, 1.1, r) * uVig);
    float g = fract(sin(dot(gl_FragCoord.xy + uSeed, vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
    gl_FragColor = vec4(c + g * uGrain, 1.0);
  }`;
export const GLSL_UTIL = `
  uniform mat3 uEnvRot; uniform vec3 uKey; uniform vec3 uRimA; uniform vec3 uRimB; uniform vec3 uRimColA; uniform vec3 uRimColB;
  vec3 hash3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
  vec3 envAt(vec3 d, float r) { return textureCubeUV(envMap, uEnvRot * d, r).rgb; }
  float facetLine(vec3 b, out float glow) {
    float e = min(min(b.x, b.y), b.z);
    float w = fwidth(e);
    glow = 1.0 - smoothstep(0.0, w * 7.0, e);
    return 1.0 - smoothstep(w * 0.5, w * 1.8, e);
  }
  float coreAmt(vec3 wpos, vec3 center, vec3 ray, float r) {
    vec3 oc = wpos - center;
    float b = dot(oc, ray);
    float d2 = max(dot(oc, oc) - b * b, 0.0) / (r * r);
    return exp(-d2 * 1.6) + 0.12 * exp(-d2 * 0.25);
  }
  vec3 applyCore(vec3 col, float amt, vec3 color, float gain, float light) {
    return light > 0.5 ? mix(col, color, clamp(amt * gain * 0.45, 0.0, 0.85)) : col + color * amt * gain;
  }
`;
export const CRYSTAL_VS = `
  attribute vec3 bary;
  varying vec3 vW; varying vec3 vN; varying vec3 vNo; varying vec3 vB; varying vec3 vC; varying float vS;
  #ifdef USE_INSTANCING
  attribute vec4 aInfo; attribute float aCoc; attribute float aDim;
  varying vec4 vInfo; varying float vCoc; varying float vDim;
  #endif
  void main() {
    #ifdef USE_INSTANCING
    mat4 m = modelMatrix * instanceMatrix;
    vInfo = aInfo; vCoc = aCoc; vDim = aDim;
    #else
    mat4 m = modelMatrix;
    #endif
    vec4 w = m * vec4(position, 1.0);
    vW = w.xyz;
    vN = normalize(mat3(m) * normal);
    vNo = normal;
    vB = bary;
    vC = (m * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
    vS = length(m[0].xyz);
    gl_Position = projectionMatrix * viewMatrix * w;
  }`;
export const FG_FS = `
  #include <common>
  #include <cube_uv_reflection_fragment>
  uniform sampler2D envMap; uniform sampler2D tBg; uniform vec2 uRes; uniform float uTanV; uniform float uAspect;
  uniform vec3 uTint; uniform vec3 uCore; uniform float uCoreR; uniform float uCoreGain;
  uniform float uRefr; uniform float uDisp; uniform float uEnv; uniform vec3 uEdgeCol; uniform float uEdge;
  uniform float uGlint; uniform float uBody; uniform float uSmooth; uniform float uSeed; uniform float uLight; uniform float uLift; uniform float uRimDark; uniform float uFlash; uniform float uKnee;
  varying vec3 vW; varying vec3 vN; varying vec3 vNo; varying vec3 vB; varying vec3 vC; varying float vS;
  ${GLSL_UTIL}
  void main() {
    vec3 V = normalize(vW - cameraPosition);
    vec3 N = normalize(vN);
    if (dot(N, V) > 0.0) N = -N;
    float ct = clamp(-dot(V, N), 0.0, 1.0);
    float fres = 0.04 + 0.96 * pow(1.0 - ct, 5.0);
    float dist = length(vW - cameraPosition);
    vec2 suv = gl_FragCoord.xy / uRes;
    vec2 toUv = vec2(1.0 / uAspect, 1.0) / (2.0 * dist * uTanV);
    float thick = vS * (0.9 + 1.2 * (1.0 - ct));
    vec3 eta = vec3(1.0 / (1.52 - uDisp), 1.0 / 1.52, 1.0 / (1.52 + uDisp));
    vec3 refr;
    for (int c = 0; c < 3; c++) {
      vec3 R = refract(V, N, eta[c]);
      vec3 dv = (viewMatrix * vec4(R - V, 0.0)).xyz;
      vec2 uv = clamp(suv + dv.xy * thick * uRefr * toUv, vec2(0.001), vec2(0.999));
      refr[c] = texture2D(tBg, uv)[c];
    }
    vec3 Ri = refract(V, N, 1.0 / 1.52);
    vec3 fh = hash3(floor(vNo * 7.0 + 0.5) + uSeed);
    vec3 Nb = normalize(-N + (fh - 0.5) * 1.1);
    vec3 Rb = reflect(Ri, Nb);
    vec3 side = normalize(cross(Rb, vec3(0.0, 1.0, 0.0)) + vec3(1e-4));
    vec3 tir = vec3(envAt(normalize(Rb + side * uDisp), 0.06).r, envAt(Rb, 0.06).g, envAt(normalize(Rb - side * uDisp), 0.06).b);
    vec3 refl = envAt(reflect(V, N), 0.03) * uEnv;
    float rim = 1.0 - ct;
    vec3 tint = mix(vec3(1.0), uTint, 0.25 + 0.75 * rim);
    vec3 body = refr * tint + tir * uGlint * (0.07 + 0.36 * fh.x * fh.x) * (uLight > 0.5 ? 0.5 : 1.0) + uTint * uBody * rim;
    if (uCoreR > 0.0) body = applyCore(body, coreAmt(vW, vC, Ri, uCoreR * vS), uCore, uCoreGain, uLight);
    vec3 col = mix(body, refl, fres);
    if (uSmooth < 0.5) {
      float glow;
      float line = facetLine(vB, glow);
      col = mix(col, uEdgeCol, clamp(line * uEdge + glow * uEdge * (uLight > 0.5 ? 0.15 : 0.28), 0.0, 1.0));
    } else {
      col = mix(col, uEdgeCol, (0.5 * smoothstep(0.38, 0.9, rim) + 0.5 * smoothstep(0.82, 0.97, rim)) * uRimDark);
    }
    vec3 Rv = reflect(V, N);
    float lk = uLight > 0.5 ? 0.5 : 2.0;
    col += pow(max(dot(Rv, uKey), 0.0), 220.0) * uGlint * lk * (1.0 + 2.5 * uFlash);
    col += (pow(max(dot(Rv, uRimA), 0.0), 90.0) * uRimColA + pow(max(dot(Rv, uRimB), 0.0), 90.0) * uRimColB) * uGlint * lk * 0.45;
    col += tir * uFlash * uGlint * (uLight > 0.5 ? 0.25 : 0.9);
    float peakL = max(col.r, max(col.g, col.b));
    if (uKnee > 0.0 && peakL > uKnee) col *= (uKnee + (peakL - uKnee) * 0.3) / peakL;
    if (uLight < 0.5) col *= mix(vec3(1.0), uCore, 0.64);
    gl_FragColor = vec4(col + uLift, 1.0);
  }`;
export const BG_FS = `
  #include <common>
  #include <cube_uv_reflection_fragment>
  uniform sampler2D envMap; uniform vec3 uTint; uniform float uEnv; uniform float uThrough; uniform vec3 uBgCol;
  uniform vec3 uEdgeCol; uniform float uEdge; uniform vec3 uPost; uniform vec3 uCores[6]; uniform float uCoreGain;
  uniform float uGapMode; uniform vec3 uGapCol; uniform float uLight; uniform float uDisp; uniform float uLesson; uniform float uLessonCore; uniform float uSpark;
  varying vec3 vW; varying vec3 vN; varying vec3 vNo; varying vec3 vB; varying vec3 vC; varying float vS;
  varying vec4 vInfo; varying float vCoc; varying float vDim;
  ${GLSL_UTIL}
  void main() {
    vec3 V = normalize(vW - cameraPosition);
    float kind = vInfo.x;
    vec3 N = normalize(vN);
    if (kind < 0.5) N = normalize(cross(dFdx(vW), dFdy(vW)));
    if (dot(N, V) > 0.0) N = -N;
    float ct = clamp(-dot(V, N), 0.0, 1.0);
    float fres = 0.04 + 0.96 * pow(1.0 - ct, 5.0);
    vec3 T = vec3(envAt(refract(V, N, 1.0 / (1.52 - uDisp)), 0.14).r, envAt(refract(V, N, 1.0 / 1.52), 0.14).g, envAt(refract(V, N, 1.0 / (1.52 + uDisp)), 0.14).b);
    float rim = 1.0 - ct;
    vec3 body = mix(uBgCol, T * mix(vec3(1.0), uTint, 0.3 + 0.7 * rim), uThrough + (1.0 - uThrough) * rim);
    vec3 col = mix(body, envAt(reflect(V, N), 0.08) * uEnv, fres);
    vec3 Ri = refract(V, N, 1.0 / 1.52);
    if (kind < 0.5) col = applyCore(col, coreAmt(vW, vC, Ri, 0.46 * vS), uPost, uCoreGain, uLight);
    else if (kind > 1.5) col = applyCore(col, coreAmt(vW, vC, Ri, 0.36 * vS), uCores[int(vInfo.y + 0.5)], uCoreGain * uLessonCore, uLight);
    else col = applyCore(col, coreAmt(vW, vC, Ri, 0.38 * vS), uCores[int(vInfo.y + 0.5)], uCoreGain * 0.7, uLight);
    if (uLesson > 0.5) {
      float glow;
      float line = facetLine(vB, glow);
      col = mix(col, uEdgeCol, clamp(line * uEdge + glow * uEdge * 0.4, 0.0, 1.0));
    }
    vec3 pigment = kind < 0.5 ? uPost : uCores[int(vInfo.y + 0.5)];
    if (uLight < 0.5) {
      vec3 dye = pow(pigment, vec3(1.7));
      float intensity = max(col.r, max(col.g, col.b));
      col = (0.065 + dye) * (0.22 + intensity / (0.7 + intensity));
    } else {
      col = mix(col, pigment, 0.32);
    }
    col += pow(max(dot(reflect(V, N), uKey), 0.0), 160.0) * uSpark * (0.4 + 0.6 * fres);
    float gap = step(0.5, vInfo.w);
    if (uGapMode > 0.5) {
      col = mix(mix(uBgCol, col, 0.42), col + uGapCol * (0.35 + 0.65 * fres) * 0.9, gap);
    }
    col = mix(uBgCol, col, vDim);
    gl_FragColor = vec4(col, vCoc);
  }`;
export const BOKEH_VS = `
  attribute float aA;
  uniform float uCap;
  varying vec2 vUv; varying float vA;
  void main() {
    vUv = position.xy;
    mat4 m = modelMatrix * instanceMatrix;
    vec4 c = viewMatrix * (m * vec4(0.0, 0.0, 0.0, 1.0));
    c.xy += position.xy * min(length(m[0].xyz), uCap * max(-c.z, 1.0));
    vA = aA;
    gl_Position = projectionMatrix * c;
  }`;
export const BOKEH_FS = `
  uniform vec3 uCol; uniform float uAlpha;
  varying vec2 vUv; varying float vA;
  void main() {
    float r = length(vUv);
    if (r > 1.0) discard;
    vec3 disc = vec3(smoothstep(1.0, 0.93, r), smoothstep(0.985, 0.915, r), smoothstep(0.97, 0.9, r));
    float rim = smoothstep(0.6, 0.95, r);
    float a = uAlpha * vA;
    gl_FragColor = vec4(uCol * disc * (0.55 + 0.55 * rim) * a, a * disc.g);
  }`;
export const OVERLAY_VS = `
  uniform float uSize;
  varying vec2 vP; varying float vZ;
  void main() {
    vP = position.xy * uSize;
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    vZ = -mv.z;
    gl_Position = projectionMatrix * mv;
  }`;
export const OVERLAY_FS = `
  #include <packing>
  uniform sampler2D tDepth; uniform vec2 uRes; uniform float uNear; uniform float uFar;
  uniform vec4 uSpots[24]; uniform int uSpotN; uniform vec2 uShift; uniform float uTime;
  uniform vec3 uCol; uniform vec3 uShadow; uniform float uGain; uniform float uShade; uniform float uSize;
  varying vec2 vP; varying float vZ;
  vec2 h2(vec2 p) { p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3))); return fract(sin(p) * 43758.5453); }
  float cell(vec2 x, float t) {
    vec2 n = floor(x), f = fract(x);
    float d1 = 8.0, d2 = 8.0;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
      vec2 g = vec2(float(i), float(j));
      vec2 o = 0.5 + 0.45 * sin(t + 6.2831 * h2(n + g));
      vec2 r = g + o - f;
      float d = dot(r, r);
      if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) { d2 = d; }
    }
    return sqrt(d2) - sqrt(d1);
  }
  float caust(vec2 p, float t) {
    vec2 w = p + 0.35 * vec2(sin(p.y * 1.7 + t * 0.6), cos(p.x * 1.3 - t * 0.5));
    float a = cell(w, t);
    float b = cell(w * 1.9 + 3.1, t * 1.3 + 1.7);
    return pow(1.0 - smoothstep(0.0, 0.11, a), 4.0) * 0.85 + pow(1.0 - smoothstep(0.0, 0.08, b), 4.0) * 0.4;
  }
  void main() {
    float sceneZ = -perspectiveDepthToViewZ(texture2D(tDepth, gl_FragCoord.xy / uRes).x, uNear, uFar);
    if (vZ > sceneZ + 0.5) discard;
    float mask = 0.0;
    for (int k = 0; k < 24; k++) {
      if (k >= uSpotN) break;
      vec4 s = uSpots[k];
      vec2 d = (vP - s.xy) / s.z;
      mask += exp(-dot(d, d) * 1.6) * s.w;
    }
    mask = min(mask, 1.3);
    float edge = max(abs(vP.x), abs(vP.y)) / uSize;
    float fade = 1.0 - smoothstep(0.36, 0.5, edge);
    vec2 q = vP * 0.15 + uShift;
    float off = 0.03;
    vec3 c = vec3(caust(q + vec2(off, 0.0), uTime), caust(q, uTime), caust(q - vec2(off, 0.0), uTime));
    vec3 col; float a;
    if (uShade > 0.5) {
      a = mask * fade * uGain * 0.2;
      col = uShadow * a + uCol * c * mask * fade * uGain * 0.55;
    } else {
      a = 0.0;
      col = uCol * (c * 0.85 + 0.08) * mask * mask * fade * uGain;
    }
    gl_FragColor = vec4(col, a);
  }`;
