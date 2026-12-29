// Draws the plain "TINY IDEA" line(s) that prep_v3.py then roughens.
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  for (const [tag, s, W, H] of [['l', 'TINY IDEA', 1880, 318], ['p1', 'TINY', 1010, 345], ['p2', 'IDEA', 1010, 345]]) {
    const d = await p.evaluate(async ([s, W, H]) => {
      await document.fonts.load('600 100px "Inter Display"');
      const c = document.createElement('canvas'); c.width = W; c.height = H + 40; const x = c.getContext('2d');
      x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height); x.fillStyle = '#fff'; x.font = '600 400px "Inter Display"'; x.letterSpacing = '-22px';
      const m = x.measureText(s), w = m.actualBoundingBoxRight + m.actualBoundingBoxLeft, h = m.actualBoundingBoxAscent;
      x.translate(14, H + 20); x.scale((W - 28) / w, H / h); x.fillText(s, m.actualBoundingBoxLeft, 0); return c.toDataURL().split(',')[1];
    }, [s, W, H]);
    fs.writeFileSync(`assets/v3/title_${tag}.png`, Buffer.from(d, 'base64'));
  }
  await b.close();
})();
