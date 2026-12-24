/* Casa Maresol · visor 360° de Qiu Agency. WebGL sin librerías.
   Coordenadas en metros, las mismas del modelo de Blender: x a la derecha, y hacia la bahía, z arriba. */
(() => {
'use strict';
const $ = s => document.querySelector(s), RAD = Math.PI / 180;
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- textos ---------- */
const ES = {
  skip:'Ir al plano', tourAria:'Tour 360°', navPlan:'Plano', navDates:'Fechas', navHosts:'Para anfitriones',
  h1a:'Recorre este apartamento', h1b:'en Miami antes de reservar', lead:'Cinco espacios en 360°, de día y al atardecer, desde cualquier teléfono.',
  start:'Empezar el tour', getOne:'Quiero uno para mi propiedad', note:'Casa Maresol es un apartamento conceptual diseñado en 3D por Qiu Agency. No se alquila.',
  checkDates:'Ver fechas', exit:'Salir del tour', roomsAria:'Espacios', lightAria:'Luz', day:'Día', sunset:'Atardecer', hint:'Arrastra para mirar. Toca un círculo para caminar hasta ahí.',
  planH:'Elige un espacio en el plano', planP:'Diez fotos sueltas no muestran cómo se conecta un lugar. Aquí el huésped ve dónde está la cama, a qué distancia queda la cocina y hacia dónde mira la terraza. Cada punto abre el tour parado ahí.', planAlt:'Plano amoblado visto desde arriba: cocina y sala a la izquierda, habitación y baño a la derecha, terraza a lo largo de la parte superior',
  duskH:'Muestra la misma vista al atardecer', duskP:'En el tour, un toque cambia la hora en todos los espacios. El huésped ve también la vista que tendrá al volver de cenar.', duskAlt1:'Terraza sobre la bahía de día', duskAlt2:'La misma terraza al atardecer con las luces de la ciudad encendidas',
  roomsH:'Entra a cualquiera de los espacios', datesH:'Elige las fechas en el mismo lugar', datesP:'Después del tour, el huésped escoge sus noches y la solicitud llega directo a tu WhatsApp. Las tarifas son de muestra para el concepto; en tu sitio son las tuyas.', askEmpty:'Probar una solicitud',
  hostsH:'Un tour 3D para tu propiedad en Miami', hostsP1:'Reconstruimos tu apartamento o villa en 3D a partir de tus fotos y medidas, amoblado como es de verdad, y lo publicamos como un sitio web con tu nombre y tu dominio.',
  hostsL1:'Vistas 360° de cada espacio, de día y al atardecer', hostsL2:'Un plano amoblado que el huésped puede tocar', hostsL3:'Solicitudes de fechas a tu WhatsApp o a tu motor de reservas', hostsL4:'En inglés y español, listo para teléfonos',
  offerA:'Precio de Navidad: US$799', offerB:'El sitio web con tour para una propiedad. Precio regular: US$1,000.', waBtn:'Quiero el precio de US$799', close:'Cerrar', seeWork:'Ver nuestros trabajos', hostsAlt:'Habitación con cabecero coral, pared verde y la bahía detrás de las cortinas',
  foot:'Casa Maresol es un apartamento ficticio. Qiu Agency modeló cada espacio, mueble y vista; no representa un anuncio real ni tiene relación con Airbnb.'
};
const EN = {};
document.querySelectorAll('[data-t]').forEach(e => EN[e.dataset.t] = e.textContent);
document.querySelectorAll('[data-t-aria]').forEach(e => EN[e.dataset.tAria] ??= e.getAttribute('aria-label'));
document.querySelectorAll('[data-t-alt]').forEach(e => EN[e.dataset.tAlt] = e.alt);
const q = new URLSearchParams(location.search);
let lang = q.get('lang') || (/^es/i.test(navigator.language) ? 'es' : 'en');
if (lang !== 'es') lang = 'en';
const L = (en, es) => lang === 'es' ? es : en;

/* ---------- espacios ---------- */
const ROOMS = {
  living:  { n:['Living room','Sala'], cam:[5,3.35,1.52], lon:18, pin:[5.6,4.0], go:[['kitchen',2.9,3.3,.35],['bedroom',8,3.09,1.05],['terrace',4.95,6.6,1.0]],
    tag:[[7.3,4.98,1.02,'Sofa for four','Sofá para cuatro'],[5.42,.3,1.35,'Work and reading shelves','Librero para leer y trabajar'],[7.9,1.5,1.62,'Entry with mirror and keys','Entrada con espejo y llaves']] },
  kitchen: { n:['Kitchen','Cocina'], cam:[3,3.55,1.52], lon:196, pin:[2.4,2.95], go:[['living',5,3.55,.35],['terrace',3.0,6.6,1.0]],
    tag:[[2.2,2.2,1.02,'Marble island for three','Isla de mármol para tres'],[3.3,.45,1.0,'Induction hob and oven','Cocina de inducción y horno'],[1.75,4.95,.98,'Dining table for four','Mesa para cuatro']] },
  bedroom: { n:['Bedroom','Habitación'], cam:[9.25,3.7,1.5], lon:68, pin:[10.9,4.62], go:[['living',8,3.09,1.05],['bathroom',9.02,2.52,1.0],['terrace',9.7,6.6,1.0]],
    tag:[[11.2,4.6,.85,'King bed','Cama king'],[8.15,4.95,1.5,'Smart TV and drawers','Smart TV y cómoda']] },
  bathroom:{ n:['Bathroom','Baño'], cam:[10.05,1.42,1.5], lon:-160, pin:[10.3,1.5], go:[['bedroom',9.02,2.52,1.0]],
    tag:[[9.25,.25,1.32,'Double sink','Doble lavabo'],[11.95,.35,1.75,'Walk-in shower with bench','Ducha a ras de piso con banco']] },
  terrace: { n:['Terrace','Terraza'], cam:[7.05,7.75,1.55], lon:-6, pin:[6.9,7.8], go:[['living',5.6,6.62,1.0],['bedroom',9.7,6.62,1.0]],
    tag:[[10.9,7.75,.75,'Two sun loungers','Dos tumbonas'],[3.6,7.5,.85,'Outdoor lounge for four','Sala exterior para cuatro'],[7.6,60,-6,'Bay view','Vista a la bahía']] }
};
const KEYS = Object.keys(ROOMS), name = k => ROOMS[k].n[lang === 'es' ? 1 : 0];

/* ---------- webgl ---------- */
const stage = $('#tour'), cv = $('#view'), gl = cv.getContext('webgl', { antialias:false, alpha:false, powerPreference:'high-performance' });
const S = { room:'living', light:'day', lon:18, lat:-4, fov:74, tx:0, on:false, vx:0, vy:0, mix:1, zoom:0 };
let U, dirty = true, busy = false, seen = true, maxTex = 0;
const cache = new Map();
if (gl) {
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
  const p = gl.createProgram();
  gl.attachShader(p, sh(gl.VERTEX_SHADER, 'attribute vec2 a;varying vec2 v;void main(){v=a;gl_Position=vec4(a,0.,1.);}'));
  gl.attachShader(p, sh(gl.FRAGMENT_SHADER, `precision highp float;varying vec2 v;uniform sampler2D A,B;uniform vec2 s;uniform vec2 r;uniform float m;
  void main(){vec3 d=normalize(vec3(v*s,1.));float c=cos(r.y),n=sin(r.y);d=vec3(d.x,d.y*c+d.z*n,d.z*c-d.y*n);
  float lo=atan(d.x,d.z)+r.x,la=asin(clamp(d.y,-1.,1.));vec2 u=vec2(fract(lo/6.2831853+.5),la/3.14159265+.5);
  gl_FragColor=vec4(mix(texture2D(A,u).rgb,texture2D(B,u).rgb,m),1.);}`));
  gl.linkProgram(p); gl.useProgram(p);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.bindAttribLocation(p, 0, 'a'); gl.vertexAttribPointer(gl.getAttribLocation(p,'a'), 2, gl.FLOAT, false, 0, 0);
  U = { s:gl.getUniformLocation(p,'s'), r:gl.getUniformLocation(p,'r'), m:gl.getUniformLocation(p,'m') };
  gl.uniform1i(gl.getUniformLocation(p,'A'), 0); gl.uniform1i(gl.getUniformLocation(p,'B'), 1);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  maxTex = gl.getParameter(gl.MAX_TEXTURE_SIZE);
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); stage.classList.add('nogl'); });
}
let front = null, back = null;           // B (se ve) y A (de donde viene)
const img = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().catch(() => {}) : Promise.resolve()).then(() => ok(i)); i.onerror = no; i.src = src; });
function upload(i) {
  const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, t);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, i);
  for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR],[gl.TEXTURE_MAG_FILTER, gl.LINEAR],[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
  return t;
}
const saver = navigator.connection && navigator.connection.saveData;
const big = () => !saver && maxTex >= 4096;
function get(k, l) {                     // carga la versión ligera y luego cambia a 4K en el mismo sitio
  const id = k + '-' + l; let c = cache.get(id);
  if (!c) {
    c = { id, tex:null, hi:false, used:0 }; cache.set(id, c);
    c.low = img(`pano/${id}-s.webp`).then(i => { if (!c.hi) c.tex = upload(i); dirty = true; });
  }
  c.used = performance.now(); return c;
}
function sharpen(c) {
  if (c.hi || c.p || !big()) return c.p;
  return c.p = img(`pano/${c.id}.webp`).then(i => { const t = upload(i); if (c.tex) gl.deleteTexture(c.tex); c.tex = t; c.hi = true; dirty = true; trim(); }).catch(() => { c.p = null; });
}
function trim() {                        // máximo 4 panoramas 4K en memoria
  const hi = [...cache.values()].filter(c => c.hi && c !== front && c !== back).sort((a, b) => a.used - b.used);
  while (hi.length > 2) { const c = hi.shift(); gl.deleteTexture(c.tex); cache.delete(c.id); }
}
const wait = ms => new Promise(r => setTimeout(r, ms));
let job = 0;
async function show(k, l, aim) {
  if (!gl) return;
  const me = ++job, same = k === S.room, c = get(k, l);
  if (!c.tex) stage.classList.add('load');
  $('#spots').classList.remove('on');
  try { await c.low; } catch { stage.classList.remove('load'); return; }
  if (me !== job) return;
  stage.classList.remove('load');
  if (front && !same && !calm && aim !== undefined) { await tween(320, t => { S.zoom = t * t * 20; }); if (me !== job) return; }
  back = front || c; front = c; S.room = k; S.light = l; S.mix = 0; S.zoom = 0;
  if (!same && aim === undefined) { S.lon = ROOMS[k].lon; S.lat = -4; S.vx = S.vy = 0; }
  spots(); ui();
  await tween(calm ? 1 : same ? 900 : 480, t => { S.mix = t; }); if (me !== job) return;
  back = front; $('#spots').classList.add('on'); sharpen(c);
  if (S.on) for (const g of ROOMS[k].go) get(g[0], l).low.catch(() => {});
}
function tween(ms, f) { return new Promise(r => { const a = performance.now(); (function s(n) { const t = Math.min(1, Math.max(0, (n - a) / ms)); f(1 - Math.pow(1 - t, 3)); dirty = true; t < 1 && !document.hidden ? requestAnimationFrame(s) : (f(1), r()); })(a); }); }

/* ---------- marcadores ---------- */
const ARROW = '<svg class="i" viewBox="0 0 24 24"><path d="M12 19V5M5 12l7-7 7 7"/></svg>';
let marks = [];
function spots() {
  const box = $('#spots'), R = ROOMS[S.room]; box.textContent = ''; marks = [];
  const add = (cls, p, label, fn, html) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'spot ' + cls; b.innerHTML = `<b>${html}</b>`; const s = document.createElement('span'); s.textContent = label; b.append(s); b.onclick = () => fn(b); box.append(b);
    const [x, y, z] = [p[0] - R.cam[0], p[1] - R.cam[1], p[2] - R.cam[2]]; marks.push({ b, lon:Math.atan2(x, y), lat:Math.atan2(z, Math.hypot(x, y)) }); };
  for (const g of R.go) add('go', g.slice(1), name(g[0]), () => walk(g[0], Math.atan2(g[1] - R.cam[0], g[2] - R.cam[1]) / RAD), ARROW);
  for (const t of R.tag) add('tag', t, t[lang === 'es' ? 4 : 3], b => b.classList.toggle('open'), '');
}
function walk(k, lon) { let d = ((lon - S.lon + 540) % 360) - 180; const a = S.lon; S.vx = 0; if (!calm) tween(320, t => { S.lon = a + d * t; }); show(k, S.light, lon); }

/* ---------- dibujo ---------- */
let W = 0, H = 0;
function size() { const d = Math.min(devicePixelRatio || 1, 2); W = stage.clientWidth; H = stage.clientHeight; cv.width = W * d; cv.height = H * d; if (gl) gl.viewport(0, 0, cv.width, cv.height); dirty = true; }
let last = 0, touched = false;
function frame(n) {
  requestAnimationFrame(frame);
  if (!seen || document.hidden || !gl || !front) return;
  const dt = Math.min(50, n - last || 16); last = n;
  if (!S.on && !touched && !calm) { S.lon += dt * .0022; dirty = true; }
  if (!down && (Math.abs(S.vx) > .002 || Math.abs(S.vy) > .002)) { S.lon += S.vx * dt; S.lat += S.vy * dt; const f = Math.pow(.994, dt); S.vx *= f; S.vy *= f; dirty = true; }
  if (!dirty) return; dirty = false; draw();
}
function draw() {
  S.lat = Math.max(-72, Math.min(72, S.lat));
  const port = H > W, f = (port ? S.fov + 4 : S.fov * Math.min(1, 1.12)) - S.zoom;
  // el campo de visión se fija en el lado largo para que en vertical no se vea "ojo de pez"
  const asp = W / H, ty = port ? Math.tan(f * RAD / 2) : Math.tan(f * RAD / 2) / Math.max(1, asp / 1.35), txx = ty * asp;
  if (!front.tex) return;
  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, (back && back.tex) || front.tex);
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, front.tex);
  gl.uniform2f(U.s, txx, ty); gl.uniform2f(U.r, S.lon * RAD, S.lat * RAD); gl.uniform1f(U.m, S.mix); gl.drawArrays(gl.TRIANGLES, 0, 3);
  if (S.on) {
    const cl = Math.cos(S.lat * RAD), sl = Math.sin(S.lat * RAD);
    for (const m of marks) {
      const a = m.lon - S.lon * RAD, x = Math.cos(m.lat) * Math.sin(a), y0 = Math.sin(m.lat), z0 = Math.cos(m.lat) * Math.cos(a), y = y0 * cl - z0 * sl, z = z0 * cl + y0 * sl;
      const vis = z > .1 && Math.abs(x / z / txx) < 1.15 && Math.abs(y / z / ty) < 1.15;
      m.b.style.visibility = vis ? 'visible' : 'hidden';
      if (vis) m.b.style.transform = `translate(${(x / z / txx * .5 + .5) * W}px,${(.5 - y / z / ty * .5) * H}px)`;
    }
    const c = ROOMS[S.room].cam; $('#here').setAttribute('transform', `translate(${px(c[0])} ${py(c[1]) * .7396}) rotate(${S.lon})`);
  }
}
const px = x => ((x - 6.25) / 13.2 + .5) * 100, py = y => (.5 - (y - 4.43) / 9.7625) * 100;

/* ---------- control ---------- */
let down = false; const pt = new Map(); let pinch = 0;
cv.addEventListener('pointerdown', e => { if (!S.on && e.pointerType === 'touch') return; pt.set(e.pointerId, [e.clientX, e.clientY, performance.now()]); try { cv.setPointerCapture(e.pointerId); } catch {} down = true; touched = true; S.vx = S.vy = 0; cv.classList.add('drag'); hide(); });
cv.addEventListener('pointermove', e => {
  const p = pt.get(e.pointerId); if (!p) return;
  if (pt.size === 2) { const [a, b] = [...pt.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) S.fov = Math.max(42, Math.min(92, S.fov * pinch / d)); pinch = d; p[0] = e.clientX; p[1] = e.clientY; dirty = true; return; }
  const k = S.fov / Math.max(H, 480) * 1.05, dx = (e.clientX - p[0]) * k, dy = (e.clientY - p[1]) * k, t = performance.now(), dt = Math.max(8, t - p[2]);
  S.lon -= dx; S.lat += dy; S.vx = S.vx * .5 - dx / dt * .5; S.vy = S.vy * .5 + dy / dt * .5; p[0] = e.clientX; p[1] = e.clientY; p[2] = t; dirty = true;
});
const up = e => { const p = pt.get(e.pointerId); pt.delete(e.pointerId); pinch = 0; if (!pt.size) { down = false; cv.classList.remove('drag'); if (calm || (p && performance.now() - p[2] > 70)) S.vx = S.vy = 0; } };
cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
stage.addEventListener('wheel', e => { if (!S.on) return; e.preventDefault(); S.fov = Math.max(42, Math.min(92, S.fov + e.deltaY * .03)); dirty = true; }, { passive:false });
addEventListener('keydown', e => {
  if (!S.on) return; if (e.key === 'Escape') return exit();
  const s = { ArrowLeft:[-9,0], ArrowRight:[9,0], ArrowUp:[0,6], ArrowDown:[0,-6] }[e.key]; if (!s) return; e.preventDefault(); const a = S.lon, b = S.lat; tween(calm ? 1 : 200, t => { S.lon = a + s[0] * t; S.lat = b + s[1] * t; });
});
let hintT; const hide = () => { clearTimeout(hintT); $('#hint').hidden = true; };
let from = 0;
async function enter(k) {
  if (!gl) { $('#plan').scrollIntoView(); return; }
  if (!open()) { if (!(await redeem())) return; }
  from = scrollY; S.on = true; document.body.classList.add('in'); $('#ui').hidden = false; scrollTo({ top:0, behavior:'instant' }); size(); seen = true;
  if (innerWidth < 600) $('#mini').setAttribute('aria-expanded', 'false');
  if (!enter.done) { enter.done = 1; $('#hint').hidden = false; hintT = setTimeout(hide, 4200); }
  if (k && k !== S.room) show(k, S.light); else { spots(); ui(); $('#spots').classList.add('on'); sharpen(front || get(S.room, S.light)); for (const g of ROOMS[S.room].go) get(g[0], S.light).low.catch(() => {}); }
  cv.focus({ preventScroll:true }); dirty = true;
}
function exit(to) {
  S.on = false; document.body.classList.remove('in'); $('#ui').hidden = true; hide(); if (location.hash) history.replaceState(null, '', location.pathname + location.search);
  if (typeof to === 'string') $(to).scrollIntoView({ behavior:'instant' }); else { scrollTo({ top:from, behavior:'instant' }); if (!from) $('#start').focus(); }
}
$('#start').onclick = () => enter(); $('#gateX').onclick = () => $('#gate').close(); $('#exit').onclick = () => exit(); $('#toDates').onclick = () => exit('#dates');
$('#mini').onclick = e => { const b = e.currentTarget; b.setAttribute('aria-expanded', b.getAttribute('aria-expanded') !== 'true'); };
document.querySelectorAll('[data-light]').forEach(b => b.onclick = () => { if (b.dataset.light !== S.light) show(S.room, b.dataset.light); });

function ui() {
  const box = $('#rooms'); if (box.children.length !== KEYS.length) { box.textContent = ''; for (const k of KEYS) { const b = document.createElement('button'); b.type = 'button'; b.dataset.k = k; b.onclick = () => k !== S.room && show(k, S.light); box.append(b); } }
  for (const b of box.children) { b.textContent = name(b.dataset.k); const on = b.dataset.k === S.room; b.setAttribute('aria-pressed', on); if (on && S.on) b.scrollIntoView({ block:'nearest', inline:'center' }); }
  document.querySelectorAll('[data-light]').forEach(b => b.setAttribute('aria-pressed', b.dataset.light === S.light));
  const t = L('360° view: ', 'Vista 360°: ') + name(S.room); cv.setAttribute('aria-label', t); if (S.on) $('#say').textContent = t;
}
function pins() {
  const p = $('#pins'), s = $('#shots'); p.textContent = ''; s.textContent = '';
  for (const k of KEYS) { const [x, y] = ROOMS[k].pin, b = document.createElement('button'); b.type = 'button'; b.className = 'pin'; b.style.left = px(x) + '%'; b.style.top = py(y) + '%'; b.textContent = name(k); b.onclick = () => enter(k); p.append(b);
    const c = document.createElement('button'); c.type = 'button'; c.className = 'shot'; c.innerHTML = `<img src="img/${k}.webp" width="1280" height="860" loading="lazy" alt="">`; const l = document.createElement('span'); l.textContent = name(k); c.append(l); c.onclick = () => enter(k); if (k !== 'terrace') s.append(c); }
}

/* ---------- atardecer con el scroll ---------- */
const dusk = $('#dusk');
if (!calm) { const f = () => { const r = dusk.getBoundingClientRect(), t = -r.top / (r.height - innerHeight); dusk.style.setProperty('--k', Math.max(0, Math.min(1, (t - .15) / .65)).toFixed(3)); }; addEventListener('scroll', f, { passive:true }); f(); }

/* ---------- calendario ---------- */
const now = new Date(); now.setHours(0, 0, 0, 0);
let mo = new Date(now.getFullYear(), now.getMonth(), 1), A = null, B = null;
const rate = d => (d.getDay() === 5 || d.getDay() === 6) ? 290 : 240, CLEAN = 120, usd = n => '$' + n.toLocaleString('en-US');
function cal() {
  const loc = lang === 'es' ? 'es' : 'en-US', c = $('#cal'), y = mo.getFullYear(), m = mo.getMonth(); let t = mo.toLocaleDateString(loc, { month:'long', year:'numeric' }); t = t[0].toUpperCase() + t.slice(1);
  c.innerHTML = `<div class="cal-h"><button type="button" aria-label="${L('Previous month','Mes anterior')}" ${mo <= now ? 'disabled' : ''}><svg class="i" viewBox="0 0 24 24"><path d="m15 18-6-6 6-6"/></svg></button><span aria-live="polite">${t}</span><button type="button" aria-label="${L('Next month','Mes siguiente')}"><svg class="i" viewBox="0 0 24 24"><path d="m9 18 6-6-6-6"/></svg></button></div><div class="cal-g"></div>`;
  const [p, n] = c.querySelectorAll('.cal-h button'); p.onclick = () => { mo = new Date(y, m - 1, 1); cal(); }; n.onclick = () => { mo = new Date(y, m + 1, 1); cal(); };
  const g = c.querySelector('.cal-g'); for (let i = 0; i < 7; i++) { const e = document.createElement('i'); e.textContent = new Date(2026, 1, 1 + i).toLocaleDateString(loc, { weekday:'short' }).slice(0, 3); g.append(e); }
  const first = mo.getDay(), days = new Date(y, m + 1, 0).getDate();
  for (let d = 1; d <= days; d++) { const day = new Date(y, m, d), b = document.createElement('button'); b.type = 'button'; b.textContent = d; if (d === 1) b.style.gridColumnStart = first + 1; b.disabled = day < now; b.setAttribute('aria-label', day.toLocaleDateString(loc, { weekday:'long', day:'numeric', month:'long' }));
    const v = +day; if (A && v === +A) b.className = 'a' + (B ? ' r' : ''); else if (B && v === +B) b.className = 'b'; else if (A && B && v > A && v < B) b.className = 'mid'; b.setAttribute('aria-pressed', !!b.className);
    b.onclick = () => { if (!A || B || day <= A) { A = day; B = null; } else B = day; cal(); const f = [...$('#cal').querySelectorAll('.cal-g button')][d - 1]; f && f.focus(); }; g.append(b); }
  bill(loc);
}
function bill(loc) {
  const b = $('#bill'), a = $('#ask'), fmt = d => d.toLocaleDateString(loc, { weekday:'short', day:'numeric', month:'short' }); b.textContent = '';
  const row = (k, v, c = '') => { const r = document.createElement('div'), x = document.createElement('dt'), z = document.createElement('dd'); x.textContent = k; z.textContent = v; r.className = c; r.append(x, z); b.append(r); };
  let msg = L('Hi Qiu, I tried Casa Maresol and want this for my rental.', 'Hola Qiu, probé Casa Maresol y quiero esto para mi propiedad.');
  if (A && B) { let n = 0, s = 0; for (let d = new Date(A); d < B; d.setDate(d.getDate() + 1)) { n++; s += rate(d); } row(`${fmt(A)} – ${fmt(B)}`, `${n} ${n > 1 ? L('nights','noches') : L('night','noche')}`); row(L('Nights','Noches'), usd(s)); row(L('Cleaning','Limpieza'), usd(CLEAN)); row(L('Sample total','Total de muestra'), usd(s + CLEAN), 'sum');
    msg = L(`Sample request from the Casa Maresol concept: ${fmt(A)} to ${fmt(B)}, ${n} nights. I want this for my rental.`, `Solicitud de prueba del concepto Casa Maresol: ${fmt(A)} al ${fmt(B)}, ${n} noches. Quiero esto para mi propiedad.`); a.textContent = L('Send the sample request', 'Enviar la solicitud de prueba'); }
  else { row(L('Check-in','Entrada'), A ? fmt(A) : L('Pick a day','Elige un día')); row(L('Check-out','Salida'), L('Pick a day','Elige un día')); a.textContent = L(EN.askEmpty, ES.askEmpty); }
  a.href = 'https://wa.me/584248831167?text=' + encodeURIComponent(msg);
}

/* ---------- pase privado: cada enlace se abre una sola vez ---------- */
const API = window.TOUR_API || 'https://yzrhuwxfjfxzvybajyoc.supabase.co/rest/v1/rpc/', KEY = 'sb_publishable_mU7mmS_DopRoNy4Io9sEMA_49jZzVi2';
const rpc = (f, b) => fetch(API + f, { method:'POST', headers:{ 'Content-Type':'application/json', apikey:KEY }, body:JSON.stringify(b) }).then(r => { if (!r.ok) throw r.status; return r.json(); });
const keep = { get() { try { return localStorage.getItem('maresol'); } catch { return null; } }, set(v) { try { v ? localStorage.setItem('maresol', v) : localStorage.removeItem('maresol'); } catch {} } };
const P = { pass:q.get('v'), who:'', min:60, state:'none', until:0 };   // none · ready · used · open · ended · error
const open = () => P.until > Date.now();
function grant(r) { P.state = 'open'; P.who = r.empresa || P.who; P.until = Date.now() + r.segundos * 1000; tick(); }
function tick() {
  const el = $('#left'); clearTimeout(tick.t);
  if (open()) { const m = Math.ceil((P.until - Date.now()) / 6e4); el.hidden = m > 600; el.textContent = m + ' min'; el.setAttribute('aria-label', L(`${m} minutes left`, `Quedan ${m} minutos`)); tick.t = setTimeout(tick, 1e4); }
  else if (P.state === 'open') { P.state = 'ended'; keep.set(''); el.hidden = true; if (S.on) exit(); passUI(); gate(); }
}
let asking = false;
async function redeem() {                // el pase se gasta aquí, al tocar el botón; nunca al cargar la página
  if (P.state !== 'ready') { gate(); return false; }
  if (asking) return false; asking = true; stage.classList.add('load');
  try { const r = await rpc('tour_abrir', { pase:P.pass }); if (r.ok) { keep.set(r.sesion); grant(r); history.replaceState(null, '', location.pathname + '?lang=' + lang + location.hash); } else P.state = 'used'; }
  catch { P.state = 'error'; }
  asking = false; stage.classList.remove('load'); passUI(); if (!open()) gate(); return open();
}
function gate() {
  const T = {
    none:[L('This tour opens with a private link','Este tour se abre con un enlace privado'), L('We send one link per host, and it opens once. Write to us on WhatsApp and we’ll send yours.','Enviamos un enlace por anfitrión y se abre una sola vez. Escríbenos por WhatsApp y te mandamos el tuyo.')],
    used:[L('This private link was already used','Este enlace privado ya se usó'), L('Each link opens once. If you’d like another look, or want to show it to a partner, ask us for a new one.','Cada enlace se abre una sola vez. Si quieres verlo de nuevo o mostrárselo a un socio, pídenos otro.')],
    ended:[L('Your private view has ended','Tu vista privada terminó'), L('Want this for your rental? The Christmas price is $799 for one property. Regular price $1,000.','¿Quieres esto para tu propiedad? El precio de Navidad es US$799 por una propiedad. Precio regular: US$1,000.')],
    error:[L('We couldn’t check your link','No pudimos comprobar tu enlace'), L('Your link has not been used. Check your connection, reload the page and try again.','Tu enlace no se ha gastado. Revisa tu conexión, recarga la página e inténtalo otra vez.')]
  }[P.state] || null; if (!T) return;
  $('#gateH').textContent = T[0]; $('#gateP').textContent = T[1]; const w = $('#gateWa'), end = P.state === 'ended';
  w.textContent = end ? L('Get the $799 price','Quiero el precio de US$799') : L('Ask for a link on WhatsApp','Pedir un enlace por WhatsApp');
  const me = P.who ? L(` This is ${P.who}.`, ` Somos ${P.who}.`) : '';
  w.href = 'https://wa.me/584248831167?text=' + encodeURIComponent(end ? L('Hi Qiu, I saw the Casa Maresol tour and want the $799 Christmas price.','Hola Qiu, vi el tour de Casa Maresol y quiero el precio de Navidad de US$799.') + me : L('Hi Qiu, could you send me a private link to the Casa Maresol tour?','Hola Qiu, ¿me envían un enlace privado para ver el tour de Casa Maresol?') + me);
  const d = $('#gate'); if (!d.open) d.showModal();
}
function passUI() {
  const n = $('#passNote'), b = $('#start'), r = P.state === 'ready';
  b.textContent = r ? L('Open your private tour','Abrir tu tour privado') : L(EN.start, ES.start);
  n.hidden = !r; if (r) n.textContent = L(`Prepared for ${P.who}. It opens once and stays open for ${P.min} minutes.`, `Preparado para ${P.who}. Se abre una sola vez y dura ${P.min} minutos.`);
}
async function passInit() {
  const s = keep.get();
  try {
    if (s) { const r = await rpc('tour_sesion', { sesion_id:s }); if (r.ok) { grant(r); passUI(); return; } keep.set(''); }
    if (P.pass) { const r = await rpc('tour_ver', { pase:P.pass }); P.who = r.empresa; P.min = r.minutos; P.state = r.ok ? 'ready' : 'used'; }
  } catch { if (P.pass) P.state = 'error'; }
  passUI();
}

/* ---------- idioma ---------- */
function speak() {
  const D = lang === 'es' ? ES : EN; document.documentElement.lang = lang;
  document.querySelectorAll('[data-t]').forEach(e => { if (D[e.dataset.t]) e.textContent = D[e.dataset.t]; });
  document.querySelectorAll('[data-t-aria]').forEach(e => D[e.dataset.tAria] && e.setAttribute('aria-label', D[e.dataset.tAria]));
  document.querySelectorAll('[data-t-alt]').forEach(e => { if (D[e.dataset.tAlt]) e.alt = D[e.dataset.tAlt]; });
  const b = $('#lang'); b.textContent = lang === 'es' ? 'EN' : 'ES'; b.setAttribute('aria-label', lang === 'es' ? 'Switch to English' : 'Cambiar a español');
  $('#wa').href = 'https://wa.me/584248831167?text=' + encodeURIComponent(L('Hi Qiu, I saw Casa Maresol and want the $799 Christmas price for my rental. My listing: ', 'Hola Qiu, vi Casa Maresol y quiero el precio de Navidad de US$799 para mi propiedad. Mi anuncio: '));
  pins(); ui(); passUI(); tick(); if (S.on) spots(); cal();
}
$('#lang').onclick = () => { lang = lang === 'es' ? 'en' : 'es'; speak(); };

/* ---------- inicio ---------- */
addEventListener('resize', size); new IntersectionObserver(e => { seen = e[0].isIntersecting; dirty = true; }).observe(stage);
speak(); size(); requestAnimationFrame(frame);
const h = location.hash.slice(1);
const ready = passInit();
if (gl) show('living', 'day').then(() => ready).then(() => { if (ROOMS[h] && open()) enter(h); }); else stage.classList.add('nogl');
window.__tour = { S, enter, exit, show };
})();
