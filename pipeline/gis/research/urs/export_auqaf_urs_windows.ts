/**
 * Urs windows 2012-2025 for every Auqaf calendar entry whose date is Hijri or Gregorian, at day or month precision.
 *
 * The same projection as export_urs_windows.ts, on the dates build_auqaf_urs.py parsed from the Punjab and Sindh
 * Auqaf calendars (auqaf_urs_dates.csv) instead of the archive's Events text. Hijri dates go through the site's own
 * calendar (src/lib/data/hijriCalendar.ts: Umm al-Qura via Intl), so every Hijri window is a forecast and is flagged
 * approximate: the observance follows local moon sighting. A month-precision or rule-based Hijri date ("First Friday
 * of Muharram") gets the whole month, as in export_urs_windows.ts. Gregorian dates recur exactly; a range that
 * crosses months ("31 May - 02 June") is one window; a day the month does not have ("29 - 31 Jun") stops at the
 * month's last day. Punjabi solar (desi) dates are not projected: no published conversion table is used here.
 *
 * Output: auqaf_urs_windows.csv, the columns of urs_windows.csv plus obs_no (the observance within the entry).
 * Run: npx vite-node pipeline/gis/research/urs/export_auqaf_urs_windows.ts
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  buildHijriIndex,
  hijriDayRangeWindows,
  hijriMonthWindows,
} from '../../../../src/lib/data/hijriCalendar';

const here = dirname(fileURLToPath(import.meta.url));

/** RFC 4180 CSV, as Python's csv module writes it. */
function parseCsv(text: string): Record<string, string>[] {
  const rows: string[][] = [];
  let row: string[] = [];
  let cell = '';
  let quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) {
      if (ch === '"' && text[i + 1] === '"') {
        cell += '"';
        i++;
      } else if (ch === '"') quoted = false;
      else cell += ch;
    } else if (ch === '"') quoted = true;
    else if (ch === ',') {
      row.push(cell);
      cell = '';
    } else if (ch === '\n') {
      row.push(cell);
      rows.push(row);
      row = [];
      cell = '';
    } else if (ch !== '\r') cell += ch;
  }
  if (cell !== '' || row.length) {
    row.push(cell);
    rows.push(row);
  }
  const [head, ...body] = rows;
  return body.map((r) => Object.fromEntries(head.map((h, k) => [h, r[k] ?? ''])));
}

const names = new Map(
  parseCsv(readFileSync(join(here, 'auqaf_urs_calendar.csv'), 'utf8')).map((r) => [
    r.entry_id,
    r.name_as_written,
  ]),
);
const dates = parseCsv(readFileSync(join(here, 'auqaf_urs_dates.csv'), 'utf8'));

const start = new Date(Date.UTC(2011, 11, 1));
const days = Math.round((Date.UTC(2026, 0, 31) - start.getTime()) / 86400000);
const index = buildHijriIndex(start, days);
const iso = (d: Date) => d.toISOString().slice(0, 10);
const q = (s: string) => '"' + s.replace(/"/g, '""').replace(/\s+/g, ' ') + '"';
const lastDay = (y: number, m: number) => new Date(Date.UTC(y, m, 0)).getUTCDate();
const num = (s: string) => (s === '' ? null : Number(s));

const out = [
  'id,name,calendar,precision,month,day_start,day_end,rule_based,window_start,window_end,approximate,source_text,obs_no',
];
let n = 0;
const entries = new Set<string>();
for (const d of dates) {
  if (d.calendar !== 'hijri' && d.calendar !== 'gregorian') continue;
  if (d.precision !== 'day' && d.precision !== 'month') continue;
  const month = Number(d.month);
  const monthEnd = num(d.month_end);
  const dayStart = num(d.day_start);
  const dayEnd = num(d.day_end);
  let wins: { start: Date; end: Date }[] = [];
  if (d.calendar === 'hijri') {
    if (monthEnd !== null)
      throw new Error(`${d.entry_id}: a Hijri range across months is not handled`);
    wins =
      dayStart !== null
        ? hijriDayRangeWindows(index, month, dayStart, dayEnd)
        : hijriMonthWindows(index, month);
  } else {
    const m2 = monthEnd ?? month;
    for (let y = 2012; y <= 2025; y++) {
      const s =
        dayStart !== null
          ? new Date(Date.UTC(y, month - 1, Math.min(dayStart, lastDay(y, month))))
          : new Date(Date.UTC(y, month - 1, 1));
      const e =
        dayStart !== null
          ? new Date(Date.UTC(y, m2 - 1, Math.min(dayEnd ?? dayStart, lastDay(y, m2))))
          : new Date(Date.UTC(y, m2, 0));
      if (dayStart !== null && dayStart > lastDay(y, month)) continue; // the start day does not exist that month
      wins.push({ start: s, end: e });
    }
  }
  for (const w of wins) {
    if (w.start.getUTCFullYear() < 2012 || w.start.getUTCFullYear() > 2025) continue;
    if (w.end.getTime() < w.start.getTime())
      throw new Error(`${d.entry_id}: window ends before it starts`);
    out.push(
      [
        d.entry_id,
        q(names.get(d.entry_id) ?? ''),
        d.calendar,
        d.precision,
        month,
        dayStart ?? '',
        dayEnd ?? '',
        d.rule_based,
        iso(w.start),
        iso(w.end),
        d.calendar === 'hijri' ? 1 : 0,
        q(d.date_as_written),
        d.obs_no,
      ].join(','),
    );
    n++;
    entries.add(d.entry_id);
  }
}
writeFileSync(join(here, 'auqaf_urs_windows.csv'), out.join('\n') + '\n');
console.log(`${n} urs windows for ${entries.size} Auqaf calendar entries`);
