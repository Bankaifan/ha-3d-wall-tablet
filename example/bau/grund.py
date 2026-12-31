"""Gemeinsame Bausteine: haus.json -> Geometrie. Boxen werden als (x0,y0,z0,x1,y1,z1) angegeben."""
import json, math, os
import bpy, bmesh
from mathutils import Matrix, Vector
HIER = os.path.dirname(os.path.abspath(__file__))
os.makedirs(HIER + '/../roh', exist_ok=True)
H = json.load(open(HIER + '/../quelle/haus.json', encoding='utf-8'))
M = H['masse']; AW, IW = M['aussenwand'], M['innenwand']; B, T = M['breite'], M['tiefe']

def leer():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def objekt(name, bm, mat=None, glatt=False):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    if glatt:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o

def box(bm, b, fase=0, dreh=None, um=None, seg=2):
    x0, y0, z0, x1, y1, z1 = b
    t = bmesh.new()
    bmesh.ops.create_cube(t, size=1)
    bmesh.ops.transform(t, matrix=Matrix.Translation(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)) @ Matrix.Diagonal((x1-x0, y1-y0, z1-z0, 1)), verts=t.verts)
    if fase: bmesh.ops.bevel(t, geom=t.edges[:], offset=fase, segments=seg, affect='EDGES', profile=.5)
    if dreh:
        c = Vector((*(um or ((x0+x1)/2, (y0+y1)/2)), 0))
        bmesh.ops.transform(t, matrix=Matrix.Translation(c) @ Matrix.Rotation(math.radians(dreh), 4, 'Z') @ Matrix.Translation(-c), verts=t.verts)
    _an(bm, t)

def zyl(bm, x, y, z0, z1, r, r2=None, n=20, matrix=None):
    t = bmesh.new()
    bmesh.ops.create_cone(t, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=z1-z0)
    bmesh.ops.transform(t, matrix=(matrix or Matrix.Translation((x, y, (z0+z1)/2))), verts=t.verts)
    _an(bm, t)

def _an(bm, t):
    me = bpy.data.meshes.new('t'); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)

def oeffnungen(stock, wand):
    o = []
    for t in H['tueren']:
        if t['stock'] == stock and t['wand'] == wand: o.append((t['von'], t['bis'], 0, 2.1, t))
    for f in H['fenster']:
        if f['stock'] == stock and f['wand'] == wand: o.append((f['von'], f['bis'], f['unten'], f['oben'], f))
    return sorted(o, key=lambda a: a[0])

def waende(stock, hoehe):
    """liefert (Boxen, Fenster, Türen); Koordinaten ab Boden des Stockwerks. hoehe = Schnitt oder volle Höhe"""
    r = []
    def wand(name, achse, a, b, q0, q1):
        def bx(u0, u1, z0, z1):
            if u1-u0 < 1e-4 or z1-z0 < 1e-4: return
            r.append((u0, q0, z0, u1, q1, z1) if achse == 'x' else (q0, u0, z0, q1, u1, z1))
        p = a
        for (v, s, zu, zo, _) in oeffnungen(stock, name):
            v, s = max(v, a), min(s, b)
            bx(p, v, 0, hoehe); bx(v, s, 0, min(zu, hoehe)); bx(v, s, min(zo, hoehe), hoehe); p = s
        bx(p, b, 0, hoehe)
    wand('S', 'x', 0, B, 0, AW); wand('N', 'x', 0, B, T-AW, T)
    wand('W', 'y', AW, T-AW, 0, AW); wand('O', 'y', AW, T-AW, B-AW, B)
    for w in H['waende'][stock]:
        (x0, y0), (x1, y1) = w['von'], w['bis']
        if x0 == x1: wand('x%g' % x0, 'y', y0, y1, x0-IW/2, x0+IW/2)
        else: wand('y%g' % y0, 'x', x0, x1, y0-IW/2, y0+IW/2)
    return r
