# Sensores del teléfono: 3D + telemetría + MIDI + enlace con el PC  (exec'd from build.py; uses s, sub1)
PHONE3D = open('phone3d.js', encoding='utf-8').read()

# ---- CSS
s = sub1("  .tabs { display: grid; grid-template-columns: repeat(4, 1fr);", "  .tabs { display: grid; grid-template-columns: repeat(5, 1fr);", s)
s = sub1("  .kbd-only { display: inline; }", """  .kbd-only { display: inline; }
  .kv { display: grid; grid-template-columns: auto 1fr; gap: 6px 14px; font-size: 14px; }
  .kv dt { color: var(--muted); } .kv dd { margin: 0; text-align: right; font-variant-numeric: tabular-nums; }
  .kv dd.big { color: var(--mint); font-weight: 700; }
  .meter { height: 6px; border-radius: 3px; background: rgba(255,255,255,.1); overflow: hidden; margin-top: 4px; }
  .meter i { display: block; height: 100%; width: 0; background: var(--mint); transition: width .1s; }
  input[type=text] { width: 100%; font: inherit; font-size: 16px; color: var(--text); background: rgba(0,0,0,.3); border: 1px solid var(--line2);
    border-radius: 12px; padding: 11px 12px; min-height: 46px; }
  #phone3d { width: 100%; aspect-ratio: 16 / 10; border-radius: 12px; background: #07080d; display: block; }""", s)
s = sub1("@media (max-width: 520px) { .chip", "@media (max-width: 520px) { .tabs button { font-size: 12px; } .chip", s)

# ---- tab + pane
s = sub1('<button data-tab="midi" role="tab"><i>🔌</i><span>Conexión</span></button>',
         '<button data-tab="midi" role="tab"><i>🔌</i><span>Conexión</span></button>\n      <button data-tab="motion" role="tab"><i>📱</i><span>Sensores</span></button>', s)
s = sub1("  </aside>\n</main>", """    <!-- ===================== SENSORES ===================== -->
    <div class="pane" data-pane="motion">
      <div class="card">
        <h2>Tu teléfono en 3D</h2>
        <canvas id="phone3d"></canvas>
        <div class="row" style="margin-top:10px">
          <button id="sensOn" class="go">▶ Activar sensores</button>
          <button id="sensZero">⌖ Poner a cero</button>
        </div>
        <p class="help" id="sensStatus">Pulsa “Activar sensores”: el giroscopio y el acelerómetro mueven el teléfono 3D.</p>
      </div>
      <div class="card">
        <h2>Qué está haciendo</h2>
        <dl class="kv" id="telem"></dl>
      </div>
      <div class="card">
        <h2>Sensores → MIDI</h2>
        <div class="ccline"><input type="checkbox" id="mpOn"><span>↕ Inclinar adelante / atrás</span><select id="mpCc"></select></div>
        <div class="ccline"><input type="checkbox" id="mrOn"><span>↔ Inclinar a los lados</span><select id="mrCc"></select></div>
        <div class="ccline"><input type="checkbox" id="msOn"><span>⟲ Energía de giro / agitar</span><select id="msCc"></select></div>
        <div class="ccline"><input type="checkbox" id="mdOn"><span>✋ Cercanía de tu mano</span><select id="mdCc"></select></div>
        <p class="help">Inclinación: ±45° alrededor del cero (pulsa “Poner a cero” con el teléfono en tu posición de tocar). Cercanía: la mano a 80 cm = 0 y a 20 cm = máximo. Salen por el canal de melodía.</p>
      </div>
      <div class="card">
        <h2>Enlace con el PC</h2>
        <label for="wsUrl">Dirección del PC (ej. 192.168.1.138:8080)</label>
        <input type="text" id="wsUrl" placeholder="se rellena sola si abres la web desde el PC" autocapitalize="off" autocomplete="off" spellcheck="false">
        <div class="row" style="margin-top:10px"><button id="wsBtn" class="go">🔗 Conectar</button></div>
        <p class="help" id="wsStatus">Envía el giroscopio, la cercanía y el estado al visor 3D que abre el PC (relay.py).</p>
      </div>
    </div>
  </aside>
</main>""", s)

# ---- keys persisted
s = sub1("fmCtl: 'arp', fmCh: 'all',", "mpOn: false, mpCc: 74, mrOn: false, mrCc: 71, msOn: false, msCc: 1, mdOn: false, mdCc: 91, wsUrl: '',\n  fmCtl: 'arp', fmCh: 'all',", s)
s = sub1("const NUM_KEYS = ['fmCcX',", "const NUM_KEYS = ['mpCc', 'mrCc', 'msCc', 'mdCc', 'fmCcX',", s)
s = sub1("const BOOL_KEYS = ['bendOn',", "const BOOL_KEYS = ['mpOn', 'mrOn', 'msOn', 'mdOn', 'bendOn',", s)
s = sub1("const STR_KEYS = ['fmCtl',", "const STR_KEYS = ['wsUrl', 'fmCtl',", s)
s = sub1("fill($('fmCcX'), ccOptions, S.fmCcX);", "for (const k of ['mpCc', 'mrCc', 'msCc', 'mdCc']) fill($(k), ccOptions, S[k]);\nfill($('fmCcX'), ccOptions, S.fmCcX);", s)

# ---- hand distance hook
s = sub1("  P.lastSeen = now;\n", "  P.lastSeen = now;\n  motionHand(hands[0], now);\n", s)

# ---- engine
ENGINE = r"""
// ---------------------------------------------------------------- sensores del teléfono
__PHONE3D__
const MO = { a: null, b: null, g: null, rr: [0, 0, 0], acc: [0, 0, 0], accG: [0, 0, 0], spin: 0, accMag: 0, shakeT: 0, shakeHits: [],
  dist: null, handT: 0, zeroB: 0, zeroG: 0, on: false, evT: 0, motionT: 0, bat: null, src: '' };
const phone3d = Phone3D($('phone3d'));
const sensStatus = (t) => { $('sensStatus').textContent = t; };
function motionHand(h, now) {
  if (!h) return;
  const n = dist(h, 0, 9) / VW;                       // muñeca → nudillo del dedo medio, relativo al ancho de imagen
  const cm = Math.max(10, Math.min(150, 8.55 / Math.max(0.02, n)));   // ~9,5 cm reales, cámara típica de móvil
  MO.dist = MO.dist == null || now - MO.handT > 800 ? cm : MO.dist * 0.7 + cm * 0.3;
  MO.handT = now;
}
async function startSensors() {
  try {
    for (const E of [window.DeviceMotionEvent, window.DeviceOrientationEvent]) {
      if (E && typeof E.requestPermission === 'function') { const r = await E.requestPermission(); if (r !== 'granted') throw new Error('permiso denegado'); }
    }
  } catch (e) { sensStatus('No se pudo activar: ' + (e.message || e)); return; }
  if (!MO.on) {
    const oriEv = 'deviceorientation';
    window.addEventListener(oriEv, (e) => {
      if (e.beta == null && e.gamma == null) return;
      MO.a = e.alpha == null ? 0 : e.alpha; MO.b = e.beta; MO.g = e.gamma; MO.evT = performance.now(); MO.src = oriEv;
    });
    window.addEventListener('devicemotion', (e) => {
      const r = e.rotationRate, a = e.acceleration, ag = e.accelerationIncludingGravity;
      if (r) MO.rr = [r.alpha || 0, r.beta || 0, r.gamma || 0];
      if (a && a.x != null) MO.acc = [a.x, a.y, a.z];
      if (ag && ag.x != null) MO.accG = [ag.x, ag.y, ag.z];
      MO.motionT = performance.now();
      const sp = Math.hypot(MO.rr[0], MO.rr[1], MO.rr[2]);
      MO.spin = MO.spin * 0.6 + sp * 0.4;
      const am = a && a.x != null ? Math.hypot(a.x, a.y, a.z) : Math.abs(Math.hypot(ag ? ag.x : 0, ag ? ag.y : 0, ag ? ag.z : 0) - 9.81);
      MO.accMag = MO.accMag * 0.6 + am * 0.4;
      if (am > 14) { const t = performance.now(); MO.shakeHits = MO.shakeHits.filter((x) => t - x < 700); MO.shakeHits.push(t); if (MO.shakeHits.length >= 3) MO.shakeT = t; }
    });
    MO.on = true;
    if (navigator.getBattery) navigator.getBattery().then((b) => { MO.bat = b; });
  }
  sensStatus('Sensores activos. Mueve el teléfono.');
  setTimeout(() => { if (MO.a == null) sensStatus('No llegan datos del giroscopio. En Chrome hace falta una dirección https:// (o la app); en iPhone, aceptar el permiso.'); }, 1500);
}
$('sensOn').onclick = startSensors;
$('sensZero').onclick = () => { if (MO.b != null) { MO.zeroB = MO.b; MO.zeroG = MO.g; sensStatus('Cero fijado en esta posición.'); } };
function posture() {
  if (MO.b == null) return 'sin datos';
  const b = MO.b, g = MO.g;
  if (Math.abs(b) < 25 && Math.abs(g) < 25) return 'plano, pantalla hacia arriba';
  if (Math.abs(b) > 155 || Math.abs(g) > 155) return 'plano, pantalla hacia abajo';
  if (b > 60 && b < 120 && Math.abs(g) < 40) return 'vertical (como para hacer una foto)';
  if (Math.abs(g) > 60 && Math.abs(b) < 50) return 'de lado (horizontal)';
  if (b < -60 && b > -120) return 'boca abajo, del revés';
  return 'inclinado';
}
function motionState() {
  const t = performance.now();
  if (!MO.on || MO.b == null) return 'sin datos';
  if (t - MO.shakeT < 800) return 'agitándolo';
  if (MO.spin > 120) return 'girando rápido';
  if (MO.spin > 25) return 'moviéndolo / rotando';
  if (MO.accMag > 1.5) return 'desplazándolo';
  return 'quieto';
}
const f1 = (x, d = 0) => (x == null ? '—' : x.toFixed(d));
function renderTelem() {
  const near = MO.dist != null && performance.now() - MO.handT < 600;
  const rows = [
    ['Estado', motionState() + ' · ' + posture(), 'big'],
    ['Inclinación ↕ (beta)', f1(MO.b) + '°'], ['Inclinación ↔ (gamma)', f1(MO.g) + '°'], ['Giro sobre sí mismo (alfa, relativo)', f1(MO.a) + '°'],
    ['Giro', f1(MO.spin) + ' °/s'], ['Aceleración', f1(MO.accMag, 1) + ' m/s²'],
    ['Mano', near ? '≈ ' + Math.round(MO.dist) + ' cm de la cámara' : 'no se ve'],
    ['Pantalla', (screen.orientation && screen.orientation.type) || '—'],
    ['Batería', MO.bat ? Math.round(MO.bat.level * 100) + '%' + (MO.bat.charging ? ' ⚡' : '') : '—'],
    ['Origen de datos', MO.src || 'sin activar']];
  $('telem').innerHTML = rows.map(([k, v, c]) => `<dt>${k}</dt><dd class="${c || ''}">${v}</dd>`).join('');
}
setInterval(() => { if (document.querySelector('.pane.show')?.dataset.pane === 'motion' || document.body.classList.contains('sheet-open')) renderTelem(); }, 200);
let idleT = 0;
(function frame3d() {
  const live = MO.on && MO.b != null && performance.now() - MO.evT < 1500;
  const visible = document.querySelector('.pane.show')?.dataset.pane === 'motion';
  if (visible) {
    if (live) phone3d.draw(MO.a, MO.b, MO.g);
    else { idleT += 0.012; phone3d.draw(idleT * 40, 55 + Math.sin(idleT * 1.3) * 25, Math.sin(idleT) * 30, { note: 'demo — activa los sensores' }); }
  }
  requestAnimationFrame(frame3d);
})();
// sensores → MIDI
setInterval(() => {
  const t = performance.now();
  if (MO.b != null && t - MO.evT < 1500) {
    if (S.mpOn) cc(S.mpCc, 0.5 + (MO.b - MO.zeroB) / 90);
    if (S.mrOn) cc(S.mrCc, 0.5 + (MO.g - MO.zeroG) / 90);
  }
  if (S.msOn && MO.on) cc(S.msCc, Math.max(MO.spin / 300, MO.accMag / 20));
  if (S.mdOn && MO.dist != null && t - MO.handT < 600) cc(S.mdCc, (80 - MO.dist) / 60);
}, 33);
// enlace con el PC (WebSocket → relay.py → visor)
let ws = null;
function wsNorm(v) {
  v = (v || '').trim();
  if (!v) return location.protocol.startsWith('http') ? (location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws' : '';
  if (!/^wss?:\/\//.test(v)) v = (location.protocol === 'https:' ? 'wss://' : 'ws://') + v;
  return v.replace(/\/+$/, '') + (/\/ws$/.test(v) ? '' : '/ws');
}
function wsSet(t, bad) { const el = $('wsStatus'); el.textContent = t; el.style.color = bad ? 'var(--bad)' : ''; }
if (location.protocol.startsWith('http') && !S.wsUrl) { $('wsUrl').value = location.host; S.wsUrl = location.host; }
$('wsBtn').onclick = () => {
  if (ws) { ws.close(); ws = null; $('wsBtn').textContent = '🔗 Conectar'; wsSet('Desconectado.'); return; }
  const url = wsNorm(S.wsUrl);
  if (!url) { wsSet('Escribe la dirección del PC.', true); return; }
  try { ws = new WebSocket(url + '?role=phone'); } catch (e) { wsSet('Dirección no válida: ' + e.message, true); return; }
  wsSet('Conectando a ' + url + '…');
  ws.onopen = () => { $('wsBtn').textContent = '⏹ Desconectar'; wsSet('Conectado. Enviando datos al PC.'); if (!MO.on) startSensors(); };
  ws.onclose = () => { ws = null; $('wsBtn').textContent = '🔗 Conectar'; wsSet('Sin conexión con el PC. ¿Está relay.py abierto y en la misma red?', true); };
  ws.onerror = () => { wsSet('No se pudo conectar (¿certificado, firewall o red?).', true); };
};
setInterval(() => {
  if (!ws || ws.readyState !== 1) return;
  const t = performance.now(), near = MO.dist != null && t - MO.handT < 600;
  ws.send(JSON.stringify({ k: 'sensor', t: Date.now(), ori: [MO.a, MO.b, MO.g], rate: MO.rr, acc: MO.acc, spin: MO.spin, accMag: MO.accMag,
    state: motionState(), posture: posture(), dist: near ? MO.dist : null, hand: near,
    bat: MO.bat ? MO.bat.level : null, mode: S.mode, notes: P.sounding.slice(0, 8), live: MO.b != null && t - MO.evT < 1500 }));
}, 33);
"""
s = sub1("window.__pm = {", ENGINE.replace('__PHONE3D__', PHONE3D) + "\nwindow.__pm = {", s)
