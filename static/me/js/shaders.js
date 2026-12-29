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
    gl_FragColor = vec4(c + g * uGrain, 1.0);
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
    gl_FragColor = vec4(col + uLift, 1.0);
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
 gl_FragColor=vec4(c,1.);
}`;
export const rays = `
uniform sampler2D tDiffuse;varying vec2 vUv;
void main(){
 vec3 c=texture2D(tDiffuse,vUv).rgb;
 for(int i=1;i<=12;i++){
 vec2 p=(vUv-.5)*(1.-float(i)*.009);
 c+=max(texture2D(tDiffuse,p+.5).rgb-1.,0.)*.012;
 c+=max(texture2D(tDiffuse,.5-p*.68).rgb-1.6,0.)*.006;
 }
 gl_FragColor=vec4(c,1.);
}`;
