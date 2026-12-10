// Moteur de film : plans (shots) -> état de la scène à l'instant t, + sous-titres mot par mot.
// window.FILM = { shots:[...], words:[{text,start,end}], fin } est injecté par render.js
const ease = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
const L = (a, b, t) => a + (b - a) * t;
function lerpObj(a, b, t) { const o = {}; for (const k in a) o[k] = (typeof a[k] === 'number' && typeof b[k] === 'number') ? L(a[k], b[k], t) : (t < 0.5 ? a[k] : b[k]); for (const k in b) if (!(k in o)) o[k] = b[k]; return o; }

// clignement des yeux pseudo-aléatoire
function blink(t, seed) { const p = 3.1 + seed * 0.7; const ph = (t + seed * 1.3) % p; return ph < 0.12; }

window.frameState = function (t) {
  const F = window.FILM; let i = 0;
  while (i + 1 < F.shots.length && F.shots[i + 1].t <= t) i++;
  const sh = F.shots[i]; const t0 = sh.t; const t1 = i + 1 < F.shots.length ? F.shots[i + 1].t : F.fin;
  const u = (t - t0) / Math.max(0.01, t1 - t0);
  // caméra : de cam vers cam2 (léger travelling), sinon petit zoom avant automatique
  const c1 = sh.cam, c2 = sh.cam2 || Object.assign({}, c1, { z: L(c1.z, c1.tz, 0.07), y: c1.y });
  const cam = lerpObj(c1, c2, ease(u));
  const st = { cam, dream: !!sh.dream };
  for (const who of ['her', 'him', 'other']) {
    let p = sh[who]; if (!p) continue;
    // animations à l'intérieur du plan : who+'To' = état final, entre aT et bT secondes après le début du plan
    if (sh[who + 'To']) { const a = sh.aT || 0, b = sh.bT || 1; const k = ease(((t - t0) - a) / (b - a)); p = lerpObj(Object.assign({}, p, { face: null }), Object.assign({}, sh[who + 'To'], { face: null }), k); p.face = k < 0.5 ? (sh[who].face || {}) : (sh[who + 'To'].face || sh[who].face || {}); }
    // changements d'expression à des instants précis : faceAt:[[sec, face], ...]
    const fa = sh[who + 'FaceAt']; if (fa) for (const [s, f] of fa) if (t - t0 >= s) p = Object.assign({}, p, { face: f });
    p = Object.assign({}, p); p.face = Object.assign({}, p.face || {});
    if (!p.face.eyes || p.face.eyes === 'open') if (blink(t, who === 'her' ? 1 : who === 'him' ? 2 : 3)) p.face.eyes = 'closed';
    st[who] = p;
  }
  if (!st.her) st.her = { show: false };
  if (!st.him) st.him = { show: false };
  let bl = sh.blanket || { show: false };
  if (sh.blanketTo) { const a = sh.aT || 0, b = sh.bT || 1; bl = lerpObj(bl, sh.blanketTo, ease(((t - t0) - a) / (b - a))); }
  st.blanket = bl;
  return st;
};

// ---------- sous-titres (comme la référence : MAJUSCULES blanches, contour noir, mot en cours en jaune) ----------
const groups = [];
(function () {
  const F = window.FILM; let cur = [];
  for (const w of F.words) {
    cur.push(w);
    const end = /[.!?]["“”»]?$/.test(w.text);
    if (end || cur.length === 3 || cur.map(x => x.text).join(' ').length > 16) { groups.push(cur); cur = []; }
  }
  if (cur.length) groups.push(cur);
})();
const clean = s => s.replace(/[„“”"«»]/g, '').replace(/[.,!?:;]+$/g, '').toUpperCase();
window.drawSubs = function (ctx, t) {
  let g = null;
  for (let k = 0; k < groups.length; k++) {
    const a = groups[k][0].start, b = k + 1 < groups.length ? groups[k + 1][0].start : window.FILM.fin;
    if (t >= a - 0.05 && t < b) { g = groups[k]; break; }
  }
  if (!g) return;
  const fs = 76; ctx.font = `900 ${fs}px SubFont`; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const parts = g.map(w => clean(w.text)); const sp = ctx.measureText(' ').width;
  const widths = parts.map(p => ctx.measureText(p).width);
  let total = widths.reduce((a, b) => a + b, 0) + sp * (parts.length - 1);
  let scale = Math.min(1, 940 / total);
  ctx.save(); ctx.translate(540, 1920 * 0.69); ctx.scale(scale, scale);
  let x = -total / 2;
  g.forEach((w, k) => {
    const on = t >= w.start - 0.03 && (k + 1 < g.length ? t < g[k + 1].start : true);
    ctx.lineWidth = 14; ctx.strokeStyle = '#111'; ctx.strokeText(parts[k], x, 0);
    ctx.fillStyle = on ? '#f7c625' : '#ffffff'; ctx.fillText(parts[k], x, 0);
    x += widths[k] + sp;
  });
  ctx.restore();
};
