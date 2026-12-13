/* Big Model, Fixed GPUs: the film. Scenes, part 2 (Step 5 to the end). */
'use strict';

window.buildScenesB = function () {

  /* ------------------------------------------------------------------ 10. Step 5: chunk size */
  scene('chunks', 17.1, { step: 5 }, c => {
    head(c, 'Step 5: Choose the chunk size', 'The prompt is read in chunks. Every chunk has a fixed cost, so use fewer, larger chunks.');
    const sy = 350, sh = 60;
    const la = c.box('lab', { left: L, top: 296 }, 'The prompt of 128K tokens, read in <b>64 chunks of 2K tokens</b>');
    const lb = c.box('lab', { left: L, top: 296 }, 'The same prompt, read in <b>8 chunks of 16K tokens</b>');
    c.show(la, 0.6, 0.4); c.hide(la, 6.0, 0.4); c.show(lb, 6.4, 0.4);
    c.show(c.box('lab s r', { left: 1100, top: 300, width: 500 }, 'time to the first token'), 1.2, 0.3);
    const clock = c.box('num r', { left: 1610, top: 288, width: 190 }, '');
    const A = [], B = [], pa = W / 64, pb = W / 8;
    for (let i = 0; i < 64; i++) A.push(c.box('', { left: L + i * pa, top: sy, width: pa - 4, height: sh, borderRadius: 4, background: '#b9c4d1' }));
    for (let i = 0; i < 8; i++) B.push(c.box('', { left: L + i * pb, top: sy, width: pb - 6, height: sh, borderRadius: 6, background: '#b9c4d1', opacity: 0 }));
    const pass = c.box('lab s', { left: L, top: sy + sh + 12 }, '');
    const T1 = 1.3, D1 = 10.6 / 4, T2 = 7.0, D2 = 6.8 / 4;
    c.fn(0, 0, (p, t) => {
      const oa = t < 6.0 ? 1 : clamp01(1 - (t - 6.0) / 0.4), ob = clamp01((t - 6.4) / 0.4);
      const k1 = Math.floor(clamp01((t - T1) / D1) * 64 + 1e-9), k2 = Math.floor(clamp01((t - T2) / D2) * 8 + 1e-9);
      for (let i = 0; i < 64; i++) { put(A[i], 'opacity', oa.toFixed(2)); put(A[i], 'background', i < k1 ? '#257de0' : '#b9c4d1'); }
      for (let i = 0; i < 8; i++) { put(B[i], 'opacity', ob.toFixed(2)); put(B[i], 'background', i < k2 ? '#257de0' : '#b9c4d1'); }
      if (t < 6.2) {
        put(pass, 'text', t < T1 ? '' : (k1 < 64 ? 'pass ' + (k1 + 1) + ' of 64' : '64 passes'));
        put(clock, 'text', t < T1 ? '' : (clamp01((t - T1) / D1) * 10.6).toFixed(1) + ' s');
      } else {
        put(pass, 'text', t < T2 ? '' : (k2 < 8 ? 'pass ' + (k2 + 1) + ' of 8' : '8 passes'));
        put(clock, 'text', t < 6.5 ? '' : (clamp01((t - T2) / D2) * 6.8).toFixed(1) + ' s');
      }
    });

    c.show(c.box('formula', { left: L, top: 468 }, '<i>time to first token</i> is about 6.1 s + 0.07 s × <i>number of chunks</i>'), 4.2, 0.5);
    c.show(c.box('lab', { left: L + 28, top: 570, fontSize: 36 }, '64 chunks: 6.1 s + 4.5 s = <b>10.6 s</b>'), 5.0, 0.4);
    c.show(c.box('lab', { left: L + 28, top: 622, fontSize: 36 }, '8 chunks: 6.1 s + 0.6 s = <b>6.7 s</b> <span class="mut">(measured: 6.8 s)</span>'), 9.0, 0.4);

    const bx = 560, kx = 640 / 11.05;
    c.show(c.box('lab b', { left: L, top: 704 }, 'Request with 2K chunks'), 10.0, 0.4);
    hbar(c, { x: bx, y: 704, h: 40, w: 11.05 * kx, cls: 'g', t: 10.0, d: 0.6, value: '11.05 s' });
    c.show(c.box('lab b', { left: L, top: 760 }, 'Request with 16K chunks'), 10.7, 0.4);
    hbar(c, { x: bx, y: 760, h: 40, w: 7.232 * kx, t: 10.7, d: 0.6, value: '7.23 s' });
    c.pop(c.box('chip good', { left: 1232, top: 757 }, 'No correct answer lost on 1,008 items'), 11.7);
    caption(c, 12.4, 'Step 5 answer: 7.23 s per request. Memory sets the upper end: with 32K chunks, a prompt of 256K tokens no longer fits.');
  });

  /* ------------------------------------------------------------------ 11. Steps 1 to 5 as a race */
  scene('race', 12.0, { step: 5.5 }, c => {
    head(c, 'Steps 1 to 5', 'Same model, same weights, same eight GPUs.<br>About 15 times faster.');
    c.show(c.box('lab s', { left: L, top: 290 }, 'Time of one request with a prompt of 128K tokens. All four start together; the clock runs faster than real time.'), 0.5, 0.4);
    const rows = [['Layer split', 'the default placement', 105.89, '105.9 s', null],
                  ['Pipeline', 'chunks passed down the line', 43.76, '43.8 s', '2.37× faster'],
                  ['Tensor parallelism', 'all GPUs on every token', 11.05, '11.05 s', '9.77× faster'],
                  ['Tensor parallelism, 16K chunks', '8 passes instead of 64', 7.232, '7.23 s', '14.89× faster']];
    const bx = 660, kx = 940 / 105.89, T0 = 1.5, SPD = 105.89 / 6.0;
    rows.forEach((r, i) => {
      const y = 344 + i * 118, fin = T0 + r[2] / SPD;
      c.show(c.box('lab b', { left: L, top: y + 2 }, r[0]), 0.5, 0.4);
      c.show(c.box('lab s', { left: L, top: y + 44 }, r[1]), 0.5, 0.4);
      const bar = c.box('bar' + (i === 0 ? ' g' : ''), { left: bx, top: y + 8, width: 0, height: 62 });
      const tm = c.box('num', { left: bx + 18, top: y + 10 }, r[3]);
      const tw = wOf(tm);
      c.show(tm, 0.9, 0.3);
      c.fn(0, 0, (p, t) => {
        const el = Math.max(0, Math.min(r[2], (t - T0) * SPD)), done = t >= fin;
        put(bar, 'width', (el * kx).toFixed(1) + 'px');
        put(tm, 'left', (bx + el * kx + 18).toFixed(1) + 'px');
        put(tm, 'text', done ? r[3] : el.toFixed(1) + ' s');
      });
      if (r[4]) c.pop(c.box('chip neu', { left: bx + r[2] * kx + 18 + tw + 24, top: y + 16, fontSize: 30, background: i === 3 ? 'var(--compute)' : '#e3e8ee', color: i === 3 ? '#fff' : 'var(--ink)' }, r[4]), fin + 0.15);
    });
    caption(c, 8.0, 'No step changed the weights. The last step lost no correct answer on 1,008 test items.');
  });

  /* ------------------------------------------------------------------ 12. Step 6: fewer bits give memory */
  scene('bits-memory', 11.7, { step: 6 }, c => {
    head(c, 'Step 6: Fewer bits per weight?', 'Storing the weights with fewer bits frees memory.');
    c.show(c.box('lab', { left: L, top: 292 }, 'Cache capacity: the number of prompt tokens the server can hold at once'), 0.6, 0.4);
    const rows = [['16-bit weights (BF16)', 16, 338250, null], ['8-bit weights (FP8)', 8, 1581320, '4.7×'], ['4-bit weights (Int4)', 4, 2168748, '6.4×']];
    const bx = 540, kx = 850 / 2168748;
    rows.forEach((r, i) => {
      const y = 368 + i * 112, t = 1.2 + i * 1.5;
      c.show(c.box('lab b', { left: L, top: y }, r[0]), t, 0.4);
      for (let j = 0; j < r[1]; j++) c.show(c.box('', { left: L + j * 18, top: y + 50, width: 14, height: 14, borderRadius: 3, background: 'var(--deep)' }), t + j * 0.02, 0.2);
      const b = hbar(c, { x: bx, y: y + 6, h: 60, w: r[2] * kx, cls: i === 0 ? 'g' : '', t: t + 0.2, d: 0.9, value: r[2].toLocaleString('en-US') + ' tokens' });
      const vw = wOf(b.val);
      c.count(b.val, t + 0.2, 0.9, 0, r[2], x => Math.round(x).toLocaleString('en-US') + ' tokens');
      if (r[3]) c.pop(c.box('chip neu', { left: b.end + 18 + vw + 20, top: y + 13, fontSize: 30, background: 'var(--compute)', color: '#fff' }, r[3]), t + 1.3);
    });
    c.show(c.box('lab', { left: L, top: 722 }, 'Speed against 16-bit weights'), 6.2, 0.4);
    c.pop(c.box('chip neu', { left: 640, top: 716, fontSize: 32 }, '8-bit: 8.3% slower'), 6.6);
    c.pop(c.box('chip neu', { left: 990, top: 716, fontSize: 32 }, '4-bit: 9.5% faster'), 7.2);
    c.show(c.box('lab s', { left: L, top: 786 }, 'The A100 has no FP8 arithmetic. The engine still computes with 16-bit numbers.'), 7.6, 0.4);
    caption(c, 8.4, 'Fewer bits gave memory. They gave little speed.');
  });

  /* ------------------------------------------------------------------ 13. Step 6: fewer bits change answers */
  scene('bits-answers', 16.5, { step: 6 }, c => {
    head(c, 'Step 6: Fewer bits per weight?', 'But fewer bits change answers, and the number of correct answers hides it.');
    const card = c.box('card', { left: L, top: 300, width: 790, height: 392 });
    c.show(card, 0.6, 0.4);
    const inCard = (cls, x, y, html, t, css) => { const e = c.box(cls, Object.assign({ left: x, top: y }, css || {}), html, card); c.show(e, t, 0.4); return e; };
    inCard('lab s', 30, 22, 'One test question, with a prompt of 128,579 tokens', 0.8);
    inCard('lab', 30, 64, 'Accepted answer: <b>“north”</b> or <b>“the north”</b>', 0.8);
    inCard('lab s', 30, 142, 'With 16-bit weights, the model answers', 2.0);
    inCard('mono', 30, 180, 'the north of France', 2.0, { fontSize: 40, fontWeight: 700, whiteSpace: 'nowrap' });
    c.pop(inCard('', 566, 184, ICON.ok(44), 3.0), 3.0); inCard('lab b', 622, 186, 'correct', 3.0);
    inCard('lab s', 30, 268, 'With 4-bit weights, it answers', 3.8);
    inCard('mono', 30, 306, 'Normandy', 3.8, { fontSize: 40, fontWeight: 700, whiteSpace: 'nowrap' });
    c.pop(inCard('', 566, 310, ICON.no(44), 4.8), 4.8); inCard('lab b', 622, 312, 'wrong', 4.8);

    // 360 test items as dots
    const gx = 960, gy = 308, pitch = 26, ds = 16;
    let seed = 7;
    const rnd = () => { seed = (Math.imul(seed, 1103515245) + 12345) >>> 0; return seed / 4294967296; };
    const idx = Array.from({ length: 360 }, (_, i) => i);
    for (let i = 359; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); const tmp = idx[i]; idx[i] = idx[j]; idx[j] = tmp; }
    const wrong = new Set(idx.slice(0, 20)), w2r = new Set(idx.slice(0, 3)), r2w = new Set(idx.slice(20, 23));
    const TF = 6.6, dots = [];
    for (let i = 0; i < 360; i++) {
      const d = c.box('', { left: gx + (i % 30) * pitch, top: gy + Math.floor(i / 30) * pitch, width: ds, height: ds, borderRadius: ds, boxSizing: 'border-box' });
      dots.push(d); c.show(d, 0.6 + (i % 30) * 0.012, 0.3);
    }
    c.fn(0, 0, (p, t) => {
      const after = t >= TF, pulse = after ? 1 + 0.9 * Math.max(0, 1 - (t - TF) / 0.5) : 1;
      for (let i = 0; i < 360; i++) {
        const isWrong = wrong.has(i);
        let bg = isWrong ? 'transparent' : '#257de0', bd = isWrong ? '3px solid #8795a5' : '0px solid transparent', sc = 1;
        if (after && r2w.has(i)) { bg = '#d93a3b'; sc = 1.35 * pulse; }
        if (after && w2r.has(i)) { bg = '#0a9c2f'; bd = '0px solid transparent'; sc = 1.35 * pulse; }
        put(dots[i], 'background', bg); put(dots[i], 'border', bd); put(dots[i], 'transform', 'scale(' + sc.toFixed(3) + ')');
      }
    });
    c.show(c.box('lab', { left: gx, top: 632 }, '16-bit weights: <b>340 of 360</b> answers correct'), 5.4, 0.4);
    c.show(c.box('lab', { left: gx, top: 674 }, '4-bit weights: <b>340 of 360</b> answers correct'), TF + 0.3, 0.4);
    const leg = (y, col, txt, t) => {
      c.show(c.box('', { left: gx, top: y + 9, width: 20, height: 20, borderRadius: 10, background: col }), t, 0.3);
      c.show(c.box('lab s', { left: gx + 34, top: y }, txt), t, 0.3);
    };
    leg(724, '#d93a3b', '3 correct answers became wrong', 8.4);
    leg(762, '#0a9c2f', '3 wrong answers became correct', 9.0);
    c.show(c.box('lab', { left: L, top: 714, width: 790, whiteSpace: 'normal', lineHeight: 1.28, fontSize: 30 }, 'Question answering with 4-bit weights: <b>0.953</b> of the 16-bit score. We accept 0.99 or more.'), 10.4, 0.4);
    c.pop(c.box('chip bad', { left: L, top: 800, fontSize: 30 }, 'Fails the accuracy check'), 11.4);
    caption(c, 12.4, '4-bit weights were 9.5% faster, and we still did not keep them. Accuracy decides.');
  });

  /* ------------------------------------------------------------------ 14. Step 7: longer prompts */
  scene('context', 12.3, { step: 7 }, c => {
    head(c, 'Step 7: Longer prompts', 'Twice the prompt takes more than twice the time.');
    const base = 740, k = 400 / 19.83, bw = 140, xs = [150, 370, 590, 810];
    const pts = [['32K tokens', 1.32, 14.3], ['64K tokens', 2.90, 25.1], ['128K tokens', 6.98, 40.1], ['256K tokens', 19.83, 57.2]];
    c.show(c.box('', { left: L, top: base, width: 860, height: 4, background: 'var(--ink)' }), 0.5, 0.4);
    pts.forEach((pt, i) => {
      const h = pt[1] * k, t = 1.0 + i * 0.9, ha = h * pt[2] / 100;
      const clip = c.box('', { left: xs[i], bottom: 1080 - base, width: bw, height: 0, overflow: 'hidden', borderRadius: '8px 8px 0 0' });
      c.box('', { left: 0, bottom: 0, width: bw, height: h - ha, background: 'var(--compute)' }, null, clip);
      c.box('', { left: 0, bottom: h - ha + (h > 40 ? 2 : 1), width: bw, height: ha, background: 'var(--orange)' }, null, clip);
      c.set(clip, { h: 0 }); c.to(clip, { h: h }, t, 0.8, E.out);
      const nb = c.box('num c', { left: xs[i] - 60, top: base - h - 64, width: bw + 120 }, '');
      c.show(nb, t, 0.2); c.count(nb, t, 0.8, 0, pt[1], x => x.toFixed(2) + ' s');
      c.show(c.box('lab b c', { left: xs[i] - 40, top: base + 12, width: bw + 80, fontSize: 29 }, pt[0]), 0.6, 0.4);
      if (i > 0) {
        const f = (pt[1] / pts[i - 1][1]).toFixed(2), gxm = xs[i] - 40;
        c.pop(c.box('chip neu c', { left: gxm - 85, top: base + 62, width: 170, padding: '4px 0', fontSize: 27, background: '#fff', border: '2px solid var(--line)' }, 'time ×' + f), t + 0.9);
      }
    });
    c.show(c.box('lab s', { left: 990, top: base + 66 }, 'for twice the prompt'), 2.8, 0.4);

    const px = 1010;
    c.show(c.box('formula', { left: px, top: 300 }, '<i>time</i> = 1.06 s × <i>x</i> + 0.177 s × <i>x</i>²'), 5.0, 0.5);
    c.show(c.box('lab s', { left: px, top: 396 }, 'x is the prompt length divided by 32K tokens.'), 5.0, 0.5);
    const leg = (y, col, html, t) => {
      c.show(c.box('', { left: px, top: y + 7, width: 28, height: 28, borderRadius: 6, background: col }), t, 0.3);
      c.show(c.box('lab', { left: px + 44, top: y, width: 740, whiteSpace: 'normal', lineHeight: 1.26, fontSize: 30 }, html), t, 0.3);
    };
    leg(458, 'var(--compute)', '<b>1.06 s × x</b>: the work per token', 5.8);
    leg(508, 'var(--orange)', '<b>0.177 s × x²</b>: attention. Every token looks at all earlier tokens.', 6.4);
    c.show(c.box('lab', { left: px, top: 626 }, 'A prompt of 256K tokens: x = 8'), 7.6, 0.4);
    c.show(c.box('num', { left: px, top: 668 }, '8.5 s + 11.3 s = 19.8 s'), 8.0, 0.4);
    c.show(c.box('lab s', { left: px, top: 734 }, 'Measured: 19.83 s'), 8.4, 0.4);
    caption(c, 9.2, 'At 256K tokens, attention takes 57% of the time.');
  });

  /* ------------------------------------------------------------------ 15. Step 7: a fixed attention budget */
  scene('budget', 14.1, { step: 7 }, c => {
    head(c, 'Step 7: Longer prompts', 'A fixed attention budget becomes too small as the prompt grows.');
    c.show(c.box('lab s', { left: L, top: 292 }, 'Sparse attention reads only a selected part of the prompt at each step. The budget is the number of tokens it may read.'), 0.5, 0.4);
    const ax = 1476, bxc = 1694;
    c.show(c.box('lab s c', { left: 1385, top: 338, width: 400, fontSize: 24, whiteSpace: 'normal', lineHeight: 1.2 }, 'Score change in points, against full attention'), 3.4, 0.4);
    c.show(c.box('lab b c', { left: ax - 110, top: 404, width: 220, fontSize: 27, whiteSpace: 'normal', lineHeight: 1.15 }, 'Budget fixed at 1,024 tokens'), 3.4, 0.4);
    c.show(c.box('lab b c', { left: bxc - 100, top: 404, width: 200, fontSize: 27, whiteSpace: 'normal', lineHeight: 1.15 }, 'Budget = prompt ÷ 32'), 7.0, 0.4);
    const rows = [['32K prompt', 32, '3.1%', '−1.25', 'neu', '1,024', '−1.25', 'neu'],
                  ['128K prompt', 128, '0.78%', '−7.5', 'bad', '4,096', '0', 'good'],
                  ['256K prompt', 256, '0.39%', '−22.5', 'bad', '8,192', '0', 'good']];
    const sx = 340, kx = 4;
    rows.forEach((r, i) => {
      const y = 488 + i * 116, t = 0.9 + i * 0.5, w = r[1] * kx;
      c.show(c.box('lab b', { left: L, top: y + 4 }, r[0]), t, 0.4);
      const st = c.box('', { left: sx, top: y, width: 0, height: 48, borderRadius: 6, background: '#b9c4d1' });
      c.set(st, { w: 0 }); c.to(st, { w: w }, t, 0.7, E.out);
      const sl = c.box('', { left: sx, top: y - 6, width: 4, height: 60, borderRadius: 2, background: 'var(--orange)' });
      c.set(sl, { opacity: 0, w: 4 }); c.to(sl, { opacity: 1 }, 2.6, 0.3); c.to(sl, { w: w / 32 }, 7.0, 0.7, E.inout);
      const n1 = c.box('lab s', { left: sx, top: y + 58 }, 'The budget of 1,024 tokens covers <b>' + r[2] + '</b> of the prompt');
      const n2 = c.box('lab s', { left: sx, top: y + 58 }, 'A budget of ' + r[5] + ' tokens covers <b>3.1%</b> of the prompt');
      c.show(n1, 2.6, 0.3); c.hide(n1, 7.0, 0.3); c.show(n2, 7.4, 0.3);
      c.pop(c.box('chip ' + r[4] + ' c', { left: ax - 70, top: y + 1, width: 140, fontSize: 32, padding: '4px 0' }, r[3]), 3.8 + i * 0.8);
      c.pop(c.box('chip ' + r[7] + ' c', { left: bxc - 70, top: y + 1, width: 140, fontSize: 32, padding: '4px 0' }, r[6]), 7.6 + i * 0.6);
    });
    caption(c, 9.8, 'Step 7 answer: set the budget as a share of the prompt, not as a fixed number of tokens.');
  });

  /* ------------------------------------------------------------------ 16. Step 8: more requests per hour */
  scene('scale', 14.1, { step: 8 }, c => {
    head(c, 'Step 8: More requests per hour', 'To serve more requests, add a second server. Do not run long prompts together.');
    c.show(c.box('', { left: 958, top: 300, width: 4, height: 540, background: 'var(--line)' }), 0.5, 0.4);
    const mini = (x, y, t) => {
      const fr = c.box('', { left: x, top: y, width: 302, height: 56, border: '3px solid var(--line)', borderRadius: 12, background: 'rgba(255,255,255,.6)' });
      c.show(fr, t, 0.3);
      for (let i = 0; i < 8; i++) { const g = gpu(c, x + 13 + i * 35, y + 14, 28, null, false); c.show(g.el, t, 0.3); c.show(g.on, t + 0.3 + i * 0.03, 0.2); }
    };
    const panel = (x, title, note, t) => {
      c.show(c.box('lab b', { left: x, top: 296 }, title), t, 0.4);
      c.show(c.box('lab s', { left: x, top: 338, fontSize: 25 }, note), t, 0.4);
    };
    const metric = (x, y, name, rows, t, kx, lw) => {
      c.show(c.box('lab s', { left: x, top: y }, name), t, 0.4);
      rows.forEach((r, i) => {
        const yy = y + 42 + i * 52, tt = t + 0.2 + i * 0.5;
        c.show(c.box('lab', { left: x, top: yy, fontSize: 29 }, r[0]), tt, 0.3);
        const b = hbar(c, { x: x + lw, y: yy, h: 40, w: r[1] * kx, cls: r[3] || '', t: tt, d: 0.6, value: r[2] });
        if (r[4]) c.pop(c.box('chip neu', { left: b.end + 18 + wOf(b.val) + 16, top: yy - 2, fontSize: 28, background: r[6] || '#e3e8ee', color: r[6] ? '#fff' : 'var(--ink)' }, r[4]), tt + 0.8);
      });
    };
    // left: four requests at a time
    panel(L, 'Four long prompts at a time, one server', 'measured with 2K chunks', 0.6);
    for (let i = 0; i < 4; i++) c.show(c.box('', { left: L + i * 52, top: 388 }, ICON.doc(40, 52)), 0.8 + i * 0.1, 0.3);
    c.show(c.box('', { left: L + 222, top: 400 }, ICON.arrow(54)), 1.0, 0.3);
    mini(L + 296, 386, 1.0);
    metric(L, 470, 'Requests per hour', [['one at a time', 329, '329', 'g'], ['four at a time', 321, '321', '']], 1.6, 270 / 329, 230);
    metric(L, 640, 'Time until the answer', [['one at a time', 11.05, '11.05 s', 'g'], ['four at a time', 44.57, '44.6 s', '', '4× longer', 118]], 3.2, 270 / 44.57, 230);
    // right: a second server
    const rx = 1000;
    panel(rx, 'A second server with its own copy of the model', 'measured with 16K chunks', 5.4);
    mini(rx, 386, 5.6); mini(rx + 330, 386, 5.9);
    metric(rx, 470, 'Requests per hour', [['one server', 507.4, '507', 'g'], ['two servers', 955.6, '956', '', '1.88×', 84, 'var(--compute)']], 6.4, 300 / 955.6, 210);
    metric(rx, 640, 'Time until the answer', [['one server', 7.232, '7.23 s', 'g'], ['two servers', 7.221, '7.22 s', '']], 8.0, 300 / 7.232, 210);
    caption(c, 9.6, 'Running requests together helps only when one request leaves GPUs idle. Here one long prompt already uses all eight.');
  });

  /* ------------------------------------------------------------------ 17. what happens with 1, 2, 4, 8, 16 GPUs */
  scene('by-gpu-count', 15.6, { step: 9 }, c => {
    head(c, 'What to do with your GPUs', 'The same 122B model on 1, 2, 4, 8 and 16 GPUs.');
    const rows = [
      [1, '1 GPU', 'bad', 'Does not fit', 'Even 4-bit weights need 58 to 65 GiB.', 'One GPU can use 39.5 GiB.', false],
      [2, '2 GPUs', 'neu', 'Not tested', 'Only 4-bit weights could fit.', 'On eight GPUs, 4-bit weights failed our accuracy check.', false],
      [4, '4 GPUs', 'bad', 'Fails accuracy', '8-bit weights fit. 19.87 s per request.', 'Question answering: 0.984 of the 16-bit score. The limit is 0.99.', false],
      [8, '8 GPUs', 'good', 'Fits, fast, accurate', '7.23 s at 128K, 19.83 s at 256K.', '16-bit weights. No correct answer lost on 1,008 test items.', true],
      [16, '16 GPUs', 'good', '1.88× requests per hour', 'Two servers, each with its own copy.', 'The time per request stays the same.', true]];
    const cs = 24, pt = 30;
    rows.forEach((r, i) => {
      const y = 288 + i * 124, t = 0.8 + i * 2.3, n = r[0];
      if (i > 0) c.show(c.box('', { left: L, top: y - 10, width: W, height: 2, background: 'var(--line)' }), t, 0.3);
      c.show(c.box('num', { left: L, top: y + 14, fontSize: 44 }, r[1]), t, 0.4);
      for (let j = 0; j < n; j++) {
        const g = gpu(c, 330 + j * pt + (j >= 8 ? 22 : 0), y + 28, cs, null, false);
        c.show(g.el, t + j * 0.025, 0.25);
        if (r[6]) c.show(g.on, t + 0.5 + j * 0.03, 0.2);
      }
      const line = c.box('', { left: 870, top: y + 4, display: 'flex', alignItems: 'center', gap: 16, whiteSpace: 'nowrap' },
        '<span class="chip ' + r[2] + '" style="font-size:29px">' + r[3] + '</span><span style="font-size:30px;font-weight:600">' + r[4] + '</span>');
      c.show(line, t + 0.4, 0.4);
      c.show(c.box('lab s', { left: 870, top: y + 58 }, r[5]), t + 0.8, 0.4);
    });
  });

  /* ------------------------------------------------------------------ 18. end card */
  scene('end', 6.6, { step: 9, fout: 0, say: 'Make it fit. Make it fast without changing the weights. Check accuracy after every change.' }, c => {
    const lines = ['1. Make it fit.', '2. Make it fast without changing the weights.', '3. Check accuracy after every change.'];
    lines.forEach((s, i) => c.rise(c.box('', { left: L, top: 170 + i * 124, fontFamily: 'var(--serif)', fontSize: 78, fontWeight: 620, letterSpacing: '-0.012em', whiteSpace: 'nowrap' }, s), 0.4 + i * 0.7, 0.5));
    c.show(c.box('', { left: L, top: 590, width: 220, height: 6, background: 'var(--compute)' }), 2.6, 0.4);
    c.show(c.box('lab b', { left: L, top: 632, fontSize: 46 }, 'Big Model, Fixed GPUs'), 2.8, 0.5);
    c.show(c.box('lab', { left: L, top: 704, fontSize: 36, color: 'var(--ink2)' }, 'The paper has all eight steps, 50 figures and a decision table.'), 3.2, 0.5);
    for (let i = 0; i < 8; i++) { const g = gpu(c, L + i * 96, 800, 72, null, true); c.show(g.el, 3.4 + i * 0.04, 0.3); c.show(g.on, 3.9 + i * 0.08, 0.2); }
  });
};

window.buildScenes = function () { window.buildScenesA(); window.buildScenesB(); };
