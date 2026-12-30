/* Screenshots of the local test page with Chrome: node shot.cjs test.html out.png [width] [origin] */
const { chromium } = require(process.env.PLAYWRIGHT || "playwright");
(async () => {
  const [file, out, width, origin] = [process.argv[2], process.argv[3], parseInt(process.argv[4] || "1200", 10), process.argv[5] || "Helsinki"];
  const browser = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ["--no-sandbox", "--disable-background-networking", "--disable-sync", "--no-first-run", "--disable-component-update"] });
  const page = await browser.newPage({ viewport: { width, height: 900 } });
  const msgs = [];
  page.on("console", (m) => { if (m.type() === "error") msgs.push(m.text()); });
  page.on("pageerror", (e) => msgs.push("pageerror: " + e.message));
  await page.goto("file://" + require("path").resolve(file) + "?origin=" + encodeURIComponent(origin));
  await page.waitForTimeout(800);
  const errs = await page.evaluate(() => window.__errors);
  console.log("errors:", JSON.stringify(errs.concat(msgs)).slice(0, 2500));
  const dims = await page.evaluate(() => ({ h: document.documentElement.scrollHeight, w: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
  console.log("page", JSON.stringify(dims));
  await page.screenshot({ path: out, fullPage: true });
  await browser.close();
})();
