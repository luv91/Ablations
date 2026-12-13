/* Big Model, Fixed GPUs: the film. Engine.
 *
 * The film is one page with a 1920 x 1080 stage. Nothing runs on a clock of its own:
 * window.seek(t) puts every element into the state it has at film time t (seconds),
 * and returns how many DOM values it had to change. capture.js steps t at 30 frames
 * per second and takes one picture per changed frame. Open film.html#play to watch
 * it in a browser in real time.
 */
'use strict';

const FILM = { fps: 30, scenes: [], total: 0 };

const E = {
  lin: p => p,
  out: p => 1 - Math.pow(1 - p, 3),
  in: p => p * p * p,
  inout: p => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
  back: p => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); },
};
const clamp01 = v => (v < 0 ? 0 : v > 1 ? 1 : v);

/* ---- every DOM write goes through put(), so that seek() can tell whether the picture changed ---- */
let dirty = 0;
const cache = new Map();
function put(el, key, val) {
  let c = cache.get(el);
  if (!c) { c = {}; cache.set(el, c); }
  if (c[key] === val) return;
  c[key] = val; dirty++;
  if (key === 'text') el.textContent = val;
  else if (key === 'html') el.innerHTML = val;
  else if (key === 'cls') el.className = val;
  else el.style.setProperty(key, val);
}

const TRANSFORM = { x: 1, y: 1, s: 1, sx: 1, sy: 1, r: 1 };
const DEFAULTS = { opacity: 1, x: 0, y: 0, s: 1, sx: 1, sy: 1, r: 0, w: 0, h: 0 };
const UNITLESS = { opacity: 1, zIndex: 1, fontWeight: 1, lineHeight: 1, flex: 1 };

class Scene {
  constructor(id, dur, opts, build) {
    this.id = id; this.dur = dur;
    this.step = opts.step === undefined ? null : opts.step;
    this.fin = opts.fin === undefined ? 0.3 : opts.fin;
    this.fout = opts.fout === undefined ? 0.3 : opts.fout;
    this.say = opts.say || '';
    this.root = document.createElement('section');
    this.root.className = 'scene'; this.root.id = 's-' + id;
    document.getElementById('stage').appendChild(this.root);
    this.props = new Map();   // element -> Map(property -> segments)
    this.fns = [];
    build(this);
    this.finalize();
  }

  /* make an absolutely positioned box; numbers in css are pixels */
  box(cls, css, html, parent) {
    const e = document.createElement('div');
    if (cls) e.className = cls;
    const par = parent || this.root;
    if (par !== this.root) e.classList.add('abs');
    if (css) for (const k in css) { const v = css[k]; e.style[k] = (typeof v === 'number' && !UNITLESS[k]) ? v + 'px' : v; }
    if (html !== undefined && html !== null) e.innerHTML = html;
    par.appendChild(e);
    return e;
  }

  seg(el, prop, t0, d, from, to, ease) {
    let m = this.props.get(el);
    if (!m) { m = new Map(); this.props.set(el, m); }
    let a = m.get(prop);
    if (!a) { a = []; m.set(prop, a); }
    a.push({ t0, d, from, to, ease: ease || E.out, n: a.length });
  }
  has(el, prop) { const m = this.props.get(el); return !!(m && m.get(prop)); }

  /* starting values */
  set(el, props) { for (const k in props) this.seg(el, k, -1e9, 0, props[k], props[k]); return el; }
  /* move from the value it has to a new value, starting at t, during d seconds */
  to(el, props, t, d, ease) { for (const k in props) this.seg(el, k, t, d === undefined ? 0.5 : d, undefined, props[k], ease); return el; }

  show(el, t, d) { if (!this.has(el, 'opacity')) this.set(el, { opacity: 0 }); return this.to(el, { opacity: 1 }, t, d === undefined ? 0.4 : d); }
  hide(el, t, d) { return this.to(el, { opacity: 0 }, t, d === undefined ? 0.3 : d, E.lin); }
  rise(el, t, d, dy) {
    if (!this.has(el, 'opacity')) this.set(el, { opacity: 0 });
    if (!this.has(el, 'y')) this.set(el, { y: dy === undefined ? 24 : dy });
    return this.to(el, { opacity: 1, y: 0 }, t, d === undefined ? 0.5 : d);
  }
  pop(el, t, d) {
    if (!this.has(el, 'opacity')) this.set(el, { opacity: 0 });
    if (!this.has(el, 's')) this.set(el, { s: 0.5 });
    this.to(el, { opacity: 1 }, t, 0.15);
    return this.to(el, { s: 1 }, t, d === undefined ? 0.4 : d, E.back);
  }
  /* f(p, t) is called on every frame of the scene; p runs 0..1 between t0 and t0 + d */
  fn(t0, d, f) { this.fns.push({ t0, d, f }); }
  count(el, t, d, a, b, fmt, ease) { const e = ease || E.out; this.fn(t, d, p => put(el, 'text', fmt(a + (b - a) * e(p)))); }

  finalize() {
    for (const m of this.props.values()) {
      for (const [prop, a] of m) {
        a.sort((p, q) => (p.t0 - q.t0) || (p.n - q.n));
        let prev = DEFAULTS[prop];
        for (const s of a) { if (s.from === undefined) s.from = prev; prev = s.to; }
      }
    }
  }

  apply(t) {
    for (const [el, m] of this.props) {
      let tf = null;
      for (const [prop, a] of m) {
        let s = a[0];
        for (let i = 1; i < a.length && a[i].t0 <= t; i++) s = a[i];
        let v;
        if (t <= s.t0) v = s.from;
        else { const p = s.d > 0 ? Math.min(1, (t - s.t0) / s.d) : 1; v = s.from + (s.to - s.from) * s.ease(p); }
        if (TRANSFORM[prop]) { if (!tf) tf = { x: 0, y: 0, s: 1, sx: 1, sy: 1, r: 0 }; tf[prop] = v; }
        else if (prop === 'opacity') put(el, 'opacity', v.toFixed(3));
        else if (prop === 'w') put(el, 'width', v.toFixed(1) + 'px');
        else if (prop === 'h') put(el, 'height', v.toFixed(1) + 'px');
        else put(el, prop, v.toFixed(1) + 'px');
      }
      if (tf) put(el, 'transform', 'translate(' + tf.x.toFixed(1) + 'px,' + tf.y.toFixed(1) + 'px) rotate(' + tf.r.toFixed(2) + 'deg) scale(' + (tf.s * tf.sx).toFixed(4) + ',' + (tf.s * tf.sy).toFixed(4) + ')');
    }
    for (const f of this.fns) f.f(f.d > 0 ? clamp01((t - f.t0) / f.d) : (t >= f.t0 ? 1 : 0), t);
  }
}

function scene(id, dur, opts, build) { FILM.scenes.push(new Scene(id, dur, opts || {}, build)); }

/* ---- the strip of the eight steps, on screen from Step 1 on ---- */
const STEPS = ['Fit', 'Why slow', 'All GPUs', 'Engine', 'Chunk size', 'Precision', 'Context', 'Scale'];
let stripEl = null, stripCells = [];
function buildStrip() {
  stripEl = document.getElementById('strip');
  STEPS.forEach((s, i) => {
    const d = document.createElement('div');
    d.innerHTML = '<b>' + (i + 1) + '</b>' + s;
    stripEl.appendChild(d); stripCells.push(d);
  });
}
function applyStrip(i, lt) {
  const sc = FILM.scenes[i], prev = FILM.scenes[i - 1], next = FILM.scenes[i + 1];
  let o = 0;
  if (sc.step !== null) {
    o = 1;
    if (!prev || prev.step === null) o = Math.min(o, clamp01(lt / 0.4));
    if (next && next.step === null) o = Math.min(o, clamp01((sc.dur - lt) / 0.3));
    for (let k = 0; k < 8; k++) put(stripCells[k], 'cls', (k + 1 < sc.step) ? 'done' : (k + 1 === sc.step ? 'now' : ''));
  }
  put(stripEl, 'opacity', o.toFixed(3));
}

function layout() {
  let t = 0;
  for (const sc of FILM.scenes) { sc.start = Math.round(t * FILM.fps) / FILM.fps; t += sc.dur; }
  FILM.total = t;
}

window.seek = function (t) {
  dirty = 0;
  const n = FILM.scenes.length;
  for (let i = 0; i < n; i++) {
    const sc = FILM.scenes[i], lt = t - sc.start;
    const active = lt >= -1e-6 && (lt < sc.dur - 1e-6 || (i === n - 1 && lt <= sc.dur + 1e-6));
    if (!active) { put(sc.root, 'display', 'none'); continue; }
    put(sc.root, 'display', 'block');
    // a scene fades in and out, except where fin or fout is 0 (the first and the last picture of the film)
    put(sc.root, 'opacity', Math.max(0, Math.min(1, sc.fin > 0 ? lt / sc.fin : 1, sc.fout > 0 ? (sc.dur - lt) / sc.fout : 1)).toFixed(3));
    sc.apply(Math.max(0, lt));
    applyStrip(i, lt);
  }
  return dirty;
};
/* what each scene says, for the transcript on the project page */
function sceneText(s) {
  const q = sel => { const e = s.root.querySelector(sel); if (!e) return ''; const d = document.createElement('div'); d.innerHTML = e.innerHTML.replace(/<br\s*\/?>/g, ' '); return d.textContent.replace(/\s+/g, ' ').trim(); };
  return { kicker: q('.kicker'), headline: s.say || q('.headline'), caption: q('.caption') };
}
window.filmInfo = () => ({ fps: FILM.fps, total: FILM.total, scenes: FILM.scenes.map(s => Object.assign({ id: s.id, start: s.start, dur: s.dur }, sceneText(s))) });

window.filmStart = async function () {
  await document.fonts.load('600 32px "Inter Variable"');
  await document.fonts.load('600 32px "Source Serif 4 Variable"');
  await document.fonts.ready;
  buildStrip();
  window.buildScenes();
  layout();
  window.seek(0);
  const m = /play(?:=([\d.]+))?/.exec(location.hash);
  if (m) {                                   // real-time preview in a browser
    const t0 = performance.now() - (m[1] ? parseFloat(m[1]) * 1000 : 0);
    const tick = () => { const t = (performance.now() - t0) / 1000; window.seek(Math.min(t, FILM.total)); if (t < FILM.total) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  }
  return true;
};
