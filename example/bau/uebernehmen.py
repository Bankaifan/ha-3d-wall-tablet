"""Übernimmt den Stand aus der Werkstatt ins Dashboard: schreibt quelle/haus.json, liefert neu aus (packen.py) und baut die Werkstatt neu (werkstatt.py).
Aufruf: uebernehmen.py stand.json [--trotzdem]
Passt etwas nicht zusammen, wird nichts geschrieben und alles aufgelistet. --trotzdem erlaubt einen Stand, der zu einem älteren haus.json gehört."""
import sys, os, json, hashlib, subprocess
W = os.path.dirname(os.path.abspath(__file__)) + '/..'; Q = W+'/quelle/haus.json'

ARTEN = ('decke', 'pendel', 'wand', 'steh', 'band')
zahlen = lambda p, n: isinstance(p, list) and len(p) == n and all(type(x) in (int, float) and abs(x) < 100 for x in p)

def drin(x, y, p):
    d = False
    for i in range(len(p)):
        a, b = p[i], p[i-1]
        if (a[1] > y) != (b[1] > y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: d = not d
    return d

def schoen(h):
    """haus.json lesbar halten: ein Eintrag je Zeile"""
    j = lambda x: json.dumps(x, ensure_ascii=False); z = []
    for k, v in h.items():
        if isinstance(v, list): z.append(f' {j(k)}: [\n' + ',\n'.join('  '+j(x) for x in v) + '\n ]')
        elif isinstance(v, dict) and any(isinstance(x, (dict, list)) for x in v.values()): z.append(f' {j(k)}: {{\n' + ',\n'.join(f'  {j(a)}: {j(b)}' for a, b in v.items()) + '\n }')
        else: z.append(f' {j(k)}: {j(v)}')
    return '{\n' + ',\n'.join(z) + '\n}\n'

def pruefe(h, s, bekannt):
    f = []; r = {x['id']: x for x in h['raeume']}; M = h['masse']; ids = [l['entitaet'] for l in s['lampen']]
    f += [f'{i or "(leer)"}: Entität kommt mehrfach vor' for i in sorted(set(ids)) if ids.count(i) > 1]
    for l in s['lampen']:
        n = l['entitaet'] or '(Lampe ohne Entität)'
        if l['entitaet'] not in bekannt: f.append(f'{n}: gibt es in ha/states.json nicht')
        if l['raum'] not in r: f.append(f'{n}: unbekannter Raum {l["raum"]}'); continue
        if l['art'] not in ARTEN: f.append(f'{n}: unbekannte Art {l["art"]}')
        if not l['positionen'] or not all(zahlen(p, 3) for p in l['positionen']) or not zahlen(l['knopf'], 3): f.append(f'{n}: Position fehlt oder ist unvollständig'); continue
        if l['art'] == 'band' and len(l['positionen']) < 2: f.append(f'{n}: LED-Streifen braucht Anfang und Ende')
        for x, y, z in l['positionen']:
            if not drin(x, y, r[l['raum']]['flaeche']): f.append(f'{n}: Punkt ({x}, {y}) liegt nicht in {r[l["raum"]]["name"]}')
            if not 0 <= z <= M['raumhoehe']: f.append(f'{n}: Höhe {z} m passt nicht in den Raum')
        if l['knopf'][2] > .9: f.append(f'{n}: Knopf höher als 0,9 m')
    f += [f'{d.get("entitaet")}: Gerät kommt mehrfach vor' for n, d in enumerate(s.get('dinge', [])) if d.get('entitaet') in ids or d.get('entitaet') in [x.get('entitaet') for x in s['dinge'][:n]]]
    for d in s.get('dinge', []):
        n = d.get('entitaet') or '(Gerät ohne Entität)'; p = d.get('position')
        if d.get('entitaet') not in bekannt: f.append(f'{n}: gibt es in ha/states.json nicht')
        if d.get('raum') not in r: f.append(f'{n}: unbekannter Raum {d.get("raum")}')
        elif not zahlen(p, 3) or not 0 <= p[2] <= M['raumhoehe']: f.append(f'{n}: Position fehlt oder ist unvollständig')
        elif not drin(p[0], p[1], r[d['raum']]['flaeche']): f.append(f'{n}: Punkt ({p[0]}, {p[1]}) liegt nicht in {r[d["raum"]]["name"]}')
    f += [f'unbekannter Raum {i}' for i in s['raeume'] if i not in r] + [f'Raum {i}: Name oder Schild unbrauchbar' for i, x in s['raeume'].items() if not str(x.get('name') or '').strip() or not zahlen(x.get('schild'), 2) or not (0 <= x['schild'][0] <= M['breite'] and 0 <= x['schild'][1] <= M['tiefe'])]
    f += [f'Gerät {i}: Ziel unbrauchbar' for i, z in s['kameraziele'].items() if not zahlen(z, 3)] + [f'unbekanntes Gerät {i}' for i in s['kameraziele'] if i not in h['kameraziele']]
    return f

if __name__ == '__main__':
    h = json.load(open(Q, encoding='utf-8')); s = json.load(open(sys.argv[1], encoding='utf-8')); f = pruefe(h, s, json.load(open(W+'/ha/states.json', encoding='utf-8')))
    if s.get('haus') != hashlib.sha256(open(Q, 'rb').read()).hexdigest()[:10] and '--trotzdem' not in sys.argv: f.insert(0, 'Der Stand gehört zu einem älteren haus.json. Werkstatt mit werkstatt.py neu bauen, dort den früheren Stand laden und erneut übernehmen')
    if f: print('Nichts übernommen:', *f, sep='\n- '); sys.exit(1)
    alt = {l['entitaet']: l for l in h['lampen']}; neu = {l['entitaet']: l for l in s['lampen']}
    h['lampen'] = [{**alt.get(i, {}), **l} for i, l in neu.items()]
    if 'dinge' in s:
        vor = {d['entitaet'] for d in h.get('dinge', [])}; nach = {d['entitaet'] for d in s['dinge']}
        dinge = [{k: v for k, v in d.items() if k in ('entitaet', 'raum', 'position') or k in ('bestaetigen', 'immer', 'name') and v} for d in s['dinge']]
        h = {k: v for a, b in h.items() if a != 'dinge' for k, v in ([(a, b), ('dinge', dinge)] if a == 'lampen' else [(a, b)])}
        print('Geräte neu:', sorted(nach-vor), '| Geräte entfernt:', sorted(vor-nach))
    for r in h['raeume']: r.update({k: v for k, v in s['raeume'].get(r['id'], {}).items() if k in ('name', 'schild')})
    for i, z in s['kameraziele'].items(): h['kameraziele'][i]['ziel'] = z
    weg = [i for i in alt if i not in neu]
    for e in h.get('fensterlicht', []): e['lampen'] = [i for i in e['lampen'] if i not in weg]
    neu_haus = schoen(h); open(Q, 'w', encoding='utf-8').write(neu_haus)   # erst fertig rechnen, dann überschreiben
    print('Neu:', [i for i in neu if i not in alt], '| Geändert:', [i for i in neu if i in alt and neu[i] != alt[i]], '| Entfernt:', weg)
    ohne = [e['id'] for e in h.get('fensterlicht', []) if not e['lampen']]; frei = [i for i in neu if i not in alt]
    if ohne: print('Fenster ohne Lampe, leuchten außen nie (fensterlicht):', ohne)
    if frei: print('Neue Lampen, bei Bedarf in fensterlicht eintragen:', frei)
    if s.get('umbenannt'): print('Umbenennen in Home Assistant:', s['umbenannt'])
    if s.get('notiz'): print('Anmerkung:', s['notiz'])
    sys.stdout.flush()
    for p in ('packen.py', 'werkstatt.py'): subprocess.run([sys.executable, W+'/bau/'+p], check=True)
