/* The pictures of the link previews (Facebook, WhatsApp ...), 1200 x 630, from the built pages themselves:
     node preview.cjs           # writes static/preview-night-trains.png and static/preview-standing-still.png
   Needs Playwright; PLAYWRIGHT and CHROME say where it and the browser are, if not found. */
const path = require("path"), { chromium } = require(process.env.PLAYWRIGHT || "playwright");
const STATIC = path.join(__dirname, "../../static");
const PICTURES = [
  { page: "night-trains.html", out: "preview-night-trains.png", chart: ".st-stage", w: 640, h: 540, step: 1,
    css: "#pic{display:grid;grid-template-columns:430px 640px;gap:40px;align-items:center;padding:0 45px} #pic h1{font-size:56px;line-height:1.06}",
    text: () => `<h1>${document.querySelector("h1").textContent}</h1><p>Night trains make <b>${document.querySelector('[data-field="helped_pct"]').textContent} %</b> of the journeys between Europe's capitals at least half an hour shorter.</p>` },
  { page: "standing-still.html", out: "preview-standing-still.png", chart: ".is-hundred", w: 1100, h: 275,
    css: "#pic{display:flex;flex-direction:column;justify-content:center;gap:28px;padding:0 50px} #pic h1{font-size:50px;line-height:1.1} #pic h1 span{font-size:120px;line-height:.9} .k i{display:inline-block;width:18px;height:18px;border-radius:4px;margin:0 8px 0 28px;vertical-align:-2px} .k i:first-child{margin-left:0}",
    text: () => `<h1>${document.querySelector(".va-lead").innerHTML}</h1><p class="k"><i style="background:var(--c0)"></i>waiting at changes<i style="background:var(--c1)"></i>hotel nights<i style="background:var(--cds-chart-muted);opacity:.55"></i>moving</p>` },
];
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ["--no-sandbox"] });
  for (const p of PICTURES) {
    const page = await b.newPage({ viewport: { width: 1201, height: 630 }, colorScheme: "light", reducedMotion: "reduce" });
    await page.goto("file://" + path.join(STATIC, p.page));
    await page.addStyleTag({ content: `${p.chart}{width:${p.w}px !important;height:${p.h}px !important}` });
    if (p.step != null) await page.evaluate((i) => { const s = document.querySelectorAll(".st-step")[i]; s.scrollIntoView({ block: "center" }); }, p.step);
    await page.waitForTimeout(400); await page.setViewportSize({ width: 1200, height: 630 }); await page.waitForTimeout(1200);
    const text = await page.evaluate(p.text);
    await page.evaluate(([sel, text, cls]) => {
      const svg = document.querySelector(sel + " svg").cloneNode(true), box = document.createElement("div"), pic = document.createElement("div"), words = document.createElement("div");
      pic.id = "pic"; words.className = "words"; words.innerHTML = text; box.className = cls; box.append(svg); pic.append(words, box); document.body.replaceChildren(pic);
      const name = document.createElement("div"); name.id = "name"; name.textContent = "Maata pitkin"; pic.after(name);
    }, [p.chart, text, p.page.startsWith("night") ? "st-stage" : "va-chart is-hundred"]);
    await page.addStyleTag({ content: `body{width:1200px;height:630px;overflow:hidden} #pic{box-sizing:border-box;width:1200px;height:610px} #pic h1{font-family:Charter,"Bitstream Charter",Georgia,serif;font-weight:400;margin:0 0 18px;color:var(--color-fg)} #pic h1 *{display:inline;margin:0} #pic p{font:24px/1.45 system-ui,sans-serif;color:var(--color-fg-muted);margin:0} #pic b{color:var(--color-fg)} #pic svg{overflow:visible} #pic svg text{font-size:15px} #name{position:absolute;right:45px;bottom:18px;font:600 19px system-ui,sans-serif;color:var(--color-fg-muted)} ${p.css}` });
    await page.waitForTimeout(200);
    await page.screenshot({ path: path.join(STATIC, p.out) }); console.log("static/" + p.out);
    await page.close();
  }
  await b.close();
})();
