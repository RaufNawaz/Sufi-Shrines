/**
 * Urs windows 2012-2025 for every archive shrine whose Events text dates an observance.
 *
 * Uses the site's own parser (src/lib/data/ursDates.ts: never infers a day from a rule, never resolves an
 * ambiguous month) and calendar (src/lib/data/hijriCalendar.ts: Umm al-Qura via Intl; a Hijri date's Gregorian
 * window is a forecast, flagged approximate, because observance follows local moon sighting).
 * Input: archive_events.json (written by export_archive_events.py from data/shrines.csv). Output: urs_windows.csv.
 * Run: npx vite-node pipeline/gis/research/urs/export_urs_windows.ts
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseObservances } from '../../../../src/lib/data/ursDates';
import {
  buildHijriIndex,
  hijriDayRangeWindows,
  hijriMonthWindows,
} from '../../../../src/lib/data/hijriCalendar';

const here = dirname(fileURLToPath(import.meta.url));
const rows: { id: string; name: string; events: string }[] = JSON.parse(
  readFileSync(join(here, 'archive_events.json'), 'utf8'),
);
const start = new Date(Date.UTC(2011, 11, 1));
const days = Math.round((Date.UTC(2026, 0, 31) - start.getTime()) / 86400000);
const index = buildHijriIndex(start, days);
const iso = (d: Date) => d.toISOString().slice(0, 10);
const q = (s: string) => '"' + s.replace(/"/g, '""').replace(/\s+/g, ' ') + '"';
const out = [
  'id,name,calendar,precision,month,day_start,day_end,rule_based,window_start,window_end,approximate,source_text',
];
let n = 0;
for (const r of rows) {
  for (const o of parseObservances(r.events)) {
    if (o.precision === 'season' || o.month === null) continue;
    let wins: { start: Date; end: Date }[] = [];
    if (o.calendar === 'hijri') {
      wins =
        o.dayStart !== null
          ? hijriDayRangeWindows(index, o.month, o.dayStart, o.dayEnd)
          : hijriMonthWindows(index, o.month);
    } else {
      for (let y = 2012; y <= 2025; y++) {
        const s = new Date(Date.UTC(y, o.month - 1, o.dayStart ?? 1));
        const e =
          o.dayStart !== null
            ? new Date(Date.UTC(y, o.month - 1, o.dayEnd ?? o.dayStart))
            : new Date(Date.UTC(y, o.monthEnd ?? o.month, 0));
        if (o.dayStart !== null && s.getUTCMonth() !== o.month - 1) continue;
        wins.push({ start: s, end: e });
      }
    }
    for (const w of wins) {
      if (w.start.getUTCFullYear() < 2012 || w.start.getUTCFullYear() > 2025) continue;
      out.push(
        [
          r.id,
          q(r.name),
          o.calendar,
          o.precision,
          o.month,
          o.dayStart ?? '',
          o.dayEnd ?? '',
          o.ruleBased ? 1 : 0,
          iso(w.start),
          iso(w.end),
          o.calendar === 'hijri' ? 1 : 0,
          q(o.sourceText),
        ].join(','),
      );
      n++;
    }
  }
}
writeFileSync(join(here, 'urs_windows.csv'), out.join('\n') + '\n');
console.log(`${n} urs windows from ${rows.length} shrines with an Events text`);
