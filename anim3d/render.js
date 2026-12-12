// node render.js dossier_video [fps] [PREVIEW=t1,t2]  -> dossier/video_muette.mp4 (ou aperçus jpg)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path'); const { spawn } = require('child_process');
(async () => {
  const dir = path.resolve(process.argv[2]); const fps = +(process.argv[3] || 30);
  const shots = JSON.parse(fs.readFileSync(path.join(dir, 'shots.json')));
  const words = JSON.parse(fs.readFileSync(path.join(dir, 'mots_horodates.json'))).words.filter(w => w.type === 'word');
  const fin = words[words.length - 1].end + 0.1;
  const ui = fs.existsSync(path.join(dir, 'ui.json')) ? JSON.parse(fs.readFileSync(path.join(dir, 'ui.json'))) : {};
  const him = ui.him || 'v1';
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>@font-face{font-family:SubFont;src:url(file:///usr/share/fonts/opentype/inter/InterDisplay-Black.otf)}html,body{margin:0;background:#000}</style></head><body>
  <script>window.HIM_STYLE=${JSON.stringify(him)};</script><script src="file://${__dirname}/node_modules/three/build/three.min.js"></script><script src="file://${__dirname}/scene.js"></script>
  <script>window.FILM=${JSON.stringify({ shots, words, fin })};</script><script src="file://${__dirname}/film.js"></script><script>window.UI=${JSON.stringify(ui)};</script><script src="file://${__dirname}/ui.js"></script>
  <script>const cv=document.createElement('canvas');cv.width=1080;cv.height=1920;const cx=cv.getContext('2d');
  const pc=document.createElement('canvas');pc.width=1080;pc.height=1920;const px=pc.getContext('2d');
  window.frame=function(t,subs){const st=window.frameState(t);const gl=document.querySelector('canvas');
  if(st.screen){window.draw(Object.assign({cam:st.cam},st.screen.photo||{}));px.drawImage(gl,0,0);const hp=window.headScreen('him');window.drawScreen(cx,st.screen,pc,hp);}
  else{window.draw(st);cx.drawImage(gl,0,0);if(st.bulles)window.drawBulles(cx,window.foulePositions(),st.bulles,t);}
  if(subs)window.drawSubs(cx,t);return cv.toDataURL('image/jpeg',0.92).split(',')[1];};
  document.fonts.load('900 70px SubFont').then(()=>{window.go=true});</script></body></html>`;
  const hp = path.join(dir, '_page.html'); fs.writeFileSync(hp, html);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + hp); await p.waitForFunction('window.go && window.ready');
  if (process.env.PREVIEW) {
    for (const ts of process.env.PREVIEW.split(',')) { const d = await p.evaluate(([t, s]) => window.frame(t, s), [+ts, !process.env.NOSUBS]); fs.writeFileSync(path.join(dir, `prev_${ts}.jpg`), Buffer.from(d, 'base64')); }
    await b.close(); return;
  }
  const n = Math.ceil(fin * fps); const out = path.join(dir, 'video_muette.mp4');
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium', out]);
  const t0 = Date.now();
  for (let i = 0; i < n; i++) {
    const d = await p.evaluate(t => window.frame(t, true), i / fps);
    if (!ff.stdin.write(Buffer.from(d, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 150 === 0) console.log(`${i}/${n} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); console.log('OK', out, n, 'images');
})();
