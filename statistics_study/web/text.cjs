/* The local test page's content as HTML, to compare with what the published dashboard reports having shown:
     node text.cjs out.html [width] [origin]                                                              */
const { chromium } = require(process.env.PLAYWRIGHT || "playwright");
(async () => {
  const [out, width, origin] = [process.argv[2], parseInt(process.argv[3] || "806", 10), process.argv[4] || "Helsinki"];
  const browser = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ["--no-sandbox", "--disable-background-networking", "--disable-sync", "--no-first-run", "--disable-component-update"] });
  const page = await browser.newPage({ viewport: { width, height: 900 } });
  await page.goto("file://" + require("path").resolve("test.html") + "?origin=" + encodeURIComponent(origin));
  await page.waitForTimeout(800);
  const html = await page.evaluate(() => { const r = document.getElementById("dash-root").cloneNode(true); for (const e of r.querySelectorAll("[hidden],script,style")) e.remove(); return r.outerHTML; });
  require("fs").writeFileSync(out, html);
  console.log("written", html.length, "errors", JSON.stringify(await page.evaluate(() => window.__errors)));
  await browser.close();
})();
