"""Punkte auf der sichtbaren Wasserfläche für das Glitzern (Bildanteile)."""
import sys
sys.argv = ['aussen.py', 'winter', 'tag', '1', '1']
exec(open(__file__.rsplit('/', 1)[0] + '/aussen.py', encoding='utf-8').read().split("if __name__ ==")[0])
bau('sommer'); s = bpy.context.scene
for o in bpy.data.objects:
    if o.parent and o.parent.instance_type == 'VERTS': o.hide_set(True); o.hide_viewport = True
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); k = H['aussenkamera']; cam = s.camera; f = [cam.matrix_world @ p for p in cam.data.view_frame(scene=s)]; r = random.Random(1); s.render.resolution_x, s.render.resolution_y = k['breite'], k['hoehe']
f = [cam.matrix_world @ p for p in cam.data.view_frame(scene=s)]; o0 = cam.matrix_world.translation; P = []
for _ in range(60000):
    u, v = r.random(), r.uniform(.1, .7); ziel = f[3]+(f[0]-f[3])*u; ziel = ziel+(f[2]-f[3])*v
    h, ort, *_r, ob, _m = s.ray_cast(dg, o0, (ziel-o0).normalized())
    if h and ob.name == 'wasser' and see(ort.x, ort.y) < .82: P.append((round(u, 4), round(v, 4)))
    if len(P) >= 160: break
json.dump(P, open(OUT+'see.json', 'w', encoding='utf-8')); print('Punkte', len(P))
