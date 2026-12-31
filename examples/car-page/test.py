"""Prüft auto_packen.py und auto3d.js mit einem Klötzchenauto, das hier entsteht: python3 test.py"""
import functools, http.server, io, json, os, struct, subprocess, sys, tempfile, threading
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); fehler = 0
def pruef(ok, was): global fehler; fehler += not ok; print('ok  ' if ok else 'FEHL', was)
puffer = bytearray(); G = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [], 'materials': [], 'images': [], 'textures': []}
def sicht(b): b = bytes(b); G['bufferViews'].append({'buffer': 0, 'byteOffset': len(puffer), 'byteLength': len(b)}); puffer.extend(b + bytes(-len(b) % 4)); return len(G['bufferViews']) - 1
def zahlen(a, typ): a = np.asarray(a); G['accessors'].append({'bufferView': sicht(a.tobytes()), 'componentType': {'f': 5126, 'u': 5125}[a.dtype.kind], 'count': len(a), 'type': typ, 'min': np.atleast_1d(a.min(0)).tolist(), 'max': np.atleast_1d(a.max(0)).tolist()}); return len(G['accessors']) - 1
def quader(name, a, b, m, ort=(0, 0, 0), eltern=None):
    P, Q, I = [], [], []; a, b = np.array(a, float), np.array(b, float)
    for ax in range(3):
        for s in (0, 1):
            u, v = [(1, 2), (2, 0), (0, 1)][ax]; k = len(P)
            for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)): p = a.copy(); p[ax] = (a, b)[s][ax]; p[u] = (a, b)[x][u]; p[v] = (a, b)[y][v]; P.append(p); q = np.zeros(3); q[ax] = 2 * s - 1; Q.append(q)
            I += [k, k + 1, k + 2, k, k + 2, k + 3] if s else [k, k + 2, k + 1, k, k + 3, k + 2]
    G['meshes'].append({'primitives': [{'attributes': {'POSITION': zahlen(np.array(P, 'f4'), 'VEC3'), 'NORMAL': zahlen(np.array(Q, 'f4'), 'VEC3'), 'TEXCOORD_0': zahlen(np.zeros((24, 2), 'f4'), 'VEC2')}, 'indices': zahlen(np.array(I, 'u4'), 'SCALAR'), 'material': m}]})
    G['nodes'].append({'name': name, 'mesh': len(G['meshes']) - 1, 'translation': list(ort)}); i = len(G['nodes']) - 1; (G['scenes'][0]['nodes'] if eltern is None else G['nodes'][eltern].setdefault('children', [])).append(i); return i
def stoff(name, farbe, **k): G['materials'].append({'name': name, 'pbrMetallicRoughness': {'baseColorFactor': [*farbe, k.pop('alpha', 1)], 'metallicFactor': 0, 'roughnessFactor': .5}, **k}); return len(G['materials']) - 1
bild = io.BytesIO(); Image.new('RGB', (8, 8), (255, 255, 255)).save(bild, 'PNG'); G['images'].append({'bufferView': sicht(bild.getvalue()), 'mimeType': 'image/png'}); G['textures'].append({'source': 0})
lack, dunkel, glas, lampe = stoff('Paint', (.8, .1, .1)), stoff('Dark', (.03, .03, .03)), stoff('Glass', (.02, .02, .02), alpha=.4, alphaMode='BLEND'), stoff('Lamp', (1, 1, 1), emissiveTexture={'index': 0})
quader('Body', (-.85, .3, -2.2), (.85, .95, 2.2), lack); quader('Cabin', (-.7, .95, -.7), (.7, 1.4, 1.4), glas); quader('Headlight', (-.7, .6, -2.23), (.7, .75, -2.19), lampe)
t = quader('Door_Front_Left', (-.04, -.3, 0), (0, .3, 1), lack, (-.86, .65, -.8)); quader('Handle', (-.07, 0, .8), (-.04, .05, .95), dunkel, eltern=t); quader('Trunk', (-.7, 0, 0), (.7, .05, .7), lack, (0, .96, 1.45)); quader('Charge_Cable', (-1.5, 0, 1.8), (-.85, .05, 1.9), dunkel)
for i, (x, z) in enumerate(((-.85, -1.4), (.85, -1.4), (-.85, 1.4), (.85, 1.4))): quader(f'Wheel_{i}', (-.12, -.33, -.33), (.12, .33, .33), dunkel, (x, .33, z))
G['buffers'] = [{'byteLength': len(puffer)}]; j = json.dumps(G).encode(); j += b' ' * (-len(j) % 4)
with tempfile.TemporaryDirectory() as W:
    open(W + '/auto.glb', 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(j) + len(puffer), len(j), 0x4E4F534A) + j + struct.pack('<II', len(puffer), 0x004E4942) + puffer)
    Z = json.load(open(H + '/zuordnung.example.json')); da = {n['name'] for n in G['nodes']}; Z['teile'] = {k: v for k, v in Z['teile'].items() if k in da}; json.dump(Z, open(W + '/z.json', 'w'))
    for f in ('auto3d.js', 'index.html'): open(f'{W}/{f}', 'wb').write(open(f'{H}/{f}', 'rb').read())
    lauf = lambda *a: subprocess.run([sys.executable, H + '/auto_packen.py', W + '/auto.glb', *a], capture_output=True, text=True); r = lauf(); pruef('Door_Front_Left *' in r.stdout, 'Namen auflisten'); r = lauf(W + '/z.json', W + '/ziel'); pruef(r.returncode == 0, 'packen ' + (r.stdout + r.stderr).strip()[-200:])
    json.dump({**Z, 'teile': {'Gibts_Nicht': 'vl'}}, open(W + '/f.json', 'w')); r = lauf(W + '/f.json', W + '/x'); pruef(r.returncode and 'Gibts_Nicht' in r.stderr, 'falscher Name wird genannt')
    class S(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    S.extensions_map = {**S.extensions_map, '.js': 'text/javascript'}; s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=W)); threading.Thread(target=s.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); g = b.new_page(viewport={'width': 1000, 'height': 600}); aus = []; g.on('pageerror', lambda e: aus.append(str(e))); g.goto(f'http://127.0.0.1:{s.server_port}/'); g.wait_for_function("!/Loading/.test(document.getElementById('stand').textContent)"); pruef('Drag' in g.inner_text('#stand'), 'lädt ' + g.inner_text('#stand'))
        def foto(js): g.evaluate(js); g.wait_for_timeout(700); return np.asarray(Image.open(io.BytesIO(g.screenshot(clip={'x': 0, 'y': 0, 'width': 680, 'height': 600}))).convert('RGB'), int)
        zu = foto('Object.assign(auto.kam,{drehung:-50,neigung:20,abstand:10}),auto.setze({offen:{}},true)'); pruef(zu.max() > 90 and zu.std() > 10, 'Auto ist zu sehen')
        if len(sys.argv) > 1: Image.fromarray(foto("auto.setze({offen:{vl:1,heck:1},kabel:true,licht:1},true)").astype('uint8')).save(sys.argv[1])
        for name, js in (('Tür', 'offen:{vl:1,heck:0},kabel:false,licht:0'), ('Kofferraum', 'offen:{vl:0,heck:1}'), ('Kabel', 'offen:{heck:0},kabel:true'), ('Licht', 'kabel:false,licht:1'), ('Reifenwarnung', 'licht:0,glut:{13:[1,.3,.02,1.2]}')): d = np.abs(foto('auto.setze({%s},true)' % js) - zu).max(2); pruef((d > 25).sum() > 150, f'{name} ändert das Bild ({(d > 25).sum()} Punkte)')
        w = foto('auto.setze({glut:{},licht:0},true)'); pruef(np.abs(w - zu).max() < 12, 'alles zu ist wieder wie am Anfang'); g.mouse.move(300, 300); g.mouse.down(); g.mouse.move(400, 300, steps=4); g.mouse.up(); pruef(g.evaluate('auto.kam.drehung') != -50, 'Ziehen dreht'); g.evaluate('auto.schliesse()'); pruef(aus == [], f'keine Seitenfehler {aus}'); b.close()
print('Alles gut' if not fehler else f'{fehler} Fehler'); sys.exit(bool(fehler))
