import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { FXAAShader } from "three/addons/shaders/FXAAShader.js";
import { layout } from "./layout.js";
import { LENS_FS, CRYSTAL_VS, FG_FS, makeGem, withBary, quad, sky, rays } from "./shaders.js";
const uniforms = (o) => Object.fromEntries(Object.entries(o).map(([k, value]) => [k, { value }]));
export function scene(canvas, context, g, select, tip) {
  const renderer = new T.WebGLRenderer({ canvas, context });
  const camera = new T.PerspectiveCamera(47, 1, 0.1, 600);
  camera.position.z = 78;
  const controls = new OrbitControls(camera, canvas);
  controls.enablePan = false;
  controls.minDistance = 3;
  controls.maxDistance = 280;
  controls.autoRotateSpeed = 0.36;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const world = new T.Scene(),
    res = new T.Vector2(),
    ink = new T.Color(),
    base = new T.Color();
  const shader = (fragmentShader, params) =>
    new ShaderPass(new T.ShaderMaterial({ vertexShader: quad, fragmentShader, depthTest:false, depthWrite:false, uniforms: uniforms({ tDiffuse: null, ...params }) }));
  const bg = shader(sky, { base, ink, time: 0 });
  const composer = new EffectComposer(renderer);
  const fg = {
    enabled: true,
    needsSwap: true,
    setSize() {},
    render(r, write, read) {
      r.setRenderTarget(write);
      r.autoClear = false;
      r.clearDepth();
      for (const m of gems) m.material.uniforms.tBg.value = read.texture;
      bg.render(r, write, read);
      r.render(world, camera);
      r.autoClear = true;
    },
  };
  const bloom = new UnrealBloomPass(new T.Vector2(512, 512), 0.68, 0.48, 0.76);
  const fxaa = new ShaderPass(FXAAShader);
  const lens = shader(LENS_FS, { uRes: res, uGrain: 0.024, uVig: 0.46, uEdge: base, uSeed: 0 });
  for (const pass of [bg, fg, bloom, shader(rays, {}), new OutputPass(), fxaa, lens]) composer.addPass(pass);
  const shapes = {
    rule: makeGem(),
    skill: withBary(new T.IcosahedronGeometry(1, 1)),
    catalog: withBary(new T.SphereGeometry(1, 48, 32)),
  };
  const points = layout(g);
  const vec = (...a) => new T.Vector3(...a).normalize();
  const gems = points.map(({ x, y, z, size }, i) => {
    const n = g.nodes[i];
    const m = new T.Mesh(
      shapes[n.category],
      new T.ShaderMaterial({
        vertexShader: CRYSTAL_VS,
        fragmentShader: FG_FS,
        uniforms: uniforms({
          tBg: null,
          uRes: res,
          uTanV: Math.tan((camera.fov * Math.PI) / 360),
          uAspect: 1,
          uTint: new T.Color(),
          uCore: ink,
          uCoreR: 0.38,
          uCoreGain: 0.9,
          uRefr: 1,
          uDisp: 0.07,
          uEnv: 1,
          uEdgeCol: ink,
          uEdge: 0.32,
          uGlint: 1,
          uBody: 0.45,
          uSmooth: +(n.category === "catalog"),
          uSeed: i,
          uLight: 0,
          uLift: 0,
          uRimDark: 0.85,
          uFlash: 0,
          uKnee: 4,
          uKey: vec(0.3, 0.6, 1),
          uRimA: vec(-1, 1, 0.1),
          uRimB: vec(0.4, -1, 0.4),
          uRimColA: ink,
          uRimColB: new T.Color("white"),
        }),
      }),
    );
    m.position.set(x, y, z);
    m.scale.setScalar(size);
    m.rotation.set(i, i * 1.7, 0);
    m.name = n.id;
    world.add(m);
    return m;
  });
  const map = new Map(gems.map((m) => [m.name, m]));
  const pulse = new T.Points(new T.BufferGeometry(), new T.PointsMaterial({ size: 0.18 }));
  const paths = g.edges.map(({ source, target }) => {
    const a = map.get(source),
      b = map.get(target);
    const curve = new T.QuadraticBezierCurve3(
      a.position,
      a.position
        .clone()
        .lerp(b.position, 0.5)
        .add(new T.Vector3(0, 2, 1)),
      b.position,
    );
    const line = new T.Line(
      new T.BufferGeometry().setFromPoints(curve.getPoints(22)),
      new T.LineBasicMaterial({ transparent: true, depthWrite: false }),
    );
    world.add(line);
    return { a, b, curve, line };
  });
  const dust = new T.Points(
    new T.BufferGeometry().setFromPoints(
      Array.from({ length: 2300 }, () => new T.Vector3().random().subScalar(0.5).multiplyScalar(93)),
    ),
    new T.PointsMaterial({ transparent: true, opacity: 0.38, size: 0.065 }),
  );
  const ring = new T.Mesh(new T.RingGeometry(1.65, 1.69, 96), new T.MeshBasicMaterial());
  world.add(ring, pulse, dust);
  let flight,
    idle = 0,
    down,
    hover,
    lit = [],
    current;
  function update(state) {
    current = state;
    const { theme, selected, stage, visible } = state;
    const light = theme === "ice";
    ink.set(theme === "amber" ? 0xd4ae5e : light ? 0x0b7a4b : 0x4fd69c);
    base.set(light ? 0xf2f1ec : theme === "amber" ? 0x080e17 : 0x080b0a);
    bloom.strength = light ? 0.09 : 0.66;
    ring.material.color.copy(ink).multiplyScalar(2);
    pulse.material.color.copy(ink).multiplyScalar(4);
    dust.material.color.copy(ink);
    const active = new Set(stage?.activeNodeIds || visible);
    const focus = map.get(selected);
    ring.visible = !!focus;
    if (focus) {
      ring.position.copy(focus.position);
      ring.scale.copy(focus.scale);
    }
    const box = new T.Box3();
    gems.forEach((m, i) => {
      const on = active.has(m.name);
      m.visible = !!stage || on || m === focus;
      if (on) box.expandByPoint(m.position);
      const u = m.material.uniforms;
      u.uTint.value.copy(ink).lerp(new T.Color(light ? 0x043f46 : 0xb2ecff), (i % 4) * 0.16);
      u.uLight.value = +light;
      u.uFlash.value = +(m === focus || (!!stage && on));
      m.scale.setScalar(points[i].size * (on || m === focus ? 1 : 0.22));
      u.uGlint.value = on ? 1 : 0.05;
      u.uCoreGain.value = on ? 1 : 0.03;
      u.uEdge.value = on ? 0.38 : 0;
    });
    lit = paths.filter(({ a, b, line }) => {
      const on = stage
        ? stage.activeEdges.some((e) => e.source === a.name && e.target === b.name)
        : !focus || a === focus || b === focus;
      line.visible = a.visible && b.visible && on;
      line.material.color.copy(ink);
      line.material.opacity = stage || focus ? 0.8 : 0.24;
      return line.visible;
    });
    pulse.geometry.dispose();
    pulse.geometry = new T.BufferGeometry().setFromPoints(lit.map(() => new T.Vector3()));
    pulse.visible = !!lit.length;
    pulse.frustumCulled = false;
    const target = focus?.position || box.getCenter(new T.Vector3());
    const axis = focus
      ? focus.position.clone().normalize()
      : new T.Vector3(stage?.id === "search" ? -0.55 : 0.25, 0.14, 1).normalize();
    const distance = focus
      ? Math.max(10, (focus.scale.x * 6) / Math.min(1, camera.aspect))
      : Math.max(8, (box.getSize(new T.Vector3()).length() * 0.86) / Math.min(1, camera.aspect));
    const from = camera.position.clone().sub(controls.target);
    flight = {
      start: performance.now(),
      origin: controls.target.clone(),
      target,
      axis: from.clone().normalize(),
      rotation: new T.Quaternion().setFromUnitVectors(from.normalize(), axis),
      distance,
      initial: camera.position.distanceTo(controls.target),
    };
    idle = performance.now() + 4500;
  }
  new ResizeObserver(() => {
    const w = canvas.clientWidth,
      h = canvas.clientHeight;
    if (!w || !h) return;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h, false);
    composer.setSize(w, h);
    res.set(w, h);
    fxaa.uniforms.resolution.value.set(1 / w, 1 / h);
    for (const m of gems) m.material.uniforms.uAspect.value = camera.aspect;
    if (current) update(current);
  }).observe(canvas);
  controls.addEventListener("start", () => {
    flight = null;
    idle = Infinity;
  });
  controls.addEventListener("end", () => (idle = performance.now() + 3500));
  const ray = new T.Raycaster();
  function hit(e) {
    const r = canvas.getBoundingClientRect();
    ray.setFromCamera(
      new T.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, 1 - ((e.clientY - r.top) / r.height) * 2),
      camera,
    );
    return ray.intersectObjects(gems, false).find((h) => h.object.visible)?.object;
  }
  canvas.onpointermove = (e) => {
    hover = e.buttons ? null : hit(e);
    tip.hidden = !hover;
    if (hover) {
      tip.textContent = g.byId.get(hover.name).title;
      idle = performance.now() + 2500;
    }
    canvas.style.cursor = hover ? "pointer" : "grab";
  };
  canvas.onpointerleave = () => {
    tip.hidden = true;
    hover = null;
  };
  canvas.onpointerdown = (e) => (down = [e.clientX, e.clientY]);
  canvas.onclick = (e) => {
    if (down && !current.stage && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 5) select(hit(e)?.name);
  };
  renderer.setAnimationLoop((now) => {
    if (!current || !canvas.clientWidth || context.isContextLost()) return;
    const time = reduced.matches ? 0 : now * 0.001;
    if (flight) {
      const f = flight,
        t = reduced.matches ? 1 : Math.min(1, (now - f.start) / 720),
        k = t * t * (3 - 2 * t);
      controls.target.lerpVectors(f.origin, f.target, k);
      camera.position
        .copy(f.axis)
        .applyQuaternion(new T.Quaternion().slerp(f.rotation, k))
        .multiplyScalar(T.MathUtils.lerp(f.initial, f.distance, k))
        .add(controls.target);
      if (t === 1) flight = null;
    }
    controls.autoRotate = !reduced.matches && !flight && now > idle && !current.selected && !current.stage;
    controls.update();
    ring.quaternion.copy(camera.quaternion);
    dust.rotation.y = time * 0.009;
    bg.uniforms.time.value = time;
    const p = pulse.geometry.attributes.position;
    lit.forEach(({ curve }, i) => {
      const v = curve.getPoint((time * 0.32 + i * 0.373) % 1);
      p.setXYZ(i, v.x, v.y, v.z);
    });
    if (p) p.needsUpdate = true;
    composer.render();
  });
  return update;
}
