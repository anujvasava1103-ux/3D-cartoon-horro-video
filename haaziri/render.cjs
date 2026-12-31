// Usage: node render.cjs OUT_DIR WIDTH "all"|"t1,t2,..." [workers] [en|hi|ep1]
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [dir, w, what, n = 1, lang = 'en'] = process.argv.slice(2), FPS = 24, DUR = lang.startsWith('ep') ? 60 : 28; fs.mkdirSync(dir, { recursive: true });
const times = what === 'all' ? Array.from({ length: FPS * DUR }, (_, i) => i / FPS) : what.split(',').map(Number); let next = 0;
(async () => {
  await Promise.all(Array.from({ length: +n }, async () => {
    const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] }), p = await b.newPage();
    p.on('console', m => m.type() === 'error' && console.log(m.text())); p.on('pageerror', e => { console.log('PAGE ERROR', e.stack); process.exit(1); });
    await p.goto('file://' + path.resolve(__dirname, 'index.html') + '?w=' + w + '&lang=' + lang); await p.waitForFunction('window.ready', null, { timeout: 60000 });
    while (next < times.length) { const i = next++, f = path.join(dir, String(i).padStart(4, '0') + '.jpg'); if (what === 'all' && fs.existsSync(f)) continue; const d = await p.evaluate(t => window.frame(t), times[i] + 1e-4); fs.writeFileSync(f + '.tmp', Buffer.from(d.split(',')[1], 'base64')); fs.renameSync(f + '.tmp', f); if (i % 48 === 0) console.log('frame', i); }
    await b.close();
  }));
})();
