/* Tour 3D de Qiu Agency. WebGL2 sin librerías.
   La casa es geometría real; el color sale de panoramas renderizados en Blender y proyectados sobre ella.
   Metros, x a la derecha, y hacia la vista, z arriba. lon 0 mira a +y y crece hacia la derecha. */
const RAD = Math.PI / 180, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t;
const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2, smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.hypot(a[0], a[1], a[2]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], norm = a => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const fwd = (lon, lat) => [Math.sin(lon * RAD) * Math.cos(lat * RAD), Math.cos(lon * RAD) * Math.cos(lat * RAD), Math.sin(lat * RAD)];

const VS = `#version 300 es
precision highp float;layout(location=0)in vec3 p;layout(location=1)in vec2 u;layout(location=2)in vec4 c;
uniform mat4 VP;uniform vec3 lo,sz;out vec3 P;out vec2 U;out vec3 C;flat out int K;
void main(){P=lo+p*sz;U=u;C=c.rgb;K=int(c.a*255.+.5);gl_Position=VP*vec4(P,1.);}`;
const COMUN = `
uniform sampler2D aD,aN,bD,bN;uniform highp samplerCube zA,zB;uniform vec3 nA,nB;uniform float t,lum,m,cer;
vec2 eq(vec3 d){return vec2(fract(atan(d.x,d.y)/6.28318531+.5),.5-asin(clamp(d.z,-1.,1.))/3.14159265);}
vec3 pan(sampler2D D,sampler2D N,vec3 d){vec2 q=eq(d);return mix(textureLod(D,q,0.).rgb,textureLod(N,q,0.).rgb,lum);}
float dist(highp samplerCube z,vec3 d){vec4 s=texture(z,d);return(s.r+s.g/255.)*64.;}
vec3 hora(vec3 c){float k=4.*lum*(1.-lum);return c*mix(vec3(1.),vec3(1.1,.99,.86),k);}`;
const FS = `#version 300 es
precision highp float;in vec3 P;in vec2 U;in vec3 C;flat in int K;out vec4 o;
uniform sampler2D tD,tN;${COMUN}
uniform float cut,time,H,sel;uniform vec4 cur;uniform vec3 pts[14];uniform int np;uniform vec3 tint;uniform vec3 cam;
float ring(float d,float r,float w){return smoothstep(w,w*.35,abs(d-r));}
void main(){
  if(P.z>cut)discard;
  vec3 g=normalize(cross(dFdx(P),dFdy(P)));vec3 c;
  if(K==2){if(m<.35)discard;float s=.5+.5*abs(dot(g,normalize(vec3(.4,.5,.8))));c=C*s*mix(vec3(1.05,1.02,.95),vec3(.42,.4,.55),lum);}
  else{
    if(K==1&&m>.0){float n=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00583)))),q=max(smoothstep(H-.42,H-.12,cam.z),smoothstep(.5,.9,m));if(n<q)discard;}
    c=mix(texture(tD,U).rgb,texture(tN,U).rgb,lum);
    if(m<.999){
      vec3 a=P-nA,b=P-nB;float la=length(a),lb=length(b);
      float vA=1.-smoothstep(.02,.07,la-dist(zA,a/la)-.018*la-.015),vB=1.-smoothstep(.02,.07,lb-dist(zB,b/lb)-.018*lb-.015);
      vA=max(vA,cer*(1.-step(.5,t)));vB=max(vB,cer*step(.5,t));
      float wA=(1.-t)*vA,wB=t*vB,s=wA+wB;vec3 q=c;if(s>.0001)q=(pan(aD,aN,a/la)*wA+pan(bD,bN,b/lb)*wB)/s;
      q=mix(c,q,smoothstep(0.,.12,s));c=mix(q,c,m);
    }
  }
  c=hora(c);
  float e=smoothstep(.09,0.,cut-P.z)*step(cut,H+2.);c=mix(c,tint,e*.9);
  if(P.z<.09&&P.z>-.3&&abs(g.z)>.8){float f=0.;for(int i=0;i<np;i++){float d=length(P.xy-pts[i].xy),r=.17+.012*sin(time*2.2+float(i));f=max(f,max(ring(d,r,.022),.32*smoothstep(r,r-.02,d))*pts[i].z);}c=mix(c,vec3(1.),f*(1.-m)*.92);}
  if(cur.w>0.){float d=length(P-cur.xyz);c=mix(c,vec3(1.),max(ring(d,cur.w,cur.w*.13),.16*smoothstep(cur.w,cur.w*.9,d))*.95);}
  o=vec4(c,1.);
}`;
const VF = `#version 300 es
out vec2 v;void main(){v=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;gl_Position=vec4(v,1.,1.);}`;
const FF = `#version 300 es
precision highp float;in vec2 v;out vec4 o;${COMUN}
uniform mat3 R;uniform vec2 s,of;uniform vec3 f0,f1;uniform float alto;
void main(){vec3 d=normalize(R*vec3((v-of)*s,1.));vec3 g=mix(f1,f0,smoothstep(-1.,1.,v.y+.25*v.x));
  if(m<.999){float a=step(62.,dist(zA,d)),b=step(62.,dist(zB,d));a=max(a,cer*(1.-step(.5,t)));b=max(b,cer*step(.5,t));float wA=(1.-t)*a+.0005,wB=t*b+.0005*t;vec3 q=(pan(aD,aN,d)*wA+pan(bD,bN,d)*wB)/(wA+wB);g=mix(hora(q),g,max(alto,smoothstep(.3,.9,m)));}
  o=vec4(g,1.);}`;
const VZ = `#version 300 es
precision highp float;layout(location=0)in vec3 p;layout(location=2)in vec4 c;uniform mat4 VP;uniform vec3 lo,sz;out vec3 P;flat out int K;void main(){P=lo+p*sz;K=int(c.a*255.+.5);gl_Position=VP*vec4(P,1.);}`;
const FZ = `#version 300 es
precision highp float;in vec3 P;flat in int K;uniform vec3 n;out vec4 o;void main(){if(K==2)discard;float d=min(length(P-n)/64.,.9999)*255.;o=vec4(floor(d)/255.,fract(d),0.,1.);}`;

function persp(ty, asp, n, f, ox = 0, oy = 0) { const r = new Float32Array(16); r[8] = -ox; r[9] = -oy; r[0] = 1 / (ty * asp); r[5] = 1 / ty; r[10] = (f + n) / (n - f); r[11] = -1; r[14] = 2 * f * n / (n - f); return r; }
function look(p, f, up) { const s = norm(cross(f, up)), u = cross(s, f); return new Float32Array([s[0], u[0], -f[0], 0, s[1], u[1], -f[1], 0, s[2], u[2], -f[2], 0, -dot(s, p), -dot(u, p), dot(f, p), 1]); }
function mul(a, b) { const r = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; r[i * 4 + j] = s; } return r; }
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);

export async function crearTour({ canvas, base, fondo, tinte, onFrame, onNodo, onListo, calm }) {
  const gl = canvas.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'high-performance' });
  if (!gl) throw new Error('webgl2');
  const maxTex = gl.getParameter(gl.MAX_TEXTURE_SIZE), movil = matchMedia('(pointer:coarse)').matches, ahorro = navigator.connection && navigator.connection.saveData;
  const prog = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } gl.linkProgram(p); const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const q = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[q] = gl.getUniformLocation(p, q); } return { p, u }; };
  const G = prog(VS, FS), B = prog(VF, FF), Z = prog(VZ, FZ);
  for (const q of [G, B]) { gl.useProgram(q.p); ['aD', 'aN', 'bD', 'bN', 'zA', 'zB', 'tD', 'tN'].forEach((n, i) => q.u[n] && gl.uniform1i(q.u[n], i)); }

  /* ---------- datos ---------- */
  const [red, crudo] = await Promise.all([fetch(base + '3d/red.json').then(r => r.json()), fetch(base + '3d/maqueta.bin').then(r => { if (!r.ok) throw r.status; return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); })]);
  const dv = new DataView(crudo), nv = dv.getUint32(0, true), ni = dv.getUint32(4, true), nt = dv.getUint32(8, true), lo = [0, 1, 2].map(i => dv.getFloat32(16 + i * 4, true)), hi = [0, 1, 2].map(i => dv.getFloat32(28 + i * 4, true)), sz = sub(hi, lo), by = new Uint8Array(crudo);
  let o = 40; const u16 = () => { const r = new Uint16Array(nv); let a = 0; for (let i = 0; i < nv; i++) { a = (a + by[o + i] + (by[o + nv + i] << 8)) & 65535; r[i] = a; } o += nv * 2; return r; };
  const X = u16(), Y = u16(), Zp = u16(), Ua = u16(), Va = u16(), inter = new ArrayBuffer(nv * 16), i16 = new Uint16Array(inter), i8 = new Uint8Array(inter);
  for (let i = 0; i < nv; i++) { const k = i * 8; i16[k] = X[i]; i16[k + 1] = Y[i]; i16[k + 2] = Zp[i]; i16[k + 4] = Ua[i]; i16[k + 5] = Va[i]; for (let j = 0; j < 4; j++) i8[i * 16 + 12 + j] = by[o + j * nv + i]; }
  const tapa = by.slice(o + 3 * nv, o + 4 * nv); o += nv * 4;
  const I = new Uint32Array(ni); { let a = 0; for (let i = 0; i < ni; i++) { const z = (by[o + i] | by[o + ni + i] << 8 | by[o + 2 * ni + i] << 16 | by[o + 3 * ni + i] << 24) >>> 0; a += z & 1 ? -((z + 1) / 2) : z / 2; I[i] = a; } }
  const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, inter, gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, true, 16, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.UNSIGNED_SHORT, true, 16, 8); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 4, gl.UNSIGNED_BYTE, true, 16, 12);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW);
  // triángulos para el rayo del cursor
  const T = new Float32Array(nt * 3), tt = nt / 3 | 0, techoT = new Uint8Array(tt); for (let i = 0; i < tt; i++) { const a = I[i * 3], b = I[i * 3 + 1], c = I[i * 3 + 2], w = (v, k) => [lo[0] + X[v] / 65535 * sz[0], lo[1] + Y[v] / 65535 * sz[1], lo[2] + Zp[v] / 65535 * sz[2]][k]; for (let k = 0; k < 3; k++) { const q = w(a, k); T[i * 9 + k] = q; T[i * 9 + 3 + k] = w(b, k) - q; T[i * 9 + 6 + k] = w(c, k) - q; } techoT[i] = tapa[a] === 1 ? 1 : 0; }
  function rayo(p, d, sinTecho) {
    let best = 60, id = -1; const [dx, dy, dz] = d, [px, py, pz] = p;
    for (let i = 0, j = 0; i < tt; i++, j += 9) {
      if (sinTecho && techoT[i]) continue;
      const ex = T[j + 3], ey = T[j + 4], ez = T[j + 5], fx = T[j + 6], fy = T[j + 7], fz = T[j + 8], hx = dy * fz - dz * fy, hy = dz * fx - dx * fz, hz = dx * fy - dy * fx, a = ex * hx + ey * hy + ez * hz;
      if (a > -1e-9 && a < 1e-9) continue; const f = 1 / a, sx = px - T[j], sy = py - T[j + 1], sz_ = pz - T[j + 2], u = f * (sx * hx + sy * hy + sz_ * hz); if (u < 0 || u > 1) continue;
      const qx = sy * ez - sz_ * ey, qy = sz_ * ex - sx * ez, qz = sx * ey - sy * ex, v = f * (dx * qx + dy * qy + dz * qz); if (v < 0 || u + v > 1) continue; const t = f * (fx * qx + fy * qy + fz * qz); if (t > .02 && t < best) { best = t; id = i; }
    }
    if (id < 0) return null; const j = id * 9, n = norm(cross([T[j + 3], T[j + 4], T[j + 5]], [T[j + 6], T[j + 7], T[j + 8]])); return { p: [px + dx * best, py + dy * best, pz + dz * best], n, d: best };
  }

  /* ---------- texturas ---------- */
  const tex = src => fetch(src).then(r => { if (!r.ok) throw r.status; return r.blob(); }).then(b => createImageBitmap(b, { colorSpaceConversion: 'none' })).then(im => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE9); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im); return [t, im.width, im]; });
  // las 4K suben por franjas, una por cuadro, para que nada se trabe
  const cuadroSig = () => new Promise(r => requestAnimationFrame(() => r()));
  async function texFranjas(src) {
    const r = await fetch(src); if (!r.ok) throw r.status; const im = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none' }), t = gl.createTexture(), w = im.width, h = im.height, F = 128;
    gl.activeTexture(gl.TEXTURE9); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h); par(0, 1);
    for (let y = 0; y < h; y += F) { const tr = await createImageBitmap(im, 0, y, w, Math.min(F, h - y)); await cuadroSig(); if (tareas.size) while (tareas.size) await cuadroSig(); gl.activeTexture(gl.TEXTURE9); gl.bindTexture(gl.TEXTURE_2D, t); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, gl.RGBA, gl.UNSIGNED_BYTE, tr); tr.close(); }
    im.close(); return t;
  }
  const par = (mip, wrap) => { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap ? gl.REPEAT : gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); };
  const plana = (r, g, b) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE9); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB8, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array([r, g, b])); par(0, 0); return t; };
  const gris = plana(150, 146, 140); let mD = gris, mN = gris, sucio = true, listoAtlas;
  const atlas = l => tex(`${base}3d/maqueta-${l}.webp`).then(([t, , im]) => { par(1, 0); gl.generateMipmap(gl.TEXTURE_2D); im.close(); sucio = true; return t; });
  listoAtlas = atlas('day').then(t => { mD = t; if (mN === gris) mN = t; }); listoAtlas.then(() => atlas('sunset')).then(t => { mN = t; });

  const NOD = red.nod, KEYS = Object.keys(NOD), pos = k => NOD[k].slice(0, 3), vec = Object.fromEntries(KEYS.map(k => [k, {}])); for (const [i, j, d] of red.lk) { vec[KEYS[i]][KEYS[j]] = d; vec[KEYS[j]][KEYS[i]] = d; }
  const via = {}; for (const [i, j, x, y] of red.via || []) via[KEYS[i] + '|' + KEYS[j]] = via[KEYS[j] + '|' + KEYS[i]] = [x, y];
  const cache = {}, zc = {};
  const ent = (k, l) => cache[k + '-' + l] ??= { id: k + '-' + l, t: null, hi: false, usado: 0 };
  function baja(k, l) { const c = ent(k, l); return c.p ??= tex(`${base}pano/${c.id}-s.webp`).then(([t, , im]) => { par(0, 1); im.close(); if (c.hi) gl.deleteTexture(t); else c.t = t; sucio = true; }).catch(e => { c.p = null; throw e; }); }
  function alta(k, l) { const c = ent(k, l); c.usado = performance.now(); if (c.hi || c.q || ahorro || maxTex < 4096) return c.q; return c.q = texFranjas(`${base}pano/${c.id}.webp`).then(t => { if (c.t) gl.deleteTexture(c.t); c.t = t; c.hi = true; c.q = null; sucio = true; podar(); }).catch(() => { c.q = null; }); }
  function podar() { const v = Object.values(cache).filter(c => c.hi && ![S.A, S.B].some(k => c.id === k + '-day' || c.id === k + '-sunset')).sort((a, b) => a.usado - b.usado); while (v.length > (movil ? 0 : 3)) { const c = v.shift(); gl.deleteTexture(c.t); c.t = null; c.hi = false; c.p = null; baja(...c.id.split('-')).catch(() => {}); } }
  const fbo = gl.createFramebuffer(), rb = gl.createRenderbuffer(), ZS = movil ? 384 : 640; gl.bindRenderbuffer(gl.RENDERBUFFER, rb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, ZS, ZS);
  const CARAS = [[[1, 0, 0], [0, -1, 0]], [[-1, 0, 0], [0, -1, 0]], [[0, 1, 0], [0, 0, 1]], [[0, -1, 0], [0, 0, -1]], [[0, 0, 1], [0, -1, 0]], [[0, 0, -1], [0, -1, 0]]], enCurso = {};
  // mapa de distancias desde cada punto de vista: decide qué ve y qué no. Se puede hacer de a una cara por cuadro
  function cuboNuevo() { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE9); gl.bindTexture(gl.TEXTURE_CUBE_MAP, t); for (let i = 0; i < 6; i++) gl.texImage2D(gl.TEXTURE_CUBE_MAP_POSITIVE_X + i, 0, gl.RGBA8, ZS, ZS, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_CUBE_MAP, a, b); return t; }
  function cara(q, i) {
    const p = pos(q.k), [f, u] = CARAS[i]; gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb); gl.viewport(0, 0, ZS, ZS); gl.useProgram(Z.p); gl.bindVertexArray(vao); gl.uniform3fv(Z.u.lo, lo); gl.uniform3fv(Z.u.sz, sz); gl.uniform3fv(Z.u.n, p); gl.enable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.clearColor(1, 1, 1, 1);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_CUBE_MAP_POSITIVE_X + i, q.t, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.uniformMatrix4fv(Z.u.VP, false, mul(persp(1, 1, .03, 200), look(p, f, u))); gl.drawElements(gl.TRIANGLES, ni, gl.UNSIGNED_INT, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  function prof(k) { if (zc[k]) return zc[k]; const q = enCurso[k] ??= { k, t: cuboNuevo(), n: 0 }; while (q.n < 6) cara(q, q.n++); delete enCurso[k]; return zc[k] = q.t; }
  async function profLento(k) { if (zc[k]) return; const q = enCurso[k] ??= { k, t: cuboNuevo(), n: 0 }; while (q.n < 6) { await cuadroSig(); while (tareas.size) await cuadroSig(); if (zc[k]) return; cara(q, q.n++); } delete enCurso[k]; zc[k] = q.t; }

  /* ---------- cámara y estado ---------- */
  const ini = KEYS.find(k => k === 'sala') || KEYS[0], cx = (lo[0] + hi[0]) / 2, S = { A: ini, B: ini, t: 0, lum: 0, m: 1, cut: -1, lon: NOD[ini][3], lat: -4, fov: 74, p: pos(ini), az: 28, el: 38, d: 1, cx: 0, cy: 0, ox: 0, oy: 0, vx: 0, vy: 0, cur: null, ayuda: 1, on: false };
  // encuadre de la maqueta: el interior manda, no el jardín
  const xs = KEYS.map(k => NOD[k][0]), ys = KEYS.map(k => NOD[k][1]); const bx = [Math.min(...xs) - 3, Math.max(...xs) + 3], byy = [Math.min(...ys) - 2.5, Math.max(...ys) + 2.5]; const CX = (Math.max(lo[0], bx[0]) + Math.min(hi[0], bx[1])) / 2, CY = (Math.max(lo[1], byy[0]) + Math.min(hi[1], byy[1])) / 2, RAY = Math.hypot(Math.min(hi[0], bx[1]) - Math.max(lo[0], bx[0]), Math.min(hi[1], byy[1]) - Math.max(lo[1], byy[0])) / 2;
  let ofx = 0, ofy = 0, W = 1, Hh = 1, tx = 1, ty = 1, vp = new Float32Array(16), cam = { p: [0, 0, 0], f: [0, 1, 0] };
  const f0 = hex(fondo[0]), f1 = hex(fondo[1]), tn = hex(tinte);
  let cal = 1, lentos = 0; function medir() { const d = Math.min(devicePixelRatio || 1, movil ? 1.75 : 2) * cal; W = canvas.clientWidth; Hh = canvas.clientHeight; const w = Math.max(1, Math.round(W * d)), h = Math.max(1, Math.round(Hh * d)); if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; } sucio = true; }
  const orbita = () => { const asp = W / Hh, dist = RAY / Math.tan(17 * RAD) / Math.min(1.12, Math.max(.52, asp * .82)) * .8 * S.d, f = fwd(S.az + 180, -S.el); return { f, p: [CX + S.cx - f[0] * dist, CY + S.cy - f[1] * dist, .8 - f[2] * dist], fov: 34, dist }; };
  function camara() {                        // m: 0 dentro, 1 maqueta. El vuelo mezcla ambas.
    const k = S.vuelo ?? S.m, a = { p: S.p, f: fwd(S.lon, S.lat), fov: S.fov }, b = orbita(), asp = W / Hh; let e = k;
    const p = [mix(a.p[0], b.p[0], e), mix(a.p[1], b.p[1], e), mix(a.p[2], b.p[2], Math.pow(e, .8))]; const q = [0, 1, 2].map(i => mix(a.p[i] + a.f[i] * 4, b.p[i] + b.f[i] * b.dist, e)); let f = norm(sub(q, p)); const fo = mix(a.fov, b.fov, e);
    ty = Hh > W ? Math.tan((fo + 4 * (1 - e)) * RAD / 2) : Math.tan(fo * RAD / 2) / mix(Math.max(1, asp / 1.35), 1, e); tx = ty * asp; cam = { p, f }; const v = look(p, f, [0, 0, 1]); ofx = S.ox * smooth(.35, 1, e); ofy = S.oy * smooth(.35, 1, e); vp = mul(persp(ty, asp, mix(.04, .5, e), 260, ofx, ofy), v); const s = norm(cross(f, [0, 0, 1])), u = cross(s, f); cam.s = s; cam.u = u;
  }
  const proy = p => { const x = vp[0] * p[0] + vp[4] * p[1] + vp[8] * p[2] + vp[12], y = vp[1] * p[0] + vp[5] * p[1] + vp[9] * p[2] + vp[13], w = vp[3] * p[0] + vp[7] * p[1] + vp[11] * p[2] + vp[15]; return w > .05 ? [(x / w * .5 + .5) * W, (.5 - y / w * .5) * Hh, w] : null; };
  const rayoEn = (x, y) => { const a = (x / W * 2 - 1 - ofx) * tx, b = (1 - y / Hh * 2 - ofy) * ty; return norm([0, 1, 2].map(i => cam.f[i] + cam.s[i] * a + cam.u[i] * b)); };
  const toca = (x, y) => rayo(cam.p, rayoEn(x, y), S.m > .3);

  const bind = (i, t, cube) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(cube ? gl.TEXTURE_CUBE_MAP : gl.TEXTURE_2D, t); };
  function dibuja(now) {
    camara(); const d = l => { const a = ent(S.A, l).t || ent(S.A, l === 'day' ? 'sunset' : 'day').t || gris, b = ent(S.B, l).t || ent(S.B, l === 'day' ? 'sunset' : 'day').t || a; return [a, b]; };
    const dentro = S.m < .999, zA = dentro ? prof(S.A) : zc[S.A] || prof(S.A), zB = dentro ? prof(S.B) : zA, [aD, bD] = d('day'), [aN, bN] = d('sunset');
    bind(0, aD); bind(1, aN); bind(2, bD); bind(3, bN); bind(4, zA, 1); bind(5, zB, 1); bind(6, mD); bind(7, mN);
    const en = S.t < .5 ? S.A : S.B, cer = S.vuelo ? 0 : 1 - smooth(.02, .22, len(sub(S.p, pos(en))));
    gl.viewport(0, 0, canvas.width, canvas.height); gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(vao); gl.useProgram(B.p); const comun = u => { gl.uniform3fv(u.nA, pos(S.A)); gl.uniform3fv(u.nB, pos(S.B)); gl.uniform1f(u.t, S.t); gl.uniform1f(u.lum, S.lum); gl.uniform1f(u.m, S.m); gl.uniform1f(u.cer, cer); };
    comun(B.u); gl.uniformMatrix3fv(B.u.R, false, new Float32Array([...cam.s, ...cam.u, ...cam.f])); gl.uniform2f(B.u.s, tx, ty); gl.uniform2f(B.u.of, ofx, ofy); gl.uniform1f(B.u.alto, S.vuelo == null ? 0 : smooth(red.H - .5, red.H + .5, cam.p[2])); const os = 1 - .72 * S.lum; gl.uniform3f(B.u.f0, f0[0] * os, f0[1] * os, f0[2] * (os + .06 * S.lum)); gl.uniform3f(B.u.f1, f1[0] * os, f1[1] * os, f1[2] * (os + .06 * S.lum)); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.enable(gl.DEPTH_TEST); gl.clear(gl.DEPTH_BUFFER_BIT); gl.useProgram(G.p); comun(G.u); gl.uniformMatrix4fv(G.u.VP, false, vp); gl.uniform3fv(G.u.lo, lo); gl.uniform3fv(G.u.sz, sz); gl.uniform1f(G.u.cut, S.cut < 0 ? -9 : S.cut); gl.uniform1f(G.u.H, red.H); gl.uniform3fv(G.u.cam, cam.p); gl.uniform1f(G.u.time, calm ? 0 : now / 1000); gl.uniform3fv(G.u.tint, tn);
    const cu = S.cur; gl.uniform4f(G.u.cur, cu ? cu.p[0] : 0, cu ? cu.p[1] : 0, cu ? cu.p[2] : 0, cu && S.m < .5 ? (Math.abs(cu.n[2]) > .8 && cu.p[2] < .2 ? .24 : .07) * Math.max(.5, Math.min(1.6, cu.d / 3)) : 0);
    const P = new Float32Array(42); let n = 0; if (S.on && S.m < .5) for (const k of KEYS) if (k !== en && n < 14) { P[n * 3] = NOD[k][0]; P[n * 3 + 1] = NOD[k][1]; P[n * 3 + 2] = S.meta === k ? 1 : .8; n++; } gl.uniform3fv(G.u.pts, P); gl.uniform1i(G.u.np, n);
    gl.drawElements(gl.TRIANGLES, ni, gl.UNSIGNED_INT, 0);
  }

  /* ---------- movimiento ---------- */
  const tareas = new Set(); let turno = 0;
  function anima(ms, f, cadena) { return new Promise(r => { const q = { a: null, ms: calm ? 1 : ms, f, r, cadena }; tareas.add(q); }); }
  const corta = c => { for (const q of tareas) if (q.cadena === c) { tareas.delete(q); q.r(false); } };
  let ult = 0, visto = true;
  function cuadro(now) {
    requestAnimationFrame(cuadro); if (!visto || document.hidden || gl.isContextLost()) { ult = now; return; }
    const dt = Math.min(60, now - ult || 16); ult = now; let vivo = sucio;
    for (const q of [...tareas]) { q.a ??= now; const k = clamp((now - q.a) / q.ms); q.f(k); vivo = true; if (k >= 1) { tareas.delete(q); q.r(true); } }
    if (Math.abs(S.vx) + Math.abs(S.vy) > .004) { if (S.m > .5) { S.az += S.vx * dt; S.el = clamp(S.el + S.vy * dt, 12, 86); } else { S.lon += S.vx * dt; S.lat = clamp(S.lat + S.vy * dt, -74, 74); } const f = Math.pow(.9945, dt); S.vx *= f; S.vy *= f; vivo = true; }
    if (S.gira && S.m > .5 && !calm) { S.az += dt * S.gira; vivo = true; }
    if (S.on && S.m < .5 && !calm) vivo = true;
    if (!vivo) { lentos = 0; return; } if (dt > 34) { if (++lentos > 24 && cal > .5) { cal *= .8; lentos = 0; medir(); } } else lentos = Math.max(0, lentos - 2);
    sucio = false; dibuja(now); onFrame && onFrame(S, now);
  }
  function luces() { return S.lum < .02 ? ['day'] : S.lum > .98 ? ['sunset'] : ['day', 'sunset']; }
  function nitido() { for (const l of luces()) alta(S.B, l); }
  async function paso(k, ms, curva, me) {
    await Promise.all(luces().map(l => baja(k, l).catch(() => {}))); if (me !== turno) return false; S.B = k; S.t = 0; prof(k); const a = [...S.p], b = pos(k), v = via[S.A + '|' + k], L1 = v ? Math.hypot(v[0] - a[0], v[1] - a[1]) : 0, L2 = v ? Math.hypot(v[0] - b[0], v[1] - b[1]) : 0, c = L1 / (L1 + L2 || 1); S.meta = k;
    const ok = await anima(ms, t => { const e = curva(t); S.t = e; let x = mix(a[0], b[0], e), y = mix(a[1], b[1], e); if (v) { const u = e < c ? e / c : (e - c) / (1 - c), q = e < c ? [a, v] : [v, b]; x = mix(q[0][0], q[1][0], u); y = mix(q[0][1], q[1][1], u); } S.p = [x, y, mix(a[2], b[2], e)]; }, 'anda'); if (!ok || me !== turno) return false; S.A = k; S.t = 0; S.p = b; S.meta = null; return true;
  }
  function ruta(a, b) { const D = { [a]: 0 }, P = {}, Q = new Set(KEYS); while (Q.size) { let u = null; for (const k of Q) if (D[k] !== undefined && (u === null || D[k] < D[u])) u = k; if (u === null || u === b) break; Q.delete(u); for (const [v, d] of Object.entries(vec[u])) { const n = D[u] + d + .6; if (D[v] === undefined || n < D[v]) { D[v] = n; P[v] = u; } } } const r = []; for (let k = b; k && k !== a; k = P[k]) r.unshift(k); return r; }
  const gira = (lon, lat, ms) => { const a = S.lon, d = ((lon - a + 540) % 360) - 180, b = S.lat; S.vx = S.vy = 0; corta('mira'); return anima(ms, t => { const e = ease(t); S.lon = a + d * e; S.lat = b + (lat - b) * e; }, 'mira'); };
  async function ir(k, { mirar = true, lento = 1 } = {}) {
    const me = ++turno, de = S.t > .5 ? S.B : S.A; corta('anda'); if (k === S.A && S.t === 0 && len(sub(S.p, pos(k))) < .02) { if (mirar) gira(NOD[k][3], -4, 700); return true; }
    if (S.t > 0) { S.A = de; S.t = 0; } const r = de === k ? [k] : ruta(de, k); if (!r.length) return false;
    for (let i = 0; i < r.length; i++) {
      const q = r[i], b = pos(q), v = sub(b, S.p), L = Math.hypot(v[0], v[1]), ult = i === r.length - 1; if (mirar && r.length > 1 && !ult && L > .5) gira(Math.atan2(v[0], v[1]) / RAD, -3, 520);
      if (mirar && ult) gira(NOD[q][3], -4, 900 * lento + L * 90);
      const uno = r.length === 1, c = uno ? ease : i === 0 ? t => t * t * (1.6 - .6 * t) : ult ? t => 1 - Math.pow(1 - t, 2) : t => t;
      if (!await paso(q, (420 + L * (uno ? 300 : 210)) * lento, c, me)) return false; onNodo && onNodo(q);
    }
    nitido(); prepara(k); for (const n of Object.keys(vec[k])) luces().forEach(l => baja(n, l).catch(() => {})); return true;
  }
  let prep = 0; async function prepara(k) { const me = ++prep; for (const n of Object.keys(vec[k])) { if (zc[n]) continue; await new Promise(r => setTimeout(r, 160)); while (tareas.size) await cuadroSig(); if (me !== prep) return; await profLento(n); } }
  async function vuela(a, ms = 1900) {       // a: 1 sale a la maqueta, 0 entra
    ++turno; corta('anda'); corta('vuelo'); if (S.t > 0) { const k = S.t > .5 ? S.B : S.A; S.A = S.B = k; S.t = 0; S.p = pos(k); } S.B = S.A; S.cur = null; const m0 = S.vuelo ?? S.m;
    if (!a) await Promise.all(luces().map(l => baja(S.A, l).catch(() => {})));
    const ok = await anima(ms, t => { S.vuelo = mix(m0, a, ease(t)); S.m = smooth(.02, .3, S.vuelo); }, 'vuelo'); if (ok) { S.m = a; S.vuelo = null; sucio = true; if (!a) { nitido(); prepara(S.A); } } return ok;
  }
  let luzT; function luz(x) { S.lum = clamp(x); for (const l of luces()) for (const k of new Set([S.A, S.B])) baja(k, l).catch(() => {}); clearTimeout(luzT); luzT = setTimeout(() => S.m < .5 && nitido(), 260); sucio = true; }
  function haciaPunto(h) {                   // clic: el punto de vista que mejor acerca a donde se tocó
    const c = S.t > .5 ? S.B : S.A, a = pos(c), v = [h[0] - a[0], h[1] - a[1]], L = Math.hypot(...v) || 1; let best = null, bs = 1e9; for (const k of KEYS) { if (k === c) continue; const p = NOD[k], w = [p[0] - a[0], p[1] - a[1]], l = Math.hypot(...w), co = (v[0] * w[0] + v[1] * w[1]) / (L * l); if (co < .55) continue; const s = Math.hypot(p[0] - h[0], p[1] - h[1]) + (vec[c][k] ? 0 : 2.5) + (1 - co) * 3; if (s < bs) { bs = s; best = k; } } return best;
  }
  medir(); new ResizeObserver(medir).observe(canvas); new IntersectionObserver(e => { visto = e[0].isIntersecting; sucio = true; }).observe(canvas); baja(ini, 'day').catch(() => {});
  requestAnimationFrame(cuadro);
  const api = { S, KEYS, NOD, red, vec, ir, vuela, luz, gira, anima, corta, proy, toca, rayoEn, haciaPunto, baja, nitido, pos, medir, centro: [CX, CY], caja: { lo, hi }, toque: () => { sucio = true; }, atlas: listoAtlas, gl, parado: () => tareas.size === 0,
    async construye(ms = 2400) { await listoAtlas; S.cut = 0; await anima(ms, t => { S.cut = (red.H + .5) * (1 - Math.pow(1 - t, 2.2)); }, 'corte'); S.cut = 99; sucio = true; } };
  onListo && onListo(api); return api;
}
