import re, sys, io
src = open('manos_base.html', encoding='utf-8').read()
css = open('new.css', encoding='utf-8').read()

def sub1(old, new, s, count=1):
    assert old in s, 'missing: ' + old[:60]
    return s.replace(old, new, count)

# 1. CSS
s = re.sub(r'<style>.*?</style>', lambda m: '<style>\n' + css + '</style>', src, count=1, flags=re.S)

# 2. head
s = sub1('<meta name="theme-color" content="#0b0c12">', '<meta name="theme-color" content="#0b0c12">\n<meta name="color-scheme" content="dark">', s)

# 3. header: status chips with clearer labels
s = sub1('<span class="chip" id="chipCam">Cámara</span>', '<span class="chip" id="chipCam" role="status">Cámara: sin iniciar</span>', s)
s = sub1('<span class="chip" id="chipDet">Detector</span>', '<span class="chip" id="chipDet" role="status">Detector: sin iniciar</span>', s)
s = sub1('<span class="chip" id="chipMidi">MIDI</span>', '<span class="chip" id="chipMidi" role="status">MIDI: sin iniciar</span>', s)

# 4. stage: alert + quick buttons (before #start so the start screen covers them)
s = sub1('<div class="start" id="start">',
 '''<button class="alert" id="alert" type="button" aria-live="polite"><span id="alertTxt"></span><span class="go-link" id="alertGo">Arreglar ›</span></button>
      <div class="quick" id="quick">
        <button type="button" id="qPlay" aria-label="Empezar o parar el ritmo">▶ Ritmo</button>
        <button type="button" id="qPanic" aria-label="Pánico: apagar todas las notas">⏹ Pánico</button>
      </div>
      <div class="start" id="start">''', s)

# 5. start copy: short, steps
s = re.sub(r'<h2>Toca con las manos frente a la cámara</h2>\s*<p>.*?</p>',
 '''<h2>Toca con las manos frente a la cámara</h2>
          <ul class="steps"><li><b>1</b>Cámara</li><li><b>2</b>MIDI</li><li><b>3</b>¡A tocar!</li></ul>
          <p>Apoya el móvil de frente, con buena luz y las manos a 40–80 cm. Conecta tu sintetizador por USB-C y abre esta página en Chrome o Edge.</p>''', s, count=1, flags=re.S)
s = sub1('<button class="primary" id="go">Empezar</button>', '<button class="primary" id="go">Empezar</button>', s)
s = sub1('<p id="startErr" style="color:var(--bad)"></p>', '<p id="startErr" style="color:var(--bad);margin-bottom:0" role="alert"></p>', s)

# 6. modeHelp moves into the Modo card
s = sub1('    <p class="hint" id="modeHelp"></p>\n', '', s)
s = sub1('<div class="tiles" id="modes"></div>', '<div class="tiles" id="modes"></div>\n        <p class="modehelp" id="modeHelp"></p>', s)

# 7. tabs: icon above label, clearer names
s = re.sub(r'<div class="tabs" id="tabs">.*?</div>', '''<div class="tabs" id="tabs" role="tablist">
      <button data-tab="play" class="sel" role="tab"><i>🎹</i><span>Tocar</span></button>
      <button data-tab="rhythm" role="tab"><i>🥁</i><span>Ritmo</span></button>
      <button data-tab="sound" role="tab"><i>🎚</i><span>Sonido</span></button>
      <button data-tab="midi" role="tab"><i>🔌</i><span>Conexión</span></button>
    </div>''', s, count=1, flags=re.S)
s = sub1("rt.innerHTML = '🥁 Ritmo' + (S.mode === 'omni' ? '<span class=\"badge\"></span>' : '');",
         "rt.innerHTML = '<i>🥁</i><span>Ritmo</span>' + (S.mode === 'omni' ? '<span class=\"badge\"></span>' : '');", s)

# 8. keyboard hints only where a keyboard exists
s = sub1('<p class="help">Espacio = empezar / parar.</p>', '<p class="help kbd-only">Espacio = empezar / parar.</p>', s)
s = sub1("$('modeHelp').textContent = MODES[S.mode][1];",
         "$('modeHelp').textContent = COARSE ? MODES[S.mode][1].replace(/\\s*Espacio = empezar\\/parar\\./, '') : MODES[S.mode][1];", s)
s = sub1("const $ = (id) => document.getElementById(id);",
         "const $ = (id) => document.getElementById(id);\nconst COARSE = matchMedia('(pointer: coarse)').matches;", s)

# 9. advanced cards -> collapsible
def to_details(title, s):
    pat = '<div class="card">\n        <h2>%s</h2>' % title
    assert pat in s, title
    i = s.index(pat)
    # find the matching closing of this card: next "\n      </div>\n" after i
    j = s.index('\n      </div>', i)
    block = s[i:j + len('\n      </div>')]
    nb = block.replace(pat, '<details class="card adv">\n        <summary>%s</summary>' % title, 1)
    nb = nb[:-len('</div>')] + '</details>'
    return s[:i] + nb + s[j + len('\n      </div>'):]
s = to_details('Canales por parte', s)
s = to_details('Ableton / DAW', s)

# 10. tip + footer unchanged; add UI glue before closing module script
glue = r'''
// ---------------------------------------------------------------- UI glue (rediseño)
// Botones rápidos sobre la cámara: reflejan y disparan los controles reales.
{
  const qPlay = $('qPlay'), qPanic = $('qPanic'), play = $('play');
  const syncPlay = () => { qPlay.textContent = play.textContent; qPlay.classList.toggle('on', play.classList.contains('on')); };
  new MutationObserver(syncPlay).observe(play, { childList: true, characterData: true, subtree: true, attributes: true });
  syncPlay();
  qPlay.onclick = () => play.click();
  qPanic.onclick = () => $('panic').click();

  // Alerta de estado visible sobre la cámara (antes: solo chips pequeños en la cabecera).
  const alertEl = $('alert'), alertTxt = $('alertTxt'), alertGo = $('alertGo');
  const chips = [['chipMidi', 'midi', 'Conectar'], ['chipDet', 'play', ''], ['chipCam', 'play', '']];
  let started = false;
  const refreshAlert = () => {
    if (!started) { alertEl.classList.remove('show'); return; }
    for (const [id, tab, cta] of chips) {
      const c = $(id);
      if (c.classList.contains('bad')) {
        alertTxt.textContent = c.textContent;
        alertGo.textContent = cta ? cta + ' ›' : '';
        alertEl.dataset.tab = tab; alertEl.classList.add('show'); return;
      }
    }
    alertEl.classList.remove('show');
  };
  alertEl.onclick = () => { if (alertEl.dataset.tab) { showTab(alertEl.dataset.tab); document.querySelector('aside').scrollIntoView({ block: 'start' }); } };
  for (const [id] of chips) new MutationObserver(refreshAlert).observe($(id), { attributes: true, childList: true, characterData: true, subtree: true });
  const st = $('start');
  new MutationObserver(() => { started = st.style.display === 'none'; document.body.classList.toggle('started', started); refreshAlert(); }).observe(st, { attributes: true, attributeFilter: ['style'] });
}

// Hoja inferior (móvil): cerrada por defecto para ver la cámara entera; tocar una pestaña la abre, tocar la activa la cierra.
{
  const tabs = $('tabs'), body = document.body;
  tabs.addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    const wasSel = b.classList.contains('sel');
    body.classList.toggle('sheet-open', !(wasSel && body.classList.contains('sheet-open')));
  }, true);
  $('stage').addEventListener('pointerdown', () => body.classList.remove('sheet-open'));
  $('alert').addEventListener('click', () => body.classList.add('sheet-open'));
}
'''
s = sub1("window.__pm = {", glue + "window.__pm = {", s)

# 11. app copy
s = sub1("document.querySelector('#start p').textContent = 'Conecta el FM-1 (o Ableton por Bluetooth) en la pantalla principal de PhoneMIDI. Apoya el teléfono frente a ti y usa buena luz.';",
         "document.querySelector('#start p').textContent = 'Conecta el FM-1 (o Ableton por Bluetooth) en la pantalla principal de PhoneMIDI. Apoya el teléfono frente a ti, con buena luz y las manos a 40–80 cm.';", s)


# ---- 12. pro mode: the orange pinch point picks the note (not the palm centre)
s = sub1("const x = zoneX(F.x.f(pm.x, t));",
 "const pinchX = (mx(h[4]) + mx(h[8])) / 2;\n  const x = zoneX(F.x.f(S.mode === 'pro' ? pinchX : pm.x, t));", s)

# ---- 13. Bluetooth (ya incluido en la base): leer lo que toca el teclado + salida virtual del puente
s = sub1("function allOutputs() {\n  const list = midi ? [...midi.outputs.values()] : [];\n  if (BLE.ch) list.push(bleOut);\n  return list;",
 """var BRIDGE_LIST = [];
function parseBleIn(b) {
  let i = 1, status = 0;
  while (i < b.length) {
    if (b[i] & 0x80) i++;
    if (i >= b.length) break;
    if (b[i] & 0x80) status = b[i++];
    if (!status) { i++; continue; }
    const n = (status & 0xF0) === 0xC0 || (status & 0xF0) === 0xD0 ? 1 : 2, d = [status];
    for (let k = 0; k < n && i < b.length && !(b[i] & 0x80); k++) d.push(b[i++]);
    if (d.length === n + 1) fmIn(d);
  }
}
function allOutputs() {
  const list = midi ? [...midi.outputs.values()] : [];
  if (BLE.ch) list.push(bleOut);
  list.push(...BRIDGE_LIST);
  return list;""", s)
s = sub1("  try { await ch.startNotifications(); } catch (e) { /* some synths need it, others refuse */ }",
 "  try { await ch.startNotifications(); ch.addEventListener('characteristicvaluechanged', (e) => parseBleIn(new Uint8Array(e.target.value.buffer))); } catch (e) { /* some synths need it, others refuse */ }", s)

exec(open('patch_fm.py',encoding='utf-8').read())
exec(open('patch_motion.py',encoding='utf-8').read())
exec(open('patch_arp.py',encoding='utf-8').read())
exec(open('patch_bridge.py',encoding='utf-8').read())
exec(open('patch_pcphone.py',encoding='utf-8').read())
exec(open('patch_cam.py',encoding='utf-8').read())
exec(open('patch_perf.py',encoding='utf-8').read())
exec(open('patch_hands.py',encoding='utf-8').read())
exec(open('patch_phys.py',encoding='utf-8').read())
exec(open('patch_ewi.py',encoding='utf-8').read())
open('../../web/manos.html', 'w', encoding='utf-8').write(s)
print('ok', len(s))
