'use strict';
const TEMAS = [['cripto', 'Cripto', '#07080f', 1], ['dubai', 'Dubái', '#0b0d17', 1], ['deportivo', 'Deportivo', '#05080c', 1], ['helicoptero', 'Helicóptero', '#130c22', 1], ['oficina', 'Oficina', '#07100e', 1], ['foto', 'Tu foto', '#08090a', 1], ['grafito', 'Grafito', '#101318'], ['medianoche', 'Medianoche', '#0a1020'], ['ciruela', 'Ciruela', '#141019'], ['bosque', 'Bosque', '#0c1310'], ['negro', 'Negro', '#000000']], TEMA = 'miplata-tema', FOTO = 'miplata-foto';
const miTema = () => { try { const t = localStorage.getItem(TEMA); return TEMAS.some(x => x[0] === t) && (t !== 'foto' || miFoto()) ? t : 'grafito'; } catch { return 'grafito'; } };
const miFoto = () => { try { const x = JSON.parse(localStorage.getItem(FOTO)); return /^data:image\/jpeg;base64,[A-Za-z0-9+\/=]+$/.test(x?.src) && Number.isFinite(x.tono) ? x : null; } catch { return null; } };
function ponTema(t) { const R = document.documentElement, x = miFoto(); if (x) { R.style.setProperty('--mifoto', `url(${x.src})`); R.style.setProperty('--acf', `oklch(.83 .105 ${x.tono})`); } R.toggleAttribute('data-escena', !!TEMAS.find(y => y[0] === t)[3]); R.dataset.tema = t; document.querySelector('meta[name=theme-color]').content = TEMAS.find(x => x[0] === t)[2]; }
ponTema(miTema());
const MARCA = '<svg class="marca" viewBox="0 0 512 512" aria-hidden="true"><path d="M130 372V222l92 88 160-168v230" fill="none" stroke="currentColor" stroke-width="56" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const $ = i => document.getElementById(i), h = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const mil = n => Math.abs(Math.round(n)).toLocaleString('en-US'), f = n => `${n < 0 && Math.round(n) ? '−' : ''}S/ ${mil(n)}`, ff = n => `${n < 0 ? '−' : ''}S/ ${Math.abs(n).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
const k = n => (n < 0 ? '−' : '') + (Math.abs(n) >= 1000 ? (Math.abs(n) / 1000).toFixed(1) + 'k' : Math.round(Math.abs(n)));
const MES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'], LARGO = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
// 'IZI*TIENDA UNO' -> 'Tienda Uno': sin el prefijo de quien cobra y sin gritar
const lindo = n => { const s = n.replace(/^(IZI|VM|DLC|MDOPAGO|NIUBIZ|PAYU|CULQI|DL)\s?\*\s?/i, ''); return s === s.toUpperCase() && /[A-Z]{4}/.test(s) ? s.toLowerCase().replace(/(^|[\s.(\-])(\p{L})/gu, (x, a, b) => a + b.toUpperCase()) : s; };
const nm = m => MES[+m.slice(5) - 1], nl = m => LARGO[+m.slice(5) - 1], suma = (l, g = x => x.v) => l.reduce((t, x) => t + g(x), 0), dos = n => String(n).padStart(2, '0');
const CAT = {Co: ['Comida', 1], Pa: ['Pareja', 2], Sa: ['Salidas', 2], Fa: ['Familia', 3], Pe: ['Personal', 4], Tr: ['Transporte', 5], Ca: ['Casa', 6], Es: ['Estudios', 7], SC: ['Sin clasificar', 0], De: ['Deuda', 8], Im: ['Imprevistos', 0]};
const GRU = [['Comida', 1, ['Co']], ['Salidas y pareja', 2, ['Pa', 'Sa']], ['Familia', 3, ['Fa']], ['Personal', 4, ['Pe']], ['Transporte', 5, ['Tr']], ['Casa', 6, ['Ca']], ['Estudios', 7, ['Es']], ['Sin clasificar', 0, ['SC']]];
const DIB = {ajustes: 'M12.220 2h-.440a2 2 0 0 0-2 2v.180a2 2 0 0 1-1 1.730l-.430.250a2 2 0 0 1-2 0l-.150-.080a2 2 0 0 0-2.730.730l-.220.380a2 2 0 0 0 .730 2.730l.150.100a2 2 0 0 1 1 1.720v.510a2 2 0 0 1-1 1.740l-.150.090a2 2 0 0 0-.730 2.730l.220.380a2 2 0 0 0 2.730.730l.150-.080a2 2 0 0 1 2 0l.430.250a2 2 0 0 1 1 1.730V20a2 2 0 0 0 2 2h.440a2 2 0 0 0 2-2v-.180a2 2 0 0 1 1-1.730l.430-.250a2 2 0 0 1 2 0l.150.080a2 2 0 0 0 2.730-.730l.220-.390a2 2 0 0 0-.730-2.730l-.150-.080a2 2 0 0 1-1-1.740v-.500a2 2 0 0 1 1-1.740l.150-.090a2 2 0 0 0 .730-2.730l-.220-.380a2 2 0 0 0-2.730-.730l-.150.080a2 2 0 0 1-2 0l-.430-.250a2 2 0 0 1-1-1.730V4a2 2 0 0 0-2-2zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z', correo: 'M3 6h18v13H3zM3 7l9 7 9-7', tema: 'M12 3a9 9 0 1 0 0 18c1.500 0 2-1 1.700-2.200-.4-1.600.5-2.800 2.300-2.800h2a3 3 0 0 0 3-3C21 7 17 3 12 3zM7.500 12h.01M9.500 7.800h.01M14.500 7.800h.01', De: 'M3 6.500h18v11.500H3zM3 10.500h18M6.500 14.500h4', Im: 'M12 3v2M4 13a8 8 0 0 1 16 0zM12 13v5a2 2 0 0 1-4 0', Co: 'M7 3v7a2 2 0 0 0 4 0V3M9 12v9M17 21v-7h-2V7c0-2 1-4 2-4z', Pa: 'M12 20s-8-4.7-8-10.3A4.4 4.4 0 0 1 12 7a4.4 4.4 0 0 1 8 2.7C20 15.300 12 20 12 20z', Sa: 'M5 4h14l-7 8zM12 12v8M8 20h8', Fa: 'M9 11a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7zM2.500 20c.5-4 3-6 6.500-6s6 2 6.500 6M16 4.500a3.300 3.300 0 0 1 0 6.200M18 14.500c2 .8 3.200 2.700 3.500 5.500', Pe: 'M6 8h12l1 12H5zM9 8a3 3 0 0 1 6 0', Tr: 'M5 16V7a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v9zM5 11h14M8 16v3M16 16v3M8.500 13.500h.01M15.500 13.500h.01', Ca: 'M4 11l8-7 8 7v9h-5v-6H9v6H4z', Es: 'M2.500 9.500L12 5l9.500 4.500L12 14zM6.500 11.500V16c2 2.200 9 2.200 11 0v-4.500', SC: 'M9 9a3 3 0 1 1 4.200 2.700c-.8.5-1.200 1-1.200 2M12 17.500h.01', NO: 'M5 5l14 14M19 5L5 19',
  hoy: 'M4 11l8-7 8 7v9h-5v-6H9v6H4z', revisar: 'M9 6h11M9 12h11M9 18h11M4 6l1 1 1.500-2M4 12l1 1 1.500-2M4 18l1 1 1.500-2', anotar: 'M12 5v14M5 12h14', gastos: 'M5 20V10M12 20V4M19 20v-7', futuro: 'M3 17l6-6 4 4 8-9M15 6h6v6', plan: 'M3 17l6-6 4 4 8-9M15 6h6v6', mapa: 'M4 5h5v5H4zM15 14h5v5h-5zM9 7.500h4a3 3 0 0 1 3 3V14', datos: 'M4 5h5v5H4zM15 14h5v5h-5zM9 7.500h4a3 3 0 0 1 3 3V14', huella: 'M5.500 16c.8-1.500 1-3 1-4.500a5.500 5.500 0 0 1 11 0c0 2.600-.3 5-1.100 7.300M9.300 20c1.200-2.500 1.700-5.300 1.700-8.500a1 1 0 0 1 2 0c0 3.500-.5 6.700-1.700 9.500M3 11.500a9 9 0 0 1 15-6.700M20.500 8.500c.3 1 .5 2 .5 3 0 1.700-.1 3.300-.4 4.900', salir: 'M7 11V8a5 5 0 0 1 10 0v3M5 11h14v9H5z', va: 'M9 5l7 7-7 7', bien: 'M4 12.500l5 5L20 6.500', reloj: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7.500V12l3 2', lugar: 'M12 21c4.500-4.600 7-8 7-11a7 7 0 0 0-14 0c0 3 2.500 6.400 7 11zM12 7.500a2.500 2.500 0 1 0 0 5 2.500 2.500 0 0 0 0-5z', mic: 'M12 3a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3zM5.500 11a6.500 6.500 0 0 0 13 0M12 17.500V21'};
const ico = i => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${DIB[i]}"/></svg>`;
const cuadro = c => `<i class="ic" style="--k:var(--c${CAT[c]?.[1] ?? 0})">${ico(c)}</i>`, color = c => `var(--c${CAT[c]?.[1] ?? 0})`;

let D = null, vista = 'hoy', mes = null, anio = 'plan', mesF = '', saltadas = new Set(), eligeR = {}, abierta = null, pin1 = null, sinRed = false, hechas = 0, reloj, foco = false;
const COLA = 'miplata-cola', cola = () => { try { return JSON.parse(localStorage.getItem(COLA)) || []; } catch { return []; } }, ponCola = l => l.length ? localStorage.setItem(COLA, JSON.stringify(l)) : localStorage.removeItem(COLA);
const T = () => D.tablero, filas = m => D.meses[m]?.filas || [], ultimo = () => Object.keys(D.meses).sort().at(-1);
const cat = r => r.c, faltan = m => filas(m).filter(r => (r.c === 'SC' || r.ojo !== undefined) && r.v > 0 && !r.listo).sort((a, b) => b.v - a.v);

async function pide(ruta, cuerpo, ms) {
  let r;
  try { r = await fetch(ruta, {signal: AbortSignal.timeout(ms || (cuerpo ? 15000 : 8000)), ...(cuerpo ? {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(cuerpo)} : {})}); } catch { throw Object.assign(new Error('Sin conexión con tu PC.'), {red: true}); }
  if (r.status >= 502) throw Object.assign(new Error('Tu PC no responde.'), {red: true});
  const d = await r.json().catch(() => ({}));
  if (r.status === 401) { cierra(d.pin !== false); throw Object.assign(new Error('Escribe tu PIN para seguir.'), {pin: true}); }
  if (!r.ok) throw new Error(d.mal || 'Algo falló. Intenta de nuevo.');
  return d;
}
function avisa(t, deshacer) { clearTimeout(reloj); $('aviso').innerHTML = `<span>${h(t)}</span>${deshacer ? '<button data-a="deshacer">Deshacer</button>' : ''}`; $('aviso').hidden = false; reloj = setTimeout(() => $('aviso').hidden = true, 6000); }
function cierra(creado = true) { D = null; pin1 = null; vista = 'hoy'; busca = ''; extra = 0; history.replaceState(null, ''); if ($('hoja').open) $('hoja').close(); $('aviso').hidden = true; llave(creado); }

/* ---------- movimiento: corto y solo donde explica algo ---------- */
const CALMA = matchMedia('(prefers-reduced-motion:reduce)'), SUAVE = 'cubic-bezier(.2,.8,.2,1)', anima = (e, c, ms = 240) => e && !CALMA.matches ? e.animate(c, {duration: ms, easing: SUAVE}) : null;
let finEntra, pilAntes = null;
// al entrar a una pantalla: bloques en cascada, barras que crecen y cifras que suben
function entra(dx = 0) {
  const v = $('v'); clearTimeout(finEntra); if (CALMA.matches) return; v.style.setProperty('--dx', `${dx * 26}px`); v.classList.add('entra'); finEntra = setTimeout(() => v.classList.remove('entra'), 1300);
  v.querySelectorAll('.hero .gra, .gr2, .tri b, .res2 b, .obj>b').forEach(e => {
    const t = [...e.childNodes].find(x => x.nodeType === 3 && /\d{2}/.test(x.data)); if (!t) return; const fin = t.data, m = fin.match(/[\d,]+/), z = +m[0].replace(/,/g, ''), t0 = performance.now(); e.style.minWidth = `${e.offsetWidth}px`;
    const paso = a => { if (!t.isConnected) return; const p = Math.min(1, (a - t0) / 620); t.data = p < 1 ? fin.replace(m[0], mil(z * (1 - (1 - p) ** 4))) : fin; if (p < 1) requestAnimationFrame(paso); else e.style.minWidth = ''; }; requestAnimationFrame(paso);
  });
}
// la pastilla del menú viaja a la sección elegida
function pastilla(mueve = true) {
  const cel = innerWidth < 900, raiz = ['hoy', 'gastos', 'plan'].includes(vista); $('nav').toggleAttribute('data-sub', cel && !raiz && vista !== 'revisar'); $('nav').toggleAttribute('data-mic', cel && raiz);
  const p = $('nav').querySelector('.pil'), b = $('nav').querySelector('[aria-current]'); if (!p) return; if (!b || !b.offsetWidth) { p.hidden = true; pilAntes = null; return; }
  const q = {x: b.offsetLeft, y: b.offsetTop, w: b.offsetWidth, h: b.offsetHeight}, a = pilAntes; Object.assign(p.style, {left: `${q.x}px`, top: `${q.y}px`, width: `${q.w}px`, height: `${q.h}px`});
  if (mueve && a && (a.x !== q.x || a.y !== q.y)) anima(p, [{transform: `translate(${a.x - q.x}px,${a.y - q.y}px)`}, {transform: 'none'}], 320); pilAntes = q;
}
// en los gráficos, el resaltado se desliza hasta lo que tocaste
function desliza(zona, hacer) {
  const x = () => zona()?.querySelector('.hl')?.x.baseVal.value, a = x(); hacer(); const b = x(), z = zona(); if (a === undefined || b === undefined || a === b) return;
  anima(z.querySelector('.hl'), [{transform: `translateX(${a - b}px)`}, {transform: 'none'}], 260); anima(z.parentNode.querySelector('.sel>div'), [{opacity: 0, transform: `translateX(${b > a ? 14 : -14}px)`}, {opacity: 1, transform: 'none'}]);
}
// el tema nuevo se abre en círculo desde donde tocaste
function abreTema(t, e, hacer) {
  const pon = () => { ponTema(t); hacer(); }; if (CALMA.matches || !document.startViewTransition) return pon();
  const x = e?.clientX || innerWidth / 2, y = e?.clientY || innerHeight / 2, v = document.startViewTransition(pon); v.finished.catch(() => {});
  v.ready.then(() => document.documentElement.animate({clipPath: [`circle(0 at ${x}px ${y}px)`, `circle(${Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y))}px at ${x}px ${y}px)`]}, {duration: 520, easing: 'cubic-bezier(.4,0,.2,1)', pseudoElement: '::view-transition-new(root)'})).catch(() => {});
}

/* ---------- entrar ---------- */
function llave(creado, mal = '') {
  $('nav').hidden = true; document.body.className = 'fuera'; const con = creado && !!miHuella() && WA;
  const t = creado ? ['Mi plata', con ? 'Usa tu huella o escribe tu PIN' : 'Escribe tu PIN'] : pin1 ? ['Repítelo', 'Para estar seguros de que es ese'] : ['Crea tu PIN', 'Son 6 números. Se te pedirá al abrir la app.'];
  $('v').innerHTML = `<div class="lla">${MARCA}<h1>${t[0]}</h1><p class="mu">${t[1]}</p><div class="pin">${'<i></i>'.repeat(6)}<input id="pin" type="password" inputmode="numeric" maxlength="6" autocomplete="off" aria-label="PIN de 6 números"></div><p class="mal" role="alert">${h(mal)}</p>${con ? `<button class="bthu" data-a="huella">${ico('huella')}Entrar con huella</button>` : ''}</div>`; if (mal) anima($('v').querySelector('.pin'), [0, -10, 9, -6, 4, 0].map(x => ({transform: `translateX(${x}px)`})), 380);
  const e = $('pin'), pinta = () => document.querySelectorAll('.pin i').forEach((x, i) => x.className = i < e.value.length ? 'l' : i === e.value.length ? 'a' : ''); pinta(); if (!con) e.focus(); else if (!mal && !cerrada && !document.hidden) entraHuella(true); cerrada = false;
  e.oninput = async () => {
    e.value = e.value.replace(/\D/g, ''); pinta(); if (e.value.length < 6) return;
    const p = e.value;
    if (!creado && !pin1) { pin1 = p; return llave(false); }
    if (!creado && pin1 !== p) { pin1 = null; return llave(false, 'No coinciden. Empieza de nuevo.'); }
    e.disabled = true;
    try { const d = await pide(creado ? '/api/entrar' : '/api/crear', {pin: p}); pin1 = null; leyendo?.abort(); await abre(creado ? d : null); ofreceHuella(); } catch (x) { if (x.red) return arranca(); llave(creado, x.message); }
  };
}
/* huella: la comprueba el celular; aquí solo se guarda cuál es la de este equipo ('no' = ahora no) */
const HU = 'miplata-huella', miHuella = () => { const x = localStorage.getItem(HU); return x === 'no' ? null : x; }, WA = isSecureContext && !!window.PublicKeyCredential && !/^[\d.]+$/.test(location.hostname);
const a64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''), de64 = t => Uint8Array.from(atob(t.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
let leyendo = null, cerrada = false, lector = false;
const hayLector = WA ? PublicKeyCredential.isUserVerifyingPlatformAuthenticatorAvailable().then(x => lector = x, () => false) : Promise.resolve(false);
async function entraHuella(sola) {
  if (leyendo) return; const yo = leyendo = new AbortController(), id = miHuella();
  try {
    const r = await pide('/api/huella/reto', {id}); if (D || yo.signal.aborted) return;
    if (!r.vale) { localStorage.removeItem(HU); return llave(true, 'La huella de este equipo ya no vale. Escribe tu PIN.'); }
    const c = await navigator.credentials.get({signal: yo.signal, publicKey: {challenge: de64(r.reto), rpId: location.hostname, allowCredentials: [{type: 'public-key', id: de64(id), transports: ['internal']}], userVerification: 'required', timeout: 60000}}), x = c.response;
    const d = await pide('/api/huella/entra', {id, datos: a64(x.clientDataJSON), auth: a64(x.authenticatorData), firma: a64(x.signature)}); if (!D) await abre(d);
  } catch (e) { if (D || yo.signal.aborted) return; if (e.red) return arranca(); if (!(e instanceof DOMException)) return llave(true, e.message); if (!sola) document.querySelector('.lla .mal').textContent = 'No se leyó tu huella. Intenta otra vez o escribe tu PIN.'; }
  finally { if (leyendo === yo) leyendo = null; }
}
async function ofreceHuella() {
  if (!await hayLector || !D?.huellas || localStorage.getItem(HU) || $('hoja').open) return;
  $('hoja').innerHTML = `<h2>¿Entrar con tu huella?</h2><p class="mu">La próxima vez no escribes el PIN. Tu huella no sale de este equipo y el PIN sigue sirviendo.</p><p class="mu" style="margin-top:8px">Quien pueda desbloquear este equipo también podría entrar.</p><p class="mal" id="hu-e" role="alert"></p><button class="pri" data-a="activahuella">Activar huella</button><button class="seg" style="width:100%;margin-top:8px" data-a="sinhuella">Ahora no</button>`; $('hoja').showModal();
}
async function activaHuella() {
  if (ocupado) return; ocupado = true;
  try {
    const {reto} = await pide('/api/huella/reto', {a: 1});
    const c = await navigator.credentials.create({publicKey: {challenge: de64(reto), rp: {id: location.hostname, name: 'Mi plata'}, user: {id: crypto.getRandomValues(new Uint8Array(16)), name: 'Mi plata', displayName: 'Mi plata'}, pubKeyCredParams: [{type: 'public-key', alg: -7}], authenticatorSelection: {authenticatorAttachment: 'platform', residentKey: 'discouraged', userVerification: 'required'}, attestation: 'none', timeout: 60000}}), x = c.response;
    D = await pide('/api/huella/crea', {id: c.id, clave: a64(x.getPublicKey()), datos: a64(x.clientDataJSON), auth: a64(x.getAuthenticatorData())}); localStorage.setItem(HU, c.id);
    if ($('hoja').open) $('hoja').close(); pinta(true); avisa('Listo: ya puedes entrar con tu huella. Se quita en Ajustes.');
  } catch (e) { if (e.pin) return; const t = e instanceof DOMException ? 'No se activó. Intenta otra vez.' : e.message; $('hoja').open && $('hu-e') ? $('hu-e').textContent = t : avisa(t); }
  finally { ocupado = false; }
}
function huellas() {
  const l = D.huellas; if (!l || !l.length && !lector) return ''; const yo = miHuella(), aqui = l.some(x => x.id === yo);
  return `<section class="car" id="huellas"><h2>Entrar con huella</h2>${l.map(x => `<div class="fi"><span>${h(x.equipo)}<small>${x.id === yo ? 'Este equipo, desde' : 'Desde'} el ${corta(x.desde)}</small></span><button class="seg" style="width:auto;margin:0;padding:0 16px" data-h="${h(x.id)}" aria-label="Quitar la huella de ${h(x.equipo)}">Quitar</button></div>`).join('')}${lector && !aqui ? '<button class="pri" data-a="activahuella">Activar en este equipo</button>' : ''}</section>`;
}
async function abre(d) {
  D = d || await pide('/api/datos'); sinRed = false;
  const l = cola(); let fue = 0;
  for (const x of l) try { D = await pide('/api/anotar', x); fue++; ponCola(cola().filter(y => y.uid !== x.uid)); } catch (e) { if (e.red || e.pin) break; }
  mes = ultimo(); pinta(); if (cola().length) avisa(`${cola().length} anotación pendiente no se pudo guardar.`); else if (fue) avisa(fue > 1 ? `Guardé ${fue} anotaciones que esperaban` : 'Guardé la anotación que esperaba');
}
async function arranca() {
  try { await abre(); }
  catch (e) { if (e.pin) { sinRed = false; return; } if (!e.red) { $('v').innerHTML = `<div class="car vac"><h1>No pude abrir tus datos</h1><p class="mu">${h(e.message)}</p><button class="pri" data-a="reintentar">Reintentar</button></div>`; return; } D = null; sinRed = true; $('nav').hidden = true; document.body.className = 'fuera'; $('v').innerHTML = `<div class="angosto"><div class="car"><h1>Tu PC está apagada o sin conexión</h1><p class="mu">Puedes anotar un gasto. Queda en este equipo y se guarda cuando vuelvas a entrar.${cola().length ? ` Esperando: ${cola().length}.` : ''}</p><button class="pri" data-a="reintentar">Reintentar</button></div></div>${formulario()}`; }
}

/* ---------- vistas ---------- */
const NAV = [['hoy', 'Estado'], ['gastos', 'Gastos'], ['plan', 'Plan'], ['anotar', 'Anotar'], ['datos', 'Datos']], CASA = {viene: 'hoy', revisar: 'gastos', futuro: 'plan', cuentas: 'hoy', cuando: 'gastos'};
const HONDO = {hoy: 0, gastos: 1, plan: 2, anotar: 3, datos: 4, viene: 10, revisar: 11, futuro: 12, cuentas: 13, cuando: 14, ajustes: 5};
function ir(v) { const dx = v === vista ? 0 : HONDO[v] > HONDO[vista] ? 1 : -1; vista = v; foco = true; if (v === 'revisar') { hechas = 0; saltadas.clear(); eligeR = {}; } if (v === 'futuro') { anio = 'plan'; mesF = fut().find(m => m >= new Date().toISOString().slice(0, 7)) || fut().at(-1); } pinta(false, dx); scrollTo(0, 0); }
const sigue = v => { if (v !== vista) history.pushState({v}, ''); ir(v); };
addEventListener('popstate', e => { if ($('hoja').open) $('hoja').close(); if (D) ir(e.state?.v || 'hoy'); });
function pinta(quieto, dx = 0) {
  document.body.className = ''; const n = faltan(ultimo()).length;
  $('nav').hidden = false; $('nav').innerHTML = `<i class="pil" aria-hidden="true"></i><div class="mk">${MARCA}Mi plata</div>${NAV.map(([i, t]) => `<button data-v="${i}" class="${i === 'anotar' ? 'an' : i === 'datos' ? 'da' : ''}" ${(CASA[vista] || vista) === i ? 'aria-current="page"' : ''}>${ico(i)}<span>${t}</span>${i === 'gastos' && n ? `<em aria-label="${n} por revisar">${n}</em>` : ''}</button>`).join('')}<button class="sal apa" data-v="ajustes" ${vista === 'ajustes' ? 'aria-current="page"' : ''}>${ico('ajustes')}<span>Ajustes</span></button>`;
  $('v').innerHTML = {hoy, viene, revisar, cuentas, anotar: () => volverCel + formulario(), gastos, plan, futuro: () => volver + futuro(), cuando: () => volver + cuando(), datos: () => volverCel + datos(), ajustes: () => volverCel + ajustes()}[vista]();
  pastilla(); fluye(); if (!quieto) entra(dx); else $('v').classList.remove('entra');
  if (vista === 'cuando') pideMapa(); if (vista === 'datos') { cables(); document.fonts?.ready.then(cables); }
  if (foco) { const t = $('v').querySelector('h1'); if (t) { t.tabIndex = -1; t.focus({preventScroll: true}); } foco = false; }
}
function pila(m) { const t = GRU.map(g => [g, suma(filas(m).filter(r => g[2].includes(r.c)))]).filter(x => x[1] > 0); return `<div class="apila" role="img" aria-label="${h(t.map(x => `${x[0][0]} ${f(x[1])}`).join(', '))}">${t.map(([g, v]) => `<i style="flex:${v} 0 0;background:var(--c${g[1]})" data-t="${g[0]}: ${f(v)}"></i>`).join('')}</div>`; }
const mayus = t => t[0].toUpperCase() + t.slice(1), minus = t => t[0].toLowerCase() + t.slice(1), teni = () => suma(T().cuentas.propias, x => x[2]);
const falta = x => { if (!x.fecha) return ''; const [a, b, d] = x.fecha.split('-').map(Number), n = Math.round((new Date(a, b - 1, d) - new Date().setHours(0, 0, 0, 0)) / 864e5); return n > 1 ? ` · en ${n} días` : n === 1 ? ' · mañana' : n === 0 ? ' · hoy' : ' · ya venció'; };
// tu saldo después de cada cosa que viene y al cierre de cada mes
function camino() { let v = teni(); const a = [{v}]; T().viene.forEach(x => a.push({v: v += x.monto, x})); fut().slice(1).forEach(m => a.push({v: inicio(m) + tt(P()[m].entra) - tt(P()[m].sale), m})); return a; }
// desde cuándo puedes gastar X sin quedar nunca por debajo de lo reservado
function desdeCuando(X, reserva = 0) { const a = camino(); let i = a.length, bajo = null; for (let j = a.length - 1; j >= 0 && a[j].v - X >= reserva; j--) { i = j; if (!bajo || a[j].v <= bajo.v) bajo = a[j]; } return i < a.length ? {...a[i], i, bajo} : null; }
let busca = '';
const verTemas = () => { const a = miTema(), b = ([i, n, , e]) => `<button data-t2="${i}" data-tema="${i}" aria-pressed="${a === i}">${e ? '<span class="foto" aria-hidden="true"></span>' : '<span class="mini" aria-hidden="true"><i></i><i></i><span><i></i><i></i><i></i><i></i></span></span>'}<b>${n}${a === i ? ico('bien') : ''}</b></button>`, tengo = miFoto(); return `<h2>Elige un tema</h2><h3>Con escena</h3><div class="temas">${TEMAS.filter(x => x[3] && (x[0] !== 'foto' || tengo)).map(b).join('')}<label class="sube2">${ico('anotar')}<span>${tengo ? 'Cambiar tu foto' : 'Usar tu foto'}</span><input type="file" id="foto" accept="image/*"></label></div><h3>Lisos</h3><div class="temas">${TEMAS.filter(x => !x[3]).map(b).join('')}</div><p class="mu s" style="margin-top:14px">El tema y tu foto se guardan solo en este equipo.</p><button class="pri" data-a="cerrar">Listo</button>`; };
// recorta la foto y saca de ella el color de acento; no sale del equipo
async function usaFoto(a) {
  try {
    const m = await createImageBitmap(a), c = document.createElement('canvas'), W = c.width = 1200, H = c.height = 760, g = c.getContext('2d'), z = Math.max(W / m.width, H / m.height); g.drawImage(m, (W - m.width * z) / 2, (H - m.height * z) * .35, m.width * z, m.height * z);
    const q = document.createElement('canvas'); q.width = q.height = 32; const k = q.getContext('2d'); k.drawImage(c, 0, 0, 32, 32); const d = k.getImageData(0, 0, 32, 32).data, L = v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; const cub = Array(24).fill(0);
    for (let i = 0; i < d.length; i += 4) { const [R, G, B] = [L(d[i]), L(d[i + 1]), L(d[i + 2])], l = Math.cbrt(.4122 * R + .5363 * G + .0514 * B), n = Math.cbrt(.2119 * R + .6807 * G + .1074 * B), s = Math.cbrt(.0883 * R + .2817 * G + .63 * B), x = 1.978 * l - 2.4286 * n + .4506 * s, y = .026 * l + .7828 * n - .8087 * s; cub[Math.floor((Math.atan2(y, x) * 180 / Math.PI + 360) % 360 / 15)] += Math.hypot(x, y) ** 1.5; }
    let tono = Math.max(...cub) < .05 ? 230 : cub.indexOf(Math.max(...cub)) * 15 + 7; if (tono < 50 || tono > 350) tono = 55; // el rojo queda para las deudas
    localStorage.setItem(FOTO, JSON.stringify({src: c.toDataURL('image/jpeg', .8), tono})); localStorage.setItem(TEMA, 'foto'); abreTema('foto', null, () => { $('hoja').innerHTML = verTemas(); });
  } catch { $('hoja').close(); avisa('No pude usar esa foto. Prueba con otra, en JPG o PNG.'); }
}
const ATRAS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>';
const volverCel = `<div class="solocel"><button class="vol" data-a="volver">${ATRAS}Volver</button></div>`;
// si el primer cobro se atrasa, ¿qué pago con fecha se cae?
function riesgo() { const V = T().viene, i = V.findIndex(x => x.monto > 0), j = V.findIndex((x, n) => n > i && x.fecha && x.monto < 0); if (i < 0 || j < 0) return null; const v = teni() + suma(V.slice(0, j + 1), x => x === V[i] ? 0 : x.monto); return v < 0 ? {cobro: V[i], pago: V[j], falta: -v} : null; }
const masJusto = () => camino().slice(0, T().viene.length + 1).reduce((a, b) => b.v < a.v ? b : a);
const deudas = () => T().viene.filter(x => x.deuda);
const lugar = x => h(x[0]);
// también lo que vence más allá del próximo mes
const despues = () => suma(fut().slice(1).flatMap(m => P()[m].sale.filter(x => x[2])), x => x[1]), debo = () => despues() - suma(deudas(), x => x.monto);
const cabeza = (v, t) => `<button class="cab" data-v="${v}"><h2>${t}</h2>${ico('va')}</button>`;
// en qué mes te quedas para siempre por encima de cada meta
let selV = 0;
// tu saldo como escalera: cada barra es lo que entra o sale, y dónde te deja
function cascada() {
  const V = T().viene; if (!V.length) return '<p class="mu">No tienes cobros ni pagos anotados. Dímelos con el micrófono: «El 5 pago 300 de alquiler».</p>';
  const n = V.length + 2, W = 330, H = 150, p = W / n, C = camino().slice(0, V.length + 1).map(x => x.v), mx = Math.max(1, ...C), mn = Math.min(0, ...C), y = v => H - (v - mn) / (mx - mn) * H, s = V[selV = Math.min(selV, V.length - 1)];
  const bar = (i, a, b, co, w) => `<rect class="b ${b < a ? 'cae' : ''}" style="--i:${i}" x="${i * p + 2.5}" y="${y(Math.max(a, b))}" width="${p - 5}" height="${Math.max(3, Math.abs(y(a) - y(b)))}" rx="4" fill="${co}" ${w !== undefined && w !== selV ? 'opacity=".65"' : ''}/>`, tx = (i, v, t, w = 600) => `<text x="${i * p + p / 2}" y="${v}" text-anchor="middle" font-weight="${w}">${t}</text>`, colorDe = x => x.monto > 0 ? 'var(--ac)' : x.deuda ? 'var(--c8)' : 'var(--entra)';
  return `<div class="cas"><svg viewBox="0 -18 ${W} ${H + 42}" role="img" aria-label="Tu saldo: ${f(C[0])} hoy, ${h(V.map((x, i) => `${x.nombre} ${f(x.monto)}, quedan ${f(C[i + 1])}`).join('; '))}"><rect class="hl" x="${(selV + 1) * p}" y="-18" width="${p}" height="${H + 42}" rx="8" fill="var(--sua)"/><line x2="${W}" y1="${y(0)}" y2="${y(0)}" stroke="var(--li)"/>${bar(0, 0, C[0], 'var(--c0)')}${tx(0, y(C[0]) - 5, k(C[0]))}${V.map((x, i) => `<line x1="${i * p + p - 2.5}" x2="${(i + 1) * p + 2.5}" y1="${y(C[i])}" y2="${y(C[i])}" stroke="var(--mu)" stroke-dasharray="2 2"/>${bar(i + 1, C[i], C[i + 1], colorDe(x), i)}${tx(i + 1, y(Math.max(C[i], C[i + 1])) - 5, k(Math.abs(x.monto)))}`).join('')}${bar(n - 1, 0, C.at(-1), 'var(--c0)')}${tx(n - 1, y(C.at(-1)) - 5, k(C.at(-1)))}${tx(0, H + 17, 'Hoy')}${tx(n - 1, H + 17, 'Fin')}${V.map((x, i) => `<rect x="${(i + 1) * p + 1}" y="-18" width="${p - 2}" height="${H + 42}" fill="transparent" data-w="${i}"/>`).join('')}</svg>
  <div class="ley"><span><i class="pu" style="background:var(--ac)"></i>Cobras</span><span><i class="pu" style="background:var(--entra)"></i>Gastas</span><span><i class="pu" style="background:var(--c8)"></i>Pagas deuda</span></div>
  <div class="sel"><button data-w="${selV - 1}" ${selV ? '' : 'disabled'} aria-label="Anterior">${ATRAS}</button><div aria-live="polite"><b>${h(s.nombre)}</b><span class="mu s">${h(s.cuando)}${falta(s)}</span><span class="s"><b class="n ${s.monto > 0 ? 've' : ''}">${s.monto > 0 ? '+' : '−'}S/ ${mil(s.monto)}</b> · quedas con <b class="n ${C[selV + 1] < 0 ? 'ro' : ''}">${f(C[selV + 1])}</b></span></div><button data-w="${selV + 1}" ${selV < V.length - 1 ? '' : 'disabled'} aria-label="Siguiente">${ico('va')}</button></div></div>`;
}
// resultados clave: de dónde partes, dónde vas y a dónde quieres llegar
function krs() {
  const K = T().krs, M = T().metas, deu = debo(), libre = Math.max(0, teni() - deu), C = cierres(), pc = x => Math.round(Math.max(0, Math.min(1, x)) * 100), cuando = z => { const i = C.findIndex((c, i) => C.slice(i).every(y => y.v >= z)); return i < 0 ? 'en más de un año' : `en ${nl(C[i].m)}`; };
  const L = [...(K.deuda ? [['Pagar todo lo que debo', K.deuda, deu, 0, pc((K.deuda - deu) / K.deuda), 'quedar en cero']] : []), ...metas().map(([n, , a, z], i) => [i || n !== 'Colchón' ? `Juntar: ${h(minus(n))}` : 'Juntar un colchón propio', a, Math.max(a, Math.min(libre, z)), z, pc((libre - a) / (z - a)), cuando(z)])]; if (!L.length) return '';
  const tot = Math.round(suma(L, x => x[4]) / L.length);
  return `<section class="car okr"><div class="obj"><span><span class="mu s">Objetivo, ${h(K.plazo)}</span><h2>${h(K.objetivo)}</h2></span><b class="n">${tot}%</b></div><ol>${L.map(([n, a, v, z, p, cu], i) => `<li><span class="kr">KR${i + 1}</span><div><b>${n}</b><span class="mu s">${p >= 100 ? 'Logrado' : `Meta: ${cu}`}</span></div><b class="n va2">${f(v)}</b><div class="tra" role="img" aria-label="${p}% de avance"><i style="width:${p}%"></i><u style="left:${p}%"></u></div><div class="ext mu s"><span>Partes de ${f(a)}</span><span>Meta: ${f(z)}</span></div></li>`).join('')}</ol></section>`;
}
function hoy() {
  const t = T(), c = t.cuentas.propias, m = ultimo(), nP = faltan(m), gas = suma(filas(m)), ent = suma(t.ingresos[m] || [], x => x[1]), mx = Math.max(gas, ent, 1), R = riesgo(), deu = debo(), V = t.viene, bajo = masJusto(), fin = camino(), pct = Math.floor(D.meses[m].clasificado);
  const G = GRU.filter(g => g[1]).map(g => [g, suma(filas(m).filter(r => g[2].includes(r.c)))]).filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]).slice(0, 3);
  return `<header class="top">${MARCA}<h1>Mi plata</h1><button data-v="ajustes" aria-label="Ajustes">${ico('ajustes')}</button></header><div class="hoy"><div>
  <section class="hero bt" data-v="cuentas"><button class="tot" data-v="cuentas"><span><span>Tienes, al ${h(t.cuentas.al)}</span><b class="gra n"><small>S/</small>${mil(teni())}</b></span>${ico('va')}</button><div class="tramo" aria-hidden="true">${c.map(x => `<i style="flex:${x[2]} 0 0"></i>`).join('')}</div><div class="cue">${c.map(x => `<div>${lugar(x)}<b class="n">${f(x[2])}</b></div>`).join('')}</div></section>
  ${revision()}${misDatos()}
  ${nP.length ? `<button class="car bt cla cl1" data-v="gastos"><svg viewBox="0 0 64 64" role="img" aria-label="${pct}% clasificado"><circle cx="32" cy="32" r="27" fill="none" stroke="var(--li)" stroke-width="7"/><circle cx="32" cy="32" r="27" fill="none" stroke="var(--ac)" stroke-width="7" stroke-linecap="round" pathLength="100" stroke-dasharray="${pct} 100" transform="rotate(-90 32 32)"/><text x="32" y="37.500" text-anchor="middle">${pct}%</text></svg><span><b>Te falta clasificar ${nP.length} compra${nP.length > 1 ? 's' : ''}</b><span class="mu">${f(suma(nP))} de ${nl(m)} por confirmar</span></span>${ico('va')}</button>` : ''}
  <section class="car bt" data-v="gastos">${cabeza('gastos', `${mayus(nl(m))} hasta ahora`)}${[['Entró', ent, 'ac'], ['Salió', gas, 'entra']].map(x => `<div class="ba"><span>${x[0]}</span><i><i style="width:${x[1] / mx * 100}%;background:var(--${x[2]})"></i></i><b class="n">${f(x[1])}</b></div>`).join('')}
  <div class="tres">${G.map(([g, v]) => `<div><i class="pu" style="background:var(--c${g[1]})"></i><span class="mu s">${g[0]}</span><b class="n">${f(v)}</b></div>`).join('')}</div></section>
  ${krs()}</div>
  <div><section class="car">${cabeza('viene', 'Lo que viene')}<div class="dos res2"><p class="mu s"><i class="pu" style="background:var(--c8)"></i> Debes<b class="n">${f(deu)}</b></p><p class="mu s">Terminas ${nl(fut()[0])} con<b class="n ${fin[V.length].v < 0 ? 'ro' : 've'}">${f(fin[V.length].v)}</b></p></div>${R ? `<p class="ojo s">Falta que llegue: ${h(minus(R.cobro.nombre))}. Sin eso no cubres: ${h(minus(R.pago.nombre))}.</p>` : ''}${cascada()}${bajo.v < 0 ? `<p class="ro s">En el camino te faltarían ${f(-bajo.v)}.</p>` : ''}</section>
  
  </div></div>`;
}
const volver = `<button class="vol" data-a="volver">${ATRAS}Volver</button>`;
function viene() {
  const V = T().viene, bajo = masJusto(), R = riesgo(), fin = camino()[V.length].v, mx = Math.max(1, ...camino().slice(0, V.length + 1).map(x => x.v)); let va = teni();
  return `${volver}<div class="tope"><h1>${bajo.v < 0 ? `Te faltarían ${f(-bajo.v)}` : `Sí te alcanza. Terminas ${nl(fut()[0])} con ${f(fin)}`}</h1><p class="mu">Tu momento más justo: ${f(bajo.v)}${bajo.x ? `, después de: ${h(minus(bajo.x.nombre))}` : ''}.${deudas().length ? ` De lo que sale, ${f(-suma(deudas(), x => x.monto))} son deudas${despues() ? `. Más adelante te quedan otros ${f(despues())}` : ''}.` : ''}</p></div>
  ${R ? `<section class="ojo"><b>Todo depende de un cobro: ${h(minus(R.cobro.nombre))}</b><p>Si no llega a tiempo, te faltan ${f(R.falta)} para: ${h(minus(R.pago.nombre))} (${h(R.pago.cuando)}).${R.cobro.nota ? ` ${h(R.cobro.nota)}.` : ''}</p></section>` : ''}
  <section class="car angosto2">${cascada()}</section>
  <section class="car"><div class="fi"><span><b>Hoy tienes</b></span><b class="n">${f(va)}</b></div><ol class="vi">${V.map(x => { va += x.monto; return `<li class="${x.monto > 0 ? 'mas' : x.deuda ? 'deu' : ''}"><div><b>${h(x.nombre)}</b><span class="mu s">${h(x.cuando)}${falta(x)}${x.nota ? ` · ${h(x.nota)}` : ''}</span></div><div class="q"><b class="n ${x.monto > 0 ? 've' : ''}">${x.monto > 0 ? '+' : '−'}${mil(x.monto)}</b><span class="mu s n">quedan ${mil(va)}</span></div><i class="niv" aria-hidden="true"><i style="width:${Math.max(0, va) / mx * 100}%"></i></i></li>`; }).join('')}</ol></section>`;
}
const subir = t => `<label class="sube">${t}<input type="file" id="xl" accept=".xlsx" multiple></label><p class="mu s encel">Se suben desde tu PC.</p>`;
const corta = x => x ? `${+x.slice(8, 10)} ${MES[+x.slice(5, 7) - 1]}` : '';
// cada entrada: nombre, qué trae, hasta cuándo hay datos, cuándo se cargó, estado
function entradas() {
  const F = D.fuentes, c = F.correo, m = D.mapa, hoyD = new Date(), dias = x => Math.floor((hoyD - new Date(x + 'T00:00')) / 864e5), ult = m.registro.find(x => x.fuente === 'Avisos por correo');
  return [...(c.quiere ? [['Avisos por correo', `Gmail: ${lista(F.leo)}. Solos, cada 10 min`, ult ? corta(ult.hasta) : 'nunca', c.hace ? haceC(c.hace) : '', !c.activo ? ['am', 'Sin conectar'] : c.mal ? ['ro', c.mal] : ['ve', c.hace ? 'Al día' : 'Conectando'], 'correo']] : []),
    ...F.excel.map(x => [`Excel de ${x.n}`, 'Web del banco, cada 7 días', x.hasta ? corta(x.hasta) : 'nunca', corta(x.subido), !x.subido ? ['am', 'Nunca cargado'] : dias(x.subido) >= 7 ? ['am', `Toca, van ${dias(x.subido)} días`] : ['ve', 'Al día'], 'excel']),
    ['Anotado a mano', 'Efectivo y lo que el banco no avisa', '', '', ['mu', `${m.mano} anotaciones`]], ['Saldos', 'Los que dictas en Hablar', m.saldos, m.saldos, ['mu', 'A pedido']]];
}
const est = e => `<b class="est ${e[0]}">${h(e[1])}</b>`;
const haceC = x => { const m = Math.max(0, Math.round(Date.now() / 6e4 - x / 60)); return m < 2 ? 'ahora' : m < 60 ? `hace ${m} min` : m < 1440 ? `hace ${Math.round(m / 60)} h` : `hace ${Math.round(m / 1440)} días`; };
const lista = l => l.length < 2 ? l.join('') : `${l.slice(0, -1).join(', ')} y ${l.at(-1)}`;
// todo lo que entra, junto: solo se lista lo que necesita algo de ti
function misDatos() {
  const F = D.fuentes, c = F.correo, n = F.carpeta.excel, P = [];
  if (c.quiere && (!c.activo || c.mal || !c.hace)) P.push(['Correo', !c.activo ? 'Falta conectar Gmail en tu PC' : c.mal ? mayus(c.mal) : 'Todavía sin revisar']);
  if (c.sin_cuenta.length) P.push([`Compras con ${lista(c.sin_cuenta)}`, 'Dime de qué cuenta son, en Mis cuentas y tarjetas']);
  if (n) P.push([`${n} archivo${n > 1 ? 's' : ''} por cargar`, 'Ya está' + (n > 1 ? 'n' : '') + ' en la carpeta: toca Actualizar']);
  if (F.toca && !n) P.push(['Excel del BCP', F.dias > 900 ? 'Todavía no cargas ninguno' : `Van ${F.dias} días. El banco solo da los últimos 20 movimientos por cuenta`]);
  const baja = !n && F.toca;
  return `<section class="car dat"><div class="cor"><button class="ir" data-v="datos"><span><b>${P.length ? 'Faltan datos' : 'Datos al día'}</b><small>${c.activo && c.hace && !c.mal ? `Correo revisado ${haceC(c.hace)}` : 'Ver detalle'}</small></span>${ico('va')}</button><button class="seg" data-a="actualizar">Actualizar</button></div>${P.map(([a, b]) => `<div class="fi"><span><b>${h(a)}</b><small>${h(b)}</small></span></div>`).join('')}${baja ? '<p class="mu s">Déjalos en la carpeta «Por cargar» de tu PC y toca Actualizar.</p>' : ''}</section>`;
}
const filaCarga = (a, b, n) => `<div class="fi"><span>${h(a)}${b ? `<small>${h(b)}</small>` : ''}</span><b class="n">${n}</b></div>`, nuevosT = n => n ? `${n} nuevo${n > 1 ? 's' : ''}` : 'nada nuevo';
function muestraCarga(titulo, filas, mal) { $('hoja').innerHTML = `<h2>${titulo}</h2>${filas.join('')}${mal.map(x => `<p class="ro" style="margin-top:10px">${h(x)}</p>`).join('')}<button class="pri" data-a="cerrar">Listo</button>`; if (!$('hoja').open) $('hoja').showModal(); }
const filaExcel = x => filaCarga(`Excel de ${x.cuenta}`, [x.quitados ? `${x.quitados} por correo que el banco no confirmó: quitado${x.quitados > 1 ? 's' : ''}` : '', x.hueco ? `Puede faltar algo entre el ${corta(x.hueco[0])} y el ${corta(x.hueco[1])}` : ''].filter(Boolean).join('. '), nuevosT(x.nuevos));
async function actualizar(b) {
  if (ocupado) return; ocupado = true; b.disabled = true; b.textContent = 'Buscando…';
  try {
    const d = await pide('/api/actualizar', {a: 1}, 180000), c = d.fuentes.correo, x = d.fue, n = x.gastos; D = d; mes = ultimo(); pinta(true);
    const otros = x.otros.length ? [`No sé cargar: ${x.otros.join(', ')}`] : [], sin = !c.quiere, t = sin ? 'Listo: revisé la carpeta' : !c.activo ? 'Falta conectar Gmail en tu PC.' : c.mal ? `No pude leer el correo: ${c.mal}.` : n ? `Listo: traje ${n} gasto${n > 1 ? 's nuevos' : ' nuevo'}` : 'Listo: ya tenías todo';
    if (x.excel.length || x.mal.length || otros.length) muestraCarga(x.excel.length ? 'Datos cargados' : 'Revisa la carpeta', [...(sin ? [] : [filaCarga('Correo', c.activo ? c.mal : 'Falta conectar Gmail', nuevosT(n))]), ...x.excel.map(filaExcel)], [...x.mal, ...otros]); else avisa(t);
  } catch (e) { if (!e.pin) avisa(e.message); } finally { ocupado = false; if (b.isConnected) { b.disabled = false; b.textContent = 'Actualizar'; } }
}
/* ---------- revisión de la semana: de sábado a lunes, hasta que la haces ---------- */
function revision() {
  if (!D.revision.toca) return ''; const hoy0 = new Date(), dia = n => { const d = new Date(hoy0); d.setDate(d.getDate() - n); return `${d.getFullYear()}-${dos(d.getMonth() + 1)}-${dos(d.getDate())}`; };
  const G = Object.entries(D.meses).flatMap(([m, x]) => x.filas.map(r => ({...r, f: `${m}-${dos(r.d)}`}))), entre = (a, b) => G.filter(r => r.f >= dia(a) && r.f <= dia(b)), S = entre(6, 0), a = suma(S), b = suma(entre(13, 7)), n = faltan(ultimo()).length;
  const g = GRU.map(x => [x[0], suma(S.filter(r => x[2].includes(r.c)))]).sort((x, y) => y[1] - x[1])[0], dif = Math.abs(a - b);
  return `<section class="car rev"><h2>Revisión de la semana</h2><p>En 7 días gastaste <b>${f(a)}</b>${b ? dif < 1 ? ', igual que la semana anterior' : `, ${f(dif)} ${a > b ? 'más' : 'menos'} que la semana anterior` : ''}.${g[1] > 0 ? ` Lo que más: ${minus(g[0])}, ${f(g[1])}.` : ''}</p>${n ? `<p class="mu s">Quedan ${n} compras por clasificar: puede cambiar.</p>` : ''}<button class="pri" data-a="revise">Ya revisé mi semana</button></section>`;
}
/* ---------- qué cuentas, tarjetas y billeteras tienes ---------- */
// el logo sale del nombre, también en las que agregas tú; si no lo tengo, va la inicial
const LOGOS = [[/yape/i, 'yape'], [/interbank/i, 'interbank'], [/\bsip\b/i, 'sip'], [/^io\b/i, 'io'], [/binance/i, 'binance'], [/ligo/i, 'ligo'], [/bcp/i, 'bcp']];
const logo = n => { const l = LOGOS.find(x => x[0].test(n)); return l?.[1] ? `<img class="lgo" src="logo-${l[1]}.png" alt="" width="40" height="40">` : `<i class="lgo" aria-hidden="true">${h(n.trim()[0].toUpperCase())}</i>`; };
const TIPOH = [['cuenta', 'Cuentas y ahorro'], ['credito', 'Tarjetas de crédito'], ['otra', 'Otras'], ['ajena', 'No es tu plata']];
function cuentas() {
  const L = D.herramientas, c = T().cuentas, saldo = x => [...c.propias, ...c.ajenas].find(y => y[0] === x.saldo)?.[2], debe = x => x.debe ? -suma(T().viene.filter(y => y.deuda && y.nombre.includes(x.debe)), y => y.monto) : undefined, van = L.filter(x => x.uso !== 'no'), dudas = van.filter(x => !x.uso);
  const cre = van.filter(x => x.tipo === 'credito'), fila = x => {
    const s = saldo(x) ?? x.monto, q = debe(x), al = c.fechas?.[x.saldo] || x.al, der = s !== undefined ? `<b class="n">${ff(s)}</b>${al ? `<small>al ${corta(al)}</small>` : ''}` : q !== undefined ? `<b class="n">${ff(q)}</b><small>debes</small>` : x.neto ? `<b class="n">${ff(x.neto)}</b><small>por confirmar</small>` : x.uso ? `<small>sin ${x.tipo === 'credito' ? 'deuda' : 'saldo'}<br>registrad${x.tipo === 'credito' ? 'a' : 'o'}</small>` : '';
    const u = x.ultimo ? `Último movimiento: ${corta(x.ultimo)}${x.ultimo.slice(0, 4) < String(new Date().getFullYear()) ? ' ' + x.ultimo.slice(0, 4) : ''}` : '';
    return `<div class="hrr"><div class="fi">${logo(x.nombre)}<span>${h(x.nombre)}<small>${[u, x.nota].filter(Boolean).map(h).join('. ')}</small><small>${x.entra ? `Entra por: ${h(x.entra.replace(/^(Correo|Estado|Solo|Se ve)/, minus))}` : 'No entra nada a la app'}</small></span><span class="der">${der}</span></div>${x.uso ? '' : `<div class="sino"><button class="seg" data-u="si" data-id="${h(x.id)}">La uso</button><button class="seg" data-u="no" data-id="${h(x.id)}">Ya no la uso</button></div>`}</div>`; };
  const no = L.filter(x => x.uso === 'no');
  return `<div class="tope"><button class="vol" data-a="volver">${ATRAS}Volver</button><h1>Mis cuentas y tarjetas</h1></div><section class="car dos res2"><p class="mu s">Tienes<b class="n">${f(teni())}</b></p><p class="mu s">Debes en tarjetas<b class="n">${f(suma(cre, x => debe(x) || 0))}</b>${(q => q.length ? `<small>Sin contar ${lista(q.map(x => h(x.nombre)))}</small>` : '')(cre.filter(x => debe(x) === undefined))}</p></section>${dudas.length ? `<p class="mu s">Encontré ${van.length}. Dime si usas ${lista(dudas.map(x => h(x.nombre.replace(/ \(.*/, ''))))}.</p>` : ''}
  ${D.fuentes.correo.sin_cuenta.map(q => `<section class="car"><h2>¿De qué cuenta es ${h(q)}?</h2><p class="mu s">Llegaron avisos de compras y no sé dónde ponerlos.</p><div class="ideas">${van.filter(x => x.uso && ['cuenta', 'credito'].includes(x.tipo)).map(x => `<button class="seg" data-u="si" data-id="${h(x.id)}" data-q4="${h(q)}">${h(x.nombre)}</button>`).join('')}<button class="seg" data-u="no" data-q4="${h(q)}">No los cuentes</button></div></section>`).join('')}
  <div class="par">${TIPOH.map(([t, n]) => { const X = van.filter(x => x.tipo === t); return X.length ? `<section class="car"><h2>${n}</h2>${X.map(fila).join('')}</section>` : ''; }).join('')}
  <section class="car"><h2>¿Falta alguna?</h2><form id="f-herr"><label class="c">Nombre<input id="he-n" maxlength="40" autocomplete="off" placeholder="Banco, tarjeta o app"></label><label class="c">Qué es<select id="he-t"><option value="cuenta">Cuenta o ahorro</option><option value="credito">Tarjeta de crédito</option><option value="otra">Otra</option></select></label><p class="mal" id="he-e" role="alert"></p><button class="seg" style="width:100%;margin-top:12px">Agregar</button></form><p class="mu s" style="margin-top:14px">Para no olvidar ninguna: el <a href="https://www.sbs.gob.pe/usuarios/nuestros-servicios/reporte-de-deudas" target="_blank" rel="noopener noreferrer">Reporte de deudas de la SBS</a> lista tus tarjetas y préstamos en todos los bancos.</p></section></div>${no.length ? `<details class="car"><summary>Ya no usas: ${no.length}</summary>${no.map(x => `<div class="fi">${logo(x.nombre)}<span>${h(x.nombre)}</span><button class="seg" data-u="si" data-id="${h(x.id)}">La uso</button></div>`).join('')}</details>` : ''}`;
}
async function agregaH() {
  if (ocupado) return; ocupado = true;
  try { D = await pide('/api/herramienta', {nombre: $('he-n').value, tipo: $('he-t').value}); pinta(true); avisa('Agregada', true); } catch (e) { if (!e.pin) $('he-e').textContent = e.message; } finally { ocupado = false; }
}
// lo que se configura una vez: aquí va, no en la portada
function ajustes() {
  const c = D.fuentes.correo, van = D.herramientas.filter(x => x.uso !== 'no').length, fila = (a, i, t, s, k) => `<button class="fi" ${a}><i class="ic" style="--k:var(--${k})">${ico(i)}</i><span>${t}<small>${h(s)}</small></span></button>`;
  return `<h1>Ajustes</h1><div class="par"><section class="car"><h2>Apariencia</h2>${fila('data-a="temas"', 'tema', 'Tema', TEMAS.find(x => x[0] === miTema())[1], 'c7')}</section>
  <section class="car"><h2>Tus datos</h2>${fila('data-v="cuentas"', 'De', 'Mis cuentas y tarjetas', `${van} registradas`, 'c1')}${fila('data-v="datos"', 'correo', 'Correo y cargas', !c.quiere ? 'Sin correo: anotas a mano' : !c.activo ? 'Falta conectar Gmail en tu PC' : c.mal || (c.hace ? `Correo revisado ${haceC(c.hace)}` : 'Correo conectado'), 'c3')}</section>
  <section class="car"><h2>Bitácora</h2>${fila('data-a="lugar"', 'lugar', 'Guardar dónde estoy', !navigator.geolocation ? 'Este equipo no da su ubicación' : conLugar() ? 'Sí, solo al hablar. Toca para apagarlo' : 'No. Toca para activarlo', 'c5')}${D.bitacora.some(n => n.lat) ? fila('data-a="sinlugares"', 'salir', 'Borrar los lugares guardados', `${D.bitacora.filter(n => n.lat).length} en tu PC`, 'c8') : ''}</section>
  ${huellas()}<section class="car"><h2>Seguridad</h2>${fila('data-a="salir"', 'salir', 'Bloquear ahora', 'Para volver a entrar pide tu huella o PIN', 'c8')}</section></div>`;
}
$('hoja').addEventListener('close', () => { if (D && vista === 'ajustes') pinta(true); });  // el nombre del tema elegido
function datos() {
  const m = D.mapa;
  const E = entradas(), junta = l => { const n = l.filter(x => x[4][0] === 've').length; return [n === l.length ? 've' : 'am', n === l.length ? 'Al día' : `${n} de ${l.length} al día`]; };
  const nodo = (i, t, x, e = '', v = '') => `<${v ? `button data-v="${v}"` : 'div'} class="nodo" id="n-${i}"><b>${t}</b><small class="${e}">${h(x)}</small></${v ? 'button' : 'div'}>`, de = t => E.filter(x => x[5] === t), cor = de('correo')[0], exc = de('excel');
  return `<h1>De dónde salen tus datos</h1><section class="car dia"><svg id="cab" aria-hidden="true"></svg>
  <div class="col"><h2>Entrada</h2>${cor ? nodo('correo', 'Correo', cor[4][1], cor[4][0]) : ''}${exc.length ? nodo('excel', 'Excel del BCP', junta(exc)[1], junta(exc)[0]) : ''}${nodo('mano', 'A mano', `${m.mano} anotados`, 've', 'anotar')}${nodo('saldos', 'Saldos', `Del ${m.saldos}`, 've')}${nodo('prev', 'Cobros y pagos', `${T().viene.length} previstos`, 've', 'viene')}</div>
  <div class="col"><h2>Proceso</h2>${nodo('unir', 'Unir', `${mil(m.movs)} movimientos, sin repetir`)}${nodo('limpiar', 'Limpiar', 'Fuera traspasos y pagos de tarjeta')}${nodo('clas', 'Clasificar', `${m.reglas} reglas, y tú el resto`, '', 'revisar')}${nodo('calc', 'Calcular', 'Saldo, más cobros, menos pagos')}</div>
  <div class="col"><h2>Salida</h2>${nodo('gastos', 'Gastos', `${mil(m.gastos)} con categoría o por clasificar`, '', 'gastos')}${nodo('estado', 'Estado', 'Cómo estás hoy', '', 'hoy')}${nodo('plan', 'Plan', 'Cuándo llegas a tus metas', '', 'plan')}</div></section>
  <p class="mu s">Línea verde: al día. Línea punteada: falta cargar algo.</p>
  <section class="car"><h2>Fechas de cada entrada</h2>${E.map(([n, q, a, b, e]) => `<div class="fi"><span>${h(n)}<small>${h(q)}</small></span><span class="der">${est(e)}<small>${[a === 'nunca' ? '' : a && `datos a${/^\d/.test(a) ? 'l' : ''} ${h(a)}`, b && b !== a ? `cargado ${/^\d/.test(b) ? 'el ' : ''}${h(b)}` : ''].filter(Boolean).join('<br>')}</small></span></div>`).join('')}</section>
  <div class="par"><section class="car"><h2>Últimas cargas</h2>${m.registro.map(x => `<div class="fi"><span>${h(x.fuente)}<small>Movimientos del ${corta(x.desde)} al ${corta(x.hasta)}${+x.quitados ? ` · ${x.quitados} quitados` : ''}</small></span><span style="text-align:right"><b class="n">${+x.nuevos ? `+${mil(+x.nuevos)}` : 'nada nuevo'}</b><small class="n">${corta(x.cuando)}, ${x.cuando.slice(11)}</small></span></div>`).join('') || '<p class="mu">Todavía no hay cargas.</p>'}</section>
  ${exc.length ? `<section class="car carga"><h2>Cargar archivos del banco</h2><p class="mu">Déjalos en <b>${h(D.fuentes.ruta)}</b> y toca Actualizar en Estado.</p><p class="mu" style="margin-top:8px">El nombre debe empezar con: ${lista(D.fuentes.excel.map(x => h(x.empieza)))}.</p>${subir('Subir Excel')}</section>` : ''}</div>`;
}
// une las cajas del diagrama midiendo dónde quedaron
function cables() {
  const g = $('cab'); if (!g) return; const o = g.parentNode.getBoundingClientRect(), q = i => $('n-' + i).getBoundingClientRect(), pend = i => $('n-' + i).querySelector('small.am, small.ro');
  g.setAttribute('viewBox', `0 0 ${o.width} ${o.height}`);
  const lado = (a, b) => { const A = q(a), B = q(b), x1 = A.right - o.left, y1 = A.top + A.height / 2 - o.top, x2 = B.left - o.left, y2 = B.top + B.height / 2 - o.top, c = (x2 - x1) / 2; return [`M${x1},${y1} C${x1 + c},${y1} ${x2 - c},${y2} ${x2},${y2}`, x2, y2]; }, baja = (a, b) => { const A = q(a), B = q(b), x = A.left + A.width / 2 - o.left; return [`M${x},${A.bottom - o.top} V${B.top - o.top}`, x, B.top - o.top]; };
  g.innerHTML = [...['correo', 'excel', 'mano'].filter(i => $('n-' + i)).map(i => [lado(i, 'unir'), pend(i)]), ...['saldos', 'prev'].map(i => [lado(i, 'calc')]), [baja('unir', 'limpiar')], [baja('limpiar', 'clas')], [lado('clas', 'gastos')], [lado('clas', 'estado')], [lado('calc', 'estado')], [lado('calc', 'plan')]].map(([[d, x, y], p]) => `<path d="${d}" ${p ? 'class="pend"' : 'pathLength="1"'}/><circle cx="${x}" cy="${y}" r="3.500" class="${p ? 'pend' : ''}"/>`).join('');
}
async function sube(L) {
  if (ocupado || !L.length) return; ocupado = true; const van = [], mal = []; avisa('Subiendo…');
  for (const a of L) try {
    if (a.size > 1e6) throw new Error(`${a.name}: es demasiado grande.`);
    const b = new Uint8Array(await a.arrayBuffer()); let s = ''; for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode(...b.subarray(i, i + 8192));
    const r = await pide('/api/excel', {nombre: a.name, b64: btoa(s)}); D = r; van.push(r.fue);
  } catch (e) { if (e.pin || e.red) { ocupado = false; if (e.red) avisa('Se cortó la conexión. Vuelve a subirlos: no se duplican.'); return; } mal.push(e.message); }
  ocupado = false; pinta(true); $('aviso').hidden = true;
  muestraCarga(van.length ? 'Excel cargados' : 'No se cargó nada', van.map(filaExcel), mal);
}
const botones = (sel, no) => `<div class="cat">${['Co', 'Tr', 'Ca', 'Sa', 'Pa', 'Fa', 'Pe', 'Es'].filter(c => c === sel || !(D?.tablero.sin || []).includes(c)).map(c => `<button type="button" data-c="${c}" ${sel !== undefined ? `aria-pressed="${sel === c}"` : ''}>${cuadro(c)}${CAT[c][0]}</button>`).join('')}</div>${no || ''}`;
const opciones = r => `<div style="margin-top:12px">${r.c !== 'SC' || r.regla ? '' : r.vago || r.id.startsWith('manual') ? '<p class="mu s">El banco no da el nombre, así que esta no se puede recordar para la próxima.</p>' : `<label class="op"><input type="checkbox" id="siempre" ${eligeR.siempre ? 'checked' : ''}>Siempre es así en este comercio</label>`}<label class="op"><input type="checkbox" id="unica" ${eligeR.unica ? 'checked' : ''}>Regalo o compra única</label></div>`;
/* ---------- explicar un movimiento raro: tu voz o un toque ---------- */
let dice = null, graba = null, turnoV = 0;  // dice: lo que explicaste y lo que propone; graba: la grabación en curso
const nomNO = i => i.cat === 'NO' ? i.t : `Es de ${CAT[i.cat][0]}`;
const porque = r => r.ojo === undefined ? '' : `<p class="ojo s">${r.ojo ? `Es mucho más de lo que sueles pagarle: lo máximo fue ${ff(r.ojo)}.` : 'Es un monto alto y es la primera vez que aparece.'} ¿Qué fue?</p>`;
const explica = r => r.id.startsWith('manual') ? '' : `<div id="exp">${expRes(r)}</div>`;
function expRes(r) {
  if (graba) return `<div class="oye" role="status"><i class="late"></i><span><b>Te escucho</b><small id="seg" class="n">0:00</small></span><button type="button" class="seg" data-a="calla">Cancelar</button><button type="button" class="pri" data-a="listo">Listo</button></div>`;
  if (dice?.espera) return `<div class="oye" role="status"><i class="late"></i><span><b>Pasando tu voz a texto</b><small>En tu PC, sin internet</small></span><button type="button" class="seg" data-a="calla">Cancelar</button></div>`;
  if (!dice) return `${(r.ideas || []).length ? `<p class="mu s idt">Podría ser</p><div class="ideas">${r.ideas.map((x, i) => `<button type="button" class="seg" data-i="${i}">${h(nomNO(x))}${(q => q ? `<small>${h(q)}</small>` : '')([x.por, x.cat === 'NO' && (r.junto || []).length ? `incluye los ${ff(suma(r.junto))} de ese día` : ''].filter(Boolean).join(' · '))}</button>`).join('')}</div>` : ''}<div class="hab">${D.voz && navigator.mediaDevices ? `<button type="button" class="seg" data-a="habla">${ico('mic')}Explicar con voz</button>` : ''}<button type="button" class="seg" data-a="escribe">${D.voz && navigator.mediaDevices ? 'Escribir' : 'Explicar por escrito'}</button></div>`;
  const J = r.junto || [], c = dice.cat, que = c === 'NO' ? `No cuenta como gasto${dice.por ? `<small>${h(dice.por)}</small>` : ''}` : c ? `${dice.mio ? `Tu parte: ${ff(dice.mio)} en ${CAT[c][0]}` : `Va a ${CAT[c][0]}`}${dice.unica ? '<small>Como regalo o compra única</small>' : ''}` : '';
  return `<label class="c">Tu explicación<textarea id="dic" rows="3" maxlength="400" placeholder="Me lo depositaron y yo lo mandé…">${h(dice.texto)}</textarea></label>${dice.mal ? `<p class="ro s" role="alert">${h(dice.mal)}</p>` : ''}
  ${dice.sucio || !dice.texto ? '<button type="button" class="pri" data-a="entiende">Seguir</button>' : c ? `<div class="ent">${c === 'NO' ? `<i class="ic">${ico('bien')}</i>` : cuadro(c)}<b>${que}</b></div>${J.length && !dice.mio ? `<label class="op"><input type="checkbox" id="junto" ${dice.junto === false ? '' : 'checked'}>${J.length > 1 ? `También los otros ${J.length} de ese día` : 'También el otro de ese día'}: ${ff(suma(J))}</label>` : ''}<button type="button" class="pri" data-a="asi">Guardar así</button><p class="mu s">Si no es eso, elige abajo. Tu explicación se guarda igual.</p>` : `<p class="ojo s">${dice.mio ? `Entendí que tu parte es ${ff(dice.mio)}. ¿En qué fue?` : 'No supe en qué va.'} Elígelo abajo y guardo tu explicación.</p>`}
  <button type="button" class="olv" data-a="calla">Borrar explicación</button>`;
}
const pinE = () => { const e = $('exp'); if (e && abierta) { e.innerHTML = expRes(abierta); anima(e, [{opacity: .3}, {opacity: 1}], 180); } };
function calla() { turnoV++; const g = graba; graba = null; dice = null; if ('g' in document.body.dataset) suelta(); if (g) { g.ca?.close(); clearInterval(g.reloj); g.r.onstop = null; if (g.r.state !== 'inactive') g.r.stop(); g.s.getTracks().forEach(t => t.stop()); } }
const habla = () => { const r = abierta; return escucha('/api/explicar', {id: r.id}, x => { dice = x; pinE(); }, () => abierta === r); };
async function escucha(ruta, con, pon, sigue = () => true, mide) {
  calla(); const yo = turnoV; let s;
  try { s = await navigator.mediaDevices.getUserMedia({audio: true}); } catch { return pon({texto: '', mal: 'No pude usar el micrófono. Dale permiso en el navegador o escríbelo.'}); }
  if (yo !== turnoV || !sigue()) return s.getTracks().forEach(t => t.stop());
  const T1 = [], m = new MediaRecorder(s, {audioBitsPerSecond: 32000}), t0 = Date.now(); m.ondataavailable = e => { if (e.data.size) T1.push(e.data); };
  m.onstop = async () => {
    clearInterval(graba?.reloj); graba?.ca?.close(); s.getTracks().forEach(t => t.stop()); graba = null; pon({espera: true});
    let x; try { const b = new Uint8Array(await new Blob(T1).arrayBuffer()); let q = ''; for (let i = 0; i < b.length; i += 8192) q += String.fromCharCode(...b.subarray(i, i + 8192)); x = await pide(ruta, {...con, b64: btoa(q)}, 110000); } catch (e) { if (e.pin) return; x = {texto: '', mal: e.message}; }
    if (yo === turnoV) pon(x);
  };
  let ca, an, dv; if (mide) try { ca = new AudioContext(); an = ca.createAnalyser(); an.fftSize = 64; dv = new Uint8Array(32); ca.createMediaStreamSource(s).connect(an); } catch {}
  graba = {r: m, s, ca, reloj: setInterval(() => { const q = Math.floor((Date.now() - t0) / 1000), e = $('seg'), tx = `0:${dos(Math.min(q, 59))}`; if (e) e.textContent = tx; if (mide) { if (an) an.getByteFrequencyData(dv); mide(tx, an ? Math.min(1, dv.reduce((a, b) => a + b, 0) / 32 / 110) : 0); } if (q >= 60 && m.state === 'recording') m.stop(); }, mide ? 120 : 250)}; m.start(1000); pon(null);
}
/* ---------- dile qué cambiar: tu voz a texto en la PC, Claude Haiku propone, tú confirmas ---------- */
let orden = null;  // {texto, cambios, dudas, espera, piensa, mal}
const conMic = () => D.voz && !!navigator.mediaDevices;
function pinO() {
  const e = $('ord'); if (!e) return; const o = orden, ej = `<p class="mu s idt">Por ejemplo</p><ul class="ejs">${(NOTA() ? NOTAS : ejemplos()).map(x => `<li>${h(x)}</li>`).join('')}</ul>`;
  const oye = (a, b) => `<div class="oye" role="status"><i class="late"></i><span><b>${a}</b><small>${b}</small></span><button type="button" class="seg" data-a="cerrar">Cancelar</button></div>`;
  if (o?.espera) e.innerHTML = oye('Pasando tu voz a texto', 'En tu PC, sin internet');
  else if (o?.piensa) e.innerHTML = `<p class="cita">«${h(o.texto)}»</p>${oye(NOTA() ? 'Leyendo tu nota' : 'Viendo qué cambiar', 'Claude lee la frase, no tus movimientos')}`;
  else {
    const C = o.cambios || [];
    e.innerHTML = `${C.length ? `<div class="cams">${C.map((c, i) => `<div class="cam"><label class="op"><input type="checkbox" data-k="${i}" checked><span><b>${h(lindo(c.que))}</b><small>${h(c.como)}${c.cat ? ` · ${c.cat === 'NO' ? 'No cuenta como gasto' : CAT[c.cat][0]}${c.siempre ? ', siempre' : ''}` : ''}</small></span></label>${c.t === 'pago' || c.t === 'ingreso' ? `<label class="c s">${c.entra ? '¿A qué cuenta entró?' : '¿De qué cuenta salió?'}<select data-de="${i}">${o.de.map(([a, b]) => `<option value="${h(a)}" ${a === c.cuenta ? 'selected' : ''}>${h(b)}</option>`).join('')}<option value="" ${c.cuenta ? '' : 'selected'}>No tocar mis saldos</option></select></label>` : ''}</div>`).join('')}</div>` : ''}${C.some(c => c.ahora) ? `<div id="sitio">${sitioT()}</div>` : ''}${(o.dudas || []).map(x => `<p class="ojo s">${h(x)}</p>`).join('')}${o.mal ? `<p class="ro s" role="alert">${h(o.mal)}</p>` : ''}
    <label class="c">${o.texto ? 'Lo que dijiste' : 'Escríbelo'}<textarea id="ord-t" rows="3" maxlength="600" placeholder="${h(NOTA() ? NOTAS[0] : ejemplos('hoy').join(' y '))}">${h(o.texto || '')}</textarea></label>${!o.texto && !C.length ? ej : ''}
    <button type="button" class="pri" data-a="${C.length ? 'guardaord' : 'piensa'}">${C.length ? NOTA() ? 'Guardar en la bitácora' : 'Guardar cambios' : 'Seguir'}</button><div class="pie">${conMic() ? `<button type="button" class="seg" data-a="hablar">${o.texto ? 'Hablar otra vez' : 'Hablar'}</button>` : ''}<button type="button" class="seg" data-a="cerrar">Cancelar</button></div>`;
  }
  anima(e, [{opacity: .3}, {opacity: 1}], 180);
}
// para qué hablas: lo eliges tú al jalar la gota, no lo adivina la app
let modo = 'corrige'; const NOTAS = ['Estoy en el Tambo comprando agua', 'Pagué 12 en la bodega con Yape', 'Ayer almorcé en Surquillo a las 2'], NOTA = () => modo === 'bitacora', MODOS = [['corrige', 'Corregir'], ['bitacora', 'Bitácora']];
const llaveM = () => `<div class="modo" role="group" aria-label="Para qué hablas">${MODOS.map(([i, t]) => `<button type="button" data-md="${i}" aria-pressed="${modo === i}">${t}</button>`).join('')}</div>`;
function pasaA(m) {
  if (m === modo) return; modo = m; if (NOTA()) { const t = vez.t; ubica(); vez.t = t || vez.t; }
  if (!$('ord')) return guiaT(); const t = $('ord-t')?.value.trim() || orden?.texto || ''; $('hoja').querySelector('.modo').outerHTML = llaveM(); $('hoja').querySelector(`[data-md=${m}]`).focus({preventScroll: true});
  if (orden?.espera) return; if (t) { turnoV++; piensa(t); } else { orden = {texto: ''}; pinO(); }
}
function guiaT() { const g = NOTA() ? NOTAS.slice(0, 2) : ejemplos(['gastos', 'plan'].find(x => x === (CASA[vista] || vista)) || 'hoy'); $('guia').innerHTML = `${llaveM()}${NOTA() ? 'Cuéntame qué haces' : 'Dime qué corrijo'}<small>${g.map(x => `«${h(x)}»`).join('<br>')}</small>`; }
const abreOrden = o => { orden = o; $('hoja').innerHTML = `${llaveM()}<div id="ord"></div>`; if (!$('hoja').open) $('hoja').showModal(); pinO(); };
// con tus propias cuentas, para que se entienda qué se puede decir
const ejemplos = v => { const u = t => D.herramientas.find(x => x.uso === 'si' && x.tipo === t)?.nombre, c = u('cuenta'), k = u('credito'), L = {hoy: [c ? `En ${c} me quedan 500` : 'Me quedan 500', k ? `En ${k} debo 300` : 'Ya pagué la luz'], gastos: ['Lo de Rosa fue comida', 'Gasté 12 soles en pasaje'], plan: ['El 20 pago 150 de dentista', 'Le debo 200 a mi hermana']}; return L[v] || Object.values(L).flat().slice(0, 5); };
let pideMic = false;
function suelta() { pideMic = false; delete document.body.dataset.g; $('mic').setAttribute('aria-label', 'Hablar para cambiar algo'); $('tiem').textContent = '0:00'; vuelve(); }
function hablar(m) {
  if (m && !graba && !pideMic) modo = m;
  if (graba && 'g' in document.body.dataset) return graba.r.stop();
  if ($('hoja').open) { $('hoja').innerHTML = ''; $('hoja').close(); } if (!conMic()) { vuelve(); vez = {t: Date.now(), p: null, mal: ''}; if (NOTA()) ubica(); return abreOrden({texto: ''}); } if (pideMic) return;
  calla(); pinE(); vez = {t: Date.now(), p: null, mal: ''}; if (NOTA()) ubica(); pideMic = true; crece(); guiaT();
  escucha('/api/dicta', {}, x => {
    if (!x) { document.body.dataset.g = ''; $('mic').setAttribute('aria-label', 'Terminar y ver los cambios'); return; }
    if (pideMic) suelta(); if (x.espera || !$('ord')) abreOrden(x); else { orden = x; pinO(); } if (x.texto) piensa(x.texto);
  }, () => pideMic || !!$('ord'), (t, v) => { $('tiem').textContent = t; vol = v; });
}
/* ---------- la gota: el micrófono viaja como lava a la pestaña abierta; si lo jalas al medio, crece y graba (igual que en Gota) ---------- */
let sitio = null, jal = null, vol = 0, traga = 0, p0 = null;
const R0 = () => innerWidth < 900 ? 20 : 21, lejos = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), medio = () => ({x: innerWidth / 2, y: innerHeight * .46, r: Math.min(92, innerWidth * .23)});
const dest = () => [-1, 1].map(s => ({x: innerWidth / 2 + s * Math.min(130, innerWidth * .24), y: innerHeight * .46, r: Math.min(66, innerWidth * .17)})), casaM = () => { const r = $('lava').getBoundingClientRect(); return {x: r.left + (sitio?.x || 0), y: r.top + (sitio?.y || 0), w: r.width}; };
function fluye() {
  $('lava').toggleAttribute('data-no', vista === 'revisar' && innerWidth < 900);  // clasificar ya tiene su propio micrófono
  const l = $('lava'), r = l.getBoundingClientRect(), N = $('nav').getBoundingClientRect(), pc = innerWidth >= 900; if (!r.width) return;
  // en una pantalla interna la barra le abre un espacio a la derecha: la pestaña queda libre para volver
  const sub = !pc && !!CASA[vista], n = sub ? null : $('nav').querySelector('[aria-current]')?.getBoundingClientRect();
  const x = Math.round((n?.width ? pc ? n.right - 32 : n.left + n.width / 2 : N.right - 33) - r.left), y = Math.round((n?.width ? pc ? n.top + n.height / 2 : n.top + 21 : N.top + N.height / 2) - r.top), a = sitio;
  if (a && x === a.x && y === a.y && r.width === a.w) return; const salta = a && r.width === a.w && !CALMA.matches; sitio = {x, y, w: r.width};
  l.classList.toggle('quieto', !salta); l.style.setProperty('--x', x + 'px'); l.style.setProperty('--y', y + 'px'); if (!salta) return;
  const [i1, i2, i3] = l.querySelectorAll('.goo i'), sx = Math.sign(x - a.x), sy = Math.sign(y - a.y);
  i1.animate({transform: ['none', pc ? 'scale(.8,1.28)' : 'scale(1.28,.8)', 'scale(.95,1.08)', 'none']}, {duration: 900, easing: 'ease-out'});
  i2.animate({transform: ['none', `translate(${-6 * sx || -9}px,${-6 * sy || -9}px) scale(1.1,.86)`, 'translateY(3px) scale(.95)', 'none']}, {duration: 950, easing: 'ease-in-out'});
  i3.animate({transform: ['none', `translate(${-4 * sx || 7}px,${-4 * sy || 7}px) scale(1.15)`, 'translateY(-8px) scale(.9)', 'none']}, {duration: 1200, easing: 'ease-in-out'});
}
document.fonts?.ready.then(() => D && fluye());
// una gota: círculo cuyo borde ondula con el tiempo y con la voz
function bola(x, y, r, t, o) {
  const N = 10, P = Array.from({length: N}, (_, i) => { const a = i / N * 2 * Math.PI, q = r * (1 + o * (Math.sin(a * 2 + t * 1.7) + .7 * Math.sin(a * 3 - t * 2.3))); return [x + Math.cos(a) * q, y + Math.sin(a) * q]; }), k = i => P[(i + N) % N], f = v => v.toFixed(1);
  return `M${f(P[0][0])} ${f(P[0][1])}` + P.map((_, i) => { const [a, b, c, d] = [k(i - 1), k(i), k(i + 1), k(i + 2)]; return `C${f(b[0] + (c[0] - a[0]) / 6)} ${f(b[1] + (c[1] - a[1]) / 6)} ${f(c[0] - (d[0] - b[0]) / 6)} ${f(c[1] - (d[1] - b[1]) / 6)} ${f(c[0])} ${f(c[1])}`; }).join('') + 'Z';
}
// el hilo de lava entre dos gotas; se corta cuando se alejan
function hilo(a, b, max) {
  const d = lejos(a, b); if (a.r < 3 || b.r < 3 || d > max || d <= Math.abs(a.r - b.r)) return '';
  const j = d < a.r + b.r, u1 = j ? Math.acos((a.r ** 2 + d * d - b.r ** 2) / (2 * a.r * d)) : 0, u2 = j ? Math.acos((b.r ** 2 + d * d - a.r ** 2) / (2 * b.r * d)) : 0;
  const g = Math.atan2(b.y - a.y, b.x - a.x), m = Math.acos((a.r - b.r) / d), s = .5, pt = (c, w, r = c.r) => [c.x + Math.cos(w) * r, c.y + Math.sin(w) * r];
  const w1 = g + u1 + (m - u1) * s, w2 = g - u1 - (m - u1) * s, w3 = g + Math.PI - u2 - (Math.PI - u2 - m) * s, w4 = g - Math.PI + u2 + (Math.PI - u2 - m) * s;
  const A = pt(a, w1), B = pt(a, w2), C = pt(b, w3), E = pt(b, w4), z = Math.min(s * 2.4, Math.hypot(A[0] - C[0], A[1] - C[1]) / (a.r + b.r)) * Math.min(1, d * 2 / (a.r + b.r));
  const h1 = ([x, y], w, r) => `${(x + Math.cos(w) * r).toFixed(1)} ${(y + Math.sin(w) * r).toFixed(1)}`, q = Math.PI / 2, e = p => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`;
  return `M${e(A)}C${h1(A, w1 - q, a.r * z)} ${h1(C, w3 + q, b.r * z)} ${e(C)}L${e(E)}C${h1(E, w4 - q, b.r * z)} ${h1(B, w2 + q, a.r * z)} ${e(B)}Z`;
}
function pinta0(ahora) {
  const g = jal; if (!g) return; const dt = Math.min(.03, Math.max(.001, (ahora - g.t) / 1000)), c = casaM(), m = medio(), r0 = R0(); g.t = ahora; g.s += dt;
  if (!c.w) { jal = null; delete $('lava').dataset.o; return; }  // se bloqueó la app
  const [tx, ty, tr, k, f] = g.e === 'jala' ? [g.px, g.py, r0 + 34 * g.av, 900, 48] : g.e === 'graba' ? [m.x, m.y, m.r + vol * 20, 170, 15] : [c.x, c.y, r0, 210, 22];
  if (CALMA.matches) { g.x = tx; g.y = ty; g.r = tr; g.vx = g.vy = g.vr = 0; } else for (const [p, v, o] of [['x', 'vx', tx], ['y', 'vy', ty], ['r', 'vr', tr]]) { g[v] += (k * (o - g[p]) - f * g[v]) * dt; g[p] += g[v] * dt; }
  g.r = Math.max(8, g.r); g.n += ((g.e === 'graba' ? 1 : 0) - g.n) * Math.min(1, dt * 5);
  if (g.e === 'vuelve' && lejos(g, c) < 2 && Math.abs(g.r - r0) < 2) { jal = null; delete $('lava').dataset.o; return; }
  const [aro, aro2, ...P] = $('gota').children, ic = P.pop(), t = CALMA.matches ? 0 : g.s, d = lejos(g, c), an = {x: c.x, y: c.y, r: Math.max(0, (r0 - 2) * (1 - d / 210))};
  P[0].setAttribute('d', bola(g.x, g.y, g.r, t, CALMA.matches ? 0 : .018 + vol * .05 * g.n)); P[1].setAttribute('d', an.r > 2 ? bola(an.x, an.y, an.r, 0, 0) : ''); P[2].setAttribute('d', hilo(an, g, 210));
  for (const i of [0, 1]) { const w = t * (i ? -.55 : .7) + i * 2.4, q = {r: g.n * (i ? 13 : 19) * (1 + vol * .4)}, l = g.r + (i ? 4 : 2) + 22 * (.5 + .5 * Math.sin(t * (i ? 1.1 : .8) + i)); q.x = g.x + Math.cos(w) * l; q.y = g.y + Math.sin(w) * l; P[3 + i * 2].setAttribute('d', q.r > 2 ? bola(q.x, q.y, q.r, t, .02) : ''); P[4 + i * 2].setAttribute('d', hilo(q, g, g.r + 40)); }
  dest().forEach((q, i) => { const e = [aro, aro2][i]; e.setAttribute('cx', q.x); e.setAttribute('cy', q.y); e.setAttribute('r', q.r); }); ic.setAttribute('transform', `translate(${g.x - 12} ${g.y - 12})`); requestAnimationFrame(pinta0);
}
function pasa0(e) { if (!jal) { const c = casaM(); if (!c.w) return; jal = {x: c.x, y: c.y, px: c.x, py: c.y, r: R0(), vx: 0, vy: 0, vr: 0, av: 0, n: 0, s: 0, t: performance.now()}; requestAnimationFrame(pinta0); } jal.e = $('lava').dataset.o = e; }
const crece = () => { vol = 0; pasa0('graba'); }, vuelve = () => { vol = 0; if (jal) pasa0('vuelve'); };
$('mic').addEventListener('pointerdown', e => { traga = 0; if (e.button || graba || pideMic) return; p0 = {x: e.clientX, y: e.clientY}; try { $('mic').setPointerCapture(e.pointerId); } catch {} });
$('mic').addEventListener('pointermove', e => {
  if (!p0) return; const p = {x: e.clientX, y: e.clientY}; if (jal?.e !== 'jala' && lejos(p, p0) < 8) return;
  pasa0('jala'); if (!jal) return; const A = dest(), i = lejos(p, A[0]) <= lejos(p, A[1]) ? 0 : 1, m = A[i]; Object.assign(jal, {px: p.x, py: p.y, av: Math.max(0, Math.min(1, 1 - lejos(p, m) / lejos(casaM(), m)))}); $('lava').dataset.cerca = i; traga = 1;
  if (lejos(p, m) < m.r) { p0 = null; navigator.vibrate?.(35); hablar(MODOS[i][0]); }
});
for (const k of ['pointerup', 'pointercancel']) $('mic').addEventListener(k, () => { p0 = null; if (jal?.e === 'jala') vuelve(); if (traga) setTimeout(() => traga = 0, 350); });
$('mic').addEventListener('click', e => { if (traga) { traga = 0; e.stopPropagation(); } });
$('mic').addEventListener('contextmenu', e => e.preventDefault());
addEventListener('keydown', e => { if (e.key === 'Escape' && 'g' in document.body.dataset) calla(); });
async function piensa(t) {
  const yo = turnoV; if (!t) { orden = {texto: '', mal: NOTA() ? 'Escribe qué haces.' : 'Escribe qué cambio.'}; return pinO(); } orden = {texto: t, piensa: true}; pinO();
  let x; try { x = await pide('/api/dicta', {texto: t, modo}, 75000); } catch (e) { if (e.pin) return; x = {texto: t, mal: e.message}; } if (yo === turnoV && $('ord')) { orden = x; pinO(); }
}
async function guardaOrden(b) {
  if (ocupado) return; const L = orden.cambios.flatMap((c, i) => $('ord').querySelector(`[data-k="${i}"]`).checked ? [{...c, ...($('ord').querySelector(`[data-de="${i}"]`) ? {cuenta: $('ord').querySelector(`[data-de="${i}"]`).value} : {})}] : []);
  if (!L.length) { orden = {...orden, mal: 'No dejaste ningún cambio marcado.'}; return pinO(); } ocupado = true; b.disabled = true;
  try { const donde = L.some(c => c.ahora) ? await lugarYa() : null; D = await pide('/api/aplica', {cambios: L, momento: {t: vez.t, lugar: donde}}); $('hoja').close(); pinta(true); avisa(NOTA() ? 'Guardado en tu bitácora' : L.length > 1 ? `${L.length} cambios guardados` : 'Cambio guardado', true); } catch (e) { if (!e.pin && $('ord')) { orden = {...orden, mal: e.message}; pinO(); } } finally { ocupado = false; if (b.isConnected) b.disabled = false; }
}
async function reentiende() {
  const t = $('dic').value.trim(), yo = turnoV; if (!t) { dice = {texto: '', mal: 'Escribe qué fue.'}; return pinE(); }
  let x; try { x = await pide('/api/explicar', {id: abierta.id, texto: t}); } catch (e) { if (e.pin) return; x = {texto: t, sucio: true, mal: e.message}; } if (yo === turnoV) { dice = x; pinE(); }
}
function revisar() {
  const m = mes, todas = faltan(m), P = todas.filter(r => !saltadas.has(r.id)), r = P[0], otros = Object.keys(D.meses).sort().filter(x => x !== m && faltan(x).length).reverse().slice(0, 3);
  const mas = otros.length ? `<section class="car"><h2>Otros meses por revisar</h2>${otros.map(x => `<button class="fi" data-r="${x}"><span>${nl(x)[0].toUpperCase() + nl(x).slice(1)}<small>${faltan(x).length} compras</small></span><b class="n">${f(suma(faltan(x)))}</b></button>`).join('')}</section>` : '';
  if (!r) return `<div class="angosto"><section class="car vac">${ico('bien')}<h1>${todas.length ? 'Eso es todo por ahora' : `${nl(m)[0].toUpperCase() + nl(m).slice(1)} está al día`}</h1><p class="mu">${todas.length ? `Dejaste ${todas.length} para después: ${f(suma(todas))}.` : 'Todas tus compras tienen categoría.'}</p>${todas.length ? '<button class="pri" data-a="otravez">Volver a verlas</button>' : ''}</section></div><div class="angosto">${mas}</div>`;
  if (abierta?.id !== r.id) calla(); abierta = r;
  return `<div class="angosto"><h1>¿En qué fue?</h1><p class="mu" style="text-align:center">${nl(m)} · quedan ${P.length} · ${f(suma(P))}</p><div class="pro"><i style="width:${hechas / (hechas + P.length) * 100}%"></i></div></div>
  <section class="car angosto"><div class="com" style="padding-top:6px"><p class="gra n">${ff(r.v)}</p><p class="nom">${h(lindo(r.n))}</p><p class="mu">${r.d} de ${nl(m)}${r.h ? `, ${hh(r.h)}` : ''} · ${h(r.de)}</p></div>${tuNota(r)}${porque(r)}${explica(r)}${botones()}${opciones(r)}<div class="pie"><button class="seg" data-a="saltar">Después</button><button class="seg" data-c="NO">No es gasto</button></div></section>`;
}
function formulario() {
  const h0 = new Date(), hoyI = `${h0.getFullYear()}-${dos(h0.getMonth() + 1)}-${dos(h0.getDate())}`;
  return `<div class="angosto">${sinRed ? '' : '<h1>Anota un gasto</h1><p class="mu" style="text-align:center">Efectivo o lo que tu banco no avisa por correo.</p>'}</div><form class="car angosto" id="nuevo" novalidate><label class="c" style="margin-top:0">Monto en soles<input class="mon n" id="a-m" inputmode="decimal" placeholder="0.00" autocomplete="off"></label><label class="c">Qué fue<input id="a-n" maxlength="60" autocomplete="off" placeholder="Menú, pasaje, regalo…"></label><p style="font-weight:600;margin:20px 0 8px">Categoría</p>${botones('')}
  <div class="dos"><label class="c">Con qué pagaste<select id="a-c"><option value="efectivo">Efectivo</option><option value="otra">Otro medio</option></select></label><label class="c">Cuándo<input type="date" id="a-f" value="${hoyI}" max="${hoyI}"></label></div><label class="op" style="margin-top:12px"><input type="checkbox" id="unica">Regalo o compra única</label><p class="ro" id="a-e" role="alert"></p><button class="pri">Guardar gasto</button></form>`;
}
const plano = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const fila1 = (r, m, x) => `<button class="fi" data-e="${h(r.id)}" data-mm="${m}"><span>${h(lindo(r.n))}<small>${x || `día ${r.d}`}${r.h ? `, ${hh(r.h)}` : ''} · ${h(r.de)}${r.marca === '?' ? ' · supuesto' : r.marca === 'x' ? ' · única' : ''}</small></span><b class="n">${ff(r.v)}</b></button>`;
function hallado() {
  const q = plano(busca).replace(/[^a-z0-9ñ]+/g, ' ').trim(), L = Object.keys(D.meses).sort(), R = L.flatMap(m => filas(m).filter(r => plano(` ${lindo(r.n)} ${r.n} ${CAT[cat(r)][0]}`).replace(/[^a-z0-9ñ]+/g, ' ').includes(' ' + q)).map(r => [m, r])).reverse(), ms = new Set(R.map(x => x[0])).size, t = suma(R, x => x[1].v);
  if (!R.length) return `<section class="car"><p>No hay gastos con «${h(busca.trim())}».</p><p class="mu s" style="margin-top:6px">El banco a veces usa otro nombre. Prueba con una parte.</p></section>`;
  return `<section class="car"><p class="mu">«${h(busca.trim())}» desde ${nl(L[0])}</p><p class="gr2 n">${f(t)}</p><p class="mu">${R.length} ${R.length > 1 ? 'veces' : 'vez'} en ${ms} ${ms > 1 ? `meses, unos ${f(t / ms)} en cada uno` : 'mes'}</p><div style="margin-top:12px">${R.slice(0, 40).map(([m, r]) => fila1(r, m, `${r.d} ${nm(m)}`)).join('')}</div>${R.length > 40 ? `<p class="mu s">Se ven los 40 últimos de ${R.length}.</p>` : ''}</section>`;
}
function delMes() {
  const L = Object.keys(D.meses).sort(), F = filas(mes), tot = suma(F), i = L.indexOf(mes), antes = i > 0 ? suma(filas(L[i - 1])) : 0, g = {}; F.forEach(r => (g[cat(r)] ??= []).push(r));
  const O = Object.entries(g).sort((a, b) => suma(b[1]) - suma(a[1])), mx = Math.max(1, ...O.map(x => suma(x[1]))), tope = Math.max(1, ...L.map(m => suma(filas(m)))), nP = faltan(mes);
  // lo usual: la mitad de los meses bien clasificados gasta menos que esto
  const B = L.filter(m => m !== mes && D.meses[m].clasificado >= 90), usual = c => { if (B.length < 3 || c === 'SC') return 0; const v = B.map(m => suma(filas(m).filter(r => cat(r) === c))).sort((a, b) => a - b); return v[Math.floor(v.length / 2)]; };
  return `<div class="par"><section class="car"><p class="mu">Gastaste en ${nl(mes)}</p><p class="gr2 n">${f(tot)}</p>${antes ? `<p class="mu">${f(Math.abs(tot - antes))} ${tot > antes ? 'más' : 'menos'} que en ${nl(L[i - 1])}</p>` : ''}
  <div class="mes">${L.map(m => `<button data-m="${m}" aria-pressed="${m === mes}" aria-label="${nl(m)}: ${f(suma(filas(m)))}"><i style="--i:${L.indexOf(m)};height:${Math.max(3, suma(filas(m)) / tope * 96)}px"></i>${nm(m)}</button>`).join('')}</div>${mes === T().mes && T().aviso ? `<p class="mu s">${h(T().aviso)}</p>` : ''}${nP.length ? `<button class="pri" data-r="${mes}">Clasificar ${nP.length} compra${nP.length > 1 ? 's' : ''} · ${f(suma(nP))}</button>` : ''}<details class="nota"><summary>Qué cuenta aquí</summary><p class="mu s">${Math.floor(D.meses[mes].clasificado)}% clasificado. ${h(D.meses[mes].nota)}</p></details></section>
  <section class="car"><h2>En qué</h2>${O.map(([c, R]) => `<details data-d="${c}"><summary class="fi">${cuadro(c)}<span>${CAT[c][0]}${usual(c) >= 1 ? `<small>Sueles gastar ${f(usual(c))}</small>` : ''}<div class="bar"><i style="width:${Math.max(0, suma(R)) / mx * 100}%;background:${color(c)}"></i></div></span><b class="n">${f(suma(R))}</b></summary><div class="den">${R.sort((a, b) => b.v - a.v).map(r => fila1(r, mes)).join('')}</div></details>`).join('')}${D.meses[mes].no.length ? `<details class="nota"><summary>No contaron como gasto: ${D.meses[mes].no.length}</summary>${D.meses[mes].no.map(r => fila1(r, mes)).join('')}</details>` : ''}</section></div>`;
}
function gastos() { return `<h1>¿En qué se fue?</h1><input id="bus" type="search" autocomplete="off" placeholder="Busca: Uber, Tambo, comida…" aria-label="Buscar en todos tus gastos" value="${h(busca)}"><button class="car irc" data-v="cuando"><i class="ic" style="--k:var(--c5)">${ico('lugar')}</i><span><b>Mapa y horas</b><small>Dónde y a qué hora gastas, y tu bitácora</small></span>${ico('va')}</button><div id="gas">${busca.trim().length > 1 ? hallado() : delMes()}</div><button class="seg anota" data-v="anotar">${ico('anotar')}Anotar un gasto en efectivo</button>`; }

/* ---------- mes por mes: el año entero y el mes elegido ---------- */
const mesA = m => `${nl(m)} de ${m.slice(0, 4)}`;
const P = () => T().proyeccion, fut = () => Object.keys(P()).sort(), tt = l => suma(l, x => x[1]);
const inicio = m => { const p = P(); return p[m].inicia ?? (a => inicio(a) + tt(p[a].entra) - tt(p[a].sale))(fut()[fut().indexOf(m) - 1]); };
const ahorro = m => { const a = inicio(m), z = a + tt(P()[m].entra) - tt(P()[m].sale), g = T().metas.emergencia, e = Math.max(0, Math.min(g, z)) - Math.max(0, Math.min(g, a)); return [e, Math.max(0, z - Math.max(0, a) - e)]; };
const cifras = m => { let o; if (P()[m]) o = {ing: P()[m].entra, sale: P()[m].sale, nota: P()[m].nota}; else { const g = {}; filas(m).forEach(r => g[cat(r)] = (g[cat(r)] || 0) + r.v); o = {ing: T().ingresos[m] || [], sale: Object.entries(g).sort((a, b) => b[1] - a[1]).map(([c, v]) => [CAT[c][0], v, 0, c]), nota: (T().notasMes || {})[m] || ''}; } return {...o, e: tt(o.ing), s: tt(o.sale), deu: tt(o.sale.filter(x => x[2]))}; };
const mesesDe = a => a === 'plan' ? fut() : Object.keys(D.meses).sort().slice(-12);
function futuro() {
  const en = anio === 'plan', ms = mesesDe(anio); if (!ms.includes(mesF)) mesF = en ? ms[0] : ms.at(-1);
  const C = ms.map(cifras), n = ms.length, i = ms.indexOf(mesF), c = C[i], d = c.e - c.s, E = suma(C, x => x.e), G = suma(C, x => x.s), W = 330, H = 170, p = W / n, mx = Math.max(1, ...C.map(x => Math.max(x.e, x.s))), y = v => H - Math.max(0, v) / mx * H, b = (p - 7) / 2;
  const col = (x, a, z, co, k0 = '') => z - a < 1 ? '' : `<rect x="${x}" y="${y(z)}" width="${b}" height="${Math.max(1.5, y(a) - y(z) - (a ? 1 : 0))}" rx="2.500" fill="${co}" ${k0}/>`;
  const cierre = en ? inicio(mesF) + d : ms.length - 1 === i ? null : T().cuentas.saldos.find(x => x[0] === mesF)?.[1];
  const S0 = c.sale.filter(x => x[1] > 0).sort((a, z) => (a[2] || 0) - (z[2] || 0) || z[1] - a[1]), tipo = x => x[2] ? 'De' : x[3] || 'Im', ancho = Math.max(1, c.e, c.s), mx1 = Math.max(1, ...S0.map(x => x[1])), [em, li] = en && d > 0 ? ahorro(mesF) : [0, 0];
  const tira = (l, resto) => `<div class="tira">${l.map(([t, v, co]) => `<i style="flex:${v} 0 0;background:${co}" data-t="${h(t)}: ${f(v)}"></i>`).join('')}${resto > 0 ? `<i class="hu" style="flex:${resto} 0 0" data-t="${en ? 'Ahorro' : 'Sobró'}: ${f(resto)}"></i>` : ''}</div>`;
  return `<div class="tope2"><h1>Mes por mes</h1><div class="dob"><button data-y="real" aria-pressed="${!en}">Lo real</button><button data-y="plan" aria-pressed="${en}">El plan</button></div></div>
  <div class="anual"><section class="car cas"><div class="tri"><p class="mu s">${en ? 'Entra' : 'Entró'}<b class="n">${f(E)}</b></p><p class="mu s">${en ? 'Sale' : 'Salió'}<b class="n">${f(G)}</b></p><p class="mu s">${E < G ? 'Faltó' : en ? 'Ahorras' : 'Sobró'}<b class="n ${E < G ? 'ro' : 've'}">${f(Math.abs(E - G))}</b></p></div>
  <svg viewBox="0 -14 ${W} ${H + 38}" role="img" aria-label="${h(ms.map((m, j) => `${nl(m)}: entra ${f(C[j].e)}, sale ${f(C[j].s)}`).join('. '))}"><rect class="hl" x="${i * p}" y="-14" width="${p}" height="${H + 38}" rx="8" fill="var(--sua)"/>${C.map((x, j) => { const x1 = j * p + 3, x2 = x1 + b + 1, l = x.e - x.s; return `<g class="b" style="--i:${j}">${col(x1, 0, x.e, 'var(--ac)')}${col(x2, 0, x.s - x.deu, 'var(--entra)')}${col(x2, x.s - x.deu, x.s, 'var(--c8)')}${l > mx * .03 ? `<rect x="${x2 + .8}" y="${y(x.e) + .8}" width="${b - 1.6}" height="${Math.max(1, y(x.s) - y(x.e) - 3)}" rx="2.500" fill="none" stroke="var(--ac)" stroke-width="1.300" stroke-dasharray="3 2.500"/>` : ''}</g><text x="${j * p + p / 2}" y="${H + 16}" text-anchor="middle" ${j === i ? 'font-weight="700"' : 'class="gu"'}>${nm(ms[j])}</text>`; }).join('')}<line x2="${W}" y1="${H}" y2="${H}" stroke="var(--li)"/>${ms.map((m, j) => `<rect x="${j * p + 1}" y="-14" width="${p - 2}" height="${H + 38}" fill="transparent" data-f="${m}"/>`).join('')}</svg>
  <div class="ley"><span><i class="pu" style="background:var(--ac)"></i>Entra</span><span><i class="pu" style="background:var(--entra)"></i>Sale</span>${en ? '<span><i class="pu" style="background:var(--c8)"></i>Deuda</span>' : ''}<span><i class="pu va"></i>${en ? 'Ahorro' : 'Sobró'}</span></div>
  <p class="mu s">${en ? `Empiezas con ${f(inicio(ms[0]))} y terminas ${mesA(ms.at(-1))} con ${f(inicio(ms[0]) + E - G)}. Solo cuenta lo que dijiste que ganas y gastas.${extra ? ' No incluye el cambio de gasto que probaste en Plan.' : ''}` : 'En lo que entró solo están los cobros que marcaste como recibidos.'}</p></section>
  <section class="car deta" aria-live="polite"><div class="sel"><button data-f="${ms[i - 1] || ''}" ${i ? '' : 'disabled'} aria-label="Mes anterior">${ATRAS}</button><div><h2>${mayus(nl(mesF))} ${mesF.slice(0, 4)}</h2><span class="${d < 0 ? 'ro' : 've'}"><b>${d < 0 ? en ? 'Te falta' : 'Te faltó' : en ? 'Ahorras' : 'Te sobró'} ${f(Math.abs(d))}</b></span>${cierre != null ? `<span class="mu s">${en ? 'Acumulas' : 'Cerraste con'} ${f(cierre)}</span>` : ''}</div><button data-f="${ms[i + 1] || ''}" ${i < n - 1 ? '' : 'disabled'} aria-label="Mes siguiente">${ico('va')}</button></div>
  <div class="flu"><p><span>${en ? 'Entra' : 'Entró'}</span><b class="n">${f(c.e)}</b></p><div style="width:${Math.max(2, c.e / ancho * 100)}%">${tira(c.ing.map(x => [x[0], x[1], 'var(--ac)']), 0)}</div><p><span>${en ? 'Sale' : 'Salió'}</span><b class="n">${f(c.s)}</b></p><div style="width:${Math.max(2, Math.max(c.s, d > 0 ? c.e : 0) / ancho * 100)}%">${tira(S0.map(x => [x[0], x[1], color(tipo(x))]), d)}</div></div>
  ${em + li >= 1 ? `<p class="destino"><i class="pu va"></i><span>${[em >= 1 ? `${f(em)} van a tu fondo de emergencia` : '', li >= 1 ? `${f(li)} quedan libres para lo que quieras` : ''].filter(Boolean).join(' y ')}.</span></p>` : ''}
  <h3>En qué ${en ? 'sale' : 'salió'}</h3>${S0.map(x => `<div class="fi">${cuadro(tipo(x))}<span>${h(x[0])}${x[2] || x[4] ? `<small>${h(x[2] ? 'Deuda de antes' : x[4])}</small>` : ''}<div class="bar2"><i style="width:${x[1] / mx1 * 100}%;background:${color(tipo(x))}"></i></div></span><b class="n">${f(x[1])}</b></div>`).join('')}
  <h3>De dónde ${en ? 'entra' : 'entró'}</h3>${c.ing.map(x => `<div class="fi"><i class="pu" style="background:var(--ac)"></i><span>${h(x[0])}${x[4] ? `<small>${h(x[4])}</small>` : ''}</span><b class="n">${f(x[1])}</b></div>`).join('')}
  ${c.nota ? `<p class="mu s" style="margin-top:10px">${h(c.nota)}</p>` : ''}${en ? '' : `<button class="seg" style="width:100%;margin-top:16px" data-g="${mesF}">Ver cada gasto de ${nl(mesF)}</button>`}</section></div>`;
}
let extra = 0;
const cierres = () => fut().map((m, i) => ({m, v: inicio(m) + tt(P()[m].entra) - tt(P()[m].sale) - extra * i}));
// las metas que pusiste, en el orden en que se llenan: [nombre, para qué, desde, hasta]
function metas() { const M = T().metas, G = []; let a = 0; for (const [n, q, z] of [['Colchón', 'para no vivir al límite', M.colchon], ['Fondo de emergencia', M.colchon ? 'incluye el colchón' : 'para imprevistos', M.emergencia], [M.nombre, 'lo que quieres lograr', M.extra ? Math.max(M.emergencia, M.colchon) + M.extra : 0]]) if (z > a) { G.push([n, q, a, z]); a = z; } return G; }
const TONO = ['var(--t1)', 'var(--t2)', 'var(--t3)', 'var(--c0)'];
let selM = null;
// tus ahorros de cada mes, repartidos en metas que se llenan en orden
function planRes() {
  const C = cierres(), M = T().metas, G = metas(), cae = G.map(g => C.findIndex((c, i) => C.slice(i).every(z => z.v >= g[3]))), fin = G.length ? G.at(-1)[3] : 0;
  const n = C.length, W = 330, H = 170, p = W / n, mx = Math.max(1, fin, ...C.map(c => c.v)) * 1.04, y = v => H - Math.max(0, v) / mx * H; if (selM === null || selM >= n) selM = Math.max(0, cae.findLast(x => x >= 0) ?? 0);
  const c = C[selM], ah = selM ? c.v - C[selM - 1].v : c.v - inicio(c.m), hechas1 = G.filter((g, i) => cae[i] === selM).map(g => minus(g[0])), sigue1 = G.find((g, i) => cae[i] < 0 || cae[i] > selM);
  const capas = [...G.map((g, i) => [g[2], g[3], TONO[i]]), [fin, Infinity, TONO[3]]];
  return `<div class="tope"><h1>A fines de ${mesA(C.at(-1).m)} ${C.at(-1).v < 0 ? `te faltarían ${f(-C.at(-1).v)}` : `tendrías ${f(C.at(-1).v)}`}</h1></div>
  <section class="car cas"><svg viewBox="0 -18 ${W} ${H + 42}" role="img" aria-label="${h(C.map(c => `${nl(c.m)}: ${f(c.v)}`).join('. '))}"><rect class="hl" x="${selM * p}" y="-18" width="${p}" height="${H + 42}" rx="8" fill="var(--sua)"/>${G.slice(-2).map(g => [g[3], h(g[0].replace(' de emergencia', ''))]).map(([v, t]) => `<line x2="${W}" y1="${y(v)}" y2="${y(v)}" stroke="var(--mu)" stroke-dasharray="3 4" opacity=".6"/><text x="2" y="${y(v) - 5}" class="gu">${t}: ${k(v).replace('.0k', 'k')}</text>`).join('')}${C.map((c, i) => `<g class="b" style="--i:${i}">${capas.map(([a, b, co]) => c.v > a ? `<rect x="${i * p + 3}" y="${y(Math.min(c.v, b)) + (c.v > b ? 1.5 : 0)}" width="${p - 6}" height="${Math.max(1, y(a) - y(Math.min(c.v, b)) - (c.v > b ? 1.5 : 0))}" rx="2.500" fill="${co}"/>` : '').join('')}</g>${i === selM || i === n - 1 ? `<text x="${i * p + p / 2}" y="${y(c.v) - 6}" text-anchor="middle" font-weight="700">${k(c.v)}</text>` : ''}<text x="${i * p + p / 2}" y="${H + 16}" text-anchor="middle" ${i === selM ? 'font-weight="700"' : 'class="gu"'}>${nm(c.m)}</text>`).join('')}<line x2="${W}" y1="${H}" y2="${H}" stroke="var(--li)"/>${C.map((c, i) => `<rect x="${i * p + 1}" y="-18" width="${p - 2}" height="${H + 42}" fill="transparent" data-q="${i}"/>`).join('')}</svg>
  <div class="sel"><button data-q="${selM - 1}" ${selM ? '' : 'disabled'} aria-label="Mes anterior">${ATRAS}</button><div aria-live="polite"><b>${mayus(nl(c.m))}: tienes ${f(c.v)}</b><span class="s">Ese mes ${ah < 0 ? 'usas' : 'guardas'} <b class="n ${ah < 0 ? 'ro' : 've'}">${f(Math.abs(ah))}</b></span><span class="mu s">${hechas1.length ? `Completas: ${h(hechas1.join(' y '))}` : sigue1 ? `Te faltan ${f(sigue1[3] - c.v)} para: ${h(minus(sigue1[0]))}` : G.length ? `Libre para lo que quieras: ${f(c.v - fin)}` : ''}</span></div><button data-q="${selM + 1}" ${selM < n - 1 ? '' : 'disabled'} aria-label="Mes siguiente">${ico('va')}</button></div></section>
  ${G.length ? `<section class="car ruta"><h2>La ruta</h2>${G.map((g, i) => { const a = i ? cae[i - 1] < 0 ? n - 1 : cae[i - 1] : 0, z = cae[i] < 0 ? n - 1 : cae[i]; return `<div class="tramo2"><span><b>${h(g[0])}</b> <span class="mu s">${f(g[0] === M.nombre ? M.extra : g[3])}, ${g[1]}</span></span><b class="${cae[i] < 0 ? 'am' : ''}">${cae[i] < 0 ? 'Más de un año' : mayus(nl(C[cae[i]].m))}</b><i><i style="left:${a / n * 100}%;width:${(z - a + 1) / n * 100}%;background:${TONO[i]}"></i></i></div>`; }).join('')}<div class="eje mu s">${C.map(c => `<span>${nm(c.m)[0].toUpperCase()}</span>`).join('')}</div></section>` : ''}`;
}
const base = () => { const l = fut().slice(1); return suma(l, m => tt(P()[m].sale)) / l.length; };
const baja = () => Math.max(0, Math.min(500, Math.floor(base() / 50) * 50));
const extraT = () => `${f(base() + extra)} al mes`;
function extraRes() {
  const fin = e => { const c = cierres().map((x, i) => ({m: x.m, v: x.v + (extra - e) * i})), g = T().metas.emergencia; return [c.at(-1).v, c.find((x, i) => c.slice(i).every(z => z.v >= g))?.m]; }, [a, ma] = fin(0), [b, mb] = fin(extra), mes1 = x => x ? nl(x) : 'más de un año';
  if (!extra) return `<p class="mu">Es lo que dijiste que gastas en un mes. Mueve la barra para ver qué cambia.</p>`;
  return `<p><b>${f(Math.abs(extra))} ${extra > 0 ? 'más' : 'menos'} de lo calculado, todos los meses.</b></p><div class="fi"><span>Terminas el año del plan con<small>antes: ${f(a)}</small></span><b class="n ${b < a ? 'am' : 've'}">${f(b)}</b></div>${T().metas.emergencia ? `<div class="fi"><span>Fondo de emergencia<small>antes: ${mes1(ma)}</small></span><b>${mayus(mes1(mb))}</b></div>` : ''}<button class="seg" data-a="plan0" style="margin-top:8px">Volver a lo calculado</button>`;
}
const gastoPlan = () => { const o = {}, l = fut().slice(1); l.forEach(m => P()[m].sale.forEach(x => o[x[0]] = (o[x[0]] || 0) + x[1] / l.length)); return Object.entries(o).sort((a, b) => b[1] - a[1]); };
function plan() {
  return `<div class="planes"><div id="plan-r">${planRes()}</div><div><section class="car"><h2><label for="extra">Si al mes gastaras…</label></h2><output id="extra-t" for="extra">${extraT()}</output><input type="range" id="extra" min="${-baja()}" max="1500" step="50" value="${extra}" aria-valuetext="${extraT()}"><div class="ran mu s"><span>${f(base() - baja())}</span><span>${f(base() + 1500)}</span></div><div id="extra-r">${extraRes()}</div><details class="nota"><summary>De dónde salen los ${f(base())}</summary>${gastoPlan().map(x => `<div class="fi"><span>${h(x[0])}</span><b class="n">${f(x[1])}</b></div>`).join('')}<p class="mu s">Promedio de los meses del plan, sin contar el primero. Si cambió algo, díselo a Claude en tu PC.</p></details></section>
  <button class="car bt fi mapita" data-v="futuro">${ico('gastos')}<span><b>Ver mes por mes</b><small>Qué entra, qué sale y qué ahorras</small></span>${ico('va')}</button></div></div>`;
}
/* ---------- acciones ---------- */
/* ---------- cuándo y dónde: la hora viene del aviso del banco; el lugar, de cuando hablas ---------- */
const hh = x => { const [a, b] = x.split(':').map(Number); return `${a % 12 || 12}:${dos(b)} ${a < 12 ? 'a. m.' : 'p. m.'}`; }, hr = a => `${a % 12 || 12} ${a % 24 < 12 ? 'a. m.' : 'p. m.'}`;
const DIAS = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo'], LUGAR = 'plata-lugar', conLugar = () => { try { return localStorage.getItem(LUGAR) === 'si' && !!navigator.geolocation; } catch { return false; } };
let vez = {t: 0, p: null}, franja = null, porPlata = false, LIMA = null, mp = null;
// una sola lectura, al empezar a hablar: la app no te sigue
function ubica(ya = conLugar()) {
  vez = {t: Date.now(), p: null, mal: ''}; if (!ya) return; const v = vez;
  v.p = new Promise(ok => navigator.geolocation.getCurrentPosition(x => { v.r = {lat: x.coords.latitude, lon: x.coords.longitude, radio: x.coords.accuracy}; ok(v.r); }, e => { v.mal = e.code === 1 ? 'Tu navegador no da permiso de ubicación.' : 'No pude ubicarte esta vez.'; ok(null); }, {enableHighAccuracy: true, timeout: 12000, maximumAge: 30000}));
  v.p.then(() => { if (v === vez && $('sitio')) $('sitio').innerHTML = sitioT(); });
}
const lugarYa = () => vez.p ? Promise.race([vez.p, new Promise(ok => setTimeout(ok, 5000, null))]) : null;
function sitioT() {
  const q = hh(new Date(vez.t || Date.now()).toTimeString().slice(0, 5));
  return `<p class="mu s sit">${ico(vez.p ? 'lugar' : 'reloj')}<span>${vez.r ? `Se guarda con la hora (${q}) y dónde estás, a unos ${Math.max(10, Math.round(vez.r.radio))} m` : vez.mal ? `${vez.mal} Se guarda solo la hora: ${q}` : vez.p ? `Hora: ${q}. Buscando dónde estás…` : `Se guarda con la hora: ${q}`}</span></p>${!vez.p && navigator.geolocation ? '<button type="button" class="seg" data-a="lugar">Guardar también dónde estoy</button>' : ''}`;
}
async function activaLugar() {
  if (!navigator.geolocation) return avisa('Este equipo no da su ubicación.');
  if (conLugar()) { localStorage.removeItem(LUGAR); avisa('Ya no se guarda dónde estás.'); return pinta(true); }
  const t = vez.t, enHoja = !!$('sitio'); ubica(true); if (enHoja && t) vez.t = t; const v = vez; if (enHoja) $('sitio').innerHTML = sitioT();
  const r = await v.p; if (r || !v.mal.startsWith('Tu navegador')) localStorage.setItem(LUGAR, 'si');
  if (!enHoja) { avisa(conLugar() ? 'Listo: al hablar se guarda dónde estás, solo en tu PC.' : v.mal); if (vista === 'ajustes') pinta(true); }
}
const nota = r => r.b && D.bitacora.find(n => n.id === r.b), tuNota = r => { const n = nota(r); return n ? `<p class="dijo">Tu bitácora: ${h(n.que)}${n.lugar && n.lugar !== n.que ? `, en ${h(n.lugar)}` : ''}</p>` : ''; };
const conHora = () => Object.keys(D.meses).sort().flatMap(m => filas(m).filter(r => r.v > 0).map(r => ({...r, m, f: `${m}-${dos(r.d)}`}))), diaS = f => (new Date(`${f}T12:00`).getDay() + 6) % 7;
function horas() {
  const T0 = conHora(), H = T0.filter(r => r.h), desde = H[0]?.f, todos = desde ? T0.filter(r => r.f >= desde).length : 0, val = l => porPlata ? suma(l) : l.length, G = DIAS.map(() => Array.from({length: 8}, () => []));
  if (!H.length) return '<h2>A qué hora gastas</h2><p class="mu">Todavía no hay horas. Llegan con los avisos de tus bancos por correo.</p>';
  H.forEach(r => G[diaS(r.f)][Math.floor(+r.h.slice(0, 2) / 3)].push(r));
  const mx = Math.max(...G.flat().map(val)), [pd, pf] = G.flatMap((l, a) => l.map((c, b) => [a, b, val(c)])).sort((a, b) => b[2] - a[2])[0], L = franja ? G[franja[0]][franja[1]] : [], tr = b => `de ${hr(b * 3)} a ${hr(b * 3 + 3)}`, dd = a => a > 4 ? `${DIAS[a]}s` : DIAS[a];
  return `<h2>A qué hora gastas</h2><p class="mu">${porPlata ? 'Más plata' : 'Más compras'}: los ${dd(pd)}, ${tr(pf)}</p>
  <div class="hor" role="group" aria-label="Gastos por día y hora"><i></i>${[0, 3, 6, 9, 12, 15, 18, 21].map(x => `<small>${x % 12 || 12}${x < 12 ? 'a' : 'p'}</small>`).join('')}${G.map((l, a) => `<small>${DIAS[a].slice(0, 3)}</small>${l.map((c, b) => { const t = `${mayus(DIAS[a])}, ${tr(b)}: ${c.length} ${c.length === 1 ? 'compra' : 'compras'}, ${f(suma(c))}`; return `<button data-fr="${a}-${b}" aria-pressed="${!!franja && franja[0] === a && franja[1] === b}" aria-label="${t}" data-t="${t}" style="--p:${c.length ? Math.round(14 + 86 * val(c) / mx) : 0}%"></button>`; }).join('')}`).join('')}</div>
  <div class="ley"><span class="mu s">Menos</span><i></i><span class="mu s">Más</span><button class="seg" data-a="porplata">${porPlata ? 'Ver por compras' : 'Ver por plata'}</button></div>
  ${franja ? `<h3>${mayus(DIAS[franja[0]])}, ${tr(franja[1])}</h3>${L.length ? L.slice().sort((a, b) => b.f.localeCompare(a.f)).slice(0, 12).map(r => fila1(r, r.m, `${r.d} ${nm(r.m)}`)).join('') + (L.length > 12 ? `<p class="mu s">Se ven las 12 últimas de ${L.length}.</p>` : '') : '<p class="mu">Nada a esa hora.</p>'}` : ''}
  <p class="mu s">${H.length} de tus ${todos} gastos desde el ${+desde.slice(8)} de ${nl(desde.slice(0, 7))} tienen hora. Los demás no llegaron por correo.</p>`;
}
const movDe = n => n.mov && conHora().find(r => r.id === n.mov), cuandoN = n => `${+n.fecha.slice(8)} ${nm(n.fecha.slice(0, 7))}${n.hora ? `, ${hh(n.hora)}` : ''}`;
function cuando() {
  const B = D.bitacora, n = B.filter(x => x.lat).length;
  return `<h1>Mapa y horas</h1><div class="par"><section class="car"><h2>Dónde</h2><div class="map"><canvas id="map" role="img" aria-label="Mapa con ${n} ${n === 1 ? 'lugar' : 'lugares'}; están también en la bitácora"></canvas><div class="zo"><button data-a="acerca" aria-label="Acercar">+</button><button data-a="aleja" aria-label="Alejar">−</button></div></div>
  <p class="mu s">${n ? 'Toca un punto para ver qué fue.' : conLugar() ? 'Aún no hay lugares. Habla cuando compres y aparece el primero.' : 'Aún no hay lugares.'} El mapa está en tu PC: nadie se entera de qué zonas miras. Las calles son de Lima. © colaboradores de OpenStreetMap</p>${conLugar() || !navigator.geolocation ? '' : '<button class="seg" data-a="lugar">Guardar dónde estoy cuando hable</button>'}</section>
  <section class="car"><h2>Bitácora</h2>${B.length ? B.slice(0, 40).map(x => { const r = movDe(x), v = r?.v || x.monto; return `<button class="fi" data-nb="${h(x.id)}">${x.cat ? cuadro(x.cat) : `<i class="ic" style="--k:var(--c0)">${ico(x.lat ? 'lugar' : 'reloj')}</i>`}<span>${h(x.que)}<small>${cuandoN(x)}${x.lugar ? ` · ${h(x.lugar)}` : ''}${r ? '' : ' · sin gasto del banco'}</small></span>${v ? `<b class="n">${ff(v)}</b>` : ''}</button>`; }).join('') : '<p class="mu">Jala la gota hasta «Bitácora» y cuenta lo que haces: «Estoy en el Tambo comprando agua» o «Pagué 12 en la bodega con Yape». Queda con la hora y se une al gasto cuando el banco avise.</p>'}</section></div><section class="car" id="horas">${horas()}</section>`;
}
function verNota(i) {
  const n = D.bitacora.find(x => x.id === i), r = n && movDe(n); if (!n) return;
  $('hoja').innerHTML = `<h2>${h(n.que)}</h2><p class="mu">${cuandoN(n)}${n.lugar ? ` · ${h(n.lugar)}` : ''}${n.lat ? ` · en el mapa, a unos ${Math.max(10, n.radio)} m` : ''}</p>${r ? `<h3>Se unió a este gasto</h3>${fila1(r, r.m, `${r.d} ${nm(r.m)}`)}` : `<p style="margin-top:12px">${n.monto ? `Dijiste ${ff(n.monto)}. ` : ''}Todavía no hay un gasto del banco que calce.</p>`}<div class="pie"><button class="seg" data-a="cerrar">Cerrar</button><button class="seg ro" data-a="borranota" data-id="${h(n.id)}">Borrar de la bitácora</button></div>`;
  if (!$('hoja').open) $('hoja').showModal();
}
async function borraNota(q, b) {
  if (!b.dataset.seguro) { b.dataset.seguro = 1; const t = b.querySelector('span') || b; t.textContent = 'Toca otra vez para borrar'; return; }
  try { D = await pide('/api/bitacora', q); if ($('hoja').open) $('hoja').close(); pinta(true); avisa(q.lugares ? 'Borré todos los lugares' : 'Borrado de la bitácora'); } catch (e) { if (!e.pin) avisa(e.message); }
}
/* el mapa: calles públicas guardadas en la app, dibujadas aquí; no pide nada a internet */
const KL = Math.cos(12.05 * Math.PI / 180);
async function pideMapa() {
  try { LIMA ??= await (await fetch('lima.json')).json(); } catch { if ($('map')) avisa('No pude abrir el mapa. Revisa la conexión con tu PC.'); return; } if (!$('map')) return;
  const P = D.bitacora.filter(n => n.lat), la = P.map(n => n.lat * 1e4), lo = P.map(n => n.lon * 1e4), w = $('map').clientWidth || 320;
  const c = P.length ? [(Math.min(...la) + Math.max(...la)) / 2, (Math.min(...lo) + Math.max(...lo)) / 2] : [-120900, -770350];
  mp = {la: c[0], lo: c[1], z: P.length ? Math.min(1.6, w * .7 / Math.max(120, Math.max(...lo) - Math.min(...lo), Math.max(...la) - Math.min(...la))) : w / 1500, d: new Map()};
  const e = $('map'), xy = v => { const q = e.getBoundingClientRect(); return [v.clientX - q.left, v.clientY - q.top]; };
  e.onpointerdown = v => { e.setPointerCapture(v.pointerId); mp.d.set(v.pointerId, xy(v)); mp.mv = 0; };
  e.onpointermove = v => {
    if (!mp.d.has(v.pointerId)) return; const a = mp.d.get(v.pointerId), b = xy(v), o = [...mp.d].find(x => x[0] !== v.pointerId)?.[1]; mp.mv += Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (o) { zoom(Math.hypot(b[0] - o[0], b[1] - o[1]) / Math.max(1, Math.hypot(a[0] - o[0], a[1] - o[1])), (b[0] + o[0]) / 2, (b[1] + o[1]) / 2); } else { mp.lo -= (b[0] - a[0]) / mp.z / KL; mp.la += (b[1] - a[1]) / mp.z; pintaMapa(); }
    mp.d.set(v.pointerId, b);
  };
  e.onpointerup = v => { const b = xy(v); mp.d.delete(v.pointerId); if (mp.mv > 8) return; const q = (mp.pts || []).map(x => [Math.hypot(x[0] - b[0], x[1] - b[1]), x[2]]).sort((x, y) => x[0] - y[0])[0]; if (q && q[0] < 26) verNota(q[1]); };
  e.onpointercancel = v => mp.d.delete(v.pointerId); e.onwheel = v => { v.preventDefault(); const b = xy(v); zoom(v.deltaY < 0 ? 1.2 : 1 / 1.2, ...b); };
  pintaMapa();
}
function zoom(k, x, y) {
  const e = $('map'); if (!mp || !e) return; const z = Math.max(.04, Math.min(6, mp.z * k)), dx = (x ?? e.clientWidth / 2) - e.clientWidth / 2, dy = (y ?? e.clientHeight / 2) - e.clientHeight / 2;
  mp.lo += dx / KL * (1 / mp.z - 1 / z); mp.la -= dy * (1 / mp.z - 1 / z); mp.z = z; pintaMapa();
}
function pintaMapa() {
  const e = $('map'); if (!e || !LIMA || !mp) return; const W = e.clientWidth, H = e.clientHeight, q = devicePixelRatio || 1, c = e.getContext('2d'), S = getComputedStyle(e), v = i => S.getPropertyValue(i).trim();
  if (e.width !== Math.round(W * q)) { e.width = Math.round(W * q); e.height = Math.round(H * q); } c.setTransform(q, 0, 0, q, 0, 0); c.clearRect(0, 0, W, H); c.lineJoin = c.lineCap = 'round';
  const X = o => W / 2 + (o - mp.lo) * KL * mp.z, Y = a => H / 2 - (a - mp.la) * mp.z, raya = L => { c.beginPath(); for (const l of L) { let a = l[2], o = l[3]; c.moveTo(X(o), Y(a)); for (let i = 4; i < l.length; i += 2) { a += l[i]; o += l[i + 1]; c.lineTo(X(o), Y(a)); } } c.stroke(); };
  LIMA.k ??= [0, 1, 2].map(k => LIMA.vias.filter(l => l[0] === k)); c.strokeStyle = v('--mu');
  for (const [k, a, g] of [[2, .16, .8], [1, .26, 1.1], [0, .42, 1.8]]) { if (k === 2 && mp.z < .16) continue; c.globalAlpha = a; c.lineWidth = g * Math.max(1, Math.min(3.500, mp.z * 2)); raya(LIMA.k[k]); }
  c.globalAlpha = .75; c.strokeStyle = v('--c1'); c.lineWidth = 2; raya(LIMA.costa);
  const caja = []; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = 4; c.strokeStyle = v('--car');
  const pon = (t, x, y, tam, a) => { if (x < -20 || y < 0 || x > W + 20 || y > H) return; c.font = `600 ${tam}px Onest,system-ui,sans-serif`; const w = c.measureText(t).width / 2 + 5; if (caja.some(b => Math.abs(b[0] - x) < b[2] + w && Math.abs(b[1] - y) < 17)) return; caja.push([x, y, w]); c.globalAlpha = a; c.strokeText(t, x, y); c.fillStyle = v('--ink'); c.fillText(t, x, y); };
  LIMA.nombres.filter(n => n[3] || mp.z > .3).forEach(n => pon(n[0], X(n[2]), Y(n[1]), 12, .72));
  if (mp.z > .5) { const ya = new Set(); for (const k of [0, 1, 2]) for (const l of LIMA.k[k]) { if (!l[1] || ya.has(l[1]) || l.length < 6) continue; let a = l[2], o = l[3]; const m = 4 + 2 * Math.floor((l.length - 4) / 4); for (let i = 4; i < m; i += 2) { a += l[i]; o += l[i + 1]; } const x = X(o), y = Y(a); if (x > 30 && y > 10 && x < W - 30 && y < H - 10) { ya.add(l[1]); pon(l[1], x, y, 11, .5); } } }
  c.globalAlpha = 1; mp.pts = D.bitacora.filter(n => n.lat).map(n => [X(n.lon * 1e4), Y(n.lat * 1e4), n.id, n]);
  for (const [x, y, , n] of mp.pts) { const r = Math.max(0, n.radio / 11.1 * mp.z), t = v(`--c${CAT[movDe(n)?.c || n.cat]?.[1] ?? 0}`); c.fillStyle = t; if (r > 10) { c.globalAlpha = .14; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.globalAlpha = 1; } c.beginPath(); c.arc(x, y, 8, 0, 7); c.fill(); c.lineWidth = 2.500; c.strokeStyle = v('--ink'); c.stroke(); }
}

const uid = () => [...crypto.getRandomValues(new Uint8Array(8))].map(x => x.toString(16).padStart(2, '0')).join('');
let ocupado = false;
async function pasa() {
  const a = $('v').querySelector('section.angosto'), w = $('v').querySelector('.pro i')?.offsetWidth || 0, s = anima(a, [{opacity: 1, transform: 'none'}, {opacity: 0, transform: 'translateX(-60px) rotate(-2deg)'}], 170); if (s) await s.finished.catch(() => {});
  pinta(true); const n = $('v').querySelector('section.angosto, .vac'), b = $('v').querySelector('.pro i'); anima(n, [{opacity: 0, transform: 'translateX(46px)'}, {opacity: 1, transform: 'none'}]); if (b) anima(b, [{width: `${w}px`}, {width: `${b.offsetWidth}px`}], 420); if (n?.classList.contains('vac')) n.classList.add('listo');
}
async function clasifica(r, c, desde, mas = {}) {
  if (ocupado) return; ocupado = true; const tx = !dice || dice.espera ? '' : ($('dic')?.value.trim() || dice.texto || ''), mio = c !== 'NO' && dice?.mio && !dice.sucio ? dice.mio : null;
  try {
    const siempre = c !== 'NO' && !tx && !!$('siempre')?.checked;
    D = await pide('/api/clasificar', {id: r.id, v: r.v, d: r.d, cat: c, siempre, unica: !!(desde.querySelector('#unica')?.checked), nota: tx, mio, ...mas});
    calla(); eligeR = {}; if (vista === 'revisar') hechas++; if ($('hoja').open) $('hoja').close();
    if (vista === 'revisar') await pasa(); else pinta(true); avisa(c === 'NO' ? 'Ya no cuenta como gasto' : siempre ? `Siempre irá a ${CAT[c][0]}` : `Va a ${CAT[c][0]}`, true);
  } catch (e) { avisa(e.message); } finally { ocupado = false; }
}
async function guarda(e) {
  e.preventDefault(); if (ocupado) return;
  const F = e.target, m = $('a-m').value.replace(',', '.').trim(), c = F.querySelector('[data-c][aria-pressed=true]')?.dataset.c, mal = !(+m > 0) || !/^\d+(\.\d{1,2})?$/.test(m) ? 'Escribe el monto, por ejemplo 12.50.' : !$('a-n').value.trim() ? 'Escribe qué fue.' : !c ? 'Elige una categoría.' : !$('a-f').value ? 'Elige la fecha.' : '';
  $('a-e').textContent = mal; if (mal) return; ocupado = true;
  const x = {uid: uid(), monto: m, nombre: $('a-n').value.trim(), cat: c, con: $('a-c').value, fecha: $('a-f').value, unica: $('unica').checked};
  try { if (sinRed) throw Object.assign(new Error(), {red: true}); D = await pide('/api/anotar', x); mes = ultimo(); history.replaceState({v: 'gastos'}, ''); vista = 'gastos'; pinta(); avisa(`Anotado: ${ff(+m)}`, true); }
  catch (y) { if (y.red || y.pin) { ponCola([...cola(), x]); ocupado = false; if (y.red) await arranca(); avisa('Quedó en este equipo. Se guardará cuando entres con conexión.'); } else $('a-e').textContent = y.message; } finally { ocupado = false; }
}
document.addEventListener('submit', e => { if (e.target.id === 'nuevo') guarda(e); if (e.target.id === 'f-herr') { e.preventDefault(); agregaH(); } });
document.addEventListener('change', e => { if (e.target.id === 'foto') { const a = e.target.files[0]; if (a) usaFoto(a); return; } if (e.target.id === 'xl') { const l = [...e.target.files]; e.target.value = ''; return sube(l); } if (vista === 'revisar' && ['siempre', 'unica'].includes(e.target.id)) eligeR[e.target.id] = e.target.checked; });
$('hoja').addEventListener('close', () => { if ($('ord') || graba && !pideMic) calla(); });
document.addEventListener('input', e => {
  if (e.target.id === 'ord-t') { const b = $('ord').querySelector('.pri'); if (b.dataset.a === 'guardaord') { b.dataset.a = 'piensa'; b.textContent = 'Leer otra vez'; $('ord').querySelector('.cams').hidden = true; } return; }
  if (e.target.id === 'dic') { dice.texto = e.target.value; if (!dice.sucio && dice.cat !== undefined) { const a = e.target.selectionStart; dice.sucio = true; pinE(); $('dic').focus(); $('dic').setSelectionRange(a, a); } }
  else if (e.target.id === 'bus') { busca = e.target.value; $('gas').innerHTML = busca.trim().length > 1 ? hallado() : delMes(); }
  else if (e.target.id === 'extra') { extra = +e.target.value; $('extra-t').textContent = extraT(); e.target.setAttribute('aria-valuetext', extraT()); $('plan-r').innerHTML = planRes(); $('extra-r').innerHTML = extraRes(); }
});
document.addEventListener('click', async e => {
  if (e.target === $('hoja')) return $('hoja').close();
  const b = e.target.closest('[data-v],[data-a],[data-c],[data-m],[data-f],[data-y],[data-r],[data-e],[data-w],[data-q],[data-g],[data-t2],[data-i],[data-h],[data-u],[data-nb],[data-fr],[data-md]'); if (!b) return; const d = b.dataset;
  if (d.v) { if (d.v === 'revisar' || d.v === 'gastos') mes = ultimo(); if (d.v === 'gastos') busca = ''; sigue(d.v); }
  else if (d.t2) { try { localStorage.setItem(TEMA, d.t2); } catch {} abreTema(d.t2, e, () => { const y = $('hoja').scrollTop; $('hoja').innerHTML = verTemas(); $('hoja').scrollTop = y; $('hoja').querySelector(`[data-t2=${d.t2}]`).focus({preventScroll: true}); }); }
  else if (d.a === 'temas') { $('hoja').innerHTML = verTemas(); $('hoja').showModal(); }
  else if (d.w) { selV = +d.w; const c = b.closest('.cas'), i = b.getAttribute('aria-label'); const caja = c.parentNode; desliza(() => caja.querySelector('.cas svg'), () => { c.outerHTML = cascada(); }); if (i) document.querySelector(`.sel [aria-label="${i}"]`)?.focus({preventScroll: true}); }
  else if (d.q) { selM = +d.q; const i = b.getAttribute('aria-label'); desliza(() => $('plan-r').querySelector('.cas svg'), () => { $('plan-r').innerHTML = planRes(); }); if (i) $('plan-r').querySelector(`[aria-label="${i}"]`)?.focus({preventScroll: true}); }
  else if (d.m) { const a = mes; mes = d.m; pinta(true); $('gas').querySelectorAll('.gr2, .par>.car:last-child').forEach(e => anima(e, [{opacity: 0, transform: `translateX(${d.m > a ? 16 : -16}px)`}, {opacity: 1, transform: 'none'}])); }
  else if (d.r) { mes = d.r; sigue('revisar'); }
  else if (d.y) { const dx = d.y === 'plan' ? 1 : -1; anio = d.y; mesF = ''; pinta(false, dx); }
  else if (d.f) { const i = b.getAttribute('aria-label'); desliza(() => document.querySelector('.anual'), () => { mesF = d.f; pinta(true); }); if (i) document.querySelector(`.sel [aria-label="${i}"]`)?.focus({preventScroll: true}); }
  else if (d.g) { mes = d.g; busca = ''; sigue('gastos'); }
  else if (d.e) { mes = d.mm || mes; const r = [...filas(mes), ...D.meses[mes].no].find(x => x.id === d.e); calla(); abierta = r; eligeR = {unica: r.marca === 'x'}; $('hoja').innerHTML = `<div style="text-align:center;margin-bottom:16px"><p class="n" style="font-size:36px;font-weight:700;letter-spacing:-.04em">${ff(r.v)}</p><p style="font-weight:600">${h(lindo(r.n))}</p><p class="mu">${r.d} de ${nl(mes)}${r.h ? `, ${hh(r.h)}` : ''} · ${h(r.de)}</p></div>${tuNota(r)}${r.dijo ? `<p class="dijo">${h(r.dijo)}</p>` : ''}${porque(r)}${explica(r)}${botones(cat(r))}${opciones(r)}<div class="pie"><button class="seg" data-a="cerrar">Cerrar</button>${r.id.startsWith('manual') || r.c === 'NO' ? '' : '<button class="seg" data-c="NO">No es gasto</button>'}</div>`; $('hoja').showModal(); eligeR = {}; }
  else if (d.c) { const F = b.closest('form'); if (F) F.querySelectorAll('[data-c]').forEach(x => x.setAttribute('aria-pressed', x === b)); else clasifica(abierta, d.c, b.closest('dialog,section')); }
  else if (d.i) { const i = abierta.ideas[+d.i], J = (abierta.junto || []).map(x => x.id); clasifica(abierta, i.cat, b.closest('dialog,section'), {nota: nomNO(i), mio: null, tambien: i.cat === 'NO' ? J : []}); }
  else if (d.fr) { const [a, x] = d.fr.split('-').map(Number); franja = franja && franja[0] === a && franja[1] === x ? null : [a, x]; $('horas').innerHTML = horas(); $('horas').querySelector(`[data-fr="${d.fr}"]`)?.focus({preventScroll: true}); }
  else if (d.nb) verNota(d.nb);
  else if (d.a === 'porplata') { porPlata = !porPlata; $('horas').innerHTML = horas(); }
  else if (d.a === 'acerca') zoom(1.6);
  else if (d.a === 'aleja') zoom(1 / 1.6);
  else if (d.a === 'lugar') activaLugar();
  else if (d.a === 'sinlugares' || d.a === 'borranota') borraNota(d.a === 'sinlugares' ? {lugares: true} : {id: d.id}, b);
  else if (d.a === 'habla') habla();
  else if (d.a === 'listo') { if (graba?.r.state === 'recording') graba.r.stop(); }
  else if (d.a === 'calla') { calla(); pinE(); }
  else if (d.a === 'escribe') { calla(); dice = {texto: ''}; pinE(); $('dic').focus(); }
  else if (d.a === 'entiende') reentiende();
  else if (d.a === 'asi') { const q = b.closest('dialog,section'); clasifica(abierta, dice.cat, q, {tambien: $('junto')?.checked ? abierta.junto.map(x => x.id) : [], ...(dice.unica ? {unica: true} : {})}); }
  else if (d.a === 'saltar') { if (ocupado) return; calla(); ocupado = true; saltadas.add(abierta.id); eligeR = {}; await pasa(); ocupado = false; }
  else if (d.a === 'otravez') { saltadas.clear(); pinta(); }
  else if (d.a === 'cerrar') $('hoja').close();
  else if (d.a === 'plan0') { extra = 0; pinta(true); }
  else if (d.a === 'volver') history.state?.v ? history.back() : ir(CASA[vista] || 'hoy');
  else if (d.a === 'actualizar') actualizar(b);
  else if (d.md) pasaA(d.md);
  else if (d.a === 'hablar') hablar(b.id === 'mic' ? vista === 'cuando' ? 'bitacora' : 'corrige' : '');
  else if (d.a === 'nohabla') { calla(); avisa('Descartado. No guardé ese audio.'); }
  else if (d.a === 'tecla') { calla(); abreOrden({texto: ''}); }
  else if (d.a === 'piensa') piensa($('ord-t').value.trim());
  else if (d.a === 'guardaord') guardaOrden(b);
  else if (d.a === 'revise') { if (ocupado) return; ocupado = true; try { D = await pide('/api/revision', {a: 1}); pinta(true); avisa('Listo, hasta el próximo sábado'); } catch (x) { if (!x.pin) avisa(x.message); } finally { ocupado = false; } }
  else if (d.u) { if (ocupado) return; ocupado = true; try { D = await pide('/api/herramienta', d.q4 ? {avisos: d.q4, id: d.u === 'si' ? d.id : ''} : {id: d.id, uso: d.u}); pinta(true); avisa(d.q4 ? d.u === 'si' ? 'Listo. Toca Actualizar en Estado para traer esas compras' : 'Listo: no se cuentan' : d.u === 'si' ? 'Anotado: la usas' : 'Pasa a «Ya no usas»', true); } catch (x) { if (!x.pin) avisa(x.message); } finally { ocupado = false; } }
  else if (d.a === 'huella') entraHuella();
  else if (d.a === 'activahuella') activaHuella();
  else if (d.a === 'sinhuella') { localStorage.setItem(HU, 'no'); $('hoja').close(); avisa('Puedes activarla cuando quieras en Ajustes.'); }
  else if (d.h) try { D = await pide('/api/huella/quita', {id: d.h}); if (d.h === miHuella()) localStorage.setItem(HU, 'no'); pinta(true); avisa('Quitada. Ese equipo entra solo con PIN.'); } catch (x) { avisa(x.message); }
  else if (d.a === 'reintentar') arranca();
  else if (d.a === 'salir') { try { await pide('/api/salir', {a: 1}); } catch {} cerrada = true; cierra(); }
  else if (d.a === 'deshacer') try { D = await pide('/api/deshacer', {a: 1}); hechas = Math.max(0, hechas - 1); pinta(true); avisa('Deshecho'); } catch (x) { avisa(x.message); }
});
document.addEventListener('pointermove', e => { const t = e.target.closest?.('[data-t]'), q = $('tip'); q.hidden = !t; if (t) { q.textContent = t.dataset.t; q.style.left = Math.min(e.clientX + 14, innerWidth - q.offsetWidth - 8) + 'px'; q.style.top = Math.max(8, e.clientY - 46) + 'px'; } });
document.addEventListener('pointerleave', () => $('tip').hidden = true);
addEventListener('resize', () => { if (D && vista === 'cuando') pintaMapa(); if (D) { pastilla(false); fluye(); } if (D && vista === 'datos') cables(); });
// al volver después de un rato, se comprueba el PIN y se traen los datos nuevos
let fuera = 0; document.addEventListener('visibilitychange', async () => { if (document.hidden) { fuera = Date.now(); return; } if (!D || Date.now() - fuera < 60000) return; try { const l = await pide('/api/datos'); if (vista !== 'anotar') { D = l; pinta(true); } } catch (e) { if (e.red) { D = null; arranca(); } } });
if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
history.replaceState(null, '');  // al recargar se empieza en Estado: que «Volver» no lleve a la pantalla de antes
arranca();
