export function createFocusLineMaterial(baseMat) {
  const mat = baseMat.clone();
  mat.uniforms = { ...baseMat.uniforms, uReduced: { value: 0 } };
  mat.vertexShader = "attribute vec4 aFx; varying vec4 vFx;\n" +
    baseMat.vertexShader.replace("vMode = aMode;", "vMode = aMode; vFx = aFx;");
  mat.fragmentShader = `
    #include <packing>
    uniform sampler2D tDepth, tCoc;
    uniform vec2 uRes;
    uniform float uNear, uFar, uTime, uReduced, uFocus, uGlow, uDpr;
    uniform vec3 uDual;
    varying vec4 vCol, vFx, vFib;
    varying vec2 vMode;
    varying float vD, vHalf, vZ, vS;
    float bell(float x) { return exp(-x*x); }
    void main() {
      vec2 uv = gl_FragCoord.xy / uRes;
      float depth = -perspectiveDepthToViewZ(texture2D(tDepth, uv).x, uNear, uFar);
      float alpha = vCol.a;
      if (vZ > depth + 0.8) {
        float coc = texture2D(tCoc, uv).a;
        if (coc > -0.05) discard;
        alpha *= mix(1.0, 0.55, smoothstep(0.05, 0.35, -coc));
      }
      float t = vS / max(vFib.x, 0.001);
      if (vFx.z < 0.0) t = 1.0 - t;
      float d = abs(vD);
      float motion = 1.0 - uReduced;
      vec3 mint = vec3(.078, .672, .332);
      vec3 gold = mix(vec3(.855, .694, .371), uDual, .15);
      float passTime = fract(uTime / 16.0 + vFx.w);
      float sweep = motion * bell((t - passTime * 15.0 + .15) / .085);
      float baseAlpha = alpha * (1.0 - .62 * smoothstep(uFocus + 40.0, uFocus + 460.0, vZ));
      baseAlpha *= clamp(vHalf + .5 - d, 0.0, 1.0);
      vec3 baseTint = mix(mint, gold, step(.5,vFx.w));
      vec4 baseRgba = vec4(vCol.rgb + baseTint * sweep * 4.0, 1.0) * baseAlpha;
      if (vMode.x < .5) {
        gl_FragColor = baseRgba;
        return;
      }
      float energy = clamp(vMode.y, 0.0, 1.0);
      float lag = vFx.x - t;
      vec4 focusRgba = vec4(0.0);
      if (lag < 0.0) {
        if (energy >= .999) discard;
      } else {
        float head = motion * (1.0 - smoothstep(.90, 1.0, vFx.x)) * bell(lag / .055);
        float tail = motion * exp(-lag * 7.0) * (1.0 - smoothstep(.8, 1.0, vFx.x));
        float wave = motion * bell((t - fract(uTime*.35 + vFx.w)*1.5 + .25)/.105);
        float taper = .16 + .84 * sqrt(max(0.0,4.0*t*(1.0-t)));
        float w = vHalf * (taper + head*.75 + wave*.24) * (.85 + .32*vFx.y);
        float core = clamp(w + .5 - d, 0.0, 1.0);
        float aura = bell(d / (w*2.6 + .35*uDpr)) * taper;
        vec3 tint = mix(mint, gold, step(2.5, vMode.x));
        vec3 rgb = vec3(1.12,1.18,1.12)*core + tint*aura*.48*uGlow;
        rgb *= 1.0 + head*1.5 + tail*.48 + wave*.55 + vFx.y*.22;
        focusRgba = vec4(rgb, min(1.0, core + .24*aura)) * alpha;
      }
      gl_FragColor = mix(baseRgba, focusRgba, energy);
    }`;
  return mat;
}
