import { palette } from "./ui.js";
import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { FXAAShader } from "three/addons/shaders/FXAAShader.js";
import { layout } from "./layout.js";
import { LENS_FS, CRYSTAL_VS, FG_FS, makeGem, withBary, quad, sky, flare, depthBlur } from "./shaders.js";
import { labelLayer } from "./labels.js";
const uniforms = (o) => Object.fromEntries(Object.entries(o).map(([k, value]) => [k, { value }]));
export function scene(canvas, context, g, select, tip) {
  const renderer = new T.WebGLRenderer({ canvas, context });
  const camera = new T.PerspectiveCamera(47, 1, 0.1, 600);
  camera.position.z = 78;
  const controls = new OrbitControls(camera, canvas);
  controls.enablePan = false;
  controls.minDistance = 3;
  controls.maxDistance = 500;
  controls.autoRotateSpeed = 0.36;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const world = new T.Scene(),
    res = new T.Vector2(),
    ink = new T.Color(),
    base = new T.Color();
  const shader = (fragmentShader, params) =>
    new ShaderPass(
      new T.ShaderMaterial({
        vertexShader: quad,
        fragmentShader,
        depthTest: false,
        depthWrite: false,
        uniforms: uniforms({ tDiffuse: null, ...params }),
      }),
    );
  const bg = shader(sky, {
    base,
    ink,
    uRes: res,
    time: 0,
    uRaySrc: new T.Vector2(0.65, 1.22),
    uRayTilt: 0,
    uRayTime: 0,
    uAspect: 1,
    uRaySoft: 0.38,
  });
  const blur = shader(depthBlur, { uRes: res, dpr: 1 });
  const sources = Array.from({ length: 6 }, () => new T.Vector4());
  const lightPosition = new T.Vector4();
  const fx = shader(flare, {
    uRes: res,
    uDpr: 1,
    uSrc: sources,
    uSrcN: 0,
    uLight: lightPosition,
    uGhostSel: new T.Vector4(0, 0, 0, 0),
    uStarCol: new T.Color(0xfff8ec),
    uStreakCol: ink,
    uRingCol: ink,
    uGhost: [ink, new T.Color(0xffdfa9), ink, new T.Color(0xb0ddff)],
    uStarN: 4,
    uStarRot: 0.3,
    uMix: 0,
    uGain: 1,
    uSlim: 0.55,
  });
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
  const bloom = new UnrealBloomPass(new T.Vector2(512, 512), 0.38, 0.5, 0.95);
  const fxaa = new ShaderPass(FXAAShader);
  const lens = shader(LENS_FS, { uRes: res, uGrain: 0.024, uVig: 0.46, uEdge: new T.Color(), uSeed: 0 });
  for (const pass of [bg, fg, blur, bloom, fx, new OutputPass(), fxaa, lens]) composer.addPass(pass);
  const shapes = {
    rule: makeGem(),
    skill: withBary(new T.IcosahedronGeometry(1, 1)),
    catalog: withBary(new T.SphereGeometry(1, 48, 32)),
  };
  const rotation = new T.Matrix4(),
    env = new T.Matrix3();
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
          uEnvRot: env,
          uCore: new T.Color(),
          uCoreR: 0.38,
          uCoreGain: 0.9,
          uRefr: 1,
          uDisp: 0.095,
          uEnv: 1,
          uEdgeCol: new T.Color(),
          uEdge: 0.32,
          uGlint: 1,
          uBody: 0.62,
          uSmooth: +(n.category === "catalog"),
          uSeed: i,
          uLight: 0,
          base,
          focusDepth: 78,
          aperture: 1,
          uDim: 0,
          uRimDark: 0.85,
          uFlash: 0,
          uKnee: 1.18,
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
  const pulse = new T.Points(
    new T.BufferGeometry(),
    new T.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: T.AdditiveBlending,
      uniforms: uniforms({ ink, dpr: 1, emphasis: 0, ice: 0, fit: 1 }),
      vertexShader: `uniform float dpr,emphasis,fit;void main(){vec4 v=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;gl_PointSize=dpr*mix(clamp(620.*fit/-v.z,1.6,7.),clamp(1450.*fit/-v.z,5.,16.),emphasis);}`,
      fragmentShader: `uniform vec3 ink;uniform float ice;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(ice>.5?ink*.55:mix(ink,vec3(1.),.68)*2.,exp(-5.*d*d));}`,
    }),
  );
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
    const halo = new T.Mesh(
      new T.TubeGeometry(curve, 20, 0.14, 5, false),
      new T.MeshBasicMaterial({ transparent: true, depthWrite: false }),
    );
    line.add(halo);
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
    placeLabels,
    hubs = [],
    lit = [],
    current;
  function update(state) {
    current = state;
    const { theme, selected, stage, visible } = state;
    const light = theme === "ice";
    ink.set(theme === "amber" ? 0xd4ae5e : light ? 0x0b7a4b : 0x4fd69c);
    base.set(light ? 0xf2f1ec : theme === "amber" ? 0x080e17 : 0x080b0a);
    lens.uniforms.uEdge.value.copy(base).convertLinearToSRGB();
    bloom.strength = light ? 0.025 : 0.48;
    fx.uniforms.uMix.value = +light;
    fx.uniforms.uGain.value = light ? 0.6 : 0.72;
    ring.material.color.copy(ink).multiplyScalar(2);

    dust.material.color.copy(ink);
    const focus = map.get(selected);
    const neighbors = new Set();
    if (focus)
      for (const { a, b } of paths) {
        if (a === focus) neighbors.add(b);
        if (b === focus) neighbors.add(a);
      }
    const fresh = new Set(stage?.fresh);
    const active = new Set(
      focus ? [selected, ...Array.from(neighbors, (m) => m.name)] : stage?.activeNodeIds || visible,
    );
    const filtered = !focus && !stage && active.size < g.nodes.length;
    pulse.material.uniforms.emphasis.value = +(!!focus || !!stage);
    pulse.material.uniforms.ice.value = +light;
    pulse.material.blending = light ? T.NormalBlending : T.AdditiveBlending;
    tip.hidden = true;
    ring.visible = !!focus;
    if (focus) {
      ring.position.copy(focus.position);
    }
    const box = new T.Box3();
    gems.forEach((m, i) => {
      const on = active.has(m.name);
      m.userData.pickable = on;
      if (on || !active.size) box.expandByPoint(m.position);
      const u = m.material.uniforms;
      u.uTint.value.set(palette[theme][g.nodes[i].category]);
      u.uCore.value.copy(u.uTint.value);
      u.uEdgeCol.value.copy(u.uTint.value).lerp(new T.Color(0xffffff), light ? 0 : 0.18);
      u.uLight.value = +light;
      u.uDim.value = on ? 0 : 0.9;
      u.aperture.value = on && (focus || stage) ? 0 : 5;
      u.uFlash.value = m === focus || fresh.has(m.name) ? 0.18 : filtered && on ? 0.11 : 0;
      m.scale.setScalar(
        points[i].size *
          (m === focus ? 2.1 : fresh.has(m.name) ? 1.85 : on ? (filtered ? 1.2 : 1) : focus ? 0.3 : 0.16),
      );
      u.uGlint.value = on || m === focus ? 0.86 : 0.02;
      u.uCoreGain.value = on || m === focus ? 0.54 : 0.01;
      u.uEdge.value = on || m === focus ? 0.31 : 0;
    });
    const wanted = focus
      ? [
          focus,
          ...[...neighbors]
            .sort((a, b) => a.position.distanceTo(focus.position) - b.position.distanceTo(focus.position))
            .slice(0, 6),
        ]
      : Array.from(fresh, (id) => map.get(id));
    if (focus) ring.scale.copy(focus.scale);
    placeLabels = labelLayer(document.querySelector("#labels"), tip, wanted, g.byId, !!focus);
    hubs = wanted.length
      ? wanted.slice(0, 3)
      : gems
          .filter((m) => m.userData.pickable)
          .sort((a, b) => b.scale.x - a.scale.x)
          .slice(0, 4);
    lit = paths.filter(({ a, b, line }) => {
      const on = stage
        ? stage.activeEdges.some((e) => e.source === a.name && e.target === b.name)
        : !focus || a === focus || b === focus;
      line.visible = a.userData.pickable && b.userData.pickable && on;
      line.material.color.copy(a.material.uniforms.uTint.value).lerp(b.material.uniforms.uTint.value, 0.5);
      const glow = line.children[0].material;
      glow.color.copy(line.material.color);
      glow.opacity = stage || focus ? 0.23 : 0.065;
      line.material.opacity = stage || focus ? 0.82 : 0.32;
      return line.visible;
    });
    pulse.geometry.dispose();
    pulse.geometry = new T.BufferGeometry().setFromPoints(lit.map(() => new T.Vector3()));
    pulse.visible = !!lit.length;
    pulse.frustumCulled = false;
    const target = focus?.position || box.getCenter(new T.Vector3());
    const axis = focus
      ? new T.Vector3(0, 0, 1)
      : new T.Vector3(
          stage ? { boot: 0.18, search: -0.42, dynamic_load: 0.32, chain_expand: -0.16 }[stage.id] : 0,
          stage ? 0.12 : 0,
          1,
        ).normalize();
    const right = new T.Vector3().crossVectors(camera.up, axis).normalize();
    const up = new T.Vector3().crossVectors(axis, right);
    let fit = 12;
    for (const m of gems) {
      if (focus ? !wanted.includes(m) : active.size && !active.has(m.name)) continue;
      const v = m.position.clone().sub(target);
      const pad = m.scale.x * 1.65 + 1;
      const half = Math.max((Math.abs(v.dot(right)) + pad) / camera.aspect, Math.abs(v.dot(up)) + pad);
      fit = Math.max(fit, v.dot(axis) + pad + half / Math.tan((camera.fov * Math.PI) / 360));
    }
    const distance = fit * (stage ? 1.14 : 1.045);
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
  const ratio = () => Math.min(window.devicePixelRatio || 1, 2);
  function resize() {
    const w = canvas.clientWidth,
      h = canvas.clientHeight;
    if (!w || !h) return;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    const dpr = ratio();
    renderer.setPixelRatio(dpr);
    renderer.setSize(w, h, false);
    composer.setPixelRatio(dpr);
    composer.setSize(w, h);
    renderer.getDrawingBufferSize(res);
    fxaa.uniforms.resolution.value.set(1 / res.x, 1 / res.y);
    bg.uniforms.uAspect.value = camera.aspect;
    bg.uniforms.uRayTilt.value = Math.atan2(-0.15 * camera.aspect, 0.8);
    pulse.material.uniforms.fit.value = Math.min(1, h / 600);
    pulse.material.uniforms.dpr.value = blur.uniforms.dpr.value = fx.uniforms.uDpr.value = dpr;
    for (const m of gems) m.material.uniforms.uAspect.value = camera.aspect;
    if (current) update(current);
  }
  new ResizeObserver(resize).observe(canvas);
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
    return ray.intersectObjects(gems, false).find((h) => h.object.userData.pickable)?.object;
  }
  canvas.onpointermove = (e) => {
    hover = e.buttons ? null : hit(e);
    tip.hidden = !hover;
    if (hover) {
      tip.textContent = g.byId.get(hover.name).title;
      const rect = canvas.getBoundingClientRect();
      const half = tip.offsetWidth / 2 + 8,
        y = e.clientY - rect.top;
      tip.style.left = T.MathUtils.clamp(e.clientX - rect.left, half, rect.width - half) + "px";
      tip.style.top = (y > tip.offsetHeight + 20 ? y - tip.offsetHeight - 12 : y + 12) + "px";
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
    if (renderer.getPixelRatio() !== ratio()) resize();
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
    env.setFromMatrix4(rotation.makeRotationY(time * 0.16));
    ring.quaternion.copy(camera.quaternion);
    dust.rotation.y = time * 0.009;
    bg.uniforms.time.value = bg.uniforms.uRayTime.value = time;
    const depth = camera.position.distanceTo(controls.target);
    for (const m of gems) m.material.uniforms.focusDepth.value = depth;
    fx.uniforms.uSrcN.value = hubs.length;
    hubs.forEach((m, i) => {
      const pos = m.position.clone().project(camera);
      sources[i].set(((pos.x + 1) * res.x) / 2, ((pos.y + 1) * res.y) / 2, pos.z > 1 ? 0 : 0.58 / (i + 1), 0.44);
    });
    lightPosition.set(res.x * 0.65, res.y * 0.94, hubs.length ? 0.17 : 0, 0);
    const p = pulse.geometry.attributes.position;
    lit.forEach(({ curve }, i) => {
      const v = curve.getPoint((time * 0.32 + i * 0.373) % 1);
      p.setXYZ(i, v.x, v.y, v.z);
    });
    if (p) p.needsUpdate = true;
    composer.render();
    placeLabels(camera, gems);
  });
  return update;
}
