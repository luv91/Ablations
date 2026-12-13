/* Big Model, Fixed GPUs: the film. Capture.
 *
 *   node capture.js info [FILE.json]                                     (scene list; with a file: also what each scene says)
 *   node capture.js stills OUTDIR  scene@seconds [scene@seconds ...]     (seconds inside the scene)
 *   node capture.js render OUTDIR  [scene ...]                           (all scenes when none is named)
 *   node capture.js join   OUTDIR  FILE.mp4
 *
 * render films the page: it steps the film clock at 30 frames per second, takes a JPEG of every frame
 * that changed, and pipes the frames to one ffmpeg process per scene. A scene is written to a
 * temporary name and renamed when ffmpeg ends without an error.
 */
const { chromium } = require('playwright');
const { spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const CHROME = process.env.CHROME || '/usr/bin/google-chrome';
const ENC = ['-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-g', '60', '-pix_fmt', 'yuv420p',
  '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-r', '30'];

async function open() {
  const browser = await chromium.launch({ executablePath: CHROME, args: ['--no-sandbox', '--force-color-profile=srgb', '--font-render-hinting=none', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--no-first-run'] });
  const ctx = await browser.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  page.on('pageerror', e => { console.error('PAGE ERROR', e.message); process.exitCode = 1; });
  page.on('console', m => { if (m.type() === 'error') console.error('CONSOLE', m.text()); });
  await page.goto('file://' + path.resolve(__dirname, 'film.html'));
  await page.evaluate(() => window.filmReady);
  const info = await page.evaluate(() => window.filmInfo());
  return { browser, page, info };
}

(async () => {
  const [mode, out, ...rest] = process.argv.slice(2);
  if (mode === 'join') {
    const { browser, info } = await open(); await browser.close();
    const list = path.join(out, 'list.txt');
    fs.writeFileSync(list, info.scenes.map(s => "file '" + s.id + ".mp4'").join('\n') + '\n');
    const tmp = rest[0].replace(/\.mp4$/, '.tmp.mp4');
    const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', '-metadata', 'title=Big Model, Fixed GPUs: the film', '-movflags', '+faststart', tmp], { stdio: 'inherit' });
    if (r.status !== 0) process.exit(1);
    fs.renameSync(tmp, rest[0]);
    console.log('joined', info.scenes.length, 'scenes ->', rest[0]);
    return;
  }
  const { browser, page, info } = await open();
  if (mode === 'info') {
    for (const s of info.scenes) console.log(s.id.padEnd(18), s.start.toFixed(2).padStart(8), s.dur.toFixed(1).padStart(6));
    console.log('total', info.total.toFixed(1), 's');
    if (out) { fs.writeFileSync(out, JSON.stringify(info, null, 1) + '\n'); console.log('wrote', out); }
  } else if (mode === 'stills') {
    fs.mkdirSync(out, { recursive: true });
    for (const spec of rest) {
      const [id, ts] = spec.split('@');
      const sc = info.scenes.find(s => s.id === id);
      if (!sc) { console.error('no scene', id); continue; }
      const t = sc.start + parseFloat(ts);
      await page.evaluate(t => window.seek(t), t);
      fs.writeFileSync(path.join(out, id + '_' + ts.replace('.', '_') + '.jpg'), await page.screenshot({ type: 'jpeg', quality: 92 }));
    }
  } else if (mode === 'render') {
    fs.mkdirSync(out, { recursive: true });
    const pick = rest.length ? info.scenes.filter(s => rest.includes(s.id)) : info.scenes;
    for (const sc of pick) {
      const n = Math.round(sc.dur * info.fps), t0 = Date.now();
      const tmp = path.join(out, sc.id + '.tmp.mp4'), fin = path.join(out, sc.id + '.mp4');
      const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
        '-vf', 'scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p', ...ENC, tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
      const closed = new Promise(r => ff.on('close', r));
      let buf = null, shots = 0;
      for (let i = 0; i < n; i++) {
        const changed = await page.evaluate(t => window.seek(t), sc.start + i / info.fps);
        if (changed || !buf) { buf = await page.screenshot({ type: 'jpeg', quality: 92 }); shots++; }
        if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      }
      ff.stdin.end();
      const code = await closed;
      if (code !== 0) { console.error('ffmpeg failed on', sc.id); process.exit(1); }
      fs.renameSync(tmp, fin);
      console.log(sc.id.padEnd(18), n + ' frames,', shots + ' pictures,', ((Date.now() - t0) / 1000).toFixed(1) + ' s');
    }
  }
  await browser.close();
})();
