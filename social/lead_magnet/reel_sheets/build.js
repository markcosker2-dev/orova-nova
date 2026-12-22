// One-page sheets sent by hand to people who comment a reel keyword.
// Run: node build.js [name ...]   -> <name>.png (send as a DM photo) and <name>.pdf
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const sheets = require('./sheets.js');
const logo = 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, 'logo.png')).toString('base64');
const css = `
*{box-sizing:border-box;margin:0;padding:0}
@page{size:1080px 1920px;margin:0}
body{width:1080px;height:1920px;overflow:hidden;background:#f4f2ee;color:#111;font:32px/1.36 Inter,Arial,sans-serif;display:flex;flex-direction:column}
header{background:#111;color:#f4f2ee;padding:48px 70px 40px}
header img{height:40px;filter:invert(1);display:block;margin-bottom:28px}
h1{font-size:68px;line-height:1.08;letter-spacing:-.025em;font-weight:800}
header p{margin-top:18px;color:#bdbab4;font-size:32px}
main{flex:1;padding:36px 70px 0}
h2{font-size:26px;letter-spacing:.12em;text-transform:uppercase;color:#6b6862;margin:0 0 16px}
section{margin-bottom:30px}
.row{display:flex;justify-content:space-between;align-items:baseline;gap:24px;padding:11px 0;border-bottom:2px solid #d8d5cf}
.row b{white-space:nowrap;font-weight:800}
.step{display:flex;gap:26px;margin-bottom:18px}
.tag{flex:0 0 190px;font-weight:800}
.card{background:#fff;border:2px solid #111;border-radius:18px;padding:24px 34px}
.card p+p{margin-top:16px}
.dark{background:#111;color:#f4f2ee;border-radius:18px;padding:24px 34px}
.blank{display:inline-block;min-width:140px;border-bottom:3px solid #111}
.note{font-size:27px;color:#57544f}
footer{padding:18px 70px 32px;font-size:24px;color:#6b6862;display:flex;justify-content:space-between;gap:30px}
`;
(async () => {
  const only = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [name, s] of Object.entries(sheets)) {
    if (only.length && !only.includes(name)) continue;
    await page.setContent(`<!doctype html><meta charset="utf-8"><title>${s.title}</title><style>${css}</style>
<header><img src="${logo}" alt="OROVA"><h1>${s.title}</h1><p>${s.sub}</p></header><main>${s.body}</main>
<footer><span>${s.foot}</span><span>OROVA · @orova.co</span></footer>`);
    await page.evaluate(() => document.fonts.ready);
    // fail loudly if anything runs past the page
    const spare = 1920 - await page.evaluate(() => document.querySelector('footer').getBoundingClientRect().bottom);
    await page.screenshot({ path: path.join(__dirname, name + '.png') });
    await page.pdf({ path: path.join(__dirname, name + '.pdf'), width: '1080px', height: '1920px', printBackground: true });
    console.log(name, 'spare px', Math.round(spare));
    if (spare < -0.5) process.exitCode = 1;
  }
  await browser.close();
})();
