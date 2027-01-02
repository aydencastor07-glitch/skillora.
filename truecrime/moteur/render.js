// node render.js page.html sortie.mp4 duree [fps]   (PREVIEW=t1,t2 -> jpg)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path'); const { spawn } = require('child_process');
(async () => {
  const page = path.resolve(process.argv[2]); const out = path.resolve(process.argv[3] || 'sortie.mp4');
  const dur = +(process.argv[4] || 3); const fps = +(process.argv[5] || 30);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => { console.log('ERR', e.message); if (process.env.PREVIEW) process.exit(1); }); p.on('console', m => { if (m.type() === 'error' || process.env.LOG) console.log('CONSOLE', m.text()); });
  const port = 8000 + Math.floor(Math.random() * 900);
  const srv = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: path.dirname(page), stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 800));
  process.on('exit', () => srv.kill());
  for (let n = 0; ; n++) try { await p.goto(`http://127.0.0.1:${port}/` + path.basename(page) + (process.env.QUERY ? '?' + process.env.QUERY : '')); break; } catch (e) { if (n > 20) throw e; await new Promise(r => setTimeout(r, 500)); } await p.waitForFunction('window.pret === true', null, { timeout: 170000 });
  if (process.env.PREVIEW) {
    for (const ts of process.env.PREVIEW.split(',')) { const d = await p.evaluate(t => window.frame(t), +ts); fs.writeFileSync(out.replace(/\.mp4$/, `_${ts}.jpg`), Buffer.from(d, 'base64')); }
    await b.close(); srv.kill(); return;
  }
  const n = Math.round(dur * fps);
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', out]);
  for (let i = 0; i < n; i++) {
    const d = await p.evaluate(t => window.frame(t), (+(process.env.START || 0)) + i / fps);
    if (!ff.stdin.write(Buffer.from(d, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); srv.kill(); console.log('OK', out, n, 'images');
})();
