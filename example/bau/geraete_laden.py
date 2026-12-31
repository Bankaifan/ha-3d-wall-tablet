"""Liest den Export aus Home Assistant (my-home/export.jinja) und schreibt ha/states.json und ha/areas.json. Aufruf: geraete_laden.py ../my-home/home-assistant.json [weitere Teile]"""
import sys, os, json
W = os.path.dirname(os.path.abspath(__file__)) + '/..'
z, b = {}, {}
for p in sys.argv[1:]:
    t = open(p, encoding='utf-8-sig').read(); i = t.find('{')
    try: d, _ = json.JSONDecoder().raw_decode(t[i:]); z.update(d['states']); b.update(d['areas'])
    except (ValueError, KeyError): sys.exit(p+': Das ist kein vollständiger Export. Bitte die ganze Ausgabe kopieren, von der ersten bis zur letzten geschweiften Klammer.')
for n, x in (('states', z), ('areas', b)): json.dump(x, open(f'{W}/ha/{n}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(z), 'Entitäten in', len(b), 'Bereichen,', sum(not s.get('bereich') for s in z.values()), 'ohne Bereich')
