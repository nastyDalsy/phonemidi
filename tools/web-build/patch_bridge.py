# Puente MIDI móvil -> PC (para sintetizadores BLE que solo aceptan un aparato)
s = sub1('<div class="row" style="margin-top:10px"><button id="wsBtn" class="go">🔗 Conectar</button></div>',
         '<label class="check"><input type="checkbox" id="wsMidi"> Enviar también el MIDI al PC (puente hacia el sintetizador BLE/USB del PC)</label>\n        <div class="row" style="margin-top:10px"><button id="wsBtn" class="go">🔗 Conectar</button></div>', s)
s = sub1("mpOn: false, mpCc: 74,", "wsMidi: true, mpOn: false, mpCc: 74,", s)
s = sub1("const BOOL_KEYS = ['axOnMel',", "const BOOL_KEYS = ['wsMidi', 'axOnMel',", s)
s = sub1("wsSet('Conectado. Enviando datos al PC.');", "wsSet('Conectado. Enviando datos al PC.'); if (S.wsMidi) bridgeOn();", s)
s = sub1("ws.onclose = () => { ws = null;", "ws.onclose = () => { ws = null; bridgeOff();", s)
s = sub1("  ws.onerror = () => {", """  ws.onmessage = (e) => { let m; try { m = JSON.parse(e.data); } catch (x) { return; } if (m.k === 'midiin' && Array.isArray(m.d)) fmIn(m.d); };
  ws.onerror = () => {""", s)
s = sub1("  if (ws) { ws.close(); ws = null;", "  if (ws) { bridgeOff(); ws.close(); ws = null;", s)
BR = r"""
// ---- puente MIDI: la salida "PC" manda por el WebSocket; el PC la reenvía al sintetizador (BLE/USB) y devuelve el teclado
const BRIDGE = { out: null };
function bridgeOn() {
  if (BRIDGE.out) return;
  BRIDGE.out = { id: 'pc:bridge', name: 'PC (puente → BLE/USB)',
    send(d, at) { if (!ws || ws.readyState !== 1) return; ws.send(JSON.stringify({ k: 'midi', d: Array.from(d), dt: at ? Math.max(0, Math.round(at - performance.now())) : 0 })); } };
  BRIDGE_LIST.push(BRIDGE.out); S.out = 'pc:bridge'; save(); listOutputs();
}
function bridgeOff() {
  if (!BRIDGE.out) return;
  BRIDGE_LIST = BRIDGE_LIST.filter((o) => o !== BRIDGE.out); BRIDGE.out = null;
  if (S.out === 'pc:bridge') S.out = 'all';
  listOutputs();
}
$('wsMidi').addEventListener('input', () => { if (ws && ws.readyState === 1) { if (S.wsMidi) bridgeOn(); else bridgeOff(); } });
"""
s = sub1("window.__pm = {", BR + "\nwindow.__pm = {", s)
s = sub1("window.__pm = {", "{ const qt = params.get('tab'); if (qt && document.querySelector('[data-tab=\"' + qt + '\"]')) { showTab(qt); document.body.classList.add('sheet-open'); } }\nwindow.__pm = {", s)
# ?link=1 (QR del PC): conecta solo con el relay de donde se abrió la página
s = sub1("window.__pm = {", "if (params.get('link') && location.protocol.startsWith('http')) setTimeout(() => { if (!ws) $('wsBtn').click(); }, 700);\nwindow.__pm = {", s)
