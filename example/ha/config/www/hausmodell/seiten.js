/* Vorlagen der Seiten. Reine Funktionen: Zustand hinein, HTML heraus. Rufen nie einen Dienst auf. */
import {T} from './texte.js?v=346510bf0f';
import {esc, tot, fehlt, totText, zahl, komma, name, uhr, preise, billigste} from './werte.js?v=346510bf0f';
import {symbol, gibtSymbol, WETTER} from './gestaltung.js?v=346510bf0f';
import {naechster, inVieleck} from './innen3d.js?v=346510bf0f';
import * as G from './dinge.js?v=346510bf0f';

/** Seiten, für die es in haus.json etwas gibt. Eine leere Seite und ihre Taste entfallen. */
export const seiten = ({rollos, geraete: g}) => ['raeume', ...(rollos.length ? ['rollos'] : []), ...(g.verbrauch || g.preis || g.akku || g.auto || g.wallbox ? ['energie'] : []), ...(g.schloss || g.kamera || g.rauch || g.konsole || g.personen.length ? ['sicherheit'] : [])];

/** Einzige Stelle, die Tasten baut. sig ändert sich, wenn die Taste etwas anderes bedeutet: dann greift die Tippsperre neu. */
export function taste(k, tu, {arg = '', sym, text = '', klasse = '', aus = false, sig = text, extra = '', label} = {}) {
  return `<button type="button" data-k="${esc(k)}" data-tu="${tu}" data-arg="${esc(arg)}" data-sig="${esc(`${tu}|${arg}|${sig}|${aus ? 0 : 1}`)}" class="${klasse}" ${aus ? 'disabled' : ''} ${label ? `aria-label="${esc(label)}"` : ''} ${extra}>${sym ? symbol(sym) : ''}${text ? `<span class="kurz">${esc(text)}</span>` : ''}</button>`;
}
const leiste = (c, mitStart) => `<nav class="leiste" data-k="leiste">${[...(mitStart ? ['start'] : []), ...seiten(c.haus)].map(id => taste((mitStart ? 'n_' : 's_') + id, 'seite', {arg: id, sym: id, text: T.seiten[id], extra: c.seite === id ? 'aria-current="page"' : ''})).join('')}</nav>`;
const kopf = (c, t) => `<header class="kopf"><h1 class="kurz">${esc(t)}</h1><span class="zeit">${zeit(c.ort)}</span></header>`;
const zeit = o => `${o.stunde}:${String(o.minute).padStart(2, '0')}`;
const grad = v => v === null ? '–' : `${komma(Math.round(v) || 0).replace('-', '−')}°`;
const an = c => c.haus.lampen.filter(l => c.z(l.entitaet)?.state === 'on').length;
const lampenName = (c, l) => name(c.z(l.entitaet), c.haus.raeume.find(r => r.id === l.raum)?.name || T.lampe);
export const dimmbar = e => (Array.isArray(e?.attributes?.supported_color_modes) ? e.attributes.supported_color_modes : []).some(m => m !== 'onoff' && m !== 'unknown');

/** Strompreis heute: {liste, jetzt, tief, vorbei, rest} */
export function preisTag(c) {
  const e = c.g.preis && c.z(c.g.preis), liste = tot(e) ? null : preise(e.attributes?.today); if (!liste) return null;
  const h = c.ort.stunde + c.ort.minute / 60, i = Math.max(0, liste.findIndex(p => h < p.bis)), tief = billigste(liste); return {liste, i, tief, vorbei: tief.bis <= h, laeuft: tief.von <= h && h < tief.bis, rest: billigste(liste.slice(i)), h};
}
export const ct = v => `${komma(v, 1)} ct`;
const spanne = p => T.spanne(uhr(p.von), uhr(p.bis));

export function hinweise(c) {
  const r = [], g = c.g, rauch = c.z(g.rauch), s = c.z(g.schloss), v = c.z(g.sauger), p = preisTag(c), leute = g.personen.map(x => c.z(x));
  if (rauch?.state === 'on') r.push([T.rauchDa, 'rauch', 'sicherheit', 'warn']);
  if (['unlocked', 'open', 'opening'].includes(s?.state)) r.push([T.tuerOffen, 'offen', 'sicherheit', 'warn']);
  if (s?.state === 'jammed') r.push([T.schlossKlemmt, 'warnung', 'sicherheit', 'warn']);
  if (g.rauch && tot(rauch)) r.push([T.rauchWeg, 'warnung', 'sicherheit', '']);
  if (v?.state === 'error') r.push([T.brauchtHilfe(name(v, T.sauger)), 'sauger', 'raeume', '']);
  if (leute.length && leute.every(x => !tot(x) && x.state !== 'home') && an(c)) r.push([T.keinerDa(an(c)), 'lampe', 'raeume', '']);
  if (v?.state === 'cleaning') r.push([T.saugt(name(v, T.sauger)), 'sauger', 'raeume', '']);
  if (p?.laeuft) r.push([T.stromGuenstig(ct(p.tief.ct)), 'energie', 'energie', '']); else if (p && !p.vorbei && p.tief.von - p.h <= 6) r.push([T.stromAb(T.volleUhr(uhr(p.tief.von))), 'energie', 'energie', '']);
  return r.slice(0, 3);
}

export function start(c) {
  const g = c.g, w = c.z(g.wetter), t = tot(w) ? null : zahl(w.attributes?.temperature), m = c.vorhersage, o = c.ort, s = c.z(g.schloss), a = c.z(g.akku), sch = c.schilder, offen = ['unlocked', 'open', 'opening', 'jammed'].includes(s?.state);
  const schloss = T.tuerschild[s?.state] || (tot(s) ? totText(s) : '–'), zeichen = {locked: 'zu', locking: 'zu', unlocking: 'offen', unlocked: 'offen', open: 'offen', opening: 'offen'}[s?.state] || 'warnung', mw = m && T.wetter[m.condition], hi = zahl(m?.temperature), lo = zahl(m?.templow);
  return `<div class="uhr" data-k="uhr"><div class="zeit">${zeit(o)}</div><div class="datum">${T.datum(o.wochentag, o.tag, T.monate[o.monat - 1])}</div>${g.wetter ? `<div class="wetter">${symbol(tot(w) ? 'wolke' : WETTER[w.state] || 'wolke')}<b>${grad(t)}</b><span class="kurz">${tot(w) ? totText(w) : T.wetter[w.state] || '–'}</span></div>${mw ? `<div class="leise kurz">${T.morgen(mw, lo === null ? grad(hi) : T.temperaturen(grad(lo), grad(hi)))}</div>` : ''}` : ''}</div>
  <div class="hinweise" data-k="hinweise">${hinweise(c).map(([x, sy, z, k]) => taste('h_' + x, 'seite', {arg: z, sym: sy, text: x, klasse: k})).join('')}</div>
  ${g.schloss && sch.schloss ? taste('sch_tuer', 'seite', {arg: 'sicherheit', sym: zeichen, text: schloss, klasse: 'schild ' + (offen ? 'offen' : ''), sig: '', label: `${T.haustuer}: ${schloss}`, extra: `style="left:${sch.schloss[0]}px;top:${sch.schloss[1]}px"`}) : ''}
  ${(g.akku || c.autoOffen.length) && sch.auto && c.autoDa ? taste('sch_auto', 'seite', {arg: 'energie', sym: 'auto', text: offenText(c) || ladung(a), klasse: 'schild ' + (c.autoOffen.length ? 'offen' : ''), sig: '', label: `${T.auto}: ${offenText(c) || ladung(a)}`, extra: `style="left:${sch.auto[0]}px;top:${sch.auto[1]}px"`}) : ''}
  ${leiste(c, false)}`;
}
/** Offene Türen und Klappen am Auto */
const offenText = c => c.autoOffen.length > 1 ? T.autoOffenN(c.autoOffen.length) : c.autoOffen.length ? T.autoOffen(c.autoOffen[0].name) : '';
const ladung = e => { const n = tot(e) ? null : zahl(e.state); return n === null ? totText(e) : T.prozent(komma(Math.round(n))); };

function lampenzeile(c, l) {
  const e = c.z(l.entitaet), t = tot(e), ein = e?.state === 'on', h = zahl(e?.attributes?.brightness), p = ein && h !== null ? Math.max(1, Math.round(h / 2.55)) : null, n = lampenName(c, l);
  return `<div class="lampe" data-k="z_${l.entitaet}"><div class="kurz"><b class="kurz">${esc(n)}</b><div class="leise kurz">${t ? totText(e) : ein ? (p !== null && dimmbar(e) ? T.anMit(T.prozent(p)) : T.an) : e.state === 'off' ? T.aus : '–'}</div></div>${taste('l_' + l.entitaet, 'lampe', {arg: l.entitaet, text: t ? '–' : ein ? T.knopfAus : T.knopfAn, klasse: ein ? 'an' : '', aus: t, label: ein ? T.schalteAus(n) : T.schalteAn(n)})}${!t && ein && dimmbar(e) ? `<input type="range" min="1" max="100" value="${p ?? 100}" data-k="r_${l.entitaet}" data-regler="${l.entitaet}" aria-label="${esc(T.helligkeit(n))}">` : ''}</div>`;
}
export function konsole(c, ort) {
  const e = c.z(c.g.konsole), t = tot(e), zu = e?.state === 'on', text = t ? totText(e) : zu ? T.gesperrt : e.state === 'off' ? T.freigegeben : '–';
  return `<div class="zeile" data-k="konsole_${ort}">${symbol('spiel')}<div><h2 class="kurz">${T.konsole}</h2><div class="leise kurz">${text}</div></div></div>${zu ? taste('ko_' + ort, 'pin', {text: T.freigeben, sym: 'offen'}) : taste('ko_' + ort, 'konsole_zu', {text: T.sperren, sym: 'zu', aus: t || e.state !== 'off'})}`;
}
/** Symbol eines Kameraziels: angegeben, sonst nach der id geraten */
const zielSymbol = (id, k) => gibtSymbol(k.symbol) ? k.symbol : {fernseher: 'tv', waschmaschine: 'wasch'}[id] || 'kamera';
const fahrten = c => c.fahrt ? taste('f_heim', 'fahrt', {sym: 'haus3d', text: T.ganzesHaus}) : Object.entries(c.haus.kameraziele).filter(([, k]) => k.name).map(([id, k]) => taste('f_' + id, 'fahrt', {arg: id, sym: zielSymbol(id, k), text: k.name})).join('');
/** Knopf auf dem Plan. Rund: ein Tipp schaltet. Eckig: ein Tipp öffnet die Bedienung rechts. */
function dingpunkt(c, d) {
  const id = d.entitaet, e = c.z(id), t = tot(e), w = G.kurzwert(id, e), da = G.direkt(d, e) && !t, n = G.dingName(d, e);
  return taste('p_' + id, da ? 'ding_um' : 'ding', {arg: id, sym: w === null ? G.zeichen(id, e) : undefined, text: w ?? '', sig: da ? e.state : 'zeig', klasse: `${G.direkt(d, e) ? '' : 'oeffnet'} ${w !== null ? 'zahl' : ''} ${t ? 'tot' : G.alarm(id, e) ? 'warn' : G.aktiv(id, e) ? 'an' : ''} ${c.ding === id ? 'gewaehlt' : ''}`, label: `${n}: ${G.text(id, e)}`, extra: `data-lage="d:${esc(id)}"`});
}
/** Zeile in der Tafel: öffnet immer die Bedienung, schaltet nie */
function dingzeile(c, d) {
  const id = d.entitaet, e = c.z(id), k = 'dz_' + id;
  return `<button type="button" data-k="${esc(k)}" data-tu="ding" data-arg="${esc(id)}" data-sig="ding|${esc(id)}" class="ding ${tot(e) ? '' : G.alarm(id, e) ? 'warn' : G.aktiv(id, e) ? 'an' : ''}">${symbol(G.zeichen(id, e))}<span class="kurz"><b class="kurz">${esc(G.dingName(d, e))}</b><span class="leise kurz">${esc(G.text(id, e))}</span></span></button>`;
}
/** Lampen und Geräte eines Raums, Rotes zuerst. mitte steht zwischen Lampen und übrigen Geräten. */
function inhalt(c, id, mitte = '') {
  const lampen = c.haus.lampen.filter(l => l.raum === id), dinge = ordne(c, c.haus.dinge.filter(d => d.raum === id)), rot = dinge.filter(d => rang(c, d) < 2).length;
  return dinge.slice(0, rot).map(d => dingzeile(c, d)).join('') + (lampen.length + dinge.length ? lampen.map(l => lampenzeile(c, l)).join('') : NICHTS()) + mitte + dinge.slice(rot).map(d => dingzeile(c, d)).join('');
}
const rang = (c, d) => G.rang(d.entitaet, c.z(d.entitaet)), ordne = (c, l) => l.sort((a, b) => rang(c, a) - rang(c, b)), NICHTS = () => `<p class="leise" data-k="keine">${T.nichtsHier}</p>`;
function tafel(c) {
  const ding = c.ding && c.haus.dinge.find(d => d.entitaet === c.ding);
  if (ding) return `<h2 data-k="ding_titel">${esc(G.dingName(ding, c.z(ding.entitaet)))}</h2>${G.bedienung(c, ding, taste)}${taste('ding_zu', 'ding', {arg: '', text: T.zurueck, sym: 'zurueck'})}`;
  if (c.fahrt) {
    const k = c.haus.kameraziele[c.fahrt], r = c.haus.raeume.find(q => q.stock === k.stock && inVieleck(k.ziel[0], k.ziel[1], q.flaeche)), ko = c.fahrt === 'fernseher' && c.g.konsole, h = ko ? `<div class="karte" data-k="k_ko" style="display:grid;gap:14px">${konsole(c, 'tv')}</div>` : '';
    return `<h2>${esc(k.name)}</h2>${fahrten(c)}${h}${r ? inhalt(c, r.id) : h ? '' : NICHTS()}`;
  }
  const st = c.haus.stockwerke.find(s => s.id === c.stock), v = c.z(c.g.sauger), vt = tot(v), im = st.sauger, w = c.wahl.map(id => c.haus.raeume.find(r => r.id === id)), vn = name(v, T.sauger), f = zahl(v?.attributes?.supported_features) || 0, vs = vt ? totText(v) : T.saugerIst[v.state] || '–';
  if (!w.length) {
    const {alle} = G.sichtbar(c), rot = c.haus.dinge.filter(d => rang(c, d) < 2), los = ordne(c, [...rot, ...alle.filter(d => rang(c, d) > 1 && G.regt(d, c.z(d.entitaet)) && !(im && d.entitaet === c.g.sauger))]), zeigt = Math.max(3, rot.length), ls = c.haus.lampen.filter(l => c.haus.raeume.find(r => r.id === l.raum).stock === c.stock), n = ls.filter(l => c.z(l.entitaet)?.state === 'on').length, weg = ls.filter(l => tot(c.z(l.entitaet))).length;
    if (c.gruppe) return `<h2>${esc(st.name)}: ${T.gruppen[c.gruppe]}</h2>${c.gruppe === 'licht' ? rot.map(d => dingzeile(c, d)).join('') + ls.map(l => lampenzeile(c, l)).join('') : ordne(c, [...rot, ...alle.filter(d => rang(c, d) > 1 && G.gruppe(d.entitaet, c.z(d.entitaet)) === c.gruppe)]).map(d => dingzeile(c, d)).join('')}`;
    return `<h2>${esc(st.name)}</h2>${los.slice(0, rot.length).map(d => dingzeile(c, d)).join('')}${ls.length ? `<div class="karte" data-k="k_ue"><div class="gross">${T.vonAllen(n, ls.length)}</div><div class="leise">${T.lampenAn}${weg ? `, ${T.lampenWeg(weg)}` : ''}</div></div>` : ''}${los.slice(rot.length, zeigt).map(d => dingzeile(c, d)).join('')}${los.length > zeigt ? `<p class="leise" data-k="mehr">${T.weitere(los.length - zeigt)}</p>` : ''}${im ? `<div class="karte" data-k="k_sa"><div class="zeile">${symbol('sauger')}<div><b class="kurz">${esc(vn)}</b><div class="leise kurz">${vs}</div></div></div></div>${sauger(v, vt, f)}` : ''}<p class="leise">${im ? T.tippSaugen : T.tippRaum} ${T.tippKnoepfe}</p>${fahrten(c)}`;
  }
  const saugen = im ? `${v?.state === 'docked' ? '' : `<p class="leise" data-k="k_hs">${esc(vn)} ${vs}</p>`}${taste('saugen', 'saugen', {arg: w.map(r => r.id).join(','), text: T.hierSaugen, sym: 'sauger', aus: vt || !w.every(r => c.saugbar(r)) || !(f & 16384)})}` : '';
  return `<h2 data-k="t_wahl">${esc(w.map(r => r.name).join(', '))}</h2>${w.length === 1 ? inhalt(c, w[0].id, saugen) : saugen}${taste('leer', 'wahl_leer', {text: T.auswahlWeg, sym: 'x'})}`;
}
const sauger = (v, t, f) => `<div class="zwei" data-k="k_sk">${v?.state === 'paused' ? taste('sa_1', 'sauger', {arg: 'start', text: T.weiter, sym: 'sauger', aus: t || !(f & 8192)}) : taste('sa_1', 'sauger', {arg: 'pause', text: T.pause, sym: 'pause', aus: t || v.state !== 'cleaning' || !(f & 4)})}${taste('sa_2', 'sauger', {arg: 'return_to_base', text: T.station, sym: 'station', aus: t || v.state === 'docked' || v.state === 'returning' || !(f & 16)})}</div>`;

export function raeume(c) {
  const rs = c.haus.raeume.filter(r => r.stock === c.stock), da = G.sichtbar(c), ls = da.lampen, gr = G.GRUPPEN.filter(([g]) => g === 'licht' ? rs.some(r => c.haus.lampen.some(l => l.raum === r.id)) : da.alle.some(d => G.gruppe(d.entitaet, c.z(d.entitaet)) === g)), a = naechster(c.haus, c.stock);
  const links = c.drei === false ? `<div class="liste" data-k="liste">${c.haus.stockwerke.map(s => `<h2 data-k="ls_${s.id}" style="grid-column:1/-1">${esc(s.name)}</h2>${c.haus.lampen.filter(l => c.haus.raeume.find(r => r.id === l.raum).stock === s.id).map(l => lampenzeile(c, l)).join('')}${c.haus.dinge.filter(d => c.haus.raeume.find(r => r.id === d.raum)?.stock === s.id).map(d => dingzeile(c, d)).join('')}`).join('')}</div>`
    : `<div class="links" data-k="links"><div class="ansicht" data-k="ansicht"><canvas data-k="leinwand" data-fest aria-label="${T.hausInnen}"></canvas><div class="punkte ${da.groesse}" data-k="punkte">${rs.map(r => `<span data-k="n_${r.id}" data-lage="n:${r.id}" class="${c.wahl.includes(r.id) ? 'gewaehlt' : ''}">${esc(r.name)}</span>`).join('')}${ls.map(l => { const e = c.z(l.entitaet), t = tot(e), ein = e?.state === 'on'; return taste('p_' + l.entitaet, 'lampe', {arg: l.entitaet, sym: t ? 'strich' : 'lampe', klasse: t ? 'tot' : ein ? 'an' : '', sig: t ? 'weg' : ein, label: `${lampenName(c, l)}: ${t ? totText(e) : ein ? T.an : T.aus}`, extra: `data-lage="l:${l.entitaet}"`}); }).join('')}${da.dinge.map(d => dingpunkt(c, d)).join('')}</div>${a ? taste('mini', 'stock', {arg: a.id, text: a.name, klasse: 'mini', label: T.stockZeigen(a.name)}) : ''}</div>${da.alle.length ? `<div class="filter" data-k="filter" role="group" aria-label="${T.wasZeigen}">${[['', 'raeume'], ...gr].map(([g, sy]) => { const t = g ? T.gruppen[g] : da.eng ? T.wichtiges : T.alles; return taste('g_' + (g || 'alles'), 'gruppe', {arg: g, sym: sy, text: t, label: T.zeigen(t), sig: g, extra: `aria-pressed="${(c.gruppe || '') === g}"`}); }).join('')}</div>` : ''}</div>`;
  return `${kopf(c, T.seiten.raeume)}<main class="raeume" data-k="raeume">${links}<div class="tafel" data-k="tafel">${c.drei === false && !c.ding ? `${c.g.sauger ? `<h2>${T.sauger}</h2>${sauger(c.z(c.g.sauger), tot(c.z(c.g.sauger)), zahl(c.z(c.g.sauger)?.attributes?.supported_features) || 0)}` : ''}<p class="leise">${T.kein3d}</p>` : tafel(c)}</div></main>${leiste(c, true)}`;
}

/** 0 = zu, 100 = offen; null = unbekannt */
export const rolloPos = e => { if (tot(e)) return null; const p = zahl(e.attributes?.current_position); return p !== null ? Math.min(100, Math.max(0, p)) : {open: 100, closed: 0}[e.state] ?? null; };
const RH = 190, rolloFenster = (c, r) => c.haus.fenster.find(x => x.id === r.fenster), rolloBreite = (c, r) => { const f = rolloFenster(c, r); return Math.round((f.bis - f.von) * 95); }, rolloPlatz = (b, m) => Math.max(170, Math.round(b * m) + 70);
/** Nur ein Stockwerk mit Rollos: größter Maßstab, bei dem alle Fenster ohne Scrollen Platz haben */
function massstab(c, rs, rand) {
  const B = c.breite - 56 - rand, H = c.hoehe - 276;
  for (let m = 2; m > .8; m -= .05) { let n = 1, x = 0; for (const r of rs) { const w = rolloPlatz(rolloBreite(c, r), m); if (x && x + 36 + w > B) { n++; x = w; } else x += (x ? 36 : 0) + w; } if (x <= B && n * (RH * m + 84) <= H) return m; }
  return .8;
}
function rollo(c, r, m) {
  const e = c.z(r.entitaet), t = tot(e), b = rolloBreite(c, r), H = RH, zug = c.zug?.id === r.entitaet ? c.zug.pos : null, pos = zug ?? rolloPos(e), genau = zug !== null || zahl(e?.attributes?.current_position) !== null, sf = zahl(e?.attributes?.supported_features) || 0;
  const text = t ? totText(e) : pos === null ? '–' : (zug === null && e.state === 'opening' ? T.faehrtHoch : zug === null && e.state === 'closing' ? T.faehrtRunter : pos >= 100 ? T.offen : pos <= 0 ? T.zu : genau ? T.teilsOffen(T.prozent(Math.round(pos))) : T.offen);
  const teile = b > 300 ? 4 : b > 130 ? 2 : 1, hell = c.lage.licht === 'nacht' ? ['#18232c', '#121a1d'] : c.lage.licht === 'trueb' ? ['#6d7b84', '#46534c'] : ['#8fb4cc', '#5d7a55'], y = pos === null ? 0 : (H - 16) * (100 - pos) / 100;
  let lam = ''; for (let q = y - 12; q > 0; q -= 12) lam += `M8 ${(8 + q).toFixed(1)}H${b - 8}`;
  return `<section class="rollo" data-k="${r.entitaet}" style="width:${rolloPlatz(b, m)}px"><div class="titel"><b class="kurz">${esc(r.name)}</b><span class="leise kurz">${text}</span></div>
  <div class="fenster" data-k="w_${r.entitaet}" data-rollo="${sf & 4 && !t ? esc(r.entitaet) : ''}" style="width:${Math.round(b * m)}px;height:${Math.round(H * m)}px"><svg viewBox="0 0 ${b} ${H}" role="img" aria-label="${esc(r.name)}: ${text}"><rect width="${b}" height="${H}" rx="4" fill="#c9cdcb"/>${pos === null ? `<rect x="8" y="8" width="${b - 16}" height="${H - 16}" fill="#232b2f"/>` : `<rect x="8" y="8" width="${b - 16}" height="${H - 16}" fill="${hell[0]}"/><path d="M8 ${H - 62}q${b / 4}-26 ${b / 2 - 8}-4t${b / 2 - 8}-8V${H - 8}H8z" fill="${hell[1]}"/>${Array.from({length: teile - 1}, (_, i) => `<path d="M${b * (i + 1) / teile} 8V${H - 8}" stroke="#c9cdcb" stroke-width="7"/>`).join('')}<rect x="8" y="8" width="${b - 16}" height="${y.toFixed(1)}" fill="#8b9294"/><path d="${lam}" stroke="#6d7477" stroke-width="2"/>${y > 4 ? `<path d="M8 ${(8 + y - 2).toFixed(1)}H${b - 8}" stroke="#4d5356" stroke-width="4"/>` : ''}`}</svg></div>
  <div class="tasten">${taste('ra_' + r.entitaet, 'rollo', {arg: r.entitaet + '|open_cover', sym: 'hoch', aus: t || !(sf & 1), label: T.rolloAuf(r.name)})}${taste('rs_' + r.entitaet, 'rollo', {arg: r.entitaet + '|stop_cover', sym: 'stopp', aus: t || !(sf & 8), label: T.rolloHalt(r.name)})}${taste('rz_' + r.entitaet, 'rollo', {arg: r.entitaet + '|close_cover', sym: 'runter', aus: t || !(sf & 2), label: T.rolloZu(r.name)})}</div></section>`;
}
export function rollos(c) {
  const alle = c.haus.rollos, tot0 = !alle.some(r => !tot(c.z(r.entitaet))), reihen = [...c.haus.stockwerke].reverse().map(s => [s, alle.filter(r => rolloFenster(c, r).stock === s.id)]).filter(([, l]) => l.length), eins = reihen.length === 1, label = c.haus.stockwerke.length > 1 ? Math.min(150, Math.max(64, ...reihen.map(([s]) => s.name.length * 12))) : 0, m = eins ? massstab(c, alle, label && label + 36) : 1;
  const t = (k, d, text, sym) => { const scharf = c.sicher === 'alle|' + d; return taste(k, 'alle_rollos', {arg: d, text: scharf ? T.wirklich : text, sym: scharf ? 'warnung' : sym, klasse: scharf ? 'warn' : '', aus: tot0, label: scharf ? T.wirklichTun(text) : text}); };
  const knoepfe = alle.length > 1 ? `<div class="alle" data-k="alle">${t('alle_auf', 'open_cover', T.alleAuf, 'hoch')}${t('alle_zu', 'close_cover', T.alleZu, 'runter')}</div>` : '';
  return `${kopf(c, T.seiten.rollos)}<main class="rollos ${eins ? 'eins' : ''}" data-k="rollos">${reihen.map(([s, l], i) => `<div class="reihe" data-k="re_${s.id}">${label ? `<span class="stock kurz" style="width:${label}px">${esc(s.name)}</span>` : ''}<div class="rollofeld" data-k="rf_${s.id}">${l.map(r => rollo(c, r, m)).join('')}</div>${i || eins ? '' : knoepfe}</div>`).join('')}${eins ? knoepfe : ''}</main>${leiste(c, true)}`;
}

function kurve(c, p) {
  const B = 868, H = 400, l = 66, r = 10, o = 40, u = 74, {liste} = p, mn = Math.min(...liste.map(q => q.ct)), mx = Math.max(...liste.map(q => q.ct)), sp = Math.max(mx - mn, 2), X = h => l + h / 24 * (B - l - r), Y = v => o + (mx - v) / sp * (H - o - u), stufe = sp > 40 ? 20 : sp > 16 ? 10 : sp > 7 ? 5 : 2;
  let gitter = ''; for (let v = Math.ceil(mn / stufe) * stufe; v <= mx; v += stufe) gitter += `<path d="M${l} ${Y(v).toFixed(1)}H${B - r}" stroke="#3b474d"/><text x="${l - 10}" y="${(Y(v) + 7).toFixed(1)}" text-anchor="end">${komma(v)} ct</text>`;
  const linie = liste.map((q, i) => `${i ? 'V' : `M${X(q.von).toFixed(1)} `}${Y(q.ct).toFixed(1)}H${X(q.bis).toFixed(1)}`).join(''), t = p.vorbei ? p.rest : p.tief, tx = Math.min(B - 130, Math.max(l + 120, X((t.von + t.bis) / 2))), nx = Math.min(B - 40, Math.max(l + 30, X(p.h)));
  return `<svg viewBox="0 0 ${B} ${H}" role="img" aria-label="${T.preisHeute}">${gitter}<rect x="${X(t.von).toFixed(1)}" y="${Y(t.ct).toFixed(1)}" width="${Math.max(3, X(t.bis) - X(t.von)).toFixed(1)}" height="${(H - u + 6 - Y(t.ct)).toFixed(1)}" fill="var(--akzent)"/><path d="${linie}" fill="none" stroke="#dfe5e3" stroke-width="4" stroke-linejoin="round"/><path d="M${X(p.h).toFixed(1)} ${o - 6}V${H - u + 6}" stroke="var(--text)" stroke-width="2" stroke-dasharray="3 6"/><text class="nun" x="${nx.toFixed(1)}" y="24" text-anchor="middle">${T.jetzt}</text><text class="wichtig" x="${tx.toFixed(1)}" y="${H - u + 34}" text-anchor="middle">${T.kurzspanne(uhr(t.von), uhr(t.bis))}: ${ct(t.ct)}</text>${[0, 6, 12, 18, 24].map(h => `<text x="${X(h)}" y="${H - 8}" text-anchor="${h === 24 ? 'end' : h ? 'middle' : 'start'}">${T.volleUhr(uhr(h))}</text>`).join('')}</svg>`;
}
export function energie(c) {
  const g = c.g, v = c.z(g.verbrauch), pe = c.z(g.preis), a = c.z(g.akku), w = c.z(g.wallbox), au = c.z(g.auto), vn = tot(v) ? null : zahl(v.state), pn = tot(pe) ? null : zahl(pe.state), p = preisTag(c), ak = tot(a) ? null : zahl(a.state), wt = tot(w), ein = w?.state === 'on', kw = v?.attributes?.unit_of_measurement === 'kW';
  const watt = vn === null ? null : kw ? vn * 1000 : vn, autoText = c.autoOffen.length ? `<span class="warntext">${esc(T.autoOffen(c.autoOffen.map(o => o.name).join(', ')))}</span>` : tot(au) ? fehlt(au) ? T.autoTot : `${T.auto} –` : au.state === 'home' ? T.autoDa : T.autoWeg;
  const jetzt = (g.verbrauch ? `<div><div class="leise">${T.verbrauch}</div>${watt === null ? `<h2>${totText(v)}</h2>` : `<div class="gross">${Math.abs(watt) >= 10000 ? komma(watt / 1000, 1) + ' kW' : komma(Math.round(watt)) + ' W'}</div>`}</div>` : '') + (g.preis ? `<div><div class="leise">${T.preisJetzt}</div>${pn === null ? `<h2>${totText(pe)}</h2>` : `<div class="gross">${ct(pn * 100)}</div><div class="leise">${T.jeKwh}</div>`}</div>` : '');
  const noch = p?.vorbei && p.rest === p.liste[p.i], titel = !p ? '' : p.laeuft ? T.jetztGuenstig : noch ? T.guenstigBis(T.volleUhr(uhr(p.rest.bis))) : p.vorbei ? T.wiederGuenstig(spanne(p.rest)) : T.amGuenstigsten(spanne(p.tief));
  const auto = (g.akku || g.auto ? `${symbol('auto')}<div style="min-width:170px;max-width:360px">${g.akku ? `<div class="leise">${g.auto ? autoText : T.auto}</div><h2>${ak === null ? totText(a) : T.geladen(ladung(a))}</h2>` : `<h2>${autoText}</h2>`}</div>${g.akku ? `<div class="akku"><i style="width:${ak === null ? 0 : Math.min(100, Math.max(0, ak))}%"></i></div>` : ''}` : symbol('stecker'))
    + (g.wallbox ? `<div style="min-width:150px"><div class="leise">${T.wallbox}</div><b>${wt ? totText(w) : ein ? T.an : w.state === 'off' ? T.aus : '–'}</b></div>${taste('wallbox', 'wallbox', {text: wt ? '–' : ein ? T.ausschalten : T.einschalten, sym: 'stecker', klasse: ein ? 'an' : '', aus: wt})}` : '');
  return `${kopf(c, T.seiten.energie)}<main class="energie ${g.preis ? '' : 'ohnepreis'}" data-k="energie">${jetzt ? `<div class="karte jetzt" data-k="e_j">${jetzt}</div>` : ''}
  ${g.preis ? `<div class="karte kurve" data-k="e_k">${p ? `<h2 class="kurz">${titel}</h2>${p.vorbei ? `<div class="leise kurz">${T.warGuenstig(spanne(p.tief), ct(p.tief.ct))}</div>` : ''}${kurve(c, p)}` : `<h2>${T.preisHeute}</h2><p class="leise">${tot(pe) ? totText(pe) : T.keinePreise}</p>`}</div>` : ''}
  ${g.akku || g.auto || g.wallbox ? `<div class="karte autozeile" data-k="e_a">${auto}</div>` : ''}</main>${leiste(c, true)}`;
}

export function sicherheit(c) {
  const g = c.g, s = c.z(g.schloss), st = tot(s) ? null : s.state, r = c.z(g.rauch), k = c.z(g.kamera), offen = ['unlocked', 'open', 'opening', 'jammed'].includes(st), text = T.schlossIst[st] || (tot(s) ? totText(s) : '–');
  const knopf = st === 'locked' ? taste('schloss', 'aufschliessen', {text: c.scharf ? T.nochmal : T.aufschliessen, sym: 'offen', klasse: c.scharf ? 'warn' : ''}) : taste('schloss', 'abschliessen', {text: T.abschliessen, sym: 'zu', aus: !['unlocked', 'open', 'jammed'].includes(st), klasse: offen ? 'an' : ''});
  const bild = !tot(k) && typeof k.attributes?.entity_picture === 'string' && /^\/(?!\/)/.test(k.attributes.entity_picture) && !c.kameraWeg;
  const weit = st === 'open' || st === 'opening';
  const tuer = `<svg class="tuerbild" viewBox="0 0 220 340" aria-hidden="true"><path d="M20 334V12h180v322" fill="none" stroke="#c9cdcb" stroke-width="12"/><path d="M${weit ? '32 24 164 48v262L32 334' : '32 24h156v310H32'}z" fill="#8e2a24"/>${[0, 1, 2].map(i => weit ? `<path d="M50 ${62 + i * 88}l96 ${10 - i * 5}v58l-96 ${8 + i * 2}z" fill="#7a221d"/>` : `<path d="M54 ${52 + i * 92}h112v66H54z" fill="#7a221d"/>`).join('')}<path d="M${weit ? '154 168v34' : '176 164v40'}" stroke="#d5d9d7" stroke-width="7" stroke-linecap="round"/><path d="M4 336h212" stroke="#56646b" stroke-width="6"/></svg>`;
  const karten = [
    g.rauch && `<div class="karte" data-k="s_r"><div class="zeile">${symbol('rauch')}<div><h2 class="kurz">${esc(name(r, T.rauchmelder))}</h2><div class="kurz ${r?.state === 'on' ? 'warntext' : 'leise'}">${tot(r) ? totText(r) : r.state === 'on' ? T.rauchDa : r.state === 'off' ? T.keinRauch : '–'}</div></div></div></div>`,
    g.personen.length && `<div class="karte" data-k="s_p">${g.personen.map(id => { const p = c.z(id); return `<div class="zeile" data-k="${id}">${symbol('person')}<div><b class="kurz">${esc(name(p, id.split('.')[1]))}</b><div class="leise kurz">${tot(p) ? totText(p) : p.state === 'home' ? T.zuHause : p.state === 'not_home' ? T.unterwegs : esc(p.state)}</div></div></div>`; }).join('')}</div>`,
    g.konsole && `<div class="karte" data-k="s_c" style="display:grid;gap:14px;align-content:start">${konsole(c, 'si')}</div>`].filter(Boolean);
  const allein = !g.schloss && !g.kamera, spalten = [g.schloss && (g.kamera ? '300px' : '1fr'), g.kamera && '1fr', karten.length && (g.kamera ? '340px' : '1fr')].filter(Boolean).join(' ');
  return `${kopf(c, T.seiten.sicherheit)}<main class="sicherheit ${allein ? 'nurstapel' : ''}" data-k="sicherheit" style="grid-template-columns:${spalten}">${g.schloss ? `<div class="karte" data-k="s_t"><div><h2>${T.haustuer}</h2><div class="kurz ${offen ? 'warntext' : 'leise'}">${text}</div></div>${tuer}${knopf}</div>` : ''}
  ${g.kamera ? `<div class="karte" data-k="s_k"><h2 class="kurz">${esc(name(k, T.kamera))}</h2><div class="kamerabild" data-k="s_b">${bild ? `<img data-k="kb" data-kamera alt="" src="${esc(c.url(k.attributes.entity_picture + (k.attributes.entity_picture.includes('?') ? '&' : '?') + 'z=' + c.kameraZeit))}">` : `<span class="leise">${tot(k) ? totText(k) : T.keinBild}</span>`}</div></div>` : ''}
  ${karten.length ? `<div class="stapel" data-k="s_s" ${allein ? '' : `style="grid-template-rows:${'auto '.repeat(karten.length - 1)}1fr"`}>${karten.join('')}</div>` : ''}</main>${leiste(c, true)}`;
}

export function pin(c) {
  const p = c.pin, g = p.gesperrt > 0;
  return `<div role="dialog" aria-modal="true" aria-label="${T.pin}" data-k="pin"><h2 style="text-align:center">${T.pinTitel}</h2><div class="punktreihe">${'<i></i>'.repeat(p.laenge)}</div><p class="${p.fehler || g ? 'warntext' : 'leise'}">${g ? T.pinGesperrt(p.gesperrt) : p.fehler ? T.pinFalsch(p.rest) : p.fehlt ? T.pinFehlt : T.pinBitte}</p><div class="felder">${[1, 2, 3, 4, 5, 6, 7, 8, 9].map(n => taste('pin_' + n, 'ziffer', {arg: n, text: String(n), aus: g || p.fehlt})).join('')}${taste('pin_x', 'ziffer', {arg: 'x', sym: 'loeschen', label: T.loeschen, aus: g || p.fehlt})}${taste('pin_0', 'ziffer', {arg: 0, text: '0', aus: g || p.fehlt})}${taste('pin_ok', 'pin_ok', {sym: 'haken', label: T.fertig, klasse: 'an', aus: g || p.fehlt || !p.laenge})}</div>${taste('pin_weg', 'pin_weg', {text: T.abbrechen})}</div>`;
}
