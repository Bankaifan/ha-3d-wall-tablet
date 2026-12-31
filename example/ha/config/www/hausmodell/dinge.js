/* Andere Geräte als Lampen: Art, Symbol, Text und erlaubte Dienste kommen allein aus Domain, device_class und Zustand. */
import {T} from './texte.js?v=346510bf0f';
import {esc, tot, totText, zahl, komma, name} from './werte.js?v=346510bf0f';

/** Gruppe und Symbol des Filters */
export const GRUPPEN = [['licht', 'lampe'], ['geraet', 'stecker'], ['rollo', 'rollos'], ['klima', 'thermo'], ['sicher', 'sicherheit']];
/** Bis zu so vielen Knöpfen je Stockwerk ist immer alles zu sehen */
export const VIEL = 12;
const ART = { // Symbol, Gruppe
  schalter: ['stecker', 'geraet'], luefter: ['luefter', 'geraet'], medien: ['tv', 'geraet'], sauger: ['sauger', 'geraet'], aktion: ['pfeil', 'geraet'], rollo: ['rollos', 'rollo'], tor: ['tor', 'rollo'],
  klima: ['thermo', 'klima'], wert: ['thermo', 'klima'], schloss: ['zu', 'sicher'], melder: ['kontakt', 'sicher']};
const DOMAIN = {switch: 'schalter', input_boolean: 'schalter', humidifier: 'schalter', fan: 'luefter', media_player: 'medien', vacuum: 'sauger', scene: 'aktion', script: 'aktion', button: 'aktion', climate: 'klima', water_heater: 'klima', lock: 'schloss', binary_sensor: 'melder'};
const MELDER = { // Symbol, Text in T.melder, rot
  window: ['kontakt', 'offen'], door: ['kontakt', 'offen'], opening: ['kontakt', 'offen'], garage_door: ['tor', 'offen'], motion: ['person', 'bewegung'], occupancy: ['person', 'jemand'], presence: ['person', 'jemand'],
  smoke: ['rauch', 'rauch', 1], gas: ['rauch', 'gas', 1], carbon_monoxide: ['rauch', 'co', 1], moisture: ['warnung', 'wasser', 1]};
const klasse = e => e?.attributes?.device_class, bereich = id => id.split('.')[0], kann = (e, bit) => ((zahl(e?.attributes?.supported_features) || 0) & bit) > 0;
const eigen = (o, k) => Object.hasOwn(o, k) ? o[k] : undefined;

export const art = (id, e) => bereich(id) === 'cover' ? ['garage', 'door', 'gate'].includes(klasse(e)) ? 'tor' : 'rollo' : eigen(DOMAIN, bereich(id)) || 'wert';
export const gruppe = (id, e) => ART[art(id, e)][1];
/** Das Symbol zeigt den Zustand mit: Rollo oben oder unten, Fenster und Tor offen, Störung */
export const zeichen = (id, e) => {
  const a = art(id, e), s = e?.state, p = a === 'rollo' ? position(e) : null, m = a === 'melder' ? eigen(MELDER, klasse(e))?.[0] || 'kontakt' : '';
  if ((a === 'schloss' && s === 'jammed') || (a === 'sauger' && s === 'error')) return 'warnung'; if (a === 'schloss') return s === 'locked' ? 'zu' : 'offen';
  if (m) return m === 'kontakt' && s === 'on' && eigen(MELDER, klasse(e)) ? 'kontaktauf' : m === 'tor' && s === 'on' ? 'torauf' : m; if (a === 'tor') return tot(e) || s === 'closed' ? 'tor' : 'torauf';
  return p === 0 ? 'rollozu' : p === 100 ? 'rolloauf' : ART[a][0];
};
/** Rot: dieselben Fälle wie auf der Startseite, dazu Gas und Wasser */
export const alarm = (id, e) => art(id, e) === 'schloss' ? ['unlocked', 'open', 'opening', 'jammed'].includes(e?.state) : art(id, e) === 'melder' && e?.state === 'on' && !!eigen(MELDER, klasse(e))?.[2];
/** Reihenfolge in der Tafel: Rauch, Gas, Wasser, dann das Schloss (beides rot), dann was offen steht oder Hilfe braucht, dann der Rest */
export const rang = (id, e) => alarm(id, e) ? +(art(id, e) === 'schloss') : aktiv(id, e) && zeichen(id, e) !== 'person' && (['tor', 'melder', 'schloss'].includes(art(id, e)) || e.state === 'error') ? 2 : 3;
/** Tut es gerade etwas, das man wissen will? */
export const aktiv = (id, e) => {
  if (tot(e)) return false; const s = e.state;
  return {schalter: s === 'on', luefter: s === 'on', medien: s === 'playing', sauger: ['cleaning', 'returning', 'error'].includes(s), aktion: s === 'on', rollo: s === 'opening' || s === 'closing', tor: s !== 'closed', klima: ['heating', 'cooling'].includes(e.attributes?.hvac_action), wert: false, schloss: s !== 'locked', melder: s === 'on'}[art(id, e)];
};
/** Für die Übersicht: was immer läuft und eine Rückfrage hat, etwa der Kühlschrank, ist keine Nachricht, und Bewegung im bewohnten Haus auch nicht */
export const regt = (d, e) => aktiv(d.entitaet, e) && !(d.bestaetigen && art(d.entitaet, e) === 'schalter') && zeichen(d.entitaet, e) !== 'person';
/** Direkt schalten darf nur, was ein einfacher Schalter ist und keine Rückfrage braucht */
export const direkt = (d, e) => ['schalter', 'luefter'].includes(art(d.entitaet, e)) && !d.bestaetigen;
export const dingName = (d, e) => d.name || name(e, d.entitaet);
const grad = v => `${komma(v, v % 1 ? 1 : 0).replace('-', '−')}°`;
/** Kurzer Wert für den Knopf, sonst null */
export function kurzwert(id, e) {
  if (tot(e)) return null; const a = art(id, e), n = a === 'klima' ? zahl(e.attributes?.current_temperature) : a === 'wert' ? zahl(e.state) : null; if (n === null) return null;
  if (a === 'klima' || klasse(e) === 'temperature') return grad(Math.round(n * 10) / 10); const u = String(e.attributes?.unit_of_measurement ?? '').slice(0, 6); const k = komma(n, Math.abs(n) < 10 && n % 1 ? 1 : 0); return u === '%' ? T.prozent(k) : u ? `${k} ${u}` : k;
}
export const position = e => { if (tot(e)) return null; const p = zahl(e.attributes?.current_position); return p !== null ? Math.min(100, Math.max(0, p)) : {open: 100, closed: 0}[e.state] ?? null; };
export function text(id, e) {
  if (tot(e)) return totText(e); const s = e.state, p = position(e), x = e.attributes || {};
  switch (art(id, e)) {
    case 'schalter': case 'luefter': return {on: T.an, off: T.aus}[s] || '–';
    case 'medien': return s === 'playing' && x.media_title ? String(x.media_title) : T.medien[s] || '–';
    case 'sauger': return T.saugerKurz[s] || '–';
    case 'rollo': case 'tor': return T.faehrt[s] || (p === null ? '–' : p >= 100 ? T.offen : p <= 0 ? T.zu : T.teilsOffen(T.prozent(Math.round(p))));
    case 'klima': { const z = zahl(x.temperature), i = zahl(x.current_temperature), m = T.klima[x.hvac_action] || T.klima[s] || '–'; return [i === null ? '' : T.imRaum(grad(i)), z !== null && s !== 'off' ? T.ziel(grad(z)) : '', m].filter(Boolean).join(', '); }
    case 'schloss': return T.schloss[s] || '–';
    case 'melder': { const [an, ruhig] = T.melder[eigen(MELDER, klasse(e))?.[1] || 'sonst']; return s === 'on' ? an : s === 'off' ? ruhig : '–'; }
    case 'aktion': return s === 'on' ? T.laeuft : T.bereit;
    default: return kurzwert(id, e) ?? '–';
  }
}

/** Einzige Stelle, die Dienste für diese Geräte kennt: [Bereich, Dienst, Daten] oder null, wenn es gerade nicht geht */
export function dienst(id, e, was, wert) {
  if (tot(e)) return null; const b = bereich(id), x = e.attributes || {}, a = art(id, e), n = zahl(wert), s = e.state;
  if (a === 'schalter' || a === 'luefter') return was === 'um' && (s === 'on' || s === 'off') ? [b, s === 'on' ? 'turn_off' : 'turn_on', {}] : was === 'regler' && a === 'luefter' && n !== null ? [b, 'set_percentage', {percentage: n}] : null;
  if (a === 'rollo' || a === 'tor') return {auf: kann(e, 1) && [b, 'open_cover', {}], zu: kann(e, 2) && [b, 'close_cover', {}], halt: kann(e, 8) && [b, 'stop_cover', {}], regler: a === 'rollo' && kann(e, 4) && n !== null && [b, 'set_cover_position', {position: n}]}[was] || null;
  if (a === 'medien') return {play: kann(e, 1 | 16384) && [b, 'media_play_pause', {}], an: kann(e, 128) && [b, 'turn_on', {}], aus: kann(e, 256) && [b, 'turn_off', {}], regler: kann(e, 4) && n !== null && [b, 'volume_set', {volume_level: n / 100}]}[was] || null;
  if (a === 'sauger') return {start: kann(e, 8192) && [b, 'start', {}], pause: kann(e, 4) && [b, 'pause', {}], station: kann(e, 16) && [b, 'return_to_base', {}]}[was] || null;
  if (a === 'klima' && b === 'climate') {
    const z = zahl(x.temperature), st = zahl(x.target_temp_step) || .5, modi = Array.isArray(x.hvac_modes) ? x.hvac_modes : [];
    if (was === 'waermer' || was === 'kuehler') { if (z === null || s === 'off') return null; const t = Math.round(Math.min(zahl(x.max_temp) ?? 30, Math.max(zahl(x.min_temp) ?? 5, z + (was === 'waermer' ? st : -st))) * 100) / 100; return t === z ? null : [b, 'set_temperature', {temperature: t}]; }
    if (was === 'aus') return s !== 'off' && modi.includes('off') ? [b, 'set_hvac_mode', {hvac_mode: 'off'}] : null;
    if (was === 'an') { const m = ['auto', 'heat', 'heat_cool', 'cool'].find(q => modi.includes(q)); return s === 'off' && m ? [b, 'set_hvac_mode', {hvac_mode: m}] : null; }
  }
  if (a === 'schloss') return was === 'ab' && s !== 'locked' ? [b, 'lock', {}] : null; // aufschließen gibt es nur auf der Seite Sicherheit
  if (a === 'aktion') return was === 'los' ? [b, b === 'button' ? 'press' : 'turn_on', {}] : null;
  return null;
}

/** Was in der Übersicht zu sehen ist: wenig zeigt alles, viel nur Lampen und was gerade etwas tut */
export function sichtbar(c) {
  const im = id => c.haus.raeume.find(r => r.id === id)?.stock === c.stock, lampen = c.haus.lampen.filter(l => im(l.raum)), dinge = c.haus.dinge.filter(d => im(d.raum));
  const eng = lampen.length + dinge.length > VIEL, z = d => c.z(d.entitaet), rot = d => alarm(d.entitaet, z(d)); let l = lampen, d = dinge;
  if (c.wahl.length) { l = lampen.filter(x => !eng || c.wahl.includes(x.raum)); d = dinge.filter(x => !eng || c.wahl.includes(x.raum) || rot(x)); }
  else if (c.gruppe) { l = c.gruppe === 'licht' ? lampen : []; d = dinge.filter(x => gruppe(x.entitaet, z(x)) === c.gruppe || rot(x)); }
  else if (eng) d = dinge.filter(x => x.immer || x.entitaet === c.ding || regt(x, z(x)));
  const n = l.length + d.length; return {lampen: l, dinge: d, alle: dinge, eng, groesse: n > 18 ? 'klein' : n > 10 ? 'mittel' : ''};
}

/** Bedienung eines Geräts für die Tafel rechts */
export function bedienung(c, d, taste) {
  const id = d.entitaet, e = c.z(id), a = art(id, e), k = 'db_', geht = (was, w) => !!dienst(id, e, was, w), n = dingName(d, e);
  const t = (was, txt, sym, {sicher = false, breit = false} = {}) => { const arg = `${id}|${was}`, scharf = c.sicher === arg; return taste(k + was, sicher ? 'ding_sicher' : 'ding_tu', {arg, sym: scharf ? 'warnung' : sym, text: scharf ? T.wirklich : txt, klasse: `${breit ? 'breit' : ''} ${scharf ? 'warn' : ''}`, aus: !geht(was), label: `${n}: ${scharf ? T.wirklichTun(txt) : txt}`}); };
  const regler = (wert, name) => `<label class="reglerzeile breit" data-k="${k}rl"><span class="leise">${name}</span><input type="range" min="0" max="100" value="${Math.round(wert)}" data-k="${k}regler" data-regler="${esc(id)}" aria-label="${esc(name)} ${esc(n)}"></label>`;
  const x = e?.attributes || {}, p = position(e), l = zahl(x.volume_level), f = zahl(x.percentage); let h = '';
  if (a === 'schalter' || a === 'luefter') h = t('um', e?.state === 'on' ? T.ausschalten : T.einschalten, zeichen(id, e), {sicher: !!d.bestaetigen, breit: true}) + (a === 'luefter' && e?.state === 'on' && f !== null && kann(e, 1) ? regler(f, T.staerke) : '');
  else if (a === 'rollo') h = `<div class="drei breit" data-k="${k}d">${t('auf', T.auf, 'hoch')}${t('halt', T.halt, 'stopp')}${t('zu', T.machZu, 'runter')}</div>${p !== null && geht('regler', 50) ? regler(p, T.offenRegler) : ''}`;
  else if (a === 'tor') h = t('auf', T.oeffnen, 'hoch', {sicher: true}) + t('zu', T.schliessen, 'runter', {sicher: true}) + (kann(e, 8) ? t('halt', T.anhalten, 'stopp', {breit: true}) : '');
  else if (a === 'medien') h = (['off', 'standby'].includes(e?.state) ? t('an', T.einschalten, 'tv', {breit: true}) : t('play', e?.state === 'playing' ? T.pause : T.weiter, e?.state === 'playing' ? 'pause' : 'pfeil', {breit: true}) + t('aus', T.ausschalten, 'aus', {breit: true})) + (l !== null && !tot(e) && kann(e, 4) ? regler(l * 100, T.lautstaerke) : '');
  else if (a === 'sauger') h = (e?.state === 'cleaning' ? t('pause', T.pause, 'pause') : t('start', T.saugen, 'sauger')) + t('station', T.station, 'station');
  else if (a === 'klima' && bereich(id) === 'climate') h = t('kuehler', T.kuehler, 'runter') + t('waermer', T.waermer, 'hoch') + (e?.state === 'off' ? t('an', T.einschalten, 'thermo', {breit: true}) : t('aus', T.ausschalten, 'aus', {breit: true}));
  else if (a === 'schloss') h = t('ab', T.abschliessen, 'zu', {breit: true});
  else if (a === 'aktion') h = t('los', T.starten, 'pfeil', {breit: true, sicher: !!d.bestaetigen});
  return `<div class="karte" data-k="ding_karte" style="display:grid;gap:16px"><div class="stand">${esc(text(id, e))}</div>${h ? `<div class="zwei" data-k="ding_tasten">${h}</div>` : ''}</div>`;
}
