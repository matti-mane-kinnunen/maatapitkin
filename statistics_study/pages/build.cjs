/* The study's pages for the site: each one self-contained HTML file in ../../static/, which every build of the
   maps copies to the site as it is (src/make_map.py).
     (cd ../web && npm ci)      # d3
     node build.cjs             # writes static/night-trains.html and static/standing-still.html
   A page is its source folder (index.html, style.css, app.js: the files of the Claude artifact) and the columns of
   ../out/stats-as-uploaded/ whose names occur in them. It loads nothing from another server; the one request it makes
   is the visitor count, by the rules of src/page_common.js. pages.json says what is in which page. */
const fs = require("fs"), path = require("path");
const at = (...p) => path.join(__dirname, ...p), ROOT = at("../.."), D3 = at("../web/node_modules/d3/dist/d3.min.js");
const places = fs.readFileSync(path.join(ROOT, "data/places.yaml"), "utf8");
const setting = (k) => (places.match(new RegExp("^  " + k + ': "([^"]+)"', "m")) || [])[1] || "";
const SITE = setting("site_url").replace(/\/*$/, "/"), COUNT = setting("goatcounter");
// the two functions that count a visit, taken from the maps' own file so that the rules stay the same
const common = fs.readFileSync(path.join(ROOT, "src/page_common.js"), "utf8");
const counting = ["canCount", "gcSend"].map((f) => { const m = common.match(new RegExp("^function " + f + "\\([\\s\\S]*?^}", "m")); if (!m) throw new Error("src/page_common.js has no " + f); return m[0]; }).join("\n");

function build(name, cfg) {
const read = (f) => fs.readFileSync(at(cfg.source, f), "utf8");
const app = read("app.js"), page = read("index.html"), words = new Set((app + page).match(/\w+/g));
const data = {};
for (const id of cfg.tables) {
  const rows = JSON.parse(fs.readFileSync(at("../out/stats-as-uploaded", id + ".json"), "utf8")).rows;
  const cols = [...new Set(rows.flatMap(Object.keys))].filter((c) => words.has(c) || /^[ab]_(lat|lon)$/.test(c));
  data[id] = {c: cols, r: rows.map((r) => cols.map((c) => (r[c] === undefined ? null : r[c])))};
}
const esc = (s) => s.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");
const html = page.replace(/<meta[^>]*>\s*/g, "").replace(/<link[^>]*>\s*/g, "").replace(/<script src="app.js"><\/script>\s*/, "").replace(/ dash-skeleton/g, "");
const light = `--color-fg:#191919;--color-fg-muted:#5f5f5c;--color-bg:#f6f5f2;--color-panel:#ffffff;--color-border-line:#dedcd5;--cds-text-secondary:#5f5f5c;--cds-chart-muted:#c4c4c1;--cds-chart-grid:#e6e4de;--cds-chart-axis:#cfcdc7;--cds-chart-reference:#666;--cds-surface-popover:#fff;--cds-border:#d8d6d0;--c0:#257de0;--c1:#f47230;--c2:#00b894`;
const dark = `--color-fg:#efefef;--color-fg-muted:#a8a8a8;--color-bg:#141414;--color-panel:#212121;--color-border-line:#3a3a3a;--cds-text-secondary:#a8a8a8;--cds-chart-muted:#5a5a5a;--cds-chart-grid:#2e2e2e;--cds-chart-axis:#4a4a4a;--cds-chart-reference:#9c9c9c;--cds-surface-popover:#262626;--cds-border:#444;--c0:#338ced;--c1:#e76624;--c2:#00a888`;
const runtime = `
const dash = (() => {
  const T = JSON.parse(document.getElementById('tables').textContent), rows = {}, calcs = {}, done = {}, draws = {}, on = [];
  let params = {origin: 'Helsinki'};
  for (const [id, t] of Object.entries(T)) rows[id] = t.r.map((r) => Object.fromEntries(t.c.map((c, i) => [c, r[i]])));
  const get = (id) => rows[id] || done[id] || (done[id] = calcs[id].fn(...calcs[id].inputs.map((i) => get(i).map((r) => ({...r})))));
  const run = (name) => { const fn = draws[name]; if (fn) for (const el of document.querySelectorAll('[data-draw="' + name + '"]')) { if (el.closest('[hidden]')) continue; if (typeof fn === 'function') fn(el); else { if (!el.__made) { el.replaceChildren(); el.__made = fn.mount(el); } fn.update(el, el.__made); } } };
  const all = () => { on.forEach((f) => f()); Object.keys(draws).forEach(run); };
  return {colors: ['var(--c0)', 'var(--c1)', 'var(--c2)'], all, data: (id) => ({status: 'ok', data: get(id)}), calc: (id, o) => { calcs[id] = o; },
    draw: (name, fn) => { if (fn) draws[name] = fn; else run(name); }, onData: (f) => on.push(f), params: () => ({...params}), setParams: (o) => { params = {...params, ...o}; all(); }};
})();`;
const doc = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src ${COUNT ? new URL(COUNT).origin : "'none'"}; base-uri 'none'; form-action 'none'">
<title>${esc(cfg.title)} – Maata pitkin</title>
<meta name="description" content="${esc(cfg.description)}">
<meta property="og:title" content="${esc(cfg.title)}">
<meta property="og:description" content="${esc(cfg.description)}">
<meta property="og:type" content="article">
<meta property="og:url" content="${SITE}${name}">
<link rel="canonical" href="${SITE}${name}">
<meta property="og:image" content="${SITE}${cfg.picture}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="${esc(cfg.alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="color-scheme" content="light dark">
<style>
:root { color-scheme: light dark; ${light};
--font-anthropic-sans: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; --font-anthropic-serif: Charter, "Bitstream Charter", "Iowan Old Style", Georgia, serif;
--cds-font-size-caption: 13px; --cds-font-size-body: 16px; --cds-font-size-heading: 18px; --cds-font-size-title: 28px; --cds-font-weight-medium: 600;
--cds-gap-xs: 4px; --cds-gap-sm: 8px; --cds-gap-md: 16px; --cds-gap-lg: 24px; --cds-gap-xl: 36px; --cds-pad-xl: 24px; --cds-radius: 8px;
--cds-dur-slow: .4s; --cds-ease-out: ease-out; --cds-shadow-popover: 0 4px 16px rgba(0,0,0,.18) }
@media screen and (prefers-color-scheme: dark) { :root { ${dark} } }
body { margin: 0; background: var(--color-bg); -webkit-text-size-adjust: 100% }
.pg { padding: 0 20px 48px }
.pg-top, .pg-foot { max-width: ${cfg.width}px; margin: 0 auto; font: 13px/1.55 var(--font-anthropic-sans); color: var(--color-fg-muted) }
.pg-top { padding: 16px 0; display: flex; flex-wrap: wrap; gap: 4px 20px }
.pg-foot { margin-top: 56px; padding-top: 16px; border-top: 1px solid var(--color-border-line) }
.pg-foot p { margin: 0 0 8px }
.pg a { color: inherit; text-underline-offset: 2px }
.dash-select { font: inherit; color: var(--color-fg); background: var(--color-panel); border: 1px solid var(--cds-border); border-radius: 6px; padding: 6px 8px }
.pg :focus-visible { outline: 2px solid var(--c0); outline-offset: 2px }
</style>
<style>
${read("style.css")}
</style>
</head>
<body>
<div class="pg">
<nav class="pg-top"><a href="${SITE}">Maata pitkin: the maps</a><a href="${SITE}trip.html">Interrail trip planner</a><a href="${cfg.also[0]}">${esc(cfg.also[1])}</a></nav>
<noscript><p>The numbers and charts on this page are drawn by JavaScript, which is switched off.</p></noscript>
<main>
${html}</main>
<footer class="pg-foot">
<p><b>Where the numbers come from.</b> Worked out from the timetable data of <a href="${SITE}">Maata pitkin</a> as it stood on 30.12.2026. This page is a snapshot: it does not follow the weekly updates of the maps. The data, the scripts and the results are in <a href="https://github.com/matti-mane-kinnunen/maatapitkin/tree/main/statistics_study">the project's repository</a>.</p>
<p>Timetables looked up mostly through <a href="https://transitous.org">Transitous</a>, and partly entered by hand. Country outlines: Natural Earth (public domain). Charts drawn with <a href="https://d3js.org">D3</a>.</p>
</footer>
</div>
<script type="application/json" id="tables">${JSON.stringify(data).replace(/</g, "\\u003c")}</script>
<script>
${fs.readFileSync(D3, "utf8")}
</script>
<script>
${runtime}
(() => {
${app}
})();
dash.all();
let width = innerWidth, timer; addEventListener('resize', () => { if (innerWidth === width) return; width = innerWidth; clearTimeout(timer); timer = setTimeout(dash.all, 120); });
// visitor count, as on the maps (D-56): only on github.io, never in automated browsers or with Do Not Track
(() => {
${counting}
const url = ${JSON.stringify(COUNT)};
if (canCount(url)) gcSend(url, {p: location.pathname, t: document.title, r: document.referrer, s: String(screen.width)});
})();
</script>
</body>
</html>
`;
fs.writeFileSync(path.join(ROOT, "static", name), doc);
console.log("static/" + name, Math.round(Buffer.byteLength(doc) / 1024) + " KB");
}
for (const [name, cfg] of Object.entries(JSON.parse(fs.readFileSync(at("pages.json"), "utf8")))) build(name, cfg);
