/* A local stand-in for the dashboard, to look at the page before it is published: the page's HTML in
   #dash-root, a mock `dash` that serves the files in ../out/stats-as-uploaded, d3 from ../web/node_modules.
     node harness.cjs            -> test.html                                                        */
const fs = require("fs"), path = require("path");
const dir = __dirname + "/../out/stats-as-uploaded";
const data = {};
for (const f of fs.readdirSync(dir)) if (f.endsWith(".json")) data[f.replace(".json", "")] = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8")).rows;
let html = fs.readFileSync("index.html", "utf8");
html = html.replace(/<meta[^>]*>\s*/g, "").replace(/<link[^>]*>\s*/g, "").replace(/<script src="app.js"><\/script>/, "");
const theme = process.argv[2] === "dark" ? `--color-fg:#efefef;--color-fg-muted:#a8a8a8;--color-bg:#141414;--color-panel:#1f1f1f;--color-border-line:#3a3a3a;--cds-text-secondary:#a8a8a8;--cds-chart-muted:#5a5a5a;--cds-chart-grid:#2e2e2e;--cds-chart-axis:#4a4a4a;--cds-chart-reference:#9c9c9c;--cds-surface-popover:#262626;--cds-border:#444;`
  : `--color-fg:#191919;--color-fg-muted:#666;--color-bg:#f6f5f2;--color-panel:#ffffff;--color-border-line:#e2e0da;--cds-text-secondary:#666;--cds-chart-muted:#c9c9c9;--cds-chart-grid:#ecebe7;--cds-chart-axis:#cfcdc7;--cds-chart-reference:#666;--cds-surface-popover:#fff;--cds-border:#d8d6d0;`;
const colors = process.argv[2] === "dark" ? ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"] : ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"];
const out = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<style>:root{${theme}--color-ok:#008a17;--color-warn:#f2a600;--color-bad:#ec4647;--font-anthropic-sans:system-ui,sans-serif;--font-anthropic-serif:Georgia,serif;
--cds-font-size-caption:12px;--cds-font-size-body:14px;--cds-font-size-heading:16px;--cds-font-size-title:26px;--cds-font-weight-medium:600;
--cds-gap-xs:4px;--cds-gap-sm:8px;--cds-gap-md:16px;--cds-gap-lg:24px;--cds-gap-xl:36px;--cds-pad-xs:4px;--cds-pad-sm:8px;--cds-pad-md:12px;--cds-pad-lg:16px;--cds-pad-xl:24px;--cds-radius:8px;
--cds-dur-slow:.4s;--cds-ease-out:ease-out;--cds-shadow-popover:0 4px 16px rgba(0,0,0,.18);--cds-chart-status-critical:#ec4647}
body{margin:0;background:var(--color-bg);} #dash-root{padding:20px} .dash-skeleton{background:repeating-linear-gradient(90deg,#ddd,#eee 40px)} .dash-select{font:inherit;padding:4px 8px}</style>
<style>${fs.readFileSync("style.css", "utf8")}</style>
<script>${fs.readFileSync(__dirname + "/../web/node_modules/d3/dist/d3.min.js", "utf8")}</script></head><body><div id="dash-root">${html}</div>
<script>
const DATA = ${JSON.stringify(data)};
const errors = []; window.addEventListener('error', (e) => errors.push(String(e.message)));
window.__errors = errors;
const dash = {
  colors: ${JSON.stringify(colors)}, _draws: {}, _on: [], _params: {origin: (new URLSearchParams(location.search)).get('origin') || 'Helsinki', ntm: 'hours', bm: 'with'}, _calc: {},
  data(id) { if (this._calc[id]) { return {status: 'ok', data: this._calc[id].fn(...this._calc[id].inputs.map((i) => (DATA[i] || this.data(i).data).map((r) => ({...r}))))}; } const rows = DATA[id]; return rows ? {status: 'ok', data: rows, columns: rows.length ? Object.keys(rows[0]) : []} : {status: 'missing', data: []}; },
  draw(name, fn) { if (fn) { this._draws[name] = fn; return; } this._run(name); },
  _run(name) { const fn = this._draws[name]; if (!fn) return; for (const el of document.querySelectorAll('[data-draw="' + name + '"]')) { if (el.closest('[hidden]')) continue; try { if (typeof fn === 'function') fn(el); else { if (!el.__m) { el.replaceChildren(); el.__m = fn.mount(el); } fn.update(el, el.__m); } } catch (e) { errors.push(name + ': ' + e.message + ' ' + (e.stack || '').split('\\n')[1]); } } },
  _all() { for (const fn of this._on) { try { fn(); } catch (e) { errors.push('onData: ' + e.message); } } const names = new Set([...document.querySelectorAll('[data-draw]')].map((e) => e.dataset.draw)); for (const n of names) { if (!this._draws[n]) errors.push('no drawing for ' + n); this._run(n); } },
  onData(fn) { this._on.push(fn); },
  calc(id, o) { this._calc[id] = o; }, loader() {}, setLink() {}, refresh() {},
  params() { return {...this._params}; }, setParams(o) { Object.assign(this._params, o); this._all(); }, resetParams() {},
};
</script>
<script>(() => { ${fs.readFileSync("app.js", "utf8")} })();</script>
<script>dash._all(); let t; window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => dash._all(), 100); }); document.title = 'errors: ' + errors.length;</script>
</body></html>`;
fs.writeFileSync(process.argv[3] || "test.html", out);
console.log("written", (out.length / 1024).toFixed(0), "KB");
