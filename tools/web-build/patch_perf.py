# Velocidad y reconocimiento de la cámara, botones aéreos adaptables y pantalla completa.
# exec'd from build.py; uses s, sub1.

# ---- settings
s = sub1("visOut: 'auto',", "camQ: 'fast', camFace: 'user', recog: 'normal', nHands: 2, abScale: 100, abAuto: true, abOpacity: 100, abOutline: false, dim: 25,\n  visOut: 'auto',", s)
s = sub1("const NUM_KEYS = [", "const NUM_KEYS = ['nHands', 'abScale', 'abOpacity', 'dim', ", s)
s = sub1("const BOOL_KEYS = [", "const BOOL_KEYS = ['abAuto', 'abOutline', ", s)
s = sub1("const STR_KEYS = [", "const STR_KEYS = ['camQ', 'camFace', 'recog', ", s)

# ---- CSS
s = sub1("  .kbd-only { display: inline; }", """  .kbd-only { display: inline; }
  .hint2 { position: absolute; left: 50%; top: 52px; transform: translateX(-50%); display: none; max-width: calc(100% - 24px); text-align: center;
    background: rgba(8,9,14,.82); border: 1px solid var(--line2); border-radius: 12px; padding: 8px 14px; font-size: 14px; color: #fff; pointer-events: none; z-index: 3; }
  #fsExit { display: none; position: absolute; top: 10px; right: 10px; z-index: 6; min-height: 46px; min-width: 46px; padding: 0; border-radius: 50%;
    background: rgba(8,9,14,.7); border: 1px solid var(--line2); font-size: 18px; }
  body.fs #fsExit { display: block; }
  body.fs header, body.fs .tip, body.fs aside, body.fs .tabs { display: none !important; }
  body.fs main { display: block !important; padding: 0 !important; height: 100dvh !important; }
  body.fs main > section { position: fixed !important; inset: 0 !important; height: 100dvh !important; margin: 0 !important; padding: 0 !important; background: #000; z-index: 30; }
  body.fs .stage, body.fs .stage:has(#start:not([style*="none"])) { height: 100% !important; min-height: 0 !important; aspect-ratio: auto !important; border-radius: 0; border: 0; box-shadow: none; }
  body.fs canvas#view { object-fit: contain; }
  body.fs .alert { top: 64px; }
  body.fs .bignote { right: 66px; }""", s)

# ---- HTML: camera/recognition card + air buttons card, quick fullscreen button, hint
s = sub1('<div class="card">\n        <h2>Respuesta</h2>', """<div class="card">
        <h2>Cámara y reconocimiento</h2>
        <label for="camQ">Calidad de la cámara</label>
        <select id="camQ"><option value="fast">Rápida · 640×480 (recomendada en móvil)</option><option value="normal">Normal · 1280×720</option><option value="high">Alta · 1920×1080</option></select>
        <label for="camFace">Cámara</label>
        <select id="camFace"><option value="user">Frontal</option><option value="environment">Trasera</option></select>
        <label for="recog">Reconocimiento de la mano</label>
        <select id="recog"><option value="strict">Estricto (menos falsos positivos)</option><option value="normal">Normal</option><option value="sensitive">Sensible (poca luz o mano lejos)</option></select>
        <label for="nHands">Manos que sigue</label>
        <select id="nHands"><option value="1">Una (más rápido)</option><option value="2">Dos</option></select>
        <div class="row" style="margin-top:10px"><button id="camApply" type="button">↻ Aplicar cámara</button><button id="fsBtn" type="button">⛶ Pantalla completa</button></div>
        <p class="help" id="camStats"></p>
      </div>
      <div class="card">
        <h2>Botones aéreos</h2>
        <label class="check"><input type="checkbox" id="abAuto"> Adaptar el tamaño a la pantalla</label>
        <label for="abScale">Tamaño · <span id="abScaleV"></span></label>
        <input type="range" id="abScale" min="60" max="180" value="100">
        <label for="abOpacity">Visibilidad · <span id="abOpacityV"></span></label>
        <input type="range" id="abOpacity" min="30" max="100" value="100">
        <label for="dim">Oscurecer la imagen de la cámara · <span id="dimV"></span></label>
        <input type="range" id="dim" min="0" max="70" value="25">
        <label class="check"><input type="checkbox" id="abOutline"> Contorno marcado</label>
        <p class="help">Afecta a los botones del Omnichord y a los hexágonos. El tamaño de los hexágonos también se cambia en Tocar → Modo → Hexágonos.</p>
      </div>
      <div class="card">
        <h2>Respuesta</h2>""", s)
s = sub1('<button type="button" id="qPanic"', '<button type="button" id="qFs" aria-label="Pantalla completa">⛶</button>\n        <button type="button" id="qPanic"', s)
s = sub1('<div class="start" id="start">', '<div class="hint2" id="camHint" role="status"></div>\n      <button type="button" id="fsExit" aria-label="Salir de pantalla completa">✕</button>\n      <div class="start" id="start">', s)
s = sub1('id="hexRows" min="3" max="9"', 'id="hexRows" min="2" max="12"', s)

# ---- camera: lighter constraints, capped canvas, faster context, adaptive frame skipping
s = sub1("video: { width: { ideal: 1280 }, height: { ideal: 720 }, frameRate: { ideal: 60 }, facingMode: 'user' } });", "video: camConstraints() });", s)
s = sub1("  video.srcObject = stream;", """  video.srcObject = stream;
  try { await stream.getVideoTracks()[0].applyConstraints({ advanced: [{ focusMode: 'continuous' }, { exposureMode: 'continuous' }, { whiteBalanceMode: 'continuous' }] }); } catch (e) { /* no todos los móviles lo permiten */ }""", s)
s = sub1("  cv.width = VW; cv.height = VH;", "  { const k = Math.min(1, 960 / VW); cv.width = Math.round(VW * k); cv.height = Math.round(VH * k); }", s)
s = sub1("const cv = $('view'), g = cv.getContext('2d');", "const cv = $('view'), g = cv.getContext('2d', { alpha: false, desynchronized: true });", s)
s = sub1("    lastVT = video.currentTime;\n    const t0 = performance.now();", "    lastVT = video.currentTime;\n    if (detMs > 38 && (window.__sk = !window.__sk)) { requestAnimationFrame(loop); return; }   // detector lento: salta fotogramas alternos\n    const t0 = performance.now();", s)
s = sub1("  chip.textContent = 'Detector: ' + delegate; chip.className = 'chip ' + (delegate === 'GPU' ? 'ok' : '');", "  chip.textContent = 'Detector: ' + delegate; chip.className = 'chip ' + (delegate === 'GPU' ? 'ok' : '');\n  applyRecog();", s)

# ---- draw: dimming, visibility, outlines
s = sub1("  g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(0, 0, W, H);", "  g.fillStyle = 'rgba(0,0,0,' + (S.dim / 100) + ')'; g.fillRect(0, 0, W, H);", s)
s = sub1("  if (S.mode === 'hex') drawHex(info);\n  if (S.mode === 'omni') drawOmni(info);", "  g.globalAlpha = S.abOpacity / 100;\n  if (S.mode === 'hex') drawHex(info);\n  if (S.mode === 'omni') drawOmni(info);\n  g.globalAlpha = 1;", s)
s = sub1("    g.beginPath(); g.roundRect(x + 4, y + 4, bw - 8, bh - 8, 12); g.fill();", "    g.beginPath(); g.roundRect(x + 4, y + 4, bw - 8, bh - 8, 12); g.fill();\n    if (S.abOutline) { g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,0.65)'; g.stroke(); }", s)
s = sub1("    g.fill();\n    for (let s = 0; s < 2; s++) {", "    g.fill();\n    if (S.abOutline) { g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,0.65)'; g.stroke(); }\n    for (let s = 0; s < 2; s++) {", s)

ENGINE = r"""
// ---------------------------------------------------------------- cámara rápida, botones aéreos y pantalla completa
function camConstraints() {
  const q = { fast: [640, 480, 30], normal: [1280, 720, 30], high: [1920, 1080, 30] }[S.camQ] || [640, 480, 30];
  return { width: { ideal: q[0] }, height: { ideal: q[1] }, frameRate: { ideal: q[2], max: 60 }, facingMode: S.camFace === 'environment' ? 'environment' : 'user' };
}
function applyRecog() {
  if (!det) return;
  const c = { strict: 0.65, normal: 0.5, sensitive: 0.35 }[S.recog] || 0.5;
  try { det.setOptions({ numHands: S.nHands === 1 ? 1 : 2, minHandDetectionConfidence: c, minHandPresenceConfidence: c, minTrackingConfidence: Math.max(0.3, c - 0.05) }); }
  catch (e) { console.warn('setOptions', e); }
}
async function camRestart() {
  const st = document.getElementById('camStats');
  if (!video) { st.textContent = 'La cámara se aplicará al pulsar «Empezar».'; return; }
  try {
    const old = video.srcObject; if (old) old.getTracks().forEach((t) => t.stop());
    await initCamera(); lastVT = -1; applyRecog(); st.textContent = 'Cámara cambiada.';
  } catch (e) { st.textContent = 'No se pudo cambiar la cámara: ' + (e && e.message ? e.message : e); }
}
// botones aéreos: tamaño (a mano o automático según la pantalla). Se cambian los cuadros que usan el dibujo y la detección.
const OMNI0 = Object.assign({}, OMNI_BOX), PLATE0 = Object.assign({}, PLATE);
function abEff() {
  const w = document.getElementById('stage').clientWidth || 640;
  const auto = S.abAuto ? Math.max(0.85, Math.min(1.6, 520 / w)) : 1;
  return auto * S.abScale / 100;
}
function applyAB() {
  const k = abEff();
  const fit = (b0, b, lo, hi) => {
    const w = Math.min(hi - lo, b0.w * k), h = Math.min(0.98, b0.h * k), cx = b0.x + b0.w / 2, cy = b0.y + b0.h / 2;
    b.w = w; b.h = h; b.x = Math.max(lo, Math.min(hi - w, cx - w / 2)); b.y = Math.max(0.01, Math.min(0.99 - h, cy - h / 2));
  };
  fit(OMNI0, OMNI_BOX, 0.01, 0.58); fit(PLATE0, PLATE, 0.6, 0.99);
}
function abLabels() {
  const set = (id, t) => { const e = document.getElementById(id); if (e) e.textContent = t; };
  set('abScaleV', S.abScale + '%' + (S.abAuto ? ' (×' + abEff().toFixed(2) + ' con el ajuste automático)' : ''));
  set('abOpacityV', S.abOpacity + '%'); set('dimV', S.dim + '%');
}
document.addEventListener('input', (e) => { if (['abAuto', 'abScale', 'abOpacity', 'dim'].includes(e.target.id)) { applyAB(); abLabels(); } if (['recog', 'nHands'].includes(e.target.id)) applyRecog(); });
window.addEventListener('resize', () => { applyAB(); abLabels(); });
applyAB(); abLabels();
document.getElementById('camApply').onclick = camRestart;
// pantalla completa (en la app, con la barra del sistema oculta y en horizontal)
function setFs(on) {
  document.body.classList.toggle('fs', on);
  if (on) document.body.classList.remove('sheet-open');
  if (window.PhoneMIDI && window.PhoneMIDI.setFullscreen) { try { window.PhoneMIDI.setFullscreen(on); } catch (e) { /* sin puente */ } }
  else {
    const d = document, root = d.documentElement;
    if (on) { try { const pr = (root.requestFullscreen || root.webkitRequestFullscreen || function () {}).call(root); if (pr && pr.catch) pr.catch(() => {}); } catch (e) { /* denegado */ } try { screen.orientation.lock('landscape').catch(() => {}); } catch (e) { /* no permitido */ } }
    else { try { if (d.fullscreenElement) d.exitFullscreen(); } catch (e) { /* ya salió */ } try { screen.orientation.unlock(); } catch (e) { /* no bloqueado */ } }
  }
  setTimeout(() => { applyAB(); abLabels(); }, 200);
}
const fsToggle = () => setFs(!document.body.classList.contains('fs'));
document.getElementById('qFs').onclick = fsToggle;
document.getElementById('fsBtn').onclick = fsToggle;
document.getElementById('fsExit').onclick = () => setFs(false);
document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement && document.body.classList.contains('fs') && !window.PhoneMIDI) { document.body.classList.remove('fs'); applyAB(); } });
window.pmFsExit = () => setFs(false);   // lo llama el botón «atrás» de Android
window.pmFsOn = () => document.body.classList.contains('fs');
// ayuda en pantalla: poca luz, mano lejos, no se ve la mano
setInterval(() => {
  const h = document.getElementById('camHint'), started = document.getElementById('start').style.display === 'none';
  if (!started || !video || !det || document.body.classList.contains('nocam')) { h.style.display = 'none'; return; }
  const lum = FEAT.v.clum, seen = performance.now() - P.lastSeen < 700;
  let msg = '';
  if (lum != null && lum < 0.18) msg = 'Poca luz: acércate a una ventana o enciende una lámpara';
  else if (!seen) msg = 'No veo la mano: ponla de frente, con la palma abierta, a 40–80 cm';
  else if (FEAT.h1 && FEAT.v.h1near != null && FEAT.v.h1near < 0.1) msg = 'La mano está lejos: acércala un poco';
  h.textContent = msg; h.style.display = msg ? 'block' : 'none';
  const st = document.getElementById('camStats');
  if (st && document.querySelector('.pane.show') && document.querySelector('.pane.show').dataset.pane === 'sound') st.textContent = delegate + ' · detección ' + detMs.toFixed(0) + ' ms · ' + fps.toFixed(0) + ' fps · ' + VW + '×' + VH;
}, 400);
"""
s = sub1("window.__pm = {", ENGINE + "\nwindow.__pm = {", s)
