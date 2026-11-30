const { chromium } = require('playwright'); const { spawn } = require('child_process');
const FPS = 24, N = +(process.argv[2] || 4);
async function worker(i, total) {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await p.goto('file://' + __dirname + '/film.html?t=0'); await p.evaluate(() => window.ready);
  const f0 = Math.floor(total * i / N), f1 = Math.floor(total * (i + 1) / N);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', `build/seg${i}.mp4`]);
  for (let f = f0; f < f1; f++) {
    const d = await p.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', 0.93); }, f / FPS);
    const buf = Buffer.from(d.split(',')[1], 'base64'); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i === 0 && f % 240 === 0) console.log('w0', f, '/', f1);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
}
(async () => {
  const b = await chromium.launch(); const p = await b.newPage(); await p.goto('file://' + __dirname + '/film.html?t=0'); const total = Math.ceil(await p.evaluate(() => window.TOTAL) * FPS); await b.close();
  require('fs').mkdirSync(__dirname + '/build', { recursive: true });
  await Promise.all([...Array(N).keys()].map(i => worker(i, total)));
  require('fs').writeFileSync(__dirname + '/build/list.txt', [...Array(N).keys()].map(i => `file 'seg${i}.mp4'`).join('\n'));
  console.log('done', total);
})();
