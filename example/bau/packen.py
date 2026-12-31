"""Bündelt Bilder und Netze, stempelt Versionsnummern, schreibt nach ha/config/www/hausmodell und dashboard.json.
Aufruf: packen.py [bilder netze]  – ohne Angabe wird nur Code und haus.json neu ausgeliefert."""
import sys, os, json, glob, hashlib, io, subprocess, secrets
import numpy as np
from PIL import Image, ImageFilter
W = os.path.dirname(os.path.abspath(__file__)) + '/..'; ROH, Q, ZIEL = W+'/roh/', W+'/quelle/', W+'/ha/config/www/hausmodell/'
os.makedirs(ZIEL, exist_ok=True); was = sys.argv[1:]; kurz = lambda b: hashlib.sha256(b).hexdigest()[:10]
mp = Q+'manifest.json'; man = json.load(open(mp, encoding='utf-8')) if os.path.exists(mp) else {'dateien': {}, 'teile': {}}

roh_haus = open(Q+'haus.json', encoding='utf-8').read(); H = json.loads(roh_haus)

def buendel(datei, teile):
    b = bytearray(); alt = [k for k, v in man['teile'].items() if v['datei'] == datei]
    for k in alt: del man['teile'][k]
    for name, (daten, info) in teile.items():
        while len(b) % 4: b.append(0)
        man['teile'][name] = {'datei': datei, 'ab': len(b), 'laenge': len(daten), **info}; b += daten
    n = datei+'.bin'; open(ZIEL+n, 'wb').write(b); man['dateien'][datei] = {'name': n, 'v': kurz(bytes(b)), 'laenge': len(b)}

def daempfe(im):
    """Schneenacht: mondhellen Schnee abdunkeln, Fensterlicht und Lichterkette lassen. Punktweise, daher ohne Nähte."""
    a = np.asarray(im, float); h = a.max(2, keepdims=True)/255; return Image.fromarray((a*(.52+.48*np.clip((h-.45)/.4, 0, 1))).astype('uint8'))

def webp(im, q=86, **k): o = io.BytesIO(); im.save(o, 'WEBP', quality=q, method=6, **k); return o.getvalue()

if 'bilder' in was:
    t = {}; R = json.load(open(ROH+'raender.json', encoding='utf-8')); K = H['aussenkamera']; BB, BH = K['breite'], K['hoehe']; aus = []; jz = ('fruehling', 'sommer', 'herbst', 'winter', 'schnee')
    for li in ('tag', 'trueb', 'nacht'):
        for z in jz:
            p = f'{ROH}{z}_{li}.png'
            if not os.path.exists(p): continue
            G = Image.open(p).convert('RGB')
            if G.size != (BB, BH): aus.append(os.path.basename(p)); continue
            t[f'{z}_{li}'] = (webp(daempfe(G) if (z, li) == ('schnee', 'nacht') else G), {'typ': 'image/webp'})
            for e in sorted(glob.glob(f'{ROH}{z}_{li}__*.png')):
                n = e.split('__')[1][:-4]; r = R[n[2:] if n.startswith('f_') else n]; E = Image.open(e).convert('RGB'); x, y = round(r[0]*BB), round(r[1]*BH)
                if abs(E.width-(r[2]-r[0])*BB) > 2: aus.append(os.path.basename(e)); continue
                a, b = np.asarray(E, float), np.asarray(G.crop((x, y, x+E.width, y+E.height)), float); d = np.abs(a-b).max(2); grenze = (5, 14) if li == 'nacht' else (9, 24)
                m = Image.fromarray((np.clip((d-grenze[0])/(grenze[1]-grenze[0]), 0, 1)*255).astype('uint8')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.6))
                m = np.array(m); w = 6
                for i in range(w): f = i/w; m[i] = m[i]*f; m[-1-i] = m[-1-i]*f; m[:, i] = m[:, i]*f; m[:, -1-i] = m[:, -1-i]*f   # Ränder auslaufen lassen
                E = daempfe(E) if (z, li) == ('schnee', 'nacht') else E.copy(); E.putalpha(Image.fromarray(m)); t[f'{z}_{li}__{n}'] = (webp(E, 88), {'typ': 'image/webp', 'rand': [x/BB, y/BH, (x+E.width)/BB, (y+E.height)/BH]})
    if aus: print(f'Ausgelassen, passen nicht zu {BB}x{BH}:', aus)
    if not t: sys.exit('Keine fertigen Außenbilder in roh/, nichts geändert')
    buendel('bilder', t); man['see'] = json.load(open(ROH+'see.json', encoding='utf-8')) if os.path.exists(ROH+'see.json') else []

if 'netze' in was:
    src = open(W+'/bau/innen.py', encoding='utf-8').read(); i = src.index('FARBEN = {'); ns = {}; exec(src[i:src.index('NAMEN = ')], ns); FA = ns['FARBEN']; namen = list(FA); t = {}
    for s in [x['id'] for x in H['stockwerke']]:
        d = np.load(ROH+f'netz_{s}.npz'); uv = d['uv'].copy(); uv[:, 1] = 1-uv[:, 1]; n = len(uv); q = np.zeros(n, dtype=[('p', '<i2', 3), ('m', 'u1'), ('x', 'u1'), ('n', 'i1', 4), ('u', '<u2', 2)])
        q['p'] = np.round(d['pos']*1000); q['m'] = d['mat']; q['n'][:, :3] = np.round(d['nor']*127); q['u'] = np.round(np.clip(uv, 0, 1)*65535)
        u, inv = np.unique(q, return_inverse=True); tri = inv.reshape(-1)[d['tri']].reshape(-1, 3); g = d['mat'][d['tri'][::3]] == namen.index('glas'); tri = np.concatenate([tri[~g], tri[g]]).astype('<u4')
        t['netz_'+s] = (u.tobytes(), {'anzahl': int(tri.size), 'glas': int((~g).sum()*3)}); t['index_'+s] = (tri.tobytes(), {})
        l = np.load(ROH+f'licht_{s}.npy'); im = Image.fromarray((np.sqrt(np.clip(l/2.5, 0, 1))*255).astype('uint8')); t['licht_'+s] = (webp(im, 90), {'typ': 'image/webp'}); print(s, 'Ecken', len(u), 'Dreiecke', len(tri), 'Licht', len(t['licht_'+s][0]))
    man['farben'] = [[*c, m] for c, m in FA.values()]; man['namen'] = namen; buendel('netze', t)

json.dump(man, open(mp, 'w', encoding='utf-8'), separators=(',', ':'))
if not os.path.exists(Q+'schrift.woff2'):
    subprocess.run(['pyftsubset', '/usr/share/fonts/truetype/google-fonts/ofl/sourcesans3/SourceSans3[wght].ttf', '--unicodes=U+0020-007E,U+00A0-00FF,U+0100-017F,U+2010-2015,U+2018-201E,U+2026,U+20AC,U+2212', '--layout-features=kern,tnum,liga,mark', '--flavor=woff2', '--output-file='+Q+'schrift.woff2'], check=True)
    from fontTools.ttLib import TTFont
    f = TTFont(Q+'schrift.woff2'); [n.__setattr__('string', str(n).replace('Source Sans 3', 'Hausmodell Sans').replace('SourceSans3', 'HausmodellSans')) for n in f['name'].names if n.nameID in (1, 3, 4, 6)]; f.save(Q+'schrift.woff2')   # Lizenz: geänderte Fassung darf nicht „Source“ heißen
texte = ['karte.js', 'texte.js', 'gestaltung.js', 'seiten.js', 'himmel.js', 'innen3d.js', 'dinge.js', 'werte.js', 'haus.json', 'manifest.json', 'schrift-lizenz.txt']; roh = {n: open(Q+n, 'rb').read() for n in texte+['schrift.woff2']}
v = kurz(b''.join(roh.values()))
for n, b in roh.items(): open(ZIEL+n, 'wb').write(b.replace(b'__V__', v.encode()) if n.endswith('.js') else b)
dp = W+'/ha/config/dashboard.json'; alt = json.load(open(dp, encoding='utf-8')) if os.path.exists(dp) else None
karte = alt['config']['views'][0]['cards'][0] if alt else {'type': 'custom:hausmodell-karte'}; de = H.get('sprache', 'de') == 'de'
if not H.get('geraete', {}).get('konsole'): karte.pop('pin', None)   # nur die Spielkonsole braucht eine PIN
elif 'pin' not in karte: karte['pin'] = ''.join(secrets.choice('0123456789') for _ in range(4))
json.dump({'resources': [{'url': f'/local/hausmodell/karte.js?v={v}', 'type': 'module'}], 'config': {'title': 'Hausmodell' if de else 'House model', 'views': [{'type': 'panel', 'path': 'start', 'title': 'Start' if de else 'Home', 'cards': [karte]}]}}, open(dp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('Version', v, {k: d['laenge'] for k, d in man['dateien'].items()})
