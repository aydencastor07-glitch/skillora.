// node still.js states.json out_prefix  -> une image PNG par état
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const states = JSON.parse(fs.readFileSync(process.argv[2])); const out = process.argv[3];
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('console', m => console.log('page:', m.text())); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + path.resolve(__dirname, 'page.html') + '?him=' + (process.env.HIM || 'v1')); await p.waitForFunction('window.ready');
  for (let i = 0; i < states.length; i++) {
    await p.evaluate(s => window.draw(s), states[i]);
    const d = await p.evaluate(() => document.querySelector('canvas').toDataURL('image/jpeg', 0.9));
    fs.writeFileSync(`${out}_${i}.jpg`, Buffer.from(d.split(',')[1], 'base64'));
  }
  await b.close();
})();
