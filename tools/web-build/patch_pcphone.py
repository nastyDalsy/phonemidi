# PC: "Mi móvil" por Bluetooth dentro de la misma página (notas -> sintetizador USB, teclado -> móvil,
# telemetría -> teléfono 3D del visor).  exec'd from build.py; uses s, sub1.

s = sub1('<div class="card" id="bleCard">', """<div class="card" id="phoneCard">
        <h2>Tu móvil (Bluetooth)</h2>
        <p class="help" style="margin-top:0"><b>1</b> En el móvil: PhoneMIDI → Conexión → <b>«Visible por Bluetooth: SÍ»</b>.<br>
          <b>2</b> Aquí pulsa el botón y elige tu móvil. <b>No lo empareses</b> en los ajustes de Windows.<br>
          Lo que toques en el móvil (también con sus manos) sale por el sintetizador de abajo, y el teléfono se ve en 3D en la pestaña <b>Sensores</b>.</p>
        <div class="row">
          <button id="phGo" class="go">📱 Conectar mi móvil</button>
          <button id="phAll" style="flex:.7">Buscar todos</button>
        </div>
        <label class="check"><input type="checkbox" id="phBack" checked> El teclado de mi sintetizador también llega al móvil (para el arpegio)</label>
        <p class="help" id="phState">Sin conectar.</p>
        <p class="help" id="phSynth"></p>
      </div>
      <div class="card" id="bleCard">""", s)

PCJS = r"""
// ---------------------------------------------------------------- PC: mi móvil por Bluetooth
const PH = { dev: null, chr: null, q: Promise.resolve(), n: 0 };
var TEL = { v: [0.5, 0.5, 0, 0], t: 0 };   // var + funciones: el bucle 3D puede llamarlos antes de que se evalúe esta línea
function telLive() { return typeof TEL !== 'undefined' && !!TEL && performance.now() - TEL.t < 1500; }
function telGamma() { return -Math.asin(Math.max(-1, Math.min(1, 2 * TEL.v[0] - 1))) * 180 / Math.PI; }
function telBeta() { return Math.asin(Math.max(-1, Math.min(1, 2 * TEL.v[1] - 1))) * 180 / Math.PI; }
function phState(t, ok) {
  const el = $('phState'); el.innerHTML = t; el.style.color = ok === false ? 'var(--bad)' : (ok ? 'var(--mint)' : '');
  $('phGo').textContent = PH.chr ? '✕ Desconectar mi móvil' : '📱 Conectar mi móvil';
  $('phGo').classList.toggle('go', !PH.chr);
}
function phoneIn(d) {
  if (d[0] >= 0xF0) return;                                                    // reloj, sistema
  if (d[0] === 0xBF && d[1] >= 20 && d[1] <= 23) { TEL.v[d[1] - 20] = d[2] / 127; TEL.t = performance.now(); return; }   // telemetría del móvil
  PH.n++;
  for (const o of outputs()) { try { o.send(d); } catch (e) { /* desenchufado */ } }
}
function parsePh(b) {
  let i = 1, st = 0;
  while (i < b.length) {
    if (b[i] & 0x80) i++;
    if (i >= b.length) break;
    if (b[i] & 0x80) st = b[i++];
    if (!st || st >= 0xF0) { i++; continue; }
    const need = (st & 0xF0) === 0xC0 || (st & 0xF0) === 0xD0 ? 1 : 2, d = [st];
    for (let k = 0; k < need && i < b.length && !(b[i] & 0x80); k++) d.push(b[i++]);
    if (d.length === need + 1) phoneIn(d);
  }
}
function phoneSend(d) {   // lo que toca el teclado del sintetizador, hacia el móvil
  if (!PH.chr || d[0] >= 0xF0 || !$('phBack').checked) return;
  const t = Math.floor(performance.now()) & 0x1FFF;
  const pkt = new Uint8Array([0x80 | ((t >> 7) & 0x3F), 0x80 | (t & 0x7F), ...d]);
  PH.q = PH.q.then(() => PH.chr.writeValueWithoutResponse(pkt)).catch(() => {});
}
async function phAttach(dev) {
  phState('Conectando con <b>' + (dev.name || 'el móvil') + '</b>…');
  const srv = await dev.gatt.connect();
  const chr = await (await srv.getPrimaryService(BLE_SVC)).getCharacteristic(BLE_CHR);
  await chr.startNotifications();
  chr.addEventListener('characteristicvaluechanged', (e) => parsePh(new Uint8Array(e.target.value.buffer)));
  PH.dev = dev; PH.chr = chr;
  phState('<b>Conectado a ' + (dev.name || 'tu móvil') + '</b>. Toca en el móvil: el sonido sale por el sintetizador de «Salida MIDI».', true);
}
async function phConnect(all) {
  if (!navigator.bluetooth) { phState('Este navegador no tiene Bluetooth web. Usa <b>Chrome o Edge</b>.', false); return; }
  try {
    const opts = all ? { acceptAllDevices: true, optionalServices: [BLE_SVC] } : { filters: [{ services: [BLE_SVC] }], optionalServices: [BLE_SVC] };
    const dev = await navigator.bluetooth.requestDevice(opts);
    dev.addEventListener('gattserverdisconnected', async () => {
      PH.chr = null;
      if (PH.manual) { PH.manual = false; phState('Desconectado.'); return; }
      phState('Se perdió la conexión con el móvil, reintentando…', false);
      try { await phAttach(dev); } catch (e) { phState('Se desconectó. Pulsa «Conectar mi móvil».', false); }
    });
    await phAttach(dev);
  } catch (e) {
    if (e && e.name === 'NotFoundError') phState('No elegiste ningún dispositivo. Comprueba que en el móvil «Visible por Bluetooth» está en SÍ, o prueba «Buscar todos».', false);
    else phState('No se pudo conectar: ' + (e && e.message ? e.message : e), false);
  }
}
$('phGo').onclick = () => {
  if (PH.chr) { PH.manual = true; try { PH.dev.gatt.disconnect(); } catch (e) { /* ya no está */ } return; }
  phConnect(false);
};
$('phAll').onclick = () => phConnect(true);
if (window.PhoneMIDI) $('phoneCard').style.display = 'none';
"""
s = sub1("window.__pm = {", PCJS + "\nwindow.__pm = {", s)

# keyboard of the USB synth -> phone as well
s = sub1("i.onmidimessage = (e) => fmIn(e.data);", "i.onmidimessage = (e) => { fmIn(e.data); phoneSend([...e.data]); };", s)

# the 3D phone follows the Bluetooth telemetry when the phone's own sensors are not in use
s = sub1("    if (live) phone3d.draw(MO.a, MO.b, MO.g);\n    else {",
         "    if (live) phone3d.draw(MO.a, MO.b, MO.g);\n    else if (telLive()) phone3d.draw(0, telBeta(), telGamma(), { note: 'tu móvil, por Bluetooth' });\n    else {", s)
s = sub1("window.__pm = {", "setTimeout(() => Object.assign(window.__pm, { phoneIn, parsePh, phoneSend, TEL, PH }), 0);\nwindow.__pm = {", s)

# MIDI del PC desde el principio (antes solo arrancaba al pulsar «Empezar», con la cámara)
s = sub1("window.__pm = {", """async function pcInit() {
  await initMidi();
  const o = allOutputs().find((x) => /felucca|fm-?1|m-vave|skiff/i.test(x.name));
  if (o && S.out === 'all' && !savedS.out) { S.out = o.id; save(); listOutputs(); }
}
if (!window.PhoneMIDI) {
  pcInit();
  setInterval(() => {
    const outs = allOutputs().filter((x) => x.id !== 'pc:bridge');
    const syn = outs.find((x) => /felucca|fm-?1|m-vave|skiff/i.test(x.name));
    $('phSynth').innerHTML = !midi ? 'MIDI del PC: <b>sin permiso</b>. Acepta el aviso del navegador (o recarga la página).'
      : syn ? 'Sintetizador USB: <b>' + syn.name + '</b>' + (S.out === 'all' || S.out === syn.id ? ' ✓' : ' (elige esta salida en «Salida MIDI»)')
      : 'Sintetizador USB: <b>no lo veo</b>. Enchúfalo, enciéndelo y espera unos segundos' + (outs.length ? '. Salidas que veo: ' + outs.map((x) => x.name).join(', ') : '.');
  }, 1000);
}
window.__pm = {""", s)

# ---- diagnóstico: qué sale hacia el sintetizador (manos, notas, efectos)
s = sub1("  for (const o of outputs()) { try { at ? o.send(bytes, at) : o.send(bytes); } catch (e) { /* unplugged */ } } }",
"""  const SS = (window.__SENT = window.__SENT || { n: 0, none: 0, err: 0, last: null });
  const outs = outputs();
  if (outs.length) SS.n++; else SS.none++;
  SS.last = Array.from(bytes);
  for (const o of outs) { try { at ? o.send(bytes, at) : o.send(bytes); } catch (e) { SS.err++; } } }""", s)
s = sub1('        <p class="help" id="phSynth"></p>', """        <p class="help" id="phSynth"></p>
        <p class="help" id="phSent"></p>
        <div class="row"><button id="phFx" type="button">🎛 Probar efecto (brillo, CC 74)</button></div>""", s)
s = sub1("    $('phSynth').innerHTML = !midi ?", """    const SS = window.__SENT || { n: 0, none: 0, err: 0, last: null };
    const dsc = (d) => !d ? '—' : ((d[0] & 0xF0) === 0xB0 ? 'control ' + d[1] + ' = ' + d[2] : (d[0] & 0xF0) === 0x90 ? 'nota ' + d[1] : (d[0] & 0xF0) === 0xE0 ? 'pitch bend' : 'MIDI ' + d.join(' ')) + (d ? ' (canal ' + ((d[0] & 15) + 1) + ')' : '');
    $('phSent').innerHTML = 'Enviado al sintetizador: <b>' + SS.n + '</b> mensajes · último: ' + dsc(SS.last)
      + (SS.none ? '<br><span style="color:var(--bad)">' + SS.none + ' mensajes se perdieron: no había ninguna salida elegida.</span>' : '')
      + (SS.err ? '<br><span style="color:var(--bad)">' + SS.err + ' errores al enviar (¿otro programa tiene el puerto abierto?).</span>' : '');
    if (midi && S.out !== 'all' && !allOutputs().some((x) => x.id === S.out)) { S.out = 'all'; save(); listOutputs(); }   // salida guardada que ya no existe
    $('phSynth').innerHTML = !midi ?""", s)
s = sub1("window.__pm = {", """$('phFx').onclick = () => {
  for (let i = 0; i <= 24; i++) setTimeout(() => send([0xB0 | S.ch, 74, Math.round(64 + 63 * Math.sin(i / 24 * Math.PI * 2))]), i * 60);
};
window.__pm = {""", s)
