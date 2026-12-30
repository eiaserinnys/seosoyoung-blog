import * as THREE from "three";
export function withBary(g) {
  const count = g.attributes.position.count;
  const b = new Float32Array(count * 3);
  for (let v = 0; v < count; v++) b[v * 3 + (v % 3)] = 1;
  g.setAttribute('bary', new THREE.BufferAttribute(b, 3));
  return g;
}
export function solidBary(g) {
  const b = new Float32Array(g.attributes.position.count * 3).fill(1);
  g.setAttribute('bary', new THREE.BufferAttribute(b, 3));
  return g;
}
export function makeGem(sides = 8, top = 1.2, bot = 1.5) {
  const p = [];
  for (let k = 0; k < sides; k++) {
    const a0 = (k / sides) * Math.PI * 2, a1 = ((k + 1) / sides) * Math.PI * 2;
    const p0 = [Math.cos(a0), 0, Math.sin(a0)], p1 = [Math.cos(a1), 0, Math.sin(a1)];
    p.push(0, top, 0, ...p1, ...p0);
    p.push(0, -bot, 0, ...p0, ...p1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.computeVertexNormals();
  return withBary(g);
}
export function styleIdentity(u, look, selected, overview) {
  u.uTint.value.set(look.cores[5]);
  u.uCoreR.value = overview ? 0.56 : 0.34;
  u.uCoreGain.value = look.coreGain * (selected ? 1.3 : 1.05);
  if (!overview) return;
  u.uEdgeCol.value.set("#FF990D");
  u.uEdge.value = 0.98;
  u.uGlint.value = 0.08;
  u.uEnv.value = 0.18;
  u.uBody.value = 0.45;
}
export function makeIdentityCrystal() {
  const crystal = makeGem(12, 1.95, 1.95);
  const p = crystal.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const angle = Math.atan2(p.getZ(i), p.getX(i));
    if (Math.cos(6 * angle) < 0) p.setXYZ(i, p.getX(i) * 0.55, 0, p.getZ(i) * 0.55);
  }
  crystal.computeVertexNormals();
  return crystal;
}
export function makeFacetBall(detail) {
  const g = new THREE.IcosahedronGeometry(1, detail);
  g.computeVertexNormals();
  return withBary(g);
}
export function facetNormals(g) {
  const p = g.attributes.position.array;
  const out = [];
  for (let t = 0; t + 8 < p.length; t += 9) {
    const a = new THREE.Vector3(p[t], p[t + 1], p[t + 2]), b = new THREE.Vector3(p[t + 3], p[t + 4], p[t + 5]), c = new THREE.Vector3(p[t + 6], p[t + 7], p[t + 8]);
    const n = b.clone().sub(a).cross(c.clone().sub(a)).normalize();
    if (n.dot(a.add(b).add(c)) < 0) n.negate();
    out.push(n);
  }
  return out;
}
export function buildEnvironment(L,pmrem) {
  const s = new THREE.Scene();
  const disposables = [];
  const add = (geometry, color, intensity, position, rotation, side = THREE.DoubleSide) => {
    const material = new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(intensity), side });
    const mesh = new THREE.Mesh(geometry, material);
    mesh.position.set(...position);
    mesh.rotation.set(...rotation);
    s.add(mesh);
    disposables.push(geometry, material);
  };
  add(new THREE.BoxGeometry(40, 40, 40), L.env.room, 1, [0, 0, 0], [0, 0, 0], THREE.BackSide);
  add(new THREE.PlaneGeometry(22, 14), '#FFFFFF', L.env.ceil, [0, 19.5, -2], [Math.PI / 2, 0, 0]);
  add(new THREE.PlaneGeometry(2.6, 26), L.env.stripTint, L.env.strip, [-19.5, 0, 3], [0, Math.PI / 2, 0]);
  add(new THREE.PlaneGeometry(2.6, 26), L.env.stripTint, L.env.strip, [19.5, 0, 3], [0, -Math.PI / 2, 0]);
  add(new THREE.PlaneGeometry(14, 9), L.env.warmTint, L.env.warm, [-7, -3, -19.5], [0, 0, 0]);
  add(new THREE.PlaneGeometry(12, 8), L.env.coolTint, L.env.cool, [8, -4, 19.5], [0, Math.PI, 0]);
  add(new THREE.PlaneGeometry(6, 6), '#FFFFFF', L.env.key, [12, 14, 12], [Math.PI / 2.6, 0, -Math.PI / 4]);
  const rt = pmrem.fromScene(s, 0.03);
  disposables.forEach((d) => d.dispose());
  return rt;
}
