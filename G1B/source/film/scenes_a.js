/* Big Model, Fixed GPUs: the film. Scenes, part 1 (title to Step 4).
 * Every number on screen is taken from the paper (scripts/data.py and data/derived.json). */
'use strict';

const L = 120, R = 1800, W = 1680;

const ICON = {
  ok: s => '<svg width="' + s + '" height="' + s + '" viewBox="0 0 48 48" style="display:block"><circle cx="24" cy="24" r="23" fill="#0a9c2f"/><path d="M13 25.5l7.5 7.5L35 16.5" fill="none" stroke="#fff" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  no: s => '<svg width="' + s + '" height="' + s + '" viewBox="0 0 48 48" style="display:block"><circle cx="24" cy="24" r="23" fill="#d93a3b"/><path d="M15.5 15.5l17 17M32.5 15.5l-17 17" fill="none" stroke="#fff" stroke-width="5.5" stroke-linecap="round"/></svg>',
  arrow: (w, col) => '<svg width="' + w + '" height="28" viewBox="0 0 ' + w + ' 28" style="display:block"><path d="M3 14H' + (w - 6) + 'M' + (w - 17) + ' 4l11 10-11 10" fill="none" stroke="' + (col || '#52606f') + '" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  doc: (w, h) => '<svg width="' + w + '" height="' + h + '" viewBox="0 0 40 52" style="display:block"><path d="M4 2h22l10 10v36a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z" fill="#fff" stroke="#1b2430" stroke-width="3" stroke-linejoin="round"/><path d="M9 20h22M9 28h22M9 36h14" stroke="#8795a5" stroke-width="3" stroke-linecap="round"/></svg>',
};

const wOf = el => el.getBoundingClientRect().width;

function head(c, kicker, headline) {
  c.box('kicker', null, kicker);
  return c.box('headline', null, headline);
}
function caption(c, t, html) { const e = c.box('caption', null, html); c.rise(e, t, 0.5, 14); return e; }

/* a GPU drawn as a chip; .on is the blue "computing" state */
function gpu(c, x, y, s, label, core, parent) {
  const g = c.box('gpu', { left: x, top: y, width: s, height: s }, null, parent);
  g.style.setProperty('--s', s + 'px');
  if (s < 60) g.classList.add('small');
  const nm = label ? '<div class="nm">' + label + '</div>' : '';
  g.innerHTML = (core ? '<div class="core"></div>' : '') + nm +
    '<div class="on">' + (core ? '<div class="core" style="border-color:rgba(255,255,255,.45)"></div>' : '') + nm + '</div>';
  return { el: g, on: g.querySelector('.on'), cx: x + s / 2, cy: y + s / 2, x, y, s };
}
/* the server: a frame, a cable, and eight chips in a row */
function serverRow(c, top, height, gy, s, tag) {
  const frame = c.box('server', { left: L, top: top, width: W, height: height }, '<div class="tag">' + tag + '</div>');
  const gap = (W - 120 - 8 * s) / 7, x0 = L + 60, pitch = s + gap;
  const cable = c.box('cable', { left: x0 + s / 2, top: gy + s / 2 - 4, width: 7 * pitch });
  const chips = [];
  for (let i = 0; i < 8; i++) chips.push(gpu(c, x0 + i * pitch, gy, s, 'GPU ' + i));
  return { frame, cable, chips, x0, pitch, cxAt: p => x0 + s / 2 + p * pitch };
}
/* a horizontal bar that grows, with its value after it */
function hbar(c, o) {
  const bar = c.box('bar ' + (o.cls || ''), { left: o.x, top: o.y, width: 0, height: o.h });
  c.set(bar, { w: 0 }); c.to(bar, { w: o.w }, o.t, o.d === undefined ? 0.8 : o.d, o.ease || E.out);
  const vh = o.vcls && o.vcls.indexOf('num') >= 0 ? 58 : 40;
  const val = c.box(o.vcls || 'lab b tn', { left: o.x + o.w + 18, top: o.y + (o.h - vh) / 2 }, o.value);
  c.show(val, o.t + (o.d === undefined ? 0.8 : o.d) * 0.55, 0.3);
  return { bar, val, end: o.x + o.w };
}

window.buildScenesA = function () {

  /* ------------------------------------------------------------------ 0. title */
  scene('title', 6.3, { fin: 0, say: 'Big Model, Fixed GPUs: how to make it fit, make it fast, and keep it accurate. One 122B model on eight NVIDIA A100 GPUs with 40 GB each. From 105.9 s to 7.23 s per request, with the same weights.' }, c => {
    c.root.classList.add('t0');
    c.box('big1', { left: L, top: 196 }, 'Big Model, Fixed GPUs');     // on screen from the first frame: it is the thumbnail of the file
    c.rise(c.box('big2', { left: L, top: 384 }, 'How to make it fit, make it fast, and keep it accurate'), 0.5, 0.6);
    const s = 140, pitch = (W - s) / 7;
    c.show(c.box('cable', { left: L + s / 2, top: 600 + s / 2 - 4, width: W - s }), 1.3, 0.4);
    for (let i = 0; i < 8; i++) {
      const g = gpu(c, L + i * pitch, 600, s, 'GPU ' + i);
      c.show(g.el, 1.3 + i * 0.05, 0.3);
      c.show(g.on, 2.1 + i * 0.13, 0.22);
    }
    c.show(c.box('lab', { left: L, top: 806, fontSize: 42 }, 'One 122B model on eight NVIDIA A100 GPUs with 40 GB each.'), 3.0, 0.5);
    c.show(c.box('lab b', { left: L, top: 866, fontSize: 42 }, 'From 105.9 s to 7.23 s per request, with the same weights.'), 3.9, 0.5);
  });

  /* ------------------------------------------------------------------ 1. the problem */
  scene('problem', 11.7, {}, c => {
    head(c, 'The problem', 'The model is larger than the memory of one GPU.');
    const k = 6.2, cap = 39.5 * k, full = 233 * k;
    const la = c.box('lab', { left: L, top: 292 }, 'Memory we can use on one A100 GPU');
    const ba = c.box('', { left: L, top: 342, width: cap, height: 76, border: '5px solid var(--ink)', borderRadius: 12, background: '#fff' });
    const na = c.box('num', { left: L + cap + 26, top: 351 }, '39.5 GiB');
    [la, ba, na].forEach(e => c.show(e, 0.9, 0.5));

    const clip = c.box('', { left: L, top: 446, width: 0, height: 76, overflow: 'hidden', borderRadius: 12 });
    c.box('', { left: 0, top: 0, width: cap, height: 76, background: 'var(--compute)' }, null, clip);
    c.box('', { left: cap, top: 0, width: full - cap, height: 76, background: 'var(--bad)' }, null, clip);
    const nb = c.box('num', { left: L + 26, top: 455 }, '0 GiB');
    const lb = c.box('lab', { left: L, top: 538 }, 'Weights of the model (Qwen3.5-122B-A10B, 16 bits per weight)');
    c.show(lb, 2.0, 0.4); c.show(nb, 2.3, 0.2);
    c.set(clip, { w: 0 }); c.to(clip, { w: full }, 2.4, 1.9, E.inout);
    c.fn(2.4, 1.9, p => { const v = E.inout(p); put(nb, 'left', (L + full * v + 26).toFixed(1) + 'px'); put(nb, 'text', Math.round(233 * v) + ' GiB'); });
    c.show(c.box('dashv', { left: L + cap - 2, top: 340, height: 194 }), 2.2, 0.4);
    c.pop(c.box('chip bad', { left: L, top: 596, fontSize: 30 }, 'Does not fit on one GPU'), 4.5);

    const qs = [['1. Fit', 'Does the model fit in the memory of the GPUs we have?'],
                ['2. Speed', 'Once it fits, how fast can it generate output?'],
                ['3. Accuracy', 'Do the changes we make change its answers?']];
    qs.forEach((q, i) => {
      const card = c.box('card', { left: L + i * 572, top: 706, width: 536, height: 196, padding: '24px 30px' },
        '<div class="step-t" style="font-size:50px">' + q[0] + '</div><div style="font-size:31px;line-height:1.28;margin-top:12px;color:var(--ink2)">' + q[1] + '</div>');
      c.rise(card, 5.4 + i * 0.8, 0.5);
    });
  });

  /* ------------------------------------------------------------------ 2. Step 1: fit, by number of GPUs */
  scene('fit-count', 12.3, { step: 1 }, c => {
    head(c, 'Step 1: Does it fit?', 'Add GPUs until each share of the weights fits.');
    const base = 750, k = 400 / 233, limH = 39.5 * k, lim = base - limH;
    c.show(c.box('formula', { left: 700, top: 300 }, '<i>weights per GPU</i> = 233 GiB ÷ <i>number of GPUs</i>'), 0.7, 0.5);
    c.show(c.box('', { left: L, top: base, width: W, height: 4, background: 'var(--ink)' }), 0.5, 0.4);
    c.show(c.box('dash', { left: L, top: lim - 2, width: W }), 0.9, 0.4);
    c.show(c.box('lab', { left: L, top: lim - 96, lineHeight: 1.2 }, '<b style="font-weight:700">39.5 GiB</b><br><span class="mut" style="font-size:27px">usable on one GPU</span>'), 0.9, 0.4);

    const cols = [[1, 233.0, '233'], [2, 116.5, '116.5'], [4, 58.2, '58.2'], [8, 29.1, '29.1']];
    const cx = [480, 860, 1240, 1620], bw = 150, T = [1.5, 3.3, 5.1, 6.9];
    cols.forEach((col, i) => {
      const n = col[0], gib = col[1], h = gib * k, t = T[i], fits = gib <= 39.5;
      const clip = c.box('', { left: cx[i] - bw / 2, bottom: 1080 - base, width: bw, height: 0, overflow: 'hidden', borderRadius: '10px 10px 0 0' });
      c.box('', { left: 0, bottom: 0, width: bw, height: Math.min(h, limH), background: fits ? 'var(--compute)' : '#9aa7b6' }, null, clip);
      if (!fits) c.box('', { left: 0, bottom: limH, width: bw, height: h - limH, background: 'var(--bad)' }, null, clip);
      c.set(clip, { h: 0 }); c.to(clip, { h: h }, t, 0.9, E.out);

      const nb = c.box('num', { left: cx[i] - 190, top: Math.min(base - h - 66, lim - 74), width: 380, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 14 },
        '<span class="v">0</span><span class="ic" style="display:block;opacity:0">' + (fits ? ICON.ok(44) : ICON.no(44)) + '</span>');
      const v = nb.querySelector('.v'), ic = nb.querySelector('.ic');
      c.show(nb, t, 0.2);
      c.count(v, t, 0.9, 0, gib, x => (gib % 1 === 0 ? Math.round(x) : x.toFixed(1)) + ' GiB');
      c.pop(ic, t + 1.0, 0.4);

      const cs = 34, cg = 8, tw = n * cs + (n - 1) * cg;
      for (let j = 0; j < n; j++) {
        const g = gpu(c, cx[i] - tw / 2 + j * (cs + cg), base + 16, cs, null, false);
        c.show(g.el, t - 0.5 + j * 0.03, 0.3);
        if (fits) c.show(g.on, t + 1.0 + j * 0.04, 0.25);
      }
      c.show(c.box('lab b c', { left: cx[i] - 150, top: base + 58, width: 300 }, n + (n === 1 ? ' GPU' : ' GPUs')), t - 0.5, 0.3);
    });
    caption(c, 8.6, 'With 16-bit weights, the model fits only on all eight GPUs.');
  });

  /* ------------------------------------------------------------------ 3. Step 1: the memory of one GPU */
  scene('fit-ledger', 11.4, { step: 1 }, c => {
    head(c, 'Step 1: Does it fit?', 'Each GPU also needs room for the prompt.');
    c.show(c.box('formula', { left: L, top: 286 }, '<i>weights</i> + <i>cache</i> + <i>other</i> must fit in 39.5 GiB, on every GPU'), 0.6, 0.5);
    const k = W / 39.5, y = 410, h = 96;
    c.show(c.box('', { left: L - 6, top: y - 6, width: W + 12, height: h + 12, border: '6px solid var(--ink)', borderRadius: 16, background: '#fff' }), 0.6, 0.5);
    c.show(c.box('lab s', { left: L, top: y + h + 16 }, 'The memory of one GPU: 39.5 GiB to use. Each of the eight GPUs holds the same.'), 0.6, 0.5);

    const parts = [['var(--compute)', 28.66, 'Weights', '28.7 GiB', 1.4],
                   ['var(--orange)', 6.6, 'Cache for one prompt of 256K tokens', '6.6 GiB', 2.9],
                   ['#6b7887', 0.74, 'Other', '0.7 GiB', 4.4]];
    let x = L;
    parts.forEach((p, i) => {
      const w = p[1] * k, t = p[4];
      const seg = c.box('', { left: x, top: y, width: 0, height: h, background: p[0], borderRadius: i === 0 ? '9px 0 0 9px' : 0 });
      c.set(seg, { w: 0 }); c.to(seg, { w: w }, t, 0.8, E.inout);
      const ry = 604 + i * 56;
      c.show(c.box('', { left: L, top: ry + 5, width: 30, height: 30, borderRadius: 6, background: p[0] }), t, 0.3);
      c.show(c.box('lab', { left: L + 50, top: ry }, p[2]), t, 0.3);
      c.show(c.box('lab b r', { left: L + 720, top: ry, width: 200 }, p[3]), t + 0.3, 0.3);
      x += w;
    });
    c.show(c.box('lab s c', { left: L + 36.0 * k, top: y + 30, width: 3.5 * k }, '3.5 free'), 6.5, 0.4);
    c.show(c.box('lab s', { left: 1180, top: 604, width: 620, whiteSpace: 'normal', lineHeight: 1.3 }, 'The cache keeps a few numbers for every token of the prompt, so the model reads the prompt only once.'), 2.9, 0.5);
    c.show(c.box('', { left: L, top: 776, width: 920, height: 4, background: 'var(--ink)' }), 5.6, 0.3);
    c.show(c.box('lab b', { left: L + 50, top: 788 }, 'In use'), 5.6, 0.3);
    c.show(c.box('num r', { left: L + 620, top: 780, width: 300 }, '36.0 GiB'), 5.8, 0.3);
    c.pop(c.box('chip good', { left: 1180, top: 786, fontSize: 32 }, 'Fits, with 3.5 GiB to spare'), 6.5);
    caption(c, 7.4, 'Step 1 answer: 16-bit weights on eight GPUs, with room for one prompt of 256K tokens.');
  });

  /* ------------------------------------------------------------------ 4. Step 1: mixture of experts */
  scene('moe', 10.5, { step: 1 }, c => {
    head(c, 'Step 1: Does it fit?', 'One token uses about 10B parameters. Memory must still hold all 122B.');
    const cs = 34, g = 8, gx = L, gy = 350, cells = [];
    for (let r = 0; r < 8; r++) for (let q = 0; q < 32; q++) cells.push(c.box('sq', { left: gx + q * (cs + g), top: gy + r * (cs + g), width: cs, height: cs }));
    let seed = 20261213;
    const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
    const NT = 215, toks = [], first = new Array(256).fill(1e9);
    for (let j = 0; j < NT; j++) {
      const s = new Set(); while (s.size < 8) s.add(Math.floor(rnd() * 256));
      toks.push(Array.from(s)); s.forEach(i => { if (first[i] > j) first[i] = j; });
    }
    const usedBy = n => { let m = 0; for (let i = 0; i < 256; i++) if (first[i] < n) m++; return m; };
    const arrive = t => t < 0.9 ? 0 : t < 2.6 ? 1 : t < 4.2 ? 2 : Math.min(NT, 2 + Math.floor(12 * (t - 4.2) + 9 * (t - 4.2) * (t - 4.2)));

    c.box('lab s', { left: 1510, top: 350 }, 'Token');
    const nTok = c.box('num', { left: 1510, top: 384 }, '0');
    c.box('lab s', { left: 1510, top: 500 }, 'Experts used so far');
    const nUsed = c.box('num', { left: 1510, top: 534 }, '0');
    c.fn(0, 0, (p, t) => {
      const n = arrive(t), cur = n > 0 ? toks[n - 1] : [], done = n >= NT && t > 8.6;
      for (let i = 0; i < 256; i++) {
        let col = '#d3dbe5';
        if (first[i] < n) col = '#a9cdf5';
        if (n === 2 && toks[0].indexOf(i) >= 0) col = '#257de0';
        if (!done && cur.indexOf(i) >= 0) col = (n === 2) ? '#f47230' : '#257de0';
        put(cells[i], 'background', col);
      }
      put(nTok, 'text', String(n));
      put(nUsed, 'text', usedBy(n) + ' of 256');
    });
    c.show(c.box('lab', { left: L, top: 706 }, 'One layer has 256 experts (blocks of weights). Each token is sent to 8 of them.'), 0.5, 0.5);
    c.show(c.box('lab s', { left: L, top: 754 }, 'Illustration: the 8 experts of each token are drawn at random here.'), 0.5, 0.5);
    caption(c, 6.4, 'Compute follows the 10B active parameters. Memory follows the 122B total.');
  });

  /* ------------------------------------------------------------------ 5. Step 2: the default placement */
  scene('layer-split', 12.6, { step: 2 }, c => {
    head(c, 'Step 2: Why is it slow?', 'The default placement puts the layers on the GPUs in order. Only one GPU works at a time.');
    const s = 116, gy = 374;
    const sv = serverRow(c, 326, 248, gy, s, 'One server with eight A100 GPUs');
    c.box('lab s c', { left: L, top: gy + s + 20, width: W }, 'Layers 1 to 48 of the model, from left to right');
    const pk = c.box('packet', { left: 0, top: gy + s / 2 - 15 });
    const P = 0.5, t0 = 1.0;
    c.fn(0, 0, (p, t) => {
      const u = (t - t0) / P, a = Math.floor(u), f = u - a;
      for (let i = 0; i < 8; i++) {
        let o = 0;
        if (u >= 0) {
          if (i === ((a % 8) + 8) % 8) o = Math.min(1, f / 0.14);
          else if (i === (((a - 1) % 8) + 8) % 8 && a > 0) o = Math.max(0, 1 - f / 0.14);
        }
        put(sv.chips[i].on, 'opacity', o.toFixed(2));
      }
      // the request moves to the next GPU through the cable between them
      const ai = ((a % 8) + 8) % 8, mv = clamp01((f - 0.7) / 0.3);
      const vis = u >= 0 && mv > 0 && ai < 7;
      const xa = sv.chips[ai].x + s + 6, xb = ai < 7 ? sv.chips[ai + 1].x - 36 : xa;
      put(pk, 'opacity', vis ? '1' : '0');
      put(pk, 'transform', 'translate(' + (xa + (xb - xa) * E.inout(mv)).toFixed(1) + 'px,0)');
    });

    const big = c.box('big', { left: L, top: 596 }, '0.0 s');
    c.show(big, 4.4, 0.3);
    c.count(big, 4.4, 1.3, 0, 105.9, x => x.toFixed(1) + ' s');
    c.show(c.box('lab', { left: L, top: 718 }, 'for one request with a prompt of 128K tokens'), 4.8, 0.4);

    const mx = 1010, my = 618, ms = 56;
    for (let i = 0; i < 8; i++) {
      const q = c.box('', { left: mx + i * (ms + 12), top: my, width: ms, height: ms, borderRadius: 9, background: 'var(--wait)', overflow: 'hidden' });
      if (i === 0) { const fill = c.box('', { left: 0, top: 0, width: 0, height: ms, background: 'var(--compute)' }, null, q); c.set(fill, { w: 0 }); c.to(fill, { w: 0.435 * ms }, 7.6, 0.6); }
      c.show(q, 7.2 + i * 0.04, 0.3);
    }
    c.show(c.box('lab', { left: mx, top: my + ms + 22, width: 790, whiteSpace: 'normal', lineHeight: 1.28 }, 'In a profiled run, the eight GPUs together did the work of <b>0.44 GPUs</b>.'), 7.4, 0.4);
    caption(c, 9.4, 'A model that fits is not yet fast.');
  });

  /* ------------------------------------------------------------------ 6. Step 2: prefill and decode */
  scene('phases', 13.2, { step: 2 }, c => {
    head(c, 'Step 2: Why is it slow?', 'A request has two phases: read the prompt, then write the answer.');
    c.show(c.box('lab', { left: L, top: 296 }, 'Prompt: 128K tokens. A token is a piece of a word.'), 0.6, 0.4);
    c.show(c.box('lab r', { left: 1300, top: 296, width: 500 }, 'Answer: about 43 tokens'), 0.6, 0.4);
    const sy = 346, sh = 56, pw = 1300;
    const pat = col => 'repeating-linear-gradient(90deg,' + col + ' 0 8px,transparent 8px 10px)';
    c.show(c.box('', { left: L, top: sy, width: pw, height: sh, background: pat('#b9c4d1') }), 0.6, 0.4);
    const read = c.box('', { left: L, top: sy, width: 0, height: sh, background: pat('#257de0') });
    c.set(read, { w: 0 }); c.to(read, { w: pw }, 1.4, 3.6, E.lin);
    c.show(c.box('', { left: 1436, top: sy + 14 }, ICON.arrow(48)), 0.6, 0.4);
    for (let j = 0; j < 12; j++) {
      c.box('', { left: 1500 + j * 25, top: sy, width: 20, height: sh, background: '#d3dbe5' });
      const tk = c.box('', { left: 1500 + j * 25, top: sy, width: 20, height: sh, background: 'var(--orange)' });
      c.show(tk, 5.2 + j * 0.09, 0.08);
    }
    c.show(c.box('lab b', { left: L, top: sy + sh + 14 }, 'Prefill: the model reads the whole prompt'), 1.2, 0.4);
    c.show(c.box('lab b r', { left: 1000, top: sy + sh + 14, width: 800 }, 'Decode: it writes the answer token by token'), 5.0, 0.4);

    const by = 520, bh = 84, kx = W / 105.9, wpre = 96.5 * kx, wdec = W - wpre;
    c.show(c.box('', { left: L, top: by, width: W, height: bh, background: '#e1e7ee', borderRadius: 10 }), 0.6, 0.4);
    const b1 = c.box('', { left: L, top: by, width: 0, height: bh, background: 'var(--compute)', borderRadius: '10px 0 0 10px' });
    c.set(b1, { w: 0 }); c.to(b1, { w: wpre }, 1.4, 3.6, E.lin);
    const b2 = c.box('', { left: L + wpre, top: by, width: 0, height: bh, background: 'var(--orange)', borderRadius: '0 10px 10px 0' });
    c.set(b2, { w: 0 }); c.to(b2, { w: wdec }, 5.2, 1.1, E.lin);
    c.show(c.box('num', { left: L + 28, top: by + 13, color: '#fff' }, 'Prefill 96.5 s'), 4.9, 0.3);
    c.show(c.box('num c', { left: L + wpre, top: by + 13, width: wdec, color: '#fff', fontSize: 40, lineHeight: '58px' }, '9.4 s'), 6.3, 0.3);
    c.show(c.box('lab s', { left: L, top: by + bh + 10 }, 'Time of one request on the default placement'), 0.6, 0.4);
    c.show(c.box('lab s r', { left: 1300, top: by + bh + 10, width: 500 }, '105.9 s in total'), 6.5, 0.3);

    c.show(c.box('formula', { left: L, top: 690 }, '<i>request time</i> = <i>time to first token</i> + <i>output tokens</i> × <i>time per output token</i>'), 7.2, 0.5);
    c.show(c.box('num', { left: L + 28, top: 786 }, '105.9 s = 96.5 s + 9.4 s'), 8.2, 0.4);
    caption(c, 9.4, '91% of this request is prefill. So we first speed up reading the prompt.');
  });

  /* ------------------------------------------------------------------ 7. Step 3: pipeline */
  scene('pipeline', 12.6, { step: 3 }, c => {
    head(c, 'Step 3: Make all GPUs work', 'First try, a pipeline: cut the prompt into chunks, so that several GPUs work at once.');
    const s = 110, gy = 406;
    const sv = serverRow(c, 326, 252, gy, s, 'The same server and placement. The numbered squares are chunks of the prompt.');
    c.show(c.box('lab s c', { left: L, top: gy + s + 14, width: W }, 'During prefill, each GPU computes about 37% of the time.'), 5.0, 0.4);
    const NCH = 8, t0 = 1.0, dt = 0.5, ch = [];
    for (let j = 0; j < NCH; j++) ch.push(c.box('', { left: 0, top: gy - 54, width: 44, height: 44, borderRadius: 8, background: 'var(--deep)', color: '#fff', fontSize: 26, fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: 0 }, String(j + 1)));
    c.fn(0, 0, (p, t) => {
      const u0 = (((t - t0) % 8.6) + (t < t0 ? -100 : 0)) / dt, lit = [0, 0, 0, 0, 0, 0, 0, 0];
      for (let j = 0; j < NCH; j++) {
        const u = u0 - j, st = Math.floor(u), f = u - st;
        let pos = st + E.inout(clamp01((f - 0.62) / 0.38));
        let o = 1;
        if (pos < 0) { o = clamp01(1 + pos * 1.6); pos *= 0.42; }
        if (pos > 7) { o = clamp01(1 - (pos - 7) * 2.2); pos = 7 + (pos - 7) * 0.42; }
        if (u < -1) o = 0;
        put(ch[j], 'opacity', o.toFixed(2));
        put(ch[j], 'transform', 'translate(' + (sv.cxAt(pos) - 22).toFixed(1) + 'px,0)');
        if (st >= 0 && st <= 7) lit[st] = Math.max(lit[st], Math.min(1, f / 0.12, Math.max(0, (0.66 - f) / 0.12)));
      }
      for (let i = 0; i < 8; i++) put(sv.chips[i].on, 'opacity', lit[i].toFixed(2));
    });

    const bx = 470, kx = 1000 / 105.9;
    c.show(c.box('lab b', { left: L, top: 618 }, 'Layer split (default)'), 0.5, 0.4);
    hbar(c, { x: bx, y: 610, h: 56, w: 105.9 * kx, cls: 'g', t: 0.5, d: 0.6, value: '105.9 s', vcls: 'num' });
    c.show(c.box('lab b', { left: L, top: 694 }, 'Pipeline'), 5.6, 0.4);
    const r2 = hbar(c, { x: bx, y: 686, h: 56, w: 43.76 * kx, t: 5.6, d: 0.8, value: '43.8 s', vcls: 'num' });
    c.pop(c.box('chip neu', { left: r2.end + 18 + wOf(r2.val) + 22, top: 692, fontSize: 30, background: 'var(--compute)', color: '#fff' }, '2.37× faster'), 6.6);
    c.pop(c.box('chip good', { left: bx, top: 764, fontSize: 30 }, 'Identical output on 60 of 60 test items'), 7.4);
    caption(c, 8.4, 'The fast GPUs wait for the slow ones. For this prompt, a pipeline can reach about 3×.');
  });

  /* ------------------------------------------------------------------ 8. Step 3: tensor parallelism */
  scene('tensor-parallel', 11.4, { step: 3 }, c => {
    head(c, 'Step 3: Make all GPUs work', 'Tensor parallelism: every GPU holds a slice of every layer. All eight work on every token.');
    const s = 110, gy = 372;
    const sv = serverRow(c, 318, 254, gy, s, 'The same server, a different split of the model');
    const lines = [];
    sv.chips.forEach((g, i) => {
      c.show(g.on, 0.9 + i * 0.05, 0.25);
      const ln = c.box('', { left: 0, top: 0, width: s, height: 22, background: '#7db8f5', opacity: 0 }, null, g.on);
      g.on.insertBefore(ln, g.on.firstChild); g.on.style.overflow = 'hidden';
      lines.push(ln);
    });
    const dots = [];
    for (let i = 0; i < 7; i++) dots.push(c.box('', { left: 0, top: gy + s / 2 - 9, width: 18, height: 18, borderRadius: 9, background: 'var(--orange)', opacity: 0 }));
    const lay = c.box('lab c', { left: L, top: gy + s + 18, width: W }, '');
    const PER = 2.4;
    c.fn(0, 0, (p, t) => {
      const on = t >= 1.5, u = on ? ((t - 1.5) % PER) / PER : 0;
      const layer = Math.min(48, Math.floor(u * 48) + 1);
      for (let i = 0; i < 8; i++) {
        put(lines[i], 'opacity', on ? '1' : '0');
        put(lines[i], 'transform', 'translate(0,' + (u * (s - 22)).toFixed(1) + 'px)');
      }
      for (let i = 0; i < 7; i++) {
        const gapL = sv.chips[i].x + s + 8, gapW = sv.pitch - s - 16 - 18;
        const v = ((t * 2.2 + i * 0.37) % 1);
        put(dots[i], 'opacity', on ? '1' : '0');
        put(dots[i], 'transform', 'translate(' + (gapL + (i % 2 ? 1 - v : v) * gapW).toFixed(1) + 'px,0)');
      }
      put(lay, 'html', on ? 'Layer <b>' + layer + '</b> of 48: all eight GPUs compute it at the same time' : '');
    });

    const bx = 720, kx = 860 / 105.9, ys = [600, 664, 728];
    c.show(c.box('lab b', { left: L, top: ys[0] + 2 }, 'Layer split (default)'), 0.5, 0.4);
    hbar(c, { x: bx, y: ys[0], h: 44, w: 105.9 * kx, cls: 'g', t: 0.5, d: 0.6, value: '105.9 s' });
    c.show(c.box('lab b', { left: L, top: ys[1] + 2 }, 'Pipeline'), 0.5, 0.4);
    hbar(c, { x: bx, y: ys[1], h: 44, w: 43.76 * kx, cls: 'g', t: 0.5, d: 0.6, value: '43.8 s' });
    c.show(c.box('lab b', { left: L, top: ys[2] + 2 }, 'Tensor parallelism (vLLM engine)'), 4.4, 0.4);
    const r3 = hbar(c, { x: bx, y: ys[2], h: 44, w: 11.05 * kx, t: 4.4, d: 0.7, value: '11.05 s' });
    const c3 = c.box('chip neu', { left: r3.end + 18 + wOf(r3.val) + 22, top: ys[2] - 1, fontSize: 30, background: 'var(--compute)', color: '#fff' }, '9.77× faster');
    c.pop(c3, 5.3);
    c.pop(c.box('chip good', { left: r3.end + 18 + wOf(r3.val) + 22 + wOf(c3) + 18, top: ys[2] - 1, fontSize: 30 }, 'Same score on 60 test items'), 6.2);
    caption(c, 7.4, 'Step 3 answer: a request with a 128K prompt takes 11.05 s instead of 105.9 s.');
  });

  /* ------------------------------------------------------------------ 9. Step 4: engine settings */
  scene('engine', 13.2, { step: 4 }, c => {
    head(c, 'Step 4: Which engine settings matter?', 'Two default settings carry the speed. Keep them on.');
    const lx = 760, bx = 1160;
    // --- CUDA graphs: the cable is drawn to scale, its length is the time of one output token
    c.show(c.box('step-t', { left: L, top: 300, fontSize: 50 }, 'CUDA graphs'), 0.6, 0.4);
    c.show(c.box('lab s', { left: L, top: 372, width: 560, whiteSpace: 'normal', lineHeight: 1.3 }, 'The engine records the GPU operations of one step, and replays them with a single launch.'), 0.6, 0.4);
    c.show(c.box('lab s', { left: bx, top: 286 }, 'Time for one output token (length of the cable)'), 1.2, 0.4);
    const kms = 370 / 97.0, cw = 64;
    const lane = (y, name, sub, ms, value, t, many) => {
      c.show(c.box('lab b', { left: lx, top: y - 6 }, name), t, 0.4);
      c.show(c.box('lab s', { left: lx, top: y + 34, fontSize: 25 }, sub), t, 0.4);
      const len = ms * kms, x0 = bx + cw;
      const grp = [];
      grp.push(c.box('', { left: bx, top: y, width: cw, height: 48, border: '3px solid var(--ink)', borderRadius: 8, background: '#fff', fontSize: 22, fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center' }, 'CPU'));
      const cab = c.box('cable', { left: x0, top: y + 20, width: 0 }); c.set(cab, { w: 0 }); c.to(cab, { w: len }, t + 0.2, 0.8, E.inout);
      const chip = gpu(c, x0 + len, y + 2, 44, null, true); c.show(chip.on, t + 1.0, 0.2);
      grp.push(chip.el);
      grp.forEach(e => c.show(e, t, 0.3));
      c.show(c.box('lab b', { left: x0 + len + 44 + 18, top: y + 4 }, value), t + 1.0, 0.3);
      const n = many ? Math.floor(len / 20) : 1, ds = many ? 10 : 18, dots = [];
      for (let i = 0; i < n; i++) dots.push(c.box('', { left: 0, top: y + 24 - ds / 2, width: ds, height: ds, borderRadius: ds, background: 'var(--orange)', opacity: 0 }));
      c.fn(0, 0, (p, tt) => {
        const on = tt >= t + 1.0;
        for (let i = 0; i < n; i++) {
          const v = many ? (((tt * 1.1 + i / n) % 1) + 1) % 1 : ((tt * 1.6) % 1);
          put(dots[i], 'opacity', on ? '1' : '0');
          put(dots[i], 'transform', 'translate(' + (x0 + v * Math.max(0, len - ds)).toFixed(1) + 'px,0)');
        }
      });
    };
    lane(332, 'On (default)', 'one launch per step', 9.9, '9.9 ms', 1.4, false);
    lane(436, 'Off', 'one launch per operation', 97.0, '97.0 ms', 3.0, true);

    // --- attention kernel
    c.show(c.box('step-t', { left: L, top: 570, fontSize: 50 }, 'Attention kernel'), 5.2, 0.4);
    c.show(c.box('lab s', { left: L, top: 642, width: 560, whiteSpace: 'normal', lineHeight: 1.3 }, 'The GPU code that computes attention. The default is FlashAttention.'), 5.2, 0.4);
    c.show(c.box('lab s', { left: bx, top: 556 }, 'Time of one request with a 128K prompt'), 5.6, 0.4);
    const ks = 370 / 17.35;
    c.show(c.box('lab b', { left: lx, top: 602 }, 'FlashAttention (default)'), 5.8, 0.4);
    hbar(c, { x: bx, y: 598, h: 48, w: 11.05 * ks, t: 5.8, d: 0.7, value: '11.05 s' });
    c.show(c.box('lab b', { left: lx, top: 678 }, 'Triton kernel'), 6.8, 0.4);
    hbar(c, { x: bx, y: 674, h: 48, w: 17.35 * ks, cls: 'g', t: 6.8, d: 0.8, value: '17.35 s' });
    caption(c, 8.6, 'Two more settings made no measurable difference. None of the four changed a correct answer (180 test items).');
  });
};
