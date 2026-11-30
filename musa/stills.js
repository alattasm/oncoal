const { chromium } = require('playwright');
(async () => {
  const times = process.argv.slice(3).map(Number), out = process.argv[2];
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + __dirname + '/film.html?t=0'); await p.evaluate(() => window.ready);
  for (const t of times) { const e = await p.evaluate(t => { try { render(t); return null; } catch (e) { return e.stack; } }, t); if (e) console.log('ERR at', t, e);
    await p.locator('canvas').screenshot({ path: `${out}/f_${String(t).padStart(6, '0')}.png` }); }
  if (errs.length) console.log(errs.join('\n')); await b.close();
})();
