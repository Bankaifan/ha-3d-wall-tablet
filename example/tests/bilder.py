"""Bildschirmfotos aller Seiten bei Tag und Nacht, Räume und Geräte aus haus.json: python3 tests/bilder.py <ordner> [port] [sprache]"""
import sys; from basis import *
aus = sys.argv[1] if len(sys.argv) > 1 else '/tmp/bild'; PORT = sys.argv[2] if len(sys.argv) > 2 else 8123; os.makedirs(aus, exist_ok=True)
H = json.load(open(W+'/quelle/haus.json', encoding='utf-8')); G = H.get('geraete', {}); SPRACHE = sys.argv[3] if len(sys.argv) > 3 else H.get('sprache', 'de')
wetter, sonne, schloss = (G.get(k) for k in ('wetter', 'sonne', 'schloss')); lampe = next((e['lampen'][0] for e in H.get('fensterlicht', []) if e['lampen']), None)
TAG = {sonne: {'state': 'above_horizon', 'attributes': {'elevation': 35}}, wetter: {'state': 'sunny', 'attributes': {'temperature': 21, 'supported_features': 1}}}
NACHT = {sonne: {'state': 'below_horizon', 'attributes': {'elevation': -30}}, wetter: {'state': 'snowy', 'attributes': {'temperature': -2, 'supported_features': 1}}, schloss: {'state': 'unlocked'}, lampe: {'state': 'on'}}
with sync_playwright() as p:
    for n, o, uhr in (('tag', TAG, '2026-07-15T11:20:00'), ('nacht', NACHT, '2026-12-23T21:10:00')):
        b = p.chromium.launch(args=ARGS); s = b.new_context(viewport={'width': 1280, 'height': 800}, device_scale_factor=1.5, timezone_id='Europe/Berlin').new_page(); s.clock.set_system_time(uhr); s.goto(f'http://127.0.0.1:{PORT}/ha/index.html?ein=1&sprache={SPRACHE}'); s.wait_for_function('window.bereit&&karte.shadowRoot.querySelector(".uhr")')
        s.evaluate('o=>{for(const k in o)if(o[k].attributes)o[k].attributes={...alle()[k]?.attributes,...o[k].attributes};setze(o)}', {k: v for k, v in o.items() if k}); s.wait_for_timeout(2500); foto = lambda z: s.screenshot(path=f'{aus}/{n}_{z}.png'); foto('start'); seiten = s.evaluate("[...karte.shadowRoot.querySelectorAll('[data-k^=s_]')].map(e=>e.dataset.k.slice(2))")
        f = lambda: (s.wait_for_function('karte._a&&Object.values(karte._a.st).every(x=>x.fertig)&&!karte._a._fahrt&&!karte._a._raf'), s.wait_for_timeout(250))
        s.evaluate('karte._seite("raeume")'); f(); foto('raeume')
        r = next((r['id'] for l in H['lampen'] for r in H['raeume'] if r['id'] == l['raum'] and r['stock'] == H['stockwerke'][0]['id']), H['raeume'][0]['id']); s.evaluate('r=>{karte._z.wahl=[r];karte._zeichne()}', r); f(); foto('raum_'+r)
        for t in H['stockwerke'][1:]: s.evaluate('t=>karte._tu_stock(t)', t['id']); f(); foto('stock_'+t['id'])
        for z, k in H['kameraziele'].items():
            if k.get('name'): s.evaluate('z=>karte._tu_fahrt(z)', z); f(); foto(z)
        for z in seiten:
            if z != 'raeume': s.evaluate('z=>karte._seite(z)', z); s.wait_for_timeout(500); foto(z)
        if n == 'nacht' and G.get('konsole'): s.evaluate('karte._tu_pin()'); s.wait_for_timeout(200); foto('pin')
        b.close()
