/* Maata pitkin in numbers - drawings. Every element this file writes into is a data-draw element. */
const C = dash.colors;
const MUTED = 'var(--cds-chart-muted)';
const KINDS = ['Day trains', 'Night trains', 'Ferries', 'Buses', 'Waiting at changes', 'Hotel nights'];
const PAR = () => Object.assign({origin: 'Helsinki', ntm: 'hours', bm: 'with'}, dash.params());
const enc = (s) => String(s).replace(/[%&=]/g, (c) => encodeURIComponent(c));
const f1 = (x) => (x == null || Number.isNaN(+x) ? '–' : (+x).toFixed(1));
const f0 = (x) => (x == null || Number.isNaN(+x) ? '–' : d3.format(',')(Math.round(+x)));
const days = (h) => (h == null ? '–' : h < 24 ? f1(h) + ' h' : Math.floor(h / 24) + ' d ' + Math.round(h - 24 * Math.floor(h / 24)) + ' h');
const node = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const svgEl = (w, h, label) => d3.create('svg').attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'img').attr('aria-label', label);

/* the rows of the sources a drawing needs, or null while they load or after a failure */
function rowsOf(el, ids, keep) {
  const out = []; let loading = false, failed = false;
  for (const id of ids) {
    const d = dash.data(id);
    if (d.status === 'loading') loading = true; else if (d.status !== 'ok') failed = true;
    out.push(d.data || []);
  }
  if (loading) return null;
  el.classList.remove('dash-skeleton');
  if (failed) { if (!keep) el.replaceChildren(node('p', 'mp-msg', 'This part could not be loaded.')); return null; }
  return out;
}

/* a tooltip inside its chart */
function tipOf(box) {
  const tip = node('div', 'mp-tip'); tip.hidden = true;
  const show = (evt, title, lines) => {
    tip.replaceChildren(node('p', 'mp-tip-title', title), ...lines.filter(Boolean).map(([k, v, color]) => {
      const r = node('div', 'mp-tip-row'), key = node('span', 'mp-tip-key');
      if (color) { const i = node('i'); i.style.background = color; key.append(i); }
      key.append(k); r.append(key, node('b', '', v)); return r;
    }));
    tip.hidden = false;
    const b = box.getBoundingClientRect(), w = tip.offsetWidth, hgt = tip.offsetHeight;
    let x = evt.clientX - b.left + 14, y = evt.clientY - b.top + 14;
    if (x + w > b.width) x = Math.max(0, evt.clientX - b.left - w - 14);
    if (y + hgt > b.height + 40) y = Math.max(0, evt.clientY - b.top - hgt - 14);
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
  };
  return {tip, show, hide: () => { tip.hidden = true; }};
}
const focusPoint = (e) => { const r = e.currentTarget.getBoundingClientRect(); return {clientX: r.left + r.width / 2, clientY: r.top + r.height / 2}; };

/* ranked horizontal bars in HTML: items [{label, value, where, hl, tip: [[k, v]], click}] */
function bars(el, items, o) {
  const T = tipOf(el), box = node('div', 'rb' + (o.wide ? ' is-wide-label' : '') + (o.solid ? ' is-solid' : ''));
  const max = o.max || d3.max(items, (d) => d.value) || 1;
  for (const it of items) {
    const row = node(it.click ? 'button' : 'div', 'rb-row' + (it.hl ? ' is-hl' : ''));
    if (it.click) { row.type = 'button'; row.addEventListener('click', it.click); }
    const track = node('span', 'rb-track'), val = node('span', 'rb-val');
    if (it.value == null) val.append(node('span', 'rb-none', '–'));
    else {
      const bar = node('i', 'rb-bar'); bar.style.width = (100 * Math.max(0, it.value) / max).toFixed(2) + '%'; bar.style.background = o.color || C[0];
      track.append(bar);
      const n = node('span', '', (o.fmt || f1)(it.value));
      n.dataset.source = o.source; n.dataset.field = it.field || o.field; n.dataset.where = it.where;
      val.append(n, o.unit || '');
    }
    row.append(node('span', 'rb-label', it.label), track, val);
    if (it.tip) {
      const on = (e) => T.show(e.type === 'focus' ? focusPoint(e) : e, it.label, it.tip);
      row.addEventListener('pointermove', on); row.addEventListener('pointerleave', T.hide);
      row.addEventListener('focus', on); row.addEventListener('blur', T.hide);
      if (!it.click) row.tabIndex = 0;
    }
    box.append(row);
  }
  el.replaceChildren(box, T.tip);
}

/* a linear scale's axis along the bottom, with a grid */
function xAxis(svg, x, y0, y1, ticks, fmt) {
  const g = svg.append('g');
  for (const t of x.ticks(ticks)) {
    g.append('line').attr('class', 'mp-grid-line').attr('x1', x(t)).attr('x2', x(t)).attr('y1', y0).attr('y2', y1);
    g.append('text').attr('x', x(t)).attr('y', y1 + 14).attr('text-anchor', 'middle').text(fmt ? fmt(t) : t);
  }
}
function yAxis(svg, y, x0, x1, ticks, fmt) {
  const g = svg.append('g');
  for (const t of y.ticks(ticks)) {
    g.append('line').attr('class', 'mp-grid-line').attr('x1', x0).attr('x2', x1).attr('y1', y(t)).attr('y2', y(t));
    g.append('text').attr('x', x0 - 6).attr('y', y(t) + 4).attr('text-anchor', 'end').text(fmt ? fmt(t) : t);
  }
}

/* ---------------------------------------------------------------- numbers in the text */
function num(name, source, field, fmt) {
  dash.draw(name, (el) => {
    const d = dash.data(source);
    if (d.status === 'loading') return;
    el.classList.remove('dash-skeleton');
    const rows = d.status === 'ok' ? d.data : [];
    let row = rows[0];
    if (el.dataset.where) { const [k, v] = el.dataset.where.split('=').map(decodeURIComponent); row = rows.find((r) => String(r[k]) === v); }
    el.textContent = row && row[field] != null ? (fmt ? fmt(row[field]) : row[field]) : '—';
  });
}
num('n-capitals', 'network', 'value');
num('s-helped-pct', 'summary', 'helped_pct', (x) => Math.round(x));
num('s-saved-helped', 'summary', 'saved_mean_helped_h', f1);
num('s-moving', 'summary', 'moving_pct', (x) => Math.round(x));
num('s-baseline', 'summary', 'whatif_baseline_h', f0);
num('k-helped', 'summary', 'helped', f0);
num('k-pairs', 'summary', 'pairs', f0);
num('k-saved-pct', 'summary', 'saved_pct', f1);
num('k-saved-mean', 'summary', 'saved_mean_h', f1);
num('k-median-with', 'summary', 'median_h_with', f1);
num('k-median-without', 'summary', 'median_h_without', f1);
num('k-best', 'summary', 'best_origin');
num('k-best-h', 'summary', 'best_origin_h', f1);
num('k-worst', 'summary', 'worst_origin');
num('k-worst-h', 'summary', 'worst_origin_h', f1);

/* a number about the chosen city: the drawing is a wrapper, the marked element is made inside it */
function onum(name, field, fmt) {
  dash.draw(name, (el) => {
    const d = dash.data('origins');
    if (d.status === 'loading') return;
    const o = PAR().origin, row = d.status === 'ok' ? d.data.find((r) => r.origin === o) : null;
    if (!row || row[field] == null) { el.textContent = '—'; return; }
    const b = node('b', '', fmt ? fmt(row[field]) : row[field]);
    b.dataset.source = 'origins'; b.dataset.field = field; b.dataset.where = 'origin=' + enc(o);
    el.replaceChildren(b);
  });
}
onum('o-name-1', 'origin');
onum('o-name-2', 'origin');
onum('o-helped', 'helped');
onum('o-reached', 'reached_without');
onum('o-saved-mean', 'saved_mean_h', f1);
onum('o-saved-median', 'saved_median_h', f1);
onum('o-ntused', 'night_train_used_pct', (x) => Math.round(x));
onum('o-late06', 'late06_mean_h', f1);
onum('o-late17', 'late17_mean_h', f1);
onum('o-wake-with', 'wake_with_mean_h', f1);
onum('o-wake-without', 'wake_without_mean_h', f1);

/* ---------------------------------------------------------------- controls */
dash.draw('origin-select', (sel) => {
  const d = dash.data('origins');
  if (d.status !== 'ok') return;
  const maps = d.data.filter((r) => r.map), rest = d.data.filter((r) => !r.map).sort((a, b) => d3.ascending(a.origin, b.origin));
  const g1 = document.createElement('optgroup'); g1.label = 'Cities with a map';
  const g2 = document.createElement('optgroup'); g2.label = 'Other capitals';
  for (const r of maps) g1.append(new Option(r.origin));
  for (const r of rest) g2.append(new Option(r.origin));
  sel.replaceChildren(g1, g2);
  sel.value = PAR().origin;
  sel.onchange = () => dash.setParams({origin: sel.value});
});
const pick = (origin) => () => dash.setParams({origin});
for (const b of document.querySelectorAll('.mp-seg button[data-set]'))
  b.addEventListener('click', () => dash.setParams({[b.dataset.set]: b.dataset.value}));
dash.onData(() => {
  const p = PAR();
  for (const b of document.querySelectorAll('.mp-seg button[data-set]')) b.setAttribute('aria-pressed', String(p[b.dataset.set] === b.dataset.value));
  for (const s of document.querySelectorAll('.mp-sw[data-sw]')) s.style.background = s.dataset.sw === 'muted' ? MUTED : C[+s.dataset.sw];
  // the sentences about the chosen city: one set when journeys without night trains exist, another when none does
  const d = dash.data('origins');
  if (d.status === 'ok') {
    const row = d.data.find((r) => r.origin === p.origin), none = !!row && !row.reached_without;
    for (const e of document.querySelectorAll('[data-when]')) e.hidden = (e.dataset.when === 'none') !== none;
  }
});

/* ---------------------------------------------------------------- night trains */
dash.draw('len-cols', (el) => {
  const got = rowsOf(el, ['length']); if (!got) return;
  const rows = got[0], W = Math.max(280, el.clientWidth), H = 230, m = {t: 18, r: 8, b: 38, l: 34};
  const svg = svgEl(W, H, 'Share of pairs of capitals helped by night trains, by length of journey');
  const x = d3.scaleBand().domain(rows.map((r) => r.length)).range([m.l, W - m.r]).padding(0.25);
  const y = d3.scaleLinear().domain([0, 100]).range([H - m.b, m.t]);
  yAxis(svg, y, m.l, W - m.r, 4, (t) => t + ' %');
  const T = tipOf(el), bw = Math.min(24, x.bandwidth());
  for (const r of rows) {
    const cx = x(r.length) + x.bandwidth() / 2, top = y(r.helped_pct);
    svg.append('path').attr('d', `M${cx - bw / 2},${y(0)}V${Math.min(y(0), top + 4)}q0,-4 4,-4h${bw - 8}q4,0 4,4V${y(0)}z`).style('fill', C[0]);
    svg.append('text').attr('class', 'is-strong').attr('x', cx).attr('y', top - 5).attr('text-anchor', 'middle').text(Math.round(r.helped_pct) + ' %');
    svg.append('text').attr('x', cx).attr('y', H - m.b + 14).attr('text-anchor', 'middle').text(x.bandwidth() < 46 ? r.from_h + (r.length.includes('+') ? '+' : '') : r.length.replace(' h', '').replace(' +', '+'));
    svg.append('rect').attr('x', x(r.length)).attr('y', m.t).attr('width', x.bandwidth()).attr('height', H - m.b - m.t).style('fill', 'transparent').attr('tabindex', 0)
      .on('pointermove focus', (e) => T.show(e.type === 'focus' ? focusPoint(e) : e, 'Journeys of ' + r.length + ' without night trains', [
        ['Pairs of capitals', f0(r.pairs)], ['Shortened by 30 min or more', f0(r.helped) + ' (' + Math.round(r.helped_pct) + ' %)'],
        ['Mean hours saved', f1(r.saved_mean_h)], ['Of the time', f1(r.saved_pct) + ' %']]))
      .on('pointerleave blur', T.hide);
  }
  svg.append('text').attr('x', (m.l + W - m.r) / 2).attr('y', H - 4).attr('text-anchor', 'middle').text(x.bandwidth() < 46 ? 'hours without night trains, from' : 'hours door to door without night trains');
  el.replaceChildren(svg.node(), T.tip);
});

dash.draw('nt-scatter', (el) => {
  const got = rowsOf(el, ['od']); if (!got) return;
  const o = PAR().origin, all = got[0].filter((r) => r.capital_origin && r.saved_h != null);
  const mine = got[0].filter((r) => r.origin === o && r.saved_h != null);
  const W = Math.max(280, el.clientWidth), H = 300, m = {t: 10, r: 12, b: 36, l: 34};
  const svg = svgEl(W, H, 'Hours saved by night trains against the length of the journey, every pair of capitals');
  const x = d3.scaleLinear().domain([0, d3.max(all, (r) => r.h_without)]).nice().range([m.l, W - m.r]);
  const y = d3.scaleLinear().domain([0, d3.max(all, (r) => r.saved_h)]).nice().range([H - m.b, m.t]);
  xAxis(svg, x, m.t, H - m.b, Math.max(3, Math.floor(W / 90)), (t) => t);
  yAxis(svg, y, m.l, W - m.r, 5, (t) => t + ' h');
  svg.append('g').selectAll('circle').data(all).join('circle').attr('cx', (r) => x(r.h_without)).attr('cy', (r) => y(r.saved_h)).attr('r', 1.8).style('fill', MUTED).style('opacity', 0.7);
  svg.append('g').selectAll('circle').data(mine).join('circle').attr('cx', (r) => x(r.h_without)).attr('cy', (r) => y(r.saved_h)).attr('r', 4.5).style('fill', C[0]).style('stroke', 'var(--color-panel)').style('stroke-width', 2);
  svg.append('text').attr('x', (m.l + W - m.r) / 2).attr('y', H - 4).attr('text-anchor', 'middle').text('hours without night trains');
  const T = tipOf(el), del = d3.Delaunay.from(mine, (r) => x(r.h_without), (r) => y(r.saved_h));
  const ring = svg.append('circle').attr('r', 7).style('fill', 'none').style('stroke', 'var(--color-fg)').style('stroke-width', 1.5).style('display', 'none');
  svg.append('rect').attr('x', m.l).attr('y', m.t).attr('width', W - m.l - m.r).attr('height', H - m.t - m.b).style('fill', 'transparent')
    .on('pointermove', (e) => {
      if (!mine.length) return;
      const [px, py] = d3.pointer(e), r = mine[del.find(px, py)];
      ring.style('display', null).attr('cx', x(r.h_without)).attr('cy', y(r.saved_h));
      T.show(e, r.origin + ' → ' + r.dest, [['With night trains', days(r.h_with)], ['Without', days(r.h_without)], ['Saved', f1(r.saved_h) + ' h (' + f1(r.saved_pct) + ' %)'], ['Night trains used', String(r.night_trains)]]);
    }).on('pointerleave', () => { ring.style('display', 'none'); T.hide(); });
  el.replaceChildren(svg.node(), T.tip);
});

const NTM = {
  hours: {field: 'saved_mean_h', unit: ' h', fmt: f1},
  pct: {field: 'saved_pct', unit: ' %', fmt: f1},
  helped: {field: 'helped_pct', unit: ' %', fmt: (x) => String(Math.round(x))},
};
dash.draw('nt-rank', (el) => {
  const got = rowsOf(el, ['origins']); if (!got) return;
  const p = PAR(), M = NTM[p.ntm] || NTM.hours;
  const rows = got[0].slice().sort((a, b) => d3.descending(a[M.field] ?? -1, b[M.field] ?? -1));
  bars(el, rows.map((r) => ({
    label: r.origin + (r.capital ? '' : ' *'), value: r[M.field], where: 'origin=' + enc(r.origin), hl: r.origin === p.origin, click: pick(r.origin),
    tip: [['Mean hours saved', f1(r.saved_mean_h)], ['Median hours saved', f1(r.saved_median_h)], ['Of the time', f1(r.saved_pct) + ' %'],
          ['Capitals helped', r.helped + ' of ' + r.reached_without], r.most_helped ? ['Most helped', r.most_helped + ', ' + f1(r.most_helped_h) + ' h'] : null,
          ['Median journey, with / without', f1(r.median_h_with) + ' / ' + f1(r.median_h_without) + ' h']],
  })), {source: 'origins', field: M.field, unit: M.unit, fmt: M.fmt});
});

/* a map: land outlines, lines and dots. spots [{lon, lat, value, label, tip, hl, click}], lines [{a: [lon, lat], b, value, color, label, tip}] */
function drawMap(el, base, spots, lines, label, o = {}) {
  const W = Math.max(280, el.clientWidth), H = Math.round(W * 0.92);
  const svg = svgEl(W, H, label), T = tipOf(el);
  const pts = {type: 'MultiPoint', coordinates: (o.extent || spots).map((s) => [s.lon, s.lat])};
  const proj = d3.geoAzimuthalEqualArea().rotate([-14, -50]).clipAngle(70).fitExtent([[16, 16], [W - 16, H - 16]], pts);
  const path = d3.geoPath(proj);
  const land = base.map((r) => { try { return {type: 'Feature', geometry: typeof r.geometry === 'string' ? JSON.parse(r.geometry) : r.geometry}; } catch (e) { return null; } }).filter(Boolean);
  svg.append('defs').append('clipPath').attr('id', 'clip-' + o.id).append('rect').attr('width', W).attr('height', H);
  const g = svg.append('g').attr('clip-path', `url(#clip-${o.id})`);
  g.selectAll('path').data(land).join('path').attr('class', 'mp-land').attr('d', path);
  if (lines && lines.length) {
    const wmax = d3.max(lines, (l) => l.value) || 1;
    for (const l of lines.slice().sort((a, b) => b.value - a.value)) {
      const a = proj(l.a), b = proj(l.b); if (!a || !b) continue;
      const mx = (a[0] + b[0]) / 2 - (b[1] - a[1]) * 0.12, my = (a[1] + b[1]) / 2 + (b[0] - a[0]) * 0.12;
      const d = `M${a[0]},${a[1]}Q${mx},${my} ${b[0]},${b[1]}`;
      g.append('path').attr('d', d).style('fill', 'none').style('stroke', l.color).style('stroke-width', 1 + 4 * l.value / wmax).style('stroke-linecap', 'round').style('opacity', 0.85);
      g.append('path').attr('d', d).style('fill', 'none').style('stroke', 'transparent').style('stroke-width', 14).attr('tabindex', 0)
        .on('pointermove focus', (e) => T.show(e.type === 'focus' ? focusPoint(e) : e, l.label, l.tip)).on('pointerleave blur', T.hide);
    }
  }
  const vmax = d3.max(spots, (s) => s.value) || 1;
  const rad = d3.scaleSqrt().domain([0, vmax]).range([o.rmin || 2.5, o.rmax || 11]);
  const op = d3.scaleLinear().domain([0, vmax]).range([0.25, 1]), wanted = [];
  for (const s of spots.slice().sort((a, b) => (b.value || 0) - (a.value || 0))) {
    const p = proj([s.lon, s.lat]); if (!p) continue;
    const r = s.value == null ? 2.5 : rad(s.value);
    const c = g.append('circle').attr('cx', p[0]).attr('cy', p[1]).attr('r', r)
      .style('fill', s.value == null ? MUTED : (s.color || C[0])).style('fill-opacity', s.value == null ? 0.8 : op(s.value))
      .style('stroke', s.hl ? 'var(--color-fg)' : 'var(--color-panel)').style('stroke-width', s.hl ? 2 : 1);
    const hit = g.append('circle').attr('cx', p[0]).attr('cy', p[1]).attr('r', Math.max(12, r + 3)).style('fill', 'transparent').attr('tabindex', 0)
      .on('pointermove focus', (e) => T.show(e.type === 'focus' ? focusPoint(e) : e, s.label, s.tip)).on('pointerleave blur', T.hide);
    if (s.click) hit.style('cursor', 'pointer').on('click', s.click).on('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); s.click(); } });
    if (s.hl || s.name) wanted.push({s, p, r});
  }
  // names: the chosen city first, then the others in order; a name that would run into a dot or another name is left out
  const taken = spots.map((s) => { const p = proj([s.lon, s.lat]); return p ? [p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5] : null; }).filter(Boolean);
  const free = (b) => b[0] >= 2 && b[2] <= W - 2 && !taken.some((t) => b[0] < t[2] && b[2] > t[0] && b[1] < t[3] && b[3] > t[1]);
  for (const {s, p, r} of wanted.sort((a, b) => (b.s.hl ? 1 : 0) - (a.s.hl ? 1 : 0))) {
    const w = s.label.length * 6.2 + 4;
    const right = [p[0] + r + 3, p[1] - 7, p[0] + r + 3 + w, p[1] + 7], left = [p[0] - r - 3 - w, p[1] - 7, p[0] - r - 3, p[1] + 7];
    const box = free(right) ? right : free(left) ? left : null;
    if (!box) continue;
    taken.push(box);
    g.append('text').attr('class', 'is-strong mp-place').attr('x', box === right ? box[0] + 1 : box[2] - 1).attr('y', p[1] + 4).attr('text-anchor', box === right ? 'start' : 'end').text(s.label);
  }
  el.replaceChildren(svg.node(), T.tip);
}

dash.draw('nt-map', (el) => {
  const got = rowsOf(el, ['origins', 'basemap']); if (!got) return;
  const o = PAR().origin, rows = got[0].filter((r) => r.capital);
  const order = rows.slice().sort((a, b) => d3.descending(a.saved_mean_h ?? -1, b.saved_mean_h ?? -1));
  const top = new Set(order.slice(0, 4).map((r) => r.origin));
  drawMap(el, got[1], rows.map((r) => ({
    lon: r.lon, lat: r.lat, value: r.saved_mean_h, label: r.origin, hl: r.origin === o, name: top.has(r.origin), click: pick(r.origin),
    tip: [['Mean hours saved', f1(r.saved_mean_h)], ['Of the time', f1(r.saved_pct) + ' %'], ['Capitals helped', r.helped + ' of ' + r.reached_without]],
  })), null, 'Map of capitals: mean hours saved by night trains on journeys from each', {id: 'nt'});
});

dash.draw('nt-dumbbell', (el) => {
  const got = rowsOf(el, ['od']); if (!got) return;
  const o = PAR().origin, rows = got[0].filter((r) => r.origin === o && r.h_with != null).sort((a, b) => a.h_with - b.h_with);
  if (!rows.length) { el.replaceChildren(node('p', 'mp-msg', 'No journeys for this city.')); return; }
  const W = Math.max(300, el.clientWidth), rh = 17, m = {t: 22, r: 64, b: 8, l: 118}, H = m.t + rows.length * rh + m.b;
  const svg = svgEl(W, H, 'Hours from ' + o + ' to each capital, with and without night trains');
  const x = d3.scaleLinear().domain([0, d3.max(rows, (r) => Math.max(r.h_with, r.h_without || 0))]).nice().range([m.l, W - m.r]);
  for (const t of x.ticks(Math.max(3, Math.floor(W / 110)))) {
    svg.append('line').attr('class', 'mp-grid-line').attr('x1', x(t)).attr('x2', x(t)).attr('y1', m.t - 4).attr('y2', H - m.b);
    svg.append('text').attr('x', x(t)).attr('y', 12).attr('text-anchor', 'middle').text(t + ' h');
  }
  const T = tipOf(el);
  rows.forEach((r, i) => {
    const cy = m.t + i * rh + rh / 2, g = svg.append('g');
    g.append('text').attr('x', m.l - 10).attr('y', cy + 4).attr('text-anchor', 'end').text(r.dest);
    if (r.h_without != null) {
      g.append('line').attr('x1', x(r.h_with)).attr('x2', x(r.h_without)).attr('y1', cy).attr('y2', cy).style('stroke', MUTED).style('stroke-width', 2);
      g.append('circle').attr('cx', x(r.h_without)).attr('cy', cy).attr('r', 4).style('fill', C[1]).style('stroke', 'var(--color-panel)').style('stroke-width', 1.5);
      if (r.saved_h >= 0.5) g.append('text').attr('class', 'is-strong').attr('x', x(r.h_without) + 8).attr('y', cy + 4).text('−' + f1(r.saved_h) + ' h');
    }
    g.append('circle').attr('cx', x(r.h_with)).attr('cy', cy).attr('r', 4).style('fill', C[0]).style('stroke', 'var(--color-panel)').style('stroke-width', 1.5);
    g.append('rect').attr('x', 0).attr('y', cy - rh / 2).attr('width', W).attr('height', rh).style('fill', 'transparent').attr('tabindex', 0)
      .on('pointermove focus', (e) => T.show(e.type === 'focus' ? focusPoint(e) : e, o + ' → ' + r.dest, [
        ['With night trains', days(r.h_with), C[0]], ['Without', r.h_without == null ? 'not reached' : days(r.h_without), C[1]],
        r.saved_h != null ? ['Saved', f1(r.saved_h) + ' h'] : null, ['Leaves (with)', r.leaves + ' ' + r.dep_with], ['Changes', String(r.changes_with)],
        ['Night trains / hotel nights', r.night_trains + ' / ' + r.hotel_with], r.via ? ['Via', r.via.length > 60 ? r.via.slice(0, 58) + '…' : r.via] : null]))
      .on('pointerleave blur', T.hide);
  });
  el.replaceChildren(svg.node(), T.tip);
});

/* what-if lists: a group of the whatif table as ranked bars */
function whatifBars(name, group, n, tip, o = {}) {
  dash.draw(name, (el) => {
    const got = rowsOf(el, ['whatif']); if (!got) return;
    const rows = got[0].filter((r) => r.group === group).sort((a, b) => b.effect_h - a.effect_h).slice(0, n);
    if (!rows.length) { el.replaceChildren(node('p', 'mp-msg', 'Nothing to show.')); return; }
    bars(el, rows.map((r) => ({label: r.short || r.label, value: r.effect_h, where: 'id=' + enc(r.id), tip: tip(r)})),
      {source: 'whatif', field: 'effect_h', unit: ' h', fmt: f0, wide: true, solid: true, color: o.color});
  });
}
const tipRemove = (r) => [['Hours of later arrival, summed', f0(r.effect_h)], ['Pairs 30 min or more later', f0(r.pairs30)], r.lost_pairs ? ['Pairs cut off', f0(r.lost_pairs)] : null,
  ['Baseline journeys riding it', f0(r.uses)], r.kinds ? ['Kind', r.kinds] : null, r.worst ? ['Hit hardest', r.worst] : null];
const tipAdd = (r) => [['Hours of earlier arrival, summed', f0(r.effect_h)], ['Pairs 30 min or more earlier', f0(r.pairs30)], r.km ? ['Straight line', f0(r.km) + ' km'] : null,
  r.assumed ? ['Assumed', r.assumed] : null, r.today_h != null ? ['Shortest time today', f1(r.today_h) + ' h'] : null, r.best ? ['Gains most', r.best] : null];
whatifBars('rm-night', 'Night train removed', 20, tipRemove);
whatifBars('rm-rank', 'Connection removed', 20, tipRemove);
whatifBars('add-rank', 'New direct link', 25, tipAdd);
whatifBars('freq-rank', 'More departures', 15, tipAdd, {color: C[2]});
whatifBars('night-rank', 'New night train', 15, tipAdd, {color: C[1]});
whatifBars('named-rank', 'Named what-if', 10, tipAdd);

dash.draw('named-table', (tb) => {
  const d = dash.data('whatif'); if (d.status !== 'ok') return;
  tb.replaceChildren(...d.data.filter((r) => r.group === 'Named what-if').sort((a, b) => b.effect_h - a.effect_h).map((r) => {
    const tr = node('tr'); tr.dataset.key = r.id;
    tr.append(node('td', '', r.label), node('td', '', r.assumed), node('td', '', r.basis));
    return tr;
  }));
});

dash.draw('rm-cut', (tb) => {
  const d = dash.data('whatif'); if (d.status !== 'ok') return;
  tb.replaceChildren(...d.data.filter((r) => r.group === 'Connection removed' && r.lost_pairs > 0).sort((a, b) => b.lost_pairs - a.lost_pairs).map((r) => {
    const tr = node('tr'); tr.dataset.key = r.id;
    tr.append(node('td', '', r.label), node('td', 'is-num', f0(r.lost_pairs)), node('td', 'is-num', f0(r.effect_h)));
    return tr;
  }));
});

dash.draw('add-map', (el) => {
  const got = rowsOf(el, ['whatif', 'basemap']); if (!got) return;
  const groups = [['New direct link', C[0], 10], ['New night train', C[1], 8], ['More departures', C[2], 8]];
  const lines = [], ends = new Map();
  for (const [g, color, n] of groups)
    for (const r of got[0].filter((x) => x.group === g && x.a_lat != null).sort((a, b) => b.effect_h - a.effect_h).slice(0, n)) {
      lines.push({a: [r.a_lon, r.a_lat], b: [r.b_lon, r.b_lat], value: r.effect_h, color, label: r.label + ' – ' + g.toLowerCase(), tip: tipAdd(r)});
      ends.set(r.a, {lon: r.a_lon, lat: r.a_lat, label: r.a}); ends.set(r.b, {lon: r.b_lon, lat: r.b_lat, label: r.b});
    }
  if (!lines.length) { el.replaceChildren(node('p', 'mp-msg', 'Nothing to show.')); return; }
  const spots = [...ends.values()].map((s) => ({...s, value: null, name: true, tip: [['End of a candidate link', '']]}));
  drawMap(el, got[1], spots, lines, 'Map of candidate connections', {id: 'add'});
});

/* ---------------------------------------------------------------- time budget */
function stackRow(row, parts, T, label) {
  const track = node('span', 'rb-track');
  parts.forEach((p, i) => { const s = node('i', 'rb-seg'); s.style.flex = `${Math.max(0, p.share_pct)} 0 0`; s.style.background = C[i]; track.append(s); });
  const on = (e) => T.show(e.type === 'focus' ? focusPoint(e) : e, label, parts.map((p, i) => [p.kind, f1(p.share_pct) + ' %  ·  ' + f1(p.hours_per_journey) + ' h', C[i]]));
  row.addEventListener('pointermove', on); row.addEventListener('pointerleave', T.hide); row.addEventListener('focus', on); row.addEventListener('blur', T.hide);
  return track;
}
const partsOf = (rows, origin, mode) => KINDS.map((k) => rows.find((r) => r.origin === origin && r.mode === mode && r.kind === k)).filter(Boolean);
const modeOf = () => (PAR().bm === 'without' ? 'without night trains' : 'with night trains');

function budgetOne(name, originOf) {
  dash.draw(name, (el) => {
    const got = rowsOf(el, ['budget']); if (!got) return;
    const origin = originOf(), mode = modeOf(), parts = partsOf(got[0], origin, mode);
    if (!parts.length) { el.replaceChildren(node('p', 'mp-msg', origin + ': no journeys ' + mode + '.')); return; }
    const T = tipOf(el), bar = node('div', 'sg');
    parts.forEach((p, i) => { const s = node('span', 'rb-seg'); s.style.flex = `${Math.max(0, p.share_pct)} 0 0`; s.style.background = C[i]; s.style.height = '100%'; bar.append(s); });
    bar.style.height = '10px';
    const tbl = node('table', 'mp-table'); tbl.dataset.source = 'budget'; tbl.dataset.rowKey = 'origin,mode,kind';
    const hd = node('tr'); [['kind', origin + ', ' + mode, ''], ['share_pct', 'Share, %', 'is-num'], ['hours_per_journey', 'Hours per journey', 'is-num']].forEach(([f, t, c]) => { const th = node('th', c, t); th.dataset.field = f; hd.append(th); });
    const thead = node('thead'); thead.append(hd);
    const tb = node('tbody');
    parts.forEach((p, i) => {
      const tr = node('tr'); tr.dataset.key = [p.origin, p.mode, p.kind].map(encodeURIComponent).join(',');
      const k = node('td'); const sw = node('i', 'mp-sw'); sw.style.background = C[i]; sw.style.marginRight = '6px'; k.append(sw, p.kind);
      tr.append(k, node('td', 'is-num', f1(p.share_pct)), node('td', 'is-num', f1(p.hours_per_journey))); tb.append(tr);
    });
    tbl.append(thead, tb);
    el.replaceChildren(bar, tbl, T.tip);
  });
}
budgetOne('budget-one', () => PAR().origin);
budgetOne('budget-all', () => 'All capitals');

dash.draw('budget-stack', (el) => {
  const got = rowsOf(el, ['budget']); if (!got) return;
  const p = PAR(), mode = modeOf(), T = tipOf(el), box = node('div', 'rb');
  const origins = [...new Set(got[0].filter((r) => r.origin !== 'All capitals').map((r) => r.origin))];
  const moving = (o) => d3.sum(partsOf(got[0], o, mode).slice(0, 4), (x) => x.share_pct);
  const list = origins.map((o) => ({o, parts: partsOf(got[0], o, mode), mv: moving(o)})).filter((d) => d.parts.length).sort((a, b) => b.mv - a.mv);
  for (const d of list) {
    const row = node('button', 'rb-row' + (d.o === p.origin ? ' is-hl' : '')); row.type = 'button'; row.addEventListener('click', pick(d.o));
    const val = node('span', 'rb-val', f0(d.mv) + ' %'); val.title = 'moving';
    row.append(node('span', 'rb-label', d.o), stackRow(row, d.parts, T, d.o + ', ' + mode), val);
    box.append(row);
  }
  el.replaceChildren(box, T.tip);
});

dash.draw('dephour', (el) => {
  const got = rowsOf(el, ['dephour']); if (!got) return;
  const rows = got[0], W = Math.max(280, el.clientWidth), H = 230, m = {t: 10, r: 6, b: 34, l: 34};
  const svg = svgEl(W, H, 'Number of journeys by hour of first departure, with and without night trains');
  const x = d3.scaleBand().domain(rows.map((r) => r.hour)).range([m.l, W - m.r]).paddingInner(0.2);
  const y = d3.scaleLinear().domain([0, d3.max(rows, (r) => Math.max(r.with_night_trains, r.without_night_trains))]).nice().range([H - m.b, m.t]);
  yAxis(svg, y, m.l, W - m.r, 4);
  const T = tipOf(el), bw = Math.max(2, (x.bandwidth() - 2) / 2);
  const col = (cx, v, color) => { if (v > 0) svg.append('path').attr('d', `M${cx},${y(0)}V${y(v) + Math.min(2, y(0) - y(v))}q0,-2 2,-2h${Math.max(0, bw - 4)}q2,0 2,2V${y(0)}z`).style('fill', color); };
  for (const r of rows) {
    col(x(r.hour), r.with_night_trains, C[0]); col(x(r.hour) + bw + 2, r.without_night_trains, C[1]);
    if (r.hour % 3 === 0) svg.append('text').attr('x', x(r.hour) + x.bandwidth() / 2).attr('y', H - m.b + 14).attr('text-anchor', 'middle').text(r.label);
    svg.append('rect').attr('x', x(r.hour)).attr('y', m.t).attr('width', x.step()).attr('height', H - m.b - m.t).style('fill', 'transparent').attr('tabindex', 0)
      .on('pointermove focus', (e) => T.show(e.type === 'focus' ? focusPoint(e) : e, 'Leaving ' + r.label + ':00–' + r.label + ':59', [['With night trains', f0(r.with_night_trains), C[0]], ['Without', f0(r.without_night_trains), C[1]]]))
      .on('pointerleave blur', T.hide);
  }
  svg.append('text').attr('x', (m.l + W - m.r) / 2).attr('y', H - 4).attr('text-anchor', 'middle').text('hour of first departure');
  el.replaceChildren(svg.node(), T.tip);
});

function placeBars(name, field, n, fmt, unit, tip) {
  dash.draw(name, (el) => {
    const got = rowsOf(el, ['places']); if (!got) return;
    const rows = got[0].filter((r) => r[field] > 0).sort((a, b) => b[field] - a[field]).slice(0, n);
    bars(el, rows.map((r) => ({label: r.place, value: r[field], where: 'place=' + enc(r.place), tip: tip(r)})), {source: 'places', field, fmt, unit, solid: true});
  });
}
placeBars('hotel-rank', 'hotel_stays', 14, f0, '', (r) => [['Journeys with a night here', f0(r.hotel_stays)], ['Hours in all', f0(r.hotel_hours)], ['Before going on to', r.hotel_before]]);
placeBars('wait-rank', 'long_wait_hours', 14, f0, ' h', (r) => [['Hours waited, changes of 1 h or more', f0(r.long_wait_hours)], ['Such changes', f0(r.long_waits)], ['Before going on to', r.long_wait_before]]);
placeBars('hub-rank', 'through_pct', 14, f1, ' %', (r) => [['Journeys through', f0(r.journeys_through)], ['Share of all pairs', f1(r.through_pct) + ' %'], ['Changes made here', f0(r.changes_here)]]);

dash.draw('link-rank', (el) => {
  const got = rowsOf(el, ['links']); if (!got) return;
  const rows = got[0].slice().sort((a, b) => b.journeys - a.journeys).slice(0, 14);
  bars(el, rows.map((r) => ({label: r.link, value: r.journeys_pct, where: 'link=' + enc(r.link),
    tip: [['Journeys riding it', f0(r.journeys)], ['Of them on a night service', f0(r.on_night_service)], ['Kind', r.kinds], ['Straight line', f0(r.km) + ' km'], ['Departures in the data, both ways', f0(r.departures_in_data)]]})),
    {source: 'links', field: 'journeys_pct', unit: ' %', fmt: f1, wide: true, solid: true});
});

/* ---------------------------------------------------------------- more views */
dash.draw('from-map', (el) => {
  const got = rowsOf(el, ['od', 'dest', 'basemap']); if (!got) return;
  const o = PAR().origin, by = new Map(got[0].filter((r) => r.origin === o).map((r) => [r.dest, r]));
  const far = [...by.values()].filter((r) => r.h_with != null).sort((a, b) => b.h_with - a.h_with).slice(0, 3).map((r) => r.dest);
  const spots = got[1].map((d) => {
    const r = by.get(d.dest);
    if (d.dest === o) return {lon: d.lon, lat: d.lat, value: null, label: o, hl: true, tip: [['The starting city', '']]};
    return {lon: d.lon, lat: d.lat, value: r ? r.h_with : null, label: d.dest, name: far.includes(d.dest), click: pick(d.dest),
      tip: r ? [['Door to door', days(r.h_with)], ['Without night trains', r.h_without == null ? 'not reached' : days(r.h_without)], ['Straight line', f0(r.km) + ' km'], ['Speed over it', f0(r.kmh) + ' km/h']] : [['Not reached', '']]};
  });
  drawMap(el, got[2], spots, null, 'Map of hours door to door from ' + o, {id: 'from', rmin: 3, rmax: 12});
});

function lineChart(el, series, o) {
  const W = Math.max(260, el.clientWidth), H = o.h || 220, m = {t: 10, r: o.r || 14, b: 34, l: o.l || 34};
  const svg = svgEl(W, H, o.label), all = series.flatMap((s) => s.points);
  const x = (o.time ? d3.scaleUtc() : d3.scaleLinear()).domain(d3.extent(all, (p) => p.x)).range([m.l, W - m.r]);
  const y = d3.scaleLinear().domain([0, o.ymax || d3.max(all, (p) => p.y)]).nice().range([H - m.b, m.t]);
  yAxis(svg, y, m.l, W - m.r, 4, o.yfmt);
  const ticks = o.time ? x.ticks(Math.max(2, Math.floor(W / 110))) : (o.xticks || x.ticks(6));
  for (const t of ticks) svg.append('text').attr('x', x(t)).attr('y', H - m.b + 15).attr('text-anchor', x(t) < m.l + 16 ? 'start' : x(t) > W - m.r - 16 ? 'end' : 'middle').text(o.xfmt(t));
  if (o.xlabel) svg.append('text').attr('x', (m.l + W - m.r) / 2).attr('y', H - 4).attr('text-anchor', 'middle').text(o.xlabel);
  const line = d3.line().x((p) => x(p.x)).y((p) => y(p.y));
  for (const s of series) svg.append('path').attr('d', line(s.points)).style('fill', 'none').style('stroke', s.color).style('stroke-width', 2).style('stroke-linejoin', 'round').style('stroke-linecap', 'round');
  const T = tipOf(el), cross = svg.append('line').attr('class', 'mp-axis-line').attr('y1', m.t).attr('y2', H - m.b).style('display', 'none');
  const xs = series[0].points.map((p) => p.x);
  svg.append('rect').attr('x', m.l).attr('y', m.t).attr('width', W - m.l - m.r).attr('height', H - m.t - m.b).style('fill', 'transparent')
    .on('pointermove', (e) => {
      const px = d3.pointer(e)[0], i = d3.leastIndex(xs, (v) => Math.abs(x(v) - px));
      cross.style('display', null).attr('x1', x(xs[i])).attr('x2', x(xs[i]));
      T.show(e, o.title(series[0].points[i]), series.map((s) => [s.name, o.vfmt(s.points[i].y), s.color]));
    }).on('pointerleave', () => { cross.style('display', 'none'); T.hide(); });
  el.replaceChildren(svg.node(), T.tip);
}

dash.draw('reach', (el) => {
  const got = rowsOf(el, ['reach']); if (!got) return;
  const o = PAR().origin, rows = got[0].filter((r) => r.origin === o).sort((a, b) => a.hours - b.hours);
  if (!rows.length) return;
  lineChart(el, [
    {name: 'With night trains', color: C[0], points: rows.map((r) => ({x: r.hours, y: r.capitals_with}))},
    {name: 'Without', color: C[1], points: rows.map((r) => ({x: r.hours, y: r.capitals_without}))},
  ], {label: 'Capitals reached from ' + o + ' within a number of hours', xfmt: (t) => t, xticks: [12, 24, 36, 48, 72, 96, 120], xlabel: 'hours door to door',
      title: (p) => 'Within ' + p.x + ' hours from ' + o, vfmt: (v) => v + ' capitals', ymax: 48});
});

dash.draw('access-rank', (el) => {
  const got = rowsOf(el, ['origins']); if (!got) return;
  const o = PAR().origin, rows = got[0].slice().sort((a, b) => a.median_h_with - b.median_h_with);
  bars(el, rows.map((r) => ({label: r.origin + (r.capital ? '' : ' *'), value: r.median_h_with, where: 'origin=' + enc(r.origin), hl: r.origin === o, click: pick(r.origin),
    tip: [['Median to the other capitals', days(r.median_h_with)], ['Mean', days(r.mean_h_with)], ['Within 24 h', r.within24_with + ' capitals'], ['Within 48 h', r.within48_with + ' capitals'],
          ['Median speed, straight line', f0(r.kmh_median) + ' km/h'], ['Changes per journey', f1(r.changes_mean)]]})),
    {source: 'origins', field: 'median_h_with', unit: ' h', fmt: f1});
});

dash.draw('speed', (el) => {
  const got = rowsOf(el, ['od']); if (!got) return;
  const o = PAR().origin, rows = got[0].filter((r) => r.origin === o && r.h_with != null);
  if (!rows.length) return;
  const W = Math.max(280, el.clientWidth), H = 280, m = {t: 10, r: 14, b: 36, l: 40};
  const svg = svgEl(W, H, 'Straight-line distance against hours door to door from ' + o);
  const x = d3.scaleLinear().domain([0, d3.max(rows, (r) => r.km)]).nice().range([m.l, W - m.r]);
  const y = d3.scaleLinear().domain([0, d3.max(rows, (r) => r.h_with)]).nice().range([H - m.b, m.t]);
  xAxis(svg, x, m.t, H - m.b, Math.max(3, Math.floor(W / 100)), d3.format(','));
  yAxis(svg, y, m.l, W - m.r, 5, (t) => t + ' h');
  svg.append('g').selectAll('circle').data(rows).join('circle').attr('cx', (r) => x(r.km)).attr('cy', (r) => y(r.h_with)).attr('r', 4).style('fill', C[0]).style('stroke', 'var(--color-panel)').style('stroke-width', 1.5);
  const slow = rows.slice().sort((a, b) => a.kmh - b.kmh).slice(0, 3), fast = rows.slice().sort((a, b) => b.kmh - a.kmh).slice(0, 2);
  for (const r of [...slow, ...fast]) {
    const right = x(r.km) < W - 90;
    svg.append('text').attr('class', 'is-strong').attr('x', x(r.km) + (right ? 7 : -7)).attr('y', y(r.h_with) + 4).attr('text-anchor', right ? 'start' : 'end').text(r.dest);
  }
  svg.append('text').attr('x', (m.l + W - m.r) / 2).attr('y', H - 4).attr('text-anchor', 'middle').text('km in a straight line');
  const T = tipOf(el), del = d3.Delaunay.from(rows, (r) => x(r.km), (r) => y(r.h_with));
  const ring = svg.append('circle').attr('r', 7).style('fill', 'none').style('stroke', 'var(--color-fg)').style('stroke-width', 1.5).style('display', 'none');
  svg.append('rect').attr('x', m.l).attr('y', m.t).attr('width', W - m.l - m.r).attr('height', H - m.t - m.b).style('fill', 'transparent')
    .on('pointermove', (e) => {
      const [px, py] = d3.pointer(e), r = rows[del.find(px, py)];
      ring.style('display', null).attr('cx', x(r.km)).attr('cy', y(r.h_with));
      T.show(e, o + ' → ' + r.dest, [['Straight line', f0(r.km) + ' km'], ['Door to door', days(r.h_with)], ['Speed over the straight line', f0(r.kmh) + ' km/h'], r.via ? ['Via', r.via.length > 60 ? r.via.slice(0, 58) + '…' : r.via] : null]);
    }).on('pointerleave', () => { ring.style('display', 'none'); T.hide(); });
  el.replaceChildren(svg.node(), T.tip);
});

function tableRows(name, source, cols, pickRows, key) {
  dash.draw(name, (tb) => {
    const d = dash.data(source); if (d.status !== 'ok') return;
    tb.replaceChildren(...pickRows(d.data).map((r) => {
      const tr = node('tr'); tr.dataset.key = key(r);
      for (const [f, cls, fmt] of cols) tr.append(node('td', cls || '', r[f] == null ? '–' : (fmt ? fmt(r[f]) : r[f])));
      return tr;
    }));
  });
}
tableRows('direction-table', 'direction', [['pair'], ['a_to_b_h', 'is-num', f1], ['b_to_a_h', 'is-num', f1], ['diff_h', 'is-num', f1], ['slower_way']], (rows) => rows.slice(0, 14), (r) => r.pair);
tableRows('weekday-table', 'weekday', [['ready'], ['tue_mean_h', 'is-num', f1], ['fri_mean_h', 'is-num', f1], ['sat_mean_h', 'is-num', f1], ['sun_mean_h', 'is-num', f1], ['spread_2h_plus', 'is-num'], ['most_sensitive']],
  (rows) => rows.filter((r) => r.origin === PAR().origin), (r) => [r.origin, r.ready].map(encodeURIComponent).join(','));
tableRows('network-table', 'network', [['fact'], ['value', 'is-num', f0]], (rows) => rows, (r) => r.fact);

function history(name, fields, label, vfmt) {
  dash.draw(name, (el) => {
    const got = rowsOf(el, ['history']); if (!got) return;
    const rows = got[0].filter((r) => fields.every(([f]) => r[f] != null)).map((r) => ({...r, t: new Date(r.build.replace(' ', 'T') + ':00Z')}));
    lineChart(el, fields.map(([f, nm], i) => ({name: nm, color: C[i], points: rows.map((r) => ({x: r.t, y: r[f], row: r}))})),
      {label, time: true, h: 190, l: 44, xfmt: d3.utcFormat('%-d.%-m.'), yfmt: d3.format('~s'), title: (p) => d3.utcFormat('%-d.%-m.%Y')(p.x) + ' · ' + p.row.commit, vfmt});
  });
}
history('hist-dep', [['departures', 'Departures']], 'Departures in the data, build by build', f0);
history('hist-places', [['places_reached', 'Places reached']], 'Places reached from Helsinki, build by build', f0);
history('hist-caps', [['capitals_with', 'With night trains'], ['capitals_without', 'Without']], 'Capitals reached from Helsinki, build by build', f0);
