"""Eigenes Automodell (.glb) für auto3d.js packen. Aufruf: python3 auto_packen.py auto.glb zuordnung.json ziel/   (nur Namen zeigen: python3 auto_packen.py auto.glb)
Schreibt auto_netz, auto_farbe, auto_orm. Das Modell braucht Meter, y nach oben und die Front nach -z; "drehen" in der Zuordnung dreht es um die Hochachse. Draco- und Meshopt-Dateien vorher in Blender ohne Kompression neu speichern."""
import io, json, math, os, struct, sys, zlib
import numpy as np
from PIL import Image
b = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; G = json.loads(b[20:20 + n]); B = b[28 + n:]; N = G['nodes']; ANIM = (G.get('animations') or [None])[0]
if len(sys.argv) < 4:
    def zeig(i, t=0): print('  ' * t + N[i].get('name', str(i)) + (' *' if 'mesh' in N[i] else '')); [zeig(c, t + 1) for c in N[i].get('children', [])]
    [zeig(i) for i in G['scenes'][G.get('scene', 0)]['nodes']]; print('Materialien:', [m.get('name') for m in G.get('materials', [])]); print('Bewegung:', ANIM and sorted({N[c['target']['node']].get('name') for c in ANIM['channels']})); sys.exit()
Z = json.load(open(sys.argv[2], encoding='utf-8')); ZIEL = sys.argv[3]; os.makedirs(ZIEL, exist_ok=True); TEILE = Z['teile']; K = 512
fehlt = [x for x in TEILE if x not in {o.get('name') for o in N}]
if fehlt: sys.exit(f'Diese Knoten gibt es im Modell nicht: {fehlt}')
def acc(i):
    c = G['accessors'][i]; v = G['bufferViews'][c['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[c['type']]; d = np.dtype({5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1', 5120: 'i1', 5122: '<i2'}[c['componentType']]); s = v.get('byteStride') or k * d.itemsize
    a = np.ndarray((c['count'], k), d, B, v.get('byteOffset', 0) + c.get('byteOffset', 0), (s, d.itemsize)).copy(); return a / np.iinfo(d).max if c.get('normalized') else a
def quat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def trs(o, t=None, r=None):
    if 'matrix' in o and t is None and r is None: return np.array(o['matrix'], float).reshape(4, 4).T
    M = np.eye(4); M[:3, :3] = quat(r if r is not None else o.get('rotation', [0, 0, 0, 1])) @ np.diag(o.get('scale', [1, 1, 1])); M[:3, 3] = t if t is not None else o.get('translation', [0, 0, 0]); return M
def lage(M):
    R = M[:3, :3]; w = math.sqrt(max(0, 1 + np.trace(R))) / 2
    if w > 1e-3: q = [(R[2, 1] - R[1, 2]) / 4 / w, (R[0, 2] - R[2, 0]) / 4 / w, (R[1, 0] - R[0, 1]) / 4 / w, w]
    else: S = (R + np.eye(3)) / 2; k = int(np.argmax(np.diag(S))); q = [*(S[k] / math.sqrt(S[k, k])), 0]
    return [round(float(x), 5) for x in [*M[:3, 3], *q]]
def starr(M): U, _, V = np.linalg.svd(M[:3, :3]); R = np.eye(4); R[:3, :3] = U @ V; R[:3, 3] = M[:3, 3]; return R   # ohne Skalierung
# offen: aus dem Ablauf im Modell ("zeit_offen") oder als Drehung um den eigenen Nullpunkt ("oeffnen": Achse und Grad)
offen = {}
if ANIM and 'zeit_offen' in Z:
    for ch in ANIM['channels']:
        s = ANIM['samplers'][ch['sampler']]; t, v = acc(s['input'])[:, 0], acc(s['output']); offen.setdefault(ch['target']['node'], {})[ch['target']['path']] = (v[int(np.argmin(abs(t)))], v[int(np.argmin(abs(t - Z['zeit_offen'])))])
teile = [{'name': 'fest', 'vater': -1, 'zu': [0, 0, 0, 0, 0, 0, 1], 'auf': [0, 0, 0, 0, 0, 0, 1]}]; netze = []
# Werkstoffe
farben, orme, MAT = [], [], []; quelle = lambda t: G['textures'][t['index']].get('source', next(iter(G['textures'][t['index']].get('extensions', {}).values()), {}).get('source')); speicher = {}
def pixel(t):
    i = quelle(t)
    if i not in speicher: v = G['bufferViews'][G['images'][i]['bufferView']]; o = v.get('byteOffset', 0); speicher[i] = Image.open(io.BytesIO(B[o:o + v['byteLength']])).convert('RGB').resize((K, K), Image.LANCZOS)
    return i, speicher[i]
def ebene(liste, schluessel, bild):
    for j, (s, _) in enumerate(liste):
        if s == schluessel: return j
    liste.append((schluessel, bild())); return len(liste) - 1
faengt = lambda name, liste: next((x for x in liste if name.startswith(x)), None)
for m in G.get('materials', []):
    q = m.get('pbrMetallicRoughness', {}); c = [float(x) for x in q.get('baseColorFactor', [1, 1, 1, 1])]; name = m.get('name', ''); art = 0; bt = q.get('baseColorTexture'); lack = faengt(name, Z.get('lack', {}))
    if lack: art = 1; c[:3] = Z['lack'][lack] or c[:3]
    if m.get('alphaMode') == 'BLEND': art = 3 if faengt(name, Z.get('lampenglas', [])) else 2
    if faengt(name, Z.get('lampen', [])): art = 4; bt = m.get('emissiveTexture')
    L = ebene(farben, quelle(bt), lambda: pixel(bt)[1]) if bt else -1; mr, ao = q.get('metallicRoughnessTexture'), m.get('occlusionTexture'); O = -1
    if mr or ao:
        def misch(): w = Image.new('RGB', (K, K), (255,) * 3); r_, g_ = (pixel(ao)[1] if ao else w), (pixel(mr)[1] if mr else w); return Image.merge('RGB', (r_.getchannel(0), g_.getchannel(1), g_.getchannel(2)))
        O = ebene(orme, (mr and quelle(mr), ao and quelle(ao)), misch)
    sk = (bt or {}).get('extensions', {}).get('KHR_texture_transform', {}).get('scale', [1])[0]
    MAT.append([*[round(x, 4) for x in c[:3]], round(c[3], 3), q.get('metallicFactor', 1), q.get('roughnessFactor', 1), art, L, sk, O if mr else -1, O if ao else -1, (ao or {}).get('texCoord', 0)])
if not MAT: MAT.append([.6, .6, .6, 1, 0, .5, 0, -1, 1, -1, -1, 0])
# Leuchtgruppen, siehe README
raeder = []
def gruppe(name, P):
    k = faengt(name, Z.get('leuchten', {})); g = Z['leuchten'][k] if k else 30; m = P.mean(0)
    if g == 'rad': raeder.append((m[2], P)); g = 13 + (m[0] > 0) + 2 * (m[2] > 0)
    if g == 'rueckbank': return np.where(P[:, 0] < -.22, 9, np.where(P[:, 0] > .22, 11, 10))
    if isinstance(g, list): return np.where(P[:, 2] < 0, g[0], g[1])   # [vorn, hinten]
    return np.full(len(P), g)
dreh = math.radians(Z.get('drehen', 0)); W = np.eye(4); W[0, 0] = W[2, 2] = math.cos(dreh); W[0, 2] = math.sin(dreh); W[2, 0] = -math.sin(dreh); W[:3, :3] *= Z.get('skala', 1); W[:3, 3] = Z.get('schieben', [0, 0, 0])
def geh(i, M, teil, W0):
    """M: Lage relativ zum beweglichen Teil, W0: Lage in der Welt"""
    o = N[i]; name = o.get('name', ''); T = trs(o)
    if faengt(name, Z.get('weglassen', [])): return
    if name in TEILE:
        a = offen.get(i, {}); X = [M @ trs(o, *(a[p][k] if p in a else o.get(p, d) for p, d in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1])))) if a else M @ T for k in (0, 1)]
        if TEILE[name] in Z.get('oeffnen', {}): (ax, ay, az), g = Z['oeffnen'][TEILE[name]]; h = math.radians(g) / 2; l = math.sqrt(ax * ax + ay * ay + az * az); D = np.eye(4); D[:3, :3] = quat([ax / l * math.sin(h), ay / l * math.sin(h), az / l * math.sin(h), math.cos(h)]); Q0 = starr(X[0]); X[1] = Q0 @ D @ np.linalg.inv(Q0) @ X[0]
        S = [starr(x) for x in X]; teile.append({'name': TEILE[name], 'vater': teil, 'zu': lage(S[0]), 'auf': lage(S[1])}); teil = len(teile) - 1; M = np.linalg.inv(S[0]) @ X[0]
    else: M = M @ T
    W1 = W0 @ T
    for p in G['meshes'][o['mesh']]['primitives'] if 'mesh' in o else []:
        if p.get('mode', 4) != 4: continue
        A = p['attributes']; P = acc(A['POSITION']).astype(float); I = acc(p['indices'])[:, 0].astype(np.int64) if 'indices' in p else np.arange(len(P)); Q = acc(A['NORMAL']).astype(float) if 'NORMAL' in A else np.tile([0., 1, 0], (len(P), 1)); u = [acc(A[f'TEXCOORD_{k}']) if f'TEXCOORD_{k}' in A else None for k in (0, 1)]; u[0] = np.zeros((len(P), 2)) if u[0] is None else u[0]; u[1] = u[0] if u[1] is None else u[1]
        Q = Q @ np.linalg.inv(M[:3, :3]); netze.append((teil, p.get('material', 0), P @ M[:3, :3].T + M[:3, 3], Q / np.maximum(np.linalg.norm(Q, axis=1, keepdims=True), 1e-9), *u, gruppe(name, P @ W1[:3, :3].T + W1[:3, 3]), I))
    for c in o.get('children', []): geh(c, M, teil, W1)
for i in G['scenes'][G.get('scene', 0)]['nodes']: geh(i, W, 0, W)
if raeder: v, h = [np.concatenate([P for z, P in raeder if (z < 0) == w] or [raeder[0][1]]) for w in (True, False)]; rad = [float((v[:, 1].min() + v[:, 1].max()) / 2), float((v[:, 2].min() + v[:, 2].max()) / 2), float((h[:, 2].min() + h[:, 2].max()) / 2), float((v[:, 1].max() - v[:, 1].min()) / 2)]
else: rad = [.33, -1.4, 1.4, .33]
# ein Puffer, Durchsichtiges zuletzt, spaltenweise und mit Indexabständen: packt deutlich besser
DURCH = lambda m: MAT[m][6] in (2, 3); alle = np.concatenate([x[2] for x in netze]); u0, u1 = alle.min(0), alle.max(0) + 1e-6; vb, ib, zug = [], [], []; off = ioff = 0; netze.sort(key=lambda x: (DURCH(x[1]), x[0]))
for teil, m, P, Q, a, c, g, I in netze:
    v = np.zeros(len(P), [('p', '<u2', 3), ('m', 'u1'), ('g', 'u1'), ('n', '<i2', 2), ('a', '<f2', 2), ('b', '<f2', 2)]); v['p'] = np.round((P - u0) / (u1 - u0) * 65535); v['m'] = m; v['g'] = g; v['a'] = a; v['b'] = c
    q = Q / np.maximum(np.abs(Q).sum(1, keepdims=True), 1e-9); f = q[:, [0, 2]]; f = np.where(q[:, 1:2] < 0, (1 - np.abs(f[:, ::-1])) * np.where(f >= 0, 1, -1), f); v['n'] = np.round(f * 32767); vb.append(v); ib.append(I + off); d = DURCH(m)
    if zug and zug[-1][0] == teil and zug[-1][3] == d: zug[-1][2] += len(I)
    else: zug.append([teil, ioff, len(I), d])
    off += len(P); ioff += len(I)
vb, ib = np.concatenate(vb), np.concatenate(ib); di = np.diff(ib, prepend=0); zz = ((di << 1) ^ (di >> 63)).astype('<u4')
kopf = json.dumps({'teile': teile, 'zug': [[a, x, c, int(d)] for a, x, c, d in zug], 'mat': MAT, 'u0': u0.tolist(), 'u1': u1.tolist(), 'ecken': len(vb), 'idx': len(ib), 'rad': rad}, separators=(',', ':')).encode()
open(f'{ZIEL}/auto_netz', 'wb').write(zlib.compress(struct.pack('>I', len(kopf)) + kopf + np.frombuffer(vb.tobytes(), 'u1').reshape(-1, 20).T.tobytes() + np.frombuffer(zz.tobytes(), 'u1').reshape(-1, 4).T.tobytes(), 9))
for name, liste, q in (('auto_farbe', farben, 80), ('auto_orm', orme, 84)):
    s = Image.new('RGB', (K, K * max(1, len(liste))), (255,) * 3); [s.paste(x[1], (0, K * j)) for j, x in enumerate(liste)]; s.save(f'{ZIEL}/{name}', 'WEBP', quality=q, method=6)
print(len(ib) // 3, 'Dreiecke', {f: f'{os.path.getsize(f"{ZIEL}/{f}") // 1024} KB' for f in ('auto_netz', 'auto_farbe', 'auto_orm')}, 'Teile:', [t['name'] for t in teile[1:]], 'Rad:', [round(x, 2) for x in rad])
