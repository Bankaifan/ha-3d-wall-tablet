import json, os
from playwright.sync_api import sync_playwright
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
def oeffne(p, port=8123, uhr=None, **k):
    b = p.chromium.launch(args=ARGS); k = {'viewport': {'width': 1280, 'height': 800}, 'device_scale_factor': 1.5, 'has_touch': True, 'timezone_id': 'Europe/Berlin', **k}; s = b.new_context(**k).new_page(); s.fehler = []
    s.on('pageerror', lambda e: s.fehler.append('Ausnahme: '+str(e))); s.on('console', lambda m: s.fehler.append(m.text+' '+str(m.location.get('url', ''))) if m.type in ('error', 'warning') and 'GPU stall' not in m.text and 'camera_proxy' not in str(m.location) else None)
    if uhr: s.clock.install(time=uhr)
    s.goto(f'http://127.0.0.1:{port}/ha/index.html?ein=1'); s.wait_for_function('window.bereit&&karte.shadowRoot.querySelector(".uhr")'); return b, s
def tipp(s, k, warte=650):
    s.wait_for_timeout(warte); s.locator(f'[data-k="{k}"]').click(force=True, timeout=3000)
