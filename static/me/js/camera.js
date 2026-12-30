import { controls } from "./controls.js";
import * as THREE from "three";
import { OBSIDIAN as L } from "./looks.js";
import { easeOut } from "./transition.js";
import { Vector3, Quaternion, Euler, MathUtils } from "three";
export function controller(canvas, cam, screen, gems, g, tip, select, reduced, camera, LV, approach, hashUnit, R97) {
  const target = new Vector3(),
    q = new Quaternion(),
    turn = new Quaternion(),
    pointers = new Map();
  let distance = 150,
    idle = 0,
    start = 0,
    stage,
    hover = -1;
  let plan;
  const vel = new THREE.Vector2(),
    AUTO = { speed: 0, rate: MathUtils.degToRad(3), lastInput: performance.now() };
  function interrupt() {
    if (!camTrans) return;
    camTrans = null;
    q.copy(cam.Q);
    distance = cam.D;
    target.copy(cam.T);
    cam.off.copy(offset);
  }
  function orbit(sx, sy) {
    interrupt();
    const r = CAMR.total,
      cr = Math.cos(r),
      sr = Math.sin(r);
    const dx = sx * cr + sy * sr,
      dy = sy * cr - sx * sr;
    q.multiply(turn.setFromEuler(new Euler(-dy * 0.0052, -dx * 0.0052, 0, "YXZ"))).normalize();
    cam.Q.copy(q);
  }
  function stepAuto(now, dt) {
    const want =
      !reduced.matches && !LV.hold && plan.overview && !pointers.size && !camTrans && now - AUTO.lastInput > 10000
        ? AUTO.rate
        : 0;
    AUTO.speed = approach(AUTO.speed, want, (AUTO.rate * dt) / (want > AUTO.speed ? 2000 : 450));
    if (AUTO.speed <= 1e-6) return;
    turn.setFromAxisAngle(UP, (AUTO.speed * dt) / 1000);
    q.premultiply(turn).normalize();
    target.applyQuaternion(turn);
    cam.Q.copy(q);
    cam.T.copy(target);
  }
  const UP = new Vector3(0, 1, 0);
  controls(
    canvas,
    screen,
    gems,
    g,
    tip,
    select,
    pointers,
    vel,
    orbit,
    () => {
      AUTO.lastInput = performance.now();
      DRIFT.lastNav = AUTO.lastInput;
      idle = AUTO.lastInput + 900;
    },
    (k) => {
      interrupt();
      cam.D = distance = MathUtils.clamp(distance * k, 24, 2400);
    },
    (i) => (hover = i),
    (i) => {
      if (!stage) return false;
      select(gems[i]?.name);
      return true;
    },
    () => plan,
  );
  const N = gems.length,
    C0 = [0, 0, 0],
    GOLDEN = Math.PI * (3 - Math.sqrt(5)),
    POLISH_MAX = 0.2;
  const lerp = MathUtils.lerp,
    reduceMotion = reduced;
  let toPos, toSize;
  const toPolish = new Float32Array(N * 3);
  const fovFor = () => camera.fov;
  const currentQ = () => (camTrans?.to.Q ?? cam.Q).clone();
  function spreadAxis(P, back) {
    const sel = P.sel;
    const rel = [];
    for (let i = 0; i < N; i++)
      if (P.hop[i] === 1)
        rel.push([
          toPos[i * 3] - toPos[sel * 3],
          toPos[i * 3 + 1] - toPos[sel * 3 + 1],
          toPos[i * 3 + 2] - toPos[sel * 3 + 2],
        ]);
    let best = back.clone(),
      bestS = -1;
    const d = new THREE.Vector3();
    for (let k = 0; k < 240; k++) {
      const y = 1 - (2 * (k + 0.5)) / 240,
        r = Math.sqrt(1 - y * y),
        a = k * GOLDEN;
      d.set(Math.cos(a) * r, y, Math.sin(a) * r);
      if (d.dot(back) < 0) d.negate();
      let spread = 0;
      for (const [x, yy, z] of rel) {
        const t = x * d.x + yy * d.y + z * d.z;
        spread += x * x + yy * yy + z * z - t * t;
      }
      const score = spread * (0.8 + 0.2 * d.dot(back));
      if (score > bestS) {
        bestS = score;
        best = d.clone();
      }
    }
    return best;
  }
  function facingQ(P) {
    const sel = P.sel;
    const Qc = currentQ();
    const back = new THREE.Vector3(0, 0, 1).applyQuaternion(Qc);
    let v = new THREE.Vector3(toPos[sel * 3] - C0[0], toPos[sel * 3 + 1] - C0[1], toPos[sel * 3 + 2] - C0[2]);
    v = v.length() < R97 * 0.18 ? spreadAxis(P, back) : v.normalize();
    const q = new THREE.Quaternion().setFromUnitVectors(back, v).multiply(Qc);
    const up = new THREE.Vector3(0, 1, 0).applyQuaternion(q);
    up.lerp(new THREE.Vector3(0, 1, 0), up.y < 0.5 ? 0.25 : 0);
    up.addScaledVector(v, -up.dot(v));
    if (up.lengthSq() < 1e-4) return q;
    up.normalize();
    const right = up.clone().cross(v).normalize();
    return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(right, up, v));
  }
  const Z_AXIS = new THREE.Vector3(0, 0, 1);
  const _qz = new THREE.Quaternion();
  const CAMR = { sel: null, roll: 0, sign: 1, anim: null, total: 0 };
  function rollFor(sel) {
    if (CAMR.sel === sel) return CAMR.roll;
    const [lo, hi] = L.fx.roll;
    if (CAMR.sel !== sel) CAMR.sign = Math.random() < 0.8 ? -CAMR.sign : CAMR.sign;
    CAMR.roll = THREE.MathUtils.degToRad(CAMR.sign * (lo + (hi - lo) * Math.random()));
    CAMR.sel = sel;

    return CAMR.roll;
  }
  function startRoll(to, ms) {
    if (!ms || reduceMotion.matches) {
      cam.roll = to;
      CAMR.anim = null;
      return;
    }
    if (Math.abs(to - cam.roll) < 1e-5) {
      CAMR.anim = null;
      return;
    }
    CAMR.anim = { from: cam.roll, to, t0: start, ms: to === 0 ? Math.max(ms, 1400) : ms };
  }
  function stepRoll(now) {
    const a = CAMR.anim;
    if (!a) return false;
    const k = Math.min(1, Math.max(0, now - a.t0) / a.ms);
    cam.roll = lerp(a.from, a.to, a.to === 0 ? k * k * (3 - 2 * k) : easeOut(k));
    if (k >= 1) CAMR.anim = null;
    return true;
  }

  const DRIFT = { w: 0, lastNav: -1e9, yaw: 0, pitch: 0, roll: 0, breath: 0 };
  const DEG = Math.PI / 180;
  const msin = (t, a, b, c, p) =>
    (Math.sin(t * a + p) + 0.6 * Math.sin(t * b + p * 1.7 + 1.3) + 0.35 * Math.sin(t * c + p * 2.9 + 2.1)) / 1.95;
  function stepDrift(now, dt) {
    const want = !reduceMotion.matches && !pointers.size && now - DRIFT.lastNav > 900 ? 1 : 0;
    DRIFT.w = reduceMotion.matches ? 0 : approach(DRIFT.w, want, dt / (want ? 900 : 260));
    const t = LV.t,
      w = DRIFT.w;
    DRIFT.yaw = 1.0 * DEG * msin(t, 0.41, 0.93, 1.71, 0.4) * w;
    DRIFT.pitch = 0.7 * DEG * msin(t, 0.33, 0.79, 1.53, 1.9) * w;
    DRIFT.roll = 0.8 * DEG * msin(t, 0.29, 0.67, 1.43, 3.1) * w;
    DRIFT.breath = 0.012 * (0.75 * Math.sin(t * 0.97 + 0.6) + 0.25 * Math.sin(t * 2.31 + 1.9)) * w;
  }
  function camAxes(Q) {
    return [new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1)].map((v) =>
      v.applyQuaternion(Q),
    );
  }
  function openRect(rect) {
    const gap = innerWidth <= 767 ? 8 : Math.min(16, rect.height * 0.025);
    return { w: Math.max(80, rect.width - 2 * gap), h: Math.max(80, rect.height - 2 * gap) };
  }
  function frameForDialog(open, D, r, tan) {
    const ring = (r * 2.05 * 1.016 * canvas.clientHeight) / (2 * tan);
    return Math.min(760, Math.max(D, (2 * ring) / Math.max(1, open.w - 28)));
  }
  function fitAll(items, open) {
    const pts = items.map((m) => m.position.toArray());
    const margin = Math.min(36, canvas.clientHeight * 0.10);
    const minDistance = plan.filtered && plan.active.size ? 420 : 160;
    return fitPts(target, q, open, pts, Math.ceil(pts.length * 0.985), margin, minDistance, 2400);
  }
  function fitPts(T, Q, open, pts, need, m, Dmin, Dmax) {
    const tanV = Math.tan(THREE.MathUtils.degToRad(fovFor() / 2));
    const axes = camAxes(Q);
    const rel = pts.map(([x, y, z]) => axes.map((a) => (x - T.x) * a.x + (y - T.y) * a.y + (z - T.z) * a.z));
    const hx = open.w / 2 - m,
      hy = open.h / 2 - m;
    for (let D = Dmin; D <= Dmax; D += 10) {
      let inside = 0;
      for (const [x, y, z] of rel) {
        const depth = D - z;
        if (depth < 20) continue;
        const k = canvas.clientHeight / (2 * tanV * depth);
        if (Math.abs(x * k) <= hx && Math.abs(y * k) <= hy) inside++;
      }
      if (inside >= need) return D;
    }
    return Dmax;
  }
  function polishNeighbors(P, view) {
    const [R, U, Bk] = camAxes(view.Q);
    const T = view.T;
    const tanV = Math.tan(THREE.MathUtils.degToRad(fovFor() / 2));
    const kOf = (z) => canvas.clientHeight / (2 * tanV * Math.max(20, view.D - z));
    const ids = [];
    for (let i = 0; i < N; i++) if (P.hop[i] === 1) ids.push(i);
    const pt = ids.map((i) => {
      const d = [toPos[i * 3] - T.x, toPos[i * 3 + 1] - T.y, toPos[i * 3 + 2] - T.z];
      const x = d[0] * R.x + d[1] * R.y + d[2] * R.z,
        y = d[0] * U.x + d[1] * U.y + d[2] * U.z,
        z = d[0] * Bk.x + d[1] * Bk.y + d[2] * Bk.z;
      const k = kOf(z);
      return {
        i,
        x,
        y,
        k,
        r: toSize[i] * 1.3 * k,
        lim: POLISH_MAX * Math.hypot(d[0], d[1], d[2]),
        ox: 0,
        oy: 0,
        skip: view.D - z < 24,
      };
    });
    const selR = toSize[P.sel] * 1.3 * kOf(0);
    const push = (p, dx, dy, need, share) => {
      const d = Math.hypot(dx, dy);
      if (d >= need) return;
      const a = d > 1e-3 ? Math.atan2(dy, dx) : hashUnit(p.i, 51) * Math.PI * 2;
      p.ox += (Math.cos(a) * (need - d) * share) / p.k;
      p.oy += (Math.sin(a) * (need - d) * share) / p.k;
    };
    for (let it = 0; it < 48; it++) {
      for (let a = 0; a < pt.length; a++) {
        const p = pt[a];
        if (p.skip) continue;
        push(p, (p.x + p.ox) * p.k, (p.y + p.oy) * p.k, selR + p.r + 20, 0.5);
        for (let b = a + 1; b < pt.length; b++) {
          const q = pt[b];
          if (q.skip) continue;
          const dx = (p.x + p.ox) * p.k - (q.x + q.ox) * q.k,
            dy = (p.y + p.oy) * p.k - (q.y + q.oy) * q.k;
          const need = p.r + q.r + 14;
          const d = Math.hypot(dx, dy);
          if (d >= need) continue;
          const ang = d > 1e-3 ? Math.atan2(dy, dx) : hashUnit(p.i + q.i, 52) * Math.PI * 2;
          const m = (need - d) * 0.25;
          p.ox += (Math.cos(ang) * m) / p.k;
          p.oy += (Math.sin(ang) * m) / p.k;
          q.ox -= (Math.cos(ang) * m) / q.k;
          q.oy -= (Math.sin(ang) * m) / q.k;
        }
      }
      for (const p of pt) {
        const m = Math.hypot(p.ox, p.oy);
        if (m > p.lim) {
          p.ox *= p.lim / m;
          p.oy *= p.lim / m;
        }
      }
    }
    for (const p of pt) {
      for (let k = 0; k < 3; k++) toPolish[p.i * 3 + k] = p.ox * [R.x, R.y, R.z][k] + p.oy * [U.x, U.y, U.z][k];
    }
  }
  let camTrans = null;
  const _c0 = new THREE.Vector3();
  function startCamera(v, ms) {
    startRoll(v.roll ?? 0, ms);
    if (!ms || reduceMotion.matches) {
      cam.T.copy(v.T);
      cam.Q.copy(v.Q);
      cam.D = v.D;
      cam.off.copy(v.off);
      camTrans = null;
      return;
    }
    camTrans = { from: { T: cam.T.clone(), Q: cam.Q.clone(), D: cam.D, off: cam.off.clone() }, to: v, t0: start, ms };
  }
  const _ta = new THREE.Vector3(),
    _tb = new THREE.Vector3(),
    _ua = new THREE.Vector3(),
    _ub = new THREE.Vector3();
  const _qarc = new THREE.Quaternion(),
    _qpart = new THREE.Quaternion(),
    _qid = new THREE.Quaternion();
  function stepCamera(now) {
    if (!camTrans) return false;
    const k = Math.min(1, Math.max(0, now - camTrans.t0) / camTrans.ms);
    const e = easeOut(k);
    const { from, to } = camTrans;
    _c0.set(C0[0], C0[1], C0[2]);
    const a = _ta.copy(from.T).sub(_c0),
      b = _tb.copy(to.T).sub(_c0);
    const la = a.length(),
      lb = b.length();
    if (la > 1 && lb > 1) {
      _qarc.setFromUnitVectors(_ua.copy(a).divideScalar(la), _ub.copy(b).divideScalar(lb));
      _qpart.copy(_qid).slerp(_qarc, e);
      cam.T.copy(
        a
          .divideScalar(la)
          .applyQuaternion(_qpart)
          .multiplyScalar(lerp(la, lb, e)),
      ).add(_c0);
    } else {
      cam.T.lerpVectors(from.T, to.T, e);
    }
    cam.Q.slerpQuaternions(from.Q, to.Q, e);
    cam.D = Math.exp(lerp(Math.log(from.D), Math.log(to.D), e));
    cam.off.lerpVectors(from.off, to.off, e);
    if (k >= 1) camTrans = null;
    return true;
  }
  const _qd = new THREE.Quaternion();
  const _ed = new THREE.Euler();
  const _cv = new THREE.Vector3();
  function applyCamera() {
    const W = canvas.clientWidth,
      H = canvas.clientHeight;
    _qd.copy(cam.Q).multiply(_qz.setFromEuler(_ed.set(DRIFT.pitch, DRIFT.yaw, 0, "YXZ")));
    camera.position.copy(cam.T).add(_cv.set(0, 0, cam.D * (1 + DRIFT.breath)).applyQuaternion(_qd));
    CAMR.total = cam.total = cam.roll + DRIFT.roll;
    camera.quaternion.copy(_qd).multiply(_qz.setFromAxisAngle(Z_AXIS, CAMR.total));
    camera.setViewOffset(W, H, offset.x - cam.off.x, offset.y - cam.off.y, W, H);
    camera.updateMatrixWorld();
  }
  const offset = new THREE.Vector2();

  return {
    get automatic() {
      return AUTO.speed > 1e-6;
    },
    setHover(i) { hover = i; },
    get highlight() {
      return hover;
    },
    fit(items, P, story, to, t0, ms) {
      plan = P;
      vel.set(0, 0);
      AUTO.speed = 0;
      AUTO.lastInput = t0;
      stage = story;
      hover = -1;
      start = t0;
      toPos = to.pos;
      toSize = to.size;
      const rect = canvas.getBoundingClientRect(),
        open = openRect(rect),
        ratio = rect.width / rect.height;
      offset.set(rect.left + (rect.width - innerWidth) / 2, rect.top + (rect.height - innerHeight) / 2);
      if (P.drawer) offset.set(0, 0);
      const off = offset.clone();
      target.set(0, 0, 0);
      const halfAngle = Math.tan(MathUtils.degToRad(camera.fov / 2));
      let roll = 0;
      if (P.sel != null) {
        target.fromArray(toPos, P.sel * 3);
        q.copy(facingQ(P));
        roll = rollFor(P.sel);
        const pts = items.map((m) => m.position.toArray());
        const mobile = innerWidth <= 767;
        distance = fitPts(
          target,
          q.clone().multiply(_qz.setFromAxisAngle(Z_AXIS, roll)),
          open,
          pts,
          Math.ceil(pts.length * 0.7),
          mobile ? 30 : 64,
          mobile ? 200 : 150,
          mobile ? 460 : 380,
        );
        distance = frameForDialog(open, distance, toSize[P.sel], halfAngle);
      } else {
        CAMR.sel = null;
        if (stage) {
          q.identity();
          if (!P.drawer)
          off.set(ratio < 1 ? 0 : rect.width * 0.19, ratio < 1 ? -rect.height * 0.18 : 0);
          distance =
            ratio < 1 ? 24 + 29 / (halfAngle * ratio) : Math.hypot(32, 32 / (halfAngle * Math.min(1, ratio * 0.58)));
        } else {
          if (items.length) {
            for (const m of items) target.add(m.position);
            target.divideScalar(items.length);
          }
          if (!cam.D) q.setFromEuler(new Euler(L.pitch, L.yaw, 0, "YXZ"));
          else q.copy(currentQ());
          distance = fitAll(items, open);
          if (P.filtered && P.active.size) {
            const axis = camAxes(q)[2];
            const minRadius = P.active.size <= 20 ? 8.5 : 3;
            const unit = minRadius * 2 * halfAngle / rect.height;
            const center = target.dot(axis);
            gems.forEach((gem, i) => {
              if (!P.active.has(gem.name)) return;
              const depth = distance + center - gem.position.dot(axis);
              toSize[i] = Math.max(toSize[i], unit * depth);
            });
          }
        }
      }
      const view = { T: target.clone(), Q: q.clone(), D: distance, off, roll };
      if (P.sel != null) {
        toPolish.fill(0);
        polishNeighbors(P, view);
        for (let j = 0; j < toPos.length; j++) toPos[j] += toPolish[j];
      }
      if (!cam.D && !reduced.matches) {
        startCamera({ ...view, Q: view.Q.clone().premultiply(turn.setFromAxisAngle(UP, 0.55)), D: distance * 1.7 }, 0);
        startCamera(view, 2200);
      } else startCamera(view, ms);
      idle = start + 750;
      return view.Q;
    },
    advance(now, dt, lock) {
      stepAuto(now, dt);
      stepDrift(now, dt);
      stepRoll(now);
      if (!stepCamera(now)) {
        if (!pointers.size && !reduced.matches && Math.max(Math.abs(vel.x), Math.abs(vel.y)) > 0.02) {
          orbit(vel.x, vel.y);
          vel.multiplyScalar(0.9 ** (dt / 16.7));
        }
        if (!pointers.size && now > idle && !reduced.matches && stage)
          q.multiply(turn.setFromEuler(new Euler(0, dt * (stage.id === "chain_expand" ? 0.00013 : 0.000035), 0)));
        const k = reduced.matches ? 1 : 1 - Math.exp(-dt / 145);
        cam.Q.slerp(q, k);
        cam.T.lerp(target, k);
        cam.D += (distance * (1 - 0.12 * (lock ?? 0)) - cam.D) * k;
      }
      applyCamera();
    },
  };
}
