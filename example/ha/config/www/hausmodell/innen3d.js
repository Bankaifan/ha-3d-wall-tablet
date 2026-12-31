/* 3D-Innenansicht: WebGL2 ohne Bibliothek. Zeichnet nur auf Anforderung. */
const RAD = Math.PI / 180, MAXL = 32;
let ZX = 200, ZY = 160; // Raster der Lichtzonen: 5 cm je Zelle, kommt aus den Hausmaßen
const mal = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; };
const norm = v => { const l = Math.hypot(...v) || 1; return v.map(x => x / l); };
const kreuz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const punkt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const FOV = 34;

/** Stockwerk, das die Miniatur zeigt: das nächste in der Liste, bei einem einzigen keines */
export const naechster = (haus, id) => { const l = haus.stockwerke; return l.length < 2 ? null : l[(l.findIndex(s => s.id === id) + 1) % l.length]; };
export const inVieleck = (x, y, p) => { let d = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) d = !d; return d; };

const VS = `#version 300 es
layout(location=0) in vec3 aP; layout(location=1) in float aM; layout(location=2) in vec3 aN; layout(location=3) in vec2 aU;
uniform mat4 uVP; uniform float uSk; out vec3 vP; out vec3 vN; out vec2 vU; flat out int vM;
void main(){ vP=aP*uSk; vN=aN; vU=aU; vM=int(aM+.5); gl_Position=uVP*vec4(vP,1.); }`;
const FS = `#version 300 es
precision highp float; precision highp sampler2DArray; precision highp usampler2D;
in vec3 vP; in vec3 vN; in vec2 vU; flat in int vM; out vec4 aus;
uniform sampler2D uLicht; uniform sampler2DArray uZone; uniform usampler2D uRaum; uniform vec4 uF[32]; uniform vec3 uTag; uniform int uN; uniform vec4 uL[${MAXL}]; uniform vec3 uC[${MAXL}]; uniform int uLage[${MAXL}]; uniform vec3 uS[${MAXL}]; uniform int uWahl; uniform vec3 uAkz; uniform vec2 uHaus;
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float linie(float x,float br){ float w=fwidth(x); float a=abs(fract(x-.5)-.5); return 1.-smoothstep(br,br+w*1.5,a); }
void main(){
  vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n;
  if(vM>=100){ aus=vec4(pow(1.-exp(-uS[vM-100]*1.7),vec3(1./2.2)),1.); return; }
  vec4 f=uF[vM]; vec3 alb=f.rgb; int mu=int(f.a+.5); float al=1.;
  if(mu==1){ float r=floor(vP.y/.16); float x=(vP.x+h(vec2(r,3.))*2.)/1.8; alb*=.86+.24*h(vec2(r,floor(x))); alb*=.97+.06*h(vec2(floor(vP.y*160.),floor(vP.x*5.))); alb*=1.-.35*max(linie(vP.y/.16,.018),linie(x,.0018)); }
  else if(mu==2){ vec2 t=vP.xy/.6; alb*=.95+.09*h(floor(t)); alb*=1.-.28*max(linie(t.x,.006),linie(t.y,.006)); }
  else if(mu==3) alb*=.95+.08*h(floor(vP.xy*140.)+floor(vP.z*140.));
  else if(mu==4) alb*=.93+.12*h(vec2(floor(vP.y*70.),floor(vP.x*2.)));
  else if(mu==6) al=.28;
  float li=texture(uLicht,vU).r; li=li*li*2.5; float ao=.35+.65*min(li*1.15,1.);
  vec3 e=uTag*li; vec2 zo=(vP.xy+n.xy*.09)/uHaus;
  for(int i=0;i<uN;i++){ float z=texture(uZone,vec3(zo,float(uLage[i]))).r; if(z<=.003) continue;
    vec3 d=uL[i].xyz-vP; float q=dot(d,d); d*=inversesqrt(q); float nl=max(dot(n,d)*.8+.2,0.); e+=uC[i]*z*ao*(nl/(.45+q)*uL[i].w+.035); }
  vec3 c=alb*e; 
  if(vP.z<.03&&n.z>.9){ uint r=texelFetch(uRaum,ivec2(clamp(vP.xy/uHaus,0.,.999)*vec2(textureSize(uRaum,0))),0).r; if(r<31u&&((uWahl>>int(r))&1)==1) c=mix(c,uAkz*(.25+.35*li),.55); }
  aus=vec4(pow(1.-exp(-c*1.7),vec3(1./2.2)),al);
}`;

export class Innenansicht {
  /** wirt: Element mit <canvas>; o: {haus, netze: ArrayBuffer, teile, farben, lagen(fn)} */
  constructor(wirt, canvas, o) {
    this.wirt = wirt; this.canvas = canvas; this.o = o; this.haus = o.haus; this.bilder = 0; this.lampen = {}; this.tag = [1, 1, 1]; this.wahl = 0; this.stockwerk = o.haus.stockwerke[0].id; this.weg = [];
    const gl = this.gl = canvas.getContext('webgl2', {antialias: true, alpha: false, powerPreference: 'low-power'});
    if (!gl) throw new Error('kein WebGL2');
    this.kam = this._ziel(this.stockwerk); const M = o.haus.masse; ZX = Math.ceil(M.breite * 20 - 1e-6); ZY = Math.ceil(M.tiefe * 20 - 1e-6); this.weit = Math.max(M.breite / 10, M.tiefe / 8); this.finger = new Map(); this.gezogen = false;
    const an = (z, t, f, p) => { z.addEventListener(t, f, p); this.weg.push(() => z.removeEventListener(t, f, p)); };
    an(wirt, 'pointerdown', e => this._ab(e)); an(wirt, 'pointermove', e => this._zieh(e));
    for (const t of ['pointerup', 'pointercancel']) an(wirt, t, e => this._auf(e));
    an(wirt, 'wheel', e => { e.preventDefault(); this._halt(); this._abstand(this.kam.abstand * Math.exp(e.deltaY * .001)); }, {passive: false});
    an(canvas, 'webglcontextlost', e => { e.preventDefault(); if (!this.zu) o.verloren?.(); });
    this.beob = new ResizeObserver(() => this._groesse()); this.beob.observe(wirt);
    this._programm(); this._geometrie();
  }
  _ziel(n) { const k = this.haus.kameraziele[n]; return {ziel: [...k.ziel], dreh: k.dreh, neig: k.neig, abstand: k.abstand}; }
  _programm() {
    const gl = this.gl, s = (t, q) => { const x = gl.createShader(t); gl.shaderSource(x, q); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(x)); return x; };
    const p = this.prog = gl.createProgram(), v = s(gl.VERTEX_SHADER, VS), f = s(gl.FRAGMENT_SHADER, FS);
    gl.attachShader(p, v); gl.attachShader(p, f); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(gl.getProgramInfoLog(p));
    gl.deleteShader(v); gl.deleteShader(f); this.u = {};
    for (const n of ['uVP', 'uSk', 'uLicht', 'uZone', 'uRaum', 'uF', 'uTag', 'uN', 'uL', 'uC', 'uLage', 'uS', 'uWahl', 'uAkz', 'uHaus']) this.u[n] = gl.getUniformLocation(p, n);
    gl.useProgram(p); gl.uniform1i(this.u.uLicht, 0); gl.uniform1i(this.u.uZone, 1); gl.uniform1i(this.u.uRaum, 2); gl.uniform2f(this.u.uHaus, ZX / 20, ZY / 20);
    const F = new Float32Array(128); this.o.farben.forEach((c, i) => { for (let k = 0; k < 3; k++) F[i * 4 + k] = (c[k] / 255) ** 2.2; F[i * 4 + 3] = c[3]; }); gl.uniform4fv(this.u.uF, F);
    gl.uniform3fv(this.u.uAkz, this.o.akzent.map(x => (x / 255) ** 2.2)); gl.enable(gl.DEPTH_TEST); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
  }
  _geometrie() {
    const gl = this.gl; this.st = {}; this.puffer = []; this.texturen = [];
    const puf = (ziel, d) => { const b = gl.createBuffer(); gl.bindBuffer(ziel, b); gl.bufferData(ziel, d, gl.STATIC_DRAW); this.puffer.push(b); return b; };
    const tex = (ziel, filter) => { const t = gl.createTexture(); this.texturen.push(t); gl.bindTexture(ziel, t); for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(ziel, w, gl.CLAMP_TO_EDGE); gl.texParameteri(ziel, gl.TEXTURE_MIN_FILTER, filter); gl.texParameteri(ziel, gl.TEXTURE_MAG_FILTER, filter); return t; };
    for (const {id} of this.haus.stockwerke) {
      const T = this.o.teile, v = T['netz_' + id], s = this.st[id] = {n: v.anzahl, glas: v.glas};
      s.vao = gl.createVertexArray(); gl.bindVertexArray(s.vao); puf(gl.ARRAY_BUFFER, new Uint8Array(this.o.netze, v.ab, v.laenge)); const ix = T['index_' + id]; puf(gl.ELEMENT_ARRAY_BUFFER, new Uint8Array(this.o.netze, ix.ab, ix.laenge));
      gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.SHORT, false, 16, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 1, gl.UNSIGNED_BYTE, false, 16, 6);
      gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 3, gl.BYTE, true, 16, 8); gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 2, gl.UNSIGNED_SHORT, true, 16, 12);
      s.lampen = this.haus.lampen.filter(l => this.haus.raeume.find(r => r.id === l.raum)?.stock === id);
      s.licht = tex(gl.TEXTURE_2D, gl.LINEAR); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 1, 1, 0, gl.RED, gl.UNSIGNED_BYTE, new Uint8Array([160]));
      const l = T['licht_' + id];
      createImageBitmap(new Blob([new Uint8Array(this.o.netze, l.ab, l.laenge)], {type: l.typ}), {colorSpaceConversion: 'none'}).then(b => { if (!this.zu) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, s.licht); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, b); s.fertig = true; this.anfordern(); } b.close(); }).catch(() => { });
      const {masken, raeume, lagen} = this._zonen(id, s.lampen); s.lagen = lagen; gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
      s.zone = tex(gl.TEXTURE_2D_ARRAY, gl.LINEAR); gl.texImage3D(gl.TEXTURE_2D_ARRAY, 0, gl.R8, ZX, ZY, masken.length, 0, gl.RED, gl.UNSIGNED_BYTE, null); masken.forEach((m, i) => gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, ZX, ZY, 1, gl.RED, gl.UNSIGNED_BYTE, m));
      s.raum = tex(gl.TEXTURE_2D, gl.NEAREST); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8UI, ZX, ZY, 0, gl.RED_INTEGER, gl.UNSIGNED_BYTE, raeume);
      this._leuchten(s, puf);
    }
    gl.bindVertexArray(null);
  }
  /** Lichtzonen als Raster (5 cm). Wo die Zone an einer Öffnung endet, läuft das Licht weich aus; an Wänden bleibt es voll. */
  _zonen(stock, lampen) {
    const H = this.haus, zu = new Uint8Array(ZX * ZY), g = .05, wand = (x0, y0, x1, y1, w) => { for (let j = Math.max(0, Math.floor(y0 / g + .5)); j < Math.min(ZY, Math.ceil(y1 / g - .5)); j++) for (let i = Math.max(0, Math.floor(x0 / g + .5)); i < Math.min(ZX, Math.ceil(x1 / g - .5)); i++) zu[j * ZX + i] = w; };
    const {breite: B, tiefe: T, aussenwand: A, innenwand: I} = H.masse;
    for (const w of H.waende[stock]) { const [a, b] = [w.von, w.bis], d = I / 2 + .02; wand(Math.min(a[0], b[0]) - (a[0] === b[0] ? d : 0), Math.min(a[1], b[1]) - (a[1] === b[1] ? d : 0), Math.max(a[0], b[0]) + (a[0] === b[0] ? d : 0), Math.max(a[1], b[1]) + (a[1] === b[1] ? d : 0), 1); }
    for (const t of H.tueren) if (t.stock === stock && t.art !== 'haustuer') { const q = +t.wand.slice(1), d = I / 2 + .03; t.wand[0] === 'x' ? wand(q - d, t.von, q + d, t.bis, 0) : wand(t.von, q - d, t.bis, q + d, 0); }
    wand(0, 0, B, A, 1); wand(0, T - A, B, T, 1); wand(0, 0, A, T, 1); wand(B - A, 0, B, T, 1);
    const namen = [...new Set(lampen.map(l => H.raeume.find(r => r.id === l.raum).lichtzone))], RAND = 18;
    const masken = namen.map(z => {
      const drin = new Uint8Array(ZX * ZY); for (const [x0, y0, x1, y1] of H.lichtzonen[z] || []) for (let j = 0; j < ZY; j++) for (let i = 0; i < ZX; i++) { const x = (i + .5) * g, y = (j + .5) * g; if (x > x0 && x < x1 && y > y0 && y < y1) drin[j * ZX + i] = 1; }
      const ab = new Uint8Array(ZX * ZY).fill(255); let rand = []; for (let k = 0; k < drin.length; k++) if (!drin[k] && !zu[k]) { ab[k] = 0; rand.push(k); }
      for (let s = 1; s <= RAND && rand.length; s++) { const neu = []; for (const k of rand) { const i = k % ZX, j = k / ZX | 0; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = i + a, y = j + b, q = y * ZX + x; if (x >= 0 && y >= 0 && x < ZX && y < ZY && !zu[q] && ab[q] === 255) { ab[q] = s; neu.push(q); } } } rand = neu; }
      const m = new Uint8Array(ZX * ZY); for (let k = 0; k < m.length; k++) if (drin[k] && !zu[k]) { const t = Math.min(1, ab[k] / RAND); m[k] = 255 * t * t * (3 - 2 * t); }
      const r = m.slice(); for (let j = 1; j < ZY - 1; j++) for (let i = 1; i < ZX - 1; i++) { const k = j * ZX + i; if (zu[k]) r[k] = Math.max(m[k - 1], m[k + 1], m[k - ZX], m[k + ZX]); } // eine Zelle in die Wand hinein, sonst dunkle Kanten
      return r;
    });
    const raeume = new Uint8Array(ZX * ZY).fill(255); H.raeume.forEach((r, n) => { if (r.stock === stock) for (let j = 0; j < ZY; j++) for (let i = 0; i < ZX; i++) if (inVieleck((i + .5) * g, (j + .5) * g, r.flaeche)) raeume[j * ZX + i] = n; });
    return {masken: masken.length ? masken : [new Uint8Array(ZX * ZY)], raeume, lagen: Object.fromEntries(lampen.map(l => [l.entitaet, namen.indexOf(H.raeume.find(r => r.id === l.raum).lichtzone)]))};
  }
  /** Sichtbare Leuchten (nur, was unter dem Schnitt liegt) direkt aus haus.json, damit Verschieben kein Backen braucht */
  _leuchten(s, puf) {
    const gl = this.gl, v = [], ix = [], M = this.o.namen, ecke = (p, n, m) => { v.push(...p, m, ...n, 0, 0); return v.length / 9 - 1; };
    const zyl = (x, y, z0, z1, r0, r1, m) => { const n = 24; for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI, b = (i + 1) / n * 2 * Math.PI, P = (w, r, z) => [x + Math.cos(w) * r, y + Math.sin(w) * r, z], N = w => [Math.cos(w), Math.sin(w), 0]; const k = [ecke(P(a, r0, z0), N(a), m), ecke(P(b, r0, z0), N(b), m), ecke(P(b, r1, z1), N(b), m), ecke(P(a, r1, z1), N(a), m)]; ix.push(k[0], k[1], k[2], k[0], k[2], k[3]); const d = [ecke([x, y, z1], [0, 0, 1], m), ecke(P(a, r1, z1), [0, 0, 1], m), ecke(P(b, r1, z1), [0, 0, 1], m)]; ix.push(...d); } };
    s.lampen.forEach((l, i) => { for (const [x, y, z] of l.positionen) { if (l.art === 'steh') { zyl(x, y, 0, .02, .15, .15, M.indexOf('schwarz')); zyl(x, y, .02, z - .2, .012, .012, M.indexOf('schwarz')); zyl(x, y, z - .28, z, .19, .14, 100 + i); } }
      if (l.art === 'band') l.positionen.slice(1).forEach((b, k) => { const a = l.positionen[k], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / .1)); for (let q = 0; q <= n; q++) { const m = j => a[j] + (b[j] - a[j]) * q / n; zyl(m(0), m(1), m(2), m(2) + .03, .035, .035, 100 + i); } }); });
    s.leuchtN = ix.length; s.lVao = gl.createVertexArray(); gl.bindVertexArray(s.lVao); puf(gl.ARRAY_BUFFER, new Float32Array(v)); puf(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(ix)); [[0, 3, 0], [1, 1, 12], [2, 3, 16], [3, 2, 28]].forEach(([l, n, o]) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, 36, o); });
  }

  // ---- von aussen ----
  setzeLampen(z) { const s = JSON.stringify(z); if (s !== this._ls) { this._ls = s; this.lampen = z; this.anfordern(); } }
  setzeTag(t) { const f = {tag: [1, .97, .92], trueb: [.62, .66, .7], nacht: [.13, .155, .22]}[t]; if (f !== this.tag && String(f) !== String(this.tag)) { this.tag = f; this.anfordern(); } }
  setzeWahl(ids) { const w = this.haus.raeume.reduce((a, r, i) => ids.includes(r.id) ? a | 1 << i : a, 0); if (w !== this.wahl) { this.wahl = w; this.anfordern(); } }
  fahre(n) {
    const z = this._ziel(n), st = this.haus.kameraziele[n].stock; this.heim = n; if (st !== this.stockwerk) { this.stockwerk = st; this.kam = {...this._ziel(st), abstand: z.abstand * 1.12, neig: z.neig + 6}; }
    const a = this.kam; let d = ((z.dreh - a.dreh) % 360 + 540) % 360 - 180; this._fahrt = {a: {...a, ziel: [...a.ziel]}, z: {...z, dreh: a.dreh + d}, seit: null, dauer: matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : 850}; this.anfordern();
  }
  zurueck() { this.fahre(this.stockwerk); }
  /** Raum unter einem Punkt (CSS-Pixel relativ zum Wirt) */
  raumBei(x, y) {
    const {auge, r, o, v} = this._blick(this.kam), t = Math.tan(FOV * RAD / 2), a = this.b / this.h, sx = (x / this.b * 2 - 1) * t * a, sy = (1 - y / this.h * 2) * t, d = [0, 1, 2].map(i => v[i] + r[i] * sx + o[i] * sy); if (d[2] >= -1e-4) return null;
    const k = -auge[2] / d[2], px = auge[0] + d[0] * k, py = auge[1] + d[1] * k; return this.haus.raeume.find(q => q.stock === this.stockwerk && inVieleck(px, py, q.flaeche)) || null;
  }
  projiziere(p) { const c = this.vp; if (!c) return null; const w = c[3] * p[0] + c[7] * p[1] + c[11] * p[2] + c[15]; if (w <= .01) return null; return [(1 + (c[0] * p[0] + c[4] * p[1] + c[8] * p[2] + c[12]) / w) / 2 * this.b, (1 - (c[1] * p[0] + c[5] * p[1] + c[9] * p[2] + c[13]) / w) / 2 * this.h]; }
  anfordern() { if (!this.zu && !this._raf) this._raf = requestAnimationFrame(t => { this._raf = 0; this._bild(t); }); }
  zerstoere() {
    if (this.zu) return; this.zu = true; cancelAnimationFrame(this._raf); this._raf = 0; this.beob.disconnect(); this.weg.forEach(f => f()); this.weg = []; const gl = this.gl;
    this.puffer.forEach(b => gl.deleteBuffer(b)); this.texturen.forEach(t => gl.deleteTexture(t)); for (const s of Object.values(this.st)) { gl.deleteVertexArray(s.vao); gl.deleteVertexArray(s.lVao); } gl.deleteProgram(this.prog); gl.getExtension('WEBGL_lose_context')?.loseContext(); this.canvas.width = this.canvas.height = 1;
  }

  // ---- Finger ----
  _halt() { this._fahrt = null; }
  _abstand(a) { this.kam.abstand = Math.min(20 * Math.max(1, this.weit), Math.max(3, a)); this.anfordern(); }
  _ab(e) { if (this.finger.size === 0) this.gezogen = false; this.finger.set(e.pointerId, {x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY}); if (this.finger.size === 2) { this.gezogen = true; this._halt(); this.weite = this._spanne(); this.start = this.kam.abstand; } }
  _spanne() { const [a, b] = [...this.finger.values()]; return Math.hypot(a.x - b.x, a.y - b.y) || 1; }
  _zieh(e) {
    const f = this.finger.get(e.pointerId); if (!f) return; const dx = e.clientX - f.x, dy = e.clientY - f.y;
    if (!this.gezogen) { if (Math.hypot(e.clientX - f.x0, e.clientY - f.y0) <= 8) return; this.gezogen = true; this._halt(); try { this.wirt.setPointerCapture(e.pointerId); } catch { } }
    f.x = e.clientX; f.y = e.clientY;
    if (this.finger.size === 1) { this.kam.dreh -= dx * .32; this.kam.neig = Math.min(86, Math.max(18, this.kam.neig + dy * .22)); this.anfordern(); } else if (this.finger.size === 2) this._abstand(this.start * this.weite / this._spanne());
  }
  _auf(e) { this.finger.delete(e.pointerId); if (this.finger.size === 1) { const f = [...this.finger.values()][0]; f.x0 = f.x; f.y0 = f.y; } }

  // ---- Zeichnen ----
  _groesse() { const b = this.wirt.clientWidth, h = this.wirt.clientHeight; if (!b || !h) return; this.b = b; this.h = h; const d = Math.min(window.devicePixelRatio || 1, 1.5); this.d = d; this.canvas.width = Math.round(b * d); this.canvas.height = Math.round(h * d); this.anfordern(); }
  _blick(k) { const n = k.neig * RAD, d = k.dreh * RAD, auge = [k.ziel[0] + Math.sin(d) * Math.cos(n) * k.abstand, k.ziel[1] - Math.cos(d) * Math.cos(n) * k.abstand, k.ziel[2] + Math.sin(n) * k.abstand], v = norm(k.ziel.map((x, i) => x - auge[i])), r = norm(kreuz(v, [0, 0, 1])), o = kreuz(r, v); return {auge, v, r, o}; }
  _vp(k, a) { const {auge: e, v, r, o} = this._blick(k), f = 1 / Math.tan(FOV * RAD / 2), n = .3, w = 60 * Math.max(1, this.weit); return mal(new Float32Array([f / a, 0, 0, 0, 0, f, 0, 0, 0, 0, (w + n) / (n - w), -1, 0, 0, 2 * w * n / (n - w), 0]), new Float32Array([r[0], o[0], -v[0], 0, r[1], o[1], -v[1], 0, r[2], o[2], -v[2], 0, -punkt(r, e), -punkt(o, e), punkt(v, e), 1])); }
  _bild(t) {
    if (!this.b || this.zu || this.gl.isContextLost()) return; const F = this._fahrt;
    if (F) { F.seit ??= t; const u = Math.min(1, (t - F.seit) / F.dauer), q = u < .5 ? 4 * u ** 3 : 1 - (2 - 2 * u) ** 3 / 2, m = (a, b) => a + (b - a) * q; this.kam = {ziel: F.a.ziel.map((x, i) => m(x, F.z.ziel[i])), dreh: m(F.a.dreh, F.z.dreh), neig: m(F.a.neig, F.z.neig), abstand: m(F.a.abstand, F.z.abstand)}; if (u >= 1) this._fahrt = null; else this.anfordern(); }
    const gl = this.gl, W = this.canvas.width, H = this.canvas.height, h = this.o.grund.map(x => x / 255); this.bilder++;
    gl.viewport(0, 0, W, H); gl.disable(gl.SCISSOR_TEST); gl.clearColor(...h, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); this.vp = this._vp(this.kam, this.b / this.h); this._stock(this.stockwerk, this.vp);
    const a = naechster(this.haus, this.stockwerk); if (!a) { this.o.lage?.(this); return; }
    const m = this.o.mini, x = Math.round((this.b - m.rechts - m.breite) * this.d), y = Math.round((this.h - m.oben - m.hoehe) * this.d), mb = Math.round(m.breite * this.d), mh = Math.round(m.hoehe * this.d), g = this.o.flaeche.map(q => q / 255);
    gl.viewport(x, y, mb, mh); gl.enable(gl.SCISSOR_TEST); gl.scissor(x, y, mb, mh); gl.clearColor(...g, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); this._stock(a.id, this._vp({ziel: [this.haus.masse.breite / 2, this.haus.masse.tiefe / 2 - .1, .3], dreh: this.haus.kameraziele[a.id].dreh, neig: 54, abstand: 17.6 * this.weit}, mb / mh), true);
    this.o.lage?.(this);
  }
  _stock(id, vp, mini) {
    const gl = this.gl, s = this.st[id], u = this.u, L = [], C = [], Z = [], S = new Float32Array(MAXL * 3);
    s.lampen.forEach((l, i) => { const z = this.lampen[l.entitaet], f = z?.an ? z.farbe.map(c => (c / 255) ** 2.2) : null; if (i < MAXL) S.set(f ? f.map(c => .35 + c * 2.2 * z.hell) : [.16, .16, .15], i * 3); if (f) for (const p of l.positionen) if (Z.length < MAXL) { const st = (l.art === 'band' ? .55 : l.art === 'decke' ? 2.6 : 1.5) * (.12 + .88 * z.hell) / Math.sqrt(l.positionen.length); L.push(...p, 2.2); C.push(...f.map(c => c * st)); Z.push(s.lagen[l.entitaet]); } });
    gl.uniformMatrix4fv(u.uVP, false, vp); gl.uniform3fv(u.uTag, this.tag); gl.uniform1i(u.uN, Z.length); if (Z.length) { gl.uniform4fv(u.uL, L); gl.uniform3fv(u.uC, C); gl.uniform1iv(u.uLage, Z); } gl.uniform3fv(u.uS, S); gl.uniform1i(u.uWahl, mini ? 0 : this.wahl);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, s.licht); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D_ARRAY, s.zone); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, s.raum);
    if (s.leuchtN) { gl.uniform1f(u.uSk, 1); gl.bindVertexArray(s.lVao); gl.drawElements(gl.TRIANGLES, s.leuchtN, gl.UNSIGNED_SHORT, 0); }
    gl.uniform1f(u.uSk, 1 / 1000); gl.bindVertexArray(s.vao); gl.drawElements(gl.TRIANGLES, s.glas, gl.UNSIGNED_INT, 0); gl.enable(gl.BLEND); gl.depthMask(false); gl.drawElements(gl.TRIANGLES, s.n - s.glas, gl.UNSIGNED_INT, s.glas * 4); gl.depthMask(true); gl.disable(gl.BLEND);
  }
}

/** Schiebt sich überdeckende Kästen auseinander. k: [{x,y,b,h,fest?}] (Mittelpunkte), g: {x0,y0,x1,y1} */
export function entzerre(k, g, luft = 4) {
  for (let r = 0; r < 60; r++) {
    let ruhe = true;
    for (let i = 0; i < k.length; i++) for (let j = i + 1; j < k.length; j++) {
      const a = k[i], b = k[j]; if (a.fest && b.fest) continue; const dx = b.x - a.x, dy = b.y - a.y, ox = (a.b + b.b) / 2 + luft - Math.abs(dx), oy = (a.h + b.h) / 2 + luft - Math.abs(dy); if (ox <= .5 || oy <= .5) continue; ruhe = false;
      const wa = a.fest ? 0 : b.fest ? 1 : (a.leicht ? 1 : .25) / ((a.leicht ? 1 : .25) + (b.leicht ? 1 : .25)), quer = ox < oy, s = (quer ? dx : dy) < 0 ? -1 : 1, w = (quer ? ox : oy) * s; if (quer) { a.x -= w * wa; b.x += w * (1 - wa); } else { a.y -= w * wa; b.y += w * (1 - wa); }
    }
    for (const a of k) if (!a.fest) { const x = Math.min(g.x1 - a.b / 2, Math.max(g.x0 + a.b / 2, a.x)), y = Math.min(g.y1 - a.h / 2, Math.max(g.y0 + a.h / 2, a.y)); if (Math.abs(x - a.x) + Math.abs(y - a.y) > .5) ruhe = false; a.x = x; a.y = y; }
    if (ruhe) break;
  }
  return k;
}
