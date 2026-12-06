# Mano izquierda / dos voces, Omnichord para zurdos, fuentes por mano, mapeos con curva y parámetros internos,
# arpegiador más dinámico y exportar/importar configuración.  exec'd from build.py; uses s, sub1.

# ---- settings
s = sub1("camQ: 'fast',", "handFx: 'fx', omniSwap: false, axEuc: false, axEucK: 5, axEucN: 8, axEucRot: 0, axEvolve: 'off', axEvolveN: 16, axRatchet: 1, axOctJump: 0, axGhost: 0, axGateLfo: 0, axVelPat: 'none',\n  camQ: 'fast',", s)
s = sub1("const NUM_KEYS = [", "const NUM_KEYS = ['axEucK', 'axEucN', 'axEucRot', 'axEvolveN', 'axRatchet', 'axOctJump', 'axGhost', 'axGateLfo', ", s)
s = sub1("const BOOL_KEYS = [", "const BOOL_KEYS = ['omniSwap', 'axEuc', ", s)
s = sub1("const STR_KEYS = [", "const STR_KEYS = ['handFx', 'axEvolve', 'axVelPat', ", s)

# ---- manos: quién toca, la otra mano, Omnichord para zurdos
s = sub1('<select id="hand"><option value="right">Derecha (la de la derecha de la pantalla)</option><option value="left">Izquierda</option></select>',
 """<select id="hand"><option value="right">Derecha</option><option value="left">Izquierda</option><option value="both">Las dos: cada mano toca su propia voz (Mano Pro)</option></select>
        <label for="handFx">La otra mano controla…</label>
        <select id="handFx"><option value="fx">Efectos (brillo, vibrato…)</option><option value="none">Nada (solo toca una mano)</option></select>
        <label class="check"><input type="checkbox" id="omniSwap"> Omnichord para zurdos: la mano derecha elige el acorde y la izquierda rasguea</label>""", s)
s = sub1("const F = { x: new OneEuro(6),", "const F = { x2: new OneEuro(6), x: new OneEuro(6),", s)
s = sub1("  const height2 = h2 ? clamp01(1 - (F.y2.f(palm(h2).y, t) - 0.1) / 0.8) : null;", "  const height2 = h2 && S.handFx !== 'none' ? clamp01(1 - (F.y2.f(palm(h2).y, t) - 0.1) / 0.8) : null;", s)
s = sub1("""    case 'pro': {
      const d = quantize(x);
      P.deg = d;
      setNotes(P.pinchOn ? [noteFor(d)] : [], vel);""", """    case 'pro': {
      const d = quantize(x);
      P.deg = d;
      setNotes(P.pinchOn ? [noteFor(d)] : [], vel);
      if (S.hand === 'both') proSecond(h2, t, vel);
      else if (P.voices[1].length) { setVoice(1, [], 0); P.pinchOn2 = false; }""", s)
s = sub1("function quantize(pos) {", """// segunda voz de «Mano Pro» cuando tocan las dos manos (la izquierda va por su cuenta)
function proSecond(h2, t, vel) {
  if (!h2) { if (P.voices[1].length) setVoice(1, [], 0); P.pinchOn2 = false; return; }
  const size2 = Math.max(1, dist(h2, 0, 9)), pd2 = dist(h2, 4, 8) / size2, pOn = S.pinch / 100;
  if (!P.pinchOn2 && pd2 < pOn) P.pinchOn2 = true; else if (P.pinchOn2 && pd2 > pOn + 0.15) P.pinchOn2 = false;
  const x2 = zoneX(F.x2.f((mx(h2[4]) + mx(h2[8])) / 2, t)), n = degrees(), f = clamp01(x2) * n;
  let d = P.deg2 == null ? -1 : P.deg2;
  if (d < 0 || d >= n || f < d - 0.15 || f > d + 1.15) d = Math.min(n - 1, Math.floor(f));
  P.deg2 = d;
  setVoice(1, P.pinchOn2 ? [noteFor(d)] : [], vel);
}
function quantize(pos) {""", s)
s = sub1("for (const h of hands) { if (palm(h).x < 0.5) { if (!chordH) chordH = h; } else if (!strumH) strumH = h; }",
         "for (const h of hands) { if ((palm(h).x < 0.5) !== !!S.omniSwap) { if (!chordH) chordH = h; } else if (!strumH) strumH = h; }", s)
# mirrored Omnichord layout for left-handed play
s = sub1("  fit(OMNI0, OMNI_BOX, 0.01, 0.58); fit(PLATE0, PLATE, 0.6, 0.99);",
 """  const mir = (b) => (S.omniSwap ? Object.assign({}, b, { x: 1 - b.x - b.w }) : b);
  if (S.omniSwap) { fit(mir(OMNI0), OMNI_BOX, 0.42, 0.99); fit(mir(PLATE0), PLATE, 0.01, 0.4); }
  else { fit(OMNI0, OMNI_BOX, 0.01, 0.58); fit(PLATE0, PLATE, 0.6, 0.99); }""", s)
s = sub1("['abAuto', 'abScale', 'abOpacity', 'dim'].includes(e.target.id)", "['abAuto', 'abScale', 'abOpacity', 'dim', 'omniSwap'].includes(e.target.id)", s)

# ---- fuentes por mano (izquierda / derecha del usuario)
s = sub1("const CAM_RT = [];     // estado en vivo por fila (no se guarda)", """{
  const HF = [['x', 'izquierda ↔ derecha'], ['y', 'altura'], ['open', 'abrir ↔ cerrar'], ['pinch', 'pinza'], ['roll', 'girar la muñeca'], ['fing', 'dedos levantados'], ['spd', 'velocidad'], ['near', 'cercanía']];
  for (const [side, label] of [['hL', 'Mano IZQUIERDA'], ['hR', 'Mano DERECHA']]) for (const [k, l] of HF) CAM_SRC.push([side + k, label + ': ' + l]);
}
const CAM_RT = [];     // estado en vivo por fila (no se guarda)""", s)
s = sub1("  if (hands[1]) handFeat(hands[1], 'h2', now);", """  if (hands[1]) handFeat(hands[1], 'h2', now);
  FEAT.hR = false; FEAT.hL = false;       // por lado de la pantalla: el vídeo va en espejo, así que es la mano derecha/izquierda del usuario
  if (hands.length > 1) { handFeat(hands[0], 'hR', now); handFeat(hands[1], 'hL', now); FEAT.hR = FEAT.hL = true; }
  else if (hands.length === 1) { if (palm(hands[0]).x >= 0.5) { handFeat(hands[0], 'hR', now); FEAT.hR = true; } else { handFeat(hands[0], 'hL', now); FEAT.hL = true; } }""", s)
s = sub1("FEAT.h1 = false; FEAT.h2 = false;\n    if (now - P.lastSeen > 150) {", "FEAT.h1 = false; FEAT.h2 = false; FEAT.hR = false; FEAT.hL = false;\n    if (now - P.lastSeen > 150) {", s)
s = sub1("  if (src.startsWith('h2') && !FEAT.h2) return null;", "  if (src.startsWith('h2') && !FEAT.h2) return null;\n  if (src.startsWith('hR') && !FEAT.hR) return null;\n  if (src.startsWith('hL') && !FEAT.hL) return null;", s)

# ---- mapeos: curva, escalones, suavizado y parámetros internos de la app
s = sub1("function camNew(src, dest, type, num, ch) { return { on: true, src, dest, type, num, ch: ch || 0, min: 0, max: 127, inv: false, thr: 0.6 }; }",
         "function camNew(src, dest, type, num, ch) { return { on: true, src, dest, type, num, ch: ch || 0, min: 0, max: 127, inv: false, thr: 0.6, curve: 'lin', steps: 0, smooth: 0, tgt: 'axRate' }; }", s)
s = sub1("    if (m.inv) v = 1 - v;\n    rt.v = v;\n    if (SW.row === i) continue;                 // mientras barre «solo este», no se mezcla",
         "    if (m.inv) v = 1 - v;\n    v = camShape(m, rt, v);\n    rt.v = v;\n    if (SW.row === i) continue;                 // mientras barre «solo este», no se mezcla\n    if (m.dest === 'int') { camInt(m, v); continue; }", s)
HELPERS = r"""
const INT_T = [['axRate', 'Arpegio: velocidad (de blanca a 1/32)', 0, 7], ['axPat', 'Arpegio: patrón', 0, 15], ['axOct', 'Arpegio: octavas', 1, 4],
  ['axGate', 'Arpegio: duración de las notas', 10, 100], ['axSwing', 'Arpegio: swing', 0, 100], ['axProb', 'Arpegio: probabilidad', 10, 100],
  ['axTrans', 'Arpegio: transposición', -12, 12], ['axVel', 'Arpegio: fuerza', 20, 127], ['axRatchet', 'Arpegio: ratchet (repeticiones rápidas)', 1, 4],
  ['axOctJump', 'Arpegio: saltos de octava', 0, 100], ['axEucK', 'Arpegio: pulsos del ritmo euclídeo', 1, 16], ['bpm', 'Tempo (bpm)', 60, 180]];
function camShape(m, rt, v) {
  if (m.curve === 'exp') v = v * v; else if (m.curve === 'log') v = Math.sqrt(v); else if (m.curve === 'sig') v = v * v * (3 - 2 * v);
  if (m.steps > 1) v = Math.round(v * (m.steps - 1)) / (m.steps - 1);
  const sm = Math.max(0, Math.min(0.95, (m.smooth || 0) / 100));
  rt.s = rt.s == null ? v : rt.s + (v - rt.s) * (1 - sm);
  return rt.s;
}
function camInt(m, v) {
  const t = INT_T.find((x) => x[0] === m.tgt); if (!t) return;
  const f = clamp01(m.min / 127 + v * (m.max - m.min) / 127), val = t[2] + f * (t[3] - t[2]);
  if (m.tgt === 'bpm') { const b = Math.round(val); if (b !== S.bpm) { S.bpm = b; $('bpm').value = b; labels(); } return; }
  AX.ext[m.tgt] = val;
}
function camUI() {
  const box = el_('cmList'); if (!box) return;
  box.innerHTML = '';
  if (!S.cm.length) box.innerHTML = '<p class="help">Aún no hay efectos. Usa una plantilla o «+ Añadir efecto».</p>';
  const opt = (list, cur) => list.map(([v, l]) => '<option value="' + v + '"' + (String(cur) === String(v) ? ' selected' : '') + '>' + l + '</option>').join('');
  const chs = Array.from({ length: 16 }, (_, k) => [k, 'Canal ' + (k + 1)]);
  const num = (f, v, lo, hi, title) => '<input type="number" data-f="' + f + '" min="' + lo + '" max="' + hi + '" value="' + v + '" title="' + title + '">';
  const sm = (t) => '<span style="color:var(--muted);font-size:13px">' + t + '</span>';
  S.cm.forEach((m, i) => {
    if (m.curve == null) m.curve = 'lin';
    if (m.steps == null) m.steps = 0;
    if (m.smooth == null) m.smooth = 0;
    if (!m.tgt) m.tgt = 'axRate';
    const r = document.createElement('div'); r.className = 'cmrow';
    const isInt = m.dest === 'int';
    r.innerHTML = '<div class="l1"><input type="checkbox" ' + (m.on ? 'checked' : '') + ' data-f="on" aria-label="Activo"><select data-f="src">' + opt(CAM_SRC, m.src) + '</select></div>'
      + '<div class="l2"><select data-f="dest">' + opt([['vis', 'a Visuales'], ['syn', 'a Sintetizador'], ['int', 'a un parámetro de la app']], m.dest) + '</select>'
      + (isInt ? '<select data-f="tgt" style="flex:2 1 180px">' + opt(INT_T.map((t) => [t[0], t[1]]), m.tgt) + '</select>'
        : '<select data-f="type">' + opt([['cc', 'Control (CC)'], ['note', 'Nota (gatillo)'], ['pb', 'Pitch bend']], m.type) + '</select>'
          + (m.type === 'pb' ? '' : num('num', m.num, 0, 127, m.type === 'note' ? 'Nota' : 'Número de CC'))
          + '<select data-f="ch">' + opt(chs, m.ch) + '</select>') + '</div>'
      + '<div class="l2">' + (m.type === 'note' && !isInt ? sm('Dispara al pasar de') + num('thr', Math.round(m.thr * 100), 5, 95, 'Umbral') + sm('%')
        : sm('de') + num('min', m.min, 0, 127, 'Mínimo') + sm('a') + num('max', m.max, 0, 127, 'Máximo'))
      + '<label class="inv"><input type="checkbox" data-f="inv" ' + (m.inv ? 'checked' : '') + '> Invertir</label></div>'
      + '<div class="l2"><select data-f="curve">' + opt([['lin', 'Curva lineal'], ['exp', 'Curva suave al inicio'], ['log', 'Curva rápida al inicio'], ['sig', 'Curva en S']], m.curve) + '</select>'
      + sm('Escalones') + num('steps', m.steps, 0, 32, '0 = continuo') + sm('Suavizar') + num('smooth', m.smooth, 0, 95, 'Suavizado en %')
      + (isInt ? '' : '<button type="button" data-a="sweep"' + (SW.row === i ? ' class="go"' : '') + '>' + (SW.row === i ? '■ Parar' : 'Solo este') + '</button>')
      + '<button type="button" data-a="del" aria-label="Quitar">✕</button></div>'
      + '<div class="meter"><i id="cmv' + i + '"></i></div>';
    r.addEventListener('input', (e) => {
      const t = e.target, f = t.dataset.f; if (!f) return;
      if (f === 'on' || f === 'inv') m[f] = t.checked;
      else if (['src', 'dest', 'type', 'curve', 'tgt'].includes(f)) m[f] = t.value;
      else if (f === 'thr') m.thr = Math.max(0.05, Math.min(0.95, Number(t.value) / 100));
      else m[f] = Number(t.value);
      CAM_RT[i] = null; save(); if (f === 'type' || f === 'dest') camUI();
    });
    r.addEventListener('click', (e) => {
      const a = e.target.dataset && e.target.dataset.a;
      if (a === 'del') { if (SW.row === i) { clearInterval(SW.t); SW.row = null; } S.cm.splice(i, 1); CAM_RT.length = 0; save(); camUI(); }
      if (a === 'sweep') camSweep(i);
    });
    box.appendChild(r);
  });
}
"""
i = s.index("function camUI() {")
j = s.index("function camPreset(kind) {")
s = s[:i] + HELPERS + s[j:]

# ---- arpegiador más dinámico
s = sub1("const AX = { screen: new Set(), mod: {},", "const AX = { screen: new Set(), mod: {}, ext: {}, evo: null,", s)
s = sub1("  return Object.assign(p, AX.mod);\n}", """  p.ratchet = S.axRatchet; p.octJump = S.axOctJump / 100; p.eucK = S.axEucK;
  const e = AX.ext, X = {}, cl = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  if (e.axRate != null) X.rate = AX_RATES[cl(Math.round(e.axRate), 0, AX_RATES.length - 1)][1];
  if (e.axPat != null) X.pat = AX_PATS[cl(Math.round(e.axPat), 0, AX_PATS.length - 1)][0];
  if (e.axOct != null) X.oct = Math.round(e.axOct);
  if (e.axGate != null) X.gate = e.axGate / 100;
  if (e.axSwing != null) X.swing = e.axSwing / 100;
  if (e.axProb != null) X.prob = e.axProb / 100;
  if (e.axTrans != null) X.trans = Math.round(e.axTrans);
  if (e.axVel != null) X.vel = e.axVel;
  if (e.axRatchet != null) X.ratchet = Math.round(e.axRatchet);
  if (e.axOctJump != null) X.octJump = e.axOctJump / 100;
  if (e.axEucK != null) X.eucK = Math.round(e.axEucK);
  return Object.assign(p, AX.mod, X);
}""", s)
s = sub1("function axRunning() {", """// ritmo euclídeo: reparte k pulsos en n pasos de forma uniforme
function euclid(k, n, rot) {
  const pat = []; let acc = 0;
  for (let i = 0; i < n; i++) { acc += k; if (acc >= n) { acc -= n; pat.push(true); } else pat.push(false); }
  return (i) => pat[(((i + rot) % n) + n) % n];
}
function axMaskOn(k, p) {
  if (S.axEuc) return euclid(Math.max(1, Math.min(S.axEucN, p.eucK || S.axEucK)), S.axEucN, S.axEucRot)(k);
  return !(S.axMask && S.axMask[k % S.axMask.length] !== 'x');
}
const EVO_LIST = ['up', 'updown', 'alberti', 'converge', 'skip', 'pairs', 'diverge', 'thumb'];
function axEvolve() {
  if (S.axEvolve === 'cycle') { const i = EVO_LIST.indexOf(AX.evo || S.axPat); AX.evo = EVO_LIST[(i + 1) % EVO_LIST.length]; }
  else { const pool = AX_PATS.map((q) => q[0]).filter((q) => q !== 'chord' && q !== 'asplayed'); AX.evo = pool[Math.floor(Math.random() * pool.length)]; }
}
function axVelPat(k) {
  switch (S.axVelPat) {
    case 'accent': return k % 4 === 0 ? 22 : -6;
    case 'ramp': return (k % 8) * 4 - 14;
    case 'wave': return Math.round(18 * Math.sin(k * 0.7));
    case 'offbeat': return k % 2 ? 18 : -10;
    default: return 0;
  }
}
function axRunning() {""", s)
NEWLOOP = r"""  while (AX.next < ahead) {
    const k = AX.k++;
    if (S.axEvolve === 'off') AX.evo = null;
    else if (k > 0 && k % Math.max(2, S.axEvolveN) === 0) axEvolve();
    const pp = AX.evo ? Object.assign({}, p, { pat: AX.evo }) : p;
    const kk = Math.floor(k / Math.max(1, S.axRep));
    const on = axMaskOn(k, pp) && Math.random() <= pp.prob;
    const ch = S.axOnMel ? S.ch : S.chArp;
    const base = AX.next + (k % 2 === 1 ? pp.swing * d * 0.66 : 0) + (S.axHuman ? (Math.random() - 0.5) * 2 * S.axHuman : 0);
    if (on) {
      const vel = pp.vel + (S.axAcc > 0 && k % S.axAcc === 0 ? S.axAccAmt : 0) + axVelPat(k) + (S.axVelH ? (Math.random() - 0.5) * 2 * S.axVelH : 0);
      const gate = Math.max(0.08, pp.gate * (1 - (S.axGateLfo / 100) * 0.5 * (1 + Math.sin(k * 0.6))));
      const R = Math.max(1, Math.round(pp.ratchet || 1));
      for (let n of axPick(ns, kk, pp.pat)) {
        if (n == null) continue;
        if (S.axOctMode === 'rand') n += 12 * Math.floor(Math.random() * pp.oct);
        if (pp.octJump > 0 && Math.random() < pp.octJump) n += Math.random() < 0.5 ? 12 : -12;
        n += pp.trans; if (S.axQuant) n = snap(n);
        n = Math.max(0, Math.min(127, n));
        for (let r = 0; r < R; r++) noteAt(ch, n, Math.max(1, Math.min(127, vel - r * 6)), Math.max(performance.now(), base + r * d / R), Math.max(20, d / R * gate));
      }
    } else if (S.axGhost > 0 && Math.random() * 100 < S.axGhost) {
      const n0 = ns[Math.floor(Math.random() * ns.length)] + pp.trans;
      noteAt(ch, Math.max(0, Math.min(127, S.axQuant ? snap(n0) : n0)), Math.max(1, Math.round(pp.vel * 0.3)), Math.max(performance.now(), base), Math.max(20, d * 0.3));
    }
    AX.next += d;
  }
"""
i = s.index("  while (AX.next < ahead) {\n    const k = AX.k++, kk = Math.floor(k / Math.max(1, S.axRep));")
tail = "    AX.next += d;\n  }\n"
j = s.index(tail, i) + len(tail)
s = s[:i] + NEWLOOP + s[j:]

# ---- interfaz del arpegiador nuevo
s = sub1('<p class="help">Escala y tono son los de la pestaña <b>Sonido</b>. Hay un arpegio por modo', """<label class="check"><input type="checkbox" id="axEuc"> Ritmo euclídeo (reparte los pulsos de forma uniforme)</label>
        <label for="axEucK">Pulsos · <span id="axEucKV"></span></label><input type="range" id="axEucK" min="1" max="16" value="5">
        <label for="axEucN">Pasos del ciclo · <span id="axEucNV"></span></label><input type="range" id="axEucN" min="2" max="16" value="8">
        <label for="axEucRot">Giro del ritmo · <span id="axEucRotV"></span></label><input type="range" id="axEucRot" min="0" max="15" value="0">
        <label for="axEvolve">Evolución del patrón</label>
        <select id="axEvolve"><option value="off">Sin evolución</option><option value="cycle">Cambia de patrón cada cierto tiempo (en orden)</option><option value="random">Cambia de patrón al azar</option></select>
        <label for="axEvolveN">Cambiar cada · <span id="axEvolveNV"></span></label><input type="range" id="axEvolveN" min="4" max="64" value="16">
        <label for="axRatchet">Ratchet (repeticiones rápidas de cada nota) · <span id="axRatchetV"></span></label><input type="range" id="axRatchet" min="1" max="4" value="1">
        <label for="axOctJump">Saltos de octava al azar · <span id="axOctJumpV"></span></label><input type="range" id="axOctJump" min="0" max="100" value="0">
        <label for="axGhost">Notas fantasma (suaves, entre medias) · <span id="axGhostV"></span></label><input type="range" id="axGhost" min="0" max="100" value="0">
        <label for="axGateLfo">Ondulación de la duración · <span id="axGateLfoV"></span></label><input type="range" id="axGateLfo" min="0" max="100" value="0">
        <label for="axVelPat">Dibujo de la fuerza</label>
        <select id="axVelPat"><option value="none">Uniforme</option><option value="accent">Acento en cada tiempo</option><option value="ramp">Rampa creciente (8 pasos)</option><option value="wave">Ondas</option><option value="offbeat">Contratiempos</option></select>
        <p class="help">Los mapeos de la pestaña <b>Efectos</b> pueden mover cualquiera de estos valores con la mano, la cámara o el móvil («a un parámetro de la app»).</p>
        <p class="help">Escala y tono son los de la pestaña <b>Sonido</b>. Hay un arpegio por modo""", s)

# ---- exportar / importar toda la configuración
s = sub1('<div class="card">\n        <h2>Cámara y reconocimiento</h2>', """<div class="card">
        <h2>Configuración</h2>
        <p class="help" style="margin-top:0">Todo es configurable. Aquí guardas o pasas toda tu configuración (ajustes, mapeos, arpegio) a otro aparato.</p>
        <div class="row"><button id="cfgExp" type="button">Exportar</button><button id="cfgImp" type="button">Importar</button><button id="cfgReset" type="button" style="flex:.7">Restablecer</button></div>
        <textarea id="cfgBox" rows="4" style="width:100%;margin-top:8px;background:rgba(0,0,0,.3);color:var(--text);border:1px solid var(--line2);border-radius:10px;padding:8px;font:12px ui-monospace,monospace" placeholder="Pulsa Exportar para ver la configuración, o pega aquí una y pulsa Importar"></textarea>
        <p class="help" id="cfgMsg"></p>
      </div>
      <div class="card">
        <h2>Cámara y reconocimiento</h2>""", s)
CFG = r"""
// ---- etiquetas de los deslizadores nuevos y exportar / importar
{
  const L = { axEucK: '', axEucN: '', axEucRot: '', axEvolveN: ' pasos', axRatchet: '×', axOctJump: '%', axGhost: '%', axGateLfo: '%' };
  const upd = () => { for (const [id, u] of Object.entries(L)) { const e = document.getElementById(id + 'V'); if (e) e.textContent = S[id] + u; } };
  document.addEventListener('input', upd); upd();
  const msg = (t) => { document.getElementById('cfgMsg').textContent = t; };
  document.getElementById('cfgExp').onclick = () => { document.getElementById('cfgBox').value = JSON.stringify(S); document.getElementById('cfgBox').select(); try { navigator.clipboard.writeText(JSON.stringify(S)); msg('Copiada al portapapeles.'); } catch (e) { msg('Selecciónala y cópiala.'); } };
  document.getElementById('cfgImp').onclick = () => {
    try { const o = JSON.parse(document.getElementById('cfgBox').value); if (!o || typeof o !== 'object') throw new Error('no es una configuración'); Object.assign(S, o); save(); msg('Importada. Recargando…'); setTimeout(() => location.reload(), 500); }
    catch (e) { msg('No se pudo importar: ' + e.message); }
  };
  document.getElementById('cfgReset').onclick = () => { if (confirm('¿Restablecer toda la configuración?')) { try { localStorage.removeItem('pm-manos'); } catch (e) { /* sin almacenamiento */ } location.reload(); } };
}
"""
s = sub1("window.__pm = {", CFG + "\nwindow.__pm = {", s)
