/* Página de cada propiedad: portada que entra a la casa con el scroll, tour a pie, maqueta, medidas, luz y fechas. */
import { crearTour } from './tour3d.js';
const D = JSON.parse(document.getElementById('datos').textContent), $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, tactil = matchMedia('(pointer:coarse)').matches, q = new URLSearchParams(location.search);
/* true: cualquiera entra al recorrido sin pase. false: vuelve a pedir el pase privado de un solo uso. */
const LIBRE = true, EMBED = q.has('embed');
let lang = q.get('lang') || D.lang || (/^es/i.test(navigator.language) ? 'es' : 'en'); if (lang !== 'es') lang = 'en';
const L = (en, es) => lang === 'es' ? es : en, li = () => lang === 'es' ? 1 : 0, N = k => D.nodos[k][li()], F = k => D.nodos[k][2 + li()];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, espera = ms => new Promise(r => setTimeout(r, ms));
const WA = t => 'https://wa.me/584248831167?text=' + encodeURIComponent(t);
const stage = $('#stage'), cv = $('#view'), hero = $('#tour'); let T = null, dentro = false, medida = null, paseo = null, giro = null, p = 0, pv = 0, entrando = false, fallo = false;

/* ---------- motor ---------- */
const lista = crearTour({ canvas: cv, base: D.base, fondo: [D.col.f0, D.col.f1], tinte: D.col.tin, calm, onFrame: capas, onNodo: nodo }).then(async t => {
  T = t; window.__tour = t; t.S.az = D.az; tapS.x = performance.now(); desplaza(); etiquetas(); pv = p; portada(true); await t.atlas; stage.classList.add('viva'); await t.construye(calm ? 1 : 2300); return t;
}).catch(e => { fallo = true; stage.classList.add('nogl'); passUI(); $('#cap0 .lead').textContent = L('This device can’t show the 3D view, so here are the rooms in photos.', 'Este equipo no muestra la vista 3D; aquí tienes los espacios en fotos.'); console.warn('tour', e); return null; });

function desplaza() { if (!T) return; const an = innerWidth >= 900; T.S.ox = an ? D.ox : 0; const f = D.zoom || 1; T.S.oy = an ? -.03 : .5; T.S.d = an ? Math.max(1.24, 1.95 - innerWidth / innerHeight * .34) * f : 1.42 * (f > 1 ? 1.12 : 1); T.toque(); }
/* portada: 0 maqueta · .1-.58 vuelo hacia la sala · .66-.92 del día al atardecer */
const AZ = D.az, tapS = { x: 0 };
function portada(ya) {
  if (!T || dentro || entrando) return; const S = T.S; if (S.B !== D.ini || S.t || len2(S.p, T.pos(D.ini)) > .01) { T.corta('anda'); T.corta('mira'); T.corta('vuelo'); S.A = S.B = D.ini; S.t = 0; S.p = T.pos(D.ini); }
  const v = 1 - sm(.08, .58, pv); S.vuelo = v; S.m = sm(.02, .3, v); if (v < .001) { S.vuelo = null; S.m = 0; }
  S.gira = 0; if (pv < .06) { if (!tapS.on && !calm) tapS.x ||= performance.now(); } else { const d = ((AZ - S.az + 540) % 360) - 180; S.az += d * .1; } S.el = 38; S.lat = -4; S.lon = T.NOD[D.ini][3] - 14 + 30 * sm(.5, 1, pv); const lu = sm(.68, .9, pv); if (Math.abs(lu - S.lum) > .002) T.luz(lu); if (pv > .3) T.nitido(); stage.classList.toggle('osc', lu > .45); stage.classList.toggle('aire', S.m > .6); T.toque();
}
const len2 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
function progreso() { const r = hero.getBoundingClientRect(), h = r.height - innerHeight; p = h > 10 ? clamp(-r.top / h) : 0; }
let ultC = 0; (function ciclo(ahora = 0) { requestAnimationFrame(ciclo); const paso = 1 - Math.exp(-Math.min(400, ahora - ultC) / 115); ultC = ahora; if (dentro || entrando || calm) return; progreso(); if (T && pv < .06 && !tapS.on && T.S.m > .9) { const S = T.S, z = AZ + 24 * Math.sin((performance.now() - tapS.x) / 7200), d = ((z - S.az + 540) % 360) - 180; S.az += d * paso * .22; T.toque(); } const d = p - pv; if (Math.abs(d) > .0004) { pv += d * paso; portada(); } else if (pv !== p) { pv = p; portada(); } const a = 1 - sm(.03, .13, pv), b = sm(.2, .28, pv) * (1 - sm(.46, .54, pv)), c = sm(.62, .7, pv); fase('#cap0', a); fase('#cap1', b); fase('#cap2', c); })();
function fase(s, v) { const e = $(s); if (!e || e._v === v) return; e._v = v; e.style.opacity = v; e.style.transform = `translateY(${(1 - v) * 14}px)`; e.style.visibility = v < .02 ? 'hidden' : 'visible'; }

/* ---------- capas HTML sobre el canvas ---------- */
let eti = [];
function etiquetas() { const b = $('#eti'); b.textContent = ''; eti = T.KEYS.map(k => { const e = document.createElement('button'); e.type = 'button'; e.className = 'eti'; e.textContent = N(k); e.onclick = () => entraEn(k); b.append(e); return { k, e }; }); }
function capas(S) {
  const ver = dentro && S.m > .92 && S.vuelo == null; $('#eti').hidden = !ver;
  if (ver) { const v = eti.map(o => { const [x, y] = T.NOD[o.k]; return { o, s: T.proy([x, y, 1.1]) }; }).filter(a => a.s).sort((a, b) => b.s[1] - a.s[1]), puesto = []; for (const { o, s } of v) { let y = s[1]; for (const q of puesto) if (Math.abs(q[0] - s[0]) < 104 && Math.abs(q[1] - y) < 40) y = q[1] - 40; puesto.push([s[0], y]); o.e.style.transform = `translate(-50%,-50%) translate(${s[0].toFixed(1)}px,${y.toFixed(1)}px)`; } }
  if (medida) linea();
  if (dentro) { const g = $('#yo'); if (g && S.m < .5) { const [x, y] = aPlano(S.p); g.setAttribute('transform', `translate(${x} ${y}) rotate(${S.lon})`); g.style.display = ''; } else if (g) g.style.display = 'none'; }
}
const [px0, px1, py0, py1] = D.plano, PW = 100, PH = 100 * (py1 - py0) / (px1 - px0), aPlano = a => [(a[0] - px0) / (px1 - px0) * PW, (py1 - a[1]) / (py1 - py0) * PH];
let aviso; function di(t, ms = 3600) { const e = $('#hint'); clearTimeout(aviso); e.textContent = t; e.hidden = !t; if (ms) aviso = setTimeout(() => { e.hidden = true; }, ms); }
function nodo(k) { $$('#rooms button').forEach(b => { const on = b.dataset.k === k; b.setAttribute('aria-pressed', on); if (on && dentro) { const c = $('#rooms'); c.scrollTo({ left: b.offsetLeft - c.clientWidth / 2 + b.offsetWidth / 2, behavior: calm ? 'auto' : 'smooth' }); } }); $$('.mpin').forEach(b => b.classList.toggle('on', b.dataset.k === k)); if (dentro) { $('#donde').textContent = N(k); $('#que').textContent = F(k); $('#say').textContent = N(k) + '. ' + F(k); } }

/* ---------- entrar y salir ---------- */
let desde = 0;
async function enter(k) {
  if (dentro || entrando) return; if (fallo) { if (!k) { $('#rooms-s').scrollIntoView(); return; } let d = $('#foto'); if (!d) { d = document.createElement('dialog'); d.id = 'foto'; d.innerHTML = '<img alt="">'; d.onclick = () => d.close(); document.body.append(d); } d.firstChild.src = D.base + 'img/' + k + '.webp'; d.firstChild.alt = N(k); d.showModal(); return; } if (!T) { stage.classList.add('carga'); await lista; stage.classList.remove('carga'); if (!T) return; }
  if (!open()) { if (!(await redeem())) return; }
  entrando = true; desde = scrollY; const S = T.S; T.corta('corte'); S.cut = 99; S.gira = 0; S.vx = S.vy = 0; dentro = true; document.body.classList.add('in'); $('#ui').hidden = false; ['#cap0', '#cap1', '#cap2'].forEach(s => { $(s).inert = true; }); T.medir(); S.on = true; S.ox = S.oy = 0; S.d = 1; if (innerWidth < 700) $('#mini').classList.remove('ab');
  if (S.m > .01) await T.vuela(0, 1500); S.vuelo = null; S.m = 0; const lu = +$('#sol').value / 100; T.luz(lu); entrando = false; nodo(S.B); T.nitido(); T.ir(k || S.B, { mirar: true }); cv.focus({ preventScroll: true });
  if (!enter.ya) { enter.ya = 1; di(tactil ? L('Tap the floor to walk. Drag to look around.', 'Toca el piso para caminar. Arrastra para mirar.') : L('Click the floor to walk. Drag to look around.', 'Haz clic en el piso para caminar. Arrastra para mirar.'), 5200); }
}
function exit(to) {
  if (!dentro) return; if (EMBED) return maqueta(); para(); mide(false); apagaGiro(); T.corta('anda'); T.corta('mira'); T.corta('vuelo'); const S = T.S; S.on = false; S.cur = null; S.vx = S.vy = 0; dentro = false; document.body.classList.remove('in'); $('#ui').hidden = true; di('', 0); ['#cap0', '#cap1', '#cap2'].forEach(s => { $(s).inert = false; }); marca(false); desplaza(); T.medir();
  if (typeof to === 'string') $(to).scrollIntoView({ behavior: 'instant' }); else scrollTo({ top: desde, behavior: 'instant' }); progreso(); pv = p; if (calm) { S.m = 1; S.vuelo = null; T.luz(0); T.toque(); } else portada(true); $('#start').focus({ preventScroll: true });
}
const marca = on => { $('#bMaq').setAttribute('aria-pressed', on); document.body.classList.toggle('maq', on); };
async function maqueta() { para(); mide(false); if (T.S.m > .5) return entraEn(T.S.B); marca(true); T.S.az = AZ; T.S.el = 44; $('#donde').textContent = D.nombre; $('#que').textContent = L('Drag to turn it. Pick a room to drop in.', 'Arrastra para girarla. Elige un espacio para entrar.'); await T.vuela(1, 1900); }
async function entraEn(k) { para(); if (T.S.m > .3) { const S = T.S; T.corta('vuelo'); S.A = S.B = k; S.t = 0; S.p = T.pos(k); S.lon = T.NOD[k][3]; S.lat = -4; S.vuelo ??= S.m; marca(false); nodo(k); await T.vuela(0, 1700); } else { nodo(k); await T.ir(k); } }

/* ---------- mirar, caminar, medir ---------- */
const pt = new Map(); let pin = 0, mov = 0, abajo = 0;
cv.addEventListener('pointerdown', e => { if (!T || entrando) return; if (!dentro) { if (e.pointerType === 'mouse' && pv < .06) tapS.on = true; else if (pv >= .06) return; } pt.set(e.pointerId, [e.clientX, e.clientY, performance.now()]); try { cv.setPointerCapture(e.pointerId); } catch {} mov = 0; abajo = performance.now(); T.S.vx = T.S.vy = 0; T.corta('mira'); para(); cv.classList.add('ase'); });
cv.addEventListener('pointermove', e => {
  if (!T) return; const S = T.S, r = pt.get(e.pointerId); if (!r) { if (dentro && !tactil && T.parado() && S.m < .5) { sobre = [e.clientX, e.clientY]; } return; }
  if (pt.size === 2) { r[0] = e.clientX; r[1] = e.clientY; const [a, b] = [...pt.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pin) zoom(pin / d); pin = d; mov = 99; return; }
  const x = e.clientX - r[0], y = e.clientY - r[1], t = performance.now(), dt = Math.max(8, t - r[2]); mov += Math.abs(x) + Math.abs(y); r[0] = e.clientX; r[1] = e.clientY; r[2] = t;
  if (S.m > .5) { const k = .28; S.az += x * k; if (dentro) S.el = clamp(S.el + y * k * .7, 12, 86); S.vx = S.vx * .5 + x * k / dt * .5; S.vy = dentro ? S.vy * .5 + y * k * .7 / dt * .5 : 0; } else if (dentro) { const k = S.fov / Math.max(cv.clientHeight, 480) * 1.05; S.lon -= x * k; S.lat = clamp(S.lat + y * k, -74, 74); S.vx = S.vx * .5 - x * k / dt * .5; S.vy = S.vy * .5 + y * k / dt * .5; }
  S.cur = null; T.toque();
});
const suelta = e => { const r = pt.get(e.pointerId); pt.delete(e.pointerId); pin = 0; if (pt.size) return; cv.classList.remove('ase'); tapS.on = false; if (!T || !r) return; if (calm || performance.now() - r[2] > 70) T.S.vx = T.S.vy = 0; if (e.type === 'pointerup' && mov < 7 && performance.now() - abajo < 600) clic(e.clientX, e.clientY); };
cv.addEventListener('pointerup', suelta); cv.addEventListener('pointercancel', suelta); cv.addEventListener('pointerleave', () => { sobre = null; if (T) { T.S.cur = null; T.toque(); } });
let sobre = null, ultS = 0; (function mira() { requestAnimationFrame(mira); if (!sobre || !dentro || performance.now() - ultS < 32) return; ultS = performance.now(); const b = cv.getBoundingClientRect(), h = T.toca(sobre[0] - b.left, sobre[1] - b.top); T.S.cur = h; const k = h && !medida ? T.haciaPunto(h.p) : null; T.S.meta = k; cv.style.cursor = medida ? 'crosshair' : k ? 'pointer' : 'grab'; })();
function clic(cx, cy) {
  if (!dentro) return; const b = cv.getBoundingClientRect(), x = cx - b.left, y = cy - b.top, h = T.toca(x, y), S = T.S; if (S.m > .5) { let k = null, bs = 1e9; if (h) for (const n of T.KEYS) { const d = len2(T.NOD[n], h.p); if (d < bs) { bs = d; k = n; } } if (k && bs < 6) entraEn(k); return; }
  if (medida) { if (!h) return di(L('Pick a wall, the floor or a piece of furniture.', 'Marca una pared, el piso o un mueble.'), 0); if (medida.length >= 2) medida.length = 0; medida.push(h.p); linea(); di(medida.length === 1 ? L('Now pick the second point.', 'Ahora marca el segundo punto.') : '', medida.length === 1 ? 0 : 1); return; }
  const d = h ? h.p : (() => { const f = T.rayoEn(x, y); return [S.p[0] + f[0] * 6, S.p[1] + f[1] * 6, 0]; })(), k = T.haciaPunto(d); if (k) { nodo(k); T.ir(k, { mirar: false }); sobre = null; S.cur = null; } else di(L('Nothing further that way. Try another direction.', 'Por ahí no hay más. Prueba otra dirección.'), 1800);
}
const zoom = f => { const S = T.S; if (S.m > .5) S.d = clamp(S.d * f, .45, 1.6); else S.fov = clamp(S.fov * f, 40, 92); T.toque(); };
stage.addEventListener('wheel', e => { if (!dentro) return; e.preventDefault(); zoom(Math.exp(e.deltaY * .0011)); }, { passive: false });
function mide(on) { if (on === undefined) on = !medida; medida = on ? [] : null; $('#bMed').setAttribute('aria-pressed', !!on); $('#linea').innerHTML = ''; $('#cota').hidden = true; if (on) { para(); if (T.S.m > .5) { entraEn(T.S.B); medida = []; $('#bMed').setAttribute('aria-pressed', true); } di(L('Pick two points and see the distance.', 'Marca dos puntos y mira la distancia.'), 0); } else if (T) { di('', 0); T.toque(); } }
function linea() {
  const g = $('#linea'), c = $('#cota'), v = medida.map(a => T.proy(a)); if (!v.length || v.some(a => !a)) { g.innerHTML = ''; c.hidden = true; return; }
  g.innerHTML = (v[1] ? `<path d="M${v[0][0]} ${v[0][1]}L${v[1][0]} ${v[1][1]}"/>` : '') + v.map(a => `<circle cx="${a[0]}" cy="${a[1]}" r="6"/>`).join(''); c.hidden = !v[1]; if (v[1]) { const a = medida, m = Math.hypot(a[0][0] - a[1][0], a[0][1] - a[1][1], a[0][2] - a[1][2]), pl = Math.round(m / .0254), t = `${m.toLocaleString(lang === 'es' ? 'es' : 'en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} m · ${Math.floor(pl / 12)} ft ${pl % 12} in`; if (c.textContent !== t) c.textContent = t; c.style.transform = `translate(-50%,-150%) translate(${(v[0][0] + v[1][0]) / 2}px,${(v[0][1] + v[1][1]) / 2}px)`; }
}

/* ---------- recorrido guiado, sol, giroscopio, teclado ---------- */
async function recorre() {
  if (paseo) return para(); mide(false); if (T.S.m > .5) await entraEn(D.orden[0]); const me = paseo = {}; $('#bPas').setAttribute('aria-pressed', true); document.body.classList.add('paseo');
  for (const k of D.orden) { nodo(k); await T.ir(k, { mirar: true, lento: 1.35 }); if (paseo !== me) return; const S = T.S, a = S.lon; await T.anima(4600, t => { S.lon = a + 34 * (t * t * (3 - 2 * t)); }, 'mira'); if (paseo !== me) return; }
  para(); maqueta();
}
function para() { if (!paseo) return; paseo = null; T.corta('mira'); $('#bPas').setAttribute('aria-pressed', false); document.body.classList.remove('paseo'); }
$('#sol').addEventListener('input', e => { const v = e.target.value / 100; T.luz(v); solTxt(); });
function solTxt() { const v = +$('#sol').value; $('#sol').setAttribute('aria-valuetext', v < 20 ? L('Day', 'Día') : v > 80 ? L('Sunset', 'Atardecer') : L('Late afternoon', 'Final de la tarde')); $('#sol').style.setProperty('--v', v + '%'); }
$$('[data-sol]').forEach(b => b.onclick = () => { const s = $('#sol'), a = +s.value, z = +b.dataset.sol; T.corta('sol'); T.anima(1500, t => { s.value = a + (z - a) * t * t * (3 - 2 * t); T.luz(s.value / 100); solTxt(); }, 'sol'); });
let g0 = null; const oye = e => { if (e.alpha == null || !dentro || T.S.m > .5) return; const h = e.webkitCompassHeading ?? -e.alpha, v = (e.beta - 90); if (!g0) g0 = [h - T.S.lon]; T.S.lon = h - g0[0]; T.S.lat = clamp(v, -70, 70); T.toque(); };
async function giroscopio() { if (giro) return apagaGiro(); try { if (window.DeviceOrientationEvent && DeviceOrientationEvent.requestPermission) { if (await DeviceOrientationEvent.requestPermission() !== 'granted') return; } } catch { return; } giro = 1; g0 = null; addEventListener('deviceorientation', oye); $('#bGir').setAttribute('aria-pressed', true); di(L('Move your phone to look around.', 'Mueve el teléfono para mirar.')); }
function apagaGiro() { if (!giro) return; giro = null; removeEventListener('deviceorientation', oye); $('#bGir').setAttribute('aria-pressed', false); }
if (tactil && window.DeviceOrientationEvent) $('#bGir').hidden = false;
addEventListener('keydown', e => {
  if (!dentro || e.target.matches('input') || $('#gate').open) return; const S = T.S; if (e.key === 'Escape') { if (medida) return mide(false); return exit(); }
  const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; if ({ m: 1 }[k]) return maqueta(); const gl = { ArrowLeft: -24, a: -24, ArrowRight: 24, d: 24 }[k]; if (gl) { e.preventDefault(); para(); if (S.m > .5) T.anima(260, () => { S.az += gl * .06; }); else T.gira(S.lon + gl, S.lat, 260); return; }
  const an = { ArrowUp: 1, w: 1, ArrowDown: -1, s: -1 }[k]; if (an && S.m < .5) { e.preventDefault(); para(); const r = S.lon * Math.PI / 180, h = [S.p[0] + Math.sin(r) * 3.4 * an, S.p[1] + Math.cos(r) * 3.4 * an, 0], n = T.haciaPunto(h); if (n) { nodo(n); T.ir(n, { mirar: false }); } }
});
$('#start').onclick = () => enter(); $('#start2').onclick = () => enter(D.ini); $('#exit').onclick = () => exit(); $('#toDates').onclick = () => exit('#dates'); $('#bMaq').onclick = maqueta; $('#bMed').onclick = () => mide(); $('#bPas').onclick = recorre; $('#bGir').onclick = giroscopio; $('#gateX').onclick = () => $('#gate').close(); $('#bPl').onclick = () => { const m = $('#mini'), o = m.classList.toggle('ab'); $('#bPl').setAttribute('aria-expanded', o); };

/* ---------- plano, fotos, comparación ---------- */
function pinta() {
  const r = $('#rooms'); r.textContent = ''; for (const k of D.orden) { const b = document.createElement('button'); b.type = 'button'; b.dataset.k = k; b.textContent = N(k); b.onclick = () => { mide(false); entraEn(k); }; r.append(b); }
  for (const [box, cls] of [['#pins', 'pin'], ['#mpins', 'mpin']]) { const b = $(box); b.textContent = ''; for (const k of D.orden) { const c = aPlano(D.red[k]), x = clamp(c[0], 3, 97), y = clamp(c[1], PH * .05, PH * .97), e = document.createElement('button'); e.type = 'button'; e.className = cls; e.dataset.k = k; e.style.left = x + '%'; e.style.top = y / PH * 100 + '%'; e.setAttribute('aria-label', N(k)); if (cls === 'pin') e.innerHTML = '<i></i><span></span>', e.lastChild.textContent = N(k); e.onclick = () => cls === 'pin' ? enter(k) : entraEn(k); b.append(e); } }
  $$('[data-foto]').forEach(b => { const k = b.dataset.foto; b.onclick = () => enter(k); b.querySelector('b').textContent = N(k); b.querySelector('span').textContent = F(k); }); if (T) { etiquetas(); nodo(T.S.B); }
}
const cmp = $('#cmp'); if (cmp) { const f = () => $('#cmpB').style.setProperty('--x', cmp.value + '%'); cmp.addEventListener('input', f); f(); }

/* ---------- fechas ---------- */
const now = new Date(); now.setHours(0, 0, 0, 0); let mo = new Date(now.getFullYear(), now.getMonth(), 1), A = null, B = null; const rate = d => (d.getDay() === 5 || d.getDay() === 6) ? D.finde : D.noche, usd = n => (lang === 'es' ? 'US$' : '$') + n.toLocaleString('en-US');
function cal() {
  if (!$('#cal')) return;
  const loc = lang === 'es' ? 'es' : 'en-US', c = $('#cal'), y = mo.getFullYear(), m = mo.getMonth(); let t = mo.toLocaleDateString(loc, { month: 'long', year: 'numeric' }); t = t[0].toUpperCase() + t.slice(1);
  c.innerHTML = `<div class="cal-h"><button type="button" aria-label="${L('Previous month', 'Mes anterior')}" ${mo <= now ? 'disabled' : ''}><svg class="i" viewBox="0 0 24 24"><path d="m15 18-6-6 6-6"/></svg></button><span aria-live="polite">${t}</span><button type="button" aria-label="${L('Next month', 'Mes siguiente')}"><svg class="i" viewBox="0 0 24 24"><path d="m9 18 6-6-6-6"/></svg></button></div><div class="cal-g"></div>`;
  const [a, n] = c.querySelectorAll('.cal-h button'); a.onclick = () => { mo = new Date(y, m - 1, 1); cal(); }; n.onclick = () => { mo = new Date(y, m + 1, 1); cal(); }; const g = c.querySelector('.cal-g'); for (let i = 0; i < 7; i++) { const e = document.createElement('i'); e.textContent = new Date(2026, 1, 1 + i).toLocaleDateString(loc, { weekday: 'short' }).slice(0, 3); g.append(e); }
  const first = mo.getDay(), days = new Date(y, m + 1, 0).getDate(); for (let d = 1; d <= days; d++) { const day = new Date(y, m, d), b = document.createElement('button'); b.type = 'button'; b.textContent = d; if (d === 1) b.style.gridColumnStart = first + 1; b.disabled = day < now; b.setAttribute('aria-label', day.toLocaleDateString(loc, { weekday: 'long', day: 'numeric', month: 'long' })); const v = +day; if (A && v === +A) b.className = 'a' + (B ? ' r' : ''); else if (B && v === +B) b.className = 'b'; else if (A && B && v > A && v < B) b.className = 'mid'; b.setAttribute('aria-pressed', !!b.className); b.onclick = () => { if (!A || B || day <= A) { A = day; B = null; } else B = day; cal(); const f = [...$('#cal').querySelectorAll('.cal-g button')][d - 1]; f && f.focus(); }; g.append(b); } bill(loc);
}
function bill(loc) {
  const b = $('#bill'), a = $('#ask'), fmt = d => d.toLocaleDateString(loc, { weekday: 'short', day: 'numeric', month: 'short' }); b.textContent = ''; const row = (k, v, c = '') => { const r = document.createElement('div'), x = document.createElement('dt'), z = document.createElement('dd'); x.textContent = k; z.textContent = v; r.className = c; r.append(x, z); b.append(r); };
  let msg = L(`Hi Qiu, I tried ${D.nombre} and want this for my rental.`, `Hola Qiu, probé ${D.nombre} y quiero esto para mi propiedad.`);
  if (A && B) { let n = 0, s = 0; for (let d = new Date(A); d < B; d.setDate(d.getDate() + 1)) { n++; s += rate(d); } row(`${fmt(A)} – ${fmt(B)}`, `${n} ${n > 1 ? L('nights', 'noches') : L('night', 'noche')}`); row(L('Nights', 'Noches'), usd(s)); row(L('Cleaning', 'Limpieza'), usd(D.limp)); row(L('Sample total', 'Total de muestra'), usd(s + D.limp), 'sum'); msg = L(`Sample request from the ${D.nombre} concept: ${fmt(A)} to ${fmt(B)}, ${n} nights. I want this for my rental.`, `Solicitud de prueba del concepto ${D.nombre}: ${fmt(A)} al ${fmt(B)}, ${n} noches. Quiero esto para mi propiedad.`); a.textContent = L('Send the sample request', 'Enviar la solicitud de prueba'); }
  else { row(L('Check-in', 'Entrada'), A ? fmt(A) : L('Pick a day', 'Elige un día')); row(L('Check-out', 'Salida'), L('Pick a day', 'Elige un día')); a.textContent = D.t.askEmpty[li()]; } a.href = WA(msg);
}

/* ---------- pase privado: cada enlace se abre una sola vez ---------- */
const API = window.TOUR_API || 'https://yzrhuwxfjfxzvybajyoc.supabase.co/rest/v1/rpc/', KEY = 'sb_publishable_mU7mmS_DopRoNy4Io9sEMA_49jZzVi2';
const rpc = (f, b) => fetch(API + f, { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: KEY }, body: JSON.stringify(b) }).then(r => { if (!r.ok) throw r.status; return r.json(); });
const keep = { get() { try { return localStorage.getItem('maresol'); } catch { return null; } }, set(v) { try { v ? localStorage.setItem('maresol', v) : localStorage.removeItem('maresol'); } catch {} } };
const P = { pass: q.get('v'), who: '', min: 60, state: 'none', until: 0 }, open = () => LIBRE || P.until > Date.now();
function grant(r) { P.state = 'open'; P.who = r.empresa || P.who; P.until = Date.now() + r.segundos * 1000; tick(); }
function tick() { const el = $('#left'); clearTimeout(tick.t); if (LIBRE) { el.hidden = true; return; } if (open()) { const m = Math.ceil((P.until - Date.now()) / 6e4); el.hidden = m > 600; el.textContent = m + ' min'; el.setAttribute('aria-label', L(`${m} minutes left`, `Quedan ${m} minutos`)); tick.t = setTimeout(tick, 1e4); } else if (P.state === 'open') { P.state = 'ended'; keep.set(''); el.hidden = true; if (dentro) exit(); passUI(); gate(); } }
let asking = false;
async function redeem() { if (P.state !== 'ready') { gate(); return false; } if (asking) return false; asking = true; stage.classList.add('carga'); try { const r = await rpc('tour_abrir', { pase: P.pass }); if (r.ok) { keep.set(r.sesion); grant(r); history.replaceState(null, '', location.pathname + '?lang=' + lang + location.hash); } else P.state = 'used'; } catch { P.state = 'error'; } asking = false; stage.classList.remove('carga'); passUI(); if (!open()) gate(); return open(); }
function gate() {
  const t = { none: [L('The walk-through opens with a private link', 'El recorrido se abre con un enlace privado'), L('We send one link per host, and it opens once. Write to us on WhatsApp and we’ll send yours.', 'Enviamos un enlace por anfitrión y se abre una sola vez. Escríbenos por WhatsApp y te mandamos el tuyo.')], used: [L('This private link was already used', 'Este enlace privado ya se usó'), L('Each link opens once. If you’d like another look, or want to show it to a partner, ask us for a new one.', 'Cada enlace se abre una sola vez. Si quieres verlo de nuevo o mostrárselo a un socio, pídenos otro.')], ended: [L('Your private view has ended', 'Tu vista privada terminó'), L('Want this for your rental? The Christmas price is $799 for one property. Regular price $1,000.', '¿Quieres esto para tu propiedad? El precio de Navidad es US$799 por una propiedad. Precio regular: US$1,000.')], error: [L('We couldn’t check your link', 'No pudimos comprobar tu enlace'), L('Your link has not been used. Check your connection, reload the page and try again.', 'Tu enlace no se ha gastado. Revisa tu conexión, recarga la página e inténtalo otra vez.')] }[P.state]; if (!t) return;
  $('#gateH').textContent = t[0]; $('#gateP').textContent = t[1]; const w = $('#gateWa'), fin = P.state === 'ended', me = P.who ? L(` This is ${P.who}.`, ` Somos ${P.who}.`) : ''; w.textContent = fin ? L('Get the $799 price', 'Quiero el precio de US$799') : L('Ask for a link on WhatsApp', 'Pedir un enlace por WhatsApp'); w.href = WA((fin ? L(`Hi Qiu, I saw the ${D.nombre} tour and want the $799 Christmas price.`, `Hola Qiu, vi el tour de ${D.nombre} y quiero el precio de Navidad de US$799.`) : L(`Hi Qiu, could you send me a private link to the ${D.nombre} tour?`, `Hola Qiu, ¿me envían un enlace privado para ver el tour de ${D.nombre}?`)) + me); const d = $('#gate'); if (!d.open) d.showModal();
}
function passUI() { const r = P.state === 'ready', n = $('#passNote'); for (const b of [$('#start'), $('#start2')]) b.textContent = fallo ? L('See the rooms', 'Ver los espacios') : r ? L('Open your private tour', 'Abrir tu tour privado') : D.t[b.id][li()]; n.hidden = !r || fallo; if (r) n.textContent = L(`Prepared for ${P.who}. It opens once and stays open for ${P.min} minutes.`, `Preparado para ${P.who}. Se abre una sola vez y dura ${P.min} minutos.`); }
async function passInit() { if (LIBRE) { passUI(); return; } const s = keep.get(); try { if (s) { const r = await rpc('tour_sesion', { sesion_id: s }); if (r.ok) { grant(r); passUI(); return; } keep.set(''); } if (P.pass) { const r = await rpc('tour_ver', { pase: P.pass }); P.who = r.empresa; P.min = r.minutos; P.state = r.ok ? 'ready' : 'used'; } } catch { if (P.pass) P.state = 'error'; } passUI(); }

/* ---------- idioma e inicio ---------- */
function habla() {
  document.documentElement.lang = lang; $$('[data-t]').forEach(e => { e.textContent = D.t[e.dataset.t][li()]; }); $$('[data-ta]').forEach(e => e.setAttribute('aria-label', D.t[e.dataset.ta][li()])); $$('[data-tt]').forEach(e => { e.alt = D.t[e.dataset.tt][li()]; }); const b = $('#lang'); b.textContent = lang === 'es' ? 'EN' : 'ES'; b.setAttribute('aria-label', lang === 'es' ? 'Switch to English' : 'Cambiar a español');
  if ($('#buy')) $('#buy').href = 'https://qiuos.page.gd/tour3d?lang=' + lang;
  $('#wa').href = WA(D.msg ? D.msg[li()] : L(`Hi Qiu, I saw ${D.nombre} and have a question about the $799 tour for my rental. My listing: `, `Hola Qiu, vi ${D.nombre} y tengo una pregunta sobre el tour de US$799 para mi propiedad. Mi anuncio: `)); $$('[data-ir]').forEach(a => { a.href = a.dataset.ir + '?lang=' + lang; }); pinta(); passUI(); tick(); cal(); solTxt();
}
async function comparte() {
  const u = new URL(location.pathname, location.href); u.searchParams.set('lang', lang); if (T && T.S.m < .5) u.searchParams.set('en', T.S.B); const url = u.href, t = `${D.nombre}${T && T.S.m < .5 ? ' · ' + N(T.S.B) : ''}`;
  if (tactil && navigator.share) { try { await navigator.share({ title: t, url }); return; } catch (e) { if (e.name === 'AbortError') return; } }
  try { await navigator.clipboard.writeText(url); di(L('Link copied. It opens right on this spot.', 'Enlace copiado. Se abre justo en este punto.')); } catch { di(url, 9000); }
}
$('#bCom').onclick = comparte;
/* ?en=cocina abre el tour parado en ese punto; ?embed lo muestra solo, para incrustarlo en otra pagina */
const directo = D.orden.includes(q.get('en')) ? q.get('en') : EMBED ? D.ini : null; if (EMBED) document.body.classList.add('embed'); if (directo) lista.then(t => t && enter(directo));
$('#lang').onclick = () => { lang = lang === 'es' ? 'en' : 'es'; habla(); }; addEventListener('resize', () => { if (!dentro) desplaza(); });
habla(); passInit(); window.__sitio = { enter, exit, maqueta, mide, recorre, entraEn, clic, get medida() { return medida; }, P };
