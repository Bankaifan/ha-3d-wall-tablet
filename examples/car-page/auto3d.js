/* Drehbares Auto (WebGL2, ohne Bibliothek). Netz und Bilder aus auto_packen.py; Türen, Fenster und Klappen bewegen sich nach setze().
 * Einheiten: Meter, y nach oben, Front nach -z, linke Seite x < 0. */
const RAD = Math.PI / 180, K = 512, GRUPPEN = 31, klemm = (x, a, b) => Math.min(b, Math.max(a, x)), sanft = (t) => t * t * (3 - 2 * t);
const KOPF = '#version 300 es\nprecision highp float; precision highp int; precision highp sampler2DArray;\n';
/* Studio: dunkler Raum mit großer Decke und zwei Lichtbändern, das spiegelt sich im Lack */
const STUDIO = `float band(float x, float a, float b, float w) { return smoothstep(a - w, a + w, x) * (1. - smoothstep(b - w, b + w, x)); }
vec3 studio(vec3 d, float r) { float w = .03 + r * .55; vec3 c = mix(vec3(.028, .031, .036), vec3(.17, .185, .21), smoothstep(-.25 - r, .5 + r, d.y));
  vec2 q = d.y > .02 ? d.xz / d.y : vec2(99.); float decke = band(q.x, -1.05, 1.05, w * 2.) * band(q.y, -2.6, 2.6, w * 2.) * smoothstep(.0, .25, d.y);
  c += vec3(1.02, 1.05, 1.1) * decke * mix(1.5, .75, r); c += vec3(.95, 1., 1.08) * band(d.y, .16, .34, w * .6) * (.35 + .65 * abs(d.x)) * mix(.75, .3, r); return c * (1. - .4 * smoothstep(.0, -.4, d.y)); }
vec3 ton(vec3 x) { x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); return pow(clamp(x, 0., 1.), vec3(1. / 2.2)); }
float korn(vec2 c) { return (fract(52.9829189 * fract(dot(c, vec2(.06711056, .00583715)))) - .5) / 255.; }\n`;
const NETZ = [KOPF + `layout(location=0) in vec3 p; layout(location=1) in uint m; layout(location=2) in uint g; layout(location=3) in vec2 n; layout(location=4) in vec2 a; layout(location=5) in vec2 b;
uniform mat4 VP, T; uniform vec3 u0, u1; out vec3 w, nn; out vec2 va, vb; flat out int mi, gi;
void main() { vec4 q = T * vec4(u0 + p * (u1 - u0), 1.); vec3 e = vec3(n.x, 1. - abs(n.x) - abs(n.y), n.y); if (e.y < 0.) e.xz = (1. - abs(e.zx)) * vec2(e.x >= 0. ? 1. : -1., e.z >= 0. ? 1. : -1.);
  w = q.xyz; nn = mat3(T) * e; va = a; vb = b; mi = int(m); gi = int(g); gl_Position = VP * q; }`,
KOPF + STUDIO + `in vec3 w, nn; in vec2 va, vb; flat in int mi, gi; uniform sampler2DArray farbe, orm; uniform sampler2D mat; uniform vec3 auge; uniform vec4 glut[${GRUPPEN}]; uniform float da; uniform vec4 rad; out vec4 o;
void main() { vec4 A = texelFetch(mat, ivec2(0, mi), 0), B = texelFetch(mat, ivec2(1, mi), 0), C = texelFetch(mat, ivec2(2, mi), 0); int art = int(B.z + .5); vec3 v = normalize(auge - w), n = normalize(nn); if (dot(n, v) < 0.) n = -n;
  vec3 bc = A.rgb, t = vec3(1.); if (B.w > -.5) { t = texture(farbe, vec3(va * C.x, B.w)).rgb; if (art != 4) bc *= t; }
  float me = B.x, ra = B.y, ao = 1.; if (C.y > -.5) { vec3 q = texture(orm, vec3(va, C.y)).rgb; ra *= q.g; me *= q.b; } if (C.z > -.5) ao = texture(orm, vec3(C.w > .5 ? vb : va, C.z)).r;
  vec4 g = glut[gi]; if (gi > 12 && gi < 17) g.a *= 1. - smoothstep(rad.w * 1.02, rad.w * 1.07, length(w.yz - vec2(rad.x, w.z < 0. ? rad.y : rad.z)));
  if (gi == 19 || gi == 20) g.a *= .55 + .45 * smoothstep(-.2, .6, sin(w.y * 150.)); if (art == 4) { o = vec4(ton(t * (g.rgb * g.a + .035) + studio(reflect(-v, n), .2) * .06), 1.) * da; return; }
  ra = clamp(ra, .04, 1.); float nv = max(dot(n, v), .001), boden = mix(.55, 1., smoothstep(.0, .55, w.y)); vec3 f0 = mix(vec3(.04), bc, me), F = f0 + (max(vec3(1. - ra), f0) - f0) * pow(1. - nv, 5.);
  vec3 hell = mix(vec3(.16, .165, .18), vec3(.86, .9, .97), n.y * .5 + .5) * boden + vec3(.42, .41, .39) * max(dot(n, normalize(vec3(-.55, .62, -.56))), 0.);
  vec3 r = reflect(-v, n), c = bc * (1. - me) * hell * ao + studio(r, ra) * F * mix(ao, 1., .3) * boden;
  if (art == 1) { float k = .04 + .96 * pow(1. - nv, 5.); c = c * (1. - k) + studio(r, .0) * k * mix(.6, 1., ao); }
  c += g.rgb * g.a * (art == 2 ? 0. : 1.) * (bc * 1.6 + .10);
  if (art == 2 || art == 3) { float k = .04 + .96 * pow(1. - nv, 5.), d = art == 2 ? .60 : .18; vec3 s = studio(r, .0) * k + (art == 2 ? g.rgb * g.a * .35 : vec3(0.)); o = vec4(ton(s), clamp(d + k * (1. - d) + (art == 2 ? g.a * .12 : 0.), 0., 1.)); o.rgb *= max(o.a, .55); o *= da; return; }
  o = vec4(ton(c) + korn(gl_FragCoord.xy), 1.) * da; }`];
/* Boden: weicher Schatten unter dem Auto, davor das Licht der Scheinwerfer */
const BODEN = [KOPF + `uniform mat4 VP; out vec2 q; void main() { vec2 e = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.; q = e * 9.; gl_Position = VP * vec4(q.x, 0., q.y, 1.); }`,
KOPF + STUDIO + `in vec2 q; uniform vec4 vorn; uniform float da; out vec4 o; float k(vec2 p, vec2 h, float r, float w) { vec2 d = abs(p) - h + r; return 1. - smoothstep(-w, w, length(max(d, 0.)) + min(max(d.x, d.y), 0.) - r); }
void main() { float s = max(.93 * k(q, vec2(.86, 2.2), .45, .34), .5 * k(q, vec2(1., 2.35), .8, 1.1)), l = 1. - smoothstep(1.2, 7.5, length(q * vec2(1.15, .85))); vec3 c = vec3(.105, .118, .135) * l * l;
  float z = -q.y - 2.25, kegel = 0.; for (int i = -1; i < 2; i += 2) { float x = q.x - float(i) * .62; kegel += exp(-x * x / (.10 + .11 * max(z, 0.) * max(z, 0.) * .55 + .12 * max(z, 0.))) * smoothstep(-.05, .5, z) * exp(-max(z, 0.) * .62); }
  c += vorn.rgb * vorn.a * kegel * .55; o = vec4(ton(c * (1. - s)) + korn(gl_FragCoord.xy), 1.) * clamp(l * 1.25 + kegel * vorn.a, 0., 1.) * da; }`];

const mal = (a, b) => { const r = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) r[i * 4 + j] += a[k * 4 + j] * b[i * 4 + k]; return r; };
function lage(zu, auf, t) {
  let [ax, ay, az, aw] = auf.slice(3), c = 0; const z = zu.slice(3); c = z[0] * ax + z[1] * ay + z[2] * az + z[3] * aw; if (c < 0) { ax = -ax; ay = -ay; az = -az; aw = -aw; c = -c; }
  const w = Math.acos(Math.min(1, c)), s = Math.sin(w), a = s > 1e-4 ? Math.sin((1 - t) * w) / s : 1 - t, b = s > 1e-4 ? Math.sin(t * w) / s : t, x = z[0] * a + ax * b, y = z[1] * a + ay * b, q = z[2] * a + az * b, r = z[3] * a + aw * b, p = [0, 1, 2].map((i) => zu[i] + (auf[i] - zu[i]) * t);
  return new Float32Array([1 - 2 * (y * y + q * q), 2 * (x * y + q * r), 2 * (x * q - y * r), 0, 2 * (x * y - q * r), 1 - 2 * (x * x + q * q), 2 * (y * q + x * r), 0, 2 * (x * q + y * r), 2 * (y * q - x * r), 1 - 2 * (x * x + y * y), 0, ...p, 1]);
}
async function leseNetz(blob) {
  const b = new Uint8Array(await new Response(blob.stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()), nk = new DataView(b.buffer).getUint32(0), k = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + nk))), E = k.ecken, I = k.idx, p = new Uint8Array(E * 20), idx = new Uint32Array(I);
  for (let s = 0, i = 4 + nk; s < 20; s++) for (let e = 0; e < E; e++) p[e * 20 + s] = b[i++];
  const o = 4 + nk + E * 20; let l = 0; for (let i = 0; i < I; i++) { const z = (b[o + i] | b[o + I + i] << 8 | b[o + 2 * I + i] << 16 | b[o + 3 * I + i] << 24) >>> 0; l += (z >>> 1) ^ -(z & 1); idx[i] = l; }
  return { ...k, puffer: p, index: idx };
}

/* zustand: { offen: { vl: 0…1, … }, kabel, licht: 0…1, bremse, blinkL, blinkR, glut: { 7: [r, g, b, stärke] } } */
export class Auto3D {
  constructor(cv, { lade, versatz = 0 }) {
    this._cv = cv; this._lade = lade; this._versatz = versatz; this._ist = {}; this._soll = {}; this._z = { glut: {} }; this._finger = new Map(); this._ab = new AbortController(); this.beiKamera = null;
    this.kam = { drehung: -38, neigung: 16, abstand: 11 }; const h = (n, f) => cv.addEventListener(n, f, { signal: this._ab.signal, passive: false }); cv.style.touchAction = 'none';
    h('pointerdown', (e) => { if (e.pointerType === 'mouse' && e.button) return; try { cv.setPointerCapture(e.pointerId); } catch { /* Zeiger schon weg */ } this._flug = null; this._finger.set(e.pointerId, [e.clientX, e.clientY]); });
    h('pointermove', (e) => this._zieh(e)); for (const n of ['pointerup', 'pointercancel']) h(n, (e) => this._finger.delete(e.pointerId));
    h('wheel', (e) => { e.preventDefault(); this._flug = null; this._zoom(Math.exp(e.deltaY * 0.0012)); this._neu(); });
    h('webglcontextlost', (e) => { e.preventDefault(); this._weg = true; cancelAnimationFrame(this._bild); this._bild = 0; }); h('webglcontextrestored', () => { this._weg = false; this._gpu().catch((x) => console.warn('auto3d', x)); });
    this._groesse = new ResizeObserver(() => this._neu()); this._groesse.observe(cv); this.bereit = this._start(); this.bereit.catch(() => {});
  }
  async _start() {
    const gl = this._gl = this._cv.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true, powerPreference: 'low-power' }); if (!gl || gl.isContextLost()) throw new Error('WebGL2 nicht verfügbar');
    const [n, f, o] = await Promise.all(['auto_netz', 'auto_farbe', 'auto_orm'].map((x) => this._lade(x))); this._netz = await leseNetz(n); this._roh = [f, o]; if (!this._zu) await this._gpu();
  }
  async _gpu() {
    const gl = this._gl, N = this._netz, bilder = await Promise.all(this._roh.map((b) => createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))); if (this._zu || this._weg) { bilder.forEach((b) => b.close()); return; }
    const bau = ([v, f]) => { const p = gl.createProgram(); for (const [t, q] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const s = gl.createShader(t); gl.shaderSource(s, q); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s); } gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
      const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n.replace('[0]', '')] = gl.getUniformLocation(p, n); } return { p, u }; };
    this._p = { netz: bau(NETZ), boden: bau(BODEN) }; this._leer = gl.createVertexArray(); this._vao = gl.createVertexArray(); gl.bindVertexArray(this._vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, N.puffer, gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, N.index, gl.STATIC_DRAW);
    for (let i = 0; i < 6; i++) gl.enableVertexAttribArray(i); gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, true, 20, 0); gl.vertexAttribIPointer(1, 1, gl.UNSIGNED_BYTE, 20, 6); gl.vertexAttribIPointer(2, 1, gl.UNSIGNED_BYTE, 20, 7);
    gl.vertexAttribPointer(3, 2, gl.SHORT, true, 20, 8); gl.vertexAttribPointer(4, 2, gl.HALF_FLOAT, false, 20, 12); gl.vertexAttribPointer(5, 2, gl.HALF_FLOAT, false, 20, 16); gl.bindVertexArray(null);
    const an = gl.getExtension('EXT_texture_filter_anisotropic'); this._t = bilder.map((b, i) => {
      const t = gl.createTexture(), n = Math.round(b.height / K), c = new OffscreenCanvas(K, b.height).getContext('2d', { willReadFrequently: true }); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 10, i ? gl.RGBA8 : gl.SRGB8_ALPHA8, K, K, n);
      c.drawImage(b, 0, 0); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, 0, K, K, n, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(c.getImageData(0, 0, K, n * K).data.buffer)); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); b.close();
      gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); if (an) gl.texParameteri(gl.TEXTURE_2D_ARRAY, an.TEXTURE_MAX_ANISOTROPY_EXT, 4); return t;
    });
    const m = new Float32Array(N.mat.length * 12); N.mat.forEach((z, i) => m.set(z, i * 12)); this._mat = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this._mat); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32F, 3, N.mat.length); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 3, N.mat.length, gl.RGBA, gl.FLOAT, m);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); this._da = true; this._zeichne();
  }
  /* sofort: beim Öffnen der Seite stehen offene Türen schon offen */
  setze(z, sofort = false) {
    this._z = { ...this._z, ...z }; for (const [n, v] of Object.entries(z.offen || {})) { this._soll[n] = v; if (sofort || this._ist[n] === undefined) this._ist[n] = v; } this._neu();
  }
  fliege(ziel, dauer = 1100) { const von = { ...this.kam }; let d = (ziel.drehung - von.drehung) % 360; if (d > 180) d -= 360; if (d < -180) d += 360; this._flug = { von, nach: { ...von, ...ziel, drehung: von.drehung + d }, ab: performance.now(), dauer }; this._neu(); }
  _zieh(e) {
    const f = this._finger.get(e.pointerId); if (!f) return; const r = this._cv.getBoundingClientRect(), s = 1280 / (r.width || 1280), n = [e.clientX, e.clientY];
    if (this._finger.size > 1) { const a = [...this._finger.entries()].find(([i]) => i !== e.pointerId)[1], l = Math.hypot(f[0] - a[0], f[1] - a[1]), m = Math.hypot(n[0] - a[0], n[1] - a[1]); if (l > 5 && m > 5) this._zoom(l / m); } else { this.kam.drehung -= (n[0] - f[0]) * s * 0.35; this.kam.neigung = klemm(this.kam.neigung + (n[1] - f[1]) * s * 0.25, 2, 78); }
    this._finger.set(e.pointerId, n); this._neu();
  }
  _zoom(f) { this.kam.abstand = klemm(this.kam.abstand * f, 5, 15); }
  _neu() { if (!this._bild && this._da && !this._weg && !this._zu) this._bild = requestAnimationFrame((t) => { this._bild = 0; this._zeichne(t); }); }
  _zeichne(t = performance.now()) {
    if (!this._da || this._weg || this._zu) return; const gl = this._gl, cv = this._cv, r = cv.getBoundingClientRect(); if (!r.width) return; let weiter = false; const dt = Math.min(60, t - (this._letzt || t)); this._letzt = t;
    if (this._flug) { const { von, nach, ab, dauer } = this._flug, k = klemm((t - ab) / dauer, 0, 1), s = sanft(k); for (const x of ['drehung', 'neigung', 'abstand']) this.kam[x] = von[x] + (nach[x] - von[x]) * s; if (k < 1) weiter = true; else this._flug = null; }
    for (const [n, v] of Object.entries(this._soll)) if (this._ist[n] !== v) { const d = v - this._ist[n], s = dt / 1300; this._ist[n] = Math.abs(d) <= s ? v : this._ist[n] + Math.sign(d) * s; if (this._ist[n] !== v) weiter = true; }
    const px = Math.min(devicePixelRatio || 1, 2), b = Math.round(r.width * px), h = Math.round(r.height * px); if (cv.width !== b || cv.height !== h) { cv.width = b; cv.height = h; }
    const { drehung, neigung, abstand } = this.kam, a = drehung * RAD, n = neigung * RAD, dir = [Math.sin(a) * Math.cos(n), Math.sin(n), -Math.cos(a) * Math.cos(n)], ziel = [0, .62, 0], auge = dir.map((x, i) => ziel[i] + x * abstand), re = [dir[2], 0, -dir[0]], l = Math.hypot(...re), R = re.map((x) => x / l), U = [dir[1] * R[2] - dir[2] * R[1], dir[2] * R[0] - dir[0] * R[2], dir[0] * R[1] - dir[1] * R[0]];
    const f = 1 / Math.tan(15 * RAD), nah = .5, fern = 40, dot = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2], V = new Float32Array([R[0], U[0], dir[0], 0, R[1], U[1], dir[1], 0, R[2], U[2], dir[2], 0, -dot(R, auge), -dot(U, auge), -dot(dir, auge), 1]);
    const P = new Float32Array([f * h / b, 0, 0, 0, 0, f, 0, 0, -this._versatz / 640, 0, (nah + fern) / (nah - fern), -1, 0, 0, 2 * nah * fern / (nah - fern), 0]), VP = this._vp = mal(P, V), z = this._z, T = [];
    this._netz.teile.forEach((q, i) => { const m = lage(q.zu, q.auf, sanft(klemm(this._ist[q.name] || 0, 0, 1))); T[i] = q.vater < 0 ? m : mal(T[q.vater], m); });
    gl.viewport(0, 0, b, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.disable(gl.CULL_FACE);
    const vorn = [.93, .97, 1, z.licht || 0]; let q = this._p.boden; gl.useProgram(q.p); gl.disable(gl.DEPTH_TEST); gl.uniformMatrix4fv(q.u.VP, false, VP); gl.uniform4fv(q.u.vorn, vorn); gl.uniform1f(q.u.da, 1); gl.bindVertexArray(this._leer); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    const g = new Float32Array(GRUPPEN * 4), s = (i, v) => g.set(v, i * 4); s(0, [...vorn.slice(0, 3), (z.licht || 0) * 3]); s(6, [...vorn.slice(0, 3), (z.licht || 0) * 2]); s(1, [1, .03, .02, (z.licht || 0) * 1.6]); s(2, [1, .03, .02, (z.bremse || 0) * 3]); s(3, [1, .42, .02, (z.blinkL || 0) * 3]); s(4, [1, .42, .02, (z.blinkR || 0) * 3]); for (const [i, v] of Object.entries(z.glut || {})) if (v) s(i, v);
    q = this._p.netz; gl.useProgram(q.p); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.bindVertexArray(this._vao); gl.uniformMatrix4fv(q.u.VP, false, VP); gl.uniform3fv(q.u.u0, this._netz.u0); gl.uniform3fv(q.u.u1, this._netz.u1); gl.uniform3fv(q.u.auge, auge); gl.uniform4fv(q.u.glut, g); gl.uniform4fv(q.u.rad, this._netz.rad); gl.uniform1f(q.u.da, 1);
    [[gl.TEXTURE_2D_ARRAY, this._t[0], q.u.farbe], [gl.TEXTURE_2D_ARRAY, this._t[1], q.u.orm], [gl.TEXTURE_2D, this._mat, q.u.mat]].forEach(([art, tex, u], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(art, tex); gl.uniform1i(u, i); });
    const mitte = (i) => { const m = T[i], x = this._netz.teile[i].name === 'fest' ? [0, 1.2, 0] : [m[12], m[13], m[14]]; return dot(dir, x); }, zug = this._netz.zug.filter(([i]) => this._netz.teile[i].name !== 'kabel' || z.kabel), klar = zug.filter((x) => x[3]).sort((x, y) => mitte(x[0]) - mitte(y[0]));
    const mal_ = ([i, ab, zahl]) => { gl.uniformMatrix4fv(q.u.T, false, T[i]); gl.drawElements(gl.TRIANGLES, zahl, gl.UNSIGNED_INT, ab * 4); }; zug.filter((x) => !x[3]).forEach(mal_); gl.depthMask(false); klar.forEach(mal_); gl.depthMask(true); gl.bindVertexArray(null);
    this.beiKamera?.(); if (weiter) this._neu(); else this._letzt = 0;
  }
  /* Bildpunkt (0…1280, 0…800) eines Orts am Auto; vorn: zeigt die Seite zur Kamera? */
  projiziere([x, y, z]) { const m = this._vp, w = m[3] * x + m[7] * y + m[11] * z + m[15], a = this.kam.drehung * RAD; return { x: ((m[0] * x + m[4] * y + m[8] * z + m[12]) / w + 1) * 640, y: (1 - (m[1] * x + m[5] * y + m[9] * z + m[13]) / w) * 400, vorn: Math.sign(x) * Math.sin(a) > .12 }; }
  schliesse() { this._zu = true; this._ab.abort(); this._groesse.disconnect(); cancelAnimationFrame(this._bild); this._gl?.getExtension('WEBGL_lose_context')?.loseContext(); }
}
