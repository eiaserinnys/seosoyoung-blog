import * as THREE from "three";
export const OBSIDIAN = {
    bg: '#080B0A', edge: '#020303', constrained: false, pitch: 0.06, yaw: -0.16,
    env: { room: '#040505', ceil: 9, strip: 5.2, stripTint: '#EEF4F1', warm: 0.8, warmTint: '#F3DDB8', cool: 0.7, coolTint: '#D7ECEA', key: 7 },
    glass: { tint: '#E3F1EA', refr: 1.0, disp: 0.075, env: 1.05, edge: '#E4EEE8', edgeGain: 0.27, glint: 1.0, body: 0.04 },
    bgGlass: { tint: '#D9E8E0', env: 0.85, through: 0.36, edgeGain: 0.3 },
    post: '#4FD69C', cores: ['#E4ECE8', '#4FD69C', '#CBD6D1', '#86CDB0', '#AFC0C6', '#F2B84B'], coreGain: 2.4,
    fiber: '#C7D8CF', rel: '#4FD69C', fiberA: 0.62, relA: 0.9, farA: 0.2,
    caustic: { mode: 'add', color: '#C9F5DE', gain: 0.55 },
    bokeh: { color: '#D7EEE2', alpha: 0.13 },
    fx: { ray: '#BFF2DC', ray2: '#E6F2EC', rayGain: 0.44, rayShadow: 0, dust: '#BFE6D3', dustHot: '#F0FFF7', dustGain: 0.85, dustRay: 2.6, streak: '#9FF0CB', star: '#F2FFF8', ghost: ['#4FD69C', '#D9E8E0', '#E8CF96', '#86CDB0'], ring: '#9FE8C6', starN: 4, flare: 1, streakGain: 3.2, th: 1.7, mix: 0, peak: 1, rimA: '#DFF7EC', rimB: '#E8CF96', spark: 0.9, dual: '#E8CF96', pulse: 1, roll: [4, 11] },
    halo: '#4FD69C', bloom: 0.32, grain: 0.012, vig: 0.72, soft: 0.5,
    sky: { c: ['#F2F7F4', '#D2E2EC', '#BDEAD4'], neb: '#2C4F47', gain: 0.62, nebGain: 0.075, light: 0 },
};
export function srgbToLinear(c) { return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
export function hexRgb(hex) { const v = parseInt(hex.slice(1), 16); return [(v >> 16) / 255, ((v >> 8) & 255) / 255, (v & 255) / 255]; }
export function acesFilmic(v, exposure) {
  const x = v.map((c) => c * exposure / 0.6);
  const i = [
    0.59719 * x[0] + 0.35458 * x[1] + 0.04823 * x[2],
    0.07600 * x[0] + 0.90834 * x[1] + 0.01566 * x[2],
    0.02840 * x[0] + 0.13383 * x[1] + 0.83777 * x[2],
  ];
  const f = i.map((c) => (c * (c + 0.0245786) - 0.000090537) / (c * (0.983729 * c + 0.4329510) + 0.238081));
  return [
    1.60475 * f[0] - 0.53108 * f[1] - 0.07367 * f[2],
    -0.10208 * f[0] + 1.10813 * f[1] - 0.00605 * f[2],
    -0.00327 * f[0] - 0.07276 * f[1] + 1.07602 * f[2],
  ].map((c) => Math.min(1, Math.max(0, c)));
}
export function backgroundFor(hex, exposure) {
  const target = hexRgb(hex).map(srgbToLinear);
  let x = target.slice();
  for (let k = 0; k < 80; k++) {
    const y = acesFilmic(x, exposure);
    x = x.map((c, j) => {
      const h = Math.max(1e-4, c * 1e-3);
      const xp = x.slice();
      xp[j] = c + h;
      const dy = (acesFilmic(xp, exposure)[j] - y[j]) / h;
      return Math.min(80, Math.max(0, c + (target[j] - y[j]) / Math.max(dy, 1e-3)));
    });
  }
  return new THREE.Color().setRGB(x[0], x[1], x[2], THREE.LinearSRGBColorSpace);
}
export const col3 = (hex) => new THREE.Color(hex);
