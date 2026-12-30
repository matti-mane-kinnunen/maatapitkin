/* Maata pitkin, the visual analysis. Every element this file writes into is a data-draw element. */
const C = dash.colors, MUTED = 'var(--cds-chart-muted)', WAIT = C[0], HOTEL = C[1];
const f0 = (x) => d3.format(',')(Math.round(+x)), f1 = (x) => (+x).toFixed(1);
const node = (t, c, s) => { const e = document.createElement(t); if (c) e.className = c; if (s != null) e.textContent = s; return e; };

/* ---------------------------------------------------------------- worked out from the sources */
dash.calc('va_total', {inputs: ['budget'], title: 'Standing still, all capitals', description: 'Waiting at changes and hotel nights together, as a share of all door-to-door hours and in hours a journey, with and without night trains.',
  fn: (budget) => {
    const of = (mode) => { const r = budget.filter((x) => x.origin === 'All capitals' && x.mode === mode), s = r.filter((x) => x.kind === 'Waiting at changes' || x.kind === 'Hotel nights'); return {pct: 100 * d3.sum(s, (x) => +x.hours) / d3.sum(r, (x) => +x.hours), h: d3.sum(s, (x) => +x.hours_per_journey), all: d3.sum(r, (x) => +x.hours_per_journey)}; };
    const a = of('with night trains'), b = of('without night trains');
    return [{still_pct: a.pct, still_h: a.h, all_h: a.all, still_pct_without: b.pct, still_h_without: b.h}];
  }});
dash.calc('va_length', {inputs: ['od'], title: 'Standing still by length', description: 'Share of the hours spent waiting and in hotels, by the length of the journey with night trains allowed.',
  fn: (od) => [[0, 8], [8, 16], [16, 24], [24, 36], [36, 48], [48, 72], [72, 1e9]].map(([lo, hi]) => {
    const r = od.filter((x) => x.capital_origin && x.h_with != null && x.h_with >= lo && x.h_with < hi), all = d3.sum(r, (x) => +x.h_with);
    return {length: hi > 1e6 ? lo + ' h +' : lo + '–' + hi + ' h', from_h: lo, pairs: r.length, wait_pct: 100 * d3.sum(r, (x) => +x.w_wait) / all, hotel_pct: 100 * d3.sum(r, (x) => +x.w_hotel) / all};
  })});
dash.calc('va_range', {inputs: ['va_length'], title: 'Waiting share, lowest and highest', description: 'The lowest and highest share of waiting among the lengths from 8 hours up.',
  fn: (va_length) => { const r = va_length.filter((x) => x.from_h >= 8); return [{low: d3.min(r, (x) => x.wait_pct), high: d3.max(r, (x) => x.wait_pct)}]; }});
dash.calc('va_places', {inputs: ['places'], title: 'Where the still hours fall', description: 'Per place: hours of waits of an hour or more and of hotel nights, summed over all journeys between capitals, with the running share of the total.',
  fn: (places) => {
    const r = places.map((x) => ({place: x.place, lat: +x.lat, lon: +x.lon, wait_h: +x.long_wait_hours || 0, hotel_h: +x.hotel_hours || 0})).map((x) => ({...x, still_h: x.wait_h + x.hotel_h})).filter((x) => x.still_h > 0).sort((a, b) => b.still_h - a.still_h);
    const all = d3.sum(r, (x) => x.still_h); let sum = 0;
    return r.map((x) => { sum += x.still_h; return {...x, running_pct: 100 * sum / all}; });
  }});
dash.calc('va_half', {inputs: ['va_places'], title: 'Places that hold half', description: 'How many places, largest first, it takes to reach half of the still hours, and how many there are in all.',
  fn: (va_places) => [{places: va_places.findIndex((x) => x.running_pct >= 50) + 1, all_places: va_places.length}]});
dash.calc('va_cities', {inputs: ['budget'], title: 'Standing still by starting city', description: 'Waiting and hotel nights as a share of all door-to-door hours, per starting city, night trains allowed, lowest first.',
  fn: (budget) => {
    const by = d3.group(budget.filter((x) => x.mode === 'with night trains' && x.origin !== 'All capitals'), (x) => x.origin);
    return [...by].map(([origin, r]) => { const of = (k) => +(r.find((x) => x.kind === k) || {share_pct: 0}).share_pct; return {origin, wait_pct: of('Waiting at changes'), hotel_pct: of('Hotel nights')}; })
      .map((x) => ({...x, still_pct: x.wait_pct + x.hotel_pct})).sort((a, b) => a.still_pct - b.still_pct);
  }});
dash.calc('va_worst', {inputs: ['va_cities'], title: 'Standing still most', description: 'The starting city with the highest share.', fn: (va_cities) => va_cities.slice(-1)});
dash.calc('va_more', {inputs: ['whatif'], title: 'More departures', description: 'Thin connections run again with more departures: hours of earlier arrival over all pairs of capitals, largest first.',
  fn: (whatif) => whatif.filter((x) => x.group === 'More departures').sort((a, b) => b.effect_h - a.effect_h)});

/* ---------------------------------------------------------------- numbers in the text: each reads its own marks */
dash.draw('v', (el) => {
  const d = dash.data(el.dataset.source), rows = d.status === 'ok' && d.data ? d.data : [];
  let row = rows[+el.dataset.row || 0];
  if (el.dataset.where) { const [k, v] = el.dataset.where.split('='); row = rows.find((r) => String(r[k]) === v); }
  const x = row && row[el.dataset.field], k = el.dataset.fmt;
  el.textContent = x == null ? '—' : k === '0' ? f0(x) : k === '1' ? f1(x) : x;
});
dash.onData(() => { for (const [c, v] of [['is-wait', WAIT], ['is-hotel', HOTEL]]) for (const e of document.querySelectorAll('.va-sw.' + c)) e.style.background = v; });

/* a chart: name, the sources it reads, and fn(svg, W, H, rows…) which returns the points a pointer can find */
function chart(name, ids, label, fn) {
  dash.draw(name, (el) => {
    const got = ids.map((id) => dash.data(id));
    if (got.some((d) => d.status === 'loading')) return;
    el.classList.remove('dash-skeleton');
    if (got.some((d) => d.status !== 'ok')) { el.replaceChildren(node('p', 'va-msg', 'This chart could not be loaded.')); return; }
    const W = Math.max(260, el.clientWidth), H = el.clientHeight;
    const svg = d3.create('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('role', 'img').attr('aria-label', label);
    const tip = node('div', 'va-tip'); tip.hidden = true;
    el.replaceChildren(svg.node(), tip);
    const at = fn(svg, W, H, ...got.map((d) => d.data));
    svg.on('pointermove pointerdown', (e) => {
      const [px, py] = d3.pointer(e), t = at.find((q) => (q.r ? Math.hypot(q.x - px, q.y - py) <= q.r : px >= q.x && px <= q.x + q.w && py >= q.y && py <= q.y + q.h));
      if (!t) { tip.hidden = true; return; }
      tip.replaceChildren(node('div', 'va-tip-title', t.title), ...t.rows.map(([k, v]) => { const r = node('div', 'va-tip-row'); r.append(node('span', '', k), node('span', '', v)); return r; }));
      tip.hidden = false;
      tip.style.left = Math.max(0, px + 14 + tip.offsetWidth > W ? px - 14 - tip.offsetWidth : px + 14) + 'px';
      tip.style.top = Math.max(0, Math.min(H - tip.offsetHeight, py + 12)) + 'px';
    }).on('pointerleave', () => { tip.hidden = true; });
  });
}
const text = (g, x, y, s, cls, anchor) => g.append('text').attr('x', x).attr('y', y).attr('class', cls || '').attr('text-anchor', anchor || 'start').text(s);
const box = (g, x, y, w, h, fill, op) => g.append('rect').attr('x', x).attr('y', y).attr('width', Math.max(0, w)).attr('height', Math.max(0, h)).attr('rx', 3).style('fill', fill).style('opacity', op == null ? 1 : op);

chart('strip', ['budget'], 'The hours of the average journey: moving, waiting at changes and in hotels', (svg, W, H, budget) => {
  const of = (k) => +budget.find((r) => r.origin === 'All capitals' && r.mode === 'with night trains' && r.kind === k).hours_per_journey;
  const moving = ['Day trains', 'Night trains', 'Ferries', 'Buses'], parts = [['Moving', d3.sum(moving, of), MUTED, moving.map((k) => [k, f1(of(k)) + ' h'])], ['Waiting', of('Waiting at changes'), WAIT], ['Hotel', of('Hotel nights'), HOTEL]];
  const x = d3.scaleLinear().domain([0, d3.sum(parts, (p) => p[1])]).range([0, W]); let a = 0;
  return parts.map(([k, v, c, more], i) => {
    const x0 = x(a), w = x(v) - 2; a += v;
    box(svg, x0, 26, w, 42, c);
    text(svg, i === 2 ? W : x0, 16, k, i ? 'is-strong' : '', i === 2 ? 'end' : 'start'); text(svg, i === 2 ? W : x0, 86, f1(v) + ' h', 'is-strong', i === 2 ? 'end' : 'start');
    return {x: x0, y: 0, w, h: H, title: k, rows: more || [['Hours a journey', f1(v)]]};
  });
});

chart('length', ['va_length'], 'Share of the hours spent waiting and in hotels, by length of journey', (svg, W, H, rows) => {
  const m = {t: 20, b: 26, l: 42, r: 0}, x = d3.scaleBand().domain(rows.map((r) => r.length)).range([m.l, W - m.r]).padding(0.28);
  const y = d3.scaleLinear().domain([0, d3.max(rows, (r) => r.wait_pct + r.hotel_pct)]).nice().range([H - m.b, m.t]);
  for (const t of y.ticks(4)) { svg.append('line').attr('class', 'va-line').attr('x1', m.l).attr('x2', W).attr('y1', y(t)).attr('y2', y(t)); text(svg, m.l - 6, y(t) + 4, t + ' %', '', 'end'); }
  return rows.map((r) => {
    const x0 = x(r.length), w = x.bandwidth(), a = y(r.wait_pct), b = y(r.wait_pct + r.hotel_pct), mid = x0 + w / 2;
    box(svg, x0, a, w, y(0) - a, WAIT); box(svg, x0, b, w, a - b - 2, HOTEL);
    text(svg, mid, b - 6, f0(r.wait_pct + r.hotel_pct) + (w > 34 ? ' %' : ''), 'is-strong', 'middle');
    text(svg, mid, H - 8, w < 44 ? r.from_h + ' h+' : r.length, '', 'middle');
    return {x: x0, y: m.t, w, h: H - m.t, title: 'Journeys of ' + r.length, rows: [['Waiting', f1(r.wait_pct) + ' %'], ['Hotel nights', f1(r.hotel_pct) + ' %'], ['Pairs of capitals', f0(r.pairs)]]};
  });
});

chart('nights', ['budget'], 'Hours a journey spent waiting and in hotels, without and with night trains', (svg, W, H, budget) => {
  const of = (mode, k) => +budget.find((r) => r.origin === 'All capitals' && r.mode === mode && r.kind === k).hours_per_journey;
  const rows = ['without night trains', 'with night trains'].map((mode) => ({mode, w: of(mode, 'Waiting at changes'), h: of(mode, 'Hotel nights')}));
  const x = d3.scaleLinear().domain([0, d3.max(rows, (r) => r.w + r.h)]).range([0, W - 58]);
  return rows.map((r, i) => {
    const y = i * 88, a = x(r.w), b = x(r.h);
    text(svg, 0, y + 14, r.mode[0].toUpperCase() + r.mode.slice(1));
    box(svg, 0, y + 24, a - 2, 28, WAIT); box(svg, a, y + 24, b, 28, HOTEL);
    text(svg, 0, y + 68, f1(r.w) + ' h', 'is-strong'); text(svg, a, y + 68, f1(r.h) + ' h', 'is-strong'); text(svg, a + b + 8, y + 42, f1(r.w + r.h) + ' h', 'is-strong');
    return {x: 0, y, w: W, h: 76, title: r.mode, rows: [['Waiting at changes', f1(r.w) + ' h'], ['Hotel nights', f1(r.h) + ' h']]};
  });
});

const placeRows = (r) => [['Waits of 1 h or more', f0(r.wait_h) + ' h'], ['Hotel nights', f0(r.hotel_h) + ' h'], ['With all larger places', f0(r.running_pct) + ' %']];
chart('places', ['va_places'], 'The places that hold half of the hours spent standing still', (svg, W, H, all) => {
  const rows = all.slice(0, all.findIndex((r) => r.running_pct >= 50) + 1), rh = H / rows.length, l = 84, x = d3.scaleLinear().domain([0, rows[0].still_h]).range([0, W - l - 50]);
  return rows.map((r, i) => {
    const y = i * rh, h = Math.min(18, rh - 8), a = x(r.wait_h), b = x(r.hotel_h);
    text(svg, l - 8, y + rh / 2 + 4, r.place, '', 'end'); box(svg, l, y + (rh - h) / 2, a - (a > 3 ? 2 : 0), h, WAIT); box(svg, l + a, y + (rh - h) / 2, b, h, HOTEL);
    text(svg, l + a + b + 6, y + rh / 2 + 4, f0(r.still_h) + ' h', 'is-strong');
    return {x: 0, y, w: W, h: rh, title: r.place, rows: placeRows(r)};
  });
});

chart('map', ['va_places', 'basemap'], 'Map of the places where journeys stand still, sized by hours', (svg, W, H, rows, base) => {
  const proj = d3.geoAzimuthalEqualArea().rotate([-10, -50]).clipAngle(70).fitExtent([[20, 20], [W - 20, H - 20]], {type: 'MultiPoint', coordinates: rows.map((r) => [r.lon, r.lat])});
  const land = base.map((r) => ({type: 'Feature', geometry: typeof r.geometry === 'string' ? JSON.parse(r.geometry) : r.geometry}));
  const id = 'va-clip-' + Math.round(W); svg.append('clipPath').attr('id', id).append('rect').attr('width', W).attr('height', H);
  svg.append('g').attr('clip-path', `url(#${id})`).selectAll('path').data(land).join('path').attr('class', 'va-land').attr('d', d3.geoPath(proj));
  const rad = d3.scaleSqrt().domain([0, rows[0].still_h]).range([0, W < 420 ? 17 : 22]), half = rows.findIndex((r) => r.running_pct >= 50);
  const at = rows.map((r, i) => { const [x, y] = proj([r.lon, r.lat]), c = r.hotel_h > r.wait_h ? HOTEL : WAIT, q = Math.max(1.5, rad(r.still_h));
    svg.append('circle').attr('cx', x).attr('cy', y).attr('r', q).style('fill', c).style('fill-opacity', i <= half ? 0.75 : 0.35).style('stroke', 'var(--color-panel)');
    return {x, y, q, r: Math.max(9, q), place: r.place, title: r.place, rows: placeRows(r)}; });
  const taken = at.slice(0, half + 1).map((p) => [p.x - p.q * 0.8, p.y - p.q * 0.8, p.x + p.q * 0.8, p.y + p.q * 0.8]);
  for (const p of at.slice(0, half + 1)) {
    const w = p.place.length * 6.8 + 4;
    for (const [x0, dy] of [[p.x + p.q + 3, 0], [p.x - p.q - 3 - w, 0], [p.x - w / 2, -p.q - 9], [p.x - w / 2, p.q + 9]]) {
      const b = [x0, p.y + dy - 7, x0 + w, p.y + dy + 7];
      if (b[0] < 2 || b[2] > W - 2 || taken.some((t) => b[0] < t[2] && b[2] > t[0] && b[1] < t[3] && b[3] > t[1])) continue;
      taken.push(b); text(svg, x0 + w / 2, p.y + dy + 4, p.place, 'is-strong is-halo', 'middle'); break;
    }
  }
  return at.slice().sort((a, b) => a.r - b.r);
});

chart('cities', ['va_cities', 'va_total'], 'Starting cities by the share of the time spent standing still', (svg, W, H, rows, total) => {
  const R = W < 520 ? 4 : 6, base = H - 46, x = d3.scaleLinear().domain([Math.floor(rows[0].still_pct / 5) * 5, Math.ceil(rows[rows.length - 1].still_pct / 5) * 5]).range([14, W - 14]);
  for (const t of x.ticks(W < 520 ? 4 : 7)) { svg.append('line').attr('class', 'va-line').attr('x1', x(t)).attr('x2', x(t)).attr('y1', 24).attr('y2', base + 8); text(svg, x(t), base + 24, t + ' %', '', 'middle'); }
  text(svg, W / 2, H - 5, 'share of the time standing still', '', 'middle');
  const avg = total[0].still_pct;
  svg.append('line').attr('class', 'va-ref').attr('x1', x(avg)).attr('x2', x(avg)).attr('y1', 18).attr('y2', base + 8); text(svg, x(avg) + 6, 16, 'all capitals ' + f0(avg) + ' %', 'is-strong is-halo');
  const put = [];
  for (const r of rows) { let y = base - R; const cx = x(r.still_pct); while (put.some((p) => Math.hypot(p.x - cx, p.y - y) < 2 * R + 1)) y -= 1; put.push({x: cx, y, r: 11, d: r, title: r.origin, rows: [['Standing still', f1(r.still_pct) + ' %'], ['Waiting', f1(r.wait_pct) + ' %'], ['Hotel nights', f1(r.hotel_pct) + ' %']]}); }
  for (const p of put) svg.append('circle').attr('cx', p.x).attr('cy', p.y).attr('r', R).style('fill', p.d.hotel_pct > p.d.wait_pct ? HOTEL : WAIT);
  // names: the ends and Helsinki, stacked above their dots with a thin line
  const n = rows.length, name = new Set([0, n - 1, n - 2, n - 3, n - 5, ...(W < 520 ? [] : [n - 7, n - 9]), rows.findIndex((r) => r.origin === 'Helsinki')]), taken = [];
  for (const i of [...name].filter((q) => q >= 0).sort((a, b) => a - b)) {
    const p = put[i], s = p.d.origin, w = s.length * 6.8 + 4, cx = Math.min(W - w / 2, Math.max(w / 2, p.x));
    let y = d3.min(put.filter((q) => Math.abs(q.x - cx) < w / 2 + R), (q) => q.y) - R - 8;
    while (taken.some((t) => Math.abs(t[0] - cx) < (t[2] + w) / 2 && Math.abs(t[1] - y) < 15)) y -= 3;
    taken.push([cx, y, w]);
    svg.append('line').attr('x1', p.x).attr('x2', p.x).attr('y1', y + 3).attr('y2', p.y - R).style('stroke', 'var(--cds-chart-axis)');
    text(svg, cx, y, s, 'is-strong is-halo', 'middle');
  }
  text(svg, 0, 16, W < 520 ? '' : 'Blue: mostly waiting. Orange: mostly hotel nights.');
  return put;
});

chart('more', ['va_more'], 'Hours saved by more departures on thin connections', (svg, W, H, all) => {
  const rows = all.slice(0, 8), rh = H / rows.length, x = d3.scaleLinear().domain([0, rows[0].effect_h]).range([0, W - 66]);
  return rows.map((r, i) => {
    const y = i * rh, w = Math.max(2, x(r.effect_h));
    text(svg, 0, y + 13, r.label, i < 2 ? 'is-strong' : ''); box(svg, 0, y + 19, w, 13, C[2]); text(svg, w + 7, y + 30, f0(r.effect_h) + ' h', 'is-strong');
    return {x: 0, y, w: W, h: rh, title: r.label, rows: [['Pairs 30 min or more closer', f0(r.pairs30)], [r.assumed, '']]};
  });
});

dash.draw('city-table', (tb) => {
  const d = dash.data('va_cities'); if (d.status !== 'ok') return;
  tb.replaceChildren(...d.data.map((r) => { const tr = node('tr'); tr.dataset.key = r.origin; tr.append(node('td', '', r.origin), ...['still_pct', 'wait_pct', 'hotel_pct'].map((f) => node('td', 'is-num', f1(r[f])))); return tr; }));
});
window.addEventListener('beforeprint', () => { for (const d of document.querySelectorAll('.va details')) d.open = true; });
