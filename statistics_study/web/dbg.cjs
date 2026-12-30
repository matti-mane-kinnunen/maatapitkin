const { chromium } = require(process.env.PLAYWRIGHT || "playwright");
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ["--no-sandbox", "--disable-background-networking", "--disable-sync", "--no-first-run", "--disable-component-update"] });
  const page = await browser.newPage({ viewport: { width: 1200, height: 900 } });
  await page.goto("file://" + require("path").resolve("test.html"));
  await page.waitForTimeout(600);
  const res = await page.evaluate(() => {
    const out = {};
    for (const p of document.querySelectorAll('path')) { const d = p.getAttribute('d') || ''; if (d.includes('NaN')) { const host = p.closest('[data-draw]'); out[host ? host.dataset.draw : '?'] = (out[host ? host.dataset.draw : '?'] || 0) + 1; } }
    return { nan: out, errors: window.__errors.filter(e => !e.includes('NaN')).slice(0, 10), empty: [...document.querySelectorAll('[data-draw]')].filter(e => !e.textContent.trim() && !e.querySelector('svg,select,option,tr,div')).map(e => e.dataset.draw), dash: [...document.querySelectorAll('[data-draw]')].filter(e => e.textContent.trim() === '—').map(e => e.dataset.draw), skel: [...document.querySelectorAll('.dash-skeleton')].map(e => e.dataset.draw) };
  });
  console.log(JSON.stringify(res));
  await browser.close();
})();
