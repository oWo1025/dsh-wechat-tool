const { chromium } = require('playwright-core');
(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true, args: ['--no-sandbox'] });
  const page = await browser.newPage({ viewport: { width: 400, height: 200 } });
  await page.setContent('<h1 style="font:700 24px sans-serif;color:#c00">screenshot self-test</h1>');
  await page.screenshot({ path: 'E:/dsh/_probe/pw-probe.png' });
  await browser.close();
  console.log('OK');
})().catch((e) => { console.log('FAIL:', e.message.slice(0, 200)); process.exit(1); });
