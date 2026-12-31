/* Maata pitkin, the visual analysis, second take. Every element this file writes into is a data-draw element. */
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

dash.calc('va_hotel_led', {inputs: ['va_cities'], title: 'Cities where hotels outweigh waiting', description: 'How many starting cities spend more of the time in hotels than waiting at changes, and how many there are.',
  fn: (va_cities) => [{cities: va_cities.filter((x) => x.hotel_pct > x.wait_pct).length, all_cities: va_cities.length}]});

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


const line = (g, x1, y1, x2, y2, cls) => g.append('line').attr('class', cls).attr('x1', x1).attr('y1', y1).attr('x2', x2).attr('y2', y2);
const dot = (g, x, y, r, fill, op) => g.append('circle').attr('cx', x).attr('cy', y).attr('r', r).style('fill', fill).style('fill-opacity', op == null ? 1 : op).style('stroke', 'var(--color-bg)');
/* puts names beside their points where there is room, first come first served */
function names(svg, W, H, pts, taken) {
  for (const p of pts) {
    const w = p.name.length * 6.8 + 4, q = p.q;
    for (const [x0, dy] of [[p.x + q + 3, 0], [p.x - q - 3 - w, 0], [p.x - w / 2, -q - 9], [p.x - w / 2, q + 9]]) {
      const b = [x0, p.y + dy - 7, x0 + w, p.y + dy + 7];
      if (b[0] < 2 || b[2] > W - 2 || b[1] < 2 || b[3] > H - 2 || taken.some((t) => b[0] < t[2] && b[2] > t[0] && b[1] < t[3] && b[3] > t[1])) continue;
      taken.push(b); text(svg, x0 + w / 2, p.y + dy + 4, p.name, 'is-strong is-halo', 'middle'); break;
    }
  }
}
function europe(svg, W, H, base, points, id) {
  const proj = d3.geoAzimuthalEqualArea().rotate([-10, -50]).clipAngle(70).fitExtent([[26, 26], [W - 26, H - 26]], {type: 'MultiPoint', coordinates: points});
  const land = base.map((r) => ({type: 'Feature', geometry: typeof r.geometry === 'string' ? JSON.parse(r.geometry) : r.geometry}));
  svg.append('clipPath').attr('id', id).append('rect').attr('width', W).attr('height', H);
  svg.append('g').attr('clip-path', `url(#${id})`).selectAll('path').data(land).join('path').attr('class', 'va-land').attr('d', d3.geoPath(proj));
  return proj;
}

chart('hundred', ['budget'], 'A hundred squares, one for each hour in a hundred: waiting at changes, in hotels and moving', (svg, W, H, budget) => {
  const pct = (k) => +budget.find((r) => r.origin === 'All capitals' && r.mode === 'with night trains' && r.kind === k).share_pct;
  const h = pct('Hotel nights'), w = pct('Waiting at changes'), still = Math.round(h + w), wait = still - Math.round(h);
  const cols = W < 520 ? 10 : 20, s = Math.min(W / cols, H / (100 / cols));
  return d3.range(100).map((i) => {
    const kind = i < wait ? 0 : i < still ? 1 : 2, x = (i % cols) * s, y = Math.floor(i / cols) * s;
    box(svg, x, y, s - 4, s - 4, [WAIT, HOTEL, MUTED][kind], kind === 2 ? 0.55 : 1);
    return {x, y, w: s, h: s, title: ['Waiting at changes', 'Hotel nights', 'Moving'][kind], rows: [['Share of the time', f1([w, h, 100 - w - h][kind]) + ' %']]};
  });
});

const placeRows = (r) => [['Waits of 1 h or more', f0(r.wait_h) + ' h'], ['Hotel nights', f0(r.hotel_h) + ' h'], ['With all larger places', f0(r.running_pct) + ' %']];
chart('map', ['va_places', 'basemap'], 'Map of the places where journeys stand still: each a pie of waiting and hotel nights, sized by hours', (svg, W, H, rows, base) => {
  const proj = europe(svg, W, H, base, rows.map((r) => [r.lon, r.lat]), 'va-clip-map'), half = rows.findIndex((r) => r.running_pct >= 50);
  const rad = d3.scaleSqrt().domain([0, rows[0].still_h]).range([0, W < 520 ? 17 : 32]), pie = d3.pie().sort(null), arc = d3.arc().innerRadius(0);
  const at = rows.map((r, i) => {
    const [x, y] = proj([r.lon, r.lat]), q = Math.max(1.5, rad(r.still_h)), g = svg.append('g').attr('transform', `translate(${x},${y})`).style('opacity', i <= half ? 0.9 : 0.45);
    pie([r.wait_h, r.hotel_h]).forEach((a, k) => { if (a.value) g.append('path').attr('d', arc.outerRadius(q)(a)).style('fill', k ? HOTEL : WAIT); });
    g.append('circle').attr('r', q).style('fill', 'none').style('stroke', 'var(--color-panel)');
    return {x, y, q, r: Math.max(9, q), name: r.place, title: r.place, rows: placeRows(r)};
  });
  const top = at.slice(0, half + 1);
  names(svg, W, H, top, top.map((p) => [p.x - p.q * 0.8, p.y - p.q * 0.8, p.x + p.q * 0.8, p.y + p.q * 0.8]));
  return at.slice().sort((a, b) => a.r - b.r);
});

chart('pile', ['va_places'], 'Running share of the still hours, places added from the largest down', (svg, W, H, rows) => {
  const m = {t: 14, b: 40, l: 46, r: 10}, half = rows.findIndex((r) => r.running_pct >= 50);
  const x = d3.scaleLinear().domain([0, rows.length]).range([m.l, W - m.r]), y = d3.scaleLinear().domain([0, 100]).range([H - m.b, m.t]);
  for (const t of [0, 25, 50, 75, 100]) { line(svg, m.l, y(t), W - m.r, y(t), 'va-line'); text(svg, m.l - 6, y(t) + 4, t + ' %', '', 'end'); }
  for (const t of x.ticks(W < 520 ? 4 : 6)) text(svg, x(t), H - 22, t, '', 'middle');
  text(svg, (m.l + W) / 2, H - 4, 'places, largest first', '', 'middle');
  svg.append('path').attr('class', 'va-curve').attr('d', d3.line((p) => x(p[0]), (p) => y(p[1]))([[0, 0], ...rows.map((r, i) => [i + 1, r.running_pct])]));
  const hx = x(half + 1), hy = y(rows[half].running_pct);
  line(svg, hx, hy, hx, H - m.b, 'va-ref'); dot(svg, hx, hy, 6, 'var(--color-fg)');
  text(svg, hx + 12, hy + 18, (half + 1) + ' places, ' + f0(rows[half].running_pct) + ' %', 'is-strong is-halo');
  return rows.map((r, i) => ({x: x(i + 0.5), y: 0, w: x(1) - x(0), h: H, title: (i + 1) + '. ' + r.place, rows: placeRows(r)}));
});

chart('plane', ['va_cities'], 'Starting cities by share of the time waiting at changes and share in hotels', (svg, W, H, rows) => {
  const m = {t: 24, b: 42, l: 46, r: 14}, R = W < 520 ? 4.5 : 6, up = (k) => Math.ceil(d3.max(rows, (r) => r[k]) / 5) * 5;
  const x = d3.scaleLinear().domain([Math.floor(d3.min(rows, (r) => r.wait_pct) / 5) * 5, up('wait_pct')]).range([m.l, W - m.r]), y = d3.scaleLinear().domain([0, up('hotel_pct')]).range([H - m.b, m.t]);
  for (const t of y.ticks(6)) { line(svg, m.l, y(t), W - m.r, y(t), 'va-line'); text(svg, m.l - 6, y(t) + 4, t + ' %', '', 'end'); }
  for (const t of x.ticks(5)) { line(svg, x(t), m.t, x(t), H - m.b, 'va-line'); text(svg, Math.min(x(t), W - 14), H - 24, t + ' %', '', 'middle'); }
  text(svg, (m.l + W) / 2, H - 5, 'waiting at changes', '', 'middle'); text(svg, 0, 12, 'in hotels');
  const lo = x.domain()[0], end = Math.min(x.domain()[1], y.domain()[1]); line(svg, x(lo), y(lo), x(end), y(end), 'va-ref');
  text(svg, x(end) - 12, y(end) - 2, 'as much of each', 'is-halo', 'end');
  const pts = rows.map((r) => ({x: x(r.wait_pct), y: y(r.hotel_pct), q: R, r: 11, name: r.origin, still: r.still_pct, title: r.origin, c: r.hotel_pct > r.wait_pct ? HOTEL : WAIT,
    rows: [['Standing still', f1(r.still_pct) + ' %'], ['Waiting', f1(r.wait_pct) + ' %'], ['Hotel nights', f1(r.hotel_pct) + ' %']]}));
  for (const p of pts) dot(svg, p.x, p.y, R, p.c, 0.85);
  const want = [pts.find((p) => p.name === 'Helsinki'), pts[0], ...d3.sort(pts, (p) => -p.still).slice(0, W < 520 ? 7 : 12)].filter(Boolean);
  names(svg, W, H, [...new Set(want)], pts.map((p) => [p.x - R, p.y - R, p.x + R, p.y + R]));
  return pts;
});

chart('length', ['va_length'], 'Two lines: the share of the hours spent waiting and in hotels, by length of journey', (svg, W, H, rows) => {
  const narrow = W < 520, m = {t: 24, b: 28, l: 42, r: narrow ? 16 : 118}, x = d3.scalePoint().domain(rows.map((r) => r.length)).range([m.l + 20, W - m.r]);
  const y = d3.scaleLinear().domain([0, d3.max(rows, (r) => Math.max(r.wait_pct, r.hotel_pct))]).nice().range([H - m.b, m.t]), z = rows[rows.length - 1];
  for (const t of y.ticks(4)) { line(svg, m.l, y(t), W - m.r, y(t), 'va-line'); text(svg, m.l - 6, y(t) + 4, t + ' %', '', 'end'); }
  for (const r of rows) text(svg, x(r.length), H - 6, narrow ? r.from_h + '+' : r.length, '', 'middle');
  for (const [k, c, s, dy] of [['wait_pct', WAIT, 'waiting', -3], ['hotel_pct', HOTEL, 'hotel nights', 11]]) {
    svg.append('path').attr('d', d3.line((r) => x(r.length), (r) => y(r[k]))(rows)).style('fill', 'none').style('stroke', c).style('stroke-width', 3);
    for (const r of rows) dot(svg, x(r.length), y(r[k]), 5, c);
    if (!narrow) text(svg, W - m.r + 12, y(z[k]) + dy, s + ' ' + f0(z[k]) + ' %', 'is-strong');
  }
  return rows.map((r) => ({x: x(r.length) - x.step() / 2, y: 0, w: x.step(), h: H, title: 'Journeys of ' + r.length, rows: [['Waiting', f1(r.wait_pct) + ' %'], ['Hotel nights', f1(r.hotel_pct) + ' %'], ['Together', f1(r.wait_pct + r.hotel_pct) + ' %'], ['Pairs of capitals', f0(r.pairs)]]}));
});

chart('slope', ['budget'], 'Hours a journey in hotels and waiting: without night trains on the left, with them on the right', (svg, W, H, budget) => {
  const of = (mode, k) => +budget.find((r) => r.origin === 'All capitals' && r.mode === mode && r.kind === k).hours_per_journey;
  const s = [['Hotel nights', HOTEL], ['Waiting at changes', WAIT]].map(([k, c]) => ({k, c, a: of('without night trains', k), b: of('with night trains', k)}));
  const l = 64, r = W - 64, y = d3.scaleLinear().domain([0, d3.max(s, (q) => Math.max(q.a, q.b))]).range([H - 14, 48]);
  text(svg, l, 16, 'without night trains', '', 'middle'); text(svg, r, 16, 'with night trains', '', 'middle');
  line(svg, l, 28, l, H - 14, 'va-line'); line(svg, r, 28, r, H - 14, 'va-line');
  for (const q of s) {
    svg.append('line').attr('x1', l).attr('x2', r).attr('y1', y(q.a)).attr('y2', y(q.b)).style('stroke', q.c).style('stroke-width', 4);
    dot(svg, l, y(q.a), 7, q.c); dot(svg, r, y(q.b), 7, q.c);
    text(svg, l - 14, y(q.a) + 4, f1(q.a) + ' h', 'is-strong', 'end'); text(svg, r + 14, y(q.b) + 4, f1(q.b) + ' h', 'is-strong');
  }
  const rows = s.map((q) => [q.k, f1(q.a) + ' → ' + f1(q.b) + ' h']);
  return [{x: 0, y: 0, w: W, h: H, title: 'Hours a journey, without → with', rows}];
});

chart('cure', ['va_more', 'basemap'], 'Map of the connections where more departures would save most, numbered by hours saved', (svg, W, H, all, base) => {
  const rows = all.slice(0, 8), GREEN = C[2], a = (r) => [+r.a_lon, +r.a_lat], b = (r) => [+r.b_lon, +r.b_lat];
  const proj = europe(svg, W, H, base, rows.flatMap((r) => [a(r), b(r)]), 'va-clip-cure'), sw = d3.scaleLinear().domain([0, rows[0].effect_h]).range([1.5, 12]);
  const taken = [], ends = new Map();
  for (const r of rows) {
    svg.append('path').attr('d', d3.geoPath(proj)({type: 'LineString', coordinates: [a(r), b(r)]})).style('fill', 'none').style('stroke', GREEN).style('stroke-opacity', 0.75).style('stroke-width', sw(r.effect_h)).style('stroke-linecap', 'round');
    ends.set(r.a, proj(a(r))); ends.set(r.b, proj(b(r)));
  }
  const out = rows.map((r, i) => {
    const p = ends.get(r.a), q = ends.get(r.b), x = (p[0] + q[0]) / 2, y = (p[1] + q[1]) / 2;
    svg.append('circle').attr('cx', x).attr('cy', y).attr('r', 9).style('fill', 'var(--color-bg)').style('stroke', GREEN).style('stroke-width', 1.5);
    text(svg, x, y + 4, i + 1, 'is-strong', 'middle'); taken.push([x - 10, y - 10, x + 10, y + 10]);
    return {x, y, r: 16, title: r.label, rows: [['Hours saved', f0(r.effect_h) + ' h'], ['Pairs 30 min or more closer', f0(r.pairs30)], [r.assumed || '', '']]};
  });
  const pts = [...ends].map(([name, [x, y]]) => ({name, x, y, q: 3.5}));
  for (const p of pts) { dot(svg, p.x, p.y, 3.5, 'var(--color-fg)'); taken.push([p.x - 4, p.y - 4, p.x + 4, p.y + 4]); }
  names(svg, W, H, pts, taken);
  return out;
});

function table(name, id, cells) {
  dash.draw(name, (tb) => {
    const d = dash.data(id); if (d.status !== 'ok') return;
    tb.replaceChildren(...cells(d.data).map(([k, ...c]) => { const tr = node('tr'); tr.dataset.key = k; tr.append(...c.map(([cls, s]) => node('td', cls, s))); return tr; }));
  });
}
table('cure-rows', 'va_more', (d) => d.slice(0, 8).map((r, i) => [r.label, ['va-rank', i + 1], ['', r.label], ['is-num', f0(r.effect_h)], ['is-num', f0(r.pairs30)]]));
table('city-table', 'va_cities', (d) => d.map((r) => [r.origin, ['', r.origin], ...['still_pct', 'wait_pct', 'hotel_pct'].map((f) => ['is-num', f1(r[f])])]));
table('place-table', 'va_places', (d) => d.map((r) => [r.place, ['', r.place], ...['still_h', 'wait_h', 'hotel_h'].map((f) => ['is-num', f0(r[f])])]));
window.addEventListener('beforeprint', () => { for (const d of document.querySelectorAll('.va details')) d.open = true; });
