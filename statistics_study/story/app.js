/* Maata pitkin, the scroll story: one stage that stays in view and changes with the chapter.
   Every element this file writes into is a data-draw element. */
const C = dash.colors, MUTED = 'var(--cds-chart-muted)';
const NIGHT = C[0], LEAN = C[1], ADDED = C[2];
const CALM = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const origin = () => dash.params().origin || 'Helsinki';
const f0 = (x) => d3.format(',')(Math.round(+x)), f1 = (x) => (x == null ? '–' : (+x).toFixed(1));
const node = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const enc = (s) => String(s).replace(/[%&=]/g, (c) => encodeURIComponent(c));

/* ---------------------------------------------------------------- worked out from the sources */
dash.calc('story_pairs', {inputs: ['od'], title: 'The dots', description: 'Pairs of capitals reached both with and without night trains, and their median hours door to door.',
  fn: (od) => {
    const r = od.filter((x) => x.capital_origin && x.saved_h != null);
    return [{pairs: r.length, median_without: d3.median(r, (x) => +x.h_without), median_with: d3.median(r, (x) => +x.h_with)}];
  }});
dash.calc('story_short', {inputs: ['length'], title: 'Journeys under 16 hours', description: 'Pairs whose journey without night trains takes under 16 hours, and how many of them night trains shorten by 30 minutes or more.',
  fn: (length) => { const r = length.filter((x) => +x.from_h < 16); return [{pairs: d3.sum(r, (x) => +x.pairs), helped: d3.sum(r, (x) => +x.helped)}]; }});
dash.calc('story_most', {inputs: ['origins'], title: 'Capitals that gain most', description: 'Capitals by the mean hours night trains save on journeys from them, largest first.',
  fn: (origins) => origins.filter((x) => x.capital && x.saved_mean_h != null).sort((a, b) => b.saved_mean_h - a.saved_mean_h).map((x) => ({origin: x.origin, saved_mean_h: x.saved_mean_h}))});
dash.calc('story_lean', {inputs: ['whatif'], title: 'Connections taken out', description: 'The forty most-ridden connections, each taken out in turn: hours of later arrival over all pairs, largest first.',
  fn: (whatif) => whatif.filter((x) => x.group === 'Connection removed').sort((a, b) => b.effect_h - a.effect_h)});
dash.calc('story_links', {inputs: ['whatif'], title: 'Direct links put in', description: 'Assumed direct links the data lacks: hours of earlier arrival over all pairs, largest first.',
  fn: (whatif) => whatif.filter((x) => x.group === 'New direct link').sort((a, b) => b.effect_h - a.effect_h)});
dash.calc('story_named', {inputs: ['whatif'], title: 'Named what-ifs', description: 'Six named projects and wishes put into the router: hours of earlier arrival over all pairs, largest first.',
  fn: (whatif) => whatif.filter((x) => x.group === 'Named what-if').sort((a, b) => b.effect_h - a.effect_h)});

/* ---------------------------------------------------------------- numbers in the text: each reads its own marks */
dash.draw('v', (el) => {
  const d = dash.data(el.dataset.source), rows = d.status === 'ok' && d.data ? d.data : [];
  let row;
  if (el.dataset.where) {
    const want = el.dataset.where.split('&').map((s) => s.split('=').map(decodeURIComponent));
    row = rows.find((r) => want.every(([k, v]) => String(r[k]) === v));
  } else row = rows[+el.dataset.row || 0];
  const x = row && row[el.dataset.field], k = el.dataset.fmt;
  el.textContent = x == null ? '—' : k === '0' ? f0(x) : k === '1' ? f1(x) : x;
});
function onum(name, field, fmt) {
  dash.draw(name, (el) => {
    const d = dash.data('origins'), o = origin(), row = d.status === 'ok' ? d.data.find((r) => r.origin === o) : null;
    if (!row || row[field] == null) { el.textContent = '—'; return; }
    const b = node('b', '', fmt(row[field])); b.dataset.source = 'origins'; b.dataset.field = field; b.dataset.where = 'origin=' + enc(o);
    el.replaceChildren(b);
  });
}
onum('o-helped', 'helped', f0); onum('o-reached', 'reached_without', f0); onum('o-saved', 'saved_mean_h', f1); onum('o-pct', 'saved_pct', f1);

dash.draw('origin-select', (sel) => {
  const d = dash.data('origins'); if (d.status !== 'ok') return;
  sel.replaceChildren(...d.data.map((r) => r.origin).sort(d3.ascending).map((o) => new Option(o)));
  sel.value = origin(); sel.onchange = () => dash.setParams({origin: sel.value});
});
dash.onData(() => {
  const d = dash.data('origins'); if (d.status !== 'ok') return;
  const row = d.data.find((r) => r.origin === origin()), none = !!row && !row.reached_without;
  for (const e of document.querySelectorAll('.st [data-when]')) e.hidden = (e.dataset.when === 'none') !== none;
});
dash.draw('city-table', (tb) => {
  const d = dash.data('origins'); if (d.status !== 'ok') return;
  tb.replaceChildren(...d.data.slice().sort((a, b) => d3.descending(a.saved_mean_h ?? -1, b.saved_mean_h ?? -1)).map((r) => {
    const tr = node('tr'); tr.dataset.key = r.origin; tr.append(node('td', '', r.origin));
    for (const [f, k] of [['saved_mean_h', f1], ['saved_pct', f1], ['helped', f0], ['median_h_with', f1], ['median_h_without', f1]])
      tr.append(node('td', 'is-num', r[f] == null || !r.reached_without && f !== 'median_h_with' ? '–' : k(r[f])));
    return tr;
  }));
});

/* ---------------------------------------------------------------- the stage */
const LABELS = [
  'Every pair of capitals as a dot, by hours door to door without night trains',
  'The same dots by hours with night trains allowed; the ones that got shorter are blue',
  'Hours saved by night trains against the length of the journey without them',
  'The same, with the journeys from the chosen city picked out',
  'Map of the capitals, sized by the mean hours night trains save on journeys from each',
  'What the average journey is made of, without and with night trains',
  'Map of the connections whose loss delays the most journeys',
  'Map of the direct links that would save the most hours, around Budapest and Belgrade',
  'Six named projects by hours of earlier arrival over all pairs of capitals',
];
let uid = 0;

function sources() {
  const out = {}; let state = 'ok';
  for (const id of ['od', 'origins', 'budget', 'whatif', 'basemap', 'story_pairs']) {
    const d = dash.data(id); out[id] = d.data;
    if (d.status === 'loading') state = 'loading'; else if (d.status !== 'ok' && state === 'ok') state = 'failed';
  }
  return state === 'ok' ? out : state;
}

/* one drawing surface; go(step, animate) brings it to a chapter's state */
function scene(box) {
  const id = 'st-clip-' + (++uid);
  const svg = d3.select(box).append('svg').attr('role', 'img');
  const clip = svg.append('defs').append('clipPath').attr('id', id).append('rect');
  const gMap = svg.append('g').attr('clip-path', `url(#${id})`).style('opacity', 0);
  const gLand = gMap.append('g'), gLines = gMap.append('g'), gCities = gMap.append('g');
  const gAxis = svg.append('g'), gPairs = svg.append('g'), gFront = svg.append('g');
  const over = svg.append('rect').style('fill', 'transparent');
  const tip = node('div', 'st-tip'); tip.hidden = true; box.append(tip);
  let targets = [], find = null, view = null, last = -1;

  over.on('pointermove pointerdown', (e) => {
    if (!find) return;
    const [px, py] = d3.pointer(e), t = targets[find.find(px, py)];
    if (!t || Math.hypot(t.x - px, t.y - py) > (t.reach || 22)) { tip.hidden = true; return; }
    tip.replaceChildren(node('div', 'st-tip-title', t.title), ...t.rows.map(([k, v]) => { const r = node('div', 'st-tip-row'); r.append(node('span', '', k), node('span', '', v)); return r; }));
    tip.hidden = false;
    const W = box.clientWidth, H = box.clientHeight;
    tip.style.left = Math.max(0, px + 14 + tip.offsetWidth > W ? px - 14 - tip.offsetWidth : px + 14) + 'px';
    tip.style.top = Math.max(0, Math.min(H - tip.offsetHeight, py + 14)) + 'px';
  }).on('pointerleave', () => { tip.hidden = true; });

  function go(step, S, animate) {
    const W = Math.max(260, box.clientWidth), H = Math.max(220, box.clientHeight), narrow = W < 520;
    const ms = animate && !CALM ? 900 : 0;
    svg.attr('viewBox', `0 0 ${W} ${H}`).attr('aria-label', LABELS[step] + (step === 3 ? ': ' + origin() : ''));
    clip.attr('width', W).attr('height', H); over.attr('width', W).attr('height', H);
    tip.hidden = true; targets = [];
    const m = {t: 30, r: 16, b: 40, l: step === 2 || step === 3 ? 40 : 12};
    const isMap = step === 4 || step === 6 || step === 7;
    const all = S.od.filter((r) => r.saved_h != null), pairs = all.filter((r) => r.capital_origin);
    const helped = (r) => +r.saved_h >= 0.5, key = (r) => r.origin + '|' + r.dest;

    // ---- the frame of this chapter: axes and notes fade in anew
    const axis = (g) => ({
      x(x, unit, title) {
        for (const t of x.ticks(narrow ? 5 : 8)) {
          g.append('line').attr('class', 'st-grid-line').attr('x1', x(t)).attr('x2', x(t)).attr('y1', m.t).attr('y2', H - m.b);
          g.append('text').attr('x', x(t)).attr('y', H - m.b + 16).attr('text-anchor', 'middle').text(t + unit);
        }
        g.append('text').attr('x', (m.l + W - m.r) / 2).attr('y', H - 6).attr('text-anchor', 'middle').text(title);
      },
      y(y, unit) {
        for (const t of y.ticks(5)) {
          g.append('line').attr('class', 'st-grid-line').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y(t)).attr('y2', y(t));
          g.append('text').attr('x', m.l - 6).attr('y', y(t) + 4).attr('text-anchor', 'end').text(t + unit);
        }
      },
    });
    const same = last === step && !animate;
    const fresh = (layer) => { layer.selectAll('g').remove(); const g = layer.append('g'); if (ms) g.style('opacity', 0).transition().delay(ms * 0.45).duration(ms * 0.6).style('opacity', 1); return g; };
    const back = fresh(gAxis), front = fresh(gFront);

    // ---- where each dot goes
    const pos = new Map(); let color = () => MUTED, op = () => 1, rad = 2;
    const hMax = d3.max(pairs, (r) => Math.max(r.h_without, r.h_with));
    if (step <= 1) {
      const x = d3.scaleLinear().domain([0, hMax]).nice().range([m.l, W - m.r]), size = 4;
      const stacks = (f) => d3.rollup(pairs, (v) => v.length, (r) => Math.floor(r[f] / size));
      const tallest = Math.max(d3.max(stacks('h_without').values()), d3.max(stacks('h_with').values()));
      const colW = x(size) - x(0), high = H - m.b - m.t - 26, across = Math.max(1, Math.round(Math.sqrt(colW * tallest / high)));
      const gap = high / Math.ceil(tallest / across);
      rad = Math.min(colW / across / 2.3, gap / 2.3, 3.6);
      const f = step === 0 ? 'h_without' : 'h_with', fill = new Map();
      for (const r of pairs.slice().sort((a, b) => step === 0 ? a[f] - b[f] : helped(b) - helped(a))) {
        const b = Math.floor(r[f] / size), n = fill.get(b) || 0; fill.set(b, n + 1);
        pos.set(key(r), [x(b * size) + colW * ((n % across + 0.5) / across), H - m.b - 2 - rad - Math.floor(n / across) * gap]);
      }
      if (step === 1) color = (r) => (helped(r) ? NIGHT : MUTED);
      axis(back).x(x, ' h', step === 0 ? 'hours door to door, night trains not allowed' : 'hours door to door, night trains allowed');
      const p = S.story_pairs[0];
      const mark = (v, text, strong, right) => {
        front.append('line').attr('class', 'st-ref').attr('x1', x(v)).attr('x2', x(v)).attr('y1', m.t - 8).attr('y2', H - m.b).style('opacity', strong ? 1 : 0.45);
        front.append('text').attr('class', 'is-halo' + (strong ? ' is-strong' : '')).attr('x', x(v) + (right ? 6 : -6)).attr('y', m.t - 2).attr('text-anchor', right ? 'start' : 'end').text(text);
      };
      if (step === 0) mark(p.median_without, 'half take under ' + f1(p.median_without) + ' h', true, true);
      else { mark(p.median_without, 'before ' + f1(p.median_without) + ' h', false, true); mark(p.median_with, 'now ' + f1(p.median_with) + ' h', true, false); }
    } else if (step <= 3) {
      const x = d3.scaleLinear().domain([0, d3.max(pairs, (r) => r.h_without)]).nice().range([m.l, W - m.r]);
      const y = d3.scaleLinear().domain([0, d3.max(pairs, (r) => r.saved_h)]).nice().range([H - m.b, m.t]);
      for (const r of all) pos.set(key(r), [x(r.h_without), y(r.saved_h)]);
      axis(back).x(x, ' h', 'hours without night trains'); axis(back).y(y, ' h');
      back.append('text').attr('x', m.l).attr('y', m.t - 12).text('hours saved');
      rad = 2.2;
      if (step === 2) {
        color = (r) => (helped(r) ? NIGHT : MUTED); op = () => 0.75;
        front.append('line').attr('class', 'st-ref').attr('x1', x(16)).attr('x2', x(16)).attr('y1', m.t).attr('y2', H - m.b);
        front.append('text').attr('class', 'is-strong is-halo').attr('x', x(16) + 6).attr('y', m.t + 12).text('16 hours');
      } else {
        const o = origin(); color = (r) => (r.origin === o ? NIGHT : MUTED); op = (r) => (r.origin === o ? 1 : 0.4);
        const best = d3.greatest(all.filter((r) => r.origin === o), (r) => r.saved_h);
        if (best && helped(best)) {
          const [bx, by] = pos.get(key(best)), left = bx > W - 130;
          front.append('text').attr('class', 'is-strong is-halo').attr('x', bx + (left ? -9 : 9)).attr('y', by + 4).attr('text-anchor', left ? 'end' : 'start').text(best.dest + ', −' + f1(best.saved_h) + ' h');
        }
      }
    }

    // ---- the map: the view glides to this chapter's extent
    const proj = d3.geoAzimuthalEqualArea().rotate([-14, -50]).clipAngle(70);
    const capitals = S.origins.filter((r) => r.capital);
    const group = (name, n) => S.whatif.filter((r) => r.group === name && r.a_lat != null).sort((a, b) => b.effect_h - a.effect_h).slice(0, n);
    const lean = group('Connection removed', step === 7 ? 40 : 12), added = group('New direct link', 9);
    const detour = lean.filter((r) => r.a === 'Szeged' || r.b === 'Szeged');
    const extent = step === 7 ? added.flatMap((r) => [[r.a_lon, r.a_lat], [r.b_lon, r.b_lat]]) : capitals.map((r) => [r.lon, r.lat]);
    const pad = step === 7 ? (narrow ? 44 : 80) : 24;
    proj.fitExtent([[pad, pad], [W - pad, H - pad]], {type: 'MultiPoint', coordinates: extent});
    const aim = [proj.scale(), ...proj.translate()];
    const lines = step === 6 ? lean.map((r) => ({r, color: LEAN})) : step === 7 ? [...detour.map((r) => ({r, color: LEAN})), ...added.map((r) => ({r, color: ADDED}))] : [];
    const wide = d3.max(lines, (l) => +l.r.effect_h) || 1;
    const bow = (l) => { const a = proj([l.r.a_lon, l.r.a_lat]), b = proj([l.r.b_lon, l.r.b_lat]), k = step === 7 && l.color === ADDED ? 0.16 : 0.05; return [a, [(a[0] + b[0]) / 2 - (b[1] - a[1]) * k, (a[1] + b[1]) / 2 + (b[0] - a[0]) * k], b]; };
    const cr = d3.scaleSqrt().domain([0, d3.max(capitals, (r) => +r.saved_mean_h || 0)]).range([2.5, narrow ? 15 : 24]);
    if (isMap) {
      if (gLand.selectAll('path').empty())
        gLand.selectAll('path').data(S.basemap.map((r) => ({type: 'Feature', geometry: typeof r.geometry === 'string' ? JSON.parse(r.geometry) : r.geometry}))).join('path').attr('class', 'st-land');
      const paths = gLines.selectAll('path').data(lines, (l) => l.r.id).join((en) => en.append('path').style('fill', 'none').style('stroke-linecap', 'round').style('stroke-width', 0))
        .style('stroke', (l) => l.color);
      paths.transition('w').duration(ms).delay(ms * 0.4).style('stroke-width', (l) => 1.5 + 6 * l.r.effect_h / wide).style('opacity', 0.85);
      const dots = gCities.selectAll('circle').data(capitals, (r) => r.origin).join((en) => en.append('circle').attr('r', 0));
      dots.style('fill', step === 4 ? NIGHT : 'var(--cds-text-secondary)').style('fill-opacity', step === 4 ? 0.55 : 0.8).style('stroke', step === 4 ? NIGHT : 'none')
        .transition('r').duration(ms).delay(step === 4 ? ms * 0.8 : 0).attr('r', (r) => (step === 4 ? (r.saved_mean_h == null ? 2.5 : cr(r.saved_mean_h)) : 2.2));
      const place = (v) => {
        proj.scale(v[0]).translate([v[1], v[2]]);
        gLand.selectAll('path').attr('d', d3.geoPath(proj));
        dots.attr('cx', (r) => proj([r.lon, r.lat])[0]).attr('cy', (r) => proj([r.lon, r.lat])[1]);
        paths.attr('d', (l) => { const [a, q, b] = bow(l); return `M${a}Q${q} ${b}`; });
      };
      const from = view && ms ? view : aim, glide = d3.interpolateArray(from, aim);
      gMap.interrupt('glide'); place(from);
      if (from !== aim) gMap.transition('glide').duration(ms).ease(d3.easeCubicInOut).tween('v', () => (t) => place(glide(t)));
      proj.scale(aim[0]).translate([aim[1], aim[2]]); view = aim;
      const at = capitals.map((r) => ({r, p: proj([r.lon, r.lat])}));
      // names: in order of weight; one that would run into another name is left out
      const taken = [], block = (p, q) => taken.push([p[0] - q, p[1] - q, p[0] + q, p[1] + q]), put = (name, p, gap) => {
        const w = name.length * 6.8 + 4;
        for (const [x0, dy] of [[p[0] + gap, 0], [p[0] - gap - w, 0], [p[0] - w / 2, -gap - 7], [p[0] - w / 2, gap + 7]]) {
          const b = [x0, p[1] + dy - 7, x0 + w, p[1] + dy + 7];
          if (b[0] < 2 || b[2] > W - 2 || taken.some((t) => b[0] < t[2] && b[2] > t[0] && b[1] < t[3] && b[3] > t[1])) continue;
          taken.push(b);
          front.append('text').attr('class', 'is-strong is-halo').attr('x', x0 + w / 2).attr('y', p[1] + dy + 4).attr('text-anchor', 'middle').text(name); return;
        }
      };
      if (step === 4) {
        for (const r of pairs) { const c = at.find((a) => a.r.origin === r.origin); if (c) pos.set(key(r), c.p); }
        color = () => NIGHT; op = () => 0;
        const order = at.filter((a) => a.r.saved_mean_h != null).sort((a, b) => b.r.saved_mean_h - a.r.saved_mean_h);
        for (const a of order) block(a.p, cr(a.r.saved_mean_h) * 0.8);
        for (const a of [...order.slice(0, narrow ? 4 : 7), order[order.length - 1], order.find((x) => x.r.origin === 'Helsinki')].filter(Boolean)) put(a.r.origin, a.p, cr(a.r.saved_mean_h) + 4);
        targets = at.map((a) => ({x: a.p[0], y: a.p[1], title: a.r.origin, rows: a.r.saved_mean_h == null ? [['Not reached without night trains', '']] : [['Mean hours saved', f1(a.r.saved_mean_h)], ['Of the time', f1(a.r.saved_pct) + ' %'], ['Capitals helped', a.r.helped + ' of ' + a.r.reached_without]]}));
      } else {
        const ends = new Map();
        for (const l of lines.slice(0, step === 6 && narrow ? 6 : 99)) for (const s of ['a', 'b']) if (!ends.has(l.r[s])) ends.set(l.r[s], proj([l.r[s + '_lon'], l.r[s + '_lat']]));
        for (const p of ends.values()) block(p, 4);
        for (const [n, p] of ends) { put(n, p, 7); front.append('circle').attr('cx', p[0]).attr('cy', p[1]).attr('r', 3).style('fill', 'var(--color-fg)'); }
        for (const l of lines) {
          const [a, q, b] = bow(l), rows = [[l.color === LEAN ? 'Hours later without it' : 'Hours earlier with it', f0(l.r.effect_h)], ['Pairs changed by 30 min or more', f0(l.r.pairs30)]];
          for (const t of [0.2, 0.35, 0.5, 0.65, 0.8]) targets.push({x: (1 - t) ** 2 * a[0] + 2 * t * (1 - t) * q[0] + t * t * b[0], y: (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * q[1] + t * t * b[1], title: l.r.label, rows});
        }
      }
    }
    gMap.transition('fade').duration(ms * 0.6).style('opacity', isMap ? 1 : 0);

    // ---- what the average journey is made of
    if (step === 5) {
      const kinds = [['Day trains', MUTED, 1], ['Ferries', MUTED, 0.8], ['Buses', MUTED, 0.6], ['Waiting at changes', MUTED, 0.4], ['Night trains', NIGHT, 1], ['Hotel nights', LEAN, 1]];
      const cols = ['without night trains', 'with night trains'].map((mode) => ({mode, parts: kinds.map(([k, c, o]) => ({k, c, o, v: +(S.budget.find((r) => r.origin === 'All capitals' && r.mode === mode && r.kind === k) || {}).hours_per_journey || 0}))}));
      const top = 48, y = d3.scaleLinear().domain([0, d3.max(cols, (c) => d3.sum(c.parts, (p) => p.v))]).range([H - 12, top]);
      const half = Math.min(W / 2, 330), x0 = W / 2 - half, cw = narrow ? 40 : 96;
      cols.forEach((c, i) => {
        const x = x0 + i * half + 4; let sum = 0;
        front.append('text').attr('class', 'is-strong').attr('x', x).attr('y', 16).text(i ? 'With night trains' : 'Without');
        front.append('text').attr('x', x).attr('y', 34).text(f1(d3.sum(c.parts, (p) => p.v)) + ' h a journey');
        for (const p of c.parts) {
          if (!p.v) continue;
          const a = y(sum), b = y(sum + p.v); sum += p.v;
          const strong = p.c !== MUTED;
          front.append('rect').attr('x', x).attr('width', cw).attr('y', b + 1).attr('height', Math.max(1, a - b - 2)).attr('rx', 2).style('fill', p.c).style('opacity', p.o);
          front.append('text').attr('class', strong ? 'is-strong' : '').attr('x', x + cw + 8).attr('y', (a + b) / 2 + 4).text((narrow && p.k === 'Waiting at changes' ? 'Waiting' : p.k) + ' ' + f1(p.v) + ' h');
          targets.push({x: x + cw / 2, y: (a + b) / 2, reach: Math.max(cw / 2, (a - b) / 2), title: p.k, rows: [['Hours a journey, ' + c.mode, f1(p.v)]]});
        }
      });
    }
    // ---- the named projects
    if (step === 8) {
      const rows = S.whatif.filter((r) => r.group === 'Named what-if').sort((a, b) => b.effect_h - a.effect_h);
      const rh = Math.min(72, (H - 40) / rows.length), y0 = (H - 24 - rh * rows.length) / 2, x = d3.scaleLinear().domain([0, d3.max(rows, (r) => +r.effect_h)]).range([0, W - 80]);
      rows.forEach((r, i) => {
        const y = y0 + i * rh, w = Math.max(2, x(r.effect_h)), h = Math.min(18, rh - 24);
        front.append('text').attr('class', i ? '' : 'is-strong').attr('x', 4).attr('y', y + 14).text(r.short);
        const bar = front.append('rect').attr('x', 4).attr('y', y + 20).attr('height', h).attr('rx', 3).style('fill', ADDED).attr('width', ms ? 0 : w);
        if (ms) bar.transition().delay(ms * 0.4 + i * 60).duration(ms * 0.7).attr('width', w);
        front.append('text').attr('class', 'is-strong').attr('x', 4 + w + 8).attr('y', y + 20 + h / 2 + 4).text(f0(r.effect_h) + ' h');
        for (let q = 0; q <= w; q += 40) targets.push({x: 4 + q, y: y + 20 + h / 2, reach: 26, title: r.short, rows: [['Hours earlier, all pairs', f0(r.effect_h)], ['Pairs 30 min or more closer', f0(r.pairs30)]]});
      });
      front.append('text').attr('x', 4).attr('y', Math.min(H - 6, y0 + rh * rows.length + 12)).text('hours of earlier arrival, over all pairs of capitals');
    }

    // ---- the dots themselves
    const dots = gPairs.selectAll('circle').data(all, key).join((en) => en.append('circle').attr('cx', W / 2).attr('cy', H / 2).style('opacity', 0));
    const showing = (r) => (pos.has(key(r)) && (r.capital_origin || (step === 3 && r.origin === origin())) ? op(r) : 0);
    dots.style('fill', color);
    const move = (d) => d.attr('cx', function (r) { const p = pos.get(key(r)); return p ? p[0] : this.getAttribute('cx'); }).attr('cy', function (r) { const p = pos.get(key(r)); return p ? p[1] : this.getAttribute('cy'); })
      .attr('r', (r) => (step === 3 && r.origin === origin() ? 5 : rad));
    if (ms) {
      if (step === 4) dots.transition().duration(ms * 1.2).ease(d3.easeCubicInOut).call(move).transition().duration(ms * 0.4).style('opacity', 0);
      else dots.transition().duration(pos.size ? ms * 1.2 : ms * 0.4).ease(d3.easeCubicInOut).call(move).style('opacity', showing);
    } else dots.interrupt().call(move).style('opacity', showing);
    if (step === 3) dots.filter((r) => r.origin === origin()).raise();
    if (step <= 3) targets = all.filter((r) => showing(r) && (step !== 3 || r.origin === origin())).map((r) => { const p = pos.get(key(r)); return {x: p[0], y: p[1], reach: step === 3 ? 24 : 12, title: r.origin + ' → ' + r.dest, rows: [['With night trains', f1(r.h_with) + ' h'], ['Without', f1(r.h_without) + ' h'], ['Saved', f1(r.saved_h) + ' h']]}; });
    find = targets.length ? d3.Delaunay.from(targets, (t) => t.x, (t) => t.y) : null;
    last = step;
  }
  return {go, last: () => last};
}

let now = 0;
dash.draw('stage', {
  mount: () => ({}),
  update: (el, made) => {
    const S = sources();
    if (S === 'loading') return;
    if (S === 'failed') { el.replaceChildren(node('p', 'st-msg', 'The chart could not be loaded.')); made.scene = null; return; }
    if (!made.scene) { el.replaceChildren(); made.scene = scene(el); }
    const animate = made.scene.last() >= 0 && (made.scene.last() !== now || made.origin !== origin());
    made.origin = origin();
    made.scene.go(now, S, animate);
  },
  unmount: () => {},
});
/* for print: each chapter with its own drawing of the chart */
dash.draw('still', (el) => {
  const S = sources(); if (typeof S === 'string') return;
  el.replaceChildren(); scene(el).go(+el.dataset.step, S, false);
});
window.addEventListener('beforeprint', () => { for (const e of document.querySelectorAll('.st-still')) e.hidden = false; for (const d of document.querySelectorAll('.st details')) d.open = true; dash.draw('still'); });
window.addEventListener('afterprint', () => { for (const e of document.querySelectorAll('.st-still')) e.hidden = true; });

/* which chapter is being read: the last one whose top has passed the reading line */
const steps = [...document.querySelectorAll('.st-step')];
function read() {
  const col = document.querySelector('.st-stage-col'), beside = col && col.offsetHeight >= window.innerHeight * 0.95;
  const line = beside ? window.innerHeight * 0.5 : (col ? col.offsetHeight : 0) + (window.innerHeight - (col ? col.offsetHeight : 0)) * 0.55;
  let i = 0;
  steps.forEach((s, k) => { if (s.getBoundingClientRect().top <= line) i = k; });
  steps.forEach((s, k) => s.classList.toggle('is-on', k === i));
  if (i !== now) { now = i; dash.draw('stage'); }
}
if (steps.length) {
  const eye = new IntersectionObserver(read, {root: document, threshold: d3.range(0, 1.01, 0.05)});
  steps.forEach((s) => eye.observe(s));
  steps[0].classList.add('is-on');
}
