/* The built pages in a real browser, as they would be on the site:
     node check.cjs             # needs Playwright; PLAYWRIGHT and CHROME say where it and the browser are, if not found
   Three widths, light and dark: no script error, nothing over the edge, no empty number, every chart drawn, every
   chapter of the story shows when it is read; and the visitor count: one request on github.io, none anywhere else. */
const fs = require("fs"), path = require("path"), { chromium } = require(process.env.PLAYWRIGHT || "playwright");
const STATIC = path.join(__dirname, "../../static"), pages = Object.keys(JSON.parse(fs.readFileSync(path.join(__dirname, "pages.json"), "utf8")));
let bad = 0; const say = (ok, ...a) => { if (!ok) bad++; console.log(ok ? "ok  " : "BAD ", ...a); };
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ["--no-sandbox"] });
  // the pages at an address of their own; every request is answered here, so nothing leaves this computer
  const open = async (name, host, opts, human) => {
    const c = await b.newContext(opts), p = await c.newPage(), errors = [], asked = [];
    p.on("pageerror", (e) => errors.push(e.message)); p.on("console", (m) => m.type() === "error" && errors.push(m.text()));
    await c.route("**/*", (r) => { const u = new URL(r.request().url()); asked.push(u);
      return u.hostname === host && u.pathname.endsWith("/" + name) ? r.fulfill({ contentType: "text/html; charset=utf-8", body: fs.readFileSync(path.join(STATIC, name)) }) : r.fulfill({ status: 200, contentType: "image/gif", body: Buffer.from("R0lGODlhAQABAAAAACw=", "base64") }); });
    if (human) await p.addInitScript(() => Object.defineProperty(Navigator.prototype, "webdriver", { get: () => false }));
    await p.goto(`https://${host}/maatapitkin/${name}`); await p.waitForTimeout(700);
    return { c, p, errors, asked: asked.filter((u) => u.hostname !== host) };
  };
  for (const name of pages) {
    for (const [width, height] of [[1240, 800], [390, 780], [320, 640]]) for (const colorScheme of ["light", "dark"]) {
      const { c, p, errors, asked } = await open(name, "example.test", { viewport: { width, height }, colorScheme });
      const s = await p.evaluate(() => { document.querySelectorAll("details").forEach((d) => { d.open = true; });
        const shown = (e) => !e.closest("[hidden]");
        return { over: document.documentElement.scrollWidth - innerWidth, empty: [...document.querySelectorAll("[data-draw]")].filter((e) => shown(e) && /^—?$/.test(e.textContent) && !e.querySelector("svg")).map((e) => e.dataset.draw + ":" + (e.dataset.field || "")), text: ["undefined", "NaN", "null"].filter((w) => document.body.innerText.includes(w)) }; });
      const late = [];
      for (let i = 0, n = await p.locator(".st-step").count(); i < n; i++) {
        await p.evaluate((i) => { const s = document.querySelectorAll(".st-step")[i], c = document.querySelector(".st-stage-col").offsetHeight, r = s.getBoundingClientRect(); scrollBy(0, c >= innerHeight * 0.95 ? r.top + r.height / 2 - innerHeight / 2 : r.top - c - 5); }, i);
        await p.waitForTimeout(250); if (!(await p.evaluate((i) => document.querySelectorAll(".st-step")[i].classList.contains("is-on"), i))) late.push(i);
      }
      await p.waitForTimeout(300);
      say(!errors.length && s.over <= 0 && !s.empty.length && !s.text.length && !late.length && !asked.length, name, width, colorScheme, JSON.stringify({ errors, ...s, late, asked: asked.map(String) }));
      await c.close();
    }
    for (const [host, human, want] of [["matti-mane-kinnunen.github.io", true, 1], ["matti-mane-kinnunen.github.io", false, 0], ["example.test", true, 0]]) {
      const { c, errors, asked } = await open(name, host, {}, human), q = asked[0] && asked[0].searchParams.get("p");
      say(asked.length === want && !errors.length && (!want || (asked[0].hostname === "maatapitkin.goatcounter.com" && q === "/maatapitkin/" + name)), name, "visitor count on", host, human ? "(a person)" : "(an automated browser)", asked.length, q || "", errors.join("; "));
      await c.close();
    }
  }
  await b.close(); process.exit(bad ? 1 : 0);
})();
