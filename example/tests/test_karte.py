"""Alle Prüfungen in echtem Chromium. Aufruf: python3 tests/test_karte.py [port] [filter]"""
import sys, re, traceback
from basis import *
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8123; FILTER = sys.argv[2] if len(sys.argv) > 2 else ''
PIN = str(json.load(open(W+'/ha/config/dashboard.json', encoding='utf-8'))['config']['views'][0]['cards'][0]['pin']); FALSCH = ''.join(str((int(c)+1) % 10) for c in PIN)
STATES = json.load(open(W+'/ha/states.json', encoding='utf-8')); HAUS = json.load(open(W+'/ha/config/www/hausmodell/haus.json', encoding='utf-8')); IDS = [i for i in STATES]
TAG = '2026-07-15T12:20:00+02:00'; tests = []; zahl = [0, 0]
def test(f): tests.append(f); return f
def pruef(b, t):
    zahl[0 if b else 1] += 1
    if not b: print('   FEHLT:', t)
def rufe(s): r = s.evaluate('()=>{const r=window.rufe;window.rufe=[];return r}'); return r
def seite(s, n): 
    k = ('s_' if s.evaluate('karte._z.seite') == 'start' else 'n_')+n
    if s.evaluate('karte._z.seite') != n: tipp(s, k); s.wait_for_timeout(60)
def warte3d(s): s.wait_for_function('karte._a && Object.values(karte._a.st).every(x=>x.fertig) && !karte._a._fahrt && !karte._a._raf')
def setze(s, o): s.evaluate('o=>setze(o)', o)
def mitte(s, k): b = s.locator(f'[data-k="{k}"]').bounding_box(); return b['x']+b['width']/2, b['y']+b['height']/2
def raumpunkt(s, id): return s.evaluate('''id=>{const a=karte._a,r=a.haus.raeume.find(r=>r.id===id),w=a.wirt.getBoundingClientRect(),P=[];for(let y=6;y<a.h;y+=9)for(let x=6;x<a.b;x+=9){if(a.raumBei(x,y)?.id===id&&karte.shadowRoot.elementFromPoint(w.left+x,w.top+y)?.tagName==='CANVAS')P.push([w.left+x,w.top+y])}return P[P.length>>1]}''', id)
def tippraum(s, id): s.wait_for_timeout(650); s.mouse.click(*raumpunkt(s, id)); s.wait_for_timeout(80)

@test
def dienste(s):
    """1. Jede Funktion ruft genau einen richtigen Dienst"""
    def ein(k, soll, warte=650): rufe(s); tipp(s, k, warte); s.wait_for_timeout(40); r = rufe(s); pruef(r == [soll], f'{k}: {r} statt {soll}')
    seite(s, 'raeume'); warte3d(s)
    for st in ('EG', 'OG'):
        if st == 'OG': tipp(s, 'mini'); warte3d(s)
        for l in HAUS['lampen']:
            id = l['entitaet']; raum = next(r for r in HAUS['raeume'] if r['id'] == l['raum'])
            if raum['stock'] != st: continue
            z = STATES[id]['state']
            if z == 'unavailable':
                tipp(s, 'p_'+id); pruef(rufe(s) == [], id+' nicht erreichbar, kein Aufruf'); continue
            ein('p_'+id, ['light', 'turn_off' if z == 'on' else 'turn_on', {'entity_id': id}])
            setze(s, {id: {'state': 'off' if z == 'on' else 'on'}}); ein('p_'+id, ['light', 'turn_on' if z == 'on' else 'turn_off', {'entity_id': id}]); setze(s, {id: {'state': z}})
    tipp(s, 'mini'); warte3d(s); tippraum(s, 'kueche'); ein('l_light.kueche_decke', ['light', 'turn_off', {'entity_id': 'light.kueche_decke'}])
    s.wait_for_timeout(650); b = s.locator('[data-k="r_light.kueche_decke"]').bounding_box(); s.mouse.move(b['x']+b['width']*.78, b['y']+24); s.mouse.down(); s.mouse.move(b['x']+b['width']*.4, b['y']+24, steps=5); s.mouse.up(); s.wait_for_timeout(40); r = rufe(s)
    pruef(len(r) == 1 and r[0][:2] == ['light', 'turn_on'] and r[0][2]['entity_id'] == 'light.kueche_decke' and 33 <= r[0][2]['brightness_pct'] <= 47, f'Helligkeit {r}')
    ein('saugen', ['vacuum', 'clean_area', {'cleaning_area_id': ['kueche'], 'entity_id': 'vacuum.robbi'}])
    tippraum(s, 'diele'); tippraum(s, 'wohnen'); tippraum(s, 'technik'); tippraum(s, 'technik'); ein('saugen', ['vacuum', 'clean_area', {'cleaning_area_id': ['diele', 'wohnzimmer'], 'entity_id': 'vacuum.robbi'}])
    setze(s, {'vacuum.robbi': {'state': 'cleaning'}}); ein('sa_1', ['vacuum', 'pause', {'entity_id': 'vacuum.robbi'}]); ein('sa_2', ['vacuum', 'return_to_base', {'entity_id': 'vacuum.robbi'}]); setze(s, {'vacuum.robbi': {'state': 'paused'}}); ein('sa_1', ['vacuum', 'start', {'entity_id': 'vacuum.robbi'}])
    seite(s, 'rollos')
    for r in HAUS['rollos']:
        for k, d in (('ra_', 'open_cover'), ('rs_', 'stop_cover'), ('rz_', 'close_cover')): ein(k+r['entitaet'], ['cover', d, {'entity_id': r['entitaet']}], 620 if k == 'ra_' else 20)
        von = STATES[r['entitaet']]['attributes']['current_position']; b = s.locator(f'[data-k="w_{r["entitaet"]}"]').bounding_box(); x = b['x']+b['width']/2; ziel = 50 if von != 50 else 20; y = b['y']+95
        s.mouse.move(x, y); s.mouse.down(); s.mouse.move(x, y+(von-ziel)*1.74, steps=6); s.mouse.up(); s.wait_for_timeout(30); q = rufe(s); pruef(len(q) == 1 and q[0][:2] == ['cover', 'set_cover_position'] and abs(q[0][2]['position']-ziel) <= 1 and q[0][2]['entity_id'] == r['entitaet'], f'Rollo ziehen {q}')
    alle = [r['entitaet'] for r in HAUS['rollos']]; ein('alle_auf', ['cover', 'open_cover', {'entity_id': alle}]); ein('alle_zu', ['cover', 'close_cover', {'entity_id': alle}])
    seite(s, 'energie'); ein('wallbox', ['switch', 'turn_on', {'entity_id': 'switch.wallbox'}]); setze(s, {'switch.wallbox': {'state': 'on'}}); ein('wallbox', ['switch', 'turn_off', {'entity_id': 'switch.wallbox'}])
    seite(s, 'sicherheit'); setze(s, {'lock.haustuer': {'state': 'unlocked'}, 'input_boolean.konsole_gesperrt': {'state': 'off'}}); ein('schloss', ['lock', 'lock', {'entity_id': 'lock.haustuer'}]); ein('ko_si', ['input_boolean', 'turn_on', {'entity_id': 'input_boolean.konsole_gesperrt'}])

@test
def geraete(s):
    """Andere Geräte: jede Art ruft genau den richtigen Dienst, Heikles erst nach zweitem Tipp, viel bleibt übersichtlich"""
    def ein(k, soll, warte=650): rufe(s); tipp(s, k, warte); s.wait_for_timeout(40); r = rufe(s); pruef(r == ([soll] if soll else []), f'{k}: {r} statt {soll}')
    da = lambda id: s.locator(f'[data-k="p_{id}"]').count() == 1; zu = lambda: tipp(s, 'ding_zu'); auf = lambda id: (s.evaluate('id=>karte._tu_ding(id)', id), s.wait_for_timeout(60))
    seite(s, 'raeume'); warte3d(s)
    pruef(da('switch.kaffeemaschine') and da('climate.wohnzimmer') and not da('switch.kuehlschrank') and not da('cover.kueche'), 'Übersicht zeigt nur, was etwas tut'); setze(s, {'binary_sensor.fenster_kueche': {'state': 'on'}}); s.wait_for_timeout(50); pruef(da('binary_sensor.fenster_kueche'), 'offenes Fenster erscheint'); setze(s, {'binary_sensor.fenster_kueche': {'state': 'off'}})
    ein('p_switch.kaffeemaschine', ['switch', 'turn_off', {'entity_id': 'switch.kaffeemaschine'}])
    ein('g_rollo', None); pruef(da('cover.kueche') and not da('light.kueche_decke'), 'Filter Rollos'); ein('p_cover.kueche', None)
    for k, d in (('auf', 'open_cover'), ('halt', 'stop_cover'), ('zu', 'close_cover')): ein('db_'+k, ['cover', d, {'entity_id': 'cover.kueche'}])
    s.wait_for_timeout(650); b = s.locator('[data-k="db_regler"]').bounding_box(); s.mouse.move(b['x']+b['width']*.95, b['y']+24); s.mouse.down(); s.mouse.move(b['x']+b['width']*.4, b['y']+24, steps=5); s.mouse.up(); s.wait_for_timeout(40); r = rufe(s); pruef(len(r) == 1 and r[0][:2] == ['cover', 'set_cover_position'] and 33 <= r[0][2]['position'] <= 47, f'Rollo auf Stellung {r}')
    ein('p_cover.garage', None); ein('db_auf', None); s.wait_for_timeout(200); s.locator('[data-k="db_auf"]').click(force=True); pruef(rufe(s) == [], 'Tor: schneller zweiter Tipp zählt nicht'); ein('db_auf', ['cover', 'open_cover', {'entity_id': 'cover.garage'}], 700)
    ein('db_auf', None); s.wait_for_timeout(5300); ein('db_auf', None, 0); s.evaluate("karte._tu_ding_tu('cover.garage|auf');karte._tu_ding_tu('switch.kuehlschrank|um');karte._tu_ding_um('switch.kuehlschrank')"); pruef(rufe(s) == [], 'kein Weg an der Rückfrage vorbei')
    auf('switch.kuehlschrank'); ein('db_um', None); ein('db_um', ['switch', 'turn_off', {'entity_id': 'switch.kuehlschrank'}], 700)
    auf('climate.wohnzimmer'); ein('db_waermer', ['climate', 'set_temperature', {'temperature': 22, 'entity_id': 'climate.wohnzimmer'}]); ein('db_kuehler', ['climate', 'set_temperature', {'temperature': 21, 'entity_id': 'climate.wohnzimmer'}]); ein('db_aus', ['climate', 'set_hvac_mode', {'hvac_mode': 'off', 'entity_id': 'climate.wohnzimmer'}])
    setze(s, {'climate.wohnzimmer': {'state': 'heat', 'attributes': {**STATES['climate.wohnzimmer']['attributes'], 'temperature': 28}}}); s.wait_for_timeout(50); pruef(s.locator('[data-k="db_waermer"]').is_disabled(), 'nicht über das Höchste'); auf('climate.schlafzimmer'); ein('db_an', ['climate', 'set_hvac_mode', {'hvac_mode': 'heat', 'entity_id': 'climate.schlafzimmer'}])
    auf('media_player.fernseher'); ein('db_play', ['media_player', 'media_play_pause', {'entity_id': 'media_player.fernseher'}]); ein('db_aus', ['media_player', 'turn_off', {'entity_id': 'media_player.fernseher'}])
    auf('vacuum.robbi'); ein('db_start', ['vacuum', 'start', {'entity_id': 'vacuum.robbi'}]); auf('lock.haustuer'); pruef(s.locator('[data-k="db_ab"]').is_disabled() and s.evaluate("(()=>{karte._tu_ding_tu('lock.haustuer|auf');return window.rufe.length})()") == 0, 'Schloss: auf dem Plan nie aufschließen'); setze(s, {'lock.haustuer': {'state': 'unlocked'}}); ein('db_ab', ['lock', 'lock', {'entity_id': 'lock.haustuer'}])
    for id in ('binary_sensor.fenster_bad', 'sensor.bad_temperatur'): auf(id); pruef(s.locator('[data-k="ding_tasten"]').count() == 0, f'{id} zeigt nur an')
    zu(); setze(s, {'cover.kueche': None, 'switch.kaffeemaschine': {'state': 'unavailable'}}); auf('cover.kueche'); pruef(all(s.locator(f'[data-k="db_{k}"]').is_disabled() for k in ('auf', 'zu')), 'fehlendes Rollo lässt sich nicht bedienen'); zu(); tippraum(s, 'kueche'); pruef('Nicht erreichbar' in s.locator('[data-k="dz_switch.kaffeemaschine"]').inner_text(), 'Ausfall steht da')
    setze(s, {'binary_sensor.rauchmelder': {'state': 'on'}, 'lock.haustuer': {'state': 'unlocked'}}); ein('g_rollo', None); pruef(da('binary_sensor.rauchmelder') and s.locator('.tafel .ding').first.get_attribute('data-k') == 'dz_binary_sensor.rauchmelder', 'Alarm steht bei jedem Filter auf dem Plan und oben in der Tafel')

@test
def seiten_ohne_dienst(s):
    """Öffnen, Wechseln, Schließen, Kamerafahrten, Raumwahl, Drehen: kein Dienst"""
    for n in ('raeume', 'rollos', 'energie', 'sicherheit', 'raeume', 'start', 'energie', 'start'): seite(s, n)
    for k in ('sch_tuer',): tipp(s, k); pruef(s.evaluate('karte._z.seite') == 'sicherheit', 'Schild führt zur Sicherheit')
    seite(s, 'start'); tipp(s, 'sch_auto'); pruef(s.evaluate('karte._z.seite') == 'energie', 'Autoschild führt zur Energie')
    seite(s, 'raeume'); warte3d(s); tipp(s, 'f_fernseher'); warte3d(s); pruef(s.locator('[data-k="ko_tv"]').is_visible(), 'Konsole beim Fernseher'); tipp(s, 'f_heim'); warte3d(s); tipp(s, 'f_waschmaschine'); warte3d(s); tipp(s, 'f_heim'); warte3d(s); tippraum(s, 'wc'); tipp(s, 'leer'); pruef(rufe(s) == [], 'kein Dienst')

@test
def fahrzeug(s):
    """Parkrichtung nach Kompass, offene Teile am Auto stehen auf der Startseite und bei Energie"""
    lage = lambda: s.evaluate("[...karte.shadowRoot.querySelectorAll('.lagen img')].map(e=>e.dataset.k.split('__')[1]).filter(x=>x.startsWith('auto'))"); schild = lambda: s.locator('[data-k="sch_auto"]'); au = STATES['device_tracker.auto']['attributes']
    seite(s, 'start'); s.wait_for_timeout(1200); pruef(lage() == ['auto'] and 'offen' not in (schild().get_attribute('class') or ''), f'wie im Bild: {lage()}')
    for h, soll in ((0, 'auto_gedreht'), (350, 'auto_gedreht'), (100, 'auto'), (260, 'auto'), (80, 'auto_gedreht')): setze(s, {'device_tracker.auto': {'state': 'home', 'attributes': {**au, 'heading': h}}}); s.wait_for_timeout(80); pruef(lage() == [soll], f'Kompass {h}: {lage()}')
    setze(s, {'device_tracker.auto': {'state': 'home', 'attributes': {'friendly_name': 'Auto'}}}); s.wait_for_timeout(80); pruef(lage() == ['auto_gedreht'], 'ohne Kompass bleibt die letzte Stellung'); setze(s, {'device_tracker.auto': {'state': 'not_home', 'attributes': au}}); s.wait_for_timeout(80); pruef(lage() == [], 'unterwegs steht keins da')
    setze(s, {'device_tracker.auto': {'state': 'home', 'attributes': au}, 'cover.auto_kofferraum': {'state': 'open'}}); s.wait_for_timeout(80); pruef(schild().inner_text().strip() == 'Kofferraum offen' and 'offen' in schild().get_attribute('class'), 'Kofferraum steht im Schild')
    setze(s, {'binary_sensor.auto_fahrertuer': {'state': 'on'}}); s.wait_for_timeout(80); pruef(schild().inner_text().strip() == '2 offen am Auto', 'zwei offen'); f = s.evaluate(LAYOUT); pruef(not f, f'Start: {f}'); seite(s, 'energie'); pruef('Fahrertür, Kofferraum offen' in s.locator('.autozeile').inner_text(), 'Energie nennt beide'); f = s.evaluate(LAYOUT); pruef(not f, f'Energie: {f}')
    for z in ('unavailable', 'unknown'): setze(s, {'binary_sensor.auto_fahrertuer': {'state': z}, 'cover.auto_kofferraum': {'state': z}}); seite(s, 'start'); s.wait_for_timeout(80); pruef('offen' not in schild().inner_text(), z)
    pruef(rufe(s) == [], 'kein Dienst')

@test
def aufschliessen(s):
    """2. Haustür: zwei getrennte Tipps, 0,6 bis 5 s"""
    seite(s, 'sicherheit'); s.wait_for_timeout(700); x, y = mitte(s, 'schloss'); klick = lambda: s.mouse.click(x, y)
    klick(); pruef(rufe(s) == [], 'erster Tipp'); klick(); klick(); s.wait_for_timeout(300); klick(); pruef(rufe(s) == [], 'schnelle Tipps zählen nicht'); pruef('Nochmal' in s.locator('[data-k="schloss"]').inner_text(), 'fragt nach')
    s.wait_for_timeout(500); klick(); pruef(rufe(s) == [['lock', 'unlock', {'entity_id': 'lock.haustuer'}]], 'zweiter Tipp nach 0,8 s'); s.wait_for_timeout(100); klick(); klick(); pruef(rufe(s) == [], 'danach nichts mehr')
    s.wait_for_timeout(800); klick(); s.wait_for_timeout(5300); klick(); pruef(rufe(s) == [], 'nach 5,3 s zählt er nicht')
    s.wait_for_timeout(700); s.evaluate('()=>{karte._scharf=null;karte._zeichne()}'); s.wait_for_timeout(700)
    # ohne Zeitgeber: Takt anhalten, trotzdem darf es nach 5 s nicht zählen
    s.evaluate('clearInterval(karte._uhr)'); klick(); s.wait_for_timeout(5200); klick(); pruef(rufe(s) == [], 'Frist wird beim Tipp geprüft'); s.wait_for_timeout(200); klick(); pruef(rufe(s) == [], 'neu scharf, aber zu schnell')
    s.wait_for_timeout(700); s.evaluate('karte._seite("energie")'); seite(s, 'sicherheit'); s.wait_for_timeout(700); klick(); pruef(rufe(s) == [], 'Seitenwechsel entschärft'); s.wait_for_timeout(700)
    setze(s, {'lock.haustuer': {'state': 'unavailable'}}); klick(); setze(s, {'lock.haustuer': {'state': 'locked'}}); s.wait_for_timeout(700); klick(); pruef(rufe(s) == [], 'Zustandswechsel entschärft')
    setze(s, {'lock.haustuer': {'state': 'unlocked'}}); klick(); pruef(rufe(s) == [], 'frisch gewechselte Taste nimmt nichts an')

@test
def doppeltipps(s):
    """2. Doppeltipp löst nichts aus, das gerade aufgetaucht ist"""
    for n in ('raeume', 'rollos', 'energie', 'sicherheit'):
        s.wait_for_timeout(700); x, y = mitte(s, 's_'+n); s.mouse.click(x, y); s.mouse.click(x, y); s.wait_for_timeout(60); s.mouse.click(x, y); pruef(s.evaluate('karte._z.seite') == n, f'bleibt auf {n}'); pruef(rufe(s) == [], n)
        s.wait_for_timeout(700); x, y = mitte(s, 'n_start'); s.mouse.dblclick(x, y); s.wait_for_timeout(60); pruef(s.evaluate('karte._z.seite') == 'start', 'Start bleibt Start')
    # Raster über jede Seite: Doppeltipp auf Navigation, dann sofort überall tippen
    for n in ('rollos', 'energie', 'sicherheit'):
        s.evaluate('n=>{karte._seite("start");karte._seite(n)}', n)
        s.evaluate('()=>{for(const b of karte.shadowRoot.querySelectorAll("button"))b.click()}'); pruef(rufe(s) == [], 'frische Tasten auf '+n)
    s.evaluate('karte._seite("raeume")'); warte3d(s); s.wait_for_timeout(700); s.locator('[data-k="p_light.esstisch"]').dblclick(); r = rufe(s); pruef(len(r) == 1, f'Lampe doppelt: {r}')
    s.wait_for_timeout(700); x, y = mitte(s, 'p_light.esstisch'); s.mouse.click(x, y); setze(s, {'light.esstisch': {'state': 'off'}}); s.wait_for_timeout(150); s.mouse.click(x, y); r = rufe(s); pruef(len(r) == 1, f'umgeschaltet und gleich nochmal: {r}')
    kam = lambda: [round(x, 3) for x in s.evaluate('[karte._a.kam.dreh,karte._a.kam.neig,karte._a.kam.abstand,...karte._a.kam.ziel]')]; warte3d(s); k = kam(); s.wait_for_timeout(700); x, y = raumpunkt(s, 'kueche'); s.mouse.move(x, y); s.mouse.down(); s.mouse.move(x+120, y+30, steps=5); s.mouse.up(); s.wait_for_timeout(100); pruef(kam() != k and s.evaluate('karte._z.wahl.length') == 0, 'Ziehen dreht, wählt nicht')
    s.wait_for_timeout(700); p = raumpunkt(s, 'kueche'); s.mouse.dblclick(*p); s.wait_for_timeout(300); warte3d(s); pruef(kam() == k, 'Doppeltipp stellt die Ansicht zurück'); pruef(s.evaluate('karte._z.wahl.length') == 0, 'Doppeltipp lässt die Auswahl, wie sie war')
    s.wait_for_timeout(700); p = raumpunkt(s, 'kueche'); s.mouse.move(*p); s.mouse.down(); s.mouse.move(p[0]+5, p[1]+4); s.mouse.up(); s.wait_for_timeout(60); pruef(s.evaluate('karte._z.wahl[0]') == 'kueche', '6 px sind noch ein Tipp'); b = mitte(s, 'saugen'); s.mouse.click(*b); pruef(rufe(s) == [], 'Hier saugen ist frisch gesperrt')

@test
def pin(s):
    """2. Kein Weg an der PIN vorbei, fünf falsche sperren eine Minute"""
    def tippe(z):
        for c in z: s.locator(f'[data-k="pin_{c}"]').click(); s.wait_for_timeout(20)
    ko = ['input_boolean', 'turn_off', {'entity_id': 'input_boolean.konsole_gesperrt'}]
    seite(s, 'sicherheit'); s.wait_for_timeout(700); x, y = mitte(s, 'ko_si'); s.mouse.dblclick(x, y); s.wait_for_timeout(50); pruef(rufe(s) == [] and s.locator('[data-k="pin_1"]').is_visible(), 'PIN-Feld offen, nichts geschaltet'); pruef(s.evaluate('karte._ziffern') == '', 'Doppeltipp tippt keine Ziffer')
    s.wait_for_timeout(650); tippe(PIN[:-1]); s.wait_for_timeout(700); tipp(s, 'pin_ok'); pruef(rufe(s) == [], 'unvollständige PIN'); s.wait_for_timeout(700)
    pruef(PIN not in s.evaluate('karte.shadowRoot.innerHTML'), 'PIN steht nicht im DOM'); pruef(PIN not in s.evaluate('JSON.stringify(karte._k)'), 'PIN nicht in der Restkonfiguration')
    tippe(PIN[:-1]); tipp(s, 'pin_weg'); s.wait_for_timeout(60); pruef(s.evaluate('karte._ziffern') is None, 'Abbrechen leert'); tipp(s, 'ko_si'); s.wait_for_timeout(650); tippe(PIN[-1]); tipp(s, 'pin_ok'); pruef(rufe(s) == [], 'Reste der alten Eingabe zählen nicht')
    s.evaluate('karte._seite("energie")'); pruef(s.evaluate('karte._ziffern') is None and not s.locator('[data-k="pin_1"]').is_visible(), 'Seitenwechsel schließt das Feld'); seite(s, 'sicherheit'); tipp(s, 'ko_si'); s.wait_for_timeout(650)
    for i in range(3): tippe(FALSCH); tipp(s, 'pin_ok'); s.wait_for_timeout(700)
    pruef('Gesperrt' in s.locator('[role=dialog]').inner_text(), 'nach fünf Fehlern gesperrt'); pruef(s.locator('[data-k="pin_1"]').is_disabled(), 'Tasten aus')
    s.evaluate('window.neu()'); s.wait_for_function('karte.shadowRoot.querySelector(".uhr")'); seite(s, 'sicherheit'); tipp(s, 'ko_si'); s.wait_for_timeout(100); pruef('Gesperrt' in s.locator('[role=dialog]').inner_text(), 'Sperre übersteht neue Karte'); pruef(rufe(s) == [], 'nichts geschaltet')
    s.reload(); s.wait_for_function('window.bereit&&karte.shadowRoot.querySelector(".uhr")'); seite(s, 'sicherheit'); tipp(s, 'ko_si'); s.wait_for_timeout(100); pruef('Gesperrt' in s.locator('[role=dialog]').inner_text(), 'Sperre übersteht Neuladen')
    s.evaluate('()=>{const n=Date.now.bind(Date);Date.now=()=>n()+61000}'); s.wait_for_timeout(1900); pruef(s.locator('[data-k="pin_1"]').is_enabled(), 'nach einer Minute wieder frei'); tippe(PIN); s.wait_for_timeout(650); s.locator('[data-k="pin_ok"]').dblclick(); r = rufe(s); pruef(r == [ko], f'richtige PIN schaltet genau einmal: {r}')
    for z in ('unavailable', 'unknown', 'off'): setze(s, {'input_boolean.konsole_gesperrt': {'state': 'on'}}); tipp(s, 'ko_si', 700); s.wait_for_timeout(50); setze(s, {'input_boolean.konsole_gesperrt': {'state': z}}); s.wait_for_timeout(50); pruef(s.evaluate('karte._ziffern') is None, 'Feld schließt bei '+z)
    s.evaluate('()=>{const k=structuredClone(karte._k);delete k.pin;karte.setConfig(k)}'); setze(s, {'input_boolean.konsole_gesperrt': {'state': 'on'}}); tipp(s, 'ko_si', 700); s.wait_for_timeout(100); pruef('Keine PIN' in s.locator('[role=dialog]').inner_text() and s.locator('[data-k="pin_1"]').is_disabled(), 'ohne PIN bleibt es zu'); pruef(rufe(s) == [], 'nichts')

@test
def ruhe(s):
    """Nach 5 Minuten zurück zum Start"""
    seite(s, 'sicherheit'); tipp(s, 'ko_si'); s.wait_for_timeout(100); s.evaluate('()=>{window._n=Date.now.bind(Date);Date.now=()=>_n()+290000}'); s.wait_for_timeout(1200); pruef(s.evaluate('karte._z.seite') == 'sicherheit', 'vor 5 Minuten noch da')
    s.evaluate('()=>{Date.now=()=>_n()+302000}'); s.wait_for_timeout(1200); pruef(s.evaluate('karte._z.seite') == 'start' and s.evaluate('karte._ziffern') is None, 'nach 5 Minuten Start, PIN-Feld zu'); pruef(rufe(s) == [], 'kein Dienst')

BOESE = re.compile(r'undefined|NaN|\bnull\b|\[object|Infinity|Invalid')
@test
def ausfaelle(s):
    """3. Jede Entität fehlend, unavailable, unknown auf jeder Seite"""
    alle = s.evaluate('''async()=>{const r=[];const org=structuredClone(alle());const lies=()=>{const t=[];for(const e of karte.shadowRoot.querySelectorAll('.start,.seite,.ueber'))if(!e.hidden){t.push(e.innerText);for(const x of e.querySelectorAll('[aria-label]'))t.push(x.getAttribute('aria-label'))}return t.join(' | ')};
      for(const z of [null,'unavailable','unknown'])for(const id of [...Object.keys(org),'*'])for(const n of ['start','raeume','rollos','energie','sicherheit']){window.setze(org);if(karte._z.seite!==n)karte._seite(n);const o={};for(const k of id==='*'?Object.keys(org):[id])o[k]=z===null?null:{state:z,attributes:z==='unknown'?org[k].attributes:{friendly_name:org[k].attributes.friendly_name}};window.setze(o);r.push([String(z),id,n,lies()]);if(n==='raeume'&&id==='*'){for(const w of ['kueche','wohnen']){karte._z.wahl=[w];karte._zeichne();r.push([String(z),id,n,lies()])}karte._z.wahl=[]}
      for(const b of karte.shadowRoot.querySelectorAll('button:not([data-tu=seite])')){}}
      window.setze(org);return r}''')
    schlecht = [a[:3] for a in alle if BOESE.search(a[3])]; pruef(not schlecht, f'schlechte Texte: {schlecht[:5]}'); pruef(len(alle) > 300, f'{len(alle)} Fälle'); H = {(a[0], a[1], a[2]): a[3] for a in alle}
    for z in ('null', 'unavailable', 'unknown'):
        w = '–' if z == 'unknown' else 'Nicht erreichbar'
        t = H[(z, 'binary_sensor.rauchmelder', 'sicherheit')]; pruef('kein Rauch' not in t and w in t, 'Rauchmelder '+z); pruef('Rauchmelder nicht erreichbar' in H[(z, 'binary_sensor.rauchmelder', 'start')], 'Hinweis Rauchmelder '+z)
        t = H[(z, 'lock.haustuer', 'sicherheit')]; pruef('abgeschlossen' not in t and w in t and 'Aufschließen' not in t, 'Schloss '+z); t = H[(z, 'switch.wallbox', 'energie')]; pruef('aus' not in t.split('Wallbox')[1].split('|')[0].lower().replace('auto', '') and w in t, 'Wallbox '+z)
        t = H[(z, 'input_boolean.konsole_gesperrt', 'sicherheit')]; pruef('freigegeben' not in t and w in t, 'Konsole '+z)
        for r in HAUS['rollos']: pruef(f'{r["name"]}: {w}' in H[(z, r['entitaet'], 'rollos')], 'Rollo '+z)
        for i in ('sensor.stromverbrauch', 'sensor.strompreis', 'sensor.auto_akku'): pruef(w in H[(z, i, 'energie')], i+z)
    # Tippen auf tote Sachen ruft nichts
    setze(s, {i: {'state': 'unavailable', 'attributes': {}} for i in IDS}); 
    for n in ('raeume', 'rollos', 'energie', 'sicherheit'):
        s.evaluate('n=>karte._seite(n)', n); s.wait_for_timeout(700); s.evaluate('()=>{for(const b of karte.shadowRoot.querySelectorAll("button:not([data-tu=seite]):not([data-tu=stock]):not([data-tu=fahrt])"))b.click()}')
    pruef(rufe(s) == [], 'tote Geräte lösen nichts aus')

@test
def krumme_werte(s):
    """Falsche Typen, Sonderzeichen, HTML in Texten"""
    boese = '<img src=x onerror="window.gehackt=1"><b>x</b>"\'&'
    setze(s, {i: {'attributes': {**STATES[i]['attributes'], 'friendly_name': boese}} for i in IDS}); setze(s, {'person.anna': {'state': boese}, 'vacuum.robbi': {'state': 'error', 'attributes': {'friendly_name': boese, 'supported_features': 30524}}, 'weather.zuhause': {'state': boese, 'attributes': {'temperature': boese}}, 'camera.einfahrt': {'attributes': {'friendly_name': boese, 'entity_picture': 'javascript:alert(1)'}}})
    for n in ('start', 'raeume', 'rollos', 'energie', 'sicherheit'): s.evaluate('n=>karte._seite(n)', n); s.wait_for_timeout(250); pruef(s.evaluate('karte.shadowRoot.querySelectorAll("img[src=x],[onerror],.start b b,.seite b b").length') == 0, 'HTML auf '+n)
    s.evaluate('karte._seite("raeume")'); s.evaluate('()=>{karte._z.wahl=["kueche"];karte._zeichne();karte._meldung("<img src=x onerror=window.gehackt=1>")}'); s.wait_for_timeout(100); pruef(not s.evaluate('window.gehackt'), 'nichts ausgeführt')
    text = []
    for a in ({'current_position': None}, {'current_position': 'x'}, {'current_position': 250}, {}): setze(s, {'cover.mia': {'state': 'open', 'attributes': a}}); s.evaluate('karte._seite("rollos")'); text.append(s.evaluate('karte.shadowRoot.querySelector(".seite").innerText'))
    for a in ({'today': [None]*24}, {'today': 'x'}, {'today': [.2, 'y']}, {'today': [.25]*24}, {'today': [-.02+i*.001 for i in range(96)]}, {}): setze(s, {'sensor.strompreis': {'state': 'x', 'attributes': a}}); s.evaluate('karte._seite("energie")'); text.append(s.evaluate('karte.shadowRoot.querySelector(".seite").innerText'))
    for h in ({'brightness': None}, {'brightness': 'x', 'rgb_color': None}, {'brightness': 0, 'rgb_color': [1, 'a', 3], 'supported_color_modes': 'hs'}): setze(s, {'light.kueche_decke': {'state': 'on', 'attributes': h}}); s.evaluate('()=>{karte._seite("raeume");karte._z.wahl=["kueche"];karte._zeichne()}'); s.wait_for_timeout(200); text.append(s.evaluate('karte.shadowRoot.querySelector(".seite").innerText'))
    pruef(not any(BOESE.search(t) for t in text), 'krumme Werte'); pruef(rufe(s) == [], 'kein Dienst')

LAYOUT = '''()=>{const R=karte.shadowRoot,aus=[],K=karte.getBoundingClientRect(),v=[...R.querySelectorAll('.start *,.seite:not([hidden]) *,.ueber *')].filter(e=>{if(R.querySelector('.ueber *')&&!e.closest('.ueber'))return false;const r=e.getBoundingClientRect(),c=getComputedStyle(e);for(let p=e.parentElement;p;p=p.parentElement)if(getComputedStyle(p).overflowY==='auto'){const q=p.getBoundingClientRect();if(r.bottom>q.bottom+1||r.top<q.top-1)return false}/* im Rollbereich gerade nicht sichtbar */return r.width&&r.height&&c.visibility!=='hidden'&&c.display!=='none'});
 const name=e=>(e.dataset?.k||e.tagName)+':'+(e.textContent||'').trim().slice(0,24);const bl=v.filter(e=>e.tagName==='BUTTON'||(e.childNodes.length&&[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())&&!e.closest('button'))||e.tagName==='INPUT'||e.matches('.fenster,canvas'));
 for(const e of bl){const r=e.getBoundingClientRect();if(e.tagName==='CANVAS')continue;if(r.left<K.left-1||r.top<K.top-1||r.right>K.right+1||r.bottom>K.bottom+1)aus.push('ragt raus '+name(e));const sz=e.closest('svg');const f=parseFloat(getComputedStyle(e).fontSize)*(sz?sz.getBoundingClientRect().width/sz.viewBox.baseVal.width:1);if(e.textContent.trim()&&f<19.9)aus.push('Schrift '+f+' '+name(e));if((e.tagName==='BUTTON'||e.tagName==='INPUT')&&(r.width<43.9||r.height<43.9))aus.push('Tippfläche '+name(e)+' '+r.width+'x'+r.height);
  for(let p=e.parentElement;p&&p!==R;p=p.parentElement){const c=getComputedStyle(p),q=p.getBoundingClientRect();if(c.overflow!=='visible'&&c.overflowY!=='auto'&&!e.matches('.kurz')&&(r.bottom>q.bottom+1.5||r.right>q.right+1.5||r.top<q.top-1.5)){aus.push('abgeschnitten '+name(e)+' in '+(p.className||p.tagName));break}}}
 for(let i=0;i<bl.length;i++)for(let j=i+1;j<bl.length;j++){const a=bl[i],b=bl[j];if(a.contains(b)||b.contains(a)||a.tagName==='CANVAS'||b.tagName==='CANVAS')continue;const p=a.getBoundingClientRect(),q=b.getBoundingClientRect(),x=Math.min(p.right,q.right)-Math.max(p.left,q.left),y=Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top);if(x>1.5&&y>1.5)aus.push('überdeckt '+name(a)+' / '+name(b)+' '+x.toFixed(0)+'x'+y.toFixed(0))}
 return aus}'''
def ansichten(s):
    yield 'start'
    s.evaluate('karte._seite("raeume")'); warte3d(s); s.wait_for_timeout(80); yield 'raeume'
    for w in (['kueche'], ['wohnen'], ['kueche', 'wohnen', 'diele', 'wc', 'technik'], ['technik']): s.evaluate('w=>{karte._z.wahl=w;karte._zeichne()}', w); s.wait_for_timeout(60); yield 'raeume '+'+'.join(w)
    for d in (40, 130, 220): s.evaluate('d=>{karte._z.wahl=[];karte._zeichne();karte._a.kam.dreh=d;karte._a.kam.neig=30;karte._a.anfordern()}', d); s.wait_for_timeout(120); yield f'gedreht {d}'
    for z in ('fernseher', 'waschmaschine'): s.evaluate('z=>{karte._tu_fahrt(z)}', z); s.wait_for_timeout(1000); warte3d(s); yield z
    s.evaluate('karte._tu_stock("OG")'); s.wait_for_timeout(1000); warte3d(s); yield 'oben'
    for n in ('rollos', 'energie', 'sicherheit'): s.evaluate('n=>karte._seite(n)', n); s.wait_for_timeout(60); yield n
    s.evaluate('karte._tu_aufschliessen()'); yield 'scharf'
    if s.evaluate('karte._c.z("input_boolean.konsole_gesperrt")?.state') == 'on': s.evaluate('karte._tu_pin()'); s.wait_for_timeout(60); yield 'pin'
    s.evaluate('karte._seite("start")')
@test
def layout(s):
    """4. Nichts ragt heraus oder überdeckt sich, auch bei langen Texten"""
    lang = 'Donaudampfschifffahrtsgesellschaftskapitänsbeleuchtung im langen Flur'
    faelle = {'normal': {}, 'lang': {i: {'attributes': {**STATES[i]['attributes'], 'friendly_name': lang}} for i in IDS} | {'person.ben': {'state': 'Ferienhaus an der Mecklenburgischen Seenplatte', 'attributes': {'friendly_name': 'Benjamin-Maximilian Mustermann'}}, 'weather.zuhause': {'state': 'lightning-rainy', 'attributes': {'temperature': -18.6}}, 'sensor.stromverbrauch': {'state': '123456'}},
              'alarm': {'binary_sensor.rauchmelder': {'state': 'on'}, 'lock.haustuer': {'state': 'unlocked'}, 'vacuum.robbi': {'state': 'error'}, 'person.anna': {'state': 'not_home'}}, 'weg': {i: {'state': 'unavailable', 'attributes': {}} for i in IDS}}
    for sprache in ('de', 'en'):
        oeffne_in(s, sprache); namen = s.evaluate('alle()')
        for n, o in faelle.items():
            if sprache == 'en' and n == 'lang': continue   # lange Namen sind in jeder Sprache gleich lang
            setze(s, namen); setze(s, o)
            for a in ansichten(s): f = s.evaluate(LAYOUT); pruef(not f, f'{sprache}/{n}/{a}: {f[:4]}')

@test
def haengen(s):
    """5. Aus- und wieder einhängen lässt nichts übrig"""
    lies = lambda: s.evaluate('()=>({i:window._z.size,l:window._l,a:window.abos,r:window._raf.size,o:window._ro})'); s.wait_for_timeout(300)
    s.evaluate('karte._seite("raeume")'); warte3d(s); s.wait_for_timeout(300); s.evaluate('()=>{window.k1=karte;window.gl1=karte._a.gl;karte.remove()}'); s.wait_for_timeout(4000); r = lies(); pruef(r == {'i': 0, 'l': 0, 'a': 0, 'r': 0, 'o': 0}, f'nach Aushängen: {r}'); pruef(s.evaluate('gl1.isContextLost()'), 'Grafikspeicher freigegeben')
    s.evaluate('document.querySelector("#karte").append(k1)'); s.wait_for_function('k1.shadowRoot.querySelector(".uhr")'); s.wait_for_timeout(400); v = lies()
    for _ in range(4): s.evaluate('()=>{k1.remove();document.querySelector("#karte").append(k1)}'); s.wait_for_timeout(250)
    n = lies(); pruef({**n, 'r': 0} == {**v, 'r': 0}, f'fünfmal eingehängt: {v} -> {n}'); pruef(n['i'] == 1 and n['a'] == 1, f'ein Takt, ein Abo: {n}')
    s.evaluate('()=>{for(let i=0;i<4;i++){k1.remove();document.querySelector("#karte").append(k1)};k1.remove()}'); s.wait_for_timeout(500); r = lies(); pruef(r == {'i': 0, 'l': 0, 'a': 0, 'r': 0, 'o': 0}, f'schnell aus und ein: {r}')

@test
def innen(s):
    """3D: Licht bleibt in seiner Zone, Farbe stimmt, Zeichnen nur bei Bedarf"""
    alle_aus = {l['entitaet']: {'state': 'off'} for l in HAUS['lampen']}; setze(s, {**alle_aus, 'sun.sun': {'attributes': {'elevation': -20}}}); seite(s, 'raeume'); warte3d(s); s.wait_for_timeout(200)
    n = s.evaluate('karte._a.bilder'); s.wait_for_timeout(1500); pruef(s.evaluate('karte._a.bilder') == n, 'ruht ohne Änderung'); setze(s, {'sensor.stromverbrauch': {'state': '1'}}); s.wait_for_timeout(200); pruef(s.evaluate('karte._a.bilder') == n, 'fremde Werte zeichnen nicht neu')
    def lies(pts):
        import io; from PIL import Image
        warte3d(s); s.wait_for_timeout(120); q = s.evaluate("p=>{const w=karte._a.wirt.getBoundingClientRect();karte.shadowRoot.querySelector('.punkte').style.opacity=0;return p.map(([x,y])=>{const q=karte._a.projiziere([x,y,0]);return[q[0]+w.left,q[1]+w.top]})}", pts); im = Image.open(io.BytesIO(s.screenshot())).convert('RGB'); return [im.getpixel((round(x), round(y))) for x, y in q]
    P = {'kueche': (2, 1.6), 'wohnen': (3.6, 7.2), 'sofa': (9.2, 5.6), 'diele': (5.6, 1.4), 'wc': (6.6, 1.9), 'technik': (8.6, 1.9)}; dunkel = lies(list(P.values()))
    for lampe, hell in (('light.kueche_decke', {'kueche'}), ('light.diele', {'diele'}), ('light.wohnzimmer_sofa', {'sofa', 'wohnen'}), ('light.esstisch', {'wohnen', 'sofa'})):
        setze(s, {**alle_aus, lampe: {'state': 'on', 'attributes': {'brightness': 255, 'rgb_color': [255, 60, 40]}}}); jetzt = lies(list(P.values()))
        for (r, a, b) in zip(P, dunkel, jetzt):
            d = b[0]-a[0]
            if r not in hell: pruef(abs(d) <= 1, f'{lampe} scheint nach {r} ({d})')
        r = lampe == 'light.kueche_decke' and 'kueche' or lampe == 'light.diele' and 'diele' or lampe == 'light.esstisch' and 'wohnen' or 'sofa'; i = list(P).index(r); pruef(jetzt[i][0]-dunkel[i][0] > 25 and jetzt[i][0]-dunkel[i][0] > (jetzt[i][2]-dunkel[i][2])*1.5, f'{lampe} leuchtet rot in {r}: {dunkel[i]} -> {jetzt[i]}')
    pruef(all(q['knopf'][2] <= .9 for q in HAUS['lampen']), 'Knöpfe höchstens 0,9 m hoch')
    pruef(s.evaluate('()=>{const c=karte.shadowRoot.querySelector(".ansicht canvas");return c.width===Math.round(karte._a.b*karte._a.d)&&c.height>500}'), 'Leinwand behält nach Neuzeichnen ihre Auflösung')
    a0 = s.evaluate('karte._a.kam.abstand'); s.evaluate('''()=>{const w=karte.shadowRoot.querySelector('.ansicht'),e=(t,i,x,y)=>w.dispatchEvent(new PointerEvent(t,{pointerId:i,clientX:x,clientY:y,bubbles:true}));e('pointerdown',11,300,400);e('pointerdown',12,400,400);e('pointermove',12,500,400);e('pointerup',11,300,400);e('pointerup',12,500,400)}'''); s.wait_for_timeout(100); pruef(abs(s.evaluate('karte._a.kam.abstand')-a0/2) < .3, 'zwei Finger zoomen')
    tipp(s, 'mini'); warte3d(s); pruef(s.evaluate('karte._a.stockwerk') == 'OG' and s.locator('[data-k="p_light.mia"]').is_visible(), 'Miniatur tauscht'); s.evaluate('karte._a.zurueck()'); s.wait_for_timeout(1000); tippraum(s, 'mia'); pruef(s.locator('[data-k="saugen"]').count() == 0, 'oben kein Saugen')
    s.evaluate('karte._a.gl.getExtension("WEBGL_lose_context").loseContext()'); s.wait_for_timeout(1500); pruef(s.evaluate('!!karte._a && !karte._a.gl.isContextLost()'), 'erholt sich nach Kontextverlust')

@test
def ohne_webgl(s):
    """Ohne WebGL2 erscheint die Liste und schaltet richtig"""
    s.evaluate('()=>{const o=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return t==="webgl2"?null:o.call(this,t,...a)}}'); seite(s, 'raeume'); s.wait_for_selector('.liste'); f = s.evaluate(LAYOUT); pruef(not f, f'Liste {f[:3]}'); pruef(s.locator('.liste .lampe').count() == len(HAUS['lampen']), 'alle Lampen'); tipp(s, 'l_light.bad'); pruef(rufe(s) == [['light', 'turn_off', {'entity_id': 'light.bad'}]], 'Liste schaltet')

@test
def bildwahl(s):
    """Jahreszeit, Licht, Schnee, Fensterlicht, Auto"""
    r = s.evaluate('''async()=>{const v=document.querySelector('script')?1:1;const u=(await(await fetch('/ha/config/dashboard.json')).json()).resources[0].url.replace('/local/','/ha/config/www/').replace('karte.js','himmel.js');const m=await import(u);const o=(mo,t=1,h=12)=>({monat:mo,tag:t,stunde:h}),so=e=>({state:'above_horizon',attributes:{elevation:e}}),w=(s,t)=>({state:s,attributes:{temperature:t}});const f=(...a)=>{const l=m.lage(...a);return[l.zeit,l.licht,l.fall,l.weihnacht].join()};
      return[f(o(4),so(30),w('sunny',10)),f(o(7),so(30),w('rainy',10)),f(o(10),so(-9),w('cloudy',5)),f(o(1,20),so(20),w('snowy',-1)),f(o(1,20),so(20),w('rainy',-2)),f(o(1,20),so(20),w('sunny',-9)),f(o(12,24),so(-9),w('fog',1)),f(o(1,7),so(-9),w('sunny',1)),f(o(6,1,12),null,null),f(o(6,1,23),null,{state:'unavailable'})]}''')
    pruef(r == ['fruehling,tag,,false', 'sommer,trueb,regen,false', 'herbst,nacht,,false', 'schnee,trueb,schnee,false', 'schnee,trueb,schnee,false', 'winter,tag,,false', 'winter,nacht,nebel,true', 'winter,nacht,,false', 'sommer,tag,,false', 'sommer,nacht,,false'], f'Lage {r}')
    s.wait_for_timeout(500); la = lambda: s.evaluate('[...karte.shadowRoot.querySelectorAll(".lagen img")].map(i=>i.dataset.k.split("__")[1]).sort().join()')
    setze(s, {'sun.sun': {'attributes': {'elevation': -20}}}); s.wait_for_timeout(1200); a = la(); pruef(all(x in a for x in ('auto', 'f_bad', 'f_kueche')) and 'f_wohnen' not in a, f'nachts Lampen, West-Rollo zu: {a}'); setze(s, {'cover.wohnen_west': {'state': 'open', 'attributes': {'current_position': 80, 'supported_features': 15}}, 'device_tracker.auto': {'state': 'not_home'}, 'light.bad': {'state': 'off'}}); s.wait_for_timeout(150); a = la(); pruef('auto' not in a and 'f_bad' not in a and 'f_wohnen' in a, f'Auto weg, Bad aus: {a}'); pruef(s.locator('[data-k="sch_auto"]').count() == 0, 'kein Autoschild')

@test
def netz(s):
    """Nur eigene Dateien, jede mit Versionsnummer"""
    u = s.evaluate('performance.getEntriesByType("resource").map(e=>e.name)'); pruef(all(x.startswith(f'http://127.0.0.1:{PORT}/') for x in u), 'nichts von aussen'); e = [x for x in u if '/hausmodell/' in x]; pruef(len(e) >= 9 and all('?v=' in x for x in e), f'Versionsnummer überall: {[x for x in e if "?v=" not in x]}')

@test
def nur_haus_json(s):
    """Lampe verschieben, Raum umbenennen: nur haus.json, ohne Neurechnen"""
    h = json.loads(json.dumps(HAUS)); l = next(l for l in h['lampen'] if l['entitaet'] == 'light.diele'); l['positionen'] = [[2, 1.2, 2.4]]; l['raum'] = 'kueche'; l['knopf'] = [2, 1.2, .9]; next(r for r in h['raeume'] if r['id'] == 'kueche')['name'] = 'Kochecke'
    s.route('**/haus.json*', lambda r: r.fulfill(json=h)); s.reload(); s.wait_for_function('window.bereit&&karte.shadowRoot.querySelector(".uhr")'); seite(s, 'raeume'); warte3d(s); s.wait_for_timeout(100)
    pruef(s.locator('[data-k="n_kueche"]').inner_text() == 'Kochecke', 'neuer Name'); x, y = mitte(s, 'p_light.diele'); r = s.evaluate('([x,y])=>{const w=karte._a.wirt.getBoundingClientRect();return karte._a.raumBei(x-w.left,y-w.top)?.id}', [x, y]); pruef(r == 'kueche', f'Knopf sitzt in der Küche ({r})')

@test
def nachts_dunkel(s):
    """Nachts keine hellen Flächen"""
    import io; from PIL import Image
    setze(s, {'sun.sun': {'state': 'below_horizon', 'attributes': {'elevation': -30}}})
    for n in ('start', 'raeume', 'rollos', 'energie', 'sicherheit', 'schnee'):
        s.evaluate('n=>karte._seite(n)', 'start' if n == 'schnee' else n); n == 'schnee' and setze(s, {'weather.zuhause': {'state': 'snowy'}}); s.wait_for_timeout(1800); d = Image.open(io.BytesIO(s.screenshot())).convert('L').resize((320, 200)).tobytes(); m = sum(d)/len(d); h = sum(x > 200 for x in d)/len(d); pruef(m < 62 and h < .04, f'{n}: Mittel {m:.0f}, hell {h:.1%}')

# ---- Sprachen und weggelassene Geräte ----
WORT = re.compile(r'[A-Za-zÄÖÜäöüß]{2,}')
# Alle Texte, die eine Seite zeigen kann: jede Seite, jede Geräteart, jeder Zustand. Nutzt die Vorlagen direkt, daher schnell.
TEXTE = '''async sprache=>{const u=performance.getEntriesByType('resource').map(e=>e.name).find(n=>n.includes('/texte.js')),hol=n=>import(u.replace('texte.js',n)),X=await hol('texte.js'),S=await hol('seiten.js'),{WETTER}=await hol('gestaltung.js');
 const pseudo=x=>typeof x==='function'?(...a)=>a.join('¤')+'¤':Array.isArray(x)?x.map(pseudo):x&&typeof x==='object'?Object.fromEntries(Object.entries(x).map(([k,v])=>[k,pseudo(v)])):'¤',xx=sprache==='xx';
 const k=karte._kontext(),c0={...k};if(xx){X.SPRACHEN.xx={...pseudo(X.SPRACHEN.en),ort:'de-DE'};c0.ort={...k.ort,wochentag:'¤'};const n=x=>JSON.parse(JSON.stringify(x),(k,v)=>k==='name'?'#':v);c0.haus=n(k.haus);c0.haus.dinge.forEach(d=>{d.name='#'})}X.setzeSprache(sprache);
 const roh=k.z,ohne=e=>e&&{...e,attributes:{...e.attributes,...(xx?{friendly_name:'#',media_title:e.attributes.media_title&&'#'}:{})}},aus=new Set(),lies=html=>{const t=document.createElement('template');t.innerHTML=html;const w=document.createTreeWalker(t.content,4);while(w.nextNode())if(w.currentNode.data.trim())aus.add(w.currentNode.data.trim());for(const e of t.content.querySelectorAll('*'))for(const a of['aria-label','title','placeholder','alt'])if(e.getAttribute(a))aus.add(e.getAttribute(a))};
 const zeig=(seite,o={},s={})=>lies(S[seite]({...c0,...s,seite,z:id=>id in o?ohne(o[id]&&{...o[id],attributes:o[id].attributes||{}}):ohne(roh(id))})),H=c0.haus,g=H.geraete,mit=(id,state,a={})=>({[id]:{state,attributes:{...roh(id)?.attributes,...a}}}),TOT=['unavailable','unknown'],seiten=['start','raeume','rollos','energie','sicherheit'],alle=Object.keys(window.alle());
 for(const s of seiten){zeig(s);for(const z of[...TOT,null])zeig(s,Object.fromEntries(alle.map(i=>[i,z&&{state:z}])))}
 for(const w in WETTER)zeig('start',mit(g.wetter,w),{vorhersage:{condition:w,temperature:9,templow:-3}});zeig('start',{},{vorhersage:{condition:'sunny',temperature:9}});
 const SCHLOSS=['locked','unlocked','locking','unlocking','open','opening','jammed'];for(const z of SCHLOSS)for(const s of['start','sicherheit'])zeig(s,mit(g.schloss,z),{scharf:z==='locked'});
 for(let h=0;h<24;h++)for(const s of['start','energie'])zeig(s,{},{ort:{...c0.ort,stunde:h}});zeig('energie',mit(g.preis,'x',{today:null}));for(let m=1;m<13;m++)zeig('start',{},{ort:{...c0.ort,monat:m}});
 zeig('start',{...mit(g.rauch,'on')});zeig('sicherheit',{...mit(g.rauch,'on'),...mit(g.konsole,'off')});for(const z of['cleaning','error','docked','paused','returning','idle']){zeig('start',mit(g.sauger,z));zeig('raeume',mit(g.sauger,z));zeig('raeume',mit(g.sauger,z),{wahl:['kueche']})}
 const weg=Object.assign({},...g.personen.map(p=>mit(p,'not_home'))),lichtAus=Object.assign({},...H.lampen.map(l=>mit(l.entitaet,'off')));zeig('start',weg);zeig('start',{...weg,...lichtAus,...mit(H.lampen[0].entitaet,'on')});zeig('raeume',lichtAus);
 zeig('energie',{...mit(g.auto,'not_home'),...mit(g.wallbox,'on')});for(const f in H.kameraziele)if(H.kameraziele[f].name)zeig('raeume',{},{fahrt:f});for(const w of H.raeume)zeig('raeume',{},{wahl:[w.id],stock:w.stock});for(const s of H.stockwerke)for(const f of[null,'licht','geraet','rollo','klima','sicher'])zeig('raeume',{},{stock:s.id,gruppe:f});zeig('raeume',{},{drei:false});
 for(const z of['opening','closing','open','closed'])for(const p of[undefined,0,40,100])zeig('rollos',mit(H.rollos[0].entitaet,z,{current_position:p}));for(const s of['alle|open_cover','alle|close_cover'])zeig('rollos',{},{sicher:s});
 for(const p of[{laenge:0,rest:5},{laenge:2,rest:1,fehler:true},{laenge:0,rest:3,fehler:true},{laenge:0,gesperrt:23},{laenge:0,fehlt:true}])zeig('pin',{},{pin:p});
 const ding=(id,state,a={})=>{for(const best of[false,true]){const x={...c0,haus:{...H,dinge:[...H.dinge,{entitaet:id,raum:'kueche',position:[1,1,.9],name:'#',bestaetigen:best}]}};for(const s of[null,'um','auf','zu','los'])lies(S.raeume({...x,seite:'raeume',ding:id,sicher:s&&`${id}|${s}`,z:i=>i===id?{state,attributes:a}:ohne(roh(i))}))}};
 const alles={supported_features:65535},Z={switch:['on','off'],fan:['on','off'],input_boolean:['on','off'],humidifier:['on','off'],cover:['open','closed','opening','closing'],media_player:['playing','paused','idle','on','off','standby'],vacuum:['docked','cleaning','paused','returning','idle','error'],scene:['x'],script:['on','off'],button:['x'],lock:SCHLOSS,climate:['off','heat','cool','heat_cool','auto','dry','fan_only'],water_heater:['heat','off'],sensor:['12'],binary_sensor:['on','off']};
 for(const d in Z)for(const z of[...Z[d],...TOT]){ding(d+'.x',z,{...alles,percentage:30,volume_level:.4,current_temperature:20.5,temperature:21,hvac_modes:['off','heat']});if(d==='cover'){ding('cover.x',z,{...alles,device_class:'garage'});ding('cover.x',z,{...alles,current_position:40})}if(d==='climate')for(const h of['heating','cooling','idle','off'])ding('climate.x',z,{hvac_action:h});
  if(d==='binary_sensor')for(const q of['window','door','opening','garage_door','motion','occupancy','presence','smoke','gas','carbon_monoxide','moisture'])ding('binary_sensor.x',z,{device_class:q});if(d==='sensor')for(const e of['%','W'])ding('sensor.x',z,{unit_of_measurement:e})}
 const melde=karte._meldung,k0=karte._k,H0=karte._haus;karte._k={...karte._k,sprache};karte._meldung=t=>aus.add(t);karte._c={...karte._c,z:i=>null};karte._tu_lampe('light.x');karte._hass={...karte._hass,callService:()=>Promise.reject()};karte._dienst('a','b','c');karte._dingDienst('cover.kueche','nix');karte._dingDienst('cover.nix','auf');await new Promise(r=>setTimeout(r,50));karte._meldung=melde;karte._k=k0;
 const flach=x=>typeof x==='function'?[['1','2','3'],[1,2,3]].map(a=>{try{return String(x(...a))}catch{return''}}):x&&typeof x==='object'?Object.values(x).flatMap(flach):[x],form=x=>typeof x==='function'?'f'+x.length:Array.isArray(x)?'a'+x.length:x&&typeof x==='object'?Object.fromEntries(Object.entries(x).map(([k,v])=>[k,form(v)])):'t';
 return{gezeigt:[...aus],sprachen:Object.fromEntries(['de','en'].map(s=>[s,flach({...X.SPRACHEN[s],werkstatt:'',ort:'',name:''})])),form:['de','en'].map(s=>form(X.SPRACHEN[s]))}}'''
def oeffne_in(s, sprache): s.goto(f'http://127.0.0.1:{PORT}/ha/index.html?ein=1&sprache={sprache}'); s.wait_for_function('window.bereit&&karte.shadowRoot.querySelector(".uhr")')
woerter = lambda l: {w.lower() for t in l for w in WORT.findall(t)}
@test
def sprachen(s):
    """Deutsch und Englisch vollständig, kein Wort der anderen Sprache, kein Text außerhalb von texte.js"""
    N = json.load(open(W+'/ha/namen.en.json', encoding='utf-8')); namen = {'de': woerter(N), 'en': woerter(N.values())}
    def abweichung(a, b, pfad=''): return [x for k in {*a, *b} for x in ([pfad+k] if k not in a or k not in b or isinstance(a[k], dict) != isinstance(b[k], dict) else abweichung(a[k], b[k], pfad+k+'.') if isinstance(a[k], dict) else [] if a[k] == b[k] else [pfad+k])]
    for eigen, fremd in (('en', 'de'), ('de', 'en')):
        oeffne_in(s, eigen); r = s.evaluate(TEXTE, eigen); pruef(len(r['gezeigt']) > 250, f'{len(r["gezeigt"])} Texte'); fehl = abweichung(*r['form']); pruef(not fehl, f'fehlt in einer Sprache oder hat andere Form: {fehl}')
        verboten = (woerter(r['sprachen'][fremd]) | namen[fremd]) - woerter(r['sprachen'][eigen]) - namen[eigen] - {'mia', 'robbi'}; rest = [t for t in r['gezeigt'] if woerter([t]) & verboten]; pruef(not rest, f'{fremd} in {eigen}: {rest[:8]}'); schlecht = [t for t in r['gezeigt'] if BOESE.search(t)]; pruef(not schlecht, f'{eigen}: {schlecht[:5]}')
    r = s.evaluate(TEXTE, 'xx'); rest = {t for t in r['gezeigt'] if woerter([t]) - {'ct', 'kw', 'anna', 'ben'}}; pruef(not rest, f'fest im Code statt in texte.js: {sorted(rest)[:8]}')
    f = s.evaluate('''async()=>{const u=performance.getEntriesByType('resource').map(e=>e.name).find(n=>n.includes('/texte.js')),X=await import(u);X.SPRACHEN.yy={an:'YY',seiten:{start:'YY'}};const t=X.setzeSprache('yy'),r=[t.an,t.seiten.start,t.seiten.energie,t.aus,X.setzeSprache('zz').an,X.setzeSprache('de-AT').an];return r}'''); pruef(f == ['YY', 'YY', 'Energy', 'off', 'on', 'an'], f'Fehlendes kommt aus dem Englischen: {f}')
    s.evaluate("neu({sprache:'en'})"); s.wait_for_function('karte.shadowRoot.querySelector(".uhr")'); pruef('Rooms' in s.locator('.start').inner_text(), 'Kartenkonfiguration schlägt haus.json')
    s.evaluate('h=>neu({sprache:undefined,haus:h})', {**HAUS, 'sprache': 'en'}); s.wait_for_function('karte.shadowRoot.querySelector(".uhr")'); pruef('Rooms' in s.locator('.start').inner_text(), 'Sprache aus haus.json')

def mit_haus(s, h): s.evaluate('h=>neu({haus:h})', h); s.wait_for_function('karte.shadowRoot.querySelector(".uhr")')
def erdgeschoss():
    h = json.loads(json.dumps(HAUS)); eg = {r['id'] for r in h['raeume'] if r['stock'] == 'EG'}; fe = {f['id'] for f in h['fenster'] if f['stock'] == 'EG'}
    return {**h, 'stockwerke': h['stockwerke'][:1], 'raeume': [r for r in h['raeume'] if r['id'] in eg], 'lampen': [l for l in h['lampen'] if l['raum'] in eg], 'dinge': [d for d in h['dinge'] if d['raum'] in eg], 'rollos': [r for r in h['rollos'] if r['fenster'] in fe]}
@test
def ohne_geraet(s):
    """Was in haus.json fehlt, verschwindet überall: Hinweise, Schilder, Karten, leere Seiten"""
    G = HAUS['geraete']; ohne = lambda *k: {**HAUS, 'geraete': {a: b for a, b in G.items() if a not in k}}; h0 = json.loads(json.dumps(HAUS)); ALLE = ['raeume', 'rollos', 'energie', 'sicherheit']
    faelle = {k: (ohne(k), ALLE) for k in G}
    faelle |= {'alle Geräte': (ohne(*G), ['raeume', 'rollos']), 'geraete ganz weg': ({k: v for k, v in h0.items() if k != 'geraete'}, ['raeume', 'rollos']), 'Energie leer': (ohne('verbrauch', 'preis', 'akku', 'auto', 'wallbox'), ['raeume', 'rollos', 'sicherheit']), 'Sicherheit leer': (ohne('schloss', 'kamera', 'rauch', 'personen', 'konsole'), ['raeume', 'rollos', 'energie']), 'nur Personen': (ohne('schloss', 'kamera', 'rauch', 'konsole'), ALLE), 'nur Wallbox': (ohne('verbrauch', 'preis', 'akku', 'auto'), ALLE),
               'ein Stockwerk': (erdgeschoss(), ALLE), 'keine Rollos': ({k: v for k, v in h0.items() if k != 'rollos'}, ['raeume', 'energie', 'sicherheit']), 'keine Geräte auf der Karte': ({k: v for k, v in h0.items() if k != 'dinge'}, ALLE), 'Sauger ohne Stockwerk': ({**h0, 'stockwerke': [{k: v for k, v in x.items() if k != 'sauger'} for x in h0['stockwerke']]}, ALLE), 'keine Lampen': ({**h0, 'lampen': [], 'fensterlicht': []}, ALLE)}
    SPUR = {'schloss': 'Haustür', 'kamera': 'Kamera|Einfahrt', 'rauch': 'Rauchmelder', 'personen': 'Anna|Keiner da', 'konsole': 'Spielkonsole', 'wetter': 'Regen|Morgen', 'preis': r'Strom kostet|Strompreis|ünstig', 'akku': r'geladen|64', 'auto': 'Auto ist', 'wallbox': 'Wallbox', 'verbrauch': 'Wir brauchen', 'sauger': 'Sauger|Hier saugen|Station'}
    lies = lambda: s.evaluate('()=>[...karte.shadowRoot.querySelectorAll(".start,.seite:not([hidden])")].map(e=>e.innerText+" | "+[...e.querySelectorAll("[aria-label]")].map(x=>x.getAttribute("aria-label")).join(" | ")).join(" | ")')
    setze(s, {'light.gaeste_wc': {'state': 'on'}})
    for n, (h, soll) in faelle.items():
        if n in SPUR: h = {**h, 'dinge': [d for d in h['dinge'] if d['entitaet'] != G[n]]}
        mit_haus(s, h); s.wait_for_timeout(60); da = s.evaluate("[...karte.shadowRoot.querySelectorAll('.start .leiste button')].map(b=>b.dataset.arg)"); pruef(da == soll, f'ohne {n}: Seiten {da}')
        for q in ['start', *ALLE]:
            if q == 'raeume' and n in ('kamera', 'personen', 'wetter', 'sonne', 'preis', 'akku', 'auto', 'wallbox', 'verbrauch', 'Energie leer', 'Sicherheit leer', 'nur Personen', 'nur Wallbox'): continue   # ändert dort nichts, 3D kostet Zeit
            s.evaluate('q=>karte._seite(q)', q); s.wait_for_timeout(50); ist = s.evaluate('karte._z.seite'); pruef(ist == (q if q in soll else 'start'), f'ohne {n}: {q} führt nach {ist}'); t = lies()
            if q == 'raeume': warte3d(s); s.wait_for_timeout(60); s.evaluate('()=>{karte._tu_fahrt("fernseher")}'); s.wait_for_timeout(60); t += lies(); s.evaluate('()=>{karte._tu_stock(karte._haus.stockwerke[0].id);karte._z.wahl=["wohnen"];karte._zeichne()}'); t += lies(); s.evaluate('()=>{karte._z.wahl=[];karte._zeichne()}'); s.wait_for_timeout(900); warte3d(s)
            pruef(not BOESE.search(t) and 'Nicht erreichbar' not in t and not re.search(r'(^|[|\n:])\s*–\s*($|[|\n])', t), f'ohne {n}/{q}: tote Texte'); pruef(n not in SPUR or not re.search(SPUR[n], t), f'ohne {n}/{q}: noch zu sehen {re.findall(SPUR.get(n, "$^"), t)[:2]}'); f = s.evaluate(LAYOUT); pruef(not f, f'ohne {n}/{q}: {f[:3]}')
    pruef(rufe(s) == [], 'kein Dienst')
    mit_haus(s, erdgeschoss()); s.evaluate('karte._seite("rollos")'); hoch = s.locator('.fenster').first.bounding_box()['height']; pruef(hoch > 240, f'ein Stockwerk: größere Fenster ({hoch})'); pruef(s.evaluate('(()=>{const e=karte.shadowRoot.querySelector(".rollos");return e.scrollHeight<=e.clientHeight+1})()'), 'ohne Scrollen')
    s.wait_for_timeout(700); b = s.locator('[data-k="w_cover.kueche"]').bounding_box(); s.mouse.move(b['x']+50, b['y']+20); s.mouse.down(); s.mouse.move(b['x']+50, b['y']+20+(b['height']-16)/2, steps=6); s.mouse.up(); s.wait_for_timeout(40); r = rufe(s); pruef(len(r) == 1 and r[0][1] == 'set_cover_position' and 46 <= r[0][2]['position'] <= 54, f'Ziehen am großen Fenster {r}')
    viele = json.loads(json.dumps(erdgeschoss())); viele['rollos'] = [{**r, 'entitaet': r['entitaet'], 'name': f'{r["name"]} {i}'} for i in range(3) for r in viele['rollos']]; mit_haus(s, viele); s.evaluate('karte._seite("rollos")'); s.wait_for_timeout(50); f = s.evaluate(LAYOUT); pruef(not f, f'neun Rollos auf einem Stockwerk: {f[:3]}')

@test
def alle_zu(s):
    """„Alle zu“ fragt nur nach, wenn haus.json es verlangt, dann zwischen 0,6 und 5 s"""
    ids = [r['entitaet'] for r in HAUS['rollos']]; zu = ['cover', 'close_cover', {'entity_id': ids}]; auf = ['cover', 'open_cover', {'entity_id': ids}]
    mit_haus(s, {**HAUS, 'nachfragen': ['alle_zu']}); s.evaluate('karte._seite("rollos")'); tipp(s, 'alle_auf'); pruef(rufe(s) == [auf], 'Alle auf sofort'); tipp(s, 'alle_zu'); pruef(rufe(s) == [] and 'Wirklich' in s.locator('[data-k=alle_zu]').inner_text(), 'erster Tipp fragt')
    s.wait_for_timeout(200); s.locator('[data-k=alle_zu]').click(force=True); pruef(rufe(s) == [], 'schneller zweiter Tipp zählt nicht'); tipp(s, 'alle_zu', 700); pruef(rufe(s) == [zu], 'zweiter Tipp schließt'); tipp(s, 'alle_zu', 700); s.wait_for_timeout(5300); s.locator('[data-k=alle_zu]').click(force=True); pruef(rufe(s) == [], 'nach 5 s zählt er nicht')
    s.evaluate('()=>{karte._seite("start");karte._seite("rollos")}'); s.wait_for_timeout(50); pruef('Alle zu' in s.locator('[data-k=alle_zu]').inner_text(), 'Seitenwechsel entschärft'); s.evaluate("()=>{karte._tu_alle_rollos('close_cover');karte._tu_alle_rollos('close_cover')}"); pruef(rufe(s) == [], 'kein Weg an der Rückfrage vorbei')

@test
def kameraziele(s):
    """Kameraziel zeigt Lampen und Geräte seines Raums, Symbol frei wählbar"""
    K = {**HAUS['kameraziele'], 'herd': {'stock': 'EG', 'name': 'Herd', 'symbol': 'thermo', 'ziel': [1, 2, .9], 'dreh': 0, 'neig': 50, 'abstand': 5}, 'ecke': {'stock': 'EG', 'name': 'Ecke', 'symbol': 'gibtsnicht', 'ziel': [7, 1, .9], 'dreh': 0, 'neig': 50, 'abstand': 5}}
    mit_haus(s, {**HAUS, 'kameraziele': K}); s.evaluate('karte._seite("raeume")'); warte3d(s); bild = lambda k: s.evaluate("async k=>{const u=performance.getEntriesByType('resource').map(e=>e.name).find(n=>n.includes('/gestaltung.js')),G=await import(u),t=document.createElement('div');return Object.fromEntries(['thermo','kamera','tv'].map(n=>{t.innerHTML=G.symbol(n);return[n,karte.shadowRoot.querySelector(`[data-k=f_${k}] svg`).innerHTML===t.firstChild.innerHTML]}))}", k)
    pruef(bild('herd')['thermo'] and bild('ecke')['kamera'] and bild('fernseher')['tv'], 'Symbole'); da = lambda k: s.locator(f'.tafel [data-k="{k}"]').count() == 1
    tipp(s, 'f_herd'); warte3d(s); pruef(da('l_light.kueche_decke') and da('dz_switch.kaffeemaschine') and not da('l_light.esstisch') and not da('ko_tv'), 'Herd: Küche'); tipp(s, 'dz_switch.kaffeemaschine'); tipp(s, 'ding_zu'); s.wait_for_timeout(50); pruef(da('l_light.kueche_decke') and da('f_heim'), 'Zurück bleibt beim Kameraziel')
    tipp(s, 'f_heim'); warte3d(s); tipp(s, 'f_fernseher'); warte3d(s); pruef(da('ko_tv') and da('l_light.tv_band') and da('dz_media_player.fernseher'), 'Fernseher: Konsole und Wohnzimmer'); pruef(rufe(s) == [], 'kein Dienst')

HAKEN = '''(()=>{const z=window._z=new Set(),si=setInterval,ci=clearInterval;window.setInterval=(f,t,...a)=>{const i=si(f,t,...a);z.add(i);return i};window.clearInterval=i=>{z.delete(i);ci(i)};window._l=0;const A=EventTarget.prototype.addEventListener,E=EventTarget.prototype.removeEventListener,m=new WeakMap();EventTarget.prototype.addEventListener=function(t,f,o){let s=m.get(this);if(!s)m.set(this,s=[]);const c=typeof o==='object'?!!o?.capture:!!o;if(!s.some(x=>x.t===t&&x.f===f&&x.c===c)){const w=new Error().stack.includes('/hausmodell/');s.push({t,f,c,w});if(w)window._l++}return A.call(this,t,f,o)};EventTarget.prototype.removeEventListener=function(t,f,o){const s=m.get(this)||[],c=typeof o==='object'?!!o?.capture:!!o,i=s.findIndex(x=>x.t===t&&x.f===f&&x.c===c);if(i>=0){if(s[i].w)window._l--;s.splice(i,1)}return E.call(this,t,f,o)};
window._raf=new Set();const r=requestAnimationFrame,cr=cancelAnimationFrame;window.requestAnimationFrame=f=>{const i=r(t=>{window._raf.delete(i);f(t)});window._raf.add(i);return i};window.cancelAnimationFrame=i=>{window._raf.delete(i);cr(i)};window._ro=0;const R=ResizeObserver;window.ResizeObserver=class extends R{observe(e){window._ro++;this._o=(this._o||0)+1;super.observe(e)}disconnect(){window._ro-=this._o||0;this._o=0;super.disconnect()}}})()'''
if __name__ == '__main__':
    with sync_playwright() as p:
        for t in tests:
            if FILTER and FILTER not in t.__name__: continue
            vor = zahl[1]; b = p.chromium.launch(args=ARGS); s = b.new_context(viewport={'width': 1280, 'height': 800}, device_scale_factor=1, timezone_id='Europe/Berlin').new_page(); f = []
            s.on('pageerror', lambda e: f.append('Ausnahme '+str(e))); s.on('console', lambda m: f.append(m.text+' '+str(m.location)) if m.type in ('error', 'warning') and 'camera_proxy' not in str(m.location) and 'GPU stall' not in m.text and 'CONTEXT_LOST' not in m.text else None)
            if t.__name__ == 'haengen': s.add_init_script(HAKEN)
            try: s.goto(f'http://127.0.0.1:{PORT}/ha/index.html?ein=1'); s.wait_for_function('window.bereit&&karte.shadowRoot.querySelector(".uhr")'); t(s)
            except Exception as e: zahl[1] += 1; print('   ABBRUCH', traceback.format_exc().splitlines()[-1][:300], [l.strip() for l in traceback.format_exc().splitlines() if 'test_karte' in l][-1:])
            pruef(not f, f'Fehler in der Konsole: {f[:3]}'); b.close(); print('ok  ' if zahl[1] == vor else 'ROT ', t.__name__, '–', t.__doc__, flush=True)
    print(f'{zahl[0]} Prüfungen bestanden, {zahl[1]} fehlgeschlagen'); sys.exit(1 if zahl[1] else 0)
