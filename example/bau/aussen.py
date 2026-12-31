"""Aussenbilder. Aufruf: aussen.py <jahreszeiten,> <lichter,> <spp> <skala> [nur=basis,auto,fenster,weihnacht]
Jahreszeiten: fruehling sommer herbst winter schnee; Lichter: tag trueb nacht. Schreibt PNG nach roh/."""
import sys, time, random
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from grund import *
import numpy as np
from mathutils import noise
ZEITEN, LICHTER, SPP, SK = sys.argv[1].split(','), sys.argv[2].split(','), int(sys.argv[3]), float(sys.argv[4])
NUR = (sys.argv[5] if len(sys.argv) > 5 else 'basis,auto,fenster,weihnacht').split(',')
OUT = HIER + '/../roh/'
GH = M['geschoss']; RH = M['raumhoehe']
JZ = {  # Gras, Laub (Farbe, Anteil), Schnee
 'fruehling': ((.10,.20,.03), (.22,.34,.06), .55, 0), 'sommer': ((.085,.15,.03), (.05,.11,.018), 1, 0), 'herbst': ((.12,.13,.035), (.42,.15,.02), .75, 0),
 'winter': ((.115,.115,.05), None, 0, 0), 'schnee': ((.115,.115,.05), None, 0, 1)}
LI = {  # Sonne Stärke/Farbe, Himmel unten/oben, Stärke, Belichtung, Dunstfarbe
 'tag': (6.2, (1,.93,.82), (.62,.76,.92), (.13,.30,.66), .62, .02, (.55,.68,.84)),
 'trueb': (.25, (.9,.95,1), (.52,.56,.60), (.30,.34,.39), 1.0, .5, (.45,.49,.53)),
 'nacht': (.36, (.55,.68,1), (.030,.046,.085), (.008,.014,.036), 1.5, .75, (.026,.038,.066))}
rnd = random.Random(7)

# ---------- Material ----------
def mat(name, farbe, rau=.8, metall=0, streu=0, skala=8, beule=0, beule_sk=60, dunst=False, spec=.4, licht=None, strecke=(1,1,1), farbe2=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']; out = N['Material Output']
    p.inputs['Roughness'].default_value = rau; p.inputs['Metallic'].default_value = metall; p.inputs['Specular IOR Level'].default_value = spec
    ko = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = strecke; L.new(ko.outputs['Position'], mp.inputs[0])
    if streu or farbe2:
        no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = skala; no.inputs['Detail'].default_value = 5; L.new(mp.outputs[0], no.inputs['Vector'])
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7
        r.color_ramp.elements[0].color = (*[c*(1-streu) for c in farbe], 1); r.color_ramp.elements[1].color = (*(farbe2 or [min(1, c*(1+streu)) for c in farbe]), 1)
        L.new(no.outputs['Fac' if 'Fac' in no.outputs else 0], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color'])
    else: p.inputs['Base Color'].default_value = (*farbe, 1)
    if beule:
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = beule_sk; L.new(mp.outputs[0], n2.inputs['Vector'])
        bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = beule; bu.inputs['Distance'].default_value = .02; L.new(n2.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], p.inputs['Normal'])
    if licht: p.inputs['Emission Color'].default_value = (*licht[0], 1); p.inputs['Emission Strength'].default_value = licht[1]
    if dunst:
        cd = N.new('ShaderNodeCameraData'); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 45; mr.inputs['From Max'].default_value = 420; mr.inputs['To Max'].default_value = .55
        em = N.new('ShaderNodeEmission'); em.name = 'DUNST'; mx = N.new('ShaderNodeMixShader'); L.new(cd.outputs['View Distance'], mr.inputs[0]); L.new(mr.outputs[0], mx.inputs[0]); L.new(p.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m

def schneemat(m):
    """Schnee auf allem, was nach oben zeigt"""
    nt = m.node_tree; N = nt.nodes; L = nt.links; out = N['Material Output']; alt = out.inputs[0].links[0].from_socket
    g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], s.inputs[0]); r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .55; r.inputs[2].default_value = .8; L.new(s.outputs[2], r.inputs[0])
    d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.82,.86,.92,1); x = N.new('ShaderNodeMixShader'); L.new(r.outputs[0], x.inputs[0]); L.new(alt, x.inputs[1]); L.new(d.outputs[0], x.inputs[2]); L.new(x.outputs[0], out.inputs[0])

def glasmat():
    m = bpy.data.materials.new('glas'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    tr = N.new('ShaderNodeBsdfTransparent'); gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .01; f = N.new('ShaderNodeFresnel'); ge = N.new('ShaderNodeNewGeometry'); ma = N.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 1/1.6-1.6; ma.inputs[2].default_value = 1.6; L.new(ge.outputs['Backfacing'], ma.inputs[0]); L.new(ma.outputs[0], f.inputs[0]); x = N.new('ShaderNodeMixShader')
    L.new(f.outputs[0], x.inputs[0]); L.new(tr.outputs[0], x.inputs[1]); L.new(gl.outputs[0], x.inputs[2]); L.new(x.outputs[0], N['Material Output'].inputs[0]); return m

# ---------- Gelände ----------
SEE = (6, 44, 40, 21)
def see(x, y):
    d = math.hypot((x-SEE[0])/SEE[2], (y-SEE[1])/SEE[3]); return d + .16*noise.noise((x*.05, y*.07, 3))
def hoehe(x, y):
    s = see(x, y); h = 0
    if s < 1.12: h -= 1.6*min(1, (1.12-s)/.3)
    w = max(0, min(1, (y-14)/10)); h += w*.25*noise.noise((x*.08, y*.08, 1))
    f = max(0, y-84); a = min(1, f/230); a = a*a*(3-2*a)
    h += a*(19+22*noise.noise((x*.0085, y*.004, 5))+7*noise.noise((x*.02, y*.012, 9)))
    return h
def gitter(name, xs, ys, m):
    v = np.array([(x, y, hoehe(x, y)) for y in ys for x in xs]); nx = len(xs)
    f = [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(len(ys)-1) for i in range(nx-1)]
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    return o

def ecken_mesh(name, v, m, n=4):
    """v: (k*n,3) -> k Vielecke"""
    me = bpy.data.meshes.new(name); k = len(v)//n; me.from_pydata(v.tolist(), [], np.arange(k*n).reshape(k, n).tolist()); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def verteile(name, punkte, vorlage):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in punkte], [], []); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.instance_type = 'VERTS'; vorlage.parent = o; return o

# ---------- Bäume ----------
def baum(name, hoehe_, seed, rinde, laub, anteil, tiefe=6, blatt=.09, blaetter=26, schirm=1.0):
    r = random.Random(seed); bm = bmesh.new(); enden = []
    def ast(p, d, l, rad, k):
        q = p + d*l; mitte = (p+q)/2; R = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        zyl(bm, 0, 0, 0, l*1.04, rad, rad*.72, n=10 if k > 3 else 5, matrix=Matrix.Translation(mitte) @ R)
        if k <= 2: enden.append((q, l)); enden.append((mitte, l))
        if k == 0: return
        for i in range(3 if k > 2 else 3):
            w = r.uniform(.35, .8)*schirm; phi = i*2.1+r.uniform(-.6, .6); s = d.orthogonal().normalized(); t = d.cross(s)
            nd = (d*math.cos(w)+(s*math.cos(phi)+t*math.sin(phi))*math.sin(w)); nd.z += .10; ast(q, nd.normalized(), l*r.uniform(.66, .84), rad*.62, k-1)
    ast(Vector((0, 0, 0)), Vector((r.uniform(-.05,.05), r.uniform(-.05,.05), 1)).normalized(), hoehe_*.24, hoehe_*.026, tiefe)
    o = objekt(name, bm, rinde, True)
    if laub and anteil:
        n = int(blaetter*anteil); g = np.random.default_rng(seed); e = np.array([tuple(p) for p, _ in enden]); l = np.array([x for _, x in enden])
        c = np.repeat(e, n, 0)+g.normal(size=(len(e)*n, 3))*np.repeat(l, n)[:, None]*.42; k = len(c)
        a = g.normal(size=(k, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b_ = np.cross(a, g.normal(size=(k, 3))); b_ /= np.linalg.norm(b_, axis=1)[:, None]; s = (blatt*g.uniform(.7, 1.4, k))[:, None]
        v = np.stack([c-a*s, c+b_*s*.55, c+a*s, c-b_*s*.55], 1).reshape(-1, 3); q = ecken_mesh(name+'_laub', v, laub)
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True); q.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    return o

def tanne(name, h, m, seed):
    g = np.random.default_rng(seed); v = []
    for i in range(1500):
        t = g.random()**.7; z = h*(.08+.92*t); R = h*.2*(1-t)+.08; a = g.uniform(0, 6.283); r = R*g.uniform(.45, 1); d = np.array([math.cos(a), math.sin(a), -.35]); q = np.array([-math.sin(a), math.cos(a), 0]); p = np.array([math.cos(a)*r, math.sin(a)*r, z]); s = h*.035*(1.5-t)
        v += [p-d*s*1.6-q*s*.5, p-d*s*1.6+q*s*.5, p+d*s*1.6+q*s*.7, p+d*s*1.6-q*s*.7]
    return ecken_mesh(name, np.array(v), m)

# ---------- Auto ----------
def auto(x, y, blau, glas, gummi, felge, licht_v, licht_h, chrom):
    leer_ = bpy.data.objects.new('auto', None); bpy.context.collection.objects.link(leer_)
    def loft(name, st, m, sub=2):
        """st: Liste (y, [(x,z)...]) halbe Schnitte, gespiegelt"""
        bm = bmesh.new(); ringe = []
        for yy, prof in st: ringe.append([bm.verts.new((px, yy, pz)) for px, pz in prof] + [bm.verts.new((-px, yy, pz)) for px, pz in reversed(prof)])
        for a, b in zip(ringe, ringe[1:]):
            for i in range(len(a)): bm.faces.new((a[i], a[(i+1) % len(a)], b[(i+1) % len(a)], b[i]))
        bm.faces.new(ringe[0]); bm.faces.new(ringe[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = objekt(name, bm, m, True); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub; o.parent = leer_; return o
    def rumpf(w, zu, zg, zd): return [(w*.80, zu), (w*.97, zu+.05), (w, (zu+zg)/2), (w*.97, zg-.04), (w*.88, zd), (w*.3, zd+.02)]
    # vorne = -y
    st = [(-1.84, rumpf(.62,.34,.60,.62)), (-1.78, rumpf(.74,.26,.68,.70)), (-1.5, rumpf(.80,.22,.78,.82)), (-.95, rumpf(.82,.2,.88,.95)), (-.7, rumpf(.82,.2,.9,.98)), (.3, rumpf(.83,.2,.94,.99)), (1.2, rumpf(.82,.2,.97,1.0)), (1.68, rumpf(.80,.24,.97,1.0)), (1.80, rumpf(.74,.30,.9,.94)), (1.84, rumpf(.66,.36,.8,.82))]
    loft('rumpf', st, blau)
    def kab(w, zu, wo, zo): return [(w, zu), (w*.985, zu+.06), ((w+wo)/2, (zu+zo)/2), (wo, zo-.05), (wo*.8, zo), (wo*.3, zo+.01)]
    loft('kabine', [(-.98, kab(.70,.86,.66,.93)), (-.80, kab(.74,.86,.67,1.03)), (-.22, kab(.76,.86,.60,1.44)), (.2, kab(.77,.86,.61,1.485)), (1.0, kab(.77,.86,.60,1.46)), (1.5, kab(.75,.86,.58,1.34)), (1.72, kab(.72,.86,.62,1.06)), (1.76, kab(.70,.86,.62,.98))], glas)
    loft('dach', [(-.36, [(.60,1.375),(.56,1.41),(.3,1.425)]), (-.2, [(.62,1.41),(.57,1.47),(.3,1.485)]), (.3, [(.63,1.42),(.58,1.5),(.3,1.515)]), (1.0, [(.62,1.40),(.57,1.475),(.3,1.49)]), (1.52, [(.60,1.28),(.55,1.36),(.3,1.375)])], blau)
    bm = bmesh.new()
    def saeule(p, q, d): 
        v = Vector(q)-Vector(p); zyl(bm, 0, 0, 0, v.length, d, n=8, matrix=Matrix.Translation((Vector(p)+Vector(q))/2) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    for s in (-1, 1):
        saeule((s*.735,-.9,.93), (s*.605,-.25,1.42), .035); saeule((s*.775,.3,.92), (s*.625,.3,1.43), .045); saeule((s*.74,1.62,.95), (s*.6,1.45,1.33), .07); saeule((s*.77,1.12,.95), (s*.62,1.05,1.42), .04)
        box(bm, (s*.86-.08, -.72, .93, s*.86+.08, -.6, 1.05), .03)
    objekt('saeulen', bm, blau, True).parent = leer_
    for yy in (-1.17, 1.17):
        for s in (-1, 1):
            R = Matrix.Rotation(math.pi/2, 4, 'Y'); T_ = lambda dx: Matrix.Translation((s*dx, yy, .30)) @ R
            bm = bmesh.new(); zyl(bm, 0, 0, 0, .06, .36, n=36, matrix=T_(.792)); zyl(bm, 0, 0, 0, .19, .30, n=36, matrix=T_(.745)); objekt('reifen', bm, gummi).parent = leer_
            bm = bmesh.new(); zyl(bm, 0, 0, 0, .02, .19, n=30, matrix=T_(.838))
            for i in range(5):
                a = i*1.2566; t = bmesh.new(); bmesh.ops.create_cube(t, size=1); bmesh.ops.transform(t, matrix=Matrix.Translation((s*.85, yy+math.cos(a)*.1, .30+math.sin(a)*.1)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Diagonal((.012, .19, .045, 1)), verts=t.verts); 
                from grund import _an; _an(bm, t)
            objekt('felge', bm, felge).parent = leer_
    for n, m, bs in (('lv', licht_v, [(s*.60-.13, -1.80, .62, s*.60+.13, -1.60, .745) for s in (-1, 1)]), ('lh', licht_h, [(s*.70-.07, 1.70, .70, s*.70+.07, 1.825, .97) for s in (-1, 1)]), ('grill', gummi, [(-.45,-1.865,.36,.45,-1.80,.5), (-.62, 1.80, .32, .62, 1.853, .44)]), ('kz', chrom, [(-.26,1.83,.62,.26,1.857,.73)]), ('griff', chrom, [(s*.832-.012, .05, .86, s*.832+.012, .2, .885) for s in (-1, 1)])):
        bm = bmesh.new()
        for b in bs: box(bm, b, .01)
        objekt(n, bm, m).parent = leer_
    leer_.location = (x, y, 0); return leer_

# ---------- Szene ----------
def bau(jz):
    leer(); gras_f, laub_f, anteil, schnee = JZ[jz]; S = {}
    MT = dict(
     gras=mat('gras', gras_f, .95, streu=.35, skala=.35, dunst=True, spec=.1), halm=mat('halm', [c*1.15 for c in gras_f], .8, streu=.4, skala=.5, spec=.15, dunst=True),
     putz=mat('putz', (.43,.44,.44), .92, streu=.05, skala=3, beule=.35, beule_sk=90), latte=mat('latte', (.052,.036,.026), .62, streu=.45, skala=3, strecke=(9,9,.7)), hinten=mat('hinten', (.012,.011,.010), .9),
     weiss=mat('weiss', (.78,.78,.77), .4), innen=mat('innen', (.72,.69,.64), .9), boden=mat('boden', (.35,.22,.12), .6), rot=mat('rot', (.36,.022,.016), .35), metall=mat('metall', (.55,.56,.58), .35, 1), dunkel=mat('dunkel', (.045,.048,.052), .5),
     kies=mat('kies', (.30,.29,.27), .95, streu=.45, skala=22, beule=.8, beule_sk=40), pflaster=mat('pflaster', (.27,.265,.255), .85, streu=.18, skala=5, beule=.3), fuge=mat('fuge', (.12,.115,.105), .95), kies_dach=mat('kies_dach', (.33,.33,.32), .95, streu=.4, skala=20, beule=.6),
     rinde=mat('rinde', (.085,.062,.045), .95, streu=.4, skala=9), rinde_f=mat('rinde_f', (.10,.082,.068), .95, dunst=True), tanne=mat('tanne', (.022,.045,.020), .85, streu=.4, skala=.2, dunst=True, spec=.15),
     laub=mat('laub', laub_f or (.1,.1,.03), .6, streu=.45, skala=1.2, spec=.3) , laub_f=mat('laub_f', [c*.9 for c in (laub_f or (.1,.1,.03))], .8, streu=.45, skala=.12, dunst=True, spec=.15),
     blau=mat('blau', (.018,.085,.34), .22, .3), gummi=mat('gummi', (.018,.018,.019), .8), felge=mat('felge', (.5,.51,.53), .3, 1), lv=mat('lv', (.75,.78,.8), .1), lh=mat('lh', (.4,.01,.01), .2), kz=mat('kz', (.75,.75,.72), .5), aglas=mat('aglas', (.012,.016,.02), .05, spec=.9),
     schilf=mat('schilf', (.20,.17,.07) if not laub_f or jz == 'herbst' else (.13,.17,.05), .9, dunst=True, spec=.1))
    glas = glasmat()
    w = mat('wasser', (.010,.028,.032), .06, spec=.6, beule=.16, beule_sk=1.4, strecke=(1,2.4,1), dunst=True); MT['wasser'] = w
    xs = np.concatenate([np.linspace(-190,-45,40), np.linspace(-43,55,110), np.linspace(58,230,45)]); ys = np.concatenate([np.linspace(-24,20,30), np.linspace(20.6,72,90), np.linspace(74,420,90)])
    gitter('land', xs, ys, MT['gras'])
    bm = bmesh.new(); box(bm, (-60, 15, -1.2, 75, 74, -.42)); objekt('wasser', bm, w)
    # Wege und Stellplatz: Pflastersteine auf dunklem Bett
    bm = bmesh.new(); f = bmesh.new(); r = random.Random(3)
    ht = next(t for t in H['tueren'] if t['art'] == 'haustuer'); assert ht['wand'] == 'S', 'Haustür, Weg und Stufe sind hier nur für die Südwand gebaut'; h0, h1 = ht['von'], ht['bis']   # Haustür
    for (x0, y0, x1, y1) in ((-4.5, -22, -.55, 6.3), (h0-.3, -22, h1+.3, -.95)):
        box(f, (x0, y0, -.05, x1, y1, .02)); nx = max(1, round((x1-x0)/.4)); ny = round((y1-max(y0,-14))/.4); dx = (x1-x0)/nx; dy = (y1-max(y0,-14))/ny
        for j in range(ny):
            for i in range(nx): h = r.uniform(-.004, .004); box(bm, (x0+i*dx+.008, max(y0,-14)+j*dy+.008, 0, x0+(i+1)*dx-.008, max(y0,-14)+(j+1)*dy-.008, .042+h))
    objekt('bett', f, MT['fuge']); objekt('pflaster', bm, MT['pflaster'])
    bm = bmesh.new(); box(bm, (h0-.25, -.95, 0, h1+.25, 0, .10), .01); objekt('stufe', bm, MT['pflaster'])
    # Traufstreifen aus Kies
    bm = bmesh.new()
    for b in ((-.5,-.5,0,h0-.25,0,.035), (h1+.25,-.5,0,B+.5,0,.035), (-.5,0,0,0,T,.035), (B,0,0,B+.5,T,.035), (-.5,T,0,B+.5,T+.5,.035)): box(bm, b)
    objekt('traufe', bm, MT['kies'])
    # Haus
    a, n = bmesh.new(), bmesh.new(); la = bmesh.new(); wb = bmesh.new(); gb = bmesh.new()
    def aus(b): return b[0] < .001 or b[1] < .001 or b[3] > B-.001 or b[4] > T-.001
    for b in waende('EG', RH): box(a if aus(b) else n, b)
    ho = bmesh.new()
    for b in waende('OG', RH):
        c = (b[0], b[1], b[2]+GH, b[3], b[4], b[5]+GH); box(ho if aus(b) else n, c)
    box(a, (0,0,RH,B,T,GH-.12)); box(ho, (0,0,GH-.12,B,T,GH)); box(ho, (0,0,GH+RH,B,T,GH+RH+.3)); kd = bmesh.new(); box(kd, (.2,.2,GH+RH+.3,B-.2,T-.2,GH+RH+.36)); objekt('dach', kd, MT['kies_dach'])
    OBEN = GH+RH+.55
    for b in ((0,0,B,.2), (0,T-.2,B,T), (0,.2,.2,T-.2), (B-.2,.2,B,T-.2)): box(ho, (b[0], b[1], GH+RH+.3, b[2], b[3], OBEN-.03))
    kr = bmesh.new()
    for b in ((-.1,-.1,B+.1,.24), (-.1,T-.24,B+.1,T+.1), (-.1,.24,.24,T-.24), (B-.24,.24,B+.1,T-.24)): box(kr, (b[0], b[1], OBEN-.03, b[2], b[3], OBEN+.03))
    objekt('kranz', kr, MT['dunkel']); objekt('eg', a, MT['putz']); objekt('innen', n, MT['innen']); objekt('og', ho, MT['hinten'])
    fb = bmesh.new(); box(fb, (AW,AW,0,B-AW,T-AW,.012)); box(fb, (AW,AW,GH,B-AW,T-AW,GH+.012)); objekt('boden', fb, MT['boden'])
    de = bmesh.new(); box(de, (AW,AW,RH-.012,B-AW,T-AW,RH)); box(de, (AW,AW,GH+RH-.012,B-AW,T-AW,GH+RH)); 
    for s, z in (('EG',0), ('OG',GH)):   # helle Innenseiten der Aussenwände
        for b in waende(s, RH):
            if not aus(b): continue
            x0,y0,z0,x1,y1,z1 = b
            if y1 < AW+.01: box(de, (max(x0,AW),AW,z+z0,min(x1,B-AW),AW+.012,z+z1))
            elif y0 > T-AW-.01: box(de, (max(x0,AW),T-AW-.012,z+z0,min(x1,B-AW),T-AW,z+z1))
            elif x1 < AW+.01: box(de, (AW,y0,z+z0,AW+.012,y1,z+z1))
            else: box(de, (B-AW-.012,y0,z+z0,B-AW,y1,z+z1))
    objekt('decken', de, MT['innen'])
    # senkrechte Latten am Obergeschoss
    lb = .07; ab = .1
    for wand, lang in (('S',B), ('N',B), ('W',T), ('O',T)):
        fe = [(f['von'], f['bis'], f['unten'], f['oben']) for f in H['fenster'] if f['stock'] == 'OG' and f['wand'] == wand]
        for i in range(int(round((lang+.1)/ab))):
            u0 = -.05+i*ab+.015; u1 = u0+lb; t = [(GH-.2, OBEN-.04)]
            for v, s, zu, zo in fe:
                if u1 > v-.05 and u0 < s+.05: t = [(GH-.2, GH+zu-.05), (GH+zo+.05, OBEN-.04)]
            for z0, z1 in t:
                d = .045+(i % 3)*.004
                box(la, (u0,-d,z0,u1,0,z1) if wand == 'S' else (u0,T,z0,u1,T+d,z1) if wand == 'N' else (-d,u0,z0,0,u1,z1) if wand == 'W' else (B,u0,z0,B+d,u1,z1))
    objekt('latten', la, MT['latte'])
    for f in H['fenster']:
        z = 0 if f['stock'] == 'EG' else GH; v, e, zu, zo = f['von'], f['bis'], z+f['unten'], z+f['oben']; teile = 4 if e-v > 3 else 2 if e-v > 1.3 else 1; vor = .055 if f['stock'] == 'OG' else .02
        def bx(m, u0, u1, d0, d1, z0, z1, fase=.006):
            w_ = f['wand']; box(m, (u0,d0,z0,u1,d1,z1) if w_ == 'S' else (u0,T-d1,z0,u1,T-d0,z1) if w_ == 'N' else (d0,u0,z0,d1,u1,z1) if w_ == 'W' else (B-d1,u0,z0,B-d0,u1,z1), fase)
        r_ = .07; bx(wb, v, e, .08, .16, zu, zu+r_); bx(wb, v, e, .08, .16, zo-r_, zo)
        for i in range(teile+1):
            u = v+(e-v)*i/teile; bx(wb, max(v, u-r_*(1 if 0 < i < teile else 0)) if i < teile else e-r_, min(e, u+r_), .08, .16, zu+r_, zo-r_)
        bx(gb, v+.05, e-.05, .118, .122, zu+.05, zo-.05, 0); bx(wb, v-.04, e+.04, -vor-.03, .1, zu-.035, zu+.004)
        if f['stock'] == 'OG':
            for u in (v, e-.03): bx(wb, u, u+.03, -vor, .09, zu, zo)
            bx(wb, v, e, -vor, .09, zo-.03, zo)
    objekt('rahmen', wb, MT['weiss']); objekt('glas', gb, glas)
    d = bmesh.new(); box(d, (h0+.06,.14,.10,h1-.06,.20,2.04), .008)
    for i in range(4): box(d, (h0+.18,.125,.35+i*.42,h1-.18,.145,.67+i*.42), .01)
    objekt('tuer', d, MT['rot']); d = bmesh.new(); box(d, (h0,.12,.08,h0+.06,.24,2.1)); box(d, (h1-.06,.12,.08,h1,.24,2.1)); box(d, (h0,.12,2.04,h1,.24,2.1)); objekt('zarge', d, MT['weiss'])
    d = bmesh.new(); zyl(d, h1-.14, .07, .8, 1.5, .014); box(d, (h1-.15,.07,.9,h1-.13,.14,.93)); box(d, (h1-.15,.07,1.4,h1-.13,.14,1.43)); objekt('griff', d, MT['metall'])
    # Grosser Baum im Osten, Büsche, Wald, Schilf
    b = baum('baum', 9.2, 11, MT['rinde'], MT['laub'] if laub_f else None, anteil, tiefe=6, blatt=.10, blaetter=30, schirm=1.05); b.location = (15.0, 3.6, 0)
    g = np.random.default_rng(5)
    v1 = baum('lb', 9, 3, MT['rinde_f'], MT['laub_f'] if laub_f else None, anteil, tiefe=5, blatt=.42, blaetter=12); v2 = tanne('ta', 12, MT['tanne'], 1); v3 = tanne('tb', 9, MT['tanne'], 2); v4 = baum('lc', 7.5, 8, MT['rinde_f'], MT['laub_f'] if laub_f else None, anteil, tiefe=5, blatt=.40, blaetter=12)
    P = [[], [], [], []]; k = 0
    for _ in range(200000):   # Versuche begrenzen, sonst endet es bei wenig Waldfläche nie
        if k >= 5200: break
        x = g.uniform(-185, 225); y = g.uniform(68, 415)
        dicht = noise.noise((x*.012, y*.009, 21))
        if y < 96 and g.random() > .4: continue
        if dicht < -.02+.1*g.random() or see(x, y) < 1.2: continue
        k += 1; i = g.choice(4, p=(.2,.36,.28,.16)); P[i].append((x, y, hoehe(x, y)-.2))
    for x, y in ((-24,30),(-30,38),(-27,22),(-36,50),(30,20),(35,27),(41,36),(26,16.5),(46,45),(-20,17)): P[g.choice((0, 3))].append((x, y, hoehe(x, y)-.1))
    for i, v in enumerate((v1, v2, v3, v4)): verteile(f'wald{i}', P[i], v)
    def buschel(name, m, n, h, breit, seed):
        q = np.random.default_rng(seed); v = []
        for _ in range(n):
            a = q.uniform(0, 6.28); r = q.uniform(0, breit); p = np.array([math.cos(a)*r, math.sin(a)*r, 0]); a2 = q.uniform(0, 6.28); s = np.array([math.cos(a2), math.sin(a2), 0]); hh = h*q.uniform(.5, 1); neig = np.array([q.normal()*.35*hh, q.normal()*.35*hh, hh]); w_ = .006 if h < .3 else .02; v += [p-s*w_, p+s*w_, p+neig]
        return ecken_mesh(name, np.array(v), m, 3)
    def frei(x, y): return not (-.6 < x < B+.6 and -.6 < y < T+.6) and not (-4.6 < x < -.5 and y < 6.4) and not (h0-.4 < x < h1+.4 and y < 0)
    kurz = .6 if jz in ('winter','schnee') else 1
    if not schnee:
        for i in range(5):
            pts = []
            while len(pts) < 11000:
                x = g.uniform(-17, 25); y = -11+ (g.random()**1.5)*34
                if frei(x, y): pts.append((x, y, hoehe(x, y)))
            verteile(f'gras{i}', pts, buschel(f'halme{i}', MT['halm'], 26, .10*kurz*(1+.15*i), .11, i))
    pts = []
    while len(pts) < 2600:
        x = g.uniform(-40, 55); y = g.uniform(18, 68); s = see(x, y)
        if .84 < s < .93 and noise.noise((x*.12, y*.12, 4)) > .0: pts.append((x, y, -.5))
    verteile('schilf', pts, buschel('schilfb', MT['schilf'], 22, 1.7, .35, 9))
    # Zimmerlicht je Raum (für die Ebenen)
    S['licht'] = {}
    for f in H['fensterlicht']:
        zone = f['ort']
        l = bpy.data.lights.new(f['id'], 'POINT'); l.shadow_soft_size = .25; l.color = (1,.66,.36); l.energy = 0; o = bpy.data.objects.new(f['id'], l); o.location = zone; bpy.context.collection.objects.link(o); S['licht'][f['id']] = l
    # Weihnachtslichter: Kette an der Dachkante Süd und West, Baum im Garten bleibt frei
    wm = mat('lichterkette', (1,.7,.35), licht=((1,.60,.24), 40)); bm = bmesh.new(); u = 0
    for i in range(61): bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.036, matrix=Matrix.Translation((-.13+i*(B+.26)/60, -.14, OBEN-.10-.05*abs(math.sin(i*math.pi/6)))))
    for i in range(1, 49): bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.036, matrix=Matrix.Translation((-.14, -.13+i*(T+.26)/48, OBEN-.10-.05*abs(math.sin(i*math.pi/6)))))
    S['kette'] = objekt('kette', bm, wm); S['kette'].hide_render = True
    S['auto'] = auto(-2.6, 2.9, MT['blau'], MT['aglas'], MT['gummi'], MT['felge'], MT['lv'], MT['lh'], MT['kz'])
    if schnee:
        for n_, m in MT.items():
            if n_ not in ('wasser','innen','boden','aglas','lichterkette'): schneemat(m)
    # Kamera
    k = H['aussenkamera']; c = bpy.data.cameras.new('k'); c.lens = k['brennweite']; c.sensor_width = k['sensor']; c.clip_end = 2000; o = bpy.data.objects.new('k', c); bpy.context.collection.objects.link(o); o.location = k['ort']; o.rotation_euler = (Vector(k['ziel'])-Vector(k['ort'])).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = o
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); ra = N.new('ShaderNodeValToRGB'); ra.name = 'R'; ra.color_ramp.elements[0].position = .02; ra.color_ramp.elements[1].position = .42; L.new(tc.outputs['Generated'], sx.inputs[0]); L.new(sx.outputs[2], ra.inputs[0])
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6,1.6,6); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.7; no.inputs['Detail'].default_value = 7; L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], no.inputs['Vector'])
    r2 = N.new('ShaderNodeValToRGB'); r2.name = 'W'; r2.color_ramp.elements[0].position = .5; r2.color_ramp.elements[1].position = .72; L.new(no.outputs[0], r2.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'X'; L.new(r2.outputs[0], mx.inputs[0]); L.new(ra.outputs[0], mx.inputs[6]); L.new(mx.outputs[2], N['Background'].inputs[0]); S['nt'] = nt; S['mx'] = mx
    l = bpy.data.lights.new('sonne', 'SUN'); o = bpy.data.objects.new('sonne', l); bpy.context.collection.objects.link(o); S['sonne'] = (l, o)
    return S

def licht(S, jz, li):
    st, fa, un, ob, wst, ev, du = LI[li]; l, o = S['sonne']; hoch = {'sommer':46,'fruehling':38,'herbst':32}.get(jz, 24)
    if li == 'nacht': hoch = 42
    l.energy = st*(1 if hoch > 30 else 1.1); l.color = fa if hoch > 26 or li != 'tag' else (1,.86,.68); l.angle = math.radians(1.2 if li == 'tag' else 12 if li == 'nacht' else 60); o.rotation_euler = (math.radians(90-hoch), 0, math.radians(-38))
    N = S['nt'].nodes; N['R'].color_ramp.elements[0].color = (*un, 1); N['R'].color_ramp.elements[1].color = (*ob, 1); S['nt'].nodes['Background'].inputs[1].default_value = wst
    N['W'].color_ramp.elements[1].color = (.75,.75,.75,1) if li == 'tag' else (.6,.6,.6,1); S['mx'].inputs[7].default_value = {'tag': (.9,.92,.95,1), 'trueb': (.40,.43,.47,1), 'nacht': (.016,.021,.036,1)}[li]
    for m in bpy.data.materials:
        if m.node_tree and 'DUNST' in m.node_tree.nodes: m.node_tree.nodes['DUNST'].inputs[0].default_value = (*du, 1)
    bpy.context.scene.view_settings.exposure = ev

def rechne(pfad, spp, rand=None):
    s = bpy.context.scene; k = H['aussenkamera']; r = s.render; r.engine = 'CYCLES'; r.resolution_x = int(k['breite']*SK); r.resolution_y = int(k['hoehe']*SK); r.resolution_percentage = 100
    c = s.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 3; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 4; c.caustics_reflective = False; c.caustics_refractive = False
    r.use_persistent_data = True; r.use_border = bool(rand); r.use_crop_to_border = bool(rand)
    if rand: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = rand[0], rand[2], 1-rand[3], 1-rand[1]
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.filepath = pfad
    t = time.time(); bpy.ops.render.render(write_still=True); print('FERTIG', os.path.basename(pfad), round(time.time()-t, 1), 's', flush=True)

def bildlage(p):
    from bpy_extras.object_utils import world_to_camera_view as w; q = w(bpy.context.scene, bpy.context.scene.camera, Vector(p)); return q.x, 1-q.y
def rahmen(pts, rl, ro, rr, ru):
    q = [bildlage(p) for p in pts]; k = H['aussenkamera']; W, Hh = int(k['breite']*SK), int(k['hoehe']*SK)
    f = lambda v, n: min(1, max(0, round(v*n)/n)); return (f(min(a for a, _ in q)-rl, W), f(min(b for _, b in q)-ro, Hh), f(max(a for a, _ in q)+rr, W), f(max(b for _, b in q)+ru, Hh))

if __name__ == '__main__':
    raender = {}
    for jz in ZEITEN:
        t0 = time.time(); S = bau(jz); s = bpy.context.scene; s.render.resolution_x = H['aussenkamera']['breite']; s.render.resolution_y = H['aussenkamera']['hoehe']; bpy.context.view_layer.update(); print('Szene', jz, round(time.time()-t0, 1), 's', flush=True)
        def sicht(auto=False, kette=False, raum=None, staerke=0, gedreht=False):
            for o in [S['auto'], *S['auto'].children]: o.hide_render = not auto
            S['auto'].rotation_euler.z = math.pi*gedreht   # andersherum eingeparkt
            S['kette'].hide_render = not kette
            for n, l in S['licht'].items(): l.energy = staerke if n == raum else 0
        ar = rahmen([(x, y, z) for x in (-3.6, -1.6) for y in (1, 4.8) for z in (0, 1.6)], .02, .02, .05, .03)
        kr = rahmen([(-.2, 8.2, 5.9), (-.2, -.2, 5.9), (10.2, -.2, 5.9), (-.2, -.2, 5.2), (10.2, -.2, 5.2)], .02, .03, .02, .03)
        fr = {}; STAERKE = {f['id']: f.get('staerke', 1) for f in H['fensterlicht']}
        for f in H['fensterlicht']:
            q = next(w for w in H['fenster'] if w['id'] == f['fenster']); z = GH*[x['id'] for x in H['stockwerke']].index(q['stock']); e = [{'S': (u, 0), 'N': (u, T), 'W': (0, u), 'O': (B, u)}[q['wand']] for u in (q['von'], q['bis'])]
            fr[f['id']] = rahmen([(a, b, z+c) for a, b in e for c in (q['unten'], q['oben'])], .015, .02, .015, .06 if z == 0 else .03)
        raender = {'auto': ar, 'auto_gedreht': ar, 'kette': kr, **fr}; SK == 1 and json.dump(raender, open(OUT+'raender.json', 'w'))
        for li in LICHTER:
            licht(S, jz, li); p = f'{OUT}{"" if SK == 1 else "entwurf_"}{jz}_{li}'
            if 'basis' in NUR: sicht(); rechne(p+'.png', SPP)
            if 'auto' in NUR: sicht(auto=True); rechne(p+'__auto.png', SPP, ar); sicht(auto=True, gedreht=True); rechne(p+'__auto_gedreht.png', SPP, ar)
            if 'fenster' in NUR and li != 'tag':
                for n in fr: sicht(raum=n, staerke=(75 if li == 'nacht' else 170)*STAERKE.get(n, 1)); rechne(f'{p}__f_{n}.png', SPP*2, fr[n])
            if 'weihnacht' in NUR and jz in ('winter', 'schnee'): sicht(kette=True); rechne(p+'__kette.png', SPP, kr)
