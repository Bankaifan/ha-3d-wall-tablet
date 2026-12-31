/* Kleine Helfer rund um Zustände, Zahlen und Zeit. */
import {T} from './texte.js?v=346510bf0f';
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
/** fehlend oder unavailable */
export const fehlt = e => !e || e.state === 'unavailable' || e.state == null;
/** kein brauchbarer Zustand */
export const tot = e => fehlt(e) || e.state === 'unknown' || e.state === '' || e.state === 'None';
export const totText = e => fehlt(e) ? T.weg : '–';
export const zahl = v => { if (v === null || v === undefined || v === '' || typeof v === 'boolean') return null; const n = Number(v); return Number.isFinite(n) ? n : null; };
export const komma = (n, stellen = 0) => n.toLocaleString(T.ort, {minimumFractionDigits: stellen, maximumFractionDigits: stellen});
export const name = (e, ersatz) => { const n = e?.attributes?.friendly_name; return typeof n === 'string' && n.trim() ? n : ersatz; };

const formate = new Map();
/** Datum in der Zeitzone des Hauses, nicht der des Tablets */
export function ortszeit(d, zone) {
  const k = `${T.ort} ${zone}`; let f = formate.get(k);
  if (!f) {
    const o = {year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', hourCycle: 'h23', weekday: 'long'};
    try { f = new Intl.DateTimeFormat(T.ort, {...o, timeZone: zone}); } catch { f = new Intl.DateTimeFormat(T.ort, o); }
    formate.set(k, f);
  }
  const t = Object.fromEntries(f.formatToParts(d).map(p => [p.type, p.value]));
  return {jahr: +t.year, monat: +t.month, tag: +t.day, stunde: +t.hour, minute: +t.minute, wochentag: t.weekday};
}

/** Preise eines Tages als [{von, bis, ct}], Stunden als Dezimalzahl. Null, wenn nichts Brauchbares da ist. */
export function preise(liste) {
  if (!Array.isArray(liste) || liste.length < 2) return null;
  const n = liste.length, r = liste.map((p, i) => ({von: i * 24 / n, bis: (i + 1) * 24 / n, ct: zahl(typeof p === 'object' && p ? p.price ?? p.value : p)}));
  if (r.some(p => p.ct === null)) return null;
  r.forEach(p => { p.ct *= 100; });
  return r;
}
export const billigste = liste => liste.reduce((a, b) => b.ct < a.ct - 1e-9 ? b : a);
export const uhr = h => { const s = Math.floor(h + 1e-6), m = Math.round((h - s) * 60); return T.uhr(s, String(m).padStart(2, '0')); };
