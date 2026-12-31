"""Innenansicht: Geometrie je Stockwerk, Schatten backen, netz.bin-Teile schreiben. Aufruf: innen.py [Abtastungen] [Texturgrösse]"""
import sys, time, struct
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from grund import *
import numpy as np
SPP = int(sys.argv[1]) if len(sys.argv) > 1 else 16
TEX = int(sys.argv[2]) if len(sys.argv) > 2 else 1024
OUT = HIER + '/../roh/'
Z = M['schnitt']
# Material: Farbe (sRGB 0-255) und Muster: 0 glatt, 1 Dielen, 2 Fliesen, 3 Stoff, 4 Holz fein, 5 Bildschirm, 6 Glas
FARBEN = {
 'wand': ((226,224,218), 0), 'wandkopf': ((58,64,68), 0), 'dielen': ((176,138,100), 1), 'fliesen': ((150,152,150), 2), 'fliesen_hell': ((196,198,194), 2),
 'front': ((92,108,104), 0), 'platte': ((206,190,164), 4), 'metall': ((150,154,156), 0), 'schwarz': ((26,28,30), 0), 'schirm': ((14,16,18), 5),
 'holz': ((158,116,76), 4), 'holz_hell': ((198,164,122), 4), 'stoff': ((104,118,126), 3), 'kissen': ((132,146,152), 3), 'weiss': ((236,236,232), 0),
 'laken': ((228,224,214), 3), 'decke': ((120,134,150), 3), 'teppich': ((168,160,148), 3), 'tuer': ((232,230,224), 0), 'haustuer': ((24,62,42), 0), 'rahmen': ((58,64,68), 0),
 'glas': ((120,150,160), 6), 'keramik': ((240,241,240), 0), 'stufe': ((184,146,106), 4), 'loch': ((34,38,42), 0)}
NAMEN = list(FARBEN)

class Bau:
    def __init__(s): s.bm = {}
    def m(s, n):
        if n not in s.bm: s.bm[n] = bmesh.new()
        return s.bm[n]
    def b(s, was, x0, y0, z0, x1, y1, z1, fase=0, **k): box(s.m(was), (x0, y0, z0, x1, y1, z1), fase, **k)
    def z(s, was, *a, **k): zyl(s.m(was), *a, **k)

def stuhl(b, x, y, rtg):
    """Stuhl mit Lehne in Richtung rtg (0=Nord,1=Ost,2=Süd,3=West)"""
    d = {0: 0, 1: -90, 2: 180, 3: 90}[rtg]; k = dict(dreh=d, um=(x, y))
    b.b('holz_hell', x-.21, y-.21, .42, x+.21, y+.21, .46, .012, **k)
    b.b('holz_hell', x-.2, y+.17, .56, x+.2, y+.2, .86, .012, **k)
    for sx in (-.18, .18):
        b.b('holz_hell', x+sx-.018, y-.19, 0, x+sx+.018, y-.155, .42, **k)
        b.b('holz_hell', x+sx-.018, y+.165, 0, x+sx+.018, y+.2, .82, **k)

def tuerblatt(b, t):
    w = t['wand']; q = float(w[1:]); br = t['bis']-t['von']-.02; h = t['band']; rtg = 1 if h == t['von'] else -1; auf = t['auf']
    win = 82  # Grad offen
    # geschlossen entlang der Wand vom Band aus, dann um das Band in den Raum gedreht
    if w[0] == 'x':
        x = q + auf*IW/2; dreh = -rtg*auf*win
        b.b('tuer', x-.02, min(h, h+rtg*br), .01, x+.02, max(h, h+rtg*br), Z-.02, dreh=dreh, um=(x, h))
    else:
        y = q + auf*IW/2; dreh = rtg*auf*win
        b.b('tuer', min(h, h+rtg*br), y-.02, .01, max(h, h+rtg*br), y+.02, Z-.02, dreh=dreh, um=(h, y))

def fenster(b, f):
    zu, zo = f['unten'], min(f['oben'], Z); a, e = f['von'], f['bis']; w = f['wand']
    def bx(n, u0, u1, d0, d1, z0, z1):
        if w == 'S': b.b(n, u0, d0, z0, u1, d1, z1)
        elif w == 'N': b.b(n, u0, T-d1, z0, u1, T-d0, z1)
        elif w == 'W': b.b(n, d0, u0, z0, d1, u1, z1)
        else: b.b(n, B-d1, u0, z0, B-d0, u1, z1)
    r = .06; teile = 4 if e-a > 3 else (2 if e-a > 1.3 else 1); br = (e-a)/teile
    bx('rahmen', a, e, .1, .17, zu, zu+r)
    for i in range(teile+1):
        u = a+i*br; u0 = max(a, u-r/2) if i else a; u1 = min(e, u0+r) if i < teile else e
        bx('rahmen', u0 if i < teile else e-r, u1, .1, .17, zu+r, zo-.002)
    for i in range(teile): bx('glas', a+i*br+.05, a+(i+1)*br-.05, .125, .14, zu+r, zo-.004)
    if zu > .3: bx('weiss', a, e, .17, AW+.03, zu-.02, zu+.012)

def eg():
    b = Bau()
    # Floors: planks in bedroom, office and living, tiles in hall and bathroom
    b.b('dielen', 0, 0, -.1, 5, 4, 0); b.b('dielen', 0, 4, -.1, 5, 9, 0); b.b('dielen', 5, 5, -.1, 12, 9, 0); b.b('dielen', 7, 3, -.1, 12, 5, 0)
    b.b('fliesen', 5, 0, -.1, 7, 5, 0); b.b('fliesen_hell', 7, 0, -.1, 12, 3, 0)
    # Bedroom: double bed, headboard on the west wall, two night stands, wardrobe on the north wall
    x0, y0, x1, y1 = .37, 1.2, 2.47, 3.0
    b.b('holz', x0, y0, .08, x1, y1, .3, .015); b.b('laken', x0+.03, y0+.03, .28, x1-.03, y1-.03, .5, .05, seg=3); b.b('holz', x0, y0, .08, x0+.05, y1, .95, .012)
    b.b('decke', x0+.62, y0+.01, .44, x1-.01, y1-.01, .56, .05, seg=3)
    for i in range(2): b.b('laken', x0+.09, y0+i*.9+.07, .49, x0+.5, y0+(i+1)*.9-.07, .62, .055, seg=3)
    for yy in (.72, 3.05): b.b('holz', .37, yy, .1, .79, yy+.42, .45, .01)
    b.b('front', 1.2, 3.34, 0, 3.4, 3.93, Z-.01, .008)
    for x in (1.93, 2.67): b.b('schwarz', x-.003, 3.336, .05, x+.003, 3.345, Z-.03)
    # Hall: narrow sideboard
    b.b('holz_hell', 5.07, .7, .1, 5.37, 1.9, .8, .01)
    # Bathroom: shower in the south-east corner, sink on the north wall, toilet on the east wall
    b.b('keramik', 10.7, .37, 0, 11.63, 1.35, .05, .01); b.b('glas', 10.68, .37, .05, 10.7, 1.35, Z-.01); b.b('metall', 10.67, .37, .02, 10.71, 1.35, .05)
    b.z('metall', 11.58, .85, .9, 1.42, .013); b.b('metall', 11.5, .72, .98, 11.63, .98, 1.02, .008)
    b.b('front', 8.9, 2.44, .3, 9.9, 2.93, .74, .008); b.b('keramik', 8.88, 2.42, .74, 9.92, 2.94, .84, .015); b.b('metall', 9.12, 2.5, .838, 9.68, 2.8, .845)
    b.z('metall', 9.4, 2.86, .84, 1.0, .013); b.b('metall', 9.388, 2.7, .985, 9.412, 2.87, 1.0)
    b.b('keramik', 11.42, 1.95, 0, 11.63, 2.35, .82, .03); b.b('keramik', 11.0, 1.98, .12, 11.45, 2.32, .42, .08, seg=4); b.b('weiss', 10.98, 1.97, .42, 11.44, 2.33, .45, .012)
    # Office: desk under the east window, chair to its west
    b.b('holz_hell', 10.93, 3.1, .71, 11.62, 4.5, .74, .008)
    for x in (10.96, 11.54):
        for y in (3.13, 4.42): b.b('weiss', x, y, 0, x+.05, y+.05, .71)
    b.b('schwarz', 11.4, 3.5, .74, 11.5, 3.75, .75); b.b('schwarz', 11.44, 3.32, .85, 11.47, 3.95, 1.2, .006); b.b('schwarz', 11.45, 3.6, .74, 11.47, 3.66, .9)
    stuhl(b, 10.75, 3.8, 3); b.b('holz_hell', 7.9, 4.62, 0, 9.9, 4.93, Z-.05, .008)
    # Kitchen along the east wall, 3.5 m from the inner wall northwards
    b.b('schwarz', 11.1, 5.08, 0, 11.62, 8.62, .1); y = 5.68
    b.b('front', 11.02, 5.08, 0, 11.63, 5.67, Z-.01, .008); b.b('metall', 10.99, 5.58, .7, 11.015, 5.6, 1.3)
    for _ in range(5):
        b.b('front', 11.06, y+.004, .1, 11.63, y+.584, .86, .006); b.b('metall', 11.04, y+.12, .76, 11.055, y+.47, .775); y += .588
    b.b('platte', 11.02, 5.68, .86, 11.63, 8.63, .9, .006)
    b.b('metall', 11.14, 7.6, .885, 11.52, 8.1, .905, .004); b.b('schwarz', 11.18, 7.64, .9, 11.48, 8.06, .907); b.z('metall', 11.56, 7.85, .9, 1.16, .013); b.b('metall', 11.38, 7.838, 1.14, 11.56, 7.862, 1.16)
    b.b('schwarz', 11.1, 6.3, .899, 11.54, 6.9, .906, .002)
    # Island 2 m
    b.b('front', 9.3, 6.05, .08, 10.0, 7.95, .86, .008); b.b('schwarz', 9.36, 6.1, 0, 9.94, 7.9, .08); b.b('platte', 9.1, 6.0, .86, 10.05, 8.0, .9, .008)
    # Dining table for four
    b.b('holz', 5.8, 7.05, .71, 7.2, 7.95, .75, .01)
    for x in (5.88, 7.06):
        for yy in (7.12, 7.82): b.b('holz', x, yy, 0, x+.06, yy+.06, .71)
    for x in (6.15, 6.85): stuhl(b, x, 8.12, 0); stuhl(b, x, 6.88, 2)
    # Sofa at x 3, facing west (back to the east)
    b.b('teppich', .95, 5.6, 0, 3.0, 7.6, .012)
    b.b('stoff', 2.55, 5.45, .12, 3.45, 7.75, .4, .04); b.b('stoff', 3.25, 5.45, .3, 3.48, 7.75, .8, .06, seg=3)
    for yy in (5.45, 7.55): b.b('stoff', 2.55, yy, .12, 3.45, yy+.2, .6, .05, seg=3)
    for yy in (5.66, 6.61): b.b('kissen', 2.53, yy, .38, 3.27, yy+.93, .52, .05, seg=3); b.b('kissen', 3.1, yy+.02, .5, 3.3, yy+.91, .84, .07, seg=3)
    for x in (2.62, 3.36):
        for yy in (5.52, 7.62): b.b('holz', x, yy, 0, x+.05, yy+.05, .13)
    # TV on the west wall above a low board
    b.b('holz', .37, 5.7, .1, .79, 7.5, .45, .01); b.b('schwarz', .4, 5.8, 0, .74, 7.4, .1)
    b.b('schwarz', .37, 5.88, .6, .42, 7.32, 1.42, .008); b.b('schirm', .419, 5.9, .62, .423, 7.3, 1.4)
    return b

STOCK = {'EG': eg}   # je Stockwerk aus haus.json eine Funktion mit Böden, Möbeln und Treppe

def baue(stock):
    leer(); b = STOCK[stock]()
    for w in waende(stock, Z): b.b('wand', *w[:5], w[5]-.012); b.b('wandkopf', w[0], w[1], w[5]-.012, w[3], w[4], w[5]) if w[5] > Z-.01 else None
    for t in H['tueren']:
        if t['stock'] != stock: continue
        if t['art'] == 'tuer': tuerblatt(b, t)
        if t['art'] == 'haustuer': b.b('haustuer', t['von'], .12, 0, t['bis'], .19, Z-.004); b.b('metall', t['bis']-.14, .19, .9, t['bis']-.1, .25, 1.15, .008)
    for f in H['fenster']:
        if f['stock'] == stock: fenster(b, f)
    objs = []
    for n, bm in b.bm.items():
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.99 and f.calc_center_median().z < .005], context='FACES')
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        o = objekt(n, bm); o.data.materials.append(bpy.data.materials.new(n)); objs.append(o)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = stock
    for p in o.data.polygons: p.use_smooth = True
    bpy.ops.object.shade_auto_smooth(angle=math.radians(42)) if False else o.data.set_sharp_from_angle(angle=math.radians(42))
    return o

def szene(spp):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 3
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 1.3; l.angle = math.radians(35); o = bpy.data.objects.new('s', l); bpy.context.collection.objects.link(o); o.rotation_euler = (math.radians(32), math.radians(-22), 0)
    return s

if __name__ == '__main__':
    for stock in [s['id'] for s in H['stockwerke']]:
        t0 = time.time(); o = baue(stock); s = szene(SPP); me = o.data
        for m in me.materials:
            c = [((x/255)**2.2)*.8 for x in FARBEN[m.name][0]]; m.use_nodes = True; n = m.node_tree.nodes['Principled BSDF']; n.inputs['Base Color'].default_value = (*c, 1); n.inputs['Roughness'].default_value = 1; n.inputs['Specular IOR Level'].default_value = 0
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0016, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        img = bpy.data.images.new('l', TEX, TEX, float_buffer=True)
        for m in me.materials:
            nt = m.node_tree; k = nt.nodes.new('ShaderNodeTexImage'); k.image = img; nt.nodes.active = k
        s.render.bake.margin = 6; s.render.bake.margin_type = 'EXTEND'
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6)
        px = np.empty(TEX*TEX*4, np.float32); img.pixels.foreach_get(px); np.save(OUT+f'licht_{stock}.npy', px.reshape(TEX, TEX, 4)[::-1, :, :3].mean(2))
        me.calc_loop_triangles(); nl = len(me.loops)
        co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
        nn = np.empty(nl*3, np.float32); me.corner_normals.foreach_get('vector', nn); nn = nn.reshape(-1, 3)
        uv = np.empty(nl*2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        tr = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('loops', tr)
        mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); ml = np.repeat(mi, 3)
        mn = [NAMEN.index(m.name) for m in me.materials]
        np.savez(OUT+f'netz_{stock}.npz', pos=co[vi], nor=nn, uv=uv, tri=tr, mat=np.array(mn)[ml])
        print(stock, 'Dreiecke', len(tr)//3, 'Sek', round(time.time()-t0), flush=True)
