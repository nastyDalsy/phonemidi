# Efectos de cámara y teléfono -> sintetizador y VISUALES (Trail Editor, Esfir...) como MIDI.
# exec'd from build.py; uses s, sub1.

# ---- settings
s = sub1("axPat: 'up',", "visOut: 'auto', cm: [], axPat: 'up',", s)

# ---- CSS (6 tabs, rows)
s = sub1("  .tabs { display: grid; grid-template-columns: repeat(5, 1fr);", "  .tabs { display: grid; grid-template-columns: repeat(6, 1fr);", s)
s = sub1("  .kbd-only { display: inline; }", """  .kbd-only { display: inline; }
  .cmrow { border-top: 1px solid var(--line); padding: 10px 0; }
  .cmrow:first-child { border-top: 0; }
  .cmrow .l1 { display: flex; gap: 8px; align-items: center; }
  .cmrow .l1 select { flex: 1; min-width: 0; }
  .cmrow .l2 { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; align-items: center; }
  .cmrow .l2 select, .cmrow .l2 input[type=number] { width: auto; min-height: 40px; padding: 4px 8px; font-size: 14px; flex: 1 1 70px; min-width: 64px; }
  .cmrow input[type=number] { background-image: none; }
  .cmrow button { min-height: 40px; padding: 0 10px; }
  .cmrow .meter { margin-top: 6px; }
  .cmrow label.inv { display: inline-flex; align-items: center; gap: 6px; margin: 0; color: var(--text); font-size: 14px; }""", s)

# ---- tab + pane
s = sub1('<button data-tab="motion" role="tab"><i>📱</i><span>Sensores</span></button>',
         '<button data-tab="motion" role="tab"><i>📱</i><span>Sensores</span></button>\n      <button data-tab="fx" role="tab"><i>🎛</i><span>Efectos</span></button>', s)
s = sub1("  </aside>\n</main>", """    <!-- ===================== EFECTOS DE CÁMARA ===================== -->
    <div class="pane" data-pane="fx">
      <div class="card">
        <h2>Efectos con la cámara</h2>
        <p class="help" style="margin-top:0">Cada fila lleva un movimiento (mano, dos manos, cámara o teléfono) a un control MIDI.
          Puede ir al <b>sintetizador</b> o a tus <b>visuales</b> (Trail Editor, Esfir…), que reciben MIDI de un puerto virtual (loopMIDI en Windows, IAC en Mac).</p>
        <label for="visOut">Salida de los visuales</label>
        <select id="visOut"></select>
        <p class="help" id="visInfo"></p>
        <div class="row" style="margin-top:8px">
          <button id="cmTrail" type="button">Plantilla Trail Editor</button>
          <button id="cmEsfir" type="button">Plantilla Esfir</button>
        </div>
        <div class="row" style="margin-top:8px">
          <button id="cmSyn" type="button">Efectos extra para el FM-1</button>
          <button id="cmClear" type="button" style="flex:.6">Vaciar</button>
        </div>
      </div>
      <div class="card">
        <h2>Mis efectos</h2>
        <div id="cmList"></div>
        <button id="cmAdd" type="button" class="go" style="width:100%;margin-top:8px">+ Añadir efecto</button>
        <p class="help">Para enlazar un control del Trail Editor o de Esfir: clic derecho en el control → <b>MIDI learn</b>, y aquí pulsa <b>«Solo este»</b> en la fila que quieras: manda un barrido solo de ese control y el programa lo aprende.
          Las notas (gatillos) sirven para pads de escena, FLASH, BLACKOUT y FREEZE.</p>
      </div>
    </div>
  </aside>
</main>""", s)

# ---- reset the "hands visible" flags when nothing is seen
s = sub1("  if (!hands.length) {\n    if (now - P.lastSeen > 150) {", "  if (!hands.length) {\n    FEAT.h1 = false; FEAT.h2 = false;\n    if (now - P.lastSeen > 150) {", s)
s = sub1("  hands.sort((a, b) => palm(b).x - palm(a).x); // right of the screen first",
         "  hands.sort((a, b) => palm(b).x - palm(a).x); // right of the screen first\n  camFeatures(hands, now); camSend(now);", s)

ENGINE = r"""
// ---------------------------------------------------------------- efectos de cámara -> MIDI (sintetizador o visuales)
var FEAT = { h1: false, h2: false, v: {} };
const CAM_SRC = [
  ['h1x', 'Mano: izquierda ↔ derecha'], ['h1y', 'Mano: altura'], ['h1open', 'Mano: abrir ↔ cerrar'], ['h1pinch', 'Mano: pinza (pulgar + índice)'],
  ['h1roll', 'Mano: girar la muñeca'], ['h1fing', 'Mano: dedos levantados'], ['h1spd', 'Mano: velocidad'], ['h1near', 'Mano: cercanía a la cámara'],
  ['h2x', 'Otra mano: izquierda ↔ derecha'], ['h2y', 'Otra mano: altura'], ['h2open', 'Otra mano: abrir ↔ cerrar'], ['h2pinch', 'Otra mano: pinza'],
  ['h2roll', 'Otra mano: girar la muñeca'], ['h2fing', 'Otra mano: dedos levantados'], ['h2spd', 'Otra mano: velocidad'], ['h2near', 'Otra mano: cercanía'],
  ['hdist', 'Dos manos: distancia entre ellas'], ['hang', 'Dos manos: inclinación de la línea'], ['hmidx', 'Dos manos: centro ↔'], ['hmidy', 'Dos manos: centro ↕'],
  ['cmov', 'Cámara: cuánto te mueves'], ['clum', 'Cámara: luz'],
  ['tilx', 'Teléfono: inclinar ↔'], ['tily', 'Teléfono: inclinar ↕'], ['tspd', 'Teléfono: movimiento'], ['tshk', 'Teléfono: sacudida']];
const CAM_RT = [];     // estado en vivo por fila (no se guarda)
const camLabel = (id) => (CAM_SRC.find((x) => x[0] === id) || [0, id])[1];
function handFeat(h, pre, now) {
  const size = Math.max(1, dist(h, 0, 9)), pm = palm(h), f = FEAT.v;
  const dx = (mx(h[9]) - mx(h[0])) * VW, dy = (h[9].y - h[0].y) * VH;
  const ang = Math.atan2(dx, -dy) * 180 / Math.PI;
  f[pre + 'x'] = clamp01(pm.x); f[pre + 'y'] = clamp01(1 - pm.y);
  f[pre + 'open'] = clamp01((openness(h) - 1.0) / 0.9);
  f[pre + 'pinch'] = clamp01(1 - (dist(h, 4, 8) / size) / 0.9);
  f[pre + 'roll'] = clamp01(0.5 + ang / 90);
  f[pre + 'fing'] = countFingers(h) / 5;
  f[pre + 'near'] = clamp01((dist(h, 0, 9) / VW - 0.06) / 0.2);
  const pv = FEAT['p' + pre];
  let spd = 0;
  if (pv && now > pv.t) spd = Math.hypot(pm.x - pv.x, pm.y - pv.y) / ((now - pv.t) / 1000);
  f[pre + 'spd'] = clamp01((f[pre + 'spd'] || 0) * 0.7 + 0.3 * clamp01(spd / 1.5));
  FEAT['p' + pre] = { x: pm.x, y: pm.y, t: now };
}
function camFeatures(hands, now) {
  FEAT.h1 = hands.length > 0; FEAT.h2 = hands.length > 1;
  if (hands[0]) handFeat(hands[0], 'h1', now);
  if (hands[1]) handFeat(hands[1], 'h2', now);
  if (hands.length > 1) {
    const a = palm(hands[0]), b = palm(hands[1]), f = FEAT.v;
    f.hdist = clamp01(Math.hypot(a.x - b.x, (a.y - b.y) * VH / VW) / 0.8);
    let g = Math.atan2((b.y - a.y) * VH, (b.x - a.x) * VW) * 180 / Math.PI;
    if (g > 90) g -= 180; if (g < -90) g += 180;
    f.hang = clamp01(0.5 + g / 90);
    f.hmidx = clamp01((a.x + b.x) / 2); f.hmidy = clamp01(1 - (a.y + b.y) / 2);
  }
}
// luz y movimiento de toda la imagen (muestra pequeña del vídeo)
{
  const cv = document.createElement('canvas'); cv.width = 32; cv.height = 18;
  const cx = cv.getContext('2d', { willReadFrequently: true });
  let prev = null;
  setInterval(() => {
    if (!video || !video.videoWidth) return;
    try {
      cx.drawImage(video, 0, 0, 32, 18);
      const d = cx.getImageData(0, 0, 32, 18).data, n = 32 * 18, lum = new Float32Array(n);
      let sum = 0, diff = 0;
      for (let i = 0; i < n; i++) { const l = (d[i * 4] * 0.3 + d[i * 4 + 1] * 0.59 + d[i * 4 + 2] * 0.11) / 255; lum[i] = l; sum += l; if (prev) diff += Math.abs(l - prev[i]); }
      prev = lum;
      const f = FEAT.v;
      f.clum = clamp01(sum / n);
      f.cmov = clamp01((f.cmov || 0) * 0.6 + 0.4 * clamp01(diff / n * 8));
    } catch (e) { /* cámara aún sin imagen */ }
  }, 100);
}
function camValue(src) {
  const f = FEAT.v;
  if (src[0] === 't') {
    if (typeof telLive === 'function' && telLive()) { const k = { tilx: 0, tily: 1, tspd: 2, tshk: 3 }[src]; return TEL.v[k]; }
    if (MO && MO.on && MO.b != null) return { tilx: clamp01(0.5 + (MO.g - MO.zeroG) / 90), tily: clamp01(0.5 + (MO.b - MO.zeroB) / 90), tspd: clamp01(MO.spin / 300), tshk: clamp01(MO.accMag / 20) }[src];
    return null;
  }
  if (src[0] === 'c') return performance.now() - P.lastSeen < 1500 || src === 'clum' || src === 'cmov' ? (f[src] == null ? null : f[src]) : null;
  if (src.startsWith('h1') && !FEAT.h1) return null;
  if (src.startsWith('h2') && !FEAT.h2) return null;
  if (src.startsWith('hd') || src.startsWith('ha') || src.startsWith('hm')) { if (!FEAT.h2) return null; }
  return f[src] == null ? null : f[src];
}
const SYNTH_RE = /felucca|fm-?1|m-vave|skiff/i;
function visOutputs() {
  const all = allOutputs().filter((o) => o.id !== 'pc:bridge');
  if (S.visOut && S.visOut !== 'auto') return all.filter((o) => o.id === S.visOut);
  return all.filter((o) => /loop|iac|virtual|esfir|trail|bus/i.test(o.name) && !SYNTH_RE.test(o.name));
}
function camOut(m, bytes) {
  if (m.dest === 'vis') { for (const o of visOutputs()) { try { o.send(bytes); } catch (e) { /* desenchufado */ } } }
  else send(bytes);
}
function camSend(now) {
  for (let i = 0; i < S.cm.length; i++) {
    const m = S.cm[i], rt = CAM_RT[i] || (CAM_RT[i] = { v: 0, last: -1, on: false });
    if (!m.on) continue;
    let v = camValue(m.src); if (v == null) continue;
    if (m.inv) v = 1 - v;
    rt.v = v;
    if (SW.row === i) continue;                 // mientras barre «solo este», no se mezcla
    if (m.type === 'note') {
      if (!rt.on && v >= m.thr) { rt.on = true; camOut(m, [0x90 | m.ch, m.num & 127, Math.round(60 + 67 * v)]); }
      else if (rt.on && v < m.thr * 0.6) { rt.on = false; camOut(m, [0x80 | m.ch, m.num & 127, 0]); }
    } else if (m.type === 'pb') {
      const pb = Math.round(clamp01(m.min / 127 + v * (m.max - m.min) / 127) * 16383);
      if (pb !== rt.last) { rt.last = pb; camOut(m, [0xE0 | m.ch, pb & 127, (pb >> 7) & 127]); }
    } else {
      const iv = Math.max(0, Math.min(127, Math.round(m.min + v * (m.max - m.min))));
      if (iv !== rt.last) { rt.last = iv; camOut(m, [0xB0 | m.ch, m.num & 127, iv]); }
    }
  }
}
// barrido de un solo control, para que Trail Editor / Esfir / Ableton lo aprendan
var SW = { row: null, t: null };
function camSweep(i) {
  if (SW.row === i) { clearInterval(SW.t); SW.row = null; camUI(); return; }
  clearInterval(SW.t); SW.row = i; const t0 = performance.now();
  SW.t = setInterval(() => {
    const m = S.cm[i]; if (!m) { clearInterval(SW.t); SW.row = null; return; }
    const v = (Math.sin((performance.now() - t0) / 500) + 1) / 2, iv = Math.round(m.min + v * (m.max - m.min));
    if (m.type === 'note') { camOut(m, [0x90 | m.ch, m.num & 127, 100]); setTimeout(() => camOut(m, [0x80 | m.ch, m.num & 127, 0]), 150); }
    else if (m.type === 'pb') { const pb = Math.round(v * 16383); camOut(m, [0xE0 | m.ch, pb & 127, (pb >> 7) & 127]); }
    else camOut(m, [0xB0 | m.ch, m.num & 127, iv]);
  }, 60);
  camUI();
}
// ---- interfaz
const el_ = (id) => document.getElementById(id);
function camNew(src, dest, type, num, ch) { return { on: true, src, dest, type, num, ch: ch || 0, min: 0, max: 127, inv: false, thr: 0.6 }; }
function camUI() {
  const box = el_('cmList'); if (!box) return;
  box.innerHTML = '';
  if (!S.cm.length) box.innerHTML = '<p class="help">Aún no hay efectos. Usa una plantilla o «+ Añadir efecto».</p>';
  S.cm.forEach((m, i) => {
    const r = document.createElement('div'); r.className = 'cmrow';
    const opt = (list, cur) => list.map(([v, l]) => '<option value="' + v + '"' + (String(cur) === String(v) ? ' selected' : '') + '>' + l + '</option>').join('');
    const chs = Array.from({ length: 16 }, (_, k) => [k, 'Canal ' + (k + 1)]);
    r.innerHTML = '<div class="l1"><input type="checkbox" ' + (m.on ? 'checked' : '') + ' data-f="on" aria-label="Activo"><select data-f="src">' + opt(CAM_SRC, m.src) + '</select></div>'
      + '<div class="l2"><select data-f="dest">' + opt([['vis', 'a Visuales'], ['syn', 'a Sintetizador']], m.dest) + '</select>'
      + '<select data-f="type">' + opt([['cc', 'Control (CC)'], ['note', 'Nota (gatillo)'], ['pb', 'Pitch bend']], m.type) + '</select>'
      + (m.type === 'pb' ? '' : '<input type="number" data-f="num" min="0" max="127" value="' + m.num + '" title="' + (m.type === 'note' ? 'Nota' : 'Número de CC') + '">')
      + '<select data-f="ch">' + opt(chs, m.ch) + '</select></div>'
      + '<div class="l2">' + (m.type === 'note' ? '<span style="color:var(--muted);font-size:13px">Dispara al pasar de</span><input type="number" data-f="thr" min="5" max="95" value="' + Math.round(m.thr * 100) + '"><span style="color:var(--muted);font-size:13px">%</span>'
        : '<span style="color:var(--muted);font-size:13px">de</span><input type="number" data-f="min" min="0" max="127" value="' + m.min + '"><span style="color:var(--muted);font-size:13px">a</span><input type="number" data-f="max" min="0" max="127" value="' + m.max + '">')
      + '<label class="inv"><input type="checkbox" data-f="inv" ' + (m.inv ? 'checked' : '') + '> Invertir</label>'
      + '<button type="button" data-a="sweep"' + (SW.row === i ? ' class="go"' : '') + '>' + (SW.row === i ? '■ Parar barrido' : 'Solo este') + '</button>'
      + '<button type="button" data-a="del" aria-label="Quitar">✕</button></div>'
      + '<div class="meter"><i id="cmv' + i + '"></i></div>';
    r.addEventListener('input', (e) => {
      const t = e.target, f = t.dataset.f; if (!f) return;
      if (f === 'on' || f === 'inv') m[f] = t.checked;
      else if (f === 'src' || f === 'dest' || f === 'type') m[f] = t.value;
      else if (f === 'thr') m.thr = Math.max(0.05, Math.min(0.95, Number(t.value) / 100));
      else m[f] = Number(t.value);
      save(); if (f === 'type') camUI();
    });
    r.addEventListener('click', (e) => {
      const a = e.target.dataset && e.target.dataset.a;
      if (a === 'del') { if (SW.row === i) { clearInterval(SW.t); SW.row = null; } S.cm.splice(i, 1); CAM_RT.length = 0; save(); camUI(); }
      if (a === 'sweep') camSweep(i);
    });
    box.appendChild(r);
  });
}
function camPreset(kind) {
  const vis = (src, type, num, extra) => Object.assign(camNew(src, 'vis', type, num, 0), extra || {});
  if (kind === 'clear') S.cm = [];
  else if (kind === 'syn') {
    S.cm = S.cm.filter((m) => m.dest !== 'syn').concat([
      Object.assign(camNew('h1near', 'syn', 'cc', 91, S.ch), {}), Object.assign(camNew('hdist', 'syn', 'cc', 94, S.ch), {}),
      Object.assign(camNew('hang', 'syn', 'cc', 71, S.ch), {}), Object.assign(camNew('cmov', 'syn', 'cc', 93, S.ch), {}),
      Object.assign(camNew('h1spd', 'syn', 'cc', 5, S.ch), {})]);
  } else {
    const ccs = [['h1x', 20], ['h1y', 21], ['h1open', 22], ['h1pinch', 23], ['h1roll', 24], ['h1spd', 25], ['h1near', 26],
      ['h2x', 27], ['h2y', 28], ['h2open', 29], ['hdist', 30], ['hang', 31], ['cmov', 32], ['clum', 33], ['tilx', 34], ['tily', 35]];
    S.cm = S.cm.filter((m) => m.dest !== 'vis').concat(ccs.map(([s2, n]) => vis(s2, 'cc', n)), [
      vis('h1pinch', 'note', 36), vis('h2pinch', 'note', 37), vis('h1open', 'note', 38, { inv: true, thr: 0.8 }), vis('hdist', 'note', 39, { inv: true, thr: 0.85 })]);
  }
  CAM_RT.length = 0; save(); camUI();
}
function visFill() {
  const sel = el_('visOut'); if (!sel) return;
  const all = allOutputs().filter((o) => o.id !== 'pc:bridge');
  const cur = S.visOut || 'auto';
  const sig = all.map((o) => o.id + o.name).join('|') + cur;
  if (sel.dataset.sig === sig) return;
  sel.dataset.sig = sig;
  sel.innerHTML = '<option value="auto">Automática (loopMIDI, IAC, “virtual”…)</option>' + all.map((o) => '<option value="' + o.id + '">' + o.name + '</option>').join('');
  sel.value = all.some((o) => o.id === cur) || cur === 'auto' ? cur : 'auto';
}
{
  const sel = el_('visOut');
  sel.onchange = () => { S.visOut = sel.value; save(); };
  el_('cmAdd').onclick = () => { S.cm.push(camNew('h1x', window.PhoneMIDI ? 'syn' : 'vis', 'cc', 20 + (S.cm.length % 40), S.ch)); save(); camUI(); };
  el_('cmTrail').onclick = () => camPreset('vis');
  el_('cmEsfir').onclick = () => camPreset('vis');
  el_('cmSyn').onclick = () => camPreset('syn');
  el_('cmClear').onclick = () => camPreset('clear');
  camUI();
  setInterval(() => {
    const pane = document.querySelector('.pane.show');
    if (!pane || pane.dataset.pane !== 'fx') return;
    visFill();
    const outs = visOutputs();
    el_('visInfo').innerHTML = window.PhoneMIDI ? 'En la app los efectos van al sintetizador. Para los visuales usa la página en el PC.'
      : outs.length ? 'Salida de los visuales: <b>' + outs.map((o) => o.name).join(', ') + '</b>'
      : 'No veo ningún puerto para los visuales. En Windows crea uno con <b>loopMIDI</b> (un puerto, por ejemplo «PhoneMIDI-visuales») y elígelo aquí; Trail Editor y Esfir lo leen como entrada MIDI.';
    S.cm.forEach((m, i) => { const b = el_('cmv' + i), rt = CAM_RT[i]; if (b) b.style.width = (rt && m.on ? Math.round(rt.v * 100) : 0) + '%'; });
  }, 150);
}
"""
s = sub1("window.__pm = {", ENGINE + "\nwindow.__pm = {", s)

# «Todas las salidas» ya no incluye el puerto de los visuales: el sintetizador no recibe los CC de Trail Editor/Esfir ni al revés
s = sub1("  return S.out === 'all' ? all : all.filter((o) => o.id === S.out);\n}",
         "  return S.out === 'all' ? all.filter((o) => !isVisPort(o)) : all.filter((o) => o.id === S.out);\n}\nfunction isVisPort(o) {\n  if (S.visOut && S.visOut !== 'auto') return o.id === S.visOut;\n  return /loop|iac|virtual|esfir|trail|bus/i.test(o.name) && !/felucca|fm-?1|m-vave|skiff/i.test(o.name);\n}", s)
