# Físicas musicales (bolas que chocan y suenan, con la inclinación del móvil como gravedad)
# y teléfono localizado por la cámara del PC (con el móvil en 3D encima).  exec'd from build.py; uses s, sub1.

# ---- settings
s = sub1("handFx: 'fx',", "phMode: 'single', phN: 5, phR: 16, phRest: 88, phGrav: 100, phDrag: 4, phPads: 3, phDur: 350, phVel: 100, phWall: true, phBall: true, phTrail: true, phRot: 'auto',\n  plocOn: false, plocAR: true,\n  handFx: 'fx',", s)
s = sub1("const NUM_KEYS = [", "const NUM_KEYS = ['phN', 'phR', 'phRest', 'phGrav', 'phDrag', 'phPads', 'phDur', 'phVel', ", s)
s = sub1("const BOOL_KEYS = [", "const BOOL_KEYS = ['phWall', 'phBall', 'phTrail', 'plocOn', 'plocAR', ", s)
s = sub1("const STR_KEYS = [", "const STR_KEYS = ['phMode', 'phRot', ", s)

# ---- modo + icono + color
s = sub1("  expr: ['Expresión',", """  phys: ['Físicas musicales', 'Bolas que ruedan por la pantalla con la inclinación del móvil como gravedad (en el PC usan la inclinación del móvil por Bluetooth). Chocan con las paredes, entre ellas y con los botones, y cada choque toca una nota de la escala; más fuerte = más velocidad. Toca la pantalla para soltar una bola y arrástrala para lanzarla. Sacude el móvil para agitarlas.'],
  expr: ['Expresión',""", s)
s = sub1("fm: '🎹', phone: '📱' };", "fm: '🎹', phone: '📱', phys: '⚪' };", s)
s = sub1("  .m-phone { background: #ff9f6b; }", "  .m-phone { background: #ff9f6b; } .m-phys { background: #b8a4ff; }", s)

# ---- panel de opciones del modo
s = sub1('<div id="phOpts" style="display:none">', """<div id="physOpts" style="display:none">
          <label for="phMode">Tipo de físicas</label>
          <select id="phMode"><option value="single">Una bola con botones (pinball)</option><option value="swarm">Varias bolas que chocan</option><option value="orbit">Órbitas alrededor del centro</option><option value="rain">Lluvia de bolas sobre un teclado</option></select>
          <label for="phN">Bolas · <span id="phNV"></span></label><input type="range" id="phN" min="1" max="12" value="5">
          <label for="phR">Tamaño de las bolas · <span id="phRV"></span></label><input type="range" id="phR" min="8" max="40" value="16">
          <label for="phRest">Rebote · <span id="phRestV"></span></label><input type="range" id="phRest" min="40" max="100" value="88">
          <label for="phGrav">Gravedad · <span id="phGravV"></span></label><input type="range" id="phGrav" min="0" max="300" value="100">
          <label for="phDrag">Rozamiento · <span id="phDragV"></span></label><input type="range" id="phDrag" min="0" max="50" value="4">
          <label for="phPads">Botones fijos (pinball) · <span id="phPadsV"></span></label><input type="range" id="phPads" min="0" max="8" value="3">
          <label for="phDur">Duración de cada nota · <span id="phDurV"></span></label><input type="range" id="phDur" min="60" max="1500" value="350">
          <label for="phVel">Fuerza · <span id="phVelV"></span></label><input type="range" id="phVel" min="30" max="127" value="100">
          <label class="check"><input type="checkbox" id="phWall"> Las paredes tocan notas</label>
          <label class="check"><input type="checkbox" id="phBall"> Los choques entre bolas tocan notas</label>
          <label class="check"><input type="checkbox" id="phTrail"> Dejar estela</label>
          <label for="phRot">Girar la gravedad</label>
          <select id="phRot"><option value="auto">Automático según cómo sostengas el móvil</option><option value="0">0°</option><option value="90">90°</option><option value="180">180°</option><option value="270">270°</option></select>
          <div class="row" style="margin-top:10px"><button type="button" id="physAdd">+ Bola</button><button type="button" id="physReset">↻ Reiniciar</button><button type="button" id="physKick">💥 Sacudir</button></div>
          <p class="help" id="phyInfo"></p>
          <p class="help">Escala, tono y octavas son los de la pestaña <b>Sonido</b>. En <b>Efectos</b> hay fuentes de las físicas (posición, velocidad y choques) para llevarlas a MIDI.</p>
        </div>
        <div id="phOpts" style="display:none">""", s)
s = sub1("  $('axKeysBox').style.display = S.mode === 'fm' || S.mode === 'phone' ? '' : 'none';",
         "  $('axKeysBox').style.display = S.mode === 'fm' || S.mode === 'phone' ? '' : 'none';\n  $('physOpts').style.display = S.mode === 'phys' ? '' : 'none';\n  try { physEnter(); } catch (e) { /* aún no listo */ }", s)

# la cámara y el modo sin cámara no pintan encima de las físicas
s = sub1("function draw(video, info) {\n", "function draw(video, info) {\n  if (S.mode === 'phys') return;\n", s)
s = sub1("function nocamLoop() {\n", "function nocamLoop() {\n  if (S.mode === 'phys') { requestAnimationFrame(nocamLoop); return; }\n", s)

# ---- teléfono localizado por la cámara: tarjeta en Sensores, fuentes y dibujo encima
s = sub1('<div class="card">\n        <h2>Qué está haciendo</h2>', """<div class="card">
        <h2>Teléfono visto por la cámara</h2>
        <label class="check"><input type="checkbox" id="plocOn"> Localizar el teléfono con la cámara del PC</label>
        <label class="check"><input type="checkbox" id="plocAR"> Dibujar mi móvil en 3D encima, con su inclinación</label>
        <p class="help" id="plocInfo">Pon el móvil delante de la cámara con la pantalla hacia ella. Necesita la cámara en marcha («Empezar»).</p>
      </div>
      <div class="card">
        <h2>Qué está haciendo</h2>""", s)
s = sub1("  const { HandLandmarker, FilesetResolver } = await import(MP + '/vision_bundle.mjs');", "  const mod = await import(MP + '/vision_bundle.mjs'); window.__mp = mod;\n  const { HandLandmarker, FilesetResolver } = mod;", s)
s = sub1("  const files = await FilesetResolver.forVisionTasks(MP + '/wasm');", "  const files = await FilesetResolver.forVisionTasks(MP + '/wasm'); window.__mpFiles = files;", s)
s = sub1("    detMs = detMs * 0.8 + (performance.now() - t0) * 0.2;", "    detMs = detMs * 0.8 + (performance.now() - t0) * 0.2;\n    pdStep(now);", s)
s = sub1("  bn.classList.toggle('on', on);\n}", "  bn.classList.toggle('on', on);\n  drawPhoneLoc();\n}", s)
s = sub1("const CAM_RT = [];     // estado en vivo por fila (no se guarda)", """CAM_SRC.push(['plx', 'Teléfono visto por la cámara: izquierda ↔ derecha'], ['ply', 'Teléfono visto por la cámara: altura'], ['pls', 'Teléfono visto por la cámara: tamaño (cercanía)']);
CAM_SRC.push(['pbx', 'Físicas: posición media ↔'], ['pby', 'Físicas: altura media'], ['pbspd', 'Físicas: velocidad media'], ['pbhit', 'Físicas: choques por segundo']);
const CAM_RT = [];     // estado en vivo por fila (no se guarda)""", s)

ENGINE = r"""
// ---------------------------------------------------------------- teléfono localizado por la cámara (detector de objetos)
const PD_MODEL = 'https://storage.googleapis.com/mediapipe-models/object_detector/efficientdet_lite0/float16/1/efficientdet_lite0.tflite';
var PLOC = { t: 0, x: 0.5, y: 0.5, w: 0.1, h: 0.2, score: 0, seen: false };
var PD = null, pdBusy = false, pdN = 0, ar3d = null, arCv = null;
const plocSay = (t) => { const e = document.getElementById('plocInfo'); if (e) e.textContent = t; };
async function pdInit() {
  if (PD || pdBusy) return;
  if (!window.__mp || !window.__mpFiles) { plocSay('Primero pulsa «Empezar» para arrancar la cámara.'); return; }
  pdBusy = true; plocSay('Cargando el detector de objetos…');
  for (const dl of ['GPU', 'CPU']) {
    try {
      PD = await window.__mp.ObjectDetector.createFromOptions(window.__mpFiles, { baseOptions: { modelAssetPath: PD_MODEL, delegate: dl },
        runningMode: 'VIDEO', scoreThreshold: 0.2, maxResults: 4, categoryAllowlist: ['cell phone'] });
      plocSay('Buscando el teléfono… (' + dl + ')'); break;
    } catch (e) { plocSay('No se pudo cargar el detector (' + dl + '): ' + (e && e.message ? e.message : e)); }
  }
  pdBusy = false;
}
function pdStep(now) {
  if (!S.plocOn) return;
  if (!PD) { pdInit(); return; }
  if ((pdN++ % 4) !== 0 || !video || !video.videoWidth) return;
  try {
    const r = PD.detectForVideo(video, now), d = (r.detections || [])[0];
    if (d && d.boundingBox) {
      const b = d.boundingBox, nx = 1 - (b.originX + b.width / 2) / VW, ny = (b.originY + b.height / 2) / VH, a = PLOC.seen ? 0.55 : 1;
      PLOC.x += (nx - PLOC.x) * a; PLOC.y += (ny - PLOC.y) * a; PLOC.w = b.width / VW; PLOC.h = b.height / VH;
      PLOC.score = d.categories && d.categories[0] ? d.categories[0].score : 0; PLOC.t = now; PLOC.seen = true;
      plocSay('Teléfono visto (' + Math.round(PLOC.score * 100) + '%).');
    } else if (now - PLOC.t > 600) { PLOC.seen = false; plocSay('No veo el teléfono: ponlo de frente, sin taparlo con la mano.'); }
  } catch (e) { /* fotograma sin datos */ }
  const f = FEAT.v;
  if (PLOC.seen) { f.plx = clamp01(PLOC.x); f.ply = clamp01(1 - PLOC.y); f.pls = clamp01(PLOC.h * 2); } else { f.plx = f.ply = f.pls = undefined; }
}
function drawPhoneLoc() {
  if (!S.plocOn || !PLOC.seen) return;
  const W = cv.width, H = cv.height, w = PLOC.w * W, h = PLOC.h * H, x = PLOC.x * W - w / 2, y = PLOC.y * H - h / 2;
  g.save(); g.globalAlpha = 1;
  g.lineWidth = 3; g.strokeStyle = '#6cc6ff'; g.beginPath(); g.roundRect(x, y, w, h, 10); g.stroke();
  g.fillStyle = 'rgba(108,198,255,0.18)'; g.fill();
  g.font = `600 ${Math.max(12, H / 40)}px system-ui`; g.fillStyle = '#6cc6ff'; g.textAlign = 'left'; g.fillText('📱 teléfono', x, Math.max(14, y - 8));
  if (S.plocAR && telLive()) {
    if (!arCv) { arCv = document.createElement('canvas'); arCv.style.cssText = 'position:fixed;left:-9999px;top:0;width:256px;height:256px'; document.body.appendChild(arCv); ar3d = Phone3D(arCv); }
    ar3d.draw(0, telBeta(), telGamma());
    const sz = Math.max(w, h) * 1.9; g.drawImage(arCv, PLOC.x * W - sz / 2, PLOC.y * H - sz / 2, sz, sz);
  }
  g.restore();
}
document.addEventListener('input', (e) => { if (e.target.id === 'plocOn' && S.plocOn) pdInit(); });

// ---------------------------------------------------------------- físicas musicales
var PHY = { on: false, balls: [], pads: [], flashes: [], hits: [], last: 0, lastNote: '', drag: null, rainT: 0, gsrc: '', m: { x: 0.5, y: 0.5, spd: 0, hit: 0 } };
const PHW = 1000;
const phyH = () => PHW * (cv.height / Math.max(1, cv.width));
const physHue = (i) => (i * 47 + 140) % 360;
const physDeg = (frac) => Math.max(0, Math.min(degrees() - 1, Math.floor(frac * degrees())));
function physNote(frac, speed) {
  const note = noteFor(physDeg(clamp01(frac))), vel = Math.max(20, Math.min(127, Math.round(S.phVel * (0.35 + Math.min(1, speed / 900) * 0.65))));
  noteAt(S.ch, note, vel, performance.now(), S.phDur);
  PHY.hits.push(performance.now()); PHY.lastNote = noteName(note);
  return note;
}
function physBall(x, y, vx, vy) {
  const b = { x, y, vx, vy, r: S.phR * 1.2, hue: physHue(PHY.balls.length + (PHY.cnt = (PHY.cnt || 0) + 1)), cd: {}, age: 0, held: false, ring: [] };
  PHY.balls.push(b); if (PHY.balls.length > 24) PHY.balls.shift();
  return b;
}
function physReset() {
  const H = phyH(); PHY.balls = []; PHY.pads = []; PHY.flashes = []; PHY.rainT = 0;
  if (S.phMode === 'single') physBall(PHW * 0.5, H * 0.3, 120, 0);
  else if (S.phMode === 'swarm') for (let i = 0; i < S.phN; i++) physBall(PHW * (0.15 + 0.7 * Math.random()), H * (0.15 + 0.5 * Math.random()), (Math.random() - 0.5) * 500, (Math.random() - 0.5) * 300);
  else if (S.phMode === 'orbit') for (let i = 0; i < S.phN; i++) { const a = i / S.phN * Math.PI * 2, rr = 160 + 70 * (i % 3); physBall(PHW / 2 + Math.cos(a) * rr, H / 2 + Math.sin(a) * rr, -Math.sin(a) * 300, Math.cos(a) * 300); }
  const np = S.phMode === 'single' || S.phMode === 'swarm' ? S.phPads : 0;
  for (let i = 0; i < np; i++) PHY.pads.push({ x: PHW * (0.2 + 0.6 * ((i * 0.618) % 1)), y: H * (0.18 + 0.5 * ((i * 0.382 + 0.3) % 1)), r: S.phR * 2.2, f: (i + 0.5) / np, pulse: 0 });
}
function physEnter() {
  if (S.mode === 'phys') {
    if (!PHY.on) { PHY.on = true; PHY.last = performance.now(); physReset(); try { if (typeof MO !== 'undefined' && !MO.on) startSensors(); } catch (e) { /* sin sensores */ } requestAnimationFrame(physLoop); }
  } else PHY.on = false;
}
function physGravity() {
  const now = performance.now(), rot = S.phRot === 'auto' ? null : Number(S.phRot);
  let ax = 0, ay = 0, src = 'abajo (sin sensores)', dev = false;
  if (typeof MO !== 'undefined' && MO.on && MO.g != null && now - MO.evT < 1500) { ax = Math.sin(MO.g * Math.PI / 180); ay = Math.sin(MO.b * Math.PI / 180); src = 'sensores de este móvil'; dev = true; }
  else if (telLive()) { ax = -(2 * TEL.v[0] - 1); ay = 2 * TEL.v[1] - 1; src = 'tu móvil por Bluetooth'; }
  else { ay = 0.7; }
  if (Math.hypot(ax, ay) < 0.04 && src !== 'abajo (sin sensores)') { ax = ay = 0; }
  const ang = rot != null ? rot : (dev && screen.orientation ? screen.orientation.angle : 0);
  let u = ax, v = ay;
  if (ang === 90) { u = ay; v = -ax; } else if (ang === 180) { u = -ax; v = -ay; } else if (ang === 270) { u = -ay; v = ax; }
  PHY.gsrc = src;
  return [u, v];
}
function physStep(dt) {
  const H = phyH(), [gx, gy] = physGravity(), G = 1400 * S.phGrav / 100, rest = S.phRest / 100, now = performance.now(), B = PHY.balls;
  const shk = telLive() ? TEL.v[3] : (typeof MO !== 'undefined' && MO.on ? Math.min(1, MO.accMag / 20) : 0);
  if (S.phMode === 'rain') {
    PHY.rainT += dt;
    if (PHY.rainT > 0.45 && B.length < Math.max(2, S.phN * 2)) { PHY.rainT = 0; physBall(PHW * (0.08 + 0.84 * Math.random()), S.phR * 1.2 + 2, (Math.random() - 0.5) * 80, 60); }
    for (let i = B.length - 1; i >= 0; i--) if (B[i].age > 14) B.splice(i, 1);
  }
  for (const b of B) {
    if (b.held) continue;
    let ax = gx * G, ay = gy * G;
    if (S.phMode === 'orbit') {
      const dx = PHW / 2 - b.x, dy = H / 2 - b.y, d = Math.hypot(dx, dy) + 1, k = 95000 / (d + 80);
      ax = gx * G * 0.3 + dx / d * k; ay = gy * G * 0.3 + dy / d * k;
      [150, 260, 380].forEach((rr, ri) => { const out = d > rr; if (b.ring[ri] != null && b.ring[ri] !== out && S.phWall) { physNote(((Math.atan2(dy, dx) / (Math.PI * 2) + 1.5) % 1 + ri / 3) % 1, Math.hypot(b.vx, b.vy)); PHY.flashes.push({ x: b.x, y: b.y, r: 0, hue: b.hue }); } b.ring[ri] = out; });
    }
    b.vx += ax * dt; b.vy += ay * dt;
    if (shk > 0.55) { b.vx += (Math.random() - 0.5) * 9000 * shk * dt; b.vy += (Math.random() - 0.5) * 9000 * shk * dt; }
    const damp = Math.pow(1 - S.phDrag / 1000, dt * 60); b.vx *= damp; b.vy *= damp;
    b.x += b.vx * dt; b.y += b.vy * dt; b.age += dt;
    const wall = (side, frac, sp) => { if (sp > 60 && S.phWall && (!b.cd[side] || now - b.cd[side] > 90)) { b.cd[side] = now; physNote(frac, sp); PHY.flashes.push({ x: b.x, y: b.y, r: 0, hue: b.hue }); } };
    if (b.x < b.r) { b.x = b.r; if (b.vx < 0) { const sp = -b.vx; b.vx = sp * rest; wall('L', 1 - b.y / H, sp); } }
    if (b.x > PHW - b.r) { b.x = PHW - b.r; if (b.vx > 0) { const sp = b.vx; b.vx = -sp * rest; wall('R', 1 - b.y / H, sp); } }
    if (b.y < b.r) { b.y = b.r; if (b.vy < 0) { const sp = -b.vy; b.vy = sp * rest; wall('T', b.x / PHW, sp); } }
    if (b.y > H - b.r) { b.y = H - b.r; if (b.vy > 0) { const sp = b.vy; b.vy = -sp * rest; wall('B', b.x / PHW, sp); } }
    for (const p of PHY.pads) {   // botones fijos: rebotan con un empujón
      const dx = b.x - p.x, dy = b.y - p.y, d = Math.hypot(dx, dy), md = b.r + p.r;
      if (d < md && d > 0) {
        const nx = dx / d, ny = dy / d, vn = b.vx * nx + b.vy * ny;
        b.x = p.x + nx * md; b.y = p.y + ny * md;
        if (vn < 0) { b.vx -= 2.1 * vn * nx; b.vy -= 2.1 * vn * ny; const sp = Math.hypot(b.vx, b.vy); if (!b.cd['p' + p.f] || now - b.cd['p' + p.f] > 90) { b.cd['p' + p.f] = now; physNote(p.f, Math.max(sp, 250)); p.pulse = 1; } }
      }
    }
  }
  for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) {   // choques entre bolas
    const a = B[i], c = B[j], dx = c.x - a.x, dy = c.y - a.y, d = Math.hypot(dx, dy), md = a.r + c.r;
    if (d < md && d > 0) {
      const nx = dx / d, ny = dy / d, ov = (md - d) / 2;
      if (!a.held) { a.x -= nx * ov; a.y -= ny * ov; } if (!c.held) { c.x += nx * ov; c.y += ny * ov; }
      const rv = (c.vx - a.vx) * nx + (c.vy - a.vy) * ny;
      if (rv < 0) {
        const ma = a.r * a.r, mc = c.r * c.r, jj = -(1 + rest) * rv / (1 / ma + 1 / mc);
        a.vx -= jj / ma * nx; a.vy -= jj / ma * ny; c.vx += jj / mc * nx; c.vy += jj / mc * ny;
        const key = 'b' + j;
        if (S.phBall && -rv > 80 && (!a.cd[key] || now - a.cd[key] > 90)) { a.cd[key] = now; physNote((a.x + c.x) / 2 / PHW, -rv); PHY.flashes.push({ x: (a.x + c.x) / 2, y: (a.y + c.y) / 2, r: 0, hue: a.hue }); }
      }
    }
  }
  for (const p of PHY.pads) p.pulse = Math.max(0, p.pulse - dt * 3);
  for (const f of PHY.flashes) f.r += dt * 260;
  PHY.flashes = PHY.flashes.filter((f) => f.r < 70);
  PHY.hits = PHY.hits.filter((t) => now - t < 1000);
  // medidas para el mapeo de Efectos
  const n = Math.max(1, B.length);
  let sx = 0, sy = 0, ss = 0; for (const b of B) { sx += b.x; sy += b.y; ss += Math.hypot(b.vx, b.vy); }
  const m = PHY.m; m.x += (sx / n / PHW - m.x) * 0.3; m.y += ((1 - sy / n / H) - m.y) * 0.3; m.spd += (clamp01(ss / n / 900) - m.spd) * 0.3; m.hit += (clamp01(PHY.hits.length / 8) - m.hit) * 0.3;
  const f = FEAT.v; f.pbx = m.x; f.pby = m.y; f.pbspd = m.spd; f.pbhit = m.hit;
}
function physDraw(now) {
  const W = cv.width, Hc = cv.height, k = W / PHW, H = phyH();
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
  g.fillStyle = S.phTrail ? 'rgba(7,8,13,0.22)' : '#07080d'; g.fillRect(0, 0, W, Hc);
  g.save(); g.scale(k, k); g.textAlign = 'center'; g.textBaseline = 'middle';
  if (S.phMode === 'rain') {   // teclado inferior
    const n = degrees();
    for (let i = 0; i < n; i++) { g.fillStyle = i % 2 ? 'rgba(255,255,255,0.05)' : 'rgba(255,255,255,0.09)'; g.fillRect(PHW * i / n, H - 26, PHW / n - 2, 26); }
  }
  if (S.phMode === 'orbit') { g.strokeStyle = 'rgba(255,255,255,0.12)'; g.lineWidth = 2; [150, 260, 380].forEach((rr) => { g.beginPath(); g.arc(PHW / 2, H / 2, rr, 0, 7); g.stroke(); }); g.fillStyle = 'rgba(184,164,255,0.5)'; g.beginPath(); g.arc(PHW / 2, H / 2, 14, 0, 7); g.fill(); }
  for (const p of PHY.pads) {
    g.beginPath(); g.arc(p.x, p.y, p.r * (1 + p.pulse * 0.15), 0, 7);
    g.fillStyle = `rgba(184,164,255,${0.18 + p.pulse * 0.6})`; g.fill(); g.lineWidth = 4; g.strokeStyle = `rgba(184,164,255,${0.55 + p.pulse * 0.45})`; g.stroke();
    g.fillStyle = '#fff'; g.font = '600 26px system-ui'; g.fillText(noteName(noteFor(physDeg(p.f))), p.x, p.y);
  }
  for (const f of PHY.flashes) { g.beginPath(); g.arc(f.x, f.y, f.r, 0, 7); g.lineWidth = 4; g.strokeStyle = `hsla(${f.hue},90%,70%,${1 - f.r / 70})`; g.stroke(); }
  for (const b of PHY.balls) {
    const gr = g.createRadialGradient(b.x - b.r * 0.3, b.y - b.r * 0.3, b.r * 0.1, b.x, b.y, b.r);
    gr.addColorStop(0, `hsl(${b.hue},95%,82%)`); gr.addColorStop(1, `hsl(${b.hue},80%,48%)`);
    g.beginPath(); g.arc(b.x, b.y, b.r, 0, 7); g.fillStyle = gr; g.fill();
    g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,0.6)'; g.stroke();
  }
  g.restore();
  const bn = document.getElementById('bignote'); bn.textContent = PHY.lastNote || '·'; bn.classList.toggle('on', PHY.hits.length > 0 && now - PHY.hits[PHY.hits.length - 1] < 300);
  const info = document.getElementById('phyInfo'); if (info && now - (PHY.infoT || 0) > 400) { PHY.infoT = now; info.textContent = 'Gravedad: ' + PHY.gsrc + ' · ' + PHY.balls.length + ' bolas'; }
}
function physFit() {
  const r = cv.getBoundingClientRect(), dpr = Math.min(2, window.devicePixelRatio || 1), w = Math.max(200, Math.round(r.width * dpr)), h = Math.max(120, Math.round(r.height * dpr));
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
}
function physLoop(now) {
  if (!PHY.on) return;
  physFit();
  const dt = Math.min(1 / 30, Math.max(0.001, (now - PHY.last) / 1000)); PHY.last = now;
  for (let i = 0; i < 3; i++) physStep(dt / 3);
  physDraw(now);
  if (!video || !det) camSend(now);     // sin cámara, los mapeos de Efectos siguen con las físicas
  requestAnimationFrame(physLoop);
}
{
  const stage = document.getElementById('stage');
  const pt = (e) => { const r = cv.getBoundingClientRect(); return { x: (e.clientX - r.left) / r.width * PHW, y: (e.clientY - r.top) / r.height * phyH() }; };
  stage.addEventListener('pointerdown', (e) => {
    if (S.mode !== 'phys' || e.target.closest('button')) return;
    const p = pt(e), b = physBall(p.x, p.y, 0, 0); b.held = true;
    PHY.drag = { b, lx: p.x, ly: p.y, lt: performance.now(), vx: 0, vy: 0 };
    try { stage.setPointerCapture(e.pointerId); } catch (x) { /* sin captura */ }
  });
  stage.addEventListener('pointermove', (e) => {
    const d = PHY.drag; if (!d) return;
    const p = pt(e), now = performance.now(), dt = Math.max(0.008, (now - d.lt) / 1000);
    d.vx = (p.x - d.lx) / dt * 0.6 + d.vx * 0.4; d.vy = (p.y - d.ly) / dt * 0.6 + d.vy * 0.4;
    d.b.x = p.x; d.b.y = p.y; d.lx = p.x; d.ly = p.y; d.lt = now;
  });
  const up = () => { const d = PHY.drag; if (!d) return; d.b.held = false; d.b.vx = Math.max(-2500, Math.min(2500, d.vx)); d.b.vy = Math.max(-2500, Math.min(2500, d.vy)); PHY.drag = null; };
  stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
  document.getElementById('physAdd').onclick = () => physBall(PHW * (0.2 + 0.6 * Math.random()), S.phR * 2, (Math.random() - 0.5) * 400, 0);
  document.getElementById('physReset').onclick = physReset;
  document.getElementById('physKick').onclick = () => { for (const b of PHY.balls) { b.vx += (Math.random() - 0.5) * 1400; b.vy += (Math.random() - 0.7) * 1400; } };
  const L = { phN: '', phR: ' px', phRest: '%', phGrav: '%', phDrag: '', phPads: '', phDur: ' ms', phVel: '' };
  const upd = () => { for (const [id, u] of Object.entries(L)) { const e = document.getElementById(id + 'V'); if (e) e.textContent = S[id] + u; } };
  document.addEventListener('input', (e) => { upd(); if (['phMode', 'phN', 'phPads', 'phR'].includes(e.target.id) && PHY.on) physReset(); }); upd();
}
"""
s = sub1("window.__pm = {", ENGINE + "\nwindow.__pm = {", s)
