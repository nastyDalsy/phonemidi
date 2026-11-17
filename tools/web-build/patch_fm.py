# FM-1 keyboard mode: held notes -> hand-controlled arpeggio or 4-axis FX  (exec'd from build.py; uses s, sub1)
s = sub1("synth: 'skiff', clockOut: false, tab: 'play' };",
         "synth: 'skiff', clockOut: false, tab: 'play',\n  fmCtl: 'arp', fmCh: 'all', fmCcX: 74, fmCcY: 71, fmCcR: 91, fmCcO: 1 };", s)
s = sub1("const NUM_KEYS = ['vel',", "const NUM_KEYS = ['fmCcX', 'fmCcY', 'fmCcR', 'fmCcO', 'vel',", s)
s = sub1("const STR_KEYS = ['omniRows',", "const STR_KEYS = ['fmCtl', 'fmCh', 'omniRows',", s)
s = sub1("fill($('ccB'), ccOptions, S.ccB);", """fill($('ccB'), ccOptions, S.ccB);
fill($('fmCcX'), ccOptions, S.fmCcX); fill($('fmCcY'), ccOptions, S.fmCcY);
fill($('fmCcR'), ccOptions, S.fmCcR); fill($('fmCcO'), ccOptions, S.fmCcO);
fill($('fmCh'), [['Todos los canales', 'all'], ...Array.from({ length: 16 }, (_, i) => ['Canal ' + (i + 1), i])], S.fmCh);""", s)

s = sub1("  expr: ['Expresión',", """  fm: ['Teclado FM-1', 'Toca notas en tu FM-1 (USB-C): la mano las convierte en arpegio o en efectos. Arpegio: mano a los lados = patrón, arriba/abajo = velocidad, abrir la mano = octavas, girar la muñeca = duración. Efectos: izquierda-derecha, arriba-abajo, giro y apertura mueven cuatro controles a tu elección. La mano debe verse; sin mano no pasa nada.'],
  expr: ['Expresión',""", s)
s = sub1("expr: '🌊' };", "expr: '🌊', fm: '🎹' };", s)
s = sub1(".m-expr { background: #c0c3d6; }", ".m-expr { background: #c0c3d6; } .m-fm { background: #ff9f6b; }", s)

s = sub1('<div id="omniOpts" style="display:none">', """<div id="fmOpts" style="display:none">
          <label for="fmCtl">La mano controla…</label>
          <select id="fmCtl"><option value="arp">un arpegio de las notas que tocas</option><option value="fx">efectos en cuatro ejes</option></select>
          <div id="fmFx" style="display:none">
            <label for="fmCcX">↔ Izquierda–derecha</label><select id="fmCcX"></select>
            <label for="fmCcY">↕ Arriba–abajo</label><select id="fmCcY"></select>
            <label for="fmCcR">⟲ Giro de la muñeca</label><select id="fmCcR"></select>
            <label for="fmCcO">✋ Abrir / cerrar la mano</label><select id="fmCcO"></select>
            <p class="help">Los controles se envían por el canal de melodía (pestaña Conexión).</p>
          </div>
          <label for="fmCh">Canal del teclado FM-1 (entrada)</label><select id="fmCh"></select>
          <p class="help" id="fmStatus"></p>
          <p class="help">El arpegio suena por el canal de Arpegio y sigue el tempo de la pestaña Ritmo. Tu FM-1 sigue sonando con sus propias notas.</p>
        </div>
        <div id="omniOpts" style="display:none">""", s)
s = sub1("  $('omniOpts').style.display = S.mode === 'omni' ? '' : 'none';",
         "  $('omniOpts').style.display = S.mode === 'omni' ? '' : 'none';\n  $('fmOpts').style.display = S.mode === 'fm' ? '' : 'none';\n  $('fmFx').style.display = S.fmCtl === 'fx' ? '' : 'none';\n  fmStatus();", s)

s = sub1("const PRESETS = [", """const PRESETS = [
  ['FM-1 · Arpegio', 'tus notas → arpegio con la mano', { mode: 'fm', fmCtl: 'arp' }],
  ['FM-1 · Efectos', 'cuatro ejes con la mano', { mode: 'fm', fmCtl: 'fx' }],""", s)

s = sub1("P.voices = [[], [], []];", """P.voices = [[], [], []];
const FM = { held: new Map(), x: 0, y: 0, r: 0.5, o: 0, pat: 'up', rate: 2, oct: 1, gate: 0.6, arpNext: 0, step: 0 };
const FM_PATS = [['up', 'Arriba'], ['down', 'Abajo'], ['updown', 'Arriba y abajo'], ['random', 'Aleatorio'], ['thumb', 'Alberti']];
const FM_RATES = [[1, 'Negras'], [2, 'Corcheas'], [3, 'Tresillos'], [4, 'Semicorcheas']];
const ccName = (n) => (CC_NAMES[n] || 'CC ' + n).replace(/ \\/ .*| \\(.*/, '');
function fmIn(d) {
  const st = d[0] & 0xF0, ch = d[0] & 15;
  if (S.fmCh !== 'all' && Number(S.fmCh) !== ch) return;
  if (st === 0x90 && d[2] > 0) FM.held.set(d[1], d[2]);
  else if (st === 0x80 || (st === 0x90 && d[2] === 0)) FM.held.delete(d[1]);
  else if (st === 0xB0 && (d[1] === 123 || d[1] === 120)) FM.held.clear();
  else return;
  fmStatus();
}
window.pmMidiIn = (a, b, c) => fmIn([a, b, c]);   // para que la app nativa pueda reenviar el teclado
function fmStatus() {
  try { fmStatus2(); } catch (e) { /* aún no inicializado */ }
}
function fmStatus2() {
  const el = $('fmStatus'); if (!el) return;
  const n = midi && midi.inputs ? midi.inputs.size : 0;
  const names = [...FM.held.keys()].sort((a, b) => a - b).map(noteName).join(' ');
  el.textContent = (n ? 'Entradas: ' + [...midi.inputs.values()].map((i) => i.name).join(', ') : (window.PhoneMIDI ? 'En la app: las notas de tu FM-1 llegan por su conexión (pestaña Conexión de PhoneMIDI).' : 'Sin teclado conectado: conecta el FM-1 por USB-C.')) + (names ? ' · Notas: ' + names : '');
}
function fmNotes(oct) {
  const base = [...FM.held.keys()].sort((a, b) => a - b), out = [];
  for (let o = 0; o < oct; o++) for (const n of base) if (n + 12 * o <= 127) out.push(n + 12 * o);
  return out;
}
function fmPick(ns, k, pat) {
  const L = ns.length;
  switch (pat) {
    case 'down': return ns[L - 1 - (k % L)];
    case 'updown': { const per = Math.max(1, 2 * L - 2), j = k % per; return ns[j < L ? j : per - j]; }
    case 'random': return ns[Math.floor(Math.random() * L)];
    case 'thumb': return L < 2 ? ns[0] : (k % 2 === 0 ? ns[0] : ns[1 + (Math.floor(k / 2) % (L - 1))]);
    default: return ns[k % L];
  }
}
setInterval(() => {
  if (S.mode !== 'fm' || S.fmCtl !== 'arp') return;
  const now = performance.now();
  if (now - P.lastSeen > 300 || !FM.held.size) { FM.arpNext = now + 30; FM.step = 0; return; }
  const d = 60000 / S.bpm / FM.rate, ahead = now + 150;
  if (FM.arpNext < now - 200) FM.arpNext = now + 10;
  while (FM.arpNext < ahead) {
    const ns = fmNotes(FM.oct);
    if (ns.length) noteAt(S.chArp, fmPick(ns, FM.step++, FM.pat), S.lvArp, FM.arpNext, d * FM.gate);
    FM.arpNext += d;
  }
}, 25);""", s)

s = sub1("    case 'expr': {", """    case 'fm': {
      FM.x = x; FM.y = height; FM.r = clamp01((roll + 1) / 2); FM.o = open;
      if (S.fmCtl === 'fx') { cc(S.fmCcX, FM.x); cc(S.fmCcY, FM.y); cc(S.fmCcR, FM.r); cc(S.fmCcO, FM.o); }
      else {
        FM.pat = FM_PATS[Math.min(4, Math.floor(FM.x * 5))][0];
        FM.rate = FM_RATES[Math.min(3, Math.floor(FM.y * 4))][0];
        FM.oct = 1 + Math.min(2, Math.floor(FM.o * 3));
        FM.gate = 0.25 + 0.65 * FM.r;
      }
      break;
    }
    case 'expr': {""", s)

s = sub1("    midi.onstatechange = listOutputs;", """    const bindIn = () => { if (midi && midi.inputs) for (const i of midi.inputs.values()) i.onmidimessage = (e) => fmIn(e.data); };
    bindIn();
    midi.onstatechange = () => { bindIn(); listOutputs(); fmStatus(); };""", s)

s = sub1("  const bn = $('bignote');", """  if (S.mode === 'fm') {
    const fs = Math.max(13, W / 55), lh = Math.max(18, W / 40);
    const L = S.fmCtl === 'fx'
      ? [`↔ ${ccName(S.fmCcX)} ${Math.round(FM.x * 100)}%`, `↕ ${ccName(S.fmCcY)} ${Math.round(FM.y * 100)}%`, `⟲ ${ccName(S.fmCcR)} ${Math.round(FM.r * 100)}%`, `✋ ${ccName(S.fmCcO)} ${Math.round(FM.o * 100)}%`]
      : [`↔ Patrón: ${FM_PATS.find((p) => p[0] === FM.pat)[1]}`, `↕ Velocidad: ${FM_RATES.find((r) => r[0] === FM.rate)[1]}`, `✋ Octavas: ${FM.oct}`, `⟲ Duración: ${Math.round(FM.gate * 100)}%`];
    g.font = `600 ${fs}px system-ui`; g.textAlign = 'left'; g.fillStyle = 'rgba(255,255,255,0.9)';
    L.forEach((t, i) => g.fillText(t, 16, H - 16 - (L.length - 1 - i) * lh));
  }
  const bn = $('bignote');""", s)
s = sub1("  const on = P.sounding.length > 0 ||", "  const on = S.mode === 'fm' ? (FM.held.size > 0 && performance.now() - P.lastSeen < 300) : P.sounding.length > 0 ||", s)
s = sub1("  bn.textContent = S.mode === 'expr' ? '' :", "  bn.textContent = S.mode === 'fm' ? ([...FM.held.keys()].sort((a, b) => a - b).map(noteName).join(' ') || 'toca el FM-1') : S.mode === 'expr' ? '' :", s)
s = sub1("window.__pm = {", "$('fmCtl').addEventListener('input', () => { allOff(); showMode(); });\nwindow.__pm = {", s)
