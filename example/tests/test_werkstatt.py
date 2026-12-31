"""Werkstatt von Anfang bis Ende: verschieben, neu laden, übernehmen, im Dashboard nachsehen. Arbeitet in einer Kopie. Aufruf: python3 tests/test_werkstatt.py"""
import sys, shutil, tempfile, subprocess, threading, hashlib
from basis import *
from http.server import ThreadingHTTPServer
gut = schlecht = 0
def pruef(b, t):
    global gut, schlecht
    if b: gut += 1
    else: schlecht += 1; print('   FEHLT:', t)
K = tempfile.mkdtemp()+'/haus'; shutil.copytree(W, K, ignore=shutil.ignore_patterns('roh', '__pycache__')); py = lambda *a: subprocess.run([sys.executable, *a], cwd=K, capture_output=True, text=True)
bins = lambda: [hashlib.sha256(open(f'{K}/ha/config/www/hausmodell/{n}.bin', 'rb').read()).hexdigest() for n in ('bilder', 'netze')]
r = py('bau/werkstatt.py'); pruef(r.returncode == 0, r.stderr[-300:]); vor = bins(); alt = json.load(open(K+'/quelle/haus.json', encoding='utf-8'))
sys.path.insert(0, K); import server; S = ThreadingHTTPServer(('127.0.0.1', 0), server.S); threading.Thread(target=S.serve_forever, daemon=True).start(); port = S.server_port
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); c = b.new_context(viewport={'width': 1280, 'height': 860}, locale='de-DE'); s = c.new_page(); fehler = []; netz = []; s.on('pageerror', lambda e: fehler.append(str(e))); s.on('request', lambda q: netz.append(q.url))
    url = f'file://{K}/werkstatt/werkstatt.html'; s.goto(url); Z = lambda: s.evaluate('Z'); idx = lambda e: next(i for i, l in enumerate(Z()['lampen']) if l['entitaet'] == e)
    def schirm(x, y): return s.evaluate('([x,y])=>{const p=new DOMPoint(x,M.tiefe-y).matrixTransform(document.querySelector("#plan").getScreenCTM());return[p.x,p.y]}', [x, y])
    def ziehe(a, n):
        s.mouse.move(*schirm(*a)); s.mouse.down(); s.mouse.move(*schirm((a[0]+n[0])/2, (a[1]+n[1])/2)); s.mouse.move(*schirm(*n)); s.mouse.up()
    nah = lambda a, b: all(abs(x-y) < .03 for x, y in zip(a, b))
    ziehe((9.3, 3.3), (8.0, 7.2)); pruef(nah(Z()['lampen'][idx('light.wohnzimmer_sofa')]['positionen'][0], (8, 7.2)), 'Lampe verschoben')
    s.reload(); pruef(nah(Z()['lampen'][idx('light.wohnzimmer_sofa')]['positionen'][0], (8, 7.2)), 'übersteht Neuladen')
    ziehe((5.5, 2), (2, 1.2)); pruef(Z()['lampen'][idx('light.diele')]['raum'] == 'kueche', 'Raum folgt der Lampe'); s.click('#undo'); pruef(Z()['lampen'][idx('light.diele')]['positionen'][0][:2] == [5.5, 2] and Z()['lampen'][idx('light.diele')]['raum'] == 'diele', 'Rückgängig')
    ziehe((2.3, 1.0), (1.8, 3.4)); pruef(nah(next(r for r in Z()['raeume'] if r['id'] == 'kueche')['schild'], (1.8, 3.4)), 'Raumschild verschoben')
    ziehe((5.6, 5.9), (5.4, 6.3)); pruef(nah(Z()['geraete'][0]['ziel'], (5.4, 6.3)), 'Gerät verschoben')
    tippe = lambda x, y: s.mouse.click(*schirm(x, y)); hoehe = lambda e: Z()['lampen'][idx(e)]['positionen'][0][2]
    tippe(2, 6); s.fill('[data-f=hoehe]', '1.55'); tippe(5.5, 2); pruef(hoehe('light.esstisch') == 1.55 and hoehe('light.diele') == 2.4, 'Eingabe bleibt bei ihrer Lampe, wenn der nächste Tipp die Auswahl wechselt')
    tippe(2, 6); s.fill('[data-f=hoehe]', '1.6'); n = len(Z()['lampen'][idx('light.esstisch')]['positionen']); s.click('[data-tu=plus]'); pruef(hoehe('light.esstisch') == 1.6 and len(Z()['lampen'][idx('light.esstisch')]['positionen']) == n+1, 'Klick direkt nach einer Eingabe zählt'); s.click('[data-tu=minus]')
    s.click('#auswahl'); s.fill('#suche', 'robbi'); pruef(s.locator('.zeile').count() == 1, 'Suche findet'); s.click('.zeile'); pruef(not any(d['entitaet'] == 'vacuum.robbi' for d in Z()['dinge']), 'Gerät abgewählt'); s.fill('#suche', 'wallbox'); s.click('.zeile'); d = Z()['dinge'][-1]; pruef(d['entitaet'] == 'switch.wallbox' and s.evaluate('dingFalsch(Z.dinge.at(-1))') is False, f'neues Gerät liegt in einem Raum {d}')
    s.fill('#suche', 'kindersicherung'); pruef(s.locator('.zeile').count() == 0, 'Unwichtiges ist ausgeblendet'); s.click('#alles'); pruef(s.locator('.zeile').count() == 1, 'und auf Wunsch da'); s.click('#zu')
    ziehe(d['position'][:2], (9.0, 1.7)); d = Z()['dinge'][-1]; pruef(d['raum'] == 'technik' and nah(d['position'], (9.0, 1.7)), 'Gerät verschoben, Raum folgt'); s.check('[data-f=bestaetigen]')
    s.click('[data-stock=OG]'); s.click('[data-setze="light.flur_oben"]'); s.select_option('[data-f=art]', 'band'); n = Z()['lampen'][idx('light.flur_oben')]; pruef(len(n['positionen']) == 2 and n['raum'] == 'flur_oben', f'LED-Streifen hat Anfang und Ende: {n}')
    ziehe(n['positionen'][0][:2], (4.8, 6)); ziehe(n['positionen'][1][:2], (4.8, 7.2)); s.fill('#notiz', 'Tür im Bad geht andersherum auf'); s.click('#neu'); pruef(Z()['lampen'][-1]['entitaet'] == '', 'neue Lampe ohne Entität')
    # Sprache: umschalten, merken, nichts Deutsches übrig, Ergebnis unabhängig von der Sprache
    pruef(s.input_value('#sprache') == 'de', 'Sprache des Browsers'); s.click('#fertig'); auf_deutsch = s.input_value('#aus'); s.select_option('#sprache', 'en'); s.click('#fertig'); pruef(s.input_value('#aus') == auf_deutsch, 'Anzeige auf Englisch ändert den Stand nicht')
    WORTE = '''fremd=>{const w=x=>new Set((x.flat(9).join(' ').toLowerCase().match(/[a-zäöüß]{2,}/g)||[])),f=x=>typeof x==='function'?[0,1,2].map(n=>String(x(n))):x&&typeof x==='object'?Object.values(x).map(f):[x],N=D.uebersetzt.en,da=fremd==='de'?'en':'de',V=w([f({...SPRACHEN[fremd].werkstatt}),fremd==='de'?Object.keys(N):Object.values(N)]),E=w([f({...SPRACHEN[da].werkstatt}),SPRACHEN[da].fertig,da==='de'?Object.keys(N):Object.values(N)]);
      const t=[document.title];for(const e of document.querySelectorAll('body *:not(script)')){if(e.matches('small,option,#aus')||e.closest('#sprache'))continue;for(const n of e.childNodes)if(n.nodeType===3)t.push(n.data);for(const a of['aria-label','title','placeholder'])t.push(e.getAttribute(a)||'')}return t.filter(x=>x!==Z.notiz&&!/^\\w+\\.\\w+$/.test(x)&&[...w([x])].some(y=>V.has(y)&&!E.has(y)))}'''
    def alles(fremd):
        r = []
        for q in ('EG', 'OG'):
            s.click(f'[data-stock={q}]'); n = s.evaluate('document.querySelectorAll(".p").length')
            for i in range(n): s.evaluate('i=>{const g=document.querySelectorAll(".p")[i];wahl=[g.dataset.a,+g.dataset.i];zeige()}', i); r += s.evaluate(WORTE, fremd)
        s.evaluate('()=>{wahl=null;zeige()}'); s.click('#auswahl'); r += s.evaluate(WORTE, fremd); s.fill('#suche', 'xyz'); r += s.evaluate(WORTE, fremd); s.fill('#suche', ''); s.click('#zu'); return sorted(set(r))
    r = alles('de'); pruef(not r, f'Deutsch in der englischen Werkstatt: {r[:6]}'); s.click('#auswahl'); s.fill('#suche', 'fridge'); pruef(s.locator('.zeile').count() == 1, 'Suche kennt die englischen Namen'); s.fill('#suche', ''); s.click('#zu')
    s.evaluate("()=>{SPRACHEN.xx=Object.fromEntries(['de','en'].slice(1).map(()=>['werkstatt',Object.fromEntries(Object.entries(SPRACHEN.en.werkstatt).map(([k,v])=>[k,typeof v==='string'?'¤':typeof v==='function'?()=>'¤':Object.fromEntries(Object.keys(v).map(q=>[q,'¤']))]))]));SPRACHEN.xx.name='¤';SPRACHEN.xx.fertig='¤';sprich('xx');zeige();waehle()}")
    r = s.evaluate("()=>[...document.querySelectorAll('aside *,#leiste *,dialog *')].flatMap(e=>[...[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.data),e.placeholder||'',e.title||'',e.getAttribute('aria-label')||'']).filter(t=>/[a-zäöü]{3}/i.test(t)&&![...Object.values(D.namen),...H.stockwerke.map(q=>q.name),...H.raeume.map(q=>q.name),...D.geraete.flatMap(g=>[g.id,g.name,g.bereich]),'Deutsch','English'].includes(t)&&t!==Z.notiz)"); pruef(not [t for t in r if '"werkstatt"' not in t], f'fest in der Vorlage: {r[:5]}')
    s.reload(); pruef(s.input_value('#sprache') == 'en' and s.title() == 'Workshop', 'gewählte Sprache bleibt'); s.select_option('#sprache', 'de'); r = alles('en'); pruef(not r, f'Englisch in der deutschen Werkstatt: {r[:6]}')
    s.evaluate("()=>{wahl=['lampe',Z.lampen.length-1];zeige()}")
    s.click('#fertig'); json.dump(json.loads(s.input_value('#aus')), open(K+'/stand.json', 'w', encoding='utf-8')); r = py('bau/uebernehmen.py', 'stand.json'); pruef(r.returncode == 1 and 'Lampe ohne Entität' in r.stdout and json.load(open(K+'/quelle/haus.json', encoding='utf-8')) == alt, 'unfertiger Stand wird abgelehnt, nichts geschrieben: '+r.stdout+r.stderr[-300:])
    s.click('[data-tu=weg]'); s.click('#fertig'); stand = json.loads(s.input_value('#aus'))
    falsch = json.loads(json.dumps(stand)); falsch['lampen'][0]['positionen'][0] = [9, 7, 2.4]; json.dump(falsch, open(K+'/stand.json', 'w', encoding='utf-8')); r = py('bau/uebernehmen.py', 'stand.json'); pruef(r.returncode == 1 and 'liegt nicht in' in r.stdout, 'Lampe im falschen Raum wird gemeldet')
    json.dump({**stand, 'haus': 'alt'}, open(K+'/stand.json', 'w', encoding='utf-8')); r = py('bau/uebernehmen.py', 'stand.json'); pruef(r.returncode == 1 and 'älteren haus.json' in r.stdout, 'veralteter Stand überschreibt nichts')
    json.dump(stand, open(K+'/stand.json', 'w', encoding='utf-8')); r = py('bau/uebernehmen.py', 'stand.json'); pruef(r.returncode == 0 and 'Tür im Bad' in r.stdout, r.stdout+r.stderr[-300:]); pruef('light.flur_oben' in open(K+'/werkstatt/werkstatt.html', encoding='utf-8').read().split('const D =')[1].split('"tueren"')[0], 'Werkstatt zeigt danach den neuen Stand')
    h = json.load(open(K+'/ha/config/www/hausmodell/haus.json', encoding='utf-8')); pruef({k: v for k, v in h.items() if k not in ('lampen', 'raeume', 'kameraziele', 'dinge')} == {k: v for k, v in alt.items() if k not in ('lampen', 'raeume', 'kameraziele', 'dinge')}, 'alles andere unverändert'); pruef(bins() == vor, 'keine Bilder oder Netze neu gerechnet')
    pruef({'entitaet': 'switch.wallbox', 'raum': 'technik', 'position': [9.0, 1.7, .9], 'bestaetigen': True} in [{**d, 'position': [round(x, 1) for x in d['position']]} for d in h['dinge']] and len(h['dinge']) == len(alt['dinge']), 'Geräteauswahl kommt an')
    pruef(not fehler, f'Fehler {fehler[:2]}'); pruef(all(u.startswith(('file:', 'data:', 'blob:')) for u in netz), 'Werkstatt braucht kein Netz'); b.close()
    b, s = oeffne(p, port); tipp(s, 's_raeume'); s.wait_for_function('karte._a && Object.values(karte._a.st).every(x=>x.fertig) && !karte._a._fahrt && !karte._a._raf'); s.wait_for_timeout(200)
    d = s.evaluate('''()=>{const e=karte.shadowRoot.querySelector('[data-k="p_light.wohnzimmer_sofa"]').getBoundingClientRect(),w=karte._a.wirt.getBoundingClientRect(),q=karte._a.projiziere([8,7.2,.9]);return Math.hypot(e.x+e.width/2-w.x-q[0],e.y+e.height/2-w.y-q[1])}'''); pruef(d < 12, f'Knopf sitzt an der neuen Stelle ({d:.1f} px daneben)')
    tipp(s, 'mini'); s.wait_for_timeout(1200); pruef(s.locator('[data-k="p_light.flur_oben"]').is_visible(), 'neue Lampe ist im Dashboard'); tipp(s, 'p_light.flur_oben'); pruef(s.evaluate('window.rufe') == [['light', 'turn_on', {'entity_id': 'light.flur_oben'}]], 'und schaltet richtig'); pruef(not s.fehler, f'{s.fehler[:2]}'); b.close()
# PIN steht nur in dashboard.json, wenn es eine Konsole gibt
karte = lambda: json.load(open(K+'/ha/config/dashboard.json', encoding='utf-8'))['config']['views'][0]['cards'][0]; h = json.load(open(K+'/quelle/haus.json', encoding='utf-8')); ko = h['geraete'].pop('konsole'); hs = lambda: json.dump(h, open(K+'/quelle/haus.json', 'w', encoding='utf-8'))
hs(); r = py('bau/packen.py'); pruef(r.returncode == 0 and 'pin' not in karte(), 'ohne Konsole keine PIN '+r.stderr[-200:]); h['geraete']['konsole'] = ko; hs(); py('bau/packen.py'); neu_pin = karte().get('pin', ''); pruef(len(neu_pin) == 4, 'mit Konsole eine PIN'); py('bau/packen.py'); pruef(karte()['pin'] == neu_pin, 'vorhandene PIN bleibt')
for k in ('rollos', 'dinge', 'fensterlicht', 'geraete'): h.pop(k, None)
h['sprache'] = 'en'; hs(); r = [py('bau/packen.py'), py('bau/werkstatt.py')]; pruef(all(x.returncode == 0 for x in r), 'baut auch ohne Rollos und Geräte '+r[-1].stderr[-300:])
json.dump({'haus': hashlib.sha256(open(K+'/quelle/haus.json', 'rb').read()).hexdigest()[:10], 'lampen': h['lampen'], 'raeume': {}, 'kameraziele': {}, 'dinge': []}, open(K+'/stand.json', 'w', encoding='utf-8')); r = py('bau/uebernehmen.py', 'stand.json'); pruef(r.returncode == 0 and json.load(open(K+'/quelle/haus.json', encoding='utf-8'))['sprache'] == 'en', 'übernimmt auch mit eingestellter Sprache '+r.stderr[-200:])
S.shutdown(); shutil.rmtree(os.path.dirname(K)); print(f'{gut} Prüfungen bestanden, {schlecht} fehlgeschlagen'); sys.exit(1 if schlecht else 0)
