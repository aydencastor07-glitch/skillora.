// Moteur de film : plans (shots) -> état de la scène à l'instant t, + sous-titres mot par mot.
// window.FILM = { shots:[...], words:[{text,start,end}], fin } est injecté par render.js
const ease = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
const L = (a, b, t) => a + (b - a) * t;
function lerpObj(a, b, t) { const o = {}; for (const k in a) o[k] = (typeof a[k] === 'number' && typeof b[k] === 'number') ? L(a[k], b[k], t) : (t < 0.5 ? a[k] : b[k]); for (const k in b) if (!(k in o)) o[k] = b[k]; return o; }

// clignement des yeux pseudo-aléatoire
function blink(t, seed) { const p = 3.1 + seed * 0.7; const ph = (t + seed * 1.3) % p; return ph < 0.12; }

// ---------- animations des personnages ----------
const SEED = { her: 0.3, him: 1.7, other: 2.9, friend: 4.1, beau: 5.3, p0: 6.1, p1: 7.4, p2: 8.2 };
function inWord(t) { for (const w of window.FILM.words) { if (t >= w.start && t < w.end) return w; if (w.start > t) break; } return null; }
function animate(p, who, t, tl, sh) {
  const sd = SEED[who]; const n = (k) => Math.sin(t * k + sd * 3.1);
  p.tilt = (p.tilt || 0); p.nod = (p.nod || 0); p.turn = (p.turn || 0); p.y = (p.y || 0);
  p.armL = p.armL ?? 0.12; p.armR = p.armR ?? 0.12; p.armLx = p.armLx || 0; p.armRx = p.armRx || 0;
  // respiration + petits mouvements de tête permanents (jamais figé)
  p.y += 0.012 * Math.sin(t * 2.3 + sd); p.nod += 0.025 * n(1.1); p.turn += 0.035 * n(0.7); p.tilt += 0.02 * n(0.9);
  // parole : bouche qui s'ouvre sur les mots de la réplique
  const tk = sh.talk && sh.talk[0] === who && tl >= (sh.talk[1] || 0) && tl <= (sh.talk[2] ?? 1e9);
  if (tk) { const w = inWord(t); if (w) { const k = (t - w.start) / Math.max(0.08, w.end - w.start); p.face.open = 0.35 + 0.65 * Math.abs(Math.sin(k * Math.PI * Math.max(1, Math.round((w.end - w.start) / 0.16)))); p.nod += 0.05 * Math.sin(t * 9); } }
  const a = (sh[who + 'Anim'] || '').split(',');
  for (const an of a) {
    if (an === 'nod') p.nod += 0.13 * Math.sin(tl * 7);
    if (an === 'shake') p.turn += 0.28 * Math.sin(tl * 8) * Math.min(1, tl * 2);
    if (an === 'tremble') { p.x = (p.x || 0) + 0.012 * Math.sin(t * 55); p.tilt += 0.03 * Math.sin(t * 47); }
    if (an === 'angry') { p.y += 0.02 * Math.abs(Math.sin(tl * 5)); p.tilt += 0.06 * Math.sin(tl * 3.5); }
    if (an === 'gesture') { p.armR = 0.25 + 0.55 * (0.5 + 0.5 * Math.sin(tl * 5.5)); p.armRx = -0.5 - 0.3 * Math.sin(tl * 5.5 + 1); }
    if (an === 'gestureL') { p.armL = 0.25 + 0.55 * (0.5 + 0.5 * Math.sin(tl * 5)); p.armLx = -0.5 - 0.3 * Math.sin(tl * 5 + 1); }
    if (an === 'shrug') { const k = Math.sin(Math.min(1, tl / 1.0) * Math.PI); p.armL += 0.75 * k; p.armR += 0.75 * k; p.armLx -= 0.6 * k; p.armRx -= 0.6 * k; p.y += 0.04 * k; p.tilt += 0.12 * k; }
    if (an === 'hop') { const ph = tl * 7.5; p.y += 0.09 * Math.abs(Math.sin(ph)) * (tl < 1.8 ? 1 : 0); }
    if (an === 'sway') { p.tilt += 0.08 * Math.sin(tl * 3); p.y += 0.02 * Math.sin(tl * 6); }
    if (an === 'relief') { const k = Math.min(1, tl / 0.8); p.y += 0.05 * Math.sin(k * Math.PI); p.nod += 0.12 * k; }
    if (an === 'sad') { p.nod += 0.15 * Math.min(1, tl / 0.8); }
    if (an === 'snuggle') { p.tilt += 0.05 * Math.sin(tl * 1.6); }
    if (an === 'define') { const k = 0.5 - 0.5 * Math.cos(tl * Math.PI * 2 * 1.3); p.armL = 0.2 + 0.9 * k; p.armR = 0.2 + 0.9 * k; p.armLx = -1.25; p.armRx = -1.25; p.y += 0.01 * k; }
    if (an === 'look') { p.nod += 0.22; }
    if (an === 'walk') { const ph = tl * 9; p.y += 0.03 * Math.abs(Math.sin(ph)); p.armLx += 0.45 * Math.sin(ph); p.armRx -= 0.45 * Math.sin(ph); p.tilt += 0.03 * Math.sin(ph); }
    if (an === 'eat') { const k = 0.5 + 0.5 * Math.sin(tl * 4); p.armR = 0.3; p.armRx = -0.9 - 0.6 * k; p.nod += 0.06 * k; }
    if (an === 'reachL') { const k = Math.min(1, tl / 0.4); p.armLx = -1.45 * k; p.armL = 0.15; }
    if (an === 'reach') { const k = Math.min(1, tl / 0.4); p.armRx = -1.5 * k; p.armR = 0.15; }
    if (an === 'evil') { p.y += 0.008 * Math.sin(tl * 30); p.nod -= 0.08; }
  }
}

window.frameState = function (t) {
  const F = window.FILM; let i = 0;
  while (i + 1 < F.shots.length && F.shots[i + 1].t <= t) i++;
  const sh = F.shots[i]; const t0 = sh.t; const t1 = i + 1 < F.shots.length ? F.shots[i + 1].t : F.fin;
  const u = (t - t0) / Math.max(0.01, t1 - t0);
  // caméra : de cam vers cam2 (léger travelling), sinon petit zoom avant automatique
  const c1 = sh.cam, c2 = sh.cam2 || Object.assign({}, c1, { z: L(c1.z, c1.tz, 0.07), y: c1.y });
  const cam = lerpObj(c1, c2, ease(u));
  const st = { cam, dream: !!sh.dream, t, vide: sh.vide, socle: sh.socle, foule: sh.foule, v4: sh.v4, porte: sh.porte || 0, camp: sh.camp, regen: sh.regen, tenteLumiere: sh.tenteLumiere, chambre: sh.chambre, couette: sh.couette };
  st.lampe = sh.lampe ?? 0; if (sh.lampeAt) { const [s0, v0] = sh.lampeAt; if (t - t0 >= s0) st.lampe = v0; }
  // V4 : lumière du porche qui s'allume / s'éteint à un instant précis, porte qui s'ouvre, clés et bol qui se déplacent
  st.licht = sh.licht ?? 1; if (sh.lichtAt) { const [s0, v0] = sh.lichtAt; if (t - t0 >= s0) st.licht = v0; }
  if (sh.porteTo != null) { const [a, b, v] = sh.porteTo; st.porte = L(sh.porte || 0, v, ease(((t - t0) - a) / (b - a))); }
  for (const o of ['cles', 'bol', 'sac', 'ver', 'villa', 'oiseau']) { let v = sh[o]; if (v && sh[o + 'To']) { const [a, b] = sh[o + 'T'] || [sh.aT || 0, sh.bT || 1]; v = lerpObj(v, sh[o + 'To'], ease(((t - t0) - a) / (b - a))); } st[o] = v; }
  if (sh.bulles) { const [a0, a1] = sh.bulles; st.bulles = Math.max(0, Math.min(1, ((t - t0) - a0) / Math.max(0.01, a1 - a0))); }
  for (const who of ['her', 'him', 'other', 'friend', 'beau', 'p0', 'p1', 'p2']) {
    let p = sh[who]; if (!p) continue;
    // animations à l'intérieur du plan : who+'To' = état final, entre aT et bT secondes après le début du plan
    if (sh[who + 'To']) { const a = sh.aT || 0, b = sh.bT || 1; const k = ease(((t - t0) - a) / (b - a)); p = lerpObj(Object.assign({}, p, { face: null }), Object.assign({}, sh[who + 'To'], { face: null }), k); p.face = k < 0.5 ? (sh[who].face || {}) : (sh[who + 'To'].face || sh[who].face || {}); }
    // changements d'expression à des instants précis : faceAt:[[sec, face], ...]
    const fa = sh[who + 'FaceAt']; if (fa) for (const [s, f] of fa) if (t - t0 >= s) p = Object.assign({}, p, { face: f });
    p = Object.assign({}, p); p.face = Object.assign({}, p.face || {});
    animate(p, who, t, t - t0, sh);
    if (!p.face.eyes || p.face.eyes === 'open') if (blink(t, who === 'her' ? 1 : who === 'him' ? 2 : 3)) p.face.eyes = 'closed';
    st[who] = p;
  }
  if (!st.her) st.her = { show: false };
  if (!st.him) st.him = { show: false };
  let bl = sh.blanket || { show: false };
  if (sh.blanketTo) { const a = sh.aT || 0, b = sh.bT || 1; bl = lerpObj(bl, sh.blanketTo, ease(((t - t0) - a) / (b - a))); }
  st.blanket = bl;
  if (sh.screen) {
    st.screen = Object.assign({}, sh.screen, { tl: t - t0, dur: t1 - t0 });
    if (sh.screen.zoom) { const [z0, z1] = sh.screen.zoom; st.screen.z = L(z0, z1, ease(u)); }
  }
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
