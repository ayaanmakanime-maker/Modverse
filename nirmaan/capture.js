// Renders teaser.html frame by frame and pipes the frames into ffmpeg.
// usage: node capture.js <landscape|portrait> <out.mp4> [--page teaser3.html] [--stills t1,t2,...] [--frames from,to]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

(async () => {
  const fmt = process.argv[2] || 'landscape';
  const out = process.argv[3] || `nirmaan_${fmt}.mp4`;
  const si = process.argv.indexOf('--stills');
  const stills = si > 0 ? process.argv[si + 1].split(',').map(Number) : null;
  const [W, H] = fmt === 'portrait' ? [1080, 1920] : [1920, 1080];
  const FPS = 30;
  const opt = k => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
  const html = opt('--page') || 'teaser.html';

  // serve the folder on localhost only, so the canvas isn't tainted by file:// images
  const http = require('http'), fs = require('fs');
  const types = { '.html': 'text/html', '.png': 'image/png', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.jpg': 'image/jpeg' };
  const server = http.createServer((req, res) => {
    const f = path.join(__dirname, decodeURIComponent(req.url.split('?')[0]));
    if (!f.startsWith(__dirname) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
  }).listen(0, '127.0.0.1');
  await new Promise(r => server.once('listening', r));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.goto(`http://127.0.0.1:${server.address().port}/${html}?fmt=${fmt}`);
  await page.evaluate(() => window.ready);
  const canvas = await page.$('#c');

  if (stills) {
    for (const t of stills) {
      await page.evaluate(t => window.render(t), t);
      await canvas.screenshot({ path: `${out}_${t.toFixed(2)}.png` });
    }
    await browser.close(); server.close();
    return;
  }

  const dur = await page.evaluate(() => window.DUR);
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const [from, n] = opt('--frames') ? opt('--frames').split(',').map(Number) : [0, Math.round(dur * FPS)];
  for (let i = from; i < n; i++) {
    // draw on the page and pull the canvas as a JPEG (faster than a screenshot)
    const b64 = await page.evaluate(t => { window.render(t); return document.getElementById('c').toDataURL('image/jpeg', 0.95).split(',')[1]; }, i / FPS);
    if (!ff.stdin.write(Buffer.from(b64, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close(); server.close();
  console.log('wrote', out, n - from, 'frames');
})();
