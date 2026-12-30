const PALETTES = [
  { name: "D Lydian", notes: [62, 64, 66, 68, 69, 71, 73, 74, 76, 78, 80, 81, 83, 85, 86, 88, 90] },
  { name: "A Maj9", notes: [61, 64, 68, 69, 71, 73, 76, 80, 81, 83, 85, 88] },
  { name: "F#m9", notes: [61, 64, 66, 68, 69, 73, 76, 78, 80, 81, 85, 88, 90] },
  { name: "E Dorian", notes: [62, 64, 66, 67, 69, 71, 73, 74, 76, 78, 79, 81, 83, 85, 86, 88, 90] },
];
const CAT_PALETTE = [0, 2, 1, 3, 0, 1];
const PALETTE_ERA_MS = 75000;
const LYDIAN_SETS = [
  [62, 69, 74, 80],
  [69, 74, 80, 85],
  [66, 73, 80, 86],
  [71, 76, 80, 88],
  [74, 80, 85, 90],
];
const LYDIAN = 80;
const hz = (m) => 440 * 2 ** ((m - 69) / 12);
const rnd = (a, b) => a + (b - a) * Math.random();
const rndInt = (a, b) => Math.floor(rnd(a, b + 1));
const pickOf = (arr) => arr[Math.floor(Math.random() * arr.length)];
const TIMBRE = { lp: 2600, body: 0.3, bodyF: 520, cry: 0.05, decay: 1.15, wet: 0.55, echo: 0.18 };
const VOICE_MAX = 13;
const MASTER_MAX = 0.7;
const VOL_DEFAULT = 0.3;
const VOL_CURVE = 1.1;

const clamp01 = (v) => Math.max(0, Math.min(1, v));
export function kalimba(
  create = () => new (window.AudioContext || window.webkitAudioContext)({ latencyHint: "interactive" }),
) {
  const S = { sound: true, volume: VOL_DEFAULT, sel: null };
  const SND = {
    ctx: null,
    voices: [],
    pal: 0,
    palBase: 0,
    pat: {},
    orbitLast: 0,
    orbitAcc: 0,
    orbitNeed: 30,
    orbitGap: 300,
  };
  let screen = [],
    NODES = [];
  let resuming;
  async function unlockSound() {
    SND.ctx ??= create();
    if (!SND.master) buildAudio();
    if (SND.ctx.state === "suspended") {
      resuming ??= SND.ctx.resume().finally(() => {
        resuming = null;
      });
      await resuming;
    }
  }
  const palEra = () => Math.floor(performance.now() / PALETTE_ERA_MS);
  const palette = () => PALETTES[SND.pal];
  const TOP = () => palette().notes.length - 1;
  const deg = (k) => {
    const ns = palette().notes;
    return ns[Math.max(0, Math.min(ns.length - 1, k))];
  };
  const near = (m) => {
    const ns = palette().notes;
    let best = ns[0];
    for (const x of ns) if (Math.abs(x - m) < Math.abs(best - m)) best = x;
    return best;
  };
  const masterFor = () => (S.sound ? MASTER_MAX * Math.pow(S.volume, VOL_CURVE) : 0);
  function choosePalette(i) {
    const era = palEra();
    if (i != null) SND.palBase = CAT_PALETTE[NODES[i].c % CAT_PALETTE.length];
    SND.pal = (SND.palBase + era) % PALETTES.length;
  }

  function impulse(c, sec) {
    const len = Math.round(c.sampleRate * sec);
    const buf = c.createBuffer(2, len, c.sampleRate);
    const fade = c.sampleRate * 0.006;
    for (let ch = 0; ch < 2; ch++) {
      const d = buf.getChannelData(ch);
      for (let k = 0; k < len; k++) d[k] = (Math.random() * 2 - 1) * Math.pow(1 - k / len, 2.6) * Math.min(1, k / fade);
    }
    return buf;
  }
  function buildAudio() {
    const c = SND.ctx;
    const comp = c.createDynamicsCompressor();
    comp.threshold.value = -22;
    comp.knee.value = 16;
    comp.ratio.value = 6;
    comp.attack.value = 0.002;
    comp.release.value = 0.3;
    const master = c.createGain();
    master.gain.value = masterFor();
    comp.connect(master).connect(c.destination);
    const dry = c.createGain();
    dry.gain.value = 0.9;
    dry.connect(comp);
    const verbIn = c.createGain();
    const verb = c.createConvolver();
    verb.buffer = impulse(c, 2.2);
    const verbLp = c.createBiquadFilter();
    verbLp.type = "lowpass";
    verbLp.frequency.value = 2800;
    verbLp.Q.value = 0.5;
    verbIn.connect(verb).connect(verbLp).connect(comp);
    const echoIn = c.createGain();
    const delay = c.createDelay(1);
    delay.delayTime.value = 0.33;
    const echoLp = c.createBiquadFilter();
    echoLp.type = "lowpass";
    echoLp.frequency.value = 2200;
    const fb = c.createGain();
    fb.gain.value = 0.28;
    echoIn.connect(delay).connect(echoLp).connect(fb).connect(delay);
    echoLp.connect(comp);
    const noise = c.createBuffer(1, Math.round(c.sampleRate * 0.08), c.sampleRate);
    const nd = noise.getChannelData(0);
    for (let k = 0; k < nd.length; k++) nd[k] = Math.random() * 2 - 1;

    Object.assign(SND, { master, dry, verbIn, echoIn, noise });
  }
  function releaseVoice(v, now) {
    v.out.gain.setTargetAtTime(0, now, 0.012);
    for (const source of v.srcs) source.stop(now + 0.08);
  }
  function pluck(
    m,
    {
      at = 0,
      vel = 0.4,
      pan = 0,
      wet = 1,
      len = 1,
      cents = rnd(-2, 2),
      ratio = rnd(2.74, 2.78),
      lpK = rnd(0.94, 1.06),
    } = {},
  ) {
    const c = SND.ctx,
      T = TIMBRE;
    const t0 = c.currentTime + 0.01 + at;
    const f = hz(m) * 2 ** (cents / 1200);
    const atk = rnd(0.002, 0.004);
    const dec = rnd(1.3, 2.6) * T.decay * len;
    const out = c.createGain();
    const lp = c.createBiquadFilter();
    lp.type = "lowpass";
    lp.frequency.value = T.lp * lpK;
    lp.Q.value = 0.2;
    const p = c.createStereoPanner();
    p.pan.value = Math.max(-1, Math.min(1, pan));
    out.connect(lp).connect(p);
    p.connect(SND.dry);
    const ws = c.createGain();
    ws.gain.value = T.wet * wet;
    p.connect(ws).connect(SND.verbIn);
    const es = c.createGain();
    es.gain.value = T.echo * wet;
    p.connect(es).connect(SND.echoIn);
    const srcs = [];
    const partial = (r, gain, tail) => {
      const o = c.createOscillator();
      o.type = "sine";
      o.frequency.value = f * r;
      const g = c.createGain();
      g.gain.setValueAtTime(0, t0);
      g.gain.linearRampToValueAtTime(gain, t0 + atk);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + atk + tail);
      o.connect(g).connect(out);
      o.start(t0);
      o.stop(t0 + atk + tail + 0.02);
      srcs.push(o);
    };
    partial(1, vel, dec);
    partial(ratio, vel * rnd(0.18, 0.26), rnd(0.045, 0.09));
    partial(2, vel * T.cry, dec * 0.35);
    const n = c.createBufferSource();
    n.buffer = SND.noise;
    const bp = c.createBiquadFilter();
    bp.type = "bandpass";
    bp.frequency.value = T.bodyF * rnd(0.9, 1.1);
    bp.Q.value = 4;
    const ng = c.createGain();
    ng.gain.setValueAtTime(vel * T.body * 0.22, t0);
    ng.gain.exponentialRampToValueAtTime(0.0001, t0 + rnd(0.02, 0.035));
    n.connect(bp).connect(ng).connect(out);
    n.start(t0);
    n.stop(t0 + 0.06);
    srcs.push(n);
    srcs[0].onended = () => {
      out.disconnect();
      p.disconnect();
      ws.disconnect();
      es.disconnect();
    };
    const now = c.currentTime;
    SND.voices = SND.voices.filter((v) => v.end > now);
    while (SND.voices.length >= VOICE_MAX) releaseVoice(SND.voices.shift(), now);
    SND.voices.push({ out, srcs, end: t0 + atk + dec + 0.02 });
  }
  function phrase(notes, base = {}) {
    if (!S.sound || !SND.ctx) return;
    if (SND.ctx.state !== "running") {
      resuming?.then(
        () => {
          if (SND.ctx.state === "running") phrase(notes, base);
        },
        () => {},
      );
      return;
    }
    for (const note of notes) pluck(note.m, { ...base, ...note });
  }
  function panOf(i) {
    const s = i == null ? null : screen[i];
    if (!s || !s.on) return 0;
    return Math.max(-0.75, Math.min(0.75, (s.x / innerWidth) * 2 - 1));
  }
  function freshPattern(type, pool) {
    let p = pickOf(pool);
    if (p === SND.pat[type] && pool.length > 1) p = pickOf(pool.filter((x) => x !== p));
    SND.pat[type] = p;
    return p;
  }
  const gap = () => rnd(0.038, 0.11);
  function line(ms, vel0, len = 1) {
    let at = 0;
    return ms.map((m, k) => {
      if (k) at += gap();
      return { m, at, vel: Math.max(0.12, vel0 - k * rnd(0.03, 0.06) + rnd(-0.03, 0.03)), len };
    });
  }
  const SELECT_POOL = {
    0: ["fifth2", "ninth2", "up3", "cross3"],
    1: ["fifth2", "ninth2", "down3", "up3"],
    2: ["up3", "down3", "cross3", "fifth2", "ninth2"],
  };
  function selectNotes(pattern) {
    const top = TOP();
    const k = rndInt(2, Math.max(3, top - 6));
    const m0 = deg(k);
    switch (pattern) {
      case "fifth2":
        return [m0, near(m0 + 7)];
      case "ninth2":
        return [m0, near(m0 + 14)];
      case "up3": {
        const a = rndInt(1, 3),
          b = rndInt(1, 3);
        return [deg(k), deg(k + a), deg(k + a + b)];
      }
      case "down3": {
        const hi = Math.min(top, k + rndInt(4, 6));
        return [deg(hi), deg(hi - rndInt(1, 2)), deg(hi - rndInt(3, 4))];
      }
      case "cross3":
        return [deg(k), deg(k + rndInt(4, 5)), deg(k + rndInt(2, 3))];
      default: {
        const set = pickOf(LYDIAN_SETS);
        return Math.random() < 0.5 ? set : set.slice().reverse();
      }
    }
  }
  function soundSelect(i) {
    const n = NODES[i];
    choosePalette(i);
    const pattern = n.xroad && Math.random() < 0.8 ? "lyd4" : freshPattern("select", SELECT_POOL[n.k]);
    const vel = n.k === 2 ? rnd(0.42, 0.48) : rnd(0.34, 0.4);
    phrase(line(selectNotes(pattern), vel, pattern === "lyd4" ? 1.3 : 1.1), { pan: panOf(i) });
  }
  function soundDeselect(i) {
    const k = rndInt(6, 9);
    phrase(
      [
        { m: deg(k), at: 0, vel: 0.26 },
        { m: deg(k - rndInt(2, 4)), at: rnd(0.09, 0.14), vel: 0.22, len: 1.3 },
      ],
      { pan: panOf(i) * 0.5, wet: 1.3 },
    );
  }
  const WAVES = ["waveUp", "waveDown", "arch", "leap5", "sparkle"];
  function waveNotes(pattern, count, start) {
    const top = TOP();
    const k0 = Math.max(0, Math.min(top - 4, start));
    switch (pattern) {
      case "waveUp":
        return Array.from({ length: count }, (_, j) => deg(k0 + j));
      case "waveDown":
        return Array.from({ length: count }, (_, j) => deg(Math.min(top, k0 + count - 1) - j));
      case "arch": {
        const up = Math.ceil(count / 2);
        return Array.from({ length: count }, (_, j) => deg(k0 + (j < up ? j : 2 * (up - 1) - j)));
      }
      case "leap5": {
        const ms = [deg(k0)];
        while (ms.length < count) ms.push(near(ms[ms.length - 1] + (ms.length % 2 ? 7 : -3)));
        return ms;
      }
      default:
        return Array.from({ length: count }, (_, j) => deg(k0 + (j % 2 ? 4 : 0) + (j >> 1)));
    }
  }
  function soundSpin() {
    choosePalette(null);
    const pattern = freshPattern("spin", WAVES);
    const count = rndInt(3, 5);
    const ms = waveNotes(pattern, count, rndInt(4, 7));
    if (pattern !== "leap5" && Math.random() < 0.3 && palette().notes.includes(LYDIAN)) ms[ms.length - 1] = LYDIAN;
    const notes = line(ms, 0.3, 1).map((x, j) => ({ ...x, at: j ? x.at * (pattern === "leap5" ? 0.7 : 1) : 0 }));
    phrase(notes, { pan: panOf(S.sel), wet: 1.2 });
  }
  const ORBIT_STEPS = {
    waveUp: [1],
    waveDown: [-1],
    arch: [1, 1, 1, -1, -1, -1],
    leap5: [4, -3],
    sparkle: [3, -2, 3, -4],
  };
  function soundOrbit(degPerSec, now) {
    if (!SND.orb || now - SND.orbitLast > 1200) {
      choosePalette(null);
      const pattern = freshPattern("orbit", WAVES);
      SND.orb = { pattern, j: 0, k: Math.round(2 + 6 * clamp01(degPerSec / 160)) + rndInt(-1, 1) };
    }
    const o = SND.orb;
    const steps = ORBIT_STEPS[o.pattern];
    if (o.j) {
      const d = steps[(o.j - 1) % steps.length];
      o.k = o.k + d > TOP() || o.k + d < 0 ? o.k - d : o.k + d;
    }
    o.j++;
    phrase([{ m: deg(o.k), vel: rnd(0.19, 0.24) }], { wet: 1.1, pan: rnd(-0.4, 0.4) });
  }
  function soundAuto() {
    choosePalette(null);
    const color = Math.random() < 0.15 && palette().notes.includes(LYDIAN);
    phrase([{ m: color ? LYDIAN : deg(rndInt(4, 10)), vel: rnd(0.11, 0.15), len: 1.3 }], {
      wet: 1.5,
      pan: rnd(-0.5, 0.5),
    });
  }
  function soundBob(i) {
    const m = deg(rndInt(5, 11));
    const cents = (Math.random() < 0.5 ? -1 : 1) * rnd(4, 7);
    const ghost = Math.random() < 0.28;
    const notes = [{ m, vel: rnd(0.13, 0.17), len: 1.2, cents, ratio: rnd(2.72, 2.82), lpK: rnd(0.82, 1.18) }];
    if (ghost)
      notes.push({
        m: Math.min(90, near(m + 12)),
        at: rnd(0.06, 0.12),
        vel: rnd(0.04, 0.06),
        len: 0.9,
        cents: -cents * 0.5,
        ratio: rnd(2.72, 2.82),
        lpK: rnd(0.82, 1.18),
      });
    phrase(notes, { wet: 1.6, pan: panOf(i) });
  }

  let prevQ,
    prevNow = 0,
    nextAuto = 0,
    nextBob = 0,
    spinning = false;
  function frame(now, q, auto, spin, fg, PH, LV) {
    if (!SND.ctx || !S.sound) return;
    if (spin && !spinning) soundSpin();
    spinning = spin;
    prevQ ??= q.clone();
    const angle = (prevQ.angleTo(q) * 180) / Math.PI;
    const speed = (angle * 1000) / Math.max(1, now - prevNow);
    prevNow = now;
    prevQ.copy(q);
    if (auto) {
      SND.orbitAcc = 0;
      if (!nextAuto) nextAuto = now + rnd(4500, 8500);
      if (now >= nextAuto) {
        soundAuto();
        nextAuto = 0;
      }
    } else {
      nextAuto = 0;
      SND.orbitAcc += angle;
      if (SND.orbitAcc >= SND.orbitNeed && now - SND.orbitLast >= SND.orbitGap) {
        soundOrbit(speed, now);
        SND.orbitAcc = 0;
        SND.orbitNeed = rnd(22, 38);
        SND.orbitGap = rnd(260, 420);
        SND.orbitLast = now;
      }
    }
    const t1 = LV.t,
      t0 = SND.bobT ?? t1;
    SND.bobT = t1;
    if (LV.hold || LV.amp < 0.5) return;
    if (!nextBob) nextBob = now + rnd(2400, 5800);
    if (now < nextBob || t1 <= t0) return;
    for (const { i } of fg) {
      const s = screen[i];
      if (!s.on || s.x < 0 || s.x > innerWidth || s.y < 0 || s.y > innerHeight) continue;
      const h = PH[i],
        tau = 2 * Math.PI,
        w = h.fr[2] * tau * (i === S.sel ? 2 : 1);
      const phase = (t) => Math.floor((t * w + h.pr[2] - Math.PI / 2) / tau);
      if (phase(t0) === phase(t1)) continue;
      nextBob = now + rnd(2400, 5800);
      if (Math.random() < 0.72) soundBob(i);
      return;
    }
  }
  const VOL_RAMP = 0.08;
  function rampMaster() {
    if (!SND.master) return;
    const g = SND.master.gain,
      t = SND.ctx.currentTime;
    g.cancelScheduledValues(t);
    g.setValueAtTime(g.value, t);
    g.linearRampToValueAtTime(masterFor(), t + VOL_RAMP);
  }
  function setVolume(v) {
    S.volume = clamp01(v);
    S.sound = S.volume > 0;

    rampMaster();
  }
  function previewVolume() {
    if (!S.sound) return;
    choosePalette(null);
    phrase([{ m: deg(Math.min(TOP(), 9)), vel: 0.24 }], { wet: 1.2 });
  }
  function setSound(on) {
    if (on && S.volume <= 0) S.volume = VOL_DEFAULT;
    S.sound = on;
    rampMaster();
    if (on) phrase([{ m: deg(Math.min(TOP(), 9)), vel: 0.3 }], { wet: 1.2 });
  }

  return {
    unlockSound,
    timbre: TIMBRE,
    setVolume,
    setSound,
    previewVolume,
    frame,
    get volume() {
      return S.volume;
    },
    get enabled() {
      return S.sound;
    },
    get gain() {
      return masterFor();
    },
    connect(nodes, positions) {
      NODES = nodes;
      screen = positions;
    },
    select(i) {
      if (i != null) soundSelect(i);
      else if (S.sel != null) soundDeselect(S.sel);
      S.sel = i;
    },
    scan(i) {
      soundBob(i);
    },
  };
}
