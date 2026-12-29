import * as THREE from "three";
const LENS_FS = `
  uniform sampler2D tDiffuse; uniform vec2 uRes; uniform float uGrain; uniform float uVig; uniform vec3 uEdge; uniform float uSeed;
  varying vec2 vUv;
  void main() {
    vec3 c = texture2D(tDiffuse, vUv).rgb;
    vec2 d = vUv - 0.5;
    float aspect = uRes.x / uRes.y;
    float r = length(vec2(d.x * aspect, d.y)) / length(vec2(0.5 * aspect, 0.5));
    c = mix(c, uEdge, smoothstep(0.32, 1.1, r) * uVig);
    float g = fract(sin(dot(gl_FragCoord.xy + uSeed, vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
    vec2 inset = min(vUv,1.-vUv)*uRes;
    float fade = smoothstep(0., min(uRes.x,uRes.y)*.055, min(inset.x,inset.y));
    gl_FragColor = vec4(mix(uEdge,c+g*uGrain,fade),1.);
  }`;

const GLSL_UTIL = `
  uniform mat3 uEnvRot; uniform vec3 uKey; uniform vec3 uRimA; uniform vec3 uRimB; uniform vec3 uRimColA; uniform vec3 uRimColB;
  vec3 hash3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
  vec3 envAt(vec3 d, float roughness) {
    vec3 v=uEnvRot*d;
    float ceiling=smoothstep(.72,.81,v.y);
    float strip=smoothstep(.81,.9,abs(v.x))*(1.-smoothstep(.04,.09+roughness,abs(v.z-.15)));
    float key=pow(max(dot(v,uKey),0.),48.);
    float bounce=pow(max(dot(v,normalize(vec3(-.5,-.36,-1.))),0.),12.);
    return vec3(.025)+vec3(.86,.97,1.)*(ceiling*1.15+key*3.4)
      +mix(uTint,vec3(1.),.3)*strip*3.8+uTint*bounce*1.8;
  }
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

const CRYSTAL_VS = `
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

const FG_FS = `
  #include <common>
  uniform sampler2D envMap; uniform sampler2D tBg; uniform vec2 uRes; uniform float uTanV; uniform float uAspect;
  uniform vec3 uTint; uniform vec3 uCore; uniform float uCoreR; uniform float uCoreGain;
  uniform float uRefr; uniform float uDisp; uniform float uEnv; uniform vec3 uEdgeCol; uniform float uEdge;
  uniform float uGlint; uniform float uBody; uniform float uSmooth; uniform float uSeed; uniform float uLight; uniform float uDim; uniform float focusDepth; uniform float aperture; uniform vec3 base; uniform float uRimDark; uniform float uFlash; uniform float uKnee;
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
    float caustic=pow(max(0.,dot(reflect(Ri,Nb),uRimA)),22.);
    vec3 body = refr*tint+uTint*caustic*.62+tir*mix(uTint,vec3(1.),.35)*uGlint * (0.07 + 0.36 * fh.x * fh.x) * (uLight > 0.5 ? 0.5 : 1.0) + uTint * uBody * rim;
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
    col += tir * uTint * uFlash * uGlint * (uLight > 0.5 ? 0.25 : 0.9);
    float peakL = max(col.r, max(col.g, col.b));
    if (uKnee > 0.0 && peakL > uKnee) col *= (uKnee + (peakL - uKnee) * 0.09) / peakL;
    float depth = -(viewMatrix*vec4(vC,1.)).z;
    float coc = clamp(abs(depth-focusDepth)/max(depth,1.)*aperture,0.,1.);
    gl_FragColor = vec4(mix(col,base,uDim),1.-coc);
  }`;

function withBary(g) {
  const count = g.attributes.position.count;
  const b = new Float32Array(count * 3);
  for (let v = 0; v < count; v++) b[v * 3 + (v % 3)] = 1;
  g.setAttribute("bary", new THREE.BufferAttribute(b, 3));
  return g;
}
function makeGem(sides = 8, top = 1.2, bot = 1.5) {
  const p = [];
  for (let k = 0; k < sides; k++) {
    const a0 = (k / sides) * Math.PI * 2,
      a1 = ((k + 1) / sides) * Math.PI * 2;
    const p0 = [Math.cos(a0), 0, Math.sin(a0)],
      p1 = [Math.cos(a1), 0, Math.sin(a1)];
    p.push(0, top, 0, ...p1, ...p0);
    p.push(0, -bot, 0, ...p0, ...p1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3));
  g.computeVertexNormals();
  return withBary(g);
}
export { LENS_FS, CRYSTAL_VS, FG_FS, makeGem, withBary };
export const quad = "varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}";
export const sky = `
varying vec2 vUv;
uniform vec3 base,ink;
uniform vec2 uRes;
uniform float time;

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
  }
float hash(vec2 p){return fract(sin(dot(p,vec2(41.1,73.2)))*43758.5453);}
void main(){
 vec2 p=(vUv-.5)*uRes/min(uRes.x,uRes.y);
 vec2 cloud=p-vec2(.24,.12);
 vec3 c=base+ink*(.052*exp(-6.*dot(cloud,cloud))+.022*exp(-10.*abs(p.y-p.x*.38+.08*sin(6.*p.x))));
 for(int i=0;i<3;i++){
   vec2 uv=p*(14.+float(i)*46.)+time*.016;
   float k=hash(floor(uv));
   float radius=i==0?.21:.065;
   vec2 offset=fract(uv)-.5+(vec2(hash(floor(uv)+3.),k)-.5)*.48;
   float r=length(offset)/radius;
   c+=mix(ink,vec3(1.),.22)*step(.958,k)*(1.-smoothstep(0.,1.,r))*(i==0?.045:.46);
 }
 float rays = rayField(vUv);
 vec3 shaft=mix(ink,vec3(1.),.45)*(.18*rays+.026*exp(-length((vUv-uRaySrc)*vec2(uAspect,1.))*1.6));
 gl_FragColor=vec4(base.r>.5 ? c-shaft*1.5 : c+shaft,1.);
}`;
export const depthBlur = `
uniform sampler2D tDiffuse;
uniform vec2 uRes;
uniform float dpr;
varying vec2 vUv;
void main() {
 vec4 center=texture2D(tDiffuse,vUv);
 float r=(1.-center.a)*3.2;
 if(r<.35){gl_FragColor=vec4(center.rgb,1.);return;}
 vec3 sum=center.rgb;
 for(int i=1;i<=18;i++){
   float a=float(i)*2.39996;
   vec2 p=vec2(cos(a),sin(a))*sqrt(float(i)/18.);
   sum+=texture2D(tDiffuse,vUv+p*r*dpr/uRes).rgb;
 }
 gl_FragColor=vec4(sum/19.,1.);
}`;
export const flare = `
  uniform sampler2D tDiffuse;  uniform vec2 uRes; uniform float uDpr;
  uniform vec4 uSrc[6]; uniform int uSrcN; uniform vec4 uLight; uniform vec4 uGhostSel;
  uniform vec3 uStreakCol; uniform vec3 uStarCol; uniform vec3 uGhost[4]; uniform vec3 uRingCol;
  uniform float uStarN; uniform float uStarRot;  uniform float uMix; uniform float uGain; uniform float uSlim;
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
    vec3 add = vec3(0.);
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
