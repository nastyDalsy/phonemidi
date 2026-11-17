# Arpegiador avanzado + modo "Teléfono" sin cámara + más escalas  (exec'd from build.py; uses s, sub1)
import json

PATS = [('up', 'Arriba'), ('down', 'Abajo'), ('updown', 'Arriba y abajo'), ('updown2', 'Arriba y abajo (repite extremos)'),
        ('downup', 'Abajo y arriba'), ('converge', 'Converger (de fuera adentro)'), ('diverge', 'Divergir (de dentro afuera)'),
        ('random', 'Aleatorio'), ('walk', 'Paseo aleatorio'), ('alberti', 'Alberti (grave-agudo-medio-agudo)'),
        ('thumb', 'Pedal grave'), ('pinky', 'Pedal agudo'), ('pairs', 'Parejas solapadas'), ('skip', 'Saltando'),
        ('asplayed', 'Orden en que tocas'), ('chord', 'Acorde (todas a la vez)')]
RATES = [('1/2 (blanca)', 0.5), ('1/4 (negra)', 1), ('1/8 (corchea)', 2), ('1/8 con puntillo', 4 / 3), ('1/8 tresillo', 3),
         ('1/16 (semicorchea)', 4), ('1/16 tresillo', 6), ('1/32', 8)]
MASKS = [('', 'Sin máscara (todos los pasos)'), ('x.x.', 'x . x .'), ('x..x', 'x . . x'), ('xx.x', 'x x . x'), ('x.xx', 'x . x x'),
         ('x...', 'x . . .'), ('x.x.xx.x', 'x . x . x x . x'), ('xx.xx.x.', 'x x . x x . x .'), ('x..x..x.', 'x . . x . . x .')]
FILLS = [('none', 'Solo las notas que toco'), ('power', 'Añadir quinta'), ('triad', 'Completar triada (de la escala)'),
         ('seventh', 'Completar con séptima'), ('ninth', 'Completar con novena'), ('scale', 'Escala hacia arriba desde la nota')]
TARGETS = [('none', 'Nada'), ('rate', 'Velocidad'), ('pat', 'Patrón'), ('oct', 'Octavas'), ('gate', 'Duración de nota'), ('swing', 'Swing'),
           ('prob', 'Probabilidad'), ('trans', 'Transposición'), ('vel', 'Fuerza')]
SHAKES = [('none', 'Nada'), ('nextpat', 'Cambia al siguiente patrón'), ('octcycle', 'Cambia las octavas'), ('reset', 'Reinicia el arpegio')]

def opts(items):
    return ''.join('<option value="%s">%s</option>' % (v, l) for v, l in items)

def rate_opts():
    return ''.join('<option value="%d">%s</option>' % (i, l) for i, (l, _) in enumerate(RATES))

def sel(i, label, o):
    return '<label for="%s">%s</label><select id="%s">%s</select>' % (i, label, i, o)

def rng(i, label, lo, hi, val):
    return '<label for="%s">%s · <span id="%sV"></span></label><input type="range" id="%s" min="%d" max="%d" value="%d">' % (i, label, i, i, lo, hi, val)

def chk(i, label):
    return '<label class="check"><input type="checkbox" id="%s"> %s</label>' % (i, label)

AX_CARD = ('<details class="card" id="axCard" open>\n        <summary>Arpegiador avanzado · FM-1 y Teléfono</summary>\n'
    + '<div class="row"><div>' + sel('axPat', 'Patrón', opts(PATS)) + '</div><div>' + sel('axRate', 'Velocidad', rate_opts()) + '</div></div>'
    + '<div class="row"><div>' + sel('axOct', 'Octavas', ''.join('<option value="%d">%d</option>' % (i, i) for i in range(1, 5))) + '</div><div>'
    + sel('axOctMode', 'Reparto de octavas', opts([('seq', 'En orden (suben)'), ('rand', 'Aleatorio por nota')])) + '</div></div>'
    + rng('axBpm', 'Tempo', 50, 200, 100) + rng('axGate', 'Duración de cada nota', 10, 100, 60) + rng('axSwing', 'Swing', 0, 100, 0)
    + rng('axVel', 'Fuerza', 20, 127, 100) + rng('axProb', 'Probabilidad de cada paso', 10, 100, 100)
    + '<div class="row"><div>' + sel('axAcc', 'Acento cada…', opts([('0', 'sin acento'), ('2', '2 pasos'), ('3', '3 pasos'), ('4', '4 pasos'), ('6', '6 pasos'), ('8', '8 pasos')]))
    + '</div><div>' + sel('axRep', 'Repetir cada nota', opts([('1', '1 vez'), ('2', '2 veces'), ('3', '3 veces'), ('4', '4 veces')])) + '</div></div>'
    + rng('axAccAmt', 'Fuerza del acento', 0, 60, 25) + rng('axHuman', 'Humanizar el tiempo (ms)', 0, 40, 0) + rng('axVelH', 'Humanizar la fuerza', 0, 40, 0)
    + sel('axMask', 'Máscara de ritmo', opts(MASKS)) + rng('axTrans', 'Transposición (semitonos)', -24, 24, 0)
    + sel('axFill', 'Completar acorde con la escala', opts(FILLS))
    + chk('axOnMel', 'Tocar el arpegio por el canal de melodía (el mismo que tus notas)') + chk('axLatch', 'Mantener las notas al soltar (latch)') + chk('axQuant', 'Ajustar todas las notas a la escala') + chk('axHand', 'Incluir también lo que toco con la mano')
    + '<p class="help">Escala y tono son los de la pestaña <b>Sonido</b>. Hay un arpegio por modo: en <b>Teclado FM-1</b> lo mueve la mano; en <b>Teléfono</b>, el movimiento del móvil.</p>\n      </details>\n      ')

PH_OPTS = ('<div id="phOpts" style="display:none">'
    + sel('phA', '↕ Inclinar adelante / atrás controla…', opts(TARGETS)) + sel('phB', '↔ Inclinar a los lados controla…', opts(TARGETS))
    + sel('phC', '⟲ Energía de giro / movimiento controla…', opts(TARGETS)) + sel('phShake', 'Sacudir el teléfono…', opts(SHAKES))
    + '<div class="row" style="margin-top:10px"><button type="button" id="phZero">⌖ Poner a cero</button><button type="button" id="phSens">📱 Activar sensores</button></div>'
    + '<p class="help" id="phStatus"></p></div>')

KEYS_BOX = ('<div id="axKeysBox" style="display:none"><label>Notas que se arpegian (toca para añadir o quitar)</label>'
    '<div class="pkeys" id="pkeys"></div><div class="pkeys chords" id="pchords"></div>'
    '<div class="row" style="margin-top:8px"><button type="button" id="pclear">Soltar todas</button></div>'
    '<p class="help">También cuentan las notas que toques en el FM-1 (por MIDI USB, solo en la web con Chrome).</p></div>')

START_BTN = '<button id="goNoCam" style="margin-top:12px">Empezar sin cámara (móvil = control)</button>'

# ---------- CSS
s = sub1("  .kbd-only { display: inline; }", """  .kbd-only { display: inline; }
  .pkeys { display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; margin-top: 6px; }
  .pkeys button { min-height: 44px; padding: 0; font-size: 14px; }
  .pkeys button.sel { background: rgba(255,159,107,.28); border-color: rgba(255,159,107,.8); }
  .pkeys.chords button { font-size: 13px; color: var(--muted); }
  .m-phone { background: #ff9f6b; }
  body.nocam .quick #qPlay { display: none; }""", s)

# ---------- scales (appended: saved indices stay valid)
EXTRA = [('Locria', [0, 1, 3, 5, 6, 8, 10]), ('Menor melódica', [0, 2, 3, 5, 7, 9, 11]), ('Dórica ♭2', [0, 1, 3, 5, 7, 9, 10]),
         ('Lidia aumentada', [0, 2, 4, 6, 8, 9, 11]), ('Lidia dominante', [0, 2, 4, 6, 7, 9, 10]), ('Mixolidia ♭6', [0, 2, 4, 5, 7, 8, 10]),
         ('Locria ♮2', [0, 2, 3, 5, 6, 8, 10]), ('Alterada (superlocria)', [0, 1, 3, 4, 6, 8, 10]), ('Bebop dominante', [0, 2, 4, 5, 7, 9, 10, 11]),
         ('Bebop mayor', [0, 2, 4, 5, 7, 8, 9, 11]), ('Blues mayor', [0, 2, 3, 4, 7, 9]), ('Pentatónica egipcia', [0, 2, 5, 7, 10]),
         ('In-Sen (japonesa)', [0, 1, 5, 7, 10]), ('Iwato (japonesa)', [0, 1, 5, 6, 10]), ('Kumoi (japonesa)', [0, 2, 3, 7, 9]),
         ('Yo / Slendro', [0, 2, 5, 7, 9]), ('Gitana húngara', [0, 2, 3, 6, 7, 8, 11]), ('Mayor húngara', [0, 3, 4, 6, 7, 9, 10]),
         ('Napolitana menor', [0, 1, 3, 5, 7, 8, 11]), ('Napolitana mayor', [0, 1, 3, 5, 7, 9, 11]), ('Persa', [0, 1, 4, 5, 6, 8, 11]),
         ('Flamenca (frigia dominante)', [0, 1, 4, 5, 7, 8, 10]), ('Prometeo', [0, 2, 4, 6, 9, 10]), ('Enigmática', [0, 1, 4, 6, 8, 10, 11]),
         ('Octatónica tono-semitono', [0, 2, 3, 5, 6, 8, 9, 11]), ('Octatónica semitono-tono', [0, 1, 3, 4, 6, 7, 9, 10]),
         ('Aumentada', [0, 3, 4, 7, 8, 11]), ('Ryukyu', [0, 4, 5, 7, 11]), ('Pelog (balinesa)', [0, 1, 3, 7, 8]),
         ('Menor pentatónica con blue note', [0, 3, 5, 6, 7, 10]), ('Dórica pentatónica', [0, 2, 3, 7, 9]), ('Mayor con 4ª aumentada', [0, 2, 4, 6, 7, 9, 11])]
extra_js = ', '.join("['%s', %s]" % (n, json.dumps(iv)) for n, iv in EXTRA)
s = sub1("['Árabe (doble armónica)', [0, 1, 4, 5, 7, 8, 11]]];", "['Árabe (doble armónica)', [0, 1, 4, 5, 7, 8, 11]],\n  " + extra_js + "];", s)

# ---------- settings
s = sub1("mpOn: false, mpCc: 74,", """axPat: 'up', axRate: 2, axOct: 2, axOctMode: 'seq', axGate: 60, axSwing: 0, axHuman: 0, axVelH: 0, axVel: 100, axAcc: 0, axAccAmt: 25,
  axProb: 100, axMask: '', axRep: 1, axTrans: 0, axLatch: false, axOnMel: true, axQuant: false, axFill: 'none', axHand: false,
  phA: 'rate', phB: 'pat', phC: 'gate', phShake: 'nextpat',
  mpOn: false, mpCc: 74,""", s)
s = sub1("const NUM_KEYS = ['mpCc',", "const NUM_KEYS = ['axRate', 'axOct', 'axGate', 'axSwing', 'axHuman', 'axVelH', 'axVel', 'axAcc', 'axAccAmt', 'axProb', 'axRep', 'axTrans', 'mpCc',", s)
s = sub1("const BOOL_KEYS = ['mpOn',", "const BOOL_KEYS = ['axOnMel', 'axLatch', 'axQuant', 'axHand', 'mpOn',", s)
s = sub1("const STR_KEYS = ['wsUrl',", "const STR_KEYS = ['axPat', 'axOctMode', 'axMask', 'axFill', 'phA', 'phB', 'phC', 'phShake', 'wsUrl',", s)

# ---------- HTML
s = sub1('<div class="card">\n        <h2>Arpegiador</h2>', AX_CARD + '<div class="card">\n        <h2>Arpegiador Omnichord</h2>', s)
s = sub1('<div id="fmOpts" style="display:none">', PH_OPTS + '\n        ' + KEYS_BOX + '\n        <div id="fmOpts" style="display:none">', s)
s = sub1('<button class="primary" id="go">Empezar</button>', '<button class="primary" id="go">Empezar</button><br>' + START_BTN, s)

# ---------- modes
s = sub1("  fm: ['Teclado FM-1',", """  phone: ['Teléfono · sin cámara', 'No hace falta cámara: añade notas con las teclas (o toca el FM-1) y mueve el teléfono. Inclinar adelante/atrás, a los lados y la energía de giro cambian velocidad, patrón, duración, octavas… (a tu gusto). Sacudirlo cambia de patrón. Tempo y escala en Ritmo y Sonido.'],
  fm: ['Teclado FM-1',""", s)
s = sub1("fm: '🎹' };", "fm: '🎹', phone: '📱' };", s)
s = sub1("  $('fmOpts').style.display = S.mode === 'fm' ? '' : 'none';",
         "  $('fmOpts').style.display = S.mode === 'fm' ? '' : 'none';\n  $('phOpts').style.display = S.mode === 'phone' ? '' : 'none';\n  $('axKeysBox').style.display = S.mode === 'fm' || S.mode === 'phone' ? '' : 'none';\n  try { axLabels(); axKeys(); } catch (e) { /* aún no listo */ }", s)
s = sub1("const PRESETS = [", """const PRESETS = [
  ['Teléfono · Arpegio', 'sin cámara: mueve el móvil', { mode: 'phone' }],""", s)

# ---------- remove the old simple FM arp loop, feed hand values to the new engine
i = s.index("setInterval(() => {\n  if (S.mode !== 'fm' || S.fmCtl !== 'arp') return;")
j = s.index("}, 25);", i) + len("}, 25);")
s = s[:i] + "/* arpegiador: ver motor AX al final */" + s[j:]
s = sub1("        FM.gate = 0.25 + 0.65 * FM.r;", "        FM.gate = 0.25 + 0.65 * FM.r;\n        AX.mod = { pat: FM.pat, rate: FM.rate, oct: FM.oct, gate: FM.gate };", s)

ENGINE = r"""
// ---------------------------------------------------------------- arpegiador avanzado (FM-1 con la mano, Teléfono con sensores)
const AX_PATS = __PATS__;
const AX_RATES = __RATES__;
const AX = { screen: new Set(), mod: {}, latched: [], prevHeld: 0, k: 0, next: 0, walk: 0, lastShake: 0, sm: { a: 0.5, b: 0.5, c: 0 }, last: '' };
const axInScale = (n) => scale().includes((((n - S.root) % 12) + 12) % 12);
function snap(n) { for (let d = 0; d < 12; d++) { if (axInScale(n - d)) return n - d; if (axInScale(n + d)) return n + d; } return n; }
function scaleStep(n, steps) { let m = n; const dir = steps >= 0 ? 1 : -1; for (let i = 0; i < Math.abs(steps); i++) { do { m += dir; } while (m > 0 && m < 127 && !axInScale(m)); } return m; }
function axParams() {
  const p = { pat: S.axPat, rate: AX_RATES[Math.min(AX_RATES.length - 1, S.axRate)][1], oct: S.axOct, gate: S.axGate / 100, swing: S.axSwing / 100, prob: S.axProb / 100, trans: S.axTrans, vel: S.axVel };
  return Object.assign(p, AX.mod);
}
function axSource() {
  let held = [...FM.held.keys()];
  for (const n of AX.screen) if (!held.includes(n)) held.push(n);
  if (S.axHand) for (const n of P.sounding) if (!held.includes(n)) held.push(n);
  const raw = held.length;
  if (S.axLatch) { if (raw) AX.latched = held.slice(); else held = AX.latched.slice(); }
  AX.prevHeld = raw;
  return held;
}
function axFillNotes(list) {
  const f = S.axFill; if (f === 'none') return list;
  const add = { power: [4], triad: [2, 4], seventh: [2, 4, 6], ninth: [2, 4, 6, 8], scale: [1, 2, 3, 4, 5, 6, 7] }[f] || [];
  const out = list.slice();
  for (const n0 of (f === 'scale' ? list.slice(0, 1) : list)) { const n = snap(n0); for (const st of add) { const m = scaleStep(n, st); if (m <= 127 && !out.includes(m)) out.push(m); } }
  return out;
}
function axBuild(p, src) {
  let ns = axFillNotes(src);
  if (S.axQuant) ns = ns.map(snap);
  ns = [...new Set(ns)];
  if (p.pat !== 'asplayed') ns.sort((a, b) => a - b);
  if (S.axOctMode === 'rand') return ns;
  const out = []; for (let o = 0; o < p.oct; o++) for (const n of ns) out.push(n + 12 * o);
  return out;
}
const conv = (L, j) => (j % 2 === 0 ? j / 2 : L - 1 - (j - 1) / 2);
function axPick(ns, k, pat) {
  const L = ns.length; if (!L) return [];
  switch (pat) {
    case 'down': return [ns[L - 1 - (k % L)]];
    case 'updown': { const per = Math.max(1, 2 * L - 2), j = k % per; return [ns[j < L ? j : per - j]]; }
    case 'updown2': { const per = 2 * L, j = k % per; return [ns[j < L ? j : per - 1 - j]]; }
    case 'downup': { const per = Math.max(1, 2 * L - 2), j = k % per; return [ns[L - 1 - (j < L ? j : per - j)]]; }
    case 'converge': return [ns[conv(L, k % L)]];
    case 'diverge': return [ns[conv(L, L - 1 - (k % L))]];
    case 'random': return [ns[Math.floor(Math.random() * L)]];
    case 'walk': AX.walk = Math.max(0, Math.min(L - 1, AX.walk + (Math.random() < 0.5 ? -1 : 1))); return [ns[AX.walk]];
    case 'alberti': return [[ns[0], ns[L - 1], ns[Math.floor(L / 2)], ns[L - 1]][k % 4]];
    case 'thumb': return [k % 2 === 0 ? ns[0] : ns[1 + (Math.floor(k / 2) % Math.max(1, L - 1))] || ns[0]];
    case 'pinky': return [k % 2 === 0 ? ns[L - 1] : ns[Math.floor(k / 2) % Math.max(1, L - 1)]];
    case 'pairs': return [ns[(Math.floor(k / 2) + (k % 2)) % L]];
    case 'skip': return [ns[(k * 2 + Math.floor((k * 2) / L)) % L]];
    case 'chord': return ns.slice(0, 6);
    default: return [ns[k % L]];
  }
}
function axRunning() {
  const now = performance.now();
  if (S.mode === 'fm' && S.fmCtl === 'arp') return now - P.lastSeen < 300;
  return S.mode === 'phone';
}
setInterval(() => {
  const now = performance.now();
  const src = axRunning() ? axSource() : [];
  if (!src.length) { AX.next = now + 30; AX.k = 0; AX.walk = 0; return; }
  const p = axParams(), ns = axBuild(p, src);
  if (!ns.length) return;
  const d = 60000 / S.bpm / p.rate, ahead = now + 150;
  if (AX.next < now - 200) AX.next = now + 10;
  while (AX.next < ahead) {
    const k = AX.k++, kk = Math.floor(k / Math.max(1, S.axRep));
    const skipMask = S.axMask && S.axMask[k % S.axMask.length] !== 'x', skipProb = Math.random() > p.prob;
    if (!skipMask && !skipProb) {
      let at = AX.next + (k % 2 === 1 ? p.swing * d * 0.66 : 0) + (S.axHuman ? (Math.random() - 0.5) * 2 * S.axHuman : 0);
      let vel = p.vel + (S.axAcc > 0 && k % S.axAcc === 0 ? S.axAccAmt : 0) + (S.axVelH ? (Math.random() - 0.5) * 2 * S.axVelH : 0);
      for (let n of axPick(ns, kk, p.pat)) {
        if (n == null) continue;
        if (S.axOctMode === 'rand') n += 12 * Math.floor(Math.random() * p.oct);
        n += p.trans; if (S.axQuant) n = snap(n);
        noteAt(S.axOnMel ? S.ch : S.chArp, Math.max(0, Math.min(127, n)), Math.max(1, Math.min(127, vel)), Math.max(performance.now(), at), Math.max(20, d * p.gate));
      }
    }
    AX.next += d;
  }
}, 25);
// ---- sensores -> parámetros (modo Teléfono)
function axTarget(mod, key, v) {
  const nR = AX_RATES.length, nP = AX_PATS.length;
  switch (key) {
    case 'rate': mod.rate = AX_RATES[Math.min(nR - 1, Math.floor(v * nR))][1]; break;
    case 'pat': mod.pat = AX_PATS[Math.min(nP - 1, Math.floor(v * nP))][0]; break;
    case 'oct': mod.oct = 1 + Math.min(3, Math.floor(v * 4)); break;
    case 'gate': mod.gate = 0.1 + 0.9 * v; break;
    case 'swing': mod.swing = v; break;
    case 'prob': mod.prob = 0.3 + 0.7 * v; break;
    case 'trans': mod.trans = Math.round((v - 0.5) * 24); break;
    case 'vel': mod.vel = 30 + v * 97; break;
    default: break;
  }
}
setInterval(() => {
  if (S.mode !== 'phone') { if (S.mode !== 'fm') AX.mod = {}; return; }
  const live = MO.b != null && performance.now() - MO.evT < 1500, sm = AX.sm, k = 0.3;
  const a = live ? Math.max(0, Math.min(1, 0.5 + (MO.b - MO.zeroB) / 90)) : 0.5, b = live ? Math.max(0, Math.min(1, 0.5 + (MO.g - MO.zeroG) / 90)) : 0.5;
  const c = Math.max(0, Math.min(1, Math.max(MO.spin / 300, MO.accMag / 20)));
  sm.a += (a - sm.a) * k; sm.b += (b - sm.b) * k; sm.c += (c - sm.c) * k;
  const mod = {}; axTarget(mod, S.phA, sm.a); axTarget(mod, S.phB, sm.b); axTarget(mod, S.phC, sm.c); AX.mod = mod;
  if (MO.shakeT > AX.lastShake) {
    AX.lastShake = MO.shakeT;
    if (S.phShake === 'nextpat') { const i = AX_PATS.findIndex((q) => q[0] === S.axPat); S.axPat = AX_PATS[(i + 1) % AX_PATS.length][0]; $('axPat').value = S.axPat; save(); }
    else if (S.phShake === 'octcycle') { S.axOct = (S.axOct % 4) + 1; $('axOct').value = String(S.axOct); save(); }
    else if (S.phShake === 'reset') AX.k = 0;
  }
}, 40);
// ---- etiquetas de los deslizadores
const AX_UNITS = { axBpm: ' bpm', axGate: '%', axSwing: '%', axVel: '', axProb: '%', axAccAmt: '', axHuman: ' ms', axVelH: '', axTrans: ' st' };
function axLabels() {
  $('axBpm').value = S.bpm;
  for (const [id, u] of Object.entries(AX_UNITS)) { const v = id === 'axBpm' ? S.bpm : S[id]; $(id + 'V').textContent = (id === 'axTrans' && v > 0 ? '+' : '') + v + u; }
}
$('axBpm').addEventListener('input', (e) => { S.bpm = Number(e.target.value); $('bpm').value = S.bpm; labels(); save(); });
document.addEventListener('input', () => { try { axLabels(); } catch (e) { /* ignore */ } });
// ---- teclas en pantalla
function axKeys() {
  const box = $('pkeys'); if (!box) return;
  const base = REGS[S.reg][1] + S.root;
  if (!box.children.length) for (let i = 0; i < 14; i++) { const b = document.createElement('button'); b.type = 'button'; b.dataset.i = i; box.appendChild(b); }
  [...box.children].forEach((b, i) => { const n = base + i; b.textContent = noteName(n); b.dataset.n = n; b.classList.toggle('sel', AX.screen.has(n)); });
  const ch = $('pchords');
  if (!ch.children.length) for (let i = 0; i < 7; i++) { const b = document.createElement('button'); b.type = 'button'; b.dataset.d = i; ch.appendChild(b); }
  const sc = scale();
  [...ch.children].forEach((b, i) => { b.textContent = ROMAN[i]; b.style.display = i < Math.max(5, Math.min(7, sc.length)) ? '' : 'none'; });
}
$('pkeys').addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  const n = Number(b.dataset.n); if (AX.screen.has(n)) AX.screen.delete(n); else AX.screen.add(n); axKeys();
});
$('pchords').addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  const i = Number(b.dataset.d), sc = scale(), base = REGS[S.reg][1] + S.root;
  const root = base + sc[i % sc.length] + 12 * Math.floor(i / sc.length);
  AX.screen.clear(); for (const st of [0, 2, 4]) AX.screen.add(scaleStep(root, st)); axKeys();
});
$('pclear').onclick = () => { AX.screen.clear(); axKeys(); };
document.addEventListener('input', (e) => { if (['reg', 'root', 'scale'].includes(e.target.id)) axKeys(); });
// ---- modo Teléfono: botones y arranque sin cámara
$('phZero').onclick = () => $('sensZero').click();
$('phSens').onclick = () => startSensors().then(() => { $('phStatus').textContent = $('sensStatus').textContent; });
let NOCAM = false;
const stagePhone = Phone3D($('view'));
function nocamLoop() {
  const live = MO.on && MO.b != null && performance.now() - MO.evT < 1500;
  if (live) stagePhone.draw(MO.a, MO.b, MO.g); else { idleT += 0.012; stagePhone.draw(idleT * 40, 55 + Math.sin(idleT * 1.3) * 25, Math.sin(idleT) * 30, { note: 'activa los sensores' }); }
  const src = [...FM.held.keys(), ...AX.screen];
  const p = axParams(), pn = (AX_PATS.find((q) => q[0] === p.pat) || [0, p.pat])[1], rn = (AX_RATES.find((q) => Math.abs(q[1] - p.rate) < 0.01) || ['?'])[0];
  const bn = $('bignote'); bn.textContent = [...new Set(src)].sort((a, b) => a - b).map(noteName).join(' ') || 'elige notas'; bn.classList.toggle('on', src.length > 0);
  $('hud').textContent = `${pn} · ${rn} · ${p.oct} oct · ${Math.round(p.gate * 100)}%`;
  requestAnimationFrame(nocamLoop);
}
$('goNoCam').onclick = async () => {
  $('goNoCam').disabled = true;
  try { await initMidi(); } catch (e) { /* sin MIDI */ }
  NOCAM = true; document.body.classList.add('nocam');
  $('start').style.display = 'none';
  $('chipCam').textContent = 'Cámara: no se usa'; $('chipDet').textContent = 'Detector: no se usa';
  allOff(); S.mode = 'phone'; save(); showMode(); showTab('play'); document.body.classList.add('sheet-open');
  startSensors(); nocamLoop();
};
"""
ENGINE = ENGINE.replace('__PATS__', json.dumps([list(x) for x in PATS], ensure_ascii=False)).replace('__RATES__', json.dumps([list(x) for x in RATES], ensure_ascii=False))
s = sub1("window.__pm = {", ENGINE + "\nwindow.__pm = {", s)
s = sub1("  body.nocam .quick #qPlay { display: none; }", "  body.nocam .quick #qPlay { display: none; }\n  body.nocam .hud { top: auto; bottom: 70px; left: 12px; max-width: calc(100% - 24px); }\n  body.nocam .bignote { font-size: clamp(22px, 7vw, 48px); }", s)

# estado visible del arpegio (para saber por qué no suena)
s = sub1("function axRunning() {", """function axState() {
  if (S.mode !== 'fm' && S.mode !== 'phone') return '';
  const n = new Set([...FM.held.keys(), ...AX.screen]).size;
  if (!n) return 'Arpegio: sin notas (toca el FM-1 o pulsa teclas)';
  if (S.mode === 'fm' && S.fmCtl !== 'arp') return 'Arpegio: elige “un arpegio” en La mano controla…';
  if (S.mode === 'fm' && performance.now() - P.lastSeen > 300) return 'Arpegio: ' + n + ' notas · muestra la mano a la cámara';
  const outs = outputs().length;
  return 'Arpegio sonando · ' + n + ' notas · canal ' + ((S.axOnMel ? S.ch : S.chArp) + 1) + (outs ? '' : ' · ¡sin salida MIDI!');
}
function axRunning() {""", s)
s = sub1("$('hud').textContent = `${delegate} · detección ${detMs.toFixed(1)} ms · ${fps.toFixed(0)} fps`;",
         "$('hud').textContent = `${delegate} · detección ${detMs.toFixed(1)} ms · ${fps.toFixed(0)} fps` + (axState() ? '\\n' + axState() : '');", s)
s = sub1("  $('hud').textContent = `${pn} · ${rn} · ${p.oct} oct · ${Math.round(p.gate * 100)}%`;",
         "  $('hud').textContent = `${pn} · ${rn} · ${p.oct} oct · ${Math.round(p.gate * 100)}%\\n` + axState();", s)
s = sub1("  .m-phone { background: #ff9f6b; }", "  .m-phone { background: #ff9f6b; }\n  .hud { white-space: pre-line; }", s)
