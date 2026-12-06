# Modo EWI en la web: elegir la entrada MIDI y traducir el EWI (soplido -> CC, notas -> canal/transposicion)
# Mismo comportamiento que app/.../EwiBridge.java. Se ejecuta con exec() desde build.py (usa `s` y `sub1`).

# ---- 1. ajustes por defecto y listas de claves (guardado, exportar/importar, enlace con los controles)
s = sub1("wsMidi: true, mpOn: false,",
         "wsMidi: true, ewiOn: false, ewiIn: 'auto', ewiCh: 0, ewiTr: 0, ewiDest: 0, ewiAlsoBr: false, ewiGain: 100, ewiFloor: 0, ewiVel: 0, ewiBend: true, mpOn: false,", s)
s = sub1("'axTrans', 'mpCc',", "'axTrans', 'ewiCh', 'ewiTr', 'ewiDest', 'ewiGain', 'ewiFloor', 'ewiVel', 'mpCc',", s)
s = sub1("'wsMidi', 'axOnMel',", "'wsMidi', 'ewiOn', 'ewiAlsoBr', 'ewiBend', 'axOnMel',", s)
s = sub1("'arpPat', 'synth'];", "'arpPat', 'synth', 'ewiIn'];", s)

# ---- 2. tarjeta en la pestaña Conexión, justo antes de «Salida MIDI»
CARD = '''<div class="card" id="ewiCard">
        <h2>Entrada MIDI · modo EWI</h2>
        <label for="ewiIn">Entrada</label>
        <select id="ewiIn"></select>
        <p class="help" id="ewiInfo"></p>
        <label class="check"><input type="checkbox" id="ewiOn"> <b>Modo EWI</b>: el soplido manda el volumen y las notas salen por el canal de abajo</label>
        <div id="ewiSet">
          <div class="row" style="margin-top:10px">
            <div><label for="ewiCh">Canal de salida (pista)</label><select id="ewiCh"></select></div>
            <div><label for="ewiTr">Transposición: <span id="ewiTrV"></span></label><input type="range" id="ewiTr" min="-24" max="24" step="1" value="0"></div>
          </div>
          <label for="ewiDest">El soplido va a</label>
          <select id="ewiDest">
            <option value="0">CC11 Expresión (volumen que respira) — recomendado</option>
            <option value="1">CC74 Brillo / filtro</option>
            <option value="2">CC7 Volumen de la pista</option>
            <option value="3">CC1 Rueda de modulación</option>
            <option value="4">CC2 tal cual (para MIDI LEARN)</option>
            <option value="5">Nada (ignorar el soplido)</option>
          </select>
          <label class="check"><input type="checkbox" id="ewiAlsoBr"> Mandar el soplido también al brillo (CC74)</label>
          <div class="row">
            <div><label for="ewiGain">Ganancia del soplido: <span id="ewiGainV"></span></label><input type="range" id="ewiGain" min="20" max="250" step="5" value="100"></div>
            <div><label for="ewiFloor">Mínimo al tocar: <span id="ewiFloorV"></span></label><input type="range" id="ewiFloor" min="0" max="80" step="1" value="0"></div>
          </div>
          <label for="ewiVel">Fuerza de las notas</label>
          <select id="ewiVel"><option value="0">La del EWI</option><option value="1">Según la fuerza del soplido</option><option value="2">Fija (100)</option></select>
          <label class="check"><input type="checkbox" id="ewiBend"> Pasar el pitch bend (mordida / lengüeta)</label>
        </div>
        <div style="height:10px;background:rgba(255,255,255,.12);border-radius:5px;overflow:hidden;margin-top:10px"><div id="ewiBar" style="height:100%;width:0;background:#7ce0b0"></div></div>
        <p class="help" id="ewiLive" style="margin-bottom:0">Sin datos del EWI todavía.</p>
      </div>
      '''
s = sub1('<div class="card">\n        <h2>Salida MIDI</h2>', CARD + '<div class="card">\n        <h2>Salida MIDI</h2>', s)

# ---- 3. la entrada MIDI pasa por el filtro de la tarjeta
s = sub1("const bindIn = () => { if (midi && midi.inputs) for (const i of midi.inputs.values()) i.onmidimessage = (e) => { fmIn(e.data); phoneSend([...e.data]); }; };",
         "const bindIn = () => ewiBind();", s)

# ---- 4. motor (traduccion igual que EwiBridge.java)
JS = r'''
// ---------------------------------------------------------------- Entrada MIDI + modo EWI
const EWI_CC = [11, 74, 7, 1, 2, -1];
const EW = { held: new Map(), heldCh: 0, breathIn: 0, breathOut: 0, sent: -1, pending: -1, lastAt: 0, timer: 0, lastNote: -1, lastMsg: 0, ui: 0, names: '' };
const ewiIsEwi = (i) => /ewi|akai/i.test((i.name || '') + ' ' + (i.manufacturer || ''));
function ewiInputs() { return midi && midi.inputs ? [...midi.inputs.values()] : []; }
function ewiAccept(i) {
  const sel = S.ewiIn;
  if (sel === 'all') return true;
  if (sel === 'auto') { const ins = ewiInputs(); return !ins.some(ewiIsEwi) || ewiIsEwi(i); }
  return i.id === sel;
}
function ewiList() {
  const ins = ewiInputs();
  const items = [['Automático (el EWI si lo ve, si no todas)', 'auto'], ['Todas las entradas', 'all'], ...ins.map((i) => [i.name + (ewiIsEwi(i) ? ' · EWI' : ''), i.id])];
  fill($('ewiIn'), items, items.some((x) => x[1] === S.ewiIn) ? S.ewiIn : 'auto');
  const act = ins.filter(ewiAccept);
  $('ewiInfo').innerHTML = !midi ? 'El navegador no da acceso MIDI: usa Chrome o Edge y acepta el permiso.'
    : !ins.length ? 'No veo ninguna entrada. Enchufa el EWI por USB (si no se enciende, mira la alimentación del cable) y espera unos segundos.'
    : 'Escuchando: <b>' + (act.map((i) => i.name).join(', ') || 'ninguna') + '</b>';
}
function ewiBind() {
  if (!(midi && midi.inputs)) { ewiList(); return; }
  const present = new Set();
  for (const i of midi.inputs.values()) {
    present.add(i.id);
    i.onmidimessage = (e) => { if (!ewiAccept(i)) return; if (S.ewiOn) ewiHandle(e.data); else { fmIn(e.data); phoneSend([...e.data]); } };
  }
  ewiList();
}
function ewiSend(st, a, b) { send([st, a & 127, b & 127]); }
function ewiRelease() {
  for (const out of EW.held.values()) ewiSend(0x80 | EW.heldCh, out, 0);
  EW.held.clear();
}
function ewiReset() {
  ewiRelease();
  if (EWI_CC[S.ewiDest] === 11 || EWI_CC[S.ewiDest] === 7) ewiSend(0xB0 | S.ewiCh, EWI_CC[S.ewiDest], 127);   // dejar el sinte audible
  EW.breathIn = EW.breathOut = 0; EW.sent = EW.pending = -1; ewiUi();
}
function ewiFlush() {
  clearTimeout(EW.timer); EW.timer = 0;
  const v = EW.pending; EW.pending = -1;
  if (v < 0 || v === EW.sent) return;
  EW.sent = v; EW.lastAt = performance.now();
  const cc = EWI_CC[S.ewiDest];
  if (cc >= 0) ewiSend(0xB0 | S.ewiCh, cc, v);
  if (S.ewiAlsoBr && cc !== 74) ewiSend(0xB0 | S.ewiCh, 74, v);
}
function ewiBreath(raw) {
  EW.breathIn = raw;
  let v = Math.round(raw * S.ewiGain / 100);
  if (raw > 0 && v < S.ewiFloor) v = S.ewiFloor;
  v = Math.max(0, Math.min(127, v)); EW.breathOut = v;
  if (EWI_CC[S.ewiDest] < 0 && !S.ewiAlsoBr) return;
  EW.pending = v;
  const dt = performance.now() - EW.lastAt;
  if (dt >= 6 || v === 0) ewiFlush();
  else if (!EW.timer) EW.timer = setTimeout(ewiFlush, 6 - dt);   // el soplido no inunda la salida (Bluetooth)
}
function ewiNoteOn(n, vel) {
  const prev = EW.held.get(n);
  if (prev !== undefined) { EW.held.delete(n); ewiSend(0x80 | EW.heldCh, prev, 0); }
  ewiFlush();
  const out = Math.max(0, Math.min(127, n + S.ewiTr));
  const v = S.ewiVel === 1 ? Math.max(1, EW.breathOut > 0 ? EW.breathOut : vel) : S.ewiVel === 2 ? 100 : vel;
  if (!EW.held.size) EW.heldCh = S.ewiCh;
  EW.held.set(n, out); EW.lastNote = out;
  ewiSend(0x90 | EW.heldCh, out, Math.max(1, Math.min(127, v)));
}
function ewiNoteOff(n) {
  const out = EW.held.get(n);
  if (out !== undefined) { EW.held.delete(n); ewiSend(0x80 | EW.heldCh, out, 0); }
}
function ewiHandle(d) {
  const st = d[0];
  if (st >= 0xF0) return;                       // reloj, active sensing, sysex: fuera
  const k = st & 0xF0, d1 = d[1] || 0, d2 = d[2] || 0;
  EW.lastMsg = performance.now();
  if (k === 0x90 && d2 > 0) ewiNoteOn(d1, d2);
  else if (k === 0x80 || k === 0x90) ewiNoteOff(d1);
  else if (k === 0xB0) { if (d1 === 2) ewiBreath(d2); else ewiSend(0xB0 | S.ewiCh, d1, d2); }
  else if (k === 0xD0) ewiBreath(d1);           // soplido como aftertouch de canal
  else if (k === 0xE0) { if (S.ewiBend) ewiSend(0xE0 | S.ewiCh, d1, d2); }
  else if (k === 0xC0) send([0xC0 | S.ewiCh, d1 & 127]);
  ewiUi();
}
function ewiUi() {
  if (EW.ui) return;
  EW.ui = setTimeout(() => {
    EW.ui = 0;
    $('ewiBar').style.width = (EW.breathIn / 127 * 100) + '%';
    $('ewiLive').textContent = EW.lastMsg ? 'Soplido ' + EW.breathIn + ' → ' + EW.breathOut + ' · última nota ' + (EW.lastNote >= 0 ? noteName(EW.lastNote) : '—') + ' · notas sonando ' + EW.held.size : 'Sin datos del EWI todavía.';
  }, 70);
}
function ewiLabels() {
  $('ewiTrV').textContent = (S.ewiTr > 0 ? '+' : '') + S.ewiTr + ' semitonos';
  $('ewiGainV').textContent = S.ewiGain + ' %';
  $('ewiFloorV').textContent = S.ewiFloor;
  $('ewiSet').style.opacity = S.ewiOn ? 1 : 0.5;
}
fill($('ewiCh'), Array.from({ length: 16 }, (_, i) => ['Canal ' + (i + 1) + (i < 6 ? ' · pista ' + (i + 1) : ''), i]), S.ewiCh);
for (const id of ['ewiOn', 'ewiCh', 'ewiDest']) $(id).addEventListener('input', () => { ewiReset(); ewiLabels(); });
for (const id of ['ewiIn', 'ewiTr', 'ewiGain', 'ewiFloor', 'ewiVel', 'ewiBend', 'ewiAlsoBr']) $(id).addEventListener('input', () => { if (id === 'ewiIn') { ewiRelease(); ewiList(); } ewiLabels(); });
$('ewiIn').addEventListener('input', ewiList);
if (window.PhoneMIDI) {   // dentro de la app el EWI lo gestiona la pestaña Conexión nativa (cable USB-C OTG)
  $('ewiCard').innerHTML = '<h2>Modo EWI</h2><p class="help" style="margin-bottom:0">En la app el EWI se conecta en la pantalla principal, pestaña <b>Conexión</b> (cable USB-C OTG). Esta tarjeta es para usar la página en el ordenador.</p>';
}
ewiLabels(); ewiList();
'''
s = sub1("window.__pm = {", JS + "\nwindow.__pm = {", s)
