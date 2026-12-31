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
 'laken': ((228,224,214), 3), 'decke': ((120,134,150), 3), 'decke_mia': ((190,128,140), 3), 'tuer': ((232,230,224), 0), 'tuer_rot': ((150,36,32), 0), 'rahmen': ((240,240,238), 0),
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

def bett(b, x0, y0, x1, y1, kopf, decke, n):
    b.b('holz', x0, y0, .08, x1, y1, .3, .015); b.b('laken', x0+.03, y0+.03, .28, x1-.03, y1-.03, .5, .05, seg=3)
    if kopf == 'W':
        b.b('holz', x0, y0, .08, x0+.05, y1, .95, .012); b.b(decke, x0+.62, y0+.01, .44, x1-.01, y1-.01, .56, .05, seg=3); br = (y1-y0)/n
        for i in range(n): b.b('laken', x0+.09, y0+i*br+.07, .49, x0+.5, y0+(i+1)*br-.07, .62, .055, seg=3)
    else:
        b.b('holz', x1-.05, y0, .08, x1, y1, .95, .012); b.b(decke, x0+.01, y0+.01, .44, x1-.62, y1-.01, .56, .05, seg=3)
        b.b('laken', x1-.5, y0+.1, .49, x1-.09, y1-.1, .62, .055, seg=3)

def tisch(b, x0, y0, x1, y1):
    b.b('holz_hell', x0, y0, .71, x1, y1, .74, .008)
    for x in (x0+.03, x1-.08):
        for y in (y0+.03, y1-.08): b.b('weiss', x, y, 0, x+.05, y+.05, .71)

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
    b.b('fliesen', 0, 0, -.1, 4, 4, 0); b.b('fliesen', 4, 0, -.1, 6, 4, 0); b.b('dielen', 0, 4, -.1, 10, 8, 0); b.b('dielen', 6, 2.5, -.1, 10, 4, 0)
    b.b('fliesen_hell', 6, 0, -.1, 8, 2.5, 0); b.b('fliesen_hell', 8, 0, -.1, 10, 2.5, 0)
    # Küchenzeile an der Westwand
    b.b('schwarz', .32, .32, 0, .84, 3.3, .1)
    y = .32
    for br in (.6, .6, .6, .6, .58):
        b.b('front', .3, y+.004, .1, .88, y+br-.004, .86, .006); b.b('metall', .885, y+.12, .76, .9, y+br-.12, .775); y += br
    b.b('platte', .3, .31, .86, .92, 3.3, .9, .006)
    b.b('metall', .42, .75, .885, .8, 1.25, .905, .004); b.b('schwarz', .46, .79, .9, .76, 1.21, .907); b.z('metall', .38, 1.0, .9, 1.16, .013); b.b('metall', .38, .988, 1.14, .56, 1.012, 1.16)
    b.b('schwarz', .4, 1.95, .899, .84, 2.55, .906, .002)
    b.b('front', .3, 3.32, 0, .92, 3.92, Z-.01, .008); b.b('metall', .925, 3.42, .7, .945, 3.44, 1.3)
    # Esstisch mit sechs Stühlen
    b.b('holz', 1.1, 5.55, .71, 2.9, 6.45, .75, .01)
    for x in (1.18, 2.76):
        for yy in (5.62, 6.32): b.b('holz', x, yy, 0, x+.06, yy+.06, .71)
    for x in (1.45, 2.0, 2.55): stuhl(b, x, 6.62, 0); stuhl(b, x, 5.38, 2)
    # Sofa, Blick nach Westen (Lehne im Osten)
    b.b('stoff', 7.55, 3.35, .12, 8.45, 5.65, .4, .04); b.b('stoff', 8.25, 3.35, .3, 8.48, 5.65, .8, .06, seg=3)
    for yy in (3.35, 5.45): b.b('stoff', 7.55, yy, .12, 8.45, yy+.2, .6, .05, seg=3)
    for yy in (3.56, 4.51): b.b('kissen', 7.53, yy, .38, 8.27, yy+.93, .52, .05, seg=3); b.b('kissen', 8.1, yy+.02, .5, 8.3, yy+.91, .84, .07, seg=3)
    for x in (7.62, 8.36):
        for yy in (3.42, 5.52): b.b('holz', x, yy, 0, x+.05, yy+.05, .13)
    # Lowboard und Fernseher (Blick nach Osten)
    b.b('holz', 5.0, 5.1, .1, 5.42, 6.9, .45, .01); b.b('schwarz', 5.05, 5.2, 0, 5.37, 6.8, .1)
    for yy in (5.69, 6.29): b.b('schwarz', 5.42, yy, .13, 5.423, yy+.006, .42)
    b.b('schwarz', 5.08, 5.75, .45, 5.32, 6.25, .47, .004); b.b('schwarz', 5.17, 5.96, .46, 5.2, 6.04, .62); b.b('schwarz', 5.17, 5.28, .56, 5.215, 6.72, 1.38, .008)
    b.b('schirm', 5.214, 5.3, .58, 5.218, 6.7, 1.36)
    # WC
    b.b('keramik', 7.72, 1.72, 0, 7.94, 2.12, .82, .03); b.b('keramik', 7.3, 1.75, .12, 7.75, 2.09, .42, .08, seg=4); b.b('weiss', 7.28, 1.74, .42, 7.74, 2.1, .45, .012)
    b.b('keramik', 7.62, .55, .72, 7.94, 1.0, .86, .03); b.b('metall', 7.68, .63, .855, 7.86, .92, .863)
    b.z('metall', 7.9, .775, .86, .97, .011)
    # Technik: Waschmaschine
    b.b('weiss', 9.08, .34, .02, 9.68, .94, .85, .015); b.b('schwarz', 9.1, .36, 0, 9.66, .92, .03)
    r = Matrix.Translation((9.07, .64, .42)) @ Matrix.Rotation(math.pi/2, 4, 'Y')
    b.z('metall', 0, 0, 0, .03, .2, n=32, matrix=r); b.z('schwarz', 0, 0, 0, .045, .155, n=32, matrix=r)
    b.b('metall', 9.07, .4, .72, 9.082, .6, .8); b.b('schwarz', 9.07, .7, .73, 9.082, .88, .79)
    # Treppe: Antritt im Norden (y=4), oben im Süden (y=1); alles über dem Schnitt entfällt
    n = 14; h = M['geschoss']/n; t = 3/n
    for i in range(n):
        zt = (i+1)*h
        if zt > Z: break
        y1 = 3.94-i*t if i else 3.94
        b.b('stufe', 4.06, y1-t-.02, zt-.045, 5.0, y1, zt, .006); b.b('weiss', 4.06, y1-t, 0, 4.98, y1-(.0 if i else .0), zt-.045)
    return b

def og():
    b = Bau()
    b.b('dielen', 0, 0, -.1, 4, 8, 0); b.b('dielen', 4, 0, -.1, 5, 1, 0); b.b('dielen', 4, 4, -.1, 5, 8, 0); b.b('dielen', 5, 0, -.1, 6, 8, 0)
    b.b('dielen', 6, 3, -.1, 10, 8, 0); b.b('fliesen_hell', 6, 0, -.1, 10, 3, 0)
    # Treppenloch
    n = 14; h = M['geschoss']/n; t = 3/n
    b.b('loch', 4.06, 1, -1.5, 5, 4, -1.45)
    for i in range(6): b.b('stufe', 4.06, 1+i*t, -(i+1)*h-.045, 5, 1+(i+1)*t+.02, -(i+1)*h, .004)
    b.b('weiss', 5.0, 1, -1.45, 5.02, 4, -.1); b.b('weiss', 4.06, 3.98, -1.45, 5, 4, -.1); b.b('weiss', 4.03, 1, -1.45, 4.06, 4, 0)
    b.b('holz', 4.98, 1, .88, 5.04, 4.03, .93, .01); b.b('holz', 4.06, 3.97, .88, 5.04, 4.03, .93, .01)
    for i in range(22): b.b('weiss', 5.0, 1.02+i*.138, 0, 5.02, 1.04+i*.138, .88)
    for i in range(7): b.b('weiss', 4.12+i*.13, 3.99, 0, 4.14+i*.13, 4.01, .88)
    # Doppelbett, Kopfende an der Westwand
    bett(b, .31, 4.95, 2.4, 6.75, 'W', 'decke', 2); bett(b, 7.66, 6.76, 9.69, 7.68, 'O', 'decke_mia', 1)
    tisch(b, 9.04, 4.8, 9.68, 6.0); stuhl(b, 8.85, 5.4, 3)
    tisch(b, 4.2, 7.05, 5.6, 7.68); stuhl(b, 4.9, 6.85, 2)
    # Bad: Wanne an der Ostwand, Waschtisch an der Nordwand
    x0, y0, x1, y1 = 8.93, .6, 9.69, 2.3
    bm = b.m('keramik'); t = bmesh.new(); bmesh.ops.create_cube(t, size=1)
    bmesh.ops.transform(t, matrix=Matrix.Translation(((x0+x1)/2, (y0+y1)/2, .29)) @ Matrix.Diagonal((x1-x0, y1-y0, .58, 1)), verts=t.verts)
    ob = [f for f in t.faces if f.normal.z > .9]
    bmesh.ops.inset_region(t, faces=ob, thickness=.06)
    v = [q for f in ob for q in f.verts]; bmesh.ops.translate(t, verts=v, vec=(0, 0, -.42)); mx = Vector(((x0+x1)/2, (y0+y1)/2, 0))
    for q in v: q.co.x = mx.x+(q.co.x-mx.x)*.78; q.co.y = mx.y+(q.co.y-mx.y)*.86
    bmesh.ops.bevel(t, geom=t.edges[:], offset=.025, segments=3, affect='EDGES'); from grund import _an; _an(bm, t)
    b.z('metall', 9.6, 1.45, .58, .72, .014); b.b('metall', 9.44, 1.437, .7, 9.61, 1.463, .72)
    b.b('front', 6.95, 2.46, .3, 8.05, 2.93, .74, .008); b.b('keramik', 6.93, 2.43, .74, 8.07, 2.94, .84, .015); b.b('metall', 7.2, 2.5, .838, 7.8, 2.8, .845)
    b.z('metall', 7.5, 2.86, .84, 1.0, .013); b.b('metall', 7.488, 2.7, .985, 7.512, 2.87, 1.0)
    return b

STOCK = {'EG': eg, 'OG': og}   # je Stockwerk aus haus.json eine Funktion mit Böden, Möbeln und Treppe

def baue(stock):
    leer(); b = STOCK[stock]()
    for w in waende(stock, Z): b.b('wand', *w[:5], w[5]-.012); b.b('wandkopf', w[0], w[1], w[5]-.012, w[3], w[4], w[5]) if w[5] > Z-.01 else None
    for t in H['tueren']:
        if t['stock'] != stock: continue
        if t['art'] == 'tuer': tuerblatt(b, t)
        if t['art'] == 'haustuer': b.b('tuer_rot', t['von'], .12, 0, t['bis'], .19, Z-.004); b.b('metall', t['bis']-.14, .19, .9, t['bis']-.1, .25, 1.15, .008)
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
