/* Hausmodell-Karte: Zustand, Tipps, Dienste. Darstellung liegt in seiten.js, himmel.js, innen3d.js. */
import {T, setzeSprache} from './texte.js?v=346510bf0f';
import {tot, zahl, ortszeit, esc, name} from './werte.js?v=346510bf0f';
import {CSS, FARBE, ladeSchrift} from './gestaltung.js?v=346510bf0f';
import * as S from './seiten.js?v=346510bf0f';
import {lage, bildname, Himmel} from './himmel.js?v=346510bf0f';
import * as G from './dinge.js?v=346510bf0f';
import {Innenansicht, entzerre, naechster} from './innen3d.js?v=346510bf0f';

const V = '346510bf0f', BASIS = new URL('.', import.meta.url).href;
const SPERRE = 600, FENSTER = 5000, RUHE = 5 * 60000, PIN_PAUSE = 60000, PIN_MAX = 5, MINI = {breite: 236, hoehe: 176, rechts: 16, oben: 12};
const lager = new Map();
/** Datei einmal je Seite laden; Fehler nicht merken */
const lade = (url, art, o) => { if (!lager.has(url)) lager.set(url, fetch(url, o).then(r => { if (!r.ok) throw new Error(String(r.status)); return r[art](); }).catch(e => { lager.delete(url); throw e; })); return lager.get(url); };

/** Was in haus.json fehlen darf, leer ergänzen. Ohne Sauger fährt auf keinem Stockwerk einer. */
const vollstaendig = h => ({fahrzeug: {}, lampen: [], dinge: [], rollos: [], fensterlicht: [], schilder: {}, ...h, geraete: {...h.geraete, personen: h.geraete?.personen || []}, stockwerke: h.stockwerke.map(s => ({...s, sauger: !!(s.sauger && h.geraete?.sauger)}))});

/** Neues HTML in vorhandene Elemente einarbeiten, damit Tasten unter dem Finger dieselben bleiben */
function einarbeiten(ziel, html) { const t = document.createElement('template'); t.innerHTML = html; kinder(ziel, t.content); }
const schluessel = n => n.nodeType === 1 ? n.getAttribute('data-k') || n.nodeName : '#t';
function kinder(a, b) {
  let x = a.firstChild;
  for (const n of [...b.childNodes]) {
    const k = schluessel(n); let y = x; while (y && !(schluessel(y) === k && y.nodeName === n.nodeName)) y = y.nextSibling;
    if (!y) { a.insertBefore(n, x); continue; }
    while (x !== y) { const w = x; x = x.nextSibling; w.remove(); } x = y.nextSibling;
    if (n.nodeType !== 1) { if (y.data !== n.data) y.data = n.data; continue; } if (y.hasAttribute('data-fest')) continue;
    for (const {name: q} of [...y.attributes]) if (!n.hasAttribute(q) && !(q === 'style' && y.hasAttribute('data-lage'))) y.removeAttribute(q);
    for (const {name: q, value: w} of n.attributes) if (y.getAttribute(q) !== w) { y.setAttribute(q, w); if (q === 'value' && !y._zieht) y.value = w; }
    kinder(y, n);
  }
  while (x) { const w = x; x = x.nextSibling; w.remove(); }
}

/* Fehlversuche überleben Seitenwechsel, Aushängen und Neuladen */
let pinMerk = null;
const pinStand = { lies() { if (!pinMerk) { try { pinMerk = JSON.parse(localStorage.getItem('hausmodell_pin')); } catch { } if (!pinMerk || typeof pinMerk.n !== 'number' || typeof pinMerk.bis !== 'number') pinMerk = {n: 0, bis: 0}; } const jetzt = Date.now(); if (pinMerk.bis > jetzt + PIN_PAUSE) this.setze({n: 0, bis: jetzt + PIN_PAUSE}); return pinMerk; }, setze(p) { pinMerk = p; try { localStorage.setItem('hausmodell_pin', JSON.stringify(p)); } catch { } } };

class HausmodellKarte extends HTMLElement {
  constructor() { super(); this.attachShadow({mode: 'open'}); this._z = {seite: 'start', stock: null, wahl: [], fahrt: null, gruppe: null, ding: null, drei: undefined}; this._ziffern = null; this._scharf = null; this._tasten = new Map(); }
  setConfig(k) { if (!k) throw new Error(T.keineKonfiguration); const p = k.pin; this._pin = p === undefined || p === null || String(p) === '' ? null : String(p); this._k = {...k, pin: undefined}; if (this._da) this._zeichne(); }
  getCardSize() { return 12; }
  getGridOptions() { return {columns: 'full', rows: 'auto'}; }
  set hass(h) { const alt = this._hass; this._hass = h; if (!this._da || !this._haus) return; const s = h?.states || {}, a = alt?.states || {}; if (!alt || this._ids.some(i => s[i] !== a[i])) this._zeichne(); this._wetterabo(); }
  get hass() { return this._hass; }

  connectedCallback() {
    if (this._da) return; this._da = true; const r = this.shadowRoot; r.innerHTML = `<style>${CSS}</style><div class="alles"><div class="bild"><div class="szene" style="position:absolute"><img class="grund" alt=""><img class="grund" alt=""><span class="lagen"></span></div><canvas></canvas></div><div class="start"></div><div class="seite" hidden></div><div class="ueber"></div><div class="melde" role="status"></div></div>`;
    this._e = {alles: r.querySelector('.alles'), szene: r.querySelector('.szene'), gruende: [...r.querySelectorAll('.grund')], lagen: r.querySelector('.lagen'), start: r.querySelector('.start'), seite: r.querySelector('.seite'), ueber: r.querySelector('.ueber'), melde: r.querySelector('.melde')};
    this._weg = []; const an = (z, t, f, o) => { z.addEventListener(t, f, o); this._weg.push(() => z.removeEventListener(t, f, o)); }, w = this._e.alles;
    an(w, 'pointerdown', e => this._runter(e), true); an(w, 'pointermove', e => this._zieh(e)); an(w, 'pointerup', e => this._hoch(e)); an(w, 'pointercancel', () => { this._zug = null; this._druck = null; this._zeichne(); });
    an(w, 'click', e => this._klick(e)); an(w, 'change', e => this._regler(e)); an(w, 'keydown', () => { this._beruehrt = Date.now(); }, true); an(w, 'contextmenu', e => e.preventDefault());
    an(w, 'error', e => { if (e.target.hasAttribute?.('data-kamera')) { this._kameraWeg = Date.now(); this._zeichne(); } }, true); an(document, 'visibilitychange', () => { this._zeichne(); });
    this._beob = new ResizeObserver(() => this._zeichne()); this._beob.observe(this); this._beruehrt = Date.now(); this._uhr = setInterval(() => this._takt(), 1000);
    if (this.clientHeight < 200) this.style.height = `calc(100dvh - ${Math.max(0, Math.round(this.getBoundingClientRect().top))}px)`;
    this._himmel = new Himmel(r.querySelector('.bild canvas')); this._urls = new Map(); this._lade(this._runde = {});
  }
  disconnectedCallback() {
    if (!this._da) return; this._da = false; this._runde = null; clearInterval(this._uhr); clearTimeout(this._mt); this._beob.disconnect(); this._weg.forEach(f => f()); this._weg = []; this._himmel.halt(); this._himmel = null; this._dreiWeg();
    this._abo?.(); this._abo = null; this._aboId = null; for (const u of this._urls.values()) URL.revokeObjectURL(u); this._urls.clear(); this._bildname = null; this._tasten.clear(); this._scharf = null; this._ziffern = null; this._zug = null; this._z = {...this._z, seite: 'start', wahl: [], fahrt: null, gruppe: null, ding: null}; this._sicher = null; this.shadowRoot.innerHTML = '';
  }
  /** Sprache aus der Kartenkonfiguration, sonst aus haus.json, vorher die von Home Assistant */
  _t() { return setzeSprache(this._k?.sprache || (this._haus ? this._haus.sprache || 'de' : this._hass?.language || 'de')); }
  async _lade(runde) {
    ladeSchrift(`${BASIS}schrift.woff2?v=${V}`);
    try {
      const [roh, man] = await Promise.all([this._k?.haus || lade(`${BASIS}haus.json?v=${V}`, 'json', {cache: 'no-cache'}), lade(`${BASIS}manifest.json?v=${V}`, 'json')]); if (runde !== this._runde) return;
      const haus = this._haus = vollstaendig(roh); this._man = man; this._z.stock ??= haus.stockwerke[0].id; const g = haus.geraete; this._ids = [...haus.lampen.map(l => l.entitaet), ...haus.rollos.map(l => l.entitaet), ...haus.dinge.map(d => d.entitaet), ...(haus.fahrzeug.offen || []).map(o => o.entitaet), ...Object.values(g).flat()]; this._himmel.see = man.see; this._zeichne(); this._wetterabo();
      this._bilder = await lade(`${BASIS}${man.dateien.bilder.name}?v=${man.dateien.bilder.v}`, 'arrayBuffer'); if (runde === this._runde) this._zeichne();
    } catch { if (runde === this._runde) { this._meldung(this._t().hausLaedtNicht); this._nochmal = Date.now() + 10000; } }
  }

  // ---- Zustand für die Vorlagen ----
  _kontext() {
    const h = this._hass, st = h?.states || {}, B = this.clientWidth || 1280, H = this.clientHeight || 800, haus = this._haus, z = this._z, g = haus.geraete, zone = h?.config?.time_zone || 'Europe/Berlin', ort = ortszeit(new Date(), zone), areas = h?.areas && Object.keys(h.areas).length ? h.areas : null, p = pinStand.lies(), rest = Math.max(0, Math.ceil((p.bis - Date.now()) / 1000));
    const c = {haus, g, breite: B, hoehe: H, z: id => Object.hasOwn(st, id) ? st[id] : null, ort, ...z, lage: lage(ort, st[g.sonne], st[g.wetter]), vorhersage: this._vorhersage, sicher: this._sicher && !this._abgelaufen(this._sicher) ? this._sicher.arg : null, scharf: this._scharf !== null && this._scharf !== undefined, zug: this._zug?.pos != null ? this._zug : null, saugbar: r => r.bereich && (!areas || !!areas[r.bereich]), url: p => h?.hassUrl ? h.hassUrl(p) : p, kameraZeit: this._kameraZeit || 0, kameraWeg: this._kameraWeg, pin: {laenge: this._ziffern?.length || 0, fehler: this._pinFehler, rest: PIN_MAX - p.n, gesperrt: rest, fehlt: !this._pin}};
    c.autoDa = c.z(g.auto)?.state === 'home'; c.autoOffen = (haus.fahrzeug.offen || []).filter(o => ['on', 'open', 'opening', 'closing'].includes(c.z(o.entitaet)?.state)); c.autoGedreht = this._gedreht(haus.fahrzeug.kompass, c.z(g.auto)?.attributes?.heading); c.schilder = this._schilder(); return c;
  }
  /** Vorwärts oder rückwärts eingeparkt? Ohne Kompass gilt die letzte bekannte Stellung. */
  _gedreht(bild, jetzt) { if (typeof bild === 'number' && typeof jetzt === 'number') this._dreh = Math.abs(((jetzt - bild) % 360 + 540) % 360 - 180) > 90; return !!this._dreh; }
  _schilder() { // Punkte aus haus.json mit derselben Kamera wie in Blender auf den Schirm
    const k = this._haus.aussenkamera, B = this.clientWidth || 1280, H = this.clientHeight || 800, m = Math.max(B / k.breite, H / k.hoehe), v = k.ziel.map((x, i) => x - k.ort[i]), L = Math.hypot(...v), f = v.map(x => x / L), rl = Math.hypot(f[0], f[1]), r = [f[1] / rl, -f[0] / rl, 0], o = [r[1] * f[2], -r[0] * f[2], r[0] * f[1] - r[1] * f[0]], F = k.brennweite / k.sensor * k.breite;
    return Object.fromEntries(Object.entries(this._haus.schilder).map(([n, p]) => { const d = p.map((x, i) => x - k.ort[i]), t = (a) => a[0] * d[0] + a[1] * d[1] + a[2] * d[2], w = t(f); return [n, [Math.round(B / 2 + t(r) / w * F * m), Math.round(H / 2 - t(o) / w * F * m)]]; }));
  }

  // ---- Zeichnen ----
  _zeichne() {
    if (!this._da || !this._haus || !this._hass) return; this._e.alles.lang = this._t().kuerzel; const c = this._c = this._kontext(), e = this._e, start = c.seite === 'start';
    if (c.seite !== 'sicherheit' || c.z(c.g.schloss)?.state !== 'locked') { if (this._scharf != null) { this._scharf = null; c.scharf = false; } }
    if (this._ziffern != null && c.z(c.g.konsole)?.state !== 'on') this._ziffern = null;
    einarbeiten(e.start, start ? S.start(c) : ''); e.seite.hidden = start; einarbeiten(e.seite, start ? '' : S[c.seite](c)); const t = e.seite.querySelector('.tafel'), w = [c.stock, c.wahl, c.fahrt, c.ding, c.gruppe].join('|'); if (t && t._inhalt !== w) { t._inhalt = w; t.scrollTop = 0; } e.seite.inert = this._ziffern != null;
    e.ueber.className = this._ziffern != null ? 'pin' : ''; einarbeiten(e.ueber, this._ziffern != null ? S.pin(c) : ''); this._szene(c); this._drei(c); this._merke();
  }
  /** Wann ist welche Taste erschienen oder hat ihre Bedeutung gewechselt? */
  _merke() { const t = performance.now(), da = new Set(); for (const b of this.shadowRoot.querySelectorAll('[data-k][data-tu],input[data-regler],[data-rollo]')) { const k = b.dataset.k, s = b.dataset.sig || b.dataset.rollo || 'regler', a = this._tasten.get(k); da.add(k); if (!a || a.sig !== s) this._tasten.set(k, {sig: s, seit: t}); } for (const k of this._tasten.keys()) if (!da.has(k)) this._tasten.delete(k); }
  _frisch(k) { const a = this._tasten.get(k); return !a || performance.now() - a.seit < SPERRE; }

  _szene(c) {
    const e = this._e, k = c.haus.aussenkamera, B = this.clientWidth, H = this.clientHeight, m = Math.max(B / k.breite, H / k.hoehe); if (!B) return;
    Object.assign(e.szene.style, {width: k.breite * m + 'px', height: k.hoehe * m + 'px', left: (B - k.breite * m) / 2 + 'px', top: (H - k.hoehe * m) / 2 + 'px'});
    this._himmel.setze(c.lage.fall, c.lage.licht, c.seite === 'start' && !document.hidden); const T = this._man.teile; if (!this._bilder) return;
    const n = bildname(c.lage, x => !!T[x]); if (!n) return; const url = x => { if (!this._urls.has(x)) this._urls.set(x, URL.createObjectURL(new Blob([new Uint8Array(this._bilder, T[x].ab, T[x].laenge)], {type: T[x].typ}))); return this._urls.get(x); };
    const lagen = []; for (const f of c.haus.fensterlicht) if (f.lampen.some(l => c.z(l)?.state === 'on') && !(f.rollo && S.rolloPos(c.z(f.rollo)) === 0)) lagen.push(`${n}__f_${f.id}`); if (c.lage.weihnacht) lagen.push(`${n}__kette`); if (c.autoDa) lagen.push(`${n}__auto${c.autoGedreht && T[`${n}__auto_gedreht`] ? '_gedreht' : ''}`);
    const setze = () => { const html = lagen.filter(x => T[x]).map(x => { const r = T[x].rand; return `<img class="teil da" data-k="${x}" alt="" src="${url(x)}" style="left:${r[0] * 100}%;top:${r[1] * 100}%;width:${(r[2] - r[0]) * 100}%;height:${(r[3] - r[1]) * 100}%">`; }).join(''); einarbeiten(e.lagen, html); };
    if (n === this._bildname) { if (this._bildDa === n) setze(); return; }
    this._bildname = n; const neu = e.gruende.find(i => !i.classList.contains('da')) || e.gruende[0]; neu.src = url(n); neu.decode().catch(() => { }).then(() => { if (!this._da || this._bildname !== n) return; for (const i of e.gruende) i.classList.toggle('da', i === neu); this._bildDa = n; this._zeichne(); });
  }

  _drei(c) {
    const wirt = c.seite === 'raeume' && c.drei !== false ? this.shadowRoot.querySelector('.ansicht') : null; if (!wirt) { this._dreiWeg(); return; }
    if (!this._a) {
      if (this._a === null) return; this._a = null; const runde = this._dreiRunde = {}, d = this._man.dateien.netze;
      lade(`${BASIS}${d.name}?v=${d.v}`, 'arrayBuffer').then(b => { if (runde !== this._dreiRunde || !this._da) return; const w = this.shadowRoot.querySelector('.ansicht'); if (!w) return; this._a = new Innenansicht(w, w.querySelector('canvas'), {haus: this._haus, netze: b, teile: this._man.teile, farben: this._man.farben, namen: this._man.namen, akzent: FARBE.akzent, grund: FARBE.grund, flaeche: FARBE.flaeche, mini: MINI, lage: a => this._setzePunkte(a), verloren: () => { this._z.drei = this._verloren ? false : undefined; this._verloren = true; this._neuesDrei(); }}); const s = this._z.fahrt || this._z.stock; this._a.stockwerk = this._z.stock; this._a.kam = this._a._ziel(s); this._zeichne(); })
        .catch(() => { if (runde !== this._dreiRunde || !this._da) return; this._z.drei = false; this._zeichne(); }); return;
    }
    const farbe = e => { const f = e.attributes?.rgb_color; return Array.isArray(f) && f.length === 3 && f.every(x => zahl(x) !== null) ? f.map(Number) : [255, 214, 165]; };
    this._a.setzeLampen(Object.fromEntries(c.haus.lampen.map(l => { const e = c.z(l.entitaet), h = zahl(e?.attributes?.brightness); return [l.entitaet, {an: e?.state === 'on', farbe: e ? farbe(e) : [0, 0, 0], hell: h === null ? 1 : Math.min(1, Math.max(.02, h / 255))}]; })));
    this._a.setzeTag(c.lage.licht); this._a.setzeWahl(c.wahl); this._setzePunkte(this._a);
  }
  _dreiWeg() { this._dreiRunde = null; this._a?.zerstoere(); this._a = undefined; }
  /** Nach verlorenem Grafikkontext braucht es ein frisches Canvas */
  _neuesDrei() { this._dreiWeg(); this.shadowRoot.querySelector('.ansicht')?.remove(); this._zeichne(); }
  _setzePunkte(a) {
    if (a.zu || !a.vp) return; const el = [...this.shadowRoot.querySelectorAll('[data-lage]')], k = naechster(a.haus, a.stockwerk) ? [{x: a.b - MINI.rechts - MINI.breite / 2, y: MINI.oben + MINI.hoehe / 2, b: MINI.breite, h: MINI.hoehe, fest: true}] : [];
    for (const e of el) { const [t, id] = [e.dataset.lage[0], e.dataset.lage.slice(2)], q = t === 'l' ? a.haus.lampen.find(l => l.entitaet === id).knopf : t === 'd' ? a.haus.dinge.find(d => d.entitaet === id).position : [...a.haus.raeume.find(r => r.id === id).schild, .02], p = a.projiziere(t !== 'n' ? [q[0], q[1], Math.min(q[2], .9)] : q), da = p && p[0] > 0 && p[1] > 0 && p[0] < a.b && p[1] < a.h; if (!da) { if (e.style.visibility !== 'hidden') e.style.visibility = 'hidden'; continue; } if (e.style.visibility !== 'visible') { e.style.visibility = 'visible'; const m = this._tasten.get(e.dataset.k); if (m) m.seit = performance.now(); } k.push({x: p[0], y: p[1], b: e.offsetWidth, h: e.offsetHeight, leicht: t === 'n', e}); }
    entzerre(k, {x0: 4, y0: 4, x1: a.b - 4, y1: a.h - 4}); for (const q of k) if (q.e) q.e.style.transform = `translate(${(q.x - q.b / 2).toFixed(1)}px,${(q.y - q.h / 2).toFixed(1)}px)`;
  }

  // ---- Zeit ----
  _takt() {
    const t = Date.now(); if (this._nochmal && t > this._nochmal) { this._nochmal = 0; this._lade(this._runde); } if (!this._haus) return; let neu = false; const m = Math.floor(t / 60000); if (m !== this._minute) { this._minute = m; neu = true; }
    if (this._scharf != null && this._abgelaufen()) { this._scharf = null; neu = true; } if (this._sicher && this._abgelaufen(this._sicher)) { this._sicher = null; neu = true; } if (this._ziffern != null && pinStand.lies().bis) { if (pinStand.lies().bis <= t) { pinStand.setze({n: 0, bis: 0}); this._pinFehler = false; } neu = true; }
    if (this._z.seite === 'sicherheit' && !this._kameraWeg && t - (this._kameraZeit || 0) > 10000) { this._kameraZeit = t; neu = true; } if (this._kameraWeg && t - this._kameraWeg > 60000) { this._kameraWeg = 0; this._kameraZeit = t; neu = true; }
    if (t - this._beruehrt >= RUHE && (this._z.seite !== 'start' || this._ziffern != null)) { this._seite('start'); return; } if (neu) this._zeichne();
  }
  _wetterabo() {
    const h = this._hass, id = this._haus?.geraete.wetter, w = h?.states?.[id]; if (!this._da || !id || tot(w) || !h.connection?.subscribeMessage || this._aboId === h.connection) return; const verb = this._aboId = h.connection, runde = this._runde; this._abo?.(); this._abo = null;
    Promise.resolve(verb.subscribeMessage(n => { if (runde !== this._runde) return; const zone = h.config?.time_zone, tag = d => { const o = ortszeit(d, zone); return `${o.jahr}-${o.monat}-${o.tag}`; }, f = Array.isArray(n?.forecast) ? n.forecast : [], m = tag(new Date(Date.now() + 864e5)); this._vorhersage = f.find(x => { const d = new Date(x?.datetime); return !isNaN(d) && tag(d) === m; }) || null; this._zeichne(); }, {type: 'weather/subscribe_forecast', entity_id: id, forecast_type: 'daily'})).then(ab => { if (runde === this._runde && this._aboId === verb) this._abo = () => { try { Promise.resolve(ab()).catch(() => { }); } catch { } }; else ab(); }).catch(() => { });
  }

  // ---- Finger ----
  _runter(e) {
    this._beruehrt = Date.now(); this._druck = {x: e.clientX, y: e.clientY}; const r = e.target.closest?.('input[data-regler]'); if (r) { r._zieht = true; r._ok = !this._frisch(r.dataset.k) && this._naehe(e, r.dataset.k); return; }
    const f = e.target.closest?.('[data-rollo]'); if (f && f.dataset.rollo && !this._zug && !this._frisch(f.dataset.k)) this._zug = {id: f.dataset.rollo, p: e.pointerId, y: e.clientY, x: e.clientX, von: S.rolloPos(this._c.z(f.dataset.rollo)) ?? 100, h: f.clientHeight - 16, el: f, pos: null};
  }
  _zieh(e) { const z = this._zug; if (!z || e.pointerId !== z.p) return; const d = e.clientY - z.y; if (z.pos === null) { if (Math.hypot(d, e.clientX - z.x) <= 8) return; try { z.el.setPointerCapture(e.pointerId); } catch { } } z.pos = Math.round(Math.min(100, Math.max(0, z.von - d / z.h * 100))); this._zeichne(); }
  _hoch(e) { const z = this._zug; if (!z || e.pointerId !== z.p) return; this._zug = null; if (z.pos === null) return; const s = this._c.z(z.id); if (!tot(s) && z.pos !== Math.round(z.von)) this._dienst('cover', 'set_cover_position', z.id, {position: z.pos}); this._zeichne(); }
  _regler(e) { const r = e.target.closest?.('input[data-regler]'); if (!r) return; const ok = r._ok !== false; r._zieht = false; r._ok = undefined; const id = r.dataset.regler, w = zahl(r.value); if (r.dataset.k === 'db_regler') { if (!ok || w === null || tot(this._c.z(id))) { r.value = r.getAttribute('value'); return; } this._dingDienst(id, 'regler', Math.round(w)); return; } if (!ok || w === null || this._c.z(id)?.state !== 'on') { r.value = r.getAttribute('value'); return; } this._dienst('light', 'turn_on', id, {brightness_pct: Math.min(100, Math.max(1, Math.round(w)))}); }
  /** Zweiter Tipp an fast derselben Stelle auf etwas anderes: das ist ein Doppeltipp, kein neuer Wunsch */
  _naehe(e, k) { const l = this._letzter, t = performance.now(); return !(l && t - l.t < SPERRE && l.k !== k && Math.hypot(e.clientX - l.x, e.clientY - l.y) < 48); }
  _klick(e) {
    const d = this._druck, b = e.target.closest?.('[data-tu]'), leinwand = e.target.matches?.('.ansicht canvas,.ansicht'), k = b ? b.dataset.k : leinwand ? 'leinwand' : e.target.closest?.('[data-k]')?.dataset.k || 'leer'; this._druck = null; this._beruehrt = Date.now();
    const mit = e.detail > 0, ok = !mit || this._naehe(e, k), vorher = this._letzter; if (mit) this._letzter = {x: e.clientX, y: e.clientY, t: performance.now(), k}; if (!ok) return;
    if (d && mit && Math.hypot(e.clientX - d.x, e.clientY - d.y) > 8 && (leinwand || b?.closest('.ansicht'))) return; if (leinwand) { if (!this._a || this._a.gezogen) return; return this._tippRaum(e, vorher); }
    if (!b || b.disabled || this._frisch(k)) return; const tu = b.dataset.tu, arg = b.dataset.arg;
    if (tu !== 'ziffer' && tu !== 'aufschliessen') { const s = this._tasten.get(k); if (s.tipp && performance.now() - s.tipp < SPERRE) return; s.tipp = performance.now(); }
    this[`_tu_${tu}`]?.(arg);
  }
  _tippRaum(e, vorher) {
    const r = this._a.wirt.getBoundingClientRect(), t = performance.now(), doppelt = vorher?.k === 'leinwand' && t - vorher.t < 350 && Math.hypot(e.clientX - vorher.x, e.clientY - vorher.y) < 30;
    if (doppelt) { if (this._vorWahl) this._z.wahl = this._vorWahl; this._vorWahl = null; this._z.fahrt = null; this._letzter = {...this._letzter, k: 'doppelt'}; this._a.zurueck(); this._zeichne(); return; }
    const q = this._a.raumBei(e.clientX - r.left, e.clientY - r.top); this._vorWahl = this._z.wahl; if (!q) return; this._z.ding = this._sicher = null; const w = this._z.wahl; this._z.fahrt = null; this._z.wahl = w.includes(q.id) ? w.filter(x => x !== q.id) : this._haus.stockwerke.find(s => s.id === q.stock).sauger ? [...w, q.id] : [q.id]; this._zeichne();
  }

  // ---- Was Tasten tun. Seiten und Ansicht rufen nie einen Dienst. ----
  _seite(s) { if (s !== 'start' && !S.seiten(this._haus).includes(s)) s = 'start'; this._z.seite = s; this._z.ding = this._z.gruppe = this._sicher = null; this._z.fahrt = null; this._z.wahl = []; this._z.stock = this._haus?.stockwerke[0].id ?? null; this._scharf = null; this._ziffern = null; this._pinFehler = false; this._zug = null; if (s === 'sicherheit') this._kameraZeit = Date.now(); this._dreiWeg(); this._zeichne(); }
  _tu_seite(s) { if (s !== this._z.seite) this._seite(s); }
  _tu_stock(s) { this._z.stock = s; this._z.ding = this._sicher = null; this._z.wahl = []; this._z.fahrt = null; this._a?.fahre(s); this._zeichne(); }
  _tu_fahrt(n) { if (!this._a) return; this._z.ding = this._sicher = null; this._z.fahrt = n || null; this._z.wahl = []; if (n) this._z.stock = this._haus.kameraziele[n].stock; this._a.fahre(n || this._z.stock); this._zeichne(); }
  _tu_wahl_leer() { this._z.wahl = []; this._zeichne(); }
  _tu_lampe(id) { const e = this._c.z(id); if (tot(e) || !['on', 'off'].includes(e.state)) { this._meldung(this._t().istWeg(name(e, T.lampe))); return; } this._dienst(id.split('.')[0], e.state === 'on' ? 'turn_off' : 'turn_on', id); }
  _ding(id) { return this._haus.dinge.find(d => d.entitaet === id); }
  _tu_ding(id) { this._z.ding = id || null; this._sicher = null; this._zeichne(); }
  _tu_gruppe(g) { this._z.gruppe = g || null; this._z.wahl = []; this._z.ding = this._sicher = null; this._zeichne(); }
  _dingDienst(id, was, wert) { const e = this._hass.states[id], r = this._ding(id) && G.dienst(id, e, was, wert); if (r) this._dienst(r[0], r[1], id, r[2]); else this._meldung(tot(e) ? this._t().geradeWeg : this._t().gehtNicht); }
  _tu_ding_um(id) { const d = this._ding(id); if (d && G.direkt(d, this._hass.states[id])) this._dingDienst(id, 'um'); }
  /** Was eine Rückfrage braucht, kommt hier nicht durch, auch wenn die Taste es wollte */
  _tu_ding_tu(a) { const [id, was] = a.split('|'), d = this._ding(id); if (!d || this._heikel(d, was)) return; this._dingDienst(id, was); }
  _heikel(d, was) { const x = G.art(d.entitaet, this._hass.states[d.entitaet]); return x === 'tor' ? was !== 'halt' : !!d.bestaetigen && ['um', 'los'].includes(was); }
  /** Erster Tipp fragt nach, der zweite zählt nur zwischen 0,6 und 5 s */
  _zweimal(a, tu) {
    const s = this._sicher; if (s && s.arg === a && !this._abgelaufen(s)) { if (performance.now() - s.t < SPERRE) return; this._sicher = null; tu(); return this._zeichne(); }
    this._sicher = {arg: a, t: performance.now(), w: Date.now()}; this._zeichne();
  }
  _tu_ding_sicher(a) { const [id, was] = a.split('|'); this._zweimal(a, () => this._dingDienst(id, was)); }
  _tu_rollo(a) { const [id, d] = a.split('|'); if (!tot(this._c.z(id))) this._dienst('cover', d, id); }
  _tu_alle_rollos(d) { const ids = this._haus.rollos.map(r => r.entitaet).filter(i => !tot(this._c.z(i))); if (!ids.length) return; const tu = () => this._dienst('cover', d, ids); (this._haus.nachfragen || []).includes({open_cover: 'alle_auf', close_cover: 'alle_zu'}[d]) ? this._zweimal('alle|' + d, tu) : tu(); }
  _tu_wallbox() { const id = this._haus.geraete.wallbox, e = this._c.z(id); if (e?.state === 'on' || e?.state === 'off') this._dienst('switch', e.state === 'on' ? 'turn_off' : 'turn_on', id); }
  _tu_saugen(a) { const id = this._haus.geraete.sauger, b = a.split(',').map(x => this._haus.raeume.find(r => r.id === x)?.bereich).filter(Boolean); if (tot(this._c.z(id)) || !b.length) return; this._z.wahl = []; this._dienst('vacuum', 'clean_area', id, {cleaning_area_id: b}); this._zeichne(); }
  _tu_sauger(d) { const id = this._haus.geraete.sauger; if (!tot(this._c.z(id))) this._dienst('vacuum', d, id); }
  _tu_abschliessen() { const id = this._haus.geraete.schloss; if (!tot(this._c.z(id))) this._dienst('lock', 'lock', id); }
  _abgelaufen(s = this._scharf) { const w = Date.now() - s.w; return performance.now() - s.t > FENSTER || w > FENSTER || w < 0; }
  /** Erster Tipp macht scharf, der zweite zählt nur zwischen 0,6 und 5 s. Geprüft hier beim Tipp. */
  _tu_aufschliessen() {
    const id = this._haus.geraete.schloss; if (this._hass.states[id]?.state !== 'locked') { this._scharf = null; return this._zeichne(); } if (this._scharf != null && !this._abgelaufen()) { if (performance.now() - this._scharf.t < SPERRE) return; this._scharf = null; this._dienst('lock', 'unlock', id); return this._zeichne(); }
    const neu = this._scharf == null; this._scharf = {t: 0, w: 0}; this._scharf = {t: performance.now(), w: Date.now()}; this._zeichne(); this._scharf = {t: performance.now(), w: Date.now()}; if (!neu) { const s = this._tasten.get('schloss'); if (s) s.seit = performance.now(); }
  }
  _tu_konsole_zu() { const id = this._haus.geraete.konsole; if (this._c.z(id)?.state === 'off') this._dienst('input_boolean', 'turn_on', id); }
  _tu_pin() { this._ziffern = ''; this._pinFehler = false; this._zeichne(); }
  _tu_pin_weg() { this._ziffern = null; this._pinFehler = false; this._zeichne(); }
  _tu_ziffer(z) { if (this._ziffern == null || pinStand.lies().bis > Date.now()) return; this._pinFehler = false; this._ziffern = z === 'x' ? this._ziffern.slice(0, -1) : (this._ziffern + z).slice(0, 12); this._zeichne(); }
  _tu_pin_ok() {
    const p = pinStand.lies(), t = Date.now(), id = this._haus.geraete.konsole; if (!this._ziffern || !this._pin || p.bis > t) return; if (p.bis) pinStand.setze({n: 0, bis: 0});
    if (this._ziffern === this._pin) { pinStand.setze({n: 0, bis: 0}); this._ziffern = null; if (this._hass.states[id]?.state === 'on') this._dienst('input_boolean', 'turn_off', id); } else { const n = pinStand.lies().n + 1; pinStand.setze(n >= PIN_MAX ? {n: 0, bis: t + PIN_PAUSE} : {n, bis: 0}); this._pinFehler = true; this._ziffern = ''; } this._zeichne();
  }
  _dienst(bereich, dienst, id, daten = {}) { let p; try { p = this._hass.callService(bereich, dienst, daten, {entity_id: id}); } catch (e) { p = Promise.reject(e); } Promise.resolve(p).catch(() => this._meldung(this._t().geklappt)); }
  _meldung(t) { if (!this._da) return; this._e.melde.innerHTML = `<div class="meldung kurz">${esc(t)}</div>`; clearTimeout(this._mt); this._mt = setTimeout(() => { if (this._da) this._e.melde.innerHTML = ''; }, 3500); }
}
customElements.get('hausmodell-karte') || customElements.define('hausmodell-karte', HausmodellKarte);
setzeSprache(document.documentElement.lang || 'de'); (window.customCards ||= []).push({type: 'hausmodell-karte', name: T.kartenname, description: T.beschreibung});
