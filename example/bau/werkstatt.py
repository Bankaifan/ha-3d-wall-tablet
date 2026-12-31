"""Baut werkstatt/werkstatt.html: eine einzelne Datei zum Platzieren von Lampen, Raumschildern und Geräten. Aufruf: werkstatt.py
Braucht nur haus.json, die ausgelieferten Netze und ha/states.json, kein Blender."""
import os, re, glob, collections, json, io, base64, hashlib
import numpy as np
from PIL import Image, ImageDraw
W = os.path.dirname(os.path.abspath(__file__)) + '/..'; Q, ZIEL = W+'/quelle/', W+'/ha/config/www/hausmodell/'; DICHTE = 160   # Pixel je Meter
roh = open(Q+'haus.json', 'rb').read(); H = json.loads(roh); man = json.load(open(Q+'manifest.json', encoding='utf-8')); netze = open(ZIEL+man['dateien']['netze']['name'], 'rb').read()

def aufsicht(stock):
    """Böden und Möbel von oben, aus denselben Netzen wie im Dashboard"""
    v, i = man['teile']['netz_'+stock], man['teile']['index_'+stock]; B, T = H['masse']['breite'], H['masse']['tiefe']
    e = np.frombuffer(netze, dtype=[('p', '<i2', 3), ('m', 'u1'), ('x', 'u1'), ('n', 'i1', 4), ('u', '<u2', 2)], count=v['laenge']//16, offset=v['ab']); d = np.frombuffer(netze, '<u4', count=i['laenge']//4, offset=i['ab']).reshape(-1, 3)
    P = e['p'][d]/1000; nz = e['n'][d][:, :, 2].mean(1)/127; gut = (nz > .2) & (e['m'][d[:, 0]] != man['namen'].index('glas')); P, d, nz = P[gut], d[gut], nz[gut]
    im = Image.new('RGB', (round(B*DICHTE), round(T*DICHTE)), (40, 46, 50)); z = ImageDraw.Draw(im)
    for k in np.argsort(P[:, :, 2].max(1), kind='stable'):
        f = np.array(man['farben'][e['m'][d[k, 0]]][:3])*(.55+.3*nz[k]); z.polygon([(x*DICHTE, (T-y)*DICHTE) for x, y, _ in P[k]], fill=tuple(int(c) for c in f))
    o = io.BytesIO(); im.save(o, 'WEBP', quality=80); return 'data:image/webp;base64,'+base64.b64encode(o.getvalue()).decode()

zustaende = json.load(open(W+'/ha/states.json', encoding='utf-8')); lampen = [k for k, s in zustaende.items() if k.startswith('light.') and 'entity_id' not in s.get('attributes', {})]   # Lichtgruppen haben keinen Platz
namen = {k: s['attributes'].get('friendly_name', k) for k, s in zustaende.items() if k.startswith(('light.', 'switch.'))}

# Andere Geräte: dieselben Arten wie in quelle/dinge.js
DOMAIN = {'switch': 'schalter', 'input_boolean': 'schalter', 'humidifier': 'schalter', 'fan': 'luefter', 'media_player': 'medien', 'vacuum': 'sauger', 'scene': 'aktion', 'script': 'aktion', 'button': 'aktion', 'climate': 'klima', 'water_heater': 'klima', 'lock': 'schloss', 'cover': 'rollo'}
MELDER, WERTE = ('window', 'door', 'opening', 'garage_door', 'motion', 'occupancy', 'presence', 'smoke', 'gas', 'carbon_monoxide', 'moisture'), ('temperature', 'humidity', 'carbon_dioxide', 'pm25', 'power')
GRUPPE = {'rollo': 'rollo', 'tor': 'rollo', 'klima': 'klima', 'wert': 'klima', 'schloss': 'sicher', 'melder': 'sicher'}
# Einstellungen von Geräten, die niemand auf dem Plan sucht. Nur ausgeblendet, nicht gesperrt.
UNWICHTIG = re.compile(r'kindersicherung|child.?lock|nicht.st|do.not.disturb|dnd|standby.?led|status.?led|indicator|identif|firmware|update|restart|neustart|reboot|motion_detection|detect_|rtsp|record|microphone|night.?vision|debug|benachrichtig|notification|permit.?join|remote_maintenance|diagnos|led_indication|mute|stumm|manual_override|toggle_control|_mode\b|modus|child|kinder.*sperr|signal|rssi|linkquality|batter|akku', re.I)
HEIKEL = re.compile(r'k(ü|ue|u)hl|gefrier|fridge|freez|router|modem|netzwerk|network|server|\bnas\b|raspberry|homeassistant|pump|heiz|heat|boiler|aquari|alarm|dock|station', re.I)
STECKER = re.compile(r'stecker|steckdose|\bplug\b|socket|outlet|lampe|lichterkette|\blamp\b|light.?chain', re.I)
ANZAHL = collections.Counter((s.get('geraet'), s.get('attributes', {}).get('device_class')) for s in zustaende.values())
def geraet(k, s):
    x = s.get('attributes', {}); dc = x.get('device_class'); d = k.split('.')[0]
    a = 'tor' if d == 'cover' and dc in ('garage', 'door', 'gate') else 'melder' if d == 'binary_sensor' and dc in MELDER else 'wert' if d == 'sensor' and dc in WERTE else DOMAIN.get(d)
    if not a or k in {l['entitaet'] for l in H['lampen']}: return None
    n = x.get('friendly_name', k); b = s.get('bereich'); r = next((r['id'] for r in H['raeume'] if b and r.get('bereich') == b), None)
    f = next((next(w for w in H['fenster'] if w['id'] == q['fenster']) for q in H.get('rollos', []) if q['entitaet'] == k), None); z = f and [{'S': (m, .5), 'N': (m, H['masse']['tiefe']-.5), 'W': (.5, m), 'O': (H['masse']['breite']-.5, m)}[f['wand']] for m in [round((f['von']+f['bis'])/2, 2)]][0]
    u = s.get('kategorie') in ('config', 'diagnostic') or bool(s.get('versteckt')) or bool(UNWICHTIG.search(k+' '+n)) or a == 'aktion' and d != 'scene' or d == 'input_boolean' or dc == 'power'
    if 'haupt' in s:   # Export aus Home Assistant: Schalter zählen, wenn sie die Hauptfunktion ihres Geräts oder ein Stecker sind, Werte und Melder, wenn sie in einem Raum liegen
        u = u or a == 'schalter' and not (s['haupt'] or dc == 'outlet' or STECKER.search(n)) or a in ('wert', 'melder') and (not b or ANZAHL[s.get('geraet'), dc] > 3)
    return {'id': k, 'name': n, 'art': a, 'gruppe': GRUPPE.get(a, 'geraet'), 'symbol': melder.get(dc, 'kontakt') if a == 'melder' else zeichen[a], 'bereich': bereiche.get(b, b) or '', 'raum': r, 'ort': z and [f['stock'], *z], 'unwichtig': u, 'heikel': a == 'schalter' and bool(HEIKEL.search(k+' '+n))}
js = open(Q+'dinge.js', encoding='utf-8').read(); teil = lambda n: js.split(f'const {n} = {{')[1].split('};')[0]
zeichen, melder = dict(re.findall(r"(\w+): \['(\w+)', '\w+'\]", teil('ART'))), dict(re.findall(r"(\w+): \['(\w+)', '", teil('MELDER')))
bereiche = json.load(open(W+'/ha/areas.json', encoding='utf-8'))
geraete = [g for g in (geraet(k, s) for k, s in zustaende.items()) if g]
symbole = dict(re.findall(r"(\w+): '(<[^']+)'", open(Q+'gestaltung.js', encoding='utf-8').read().split('const S = {')[1].split('\n};')[0]))

uebersetzt = {os.path.basename(p).split('.')[1]: json.load(open(p, encoding='utf-8')) for p in glob.glob(W+'/ha/namen.*.json')}   # Namen des Beispielhauses in anderen Sprachen, nur zur Anzeige
daten = {'uebersetzt': uebersetzt, 'geraete': geraete, 'symbole': {z: symbole[z] for z in {*zeichen.values(), *melder.values()}}, 'version': hashlib.sha256(roh).hexdigest()[:10], 'haus': H, 'lampen': lampen, 'namen': namen, 'bilder': {s['id']: aufsicht(s['id']) for s in H['stockwerke']}}
texte = open(Q+'texte.js', encoding='utf-8').read().replace('export ', '')   # dieselben Texte wie im Dashboard
aus = W+'/werkstatt/werkstatt.html'; open(aus, 'w', encoding='utf-8').write(open(W+'/werkstatt/vorlage.html', encoding='utf-8').read().replace('/*TEXTE*/', texte).replace('/*DATEN*/null', json.dumps(daten, ensure_ascii=False).replace('<', '\\u003c')))
print('Geräte zur Auswahl:', sum(not g['unwichtig'] for g in geraete), '| als unwichtig ausgeblendet:', sum(g['unwichtig'] for g in geraete))
print(os.path.normpath(aus), os.path.getsize(aus)//1024, 'KB; ohne Platz:', [k for k in lampen if k not in {l['entitaet'] for l in H['lampen']}])
