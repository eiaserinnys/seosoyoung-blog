import * as THREE from "three";
export const LOOKS = {
  obsidian: {
    bg: '#080B0A', edge: '#020303', constrained: false, pitch: 0.06, yaw: -0.16,
    env: { room: '#040505', ceil: 9, strip: 5.2, stripTint: '#EEF4F1', warm: 0.8, warmTint: '#F3DDB8', cool: 0.7, coolTint: '#D7ECEA', key: 7 },
    glass: { tint: '#E3F1EA', refr: 1.0, disp: 0.075, env: 1.05, edge: '#E4EEE8', edgeGain: 0.27, glint: 1.0, body: 0.04 },
    bgGlass: { tint: '#D9E8E0', env: 0.85, through: 0.36, edgeGain: 0.3 },
    post: '#4FD69C', cores: ['#E4ECE8', '#4FD69C', '#CBD6D1', '#86CDB0', '#AFC0C6', '#DCE3DF'], coreGain: 2.4,
    fiber: '#C7D8CF', rel: '#4FD69C', fiberA: 0.62, relA: 0.9, farA: 0.2,
    caustic: { mode: 'add', color: '#C9F5DE', gain: 0.55 },
    bokeh: { color: '#D7EEE2', alpha: 0.13 },
    fx: { ray: '#BFF2DC', ray2: '#E6F2EC', rayGain: 0.44, rayShadow: 0, dust: '#BFE6D3', dustHot: '#F0FFF7', dustGain: 0.85, dustRay: 2.6, streak: '#9FF0CB', star: '#F2FFF8', ghost: ['#4FD69C', '#D9E8E0', '#E8CF96', '#86CDB0'], ring: '#9FE8C6', starN: 4, flare: 1, streakGain: 3.2, th: 1.7, mix: 0, peak: 1, rimA: '#DFF7EC', rimB: '#E8CF96', spark: 0.9, dual: '#E8CF96', pulse: 1, roll: [4, 11] },
    halo: '#4FD69C', bloom: 0.32, grain: 0.012, vig: 0.72, soft: 0.5,
    sky: { c: ['#F2F7F4', '#D2E2EC', '#BDEAD4'], neb: '#2C4F47', gain: 0.62, nebGain: 0.075, light: 0 },
  },
  ice: {
    bg: '#F2F1EC', edge: '#E3E1DA', light: true, constrained: false, pitch: 0.05, yaw: 0.14,
    env: {
      room: '#C9C7C1', ceil: 6, strip: 3.4, stripTint: '#FFFFFF', warm: 1.6, warmTint: '#FFF1DC', cool: 1.3, coolTint: '#E6EEF2', key: 12,
      neg: '#0B0C0B', negCards: [
        [5, 30, [-19.4, 0, -7], [0, Math.PI / 2, 0]], [5, 30, [19.4, 0, -7], [0, -Math.PI / 2, 0]],
        [30, 6, [0, 6, -19.4], [0, 0, 0]], [7, 30, [-6, 0, 19.4], [0, Math.PI, 0]], [34, 34, [0, -19.4, 0], [-Math.PI / 2, 0, 0]],
      ],
    },
    glass: { tint: '#E9EFEB', refr: 1.0, disp: 0.07, env: 0.9, edge: '#1B201D', edgeGain: 0.58, glint: 0.7, body: 0.0, rimDark: 0.95 },
    bgGlass: { tint: '#E3E8E4', env: 0.95, through: 0.7, edgeGain: 0.4 },
    post: '#0B7A4B', cores: ['#2A2F2C', '#0B7A4B', '#4E5A55', '#2E5E4A', '#5B666E', '#6E6A5E'], coreGain: 1.0,
    fiber: '#1E2320', rel: '#0B7A4B', fiberA: 0.74, relA: 0.95, farA: 0.16, lineW: 1.3,
    caustic: { mode: 'shade', color: '#FFFFFF', shadow: '#7E847E', gain: 0.85 },
    bokeh: { color: '#B9BEB8', alpha: 0.14 },
    fx: { ray: '#FFE3A6', ray2: '#FFF8EA', rayGain: 0.24, rayShadow: 0.16, dust: '#56625D', dustHot: '#B98F3E', dustGain: 1.3, dustRay: 2.4, streak: '#C99A45', star: '#B98F3E', ghost: ['#8FBACB', '#D9B878', '#6FA58C', '#C4D4DC'], ring: '#9FC2CF', starN: 4, flare: 2.2, streakGain: 2.4, th: 1.12, mix: 1, peak: 1, rimA: '#FFF4DC', rimB: '#E6EEF2', spark: 0.45, dual: '#B98F3E', pulse: 0.8, roll: [4, 11] },
    halo: '#0B7A4B', bloom: 0.08, grain: 0.006, vig: 0.42, soft: 0.3,
    sky: { c: ['#7C8A96', '#93A2AD', '#A7B3BB'], neb: '#DFE6EA', gain: 1.5, nebGain: 0.22, light: 1 },
  },
  amber: {
    bg: '#080E17', edge: '#03060B', constrained: true, pitch: 0.12, yaw: -0.1,
    env: { room: '#03060B', ceil: 7, strip: 4.6, stripTint: '#FFF1D6', warm: 2.0, warmTint: '#E9B86A', cool: 0.7, coolTint: '#9FB4CF', key: 6 },
    glass: { tint: '#F3DDAA', refr: 1.0, disp: 0.07, env: 1.05, edge: '#EBD39C', edgeGain: 0.34, glint: 1.05, body: 0.06 },
    bgGlass: { tint: '#E8CF96', env: 0.85, through: 0.36, edgeGain: 0.3 },
    post: '#D4AE5E', cores: ['#F1E8D0', '#E7C98A', '#D4AE5E', '#F5DFA8', '#D9CDB0', '#B9C6D6'], coreGain: 2.2,
    fiber: '#9DAEC4', rel: '#D4AE5E', fiberA: 0.58, relA: 0.9, farA: 0.2,
    caustic: { mode: 'add', color: '#F4D896', gain: 0.42 },
    bokeh: { color: '#EAD7AA', alpha: 0.13 },
    fx: { ray: '#FFD98A', ray2: '#FFF0CC', rayGain: 0.4, rayShadow: 0, dust: '#F0D9A6', dustHot: '#FFF3D6', dustGain: 0.85, dustRay: 2.6, streak: '#FFCF73', star: '#FFF3D6', ghost: ['#D4AE5E', '#9FB4CF', '#F5DFA8', '#E7C98A'], ring: '#E7C98A', starN: 6, flare: 1, streakGain: 3.2, th: 1.7, mix: 0, peak: 0.72, rimA: '#FFE2A8', rimB: '#9FB4CF', spark: 0.9, dual: '#9FB4CF', pulse: 1, roll: [4, 11] },
    halo: '#D4AE5E', brass: '#C6A45B', bloom: 0.28, grain: 0.012, vig: 0.8, soft: 0.6,
    sky: { c: ['#FFF3DC', '#F3D69C', '#FFE5BC'], neb: '#5C3E1C', gain: 0.6, nebGain: 0.085, light: 0 },
  },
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
