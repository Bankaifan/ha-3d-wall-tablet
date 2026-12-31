/* Welches Bild passt gerade, und was bewegt sich darauf (Regen, Schnee, Nebel, Glitzern auf dem See). */
import {zahl, tot} from './werte.js?v=bcd40f009c';
const NASS = ['rainy', 'pouring', 'hail', 'snowy', 'snowy-rainy', 'lightning-rainy'], TRUEB = [...NASS, 'cloudy', 'fog', 'lightning', 'exceptional'];

/** {zeit, licht, wetter, lichter} aus Datum, Sonne und Wetter */
export function lage(ort, sonne, wetter) {
  const w = tot(wetter) ? null : wetter.state, temp = zahl(wetter?.attributes?.temperature), h = tot(sonne) ? null : zahl(sonne.attributes?.elevation), nass = NASS.includes(w);
  const schnee = w === 'snowy' || w === 'snowy-rainy' || (nass && temp !== null && temp <= 0);
  const zeit = schnee ? 'schnee' : ['winter', 'winter', 'fruehling', 'fruehling', 'fruehling', 'sommer', 'sommer', 'sommer', 'herbst', 'herbst', 'herbst', 'winter'][ort.monat - 1];
  let l; if (h !== null) l = h <= -4 ? 'nacht' : h < 3 ? 'trueb' : 'tag'; else if (!tot(sonne)) l = sonne.state === 'below_horizon' ? 'nacht' : 'tag'; else l = ort.stunde >= 8 && ort.stunde < 17 ? 'tag' : 'nacht';
  if (l === 'tag' && TRUEB.includes(w)) l = 'trueb';
  return {zeit, licht: l, fall: schnee ? 'schnee' : nass || w === 'lightning-rainy' ? (w === 'pouring' ? 'guss' : 'regen') : w === 'fog' ? 'nebel' : null, weihnacht: (ort.monat === 12 || (ort.monat === 1 && ort.tag <= 6)) && l !== 'tag'};
}
const ERSATZ = {fruehling: ['sommer'], sommer: ['fruehling'], herbst: ['sommer', 'winter'], winter: ['schnee'], schnee: ['winter']};
/** vorhandenes Bild suchen; fehlt die Jahreszeit, die nächste passende */
export const bildname = (l, da) => ({tag: ['tag', 'trueb'], trueb: ['trueb', 'tag'], nacht: ['nacht', 'trueb']}[l.licht]).flatMap(li => [l.zeit, ...ERSATZ[l.zeit], 'winter', 'sommer', 'herbst', 'fruehling'].map(z => `${z}_${li}`)).find(n => da(n)) || null;

export class Himmel {
  constructor(canvas, see) { this.c = canvas; this.x = canvas.getContext('2d'); this.see = see || []; this.art = null; this.an = false; this.raf = 0; this.letzt = 0; this.ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches; }
  setze(art, licht, an) { if (art === this.art && licht === this.licht && an === this.an) return; if (art !== this.art) this._teile(art); this.art = art; this.licht = licht; this.an = an; if (an && !this.raf) { this.letzt = 0; this.raf = requestAnimationFrame(t => this._bild(t)); } if (!an) this.halt(); }
  halt() { cancelAnimationFrame(this.raf); this.raf = 0; this.an = false; }
  _teile(art) { const n = {regen: 110, guss: 220, schnee: 130, nebel: 5}[art] || 0; this.t = Array.from({length: n}, () => ({x: Math.random(), y: Math.random(), z: .4 + Math.random() * .6, p: Math.random() * 6.3})); }
  _bild(t) {
    this.raf = this.an ? requestAnimationFrame(q => this._bild(q)) : 0; const takt = this.art ? 32 : 110; if (this.letzt && t - this.letzt < takt) return;
    const c = this.c, dt = this.letzt ? Math.min(.1, (t - this.letzt) / 1000) : 0, W = c.clientWidth, H = c.clientHeight, x = this.x; this.letzt = t; if (!W) return; if (c.width !== W || c.height !== H) { c.width = W; c.height = H; } x.clearRect(0, 0, W, H); const dunkel = this.licht === 'nacht' ? .45 : 1;
    x.fillStyle = `rgb(235 244 250/${.5 * dunkel})`; for (const [i, [a, b]] of this.see.entries()) { const s = Math.sin(t / 900 + i * 2.4) * Math.sin(t / 1700 + i * 5.1); if (s > .45) { const l = (s - .45) * 16; x.fillRect(a * W - l / 2, b * H, l, 1); } }
    if (this.art === 'regen' || this.art === 'guss') { x.strokeStyle = `rgb(205 218 228/${.34 * dunkel + .05})`; x.lineWidth = 1.2; x.beginPath(); for (const p of this.t) { p.y += dt * (1.15 + p.z * .8); if (p.y > 1.05) { p.y = -.05; p.x = Math.random(); } const l = 15 + 16 * p.z; x.moveTo(p.x * W, p.y * H); x.lineTo(p.x * W - l * .13, p.y * H + l); } x.stroke(); }
    else if (this.art === 'schnee') { x.fillStyle = `rgb(240 245 250/${.75 * dunkel + .1})`; for (const p of this.t) { p.y += dt * (.05 + .07 * p.z); p.p += dt; if (p.y > 1.02) { p.y = -.02; p.x = Math.random(); } x.beginPath(); x.arc(p.x * W + Math.sin(p.p) * 14 * p.z, p.y * H, 1 + 2 * p.z, 0, 6.3); x.fill(); } }
    else if (this.art === 'nebel') { for (const p of this.t) { p.x += dt * .006 * p.z; if (p.x > 1.6) p.x = -.6; const r = W * .42, g = x.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, `rgb(190 200 208/${.34 * dunkel})`); g.addColorStop(1, 'rgb(190 200 208/0)'); x.save(); x.translate(p.x * W, H * (.18 + .4 * p.y)); x.scale(1, .28); x.fillStyle = g; x.beginPath(); x.arc(0, 0, r, 0, 6.3); x.fill(); x.restore(); } }
    if (this.ruhig) this.halt();
  }
}
