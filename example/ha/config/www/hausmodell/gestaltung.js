/* Farben, Schrift, Symbole, CSS. Eine Akzentfarbe; Rot nur für echte Warnungen. */
export const FARBE = {grund: [20, 25, 28], flaeche: [30, 37, 41], akzent: [240, 194, 116]};
const rgb = f => `rgb(${f.join(' ')})`;

const S = {
  start: '<path d="M4 11 12 4l8 7M6 9.5V20h12V9.5M10 20v-6h4v6"/>',
  raeume: '<path d="M4 4h16v16H4zM4 12h7M11 4v4M11 12v8M15 12h5"/>',
  rollos: '<path d="M4 4h16v16H4zM4 8h16M4 12h16M12 12v8"/>',
  rolloauf: '<path d="M4 4h16v16H4zM4 8h16M12 8v12"/>', rollozu: '<path d="M4 4h16v16H4zM4 8h16M4 12h16M4 16h16"/>',
  energie: '<path d="M13 3 5 14h6l-1 7 8-11h-6z"/>',
  sicherheit: '<path d="M12 3 5 6v5c0 4.6 2.9 8.300 7 10 4.100-1.700 7-5.400 7-10V6z"/>',
  zu: '<path d="M6 11h12v9H6zM8.500 11V8a3.500 3.500 0 0 1 7 0v3M12 14.500v2"/>',
  offen: '<path d="M6 11h12v9H6zM8.500 11V7a3.500 3.500 0 0 1 6.800-1.200M12 14.500v2"/>',
  lampe: '<path d="M9 17.500c0-2-3-3.300-3-7a6 6 0 0 1 12 0c0 3.700-3 5-3 7zM10 20.500h4"/>',
  strich: '<path d="M9 17.500c0-2-3-3.300-3-7a6 6 0 0 1 12 0c0 3.700-3 5-3 7zM10 20.500h4M4 4l16 16"/>',
  auto: '<path d="M4 16v-3.500l2-1 2-4.500h7.500l3 4.500 1.500 1V16M4 16h2.200M9.800 16h4.400M17.800 16H20M6.500 11.500h11.700"/><circle cx="8" cy="16.500" r="1.800"/><circle cx="16" cy="16.500" r="1.800"/>',
  thermo: '<path d="M10 14V6a2 2 0 0 1 4 0v8a4 4 0 1 1-4 0zM12 9v7"/>', luefter: '<circle cx="12" cy="12" r="1.800"/><path d="M12 10.200c-2-6 5-7 5-3.500 0 2-2.500 2.500-3.400 4.200M13.700 12.900c4.200 4.700-.2 10-3 7.900-1.600-1.200-.4-3.500-1.100-5.200M10.300 12.900c-6.200 1.300-7.600-5.400-4.400-6.900 1.800-.9 3.300 1.200 5.100 1.500"/>',
  tor: '<path d="M4 20V9l8-5 8 5v11M7.500 20v-8h9v8M7.500 14.700h9M7.500 17.400h9"/>', torauf: '<path d="M4 20V9l8-5 8 5v11M7.500 20v-8h9v8"/>', kontakt: '<path d="M5 4h14v16H5zM12 4v16M5 12h14"/>', kontaktauf: '<path d="M13 20h6V4H5M5 4l8 2.500V22l-8-2z"/>', pfeil: '<path d="M8 5.500v13l10-6.500z"/>',
  stecker: '<path d="M9 3v5M15 3v5M6.500 8h11v3a5.500 5.500 0 0 1-11 0zM12 16.500V21"/>',
  kamera: '<path d="M4 7h11v10H4zM15 10.500l5-2.500v8l-5-2.500"/>',
  rauch: '<path d="M4 9h16M6 9l1 4h10l1-4M9 17c0 1.500 1 1.500 1 3M14 17c0 1.500 1 1.500 1 3"/><path d="M8 9V6h8v3"/>',
  person: '<circle cx="12" cy="8" r="3.500"/><path d="M5 20c.5-4 3-6 7-6s6.500 2 7 6"/>',
  sauger: '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="9" r="2.200"/><path d="M6.500 17.500h11"/>',
  tv: '<path d="M3.500 5h17v11h-17zM8 20h8M12 16v4"/>',
  wasch: '<path d="M5 3.500h14v17H5zM5 7.500h14M7.500 5.500h3"/><circle cx="12" cy="14" r="4"/>',
  spiel: '<path d="M7.500 8h9c2.500 0 4 2.500 4 6 0 2-.8 3.500-2.300 3.500-1.700 0-2.200-2.500-3.700-2.500h-5c-1.500 0-2 2.500-3.700 2.500C4.300 17.500 3.500 16 3.500 14c0-3.500 1.500-6 4-6zM8 10.500v3M6.500 12h3M15.500 12h2"/>',
  hoch: '<path d="m6 14.500 6-6 6 6"/>', runter: '<path d="m6 9.500 6 6 6-6"/>', stopp: '<path d="M7 7h10v10H7z"/>', pause: '<path d="M9 6v12M15 6v12"/>',
  station: '<path d="M4 12h12M11 7l5 5-5 5M20 5v14"/>', zurueck: '<path d="m14.500 6-6 6 6 6"/>', aus: '<path d="M12 4v8M7.500 6.500a7.500 7.500 0 1 0 9 0"/>', x: '<path d="m6 6 12 12M18 6 6 18"/>', loeschen: '<path d="M9 6h11v12H9l-5-6zM12 9.500l5 5M17 9.500l-5 5"/>', haken: '<path d="m5 12.500 5 5L19.500 7"/>',
  warnung: '<path d="M12 4 3 19.500h18zM12 10v4.500M12 17v.5"/>', haus3d: '<path d="m12 3 8 4.500v9L12 21l-8-4.500v-9zM4 7.500l8 4.500 8-4.500M12 12v9"/>',
  sonne: '<circle cx="12" cy="12" r="4"/><path d="M12 3v2.500M12 18.500V21M3 12h2.500M18.500 12H21M5.600 5.600l1.800 1.800M16.600 16.600l1.800 1.800M18.400 5.600l-1.800 1.800M7.400 16.600l-1.800 1.800"/>',
  mond: '<path d="M19.500 14A8 8 0 1 1 10 4.500a6.500 6.500 0 0 0 9.500 9.500z"/>',
  wolke: '<path d="M7 18h10a4 4 0 0 0 .5-8A5.500 5.500 0 0 0 7 9.500 4.300 4.300 0 0 0 7 18z"/>',
  wolkig: '<path d="M9 19h8.500a3.300 3.300 0 0 0 .3-6.600A4.700 4.700 0 0 0 9 12a3.500 3.500 0 0 0 0 7zM10 5.500V4M5.500 7.500l-1-1M4.500 12H3M14.500 7.500l1-1M7 11.500A3.500 3.500 0 0 1 12.500 8"/>',
  regen: '<path d="M7 14.500h10a3.800 3.800 0 0 0 .5-7.500A5.500 5.500 0 0 0 7 6.500a4 4 0 0 0 0 8zM8 17.500 7 20.500M12.500 17.500l-1 3M17 17.500l-1 3"/>',
  schnee: '<path d="M7 14.500h10a3.800 3.800 0 0 0 .5-7.500A5.500 5.500 0 0 0 7 6.500a4 4 0 0 0 0 8zM8 18v.1M12 18v.1M16 18v.1M10 21v.1M14 21v.1"/>',
  nebel: '<path d="M4 8h16M6 12h14M4 16h13M8 20h10"/>', wind: '<path d="M4 9h10a2.500 2.500 0 1 0-2.500-2.500M4 13h14a2.500 2.500 0 1 1-2.500 2.500M4 17h7"/>',
  gewitter: '<path d="M7 13.500h10a3.800 3.800 0 0 0 .5-7.500A5.500 5.500 0 0 0 7 5.500a4 4 0 0 0 0 8zM13 13.500l-3 4h3.500l-2 3.500"/>'};
export const gibtSymbol = n => Object.hasOwn(S, n);
export const symbol = n => `<svg class="sy" viewBox="0 0 24 24" aria-hidden="true">${S[n] || S.warnung}</svg>`;

/** Symbol je Wetterlage, die Texte stehen in texte.js */
export const WETTER = {'clear-night': 'mond', cloudy: 'wolke', exceptional: 'warnung', fog: 'nebel', hail: 'schnee', lightning: 'gewitter', 'lightning-rainy': 'gewitter', partlycloudy: 'wolkig', pouring: 'regen', rainy: 'regen', snowy: 'schnee', 'snowy-rainy': 'schnee', sunny: 'sonne', windy: 'wind', 'windy-variant': 'wind'};

let schrift;
/** Schrift einmal je Seite laden; @font-face wirkt im Shadow DOM nicht */
export function ladeSchrift(url) { schrift ??= (async () => { const f = new FontFace('Hausschrift', `url(${JSON.stringify(url)}) format("woff2")`, {weight: '400 700'}); await f.load(); document.fonts.add(f); })().catch(() => { schrift = null; }); return schrift; }

export const CSS = `
:host{--grund:${rgb(FARBE.grund)};--flaeche:${rgb(FARBE.flaeche)};--hoch:#2a3338;--linie:#3b474d;--text:#ecefed;--leise:#aab5b8;--akzent:${rgb(FARBE.akzent)};--warn:#e8705a;display:block;position:relative;width:100%;height:100%;overflow:hidden;background:var(--grund);color:var(--text);font:400 22px/1.25 Hausschrift,"Source Sans 3",system-ui,sans-serif;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent}
*{box-sizing:border-box;margin:0}[hidden]{display:none!important}
.alles,.start,.seite{position:absolute;inset:0;overflow:hidden}
.seite{background:var(--grund);display:grid;grid-template-rows:88px 1fr 100px}
button{font:inherit;color:inherit;background:var(--hoch);border:0;border-radius:10px;min-height:56px;min-width:56px;padding:0 20px;display:inline-flex;align-items:center;justify-content:center;gap:12px;touch-action:manipulation;cursor:pointer;white-space:nowrap;overflow:hidden}
button:active{background:#37434a}button:disabled{color:var(--leise);background:transparent;box-shadow:inset 0 0 0 2px var(--linie);cursor:default}
button:focus-visible,input:focus-visible{outline:3px solid var(--akzent);outline-offset:2px}
button.an{background:var(--akzent);color:#1b1610}button.warn{background:var(--warn);color:#1d0d09}button.an:disabled{color:var(--leise);background:transparent}
.sy{width:30px;height:30px;flex:none;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.kurz{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}b.kurz{display:block}.autozeile b{display:block}
h1{font-size:36px;font-weight:600}h2{font-size:26px;font-weight:600}.leise{color:var(--leise)}.gross{font-size:56px;font-weight:600;line-height:1.05}.warntext{color:var(--warn)}
.bild,.bild img,.bild canvas{position:absolute;inset:0;width:100%;height:100%}.bild{overflow:hidden}.bild img{object-fit:cover;opacity:0;transition:opacity .8s}.bild img.da{opacity:1}.bild .teil{inset:auto;object-fit:fill}
.uhr{position:absolute;left:28px;top:24px;padding:16px 24px 18px;border-radius:12px;background:rgb(18 23 26/.86);max-width:430px}
.uhr .zeit{font-size:96px;font-weight:600;line-height:.95;letter-spacing:-.02em;font-variant-numeric:tabular-nums}.uhr .datum{font-size:26px}
.wetter{display:flex;align-items:center;gap:14px;margin-top:12px;font-size:26px}.wetter .sy{width:42px;height:42px}.wetter b{font-size:34px;font-weight:600}
.hinweise{position:absolute;right:28px;top:24px;display:grid;gap:12px;justify-items:end;width:470px}.hinweise button{background:rgb(18 23 26/.9);max-width:100%;min-height:64px;font-size:24px}.hinweise button.warn{background:var(--warn)}
.schild{position:absolute;transform:translate(-50%,-100%);background:rgb(18 23 26/.9);min-height:56px;padding:0 16px;font-size:24px;font-weight:600}.schild.offen{background:var(--warn);color:#1d0d09}
.leiste{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:12px;padding:12px 28px 16px}.leiste button{font-size:24px;min-height:72px}.leiste button[aria-current]{box-shadow:inset 0 0 0 3px var(--akzent);color:var(--akzent)}
.start .leiste{position:absolute;left:0;right:0;bottom:0}.start .leiste button{background:rgb(18 23 26/.9);min-height:80px;font-size:26px}
.kopf{display:flex;align-items:center;justify-content:space-between;gap:24px;padding:0 28px}.kopf .zeit{font-size:36px;font-variant-numeric:tabular-nums}
.karte{background:var(--flaeche);border-radius:12px;padding:20px;min-width:0;overflow:hidden}
.raeume{display:grid;grid-template-columns:1fr 400px;min-height:0}.ansicht{position:relative;overflow:hidden;touch-action:none}.ansicht canvas{position:absolute;inset:0;width:100%;height:100%;touch-action:none;display:block}
.punkte{position:absolute;inset:0;pointer-events:none}.punkte>*{position:absolute;left:0;top:0;visibility:hidden}.punkte button{pointer-events:auto;border-radius:50%;width:56px;height:56px;padding:0;background:#222b30;box-shadow:0 0 0 2px #56646b;touch-action:none}.punkte button.an{background:var(--akzent);box-shadow:none}.punkte button.oeffnet{border-radius:14px}.punkte button.tot{color:var(--leise);background:#1b2226 padding-box;box-shadow:none;border:2px dashed #6b7a81}
.punkte>span{font-size:21px;font-weight:600;padding:2px 8px;border-radius:6px;background:rgb(18 23 26/.72)}.punkte>span.gewaehlt{background:var(--akzent);color:#1b1610}
.mini{position:absolute;right:16px;top:12px;width:236px;height:176px;background:transparent;box-shadow:inset 0 0 0 2px var(--linie);align-items:flex-end;justify-content:flex-start;padding:0 12px 6px;font-size:22px;font-weight:600}.mini .kurz{padding:2px 8px;margin:0 -8px;border-radius:6px;background:rgb(18 23 26/.72)}.mini:active{background:rgb(255 255 255/.08)}
.punkte.mittel button{width:48px;height:48px;min-width:48px;min-height:48px}.punkte.mittel .sy{width:26px;height:26px}.punkte.klein button{width:44px;height:44px;min-width:44px;min-height:44px}.punkte.klein .sy{width:24px;height:24px}.punkte button.zahl,.punkte.mittel button.zahl,.punkte.klein button.zahl{width:auto;padding:0 12px;font-size:20px;font-weight:600;font-variant-numeric:tabular-nums}.punkte button.gewaehlt{outline:3px solid var(--text);outline-offset:2px}.punkte button.warn{background:var(--warn);box-shadow:none}
.links{display:grid;grid-template-rows:minmax(0,1fr) auto;min-height:0;min-width:0}.filter{display:flex;gap:8px;padding:6px 28px 0}.filter button{min-height:52px;min-width:60px;padding:0 14px;font-size:20px;gap:8px;background:var(--flaeche);color:var(--leise)}.filter button[aria-pressed=true]{box-shadow:inset 0 0 0 3px var(--akzent);color:var(--akzent)}.filter .sy{width:26px;height:26px}
.tafel{padding:0 28px 0 12px;display:flex;flex-direction:column;gap:14px;min-height:0;overflow-y:auto;scrollbar-width:none}.tafel>*{flex:none}.tafel::after{content:'';flex:none;position:sticky;bottom:0;height:44px;margin-top:-14px;background:linear-gradient(transparent,var(--grund));pointer-events:none}.ding{display:grid;grid-template-columns:30px 1fr;text-align:left;justify-content:start;width:100%;background:var(--flaeche);min-height:68px;padding:6px 14px;gap:0 12px}.ding .kurz{display:block}.ding b.kurz{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;white-space:normal}.stand{font-size:26px;font-weight:600}.tafel h2{overflow-wrap:anywhere}.ding.an{box-shadow:inset 4px 0 0 var(--akzent);background:var(--flaeche);color:var(--text)}.ding.warn{background:var(--warn)}.ding.warn .leise{color:inherit}.drei{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.drei button{min-width:0;padding:0 8px}.reglerzeile{display:block}.tafel h2{line-height:1.2}
.lampe{display:grid;grid-template-columns:1fr auto;gap:0 14px;align-items:center;background:var(--flaeche);border-radius:12px;padding:10px 10px 10px 18px}.lampe button{min-width:96px}.lampe input{grid-column:1/-1}
input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:48px;background:transparent;margin:0;touch-action:none}input[type=range]::-webkit-slider-runnable-track{height:12px;border-radius:6px;background:var(--linie)}input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:36px;height:36px;margin-top:-12px;border-radius:50%;background:var(--akzent)}input[type=range]:disabled::-webkit-slider-thumb{background:var(--leise)}
.zwei{display:grid;grid-template-columns:1fr 1fr;gap:10px}.zwei button{padding:0 8px;gap:8px}.zwei .breit{grid-column:1/-1}
.liste{overflow:auto;padding:0 16px 12px 28px;display:grid;gap:10px;align-content:start;grid-template-columns:1fr 1fr}
.rollos{padding:0 28px 12px;display:grid;grid-auto-rows:minmax(272px,1fr);gap:8px;min-height:0;overflow-y:auto}.reihe{display:flex;gap:36px;align-items:center}.reihe>.stock{flex:none;align-self:center;color:var(--leise);font-size:24px}
.rollo{display:grid;grid-template-columns:auto 60px;gap:8px 10px;min-width:0}.rollo .titel{grid-column:1/-1;display:grid}.rollo .titel b{font-size:24px;font-weight:600}.rollo .tasten{display:grid;gap:6px;align-content:space-between}.rollo .tasten button{padding:0;width:60px;min-width:0}
.rollofeld{display:flex;flex-wrap:wrap;gap:16px 36px;align-items:center;min-width:0;flex:1}.rollos.eins{grid-auto-rows:auto;align-content:center;gap:20px}.eins .alle{margin:0;display:flex}.rollo{justify-content:start}.fenster{display:block;touch-action:none;cursor:grab;border-radius:4px;overflow:hidden}.fenster svg{display:block;width:100%;height:100%}.alle{margin-left:auto;align-self:center;display:grid;gap:12px}
.energie{padding:0 28px;display:grid;grid-template-columns:300px 1fr;grid-template-rows:1fr auto;gap:16px;min-height:0}.energie .jetzt{display:grid;align-content:space-around}.energie.ohnepreis{grid-template-columns:1fr;align-content:start;grid-template-rows:auto}.ohnepreis .jetzt{grid-auto-flow:column;justify-content:start;gap:80px}.kurve{padding:18px 20px 10px;display:flex;flex-direction:column}.kurve svg{flex:1}.kurve svg{width:100%;height:100%;min-height:0;display:block}.kurve text{font-size:21px;fill:var(--leise)}.kurve text.wichtig{fill:var(--akzent);font-weight:600;font-size:24px}.kurve text.nun{fill:var(--text);font-weight:600;font-size:22px}
.autozeile{grid-column:1/-1;display:flex;align-items:center;gap:28px;padding:16px 20px}.autozeile button{margin-left:auto}.autozeile>.sy{width:52px;height:52px}.akku{flex:1;height:44px;border-radius:8px;background:var(--hoch);overflow:hidden}.akku i{display:block;height:100%;background:var(--akzent)}
.sicherheit{padding:0 28px;display:grid;gap:16px;min-height:0}.sicherheit>.karte{display:flex;flex-direction:column;gap:14px;min-height:0}.tuerbild{flex:1;min-height:0;display:block;width:100%}
.sicherheit .karte button{width:100%;min-height:72px;white-space:normal;line-height:1.15}.kamerabild{flex:1;min-height:0;position:relative;border-radius:8px;background:var(--grund);display:grid;place-items:center;overflow:hidden}.kamerabild img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.stapel{display:grid;gap:16px;min-height:0}.nurstapel .stapel{grid-template-columns:repeat(auto-fit,minmax(340px,1fr));align-content:start}.zeile{display:flex;align-items:center;gap:14px;min-width:0}.zeile>div{min-width:0}.zeile+.zeile{margin-top:10px}
.pin{position:absolute;inset:0;background:rgb(10 13 15/.82);display:grid;place-items:center}.pin>div{background:var(--flaeche);border-radius:16px;padding:22px 26px;width:400px;display:grid;gap:12px}.pin .felder{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.pin .felder button{height:80px;font-size:32px;font-weight:600}.pin .punktreihe{height:36px;display:flex;gap:14px;justify-content:center;align-items:center}.pin .punktreihe i{width:18px;height:18px;border-radius:50%;background:var(--akzent)}.pin p{min-height:28px;text-align:center}
.meldung{position:absolute;left:50%;bottom:116px;transform:translateX(-50%);background:var(--text);color:#14191c;border-radius:10px;padding:14px 24px;font-weight:600;max-width:80%;pointer-events:none}
@media (prefers-reduced-motion:reduce){.bild img{transition:none}}
`;
