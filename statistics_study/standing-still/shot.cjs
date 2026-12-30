/* Full-page screenshots of the local test page at two widths, with any script errors:
     node shot.cjs            (1150.png and 390.png; PLAYWRIGHT and CHROME say where those are, if not found) */
const { chromium } = require(process.env.PLAYWRIGHT || "playwright");
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ["--no-sandbox"] });
  for (const w of [1150, 390]) {
    const p = await b.newPage({ viewport: { width: w, height: 900 } });
    await p.goto("file://" + require("path").resolve("test.html")); await p.waitForTimeout(700);
    console.log(w, "errors", await p.evaluate(() => JSON.stringify(window.__errors)), "page width", await p.evaluate(() => document.documentElement.scrollWidth));
    await p.screenshot({ path: w + ".png", fullPage: true });
  }
  await b.close();
})();
