// Research findings (added 31 October 2026): the drawer opens and shows every finding in
// research/viewer/research_payload.json; every number in every table equals the payload's value at
// the precision shown; each coefficient plot has one point per row with an SE and one axis per
// outcome; each specification-curve row equals the payload, and is absent when it is; every "Show on map"
// button lands on the view's unit, mode and indicators with the map drawn; the rs_ indicators sit
// in the indicator menu under their group; Esc closes the drawer and returns focus; no sideways
// scroll at 390 px with the drawer open; no console errors. From the repo root:
//   NODE_PATH=node_modules node pipeline/gis/viewer/tests/test_research_panel.cjs pipeline/gis/viewer/index.html \
//     [pipeline/gis/research/viewer/research_payload.json]
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const base = require('url').pathToFileURL(
  path.resolve(process.argv[2] || 'pipeline/gis/viewer/index.html'),
).href;
const PAYLOAD = path.resolve(
  process.argv[3] || 'pipeline/gis/research/viewer/research_payload.json',
);
const fails = [];
const check = (c, msg) => {
  console.log((c ? 'PASS ' : 'FAIL ') + msg);
  if (!c) fails.push(msg);
};
const ready = (page) =>
  page.waitForFunction(() => typeof V !== 'undefined' && V && V.kind && HASH_READY);

// A shown number against the payload's value, at the precision shown.
const num = (t) => Number(t.replace(/−/g, '-').replace(/,/g, ''));
const decimals = (t) => (t.includes('.') ? t.split('.')[1].length : 0);
function same(shown, v, kind) {
  if (v == null) return shown === '—';
  if (kind === 'p' && shown === '< 0.001') return v < 0.001;
  if (kind === 'n') return num(shown) === Math.round(v);
  if (!/^−?\d[\d,]*(\.\d+)?$/.test(shown)) return false;
  return Math.abs(num(shown) - v) <= 0.5 * 10 ** -decimals(shown) * (1 + 1e-9) + 1e-15;
}

(async () => {
  const payload = JSON.parse(fs.readFileSync(PAYLOAD, 'utf8'));
  const F = payload.findings.findings;
  const browser = await chromium.launch();
  const errors = [];
  const open = async (viewport) => {
    const page = await browser.newPage({ viewport });
    page.on('pageerror', (e) => errors.push(e.message));
    page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
    await page.goto(base);
    await ready(page);
    return page;
  };
  const page = await open({ width: 1400, height: 900 });

  // The embedded findings are the payload's.
  const embedded = await page.evaluate(() => D.research && D.research.findings.map((x) => x.id));
  check(
    JSON.stringify(embedded) === JSON.stringify(F.map((x) => x.id)),
    `the page embeds the payload's ${F.length} findings (${embedded})`,
  );

  // The indicator menu lists every rs_ indicator under its group.
  const menu = await page.evaluate(() =>
    [...$('ind').querySelectorAll('optgroup')].flatMap((g) =>
      [...g.querySelectorAll('option')].map((o) => [g.label, o.value]),
    ),
  );
  const missing = payload.indicators.filter(
    (i) => !menu.some(([g, k]) => g === i.group && k === i.key),
  );
  check(
    !missing.length,
    `all ${payload.indicators.length} research indicators are in the menu under "${payload.group}"` +
      (missing.length ? `; missing ${missing.map((i) => i.key)}` : ''),
  );
  const defOk = await page.evaluate(
    (inds) => inds.every((i) => IND[i.key] && IND[i.key].def === i.definition),
    payload.indicators,
  );
  check(defOk, 'each research indicator carries its definition as the page\'s "def"');

  // Open the drawer.
  check(await page.isVisible('#rsOpen'), 'the "Research findings" button is in the header');
  await page.click('#rsOpen');
  check(await page.isVisible('#rs'), 'the drawer opens');
  check(
    (await page.evaluate(() => document.activeElement.id)) === 'rsTitle',
    'focus moves to the drawer title',
  );
  check(
    (await page.getAttribute('#rsOpen', 'aria-expanded')) === 'true',
    'the button says the drawer is expanded',
  );
  const box = await page.evaluate(() => {
    const r = $('rs').getBoundingClientRect();
    return [r.width, r.right, innerWidth];
  });
  check(box[0] === 480 && box[1] === box[2], `480 px on the right (${box})`);
  const note = await page.textContent('#rsBody > .def');
  check(note === payload.findings.note, 'the note is shown');

  // Every finding: title, verdict, question, summary, reading, files.
  const cards = await page.evaluate(() =>
    [...document.querySelectorAll('#rs article.rsf')].map((a) => ({
      title: a.querySelector('h3').textContent,
      badge: a.querySelector('.vbadge').textContent,
      cls: a.querySelector('.vbadge').className,
      text: a.textContent,
      files: [...a.querySelectorAll('ul.files code')].map((c) => c.textContent),
      tables: [...a.querySelectorAll('details')].map((d) => d.querySelector('summary').textContent),
      views: a.querySelectorAll('button[data-v]').length,
    })),
  );
  check(cards.length === F.length, `one card per finding (${cards.length} of ${F.length})`);
  F.forEach((x, i) => {
    const c = cards[i] || {};
    const flat = (s) =>
      String(s || '')
        .replace(/\s+/g, ' ')
        .trim();
    check(
      c.title === x.title &&
        c.badge.includes(x.verdict) &&
        c.cls.includes(x.verdict_class) &&
        flat(c.text).includes(flat(x.question)) &&
        flat(c.text).includes(flat(x.summary).slice(0, 200)) &&
        flat(c.text).includes(flat(x.reading)),
      `${x.id}: title, verdict "${x.verdict}" (as text), question, summary and reading shown`,
    );
    check(
      JSON.stringify(c.files) === JSON.stringify(x.files || []) &&
        (c.tables || []).length === Object.keys(x.tables || {}).length &&
        c.views === (x.views || []).length,
      `${x.id}: ${Object.keys(x.tables).length} tables, ${x.views.length} views, ${x.files.length} files`,
    );
  });

  // Every number in every table, at the precision shown; the plots.
  await page.evaluate(() =>
    document.querySelectorAll('#rs details').forEach((d) => (d.open = true)),
  );
  const shown = await page.evaluate(() =>
    [...document.querySelectorAll('#rs details')].map((d) => ({
      f: +d.dataset.f,
      t: +d.dataset.t,
      rows: [...d.querySelectorAll('tr[data-row]')].map((tr) => {
        const o = { label: tr.querySelector('td.est').textContent };
        tr.querySelectorAll('td[data-k]').forEach((td) => (o[td.dataset.k] = td.textContent));
        return o;
      }),
      points: d.querySelectorAll('svg.cplot circle').length,
      zero: d.querySelectorAll('svg.cplot line.zero').length,
    })),
  );
  let nums = 0,
    bad = [],
    plotBad = [];
  for (const s of shown) {
    const x = F[s.f],
      [title, rows] = Object.entries(x.tables)[s.t];
    if (s.rows.length !== rows.length) bad.push(`${x.id} "${title}": ${s.rows.length} rows shown`);
    rows.forEach((r, i) => {
      const d = s.rows[i] || {};
      for (const k of ['b', 'se', 'p', 'n']) {
        nums++;
        if (!same(d[k], r[k], k))
          bad.push(`${x.id} "${title}" row ${i + 1} ${k}: ${d[k]} vs ${r[k]}`);
      }
      if (!d.label || !d.label.startsWith(r.label)) bad.push(`${x.id} row ${i + 1}: label`);
      if ((d.note || '') !== (r.note || '')) bad.push(`${x.id} row ${i + 1}: note`);
      if (r.se_type && !d.se_type) bad.push(`${x.id} row ${i + 1}: SE type missing`);
    });
    const seRows = rows.filter((r) => r.b != null && r.se != null),
      withSE = seRows.length,
      groups = new Set(seRows.map((r) => r.outcome || '')).size;
    if (s.points !== withSE || s.zero !== groups)
      plotBad.push(
        `${x.id} "${title}": ${s.points} points for ${withSE} rows with an SE; ${s.zero} axes for ${groups} outcomes`,
      );
  }
  check(
    !bad.length,
    `all ${nums} table numbers equal the payload at the precision shown` +
      (bad.length ? `:\n  ${bad.slice(0, 10).join('\n  ')}` : ''),
  );
  check(
    !plotBad.length,
    'each coefficient plot has one point per row with an SE, and one zero line per outcome' +
      (plotBad.length ? `:\n  ${plotBad.join('\n  ')}` : ''),
  );

  // The specification-curve summaries.
  const rob = await page.evaluate(() =>
    [...document.querySelectorAll('#rs article.rsf')].map((a) => {
      const box = a.querySelector('.rsrob');
      return box
        ? {
            note: (box.querySelector('.note') || {}).textContent || null,
            rows: [...box.querySelectorAll('tr[data-rrow]')].map((tr) =>
              Object.fromEntries(
                [...tr.querySelectorAll('[data-k]')].map((e) => [e.dataset.k, e.textContent]),
              ),
            ),
          }
        : null;
    }),
  );
  const outcomeLabel = await page.evaluate(() =>
    Object.fromEntries(D.indicators.map((i) => [i.key, i.label])),
  );
  const pct = (shown, v) =>
    v == null
      ? shown === '—'
      : /^\d+\.\d%$/.test(shown) && Math.abs(parseFloat(shown) - v * 100) <= 0.05 + 1e-9;
  let robN = 0;
  const robBad = [];
  F.forEach((x, i) => {
    const want = x.robustness || [],
      got = rob[i];
    if (!want.length && !x.robustness_note) {
      if (got) robBad.push(`${x.id}: a specification curve shown where the payload has none`);
      return;
    }
    if (!got) return robBad.push(`${x.id}: specification curve missing`);
    if ((got.note || null) !== (x.robustness_note || null)) robBad.push(`${x.id}: note`);
    if (got.rows.length !== want.length) robBad.push(`${x.id}: ${got.rows.length} rows shown`);
    want.forEach((r, j) => {
      const d = got.rows[j] || {};
      robN++;
      if (d.outcome !== (outcomeLabel[r.outcome] || r.outcome))
        robBad.push(`${x.id} ${j}: outcome`);
      if (!same(d.n_specs, r.n_specs, 'n')) robBad.push(`${x.id} ${j}: n_specs ${d.n_specs}`);
      for (const k of ['median_b', 'min_b', 'max_b'])
        if (!same(d[k], r[k], 'b')) robBad.push(`${x.id} ${j}: ${k} ${d[k]} vs ${r[k]}`);
      for (const k of ['share_positive', 'share_sig_positive', 'share_sig_negative'])
        if (!pct(d[k], r[k])) robBad.push(`${x.id} ${j}: ${k} ${d[k]} vs ${r[k]}`);
    });
  });
  check(
    !robBad.length,
    `specification curves: ${robN} rows equal the payload, notes shown, absent where the payload has none` +
      (robBad.length ? `:\n  ${robBad.slice(0, 10).join('\n  ')}` : ''),
  );

  // Every "Show on map" button.
  for (let fi = 0; fi < F.length; fi++)
    for (let vi = 0; vi < F[fi].views.length; vi++) {
      const v = F[fi].views[vi];
      if (await page.isHidden('#rs')) await page.click('#rsOpen');
      await page.click(`#rs button[data-f="${fi}"][data-v="${vi}"]`);
      await page.waitForTimeout(150);
      const st = await page.evaluate(() => {
        const doc = new DOMParser().parseFromString(mapSVG().svg, 'image/svg+xml');
        const paths = [...doc.querySelectorAll('path[data-id]')];
        return {
          unit,
          mode,
          sel: [...sel],
          kind: V.kind,
          coloured: V.col.filter(Boolean).length,
          paths: paths.length,
          drawn: paths.filter((p) => (p.getAttribute('d') || '').length > 2).length,
          hash: location.hash,
          open: !$('rs').hidden,
        };
      });
      const wantMode = v.mode === 'compare' ? 'bi' : 'single';
      check(
        st.unit === v.unit &&
          st.mode === wantMode &&
          st.kind === wantMode &&
          JSON.stringify(st.sel) === JSON.stringify(v.indicators) &&
          st.coloured > 0 &&
          st.paths > 0 &&
          st.drawn === st.paths &&
          st.hash.includes(`u=${v.unit}`) &&
          st.hash.includes(`i=${v.indicators.join(',')}`),
        `${F[fi].id} "${v.label}": ${st.unit}, ${st.mode}, ${st.sel} with ${st.coloured} coloured units, ` +
          `${st.drawn}/${st.paths} paths in view`,
      );
    }
  check(await page.isVisible('#rs'), 'on a wide screen the drawer stays open after Show on map');

  // Esc closes and returns focus; the conjecture drawer and this one never overlap.
  await page.focus('#rsTitle');
  await page.keyboard.press('Escape');
  check(
    (await page.isHidden('#rs')) &&
      (await page.evaluate(() => document.activeElement.id)) === 'rsOpen',
    'Esc closes the drawer and focus returns to its button',
  );
  await page.click('#rsOpen');
  await page.click('#cjOpen');
  check(
    (await page.isHidden('#rs')) && (await page.isVisible('#cj')),
    'opening "Test a conjecture" closes the research drawer',
  );
  await page.click('#rsOpen');
  check(
    (await page.isVisible('#rs')) && (await page.isHidden('#cj')),
    'and opening the research drawer closes the conjecture drawer',
  );
  await page.click('#rsClose');
  check(await page.isHidden('#rs'), 'the × closes it');

  // A phone: full width, no sideways scroll with every table open, and Show on map closes it.
  const ph = await open({ width: 390, height: 844 });
  await ph.click('#rsOpen');
  await ph.evaluate(() => document.querySelectorAll('#rs details').forEach((d) => (d.open = true)));
  await ph.waitForTimeout(200);
  const sw = await ph.evaluate(() => ({
    doc: document.documentElement.scrollWidth,
    body: document.body.scrollWidth,
    drawer: [$('rs').scrollWidth, $('rs').clientWidth, $('rs').getBoundingClientRect().width],
    vw: innerWidth,
  }));
  check(
    sw.doc <= sw.vw && sw.body <= sw.vw && sw.drawer[0] <= sw.drawer[1] && sw.drawer[2] === sw.vw,
    `no sideways scroll at 390 px with the drawer open (${JSON.stringify(sw)})`,
  );
  await ph.click('#rs button[data-f="1"][data-v="0"]');
  await ph.waitForTimeout(150);
  const phs = await ph.evaluate(() => ({ unit, sel: [...sel], open: !$('rs').hidden }));
  check(
    !phs.open && phs.unit === F[1].views[0].unit,
    `on a phone, Show on map moves the map and closes the drawer (${JSON.stringify(phs)})`,
  );

  check(errors.length === 0, `no console errors${errors.length ? ': ' + errors.join(' | ') : ''}`);
  await browser.close();
  console.log(fails.length ? `\n${fails.length} FAILED` : '\nALL PASS');
  process.exit(fails.length ? 1 : 0);
})();
