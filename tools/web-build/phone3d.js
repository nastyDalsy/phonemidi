// Teléfono 3D en canvas 2D (sin librerías). Orientación W3C: R = Rz(alpha)·Rx(beta)·Ry(gamma)
// Mundo: x este, y norte, z arriba. Dispositivo: x derecha, y arriba, z sale de la pantalla.
function Phone3D(canvas) {
  const g = canvas.getContext('2d');
  const HALF = [0.28, 0.56, 0.045];
  const D2R = Math.PI / 180, E = 28 * D2R, cE = Math.cos(E), sE = Math.sin(E);
  const faces = [];
  for (let a = 0; a < 3; a++) for (const s of [1, -1]) {
    const b = (a + 1) % 3, c = (a + 2) % 3, quad = [];
    for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      const p = [0, 0, 0]; p[a] = s * HALF[a]; p[b] = u * HALF[b]; p[c] = v * HALF[c]; quad.push(p);
    }
    const n = [0, 0, 0]; n[a] = s;
    faces.push({ n, quad, kind: a === 2 ? (s > 0 ? 'screen' : 'back') : 'side' });
  }
  function matrix(al, be, ga) {
    const a = al * D2R, b = be * D2R, c = ga * D2R;
    const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cc = Math.cos(c), sc = Math.sin(c);
    return [
      [ca * cc - sa * sb * sc, -sa * cb, ca * sc + sa * sb * cc],
      [sa * cc + ca * sb * sc, ca * cb, sa * sc - ca * sb * cc],
      [-cb * sc, sb, cb * cc]];
  }
  const mul = (R, v) => [R[0][0] * v[0] + R[0][1] * v[1] + R[0][2] * v[2], R[1][0] * v[0] + R[1][1] * v[1] + R[1][2] * v[2], R[2][0] * v[0] + R[2][1] * v[1] + R[2][2] * v[2]];
  let W = 0, H = 0, S = 1, dpr = 1;
  function fit() {
    dpr = window.devicePixelRatio || 1;
    const r = canvas.getBoundingClientRect();
    const w = Math.max(100, Math.round(r.width * dpr)), h = Math.max(80, Math.round(r.height * dpr));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    W = canvas.width; H = canvas.height; S = Math.min(W, H) * 0.34;
  }
  // mundo -> pantalla (ortográfica con un poco de perspectiva)
  function proj(p) {
    const x = p[0], y = p[1], z = p[2];
    const sy = z * cE + y * sE, d = y * cE - z * sE, f = 1 / (1 + 0.14 * d);
    return [W / 2 + x * S * f, H * 0.52 - sy * S * f, d];
  }
  function draw(al, be, ga, opts) {
    fit();
    g.clearRect(0, 0, W, H);
    const R = matrix(al, be, ga), cam = [0, -cE, sE];
    // suelo: anillo + norte
    g.lineWidth = Math.max(1, dpr); g.strokeStyle = 'rgba(255,255,255,.10)'; g.beginPath();
    for (let i = 0; i <= 48; i++) { const t = i / 48 * Math.PI * 2, q = proj([Math.cos(t) * 1.05, Math.sin(t) * 1.05, -0.85]); i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); }
    g.stroke();
    const nq = proj([0, 1.2, -0.85]); g.fillStyle = 'rgba(255,255,255,.35)'; g.font = `${12 * dpr}px system-ui`; g.textAlign = 'center'; g.fillText('N', nq[0], nq[1]);
    // caras visibles ordenadas por profundidad
    const vis = [];
    for (const f of faces) {
      const nw = mul(R, f.n);
      const dot = nw[0] * cam[0] + nw[1] * cam[1] + nw[2] * cam[2];
      if (dot <= 0) continue;
      const pts = f.quad.map((p) => proj(mul(R, p)));
      vis.push({ f, pts, dot, depth: pts.reduce((s, p) => s + p[2], 0) / 4 });
    }
    vis.sort((a, b) => b.depth - a.depth);
    for (const { f, pts, dot } of vis) {
      g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath();
      const l = 0.35 + 0.65 * dot;
      g.fillStyle = f.kind === 'screen' ? `rgba(124,224,176,${0.16 + 0.30 * l})` : f.kind === 'back' ? `rgba(120,124,150,${0.35 + 0.3 * l})` : `rgba(90,95,120,${0.5 + 0.3 * l})`;
      g.fill(); g.lineWidth = 2 * dpr; g.strokeStyle = f.kind === 'screen' ? 'rgba(124,224,176,.95)' : 'rgba(255,255,255,.55)'; g.stroke();
      if (f.kind === 'back') { // lente de la cámara
        const c = proj(mul(R, [-0.15, 0.45, -HALF[2]])); g.fillStyle = '#0b0c12'; g.beginPath(); g.arc(c[0], c[1], 7 * dpr, 0, 7); g.fill(); g.strokeStyle = '#ffb020'; g.stroke();
      }
      if (f.kind === 'screen') { // muesca de la cámara frontal (arriba)
        const c = proj(mul(R, [0, 0.5, HALF[2]])); g.fillStyle = '#0b0c12'; g.beginPath(); g.arc(c[0], c[1], 4 * dpr, 0, 7); g.fill();
      }
    }
    // ejes del dispositivo
    const o = mul(R, [0, 0, 0]);
    for (const [v, col, name] of [[[0.9, 0, 0], '#ff6b6b', 'x'], [[0, 1.0, 0], '#7ce0b0', 'y'], [[0, 0, 0.8], '#6cc6ff', 'z']]) {
      const a = proj(o), b = proj(mul(R, v));
      g.strokeStyle = col; g.lineWidth = 2 * dpr; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke();
      g.fillStyle = col; g.font = `${12 * dpr}px system-ui`; g.fillText(name, b[0] + 8 * dpr, b[1] - 4 * dpr);
    }
    if (opts && opts.note) { g.fillStyle = 'rgba(255,255,255,.55)'; g.font = `${13 * dpr}px system-ui`; g.textAlign = 'center'; g.fillText(opts.note, W / 2, H - 12 * dpr); }
  }
  return { draw };
}
