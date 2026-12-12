// Écrans de téléphone dessinés en 2D (story, réglages « masquer la story »)
// window.UI = { name, avatar, hideList:[...] } peut être injecté par render.js
function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
const PH = { x: 70, y: 90, w: 940, h: 1740, bez: 22, r: 90 };
function phoneFrame(ctx) {
  ctx.fillStyle = '#d99878'; ctx.fillRect(0, 0, 1080, 1920);           // fond = mur de la pièce
  ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.35)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 18;
  rr(ctx, PH.x, PH.y, PH.w, PH.h, PH.r); ctx.fillStyle = '#121216'; ctx.fill(); ctx.restore();
  const s = { x: PH.x + PH.bez, y: PH.y + PH.bez, w: PH.w - 2 * PH.bez, h: PH.h - 2 * PH.bez, r: PH.r - PH.bez };
  return s;
}
function avatar(ctx, x, y, r, col, letter, ring) {
  if (ring) { const g = ctx.createLinearGradient(x - r, y + r, x + r, y - r); g.addColorStop(0, '#f9ce34'); g.addColorStop(0.5, '#ee2a7b'); g.addColorStop(1, '#6228d7'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r + 7, 0, 7); ctx.fill(); ctx.fillStyle = '#000'; ctx.beginPath(); ctx.arc(x, y, r + 3, 0, 7); ctx.fill(); }
  ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
  ctx.fillStyle = '#fff'; ctx.font = `800 ${r}px system-ui, sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(letter, x, y + 2); ctx.textAlign = 'left';
}
function hand(ctx, x, y) {
  ctx.save(); ctx.fillStyle = '#f0c7ae'; ctx.strokeStyle = 'rgba(0,0,0,.12)'; ctx.lineWidth = 3;
  rr(ctx, x - 34, y - 10, 68, 260, 34); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#d8407e'; ctx.fillRect(x - 60, y + 200, 120, 400);      // manche du pull rose
  ctx.restore();
}

window.drawScreen = function (ctx, sc, photo, hp) {
  const UI = window.UI || {}; const name = UI.name || 'lena';
  const s = phoneFrame(ctx);
  ctx.save(); rr(ctx, s.x, s.y, s.w, s.h, s.r); ctx.clip();
  if (sc.type === 'story') {
    // photo (rendu 3D) en plein écran du téléphone, zoom vers sa tête
    const z = sc.z || 1; const cx = hp.x, cy = hp.y;
    const k0 = Math.max(s.w / 1080, s.h / 1920); const scx = s.x + s.w / 2, scy = s.y + s.h / 2;
    const hsx = scx + (cx - 540) * k0, hsy = scy + (cy - 960) * k0;            // tête à l'écran sans zoom
    const zm = sc.zoom ? Math.max(...sc.zoom) : 1; const f = zm > 1 ? (z - 1) / (zm - 1) : 0;
    const tx = hsx + (scx - hsx) * f, ty = hsy + (scy - 120 - hsy) * f;      // la tête glisse vers le centre en zoomant
    ctx.save();
    ctx.translate(tx, ty); ctx.scale(z, z); ctx.translate(-hsx, -hsy);
    ctx.translate(scx, scy); ctx.scale(k0, k0); ctx.translate(-540, -960);
    ctx.drawImage(photo, 0, 0);
    // sa tête (de dos) floue
    ctx.save(); ctx.beginPath(); ctx.ellipse(cx, cy, 190, 210, 0, 0, 7); ctx.clip(); ctx.filter = 'blur(22px)'; ctx.drawImage(photo, 0, 0); ctx.filter = 'none'; ctx.restore();
    ctx.restore();
    // interface de la story
    const g = ctx.createLinearGradient(0, s.y, 0, s.y + 260); g.addColorStop(0, 'rgba(0,0,0,.45)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(s.x, s.y, s.w, 260);
    for (let i = 0; i < 3; i++) { const bw = (s.w - 80) / 3 - 8, bx = s.x + 40 + i * (bw + 12); ctx.fillStyle = 'rgba(255,255,255,.4)'; rr(ctx, bx, s.y + 46, bw, 7, 3); ctx.fill(); const f = i === 0 ? Math.min(1, 0.35 + (sc.tl || 0) / 6) : 0; if (f) { ctx.fillStyle = '#fff'; rr(ctx, bx, s.y + 46, bw * f, 7, 3); ctx.fill(); } }
    avatar(ctx, s.x + 90, s.y + 120, 36, '#d8407e', name[0].toUpperCase(), false);
    ctx.fillStyle = '#fff'; ctx.font = '700 38px system-ui, sans-serif'; ctx.textBaseline = 'middle'; ctx.fillText(name, s.x + 145, s.y + 120);
    ctx.fillStyle = 'rgba(255,255,255,.75)'; ctx.font = '500 34px system-ui, sans-serif'; ctx.fillText('2 Std.', s.x + 150 + ctx.measureText(name).width + 40, s.y + 120);
    ctx.fillStyle = '#fff'; ctx.font = '700 46px system-ui, sans-serif'; ctx.fillText('···', s.x + s.w - 150, s.y + 112); ctx.fillText('✕', s.x + s.w - 75, s.y + 120);
    ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 3; rr(ctx, s.x + 40, s.y + s.h - 140, s.w - 200, 86, 43); ctx.stroke();
    ctx.fillStyle = '#fff'; ctx.font = '500 34px system-ui, sans-serif'; ctx.fillText('Nachricht senden …', s.x + 80, s.y + s.h - 97);
    ctx.font = '400 60px system-ui, sans-serif'; ctx.fillText('♡', s.x + s.w - 130, s.y + s.h - 97);
  } else if (sc.type === 'hide') {
    ctx.fillStyle = '#0f0f12'; ctx.fillRect(s.x, s.y, s.w, s.h);
    ctx.fillStyle = '#fff'; ctx.textBaseline = 'middle';
    ctx.font = '700 46px system-ui, sans-serif'; ctx.fillText('‹', s.x + 40, s.y + 110); ctx.fillText('Story-Einstellungen', s.x + 100, s.y + 110);
    ctx.font = '700 40px system-ui, sans-serif'; ctx.fillText('Story verbergen vor', s.x + 50, s.y + 230);
    ctx.fillStyle = 'rgba(255,255,255,.6)'; ctx.font = '500 30px system-ui, sans-serif'; ctx.fillText('Diese Personen sehen deine Story nicht.', s.x + 50, s.y + 285);
    const list = UI.hideList || [['Jessica', '#4cc3d9'], ['Schatz', '#2f3d63'], ['Mama', '#c2410c'], ['Sophie', '#9b5de5'], ['Max', '#2a9d8f'], ['Lara', '#e76f51'], ['Tom', '#577590'], ['Oma Gisela', '#bc6c25'], ['Nina', '#ef476f'], ['Ben', '#118ab2']];
    const step = (sc.dur || 4) * 0.8 / list.length; const n = Math.floor((sc.tl || 0) / step);
    let fy = 0, fx = 0;
    list.forEach(([nm, col], i) => {
      const y = s.y + 380 + i * 128; avatar(ctx, s.x + 95, y, 46, col, nm[0], i === 1);
      ctx.fillStyle = '#fff'; ctx.font = '600 38px system-ui, sans-serif'; ctx.fillText(nm, s.x + 170, y);
      const on = i < n || (i === n && (sc.tl % step) > step * 0.55); const bx = s.x + s.w - 95;
      ctx.lineWidth = 4; ctx.strokeStyle = on ? '#0095f6' : 'rgba(255,255,255,.5)'; ctx.fillStyle = on ? '#0095f6' : 'transparent';
      ctx.beginPath(); ctx.arc(bx, y, 26, 0, 7); on ? ctx.fill() : ctx.stroke();
      if (on) { ctx.strokeStyle = '#fff'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(bx - 12, y); ctx.lineTo(bx - 3, y + 10); ctx.lineTo(bx + 13, y - 9); ctx.stroke(); }
      if (i === Math.min(n, list.length - 1)) { fx = bx; fy = y; }
    });
    if (n >= list.length) {
      ctx.fillStyle = 'rgba(0,149,246,.95)'; rr(ctx, s.x + 50, s.y + s.h - 200, s.w - 100, 110, 30); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.font = '700 36px system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.fillText('Story vor allen verborgen ✓', s.x + s.w / 2, s.y + s.h - 145); ctx.textAlign = 'left';
    }
    ctx.restore(); hand(ctx, fx + 6, fy + 22); return;
  }
  ctx.restore();
};

// ---------- V3 : bulles « Abendessen? » au-dessus de la foule ----------
window.drawBulles = function (ctx, pts, prog, t) {
  const ordre = pts.map(p => ({ p, h: Math.sin(p.i * 12.9898) * 43758.5453 % 1 })).sort((a, b) => Math.abs(a.h) - Math.abs(b.h));
  const n = Math.round(prog * ordre.length); const vis = new Set(ordre.slice(0, n).map(o => o.p.i));
  for (const p of pts) {
    if (!vis.has(p.i)) continue;
    const fs = Math.max(13, Math.min(60, 980 / p.d)); ctx.font = `700 ${fs}px Inter, system-ui, sans-serif`;
    const txt = 'Abendessen?'; const w = ctx.measureText(txt).width + fs * 0.9, h = fs * 1.55, x = p.x - w / 2, y = p.y - h;
    ctx.fillStyle = 'rgba(255,255,255,.96)'; ctx.strokeStyle = 'rgba(0,0,0,.18)'; ctx.lineWidth = Math.max(1, fs / 18);
    rr(ctx, x, y, w, h, h * 0.35); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(p.x - fs * 0.25, y + h - 1); ctx.lineTo(p.x, y + h + fs * 0.4); ctx.lineTo(p.x + fs * 0.2, y + h - 1); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#222'; ctx.textBaseline = 'middle'; ctx.textAlign = 'center'; ctx.fillText(txt, p.x, y + h / 2 + 1); ctx.textAlign = 'left';
  }
};

// ---------- V3 : illustrations 2D (salle de sport, jacht, grand homme qui cuisine) ----------
const ILLU = {
  gym(ctx, tl) {
    const z = 1 + tl * 0.03; ctx.save(); ctx.translate(540, 960); ctx.scale(z, z); ctx.translate(-540, -960);
    ctx.fillStyle = '#d9dde3'; ctx.fillRect(0, 0, 1080, 1920); ctx.fillStyle = '#9aa1ab'; ctx.fillRect(0, 1250, 1080, 670);
    ctx.fillStyle = '#c9e2ef'; rr(ctx, 120, 260, 840, 760, 20); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.beginPath(); ctx.moveTo(220, 260); ctx.lineTo(420, 260); ctx.lineTo(220, 700); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#3d4350'; rr(ctx, 150, 1080, 780, 26, 13); ctx.fill();                       // barre
    for (const [x, r] of [[210, 150], [270, 120], [810, 120], [870, 150]]) { ctx.fillStyle = '#2b2f38'; rr(ctx, x - 26, 1093 - r, 52, r * 2, 14); ctx.fill(); }
    ctx.fillStyle = '#5b6270'; rr(ctx, 120, 1420, 840, 40, 12); ctx.fill();                          // râtelier
    for (let i = 0; i < 6; i++) { const x = 180 + i * 140; ctx.fillStyle = '#2b2f38'; ctx.beginPath(); ctx.arc(x - 34, 1400, 26, 0, 7); ctx.arc(x + 34, 1400, 26, 0, 7); ctx.fill(); ctx.fillRect(x - 34, 1394, 68, 12); }
    ctx.fillStyle = '#7a3b3b'; rr(ctx, 300, 1580, 480, 60, 18); ctx.fill(); ctx.fillStyle = '#444'; ctx.fillRect(360, 1640, 24, 140); ctx.fillRect(700, 1640, 24, 140);
    ctx.restore();
  },
  yacht(ctx, tl) {
    const g = ctx.createLinearGradient(0, 0, 0, 1100); g.addColorStop(0, '#7cc8f0'); g.addColorStop(1, '#bfe6f7'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
    ctx.fillStyle = '#fbf3c4'; ctx.beginPath(); ctx.arc(800, 330, 120, 0, 7); ctx.fill();
    ctx.fillStyle = '#2fc3c9'; ctx.fillRect(0, 1000, 1080, 500); ctx.fillStyle = '#5fd8dc'; ctx.fillRect(0, 1000, 1080, 40);
    ctx.strokeStyle = 'rgba(255,255,255,.8)'; ctx.lineWidth = 6;
    for (let i = 0; i < 9; i++) { const y = 1080 + i * 45, o = (tl * 60 + i * 97) % 1200 - 150; ctx.beginPath(); ctx.moveTo(o, y); ctx.lineTo(o + 120, y); ctx.stroke(); }
    ctx.fillStyle = '#e4c79a'; ctx.fillRect(0, 1500, 1080, 420); ctx.strokeStyle = '#c9a874'; ctx.lineWidth = 5; for (let x = 0; x < 1080; x += 120) { ctx.beginPath(); ctx.moveTo(x, 1500); ctx.lineTo(x - 140, 1920); ctx.stroke(); }
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 1180, 1080, 22); ctx.fillRect(0, 1330, 1080, 18); for (let x = 30; x < 1080; x += 150) ctx.fillRect(x, 1180, 20, 330);
    const bx = 330 + Math.sin(tl * 2) * 6; ctx.lineWidth = 46; ctx.strokeStyle = '#f26b2c'; ctx.beginPath(); ctx.arc(bx, 1300, 95, 0, 7); ctx.stroke();
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 46; for (const a of [0.2, 1.77, 3.34, 4.91]) { ctx.beginPath(); ctx.arc(bx, 1300, 95, a, a + 0.42); ctx.stroke(); }
  },
  cook(ctx, tl) {
    ctx.fillStyle = '#4a2a17'; ctx.fillRect(0, 0, 1080, 1920);
    const g = ctx.createRadialGradient(560, 900, 40, 560, 900, 520); g.addColorStop(0, '#f08a24'); g.addColorStop(1, 'rgba(240,138,36,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(560, 900, 520, 0, 7); ctx.fill();
    ctx.fillStyle = '#1d120b';                                                                         // silhouette
    ctx.beginPath(); ctx.arc(470, 610, 95, 0, 7); ctx.fill(); rr(ctx, 330, 700, 290, 760, 80); ctx.fill(); rr(ctx, 560, 820, 300, 70, 35); ctx.fill();
    ctx.fillStyle = '#ffffff'; rr(ctx, 400, 470, 140, 70, 10); ctx.fill(); for (const [x, y, r] of [[420, 450, 55], [475, 425, 62], [525, 450, 55]]) { ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); }
    ctx.fillStyle = '#222'; ctx.beginPath(); ctx.ellipse(880, 860, 120, 40, 0, 0, 7); ctx.fill(); ctx.fillRect(820, 845, 60, 18);
    const saut = Math.abs(Math.sin(tl * 4)) * 60; ctx.fillStyle = '#f7d24a'; for (const [x, y] of [[840, 790], [890, 770], [930, 800], [870, 810]]) { ctx.beginPath(); ctx.arc(x, y - saut, 22, 0, 7); ctx.fill(); }
    ctx.strokeStyle = 'rgba(255,255,255,.35)'; ctx.lineWidth = 6; for (let i = 0; i < 3; i++) { ctx.beginPath(); const x = 840 + i * 40; ctx.moveTo(x, 720); ctx.bezierCurveTo(x - 20, 670 - tl * 10 % 30, x + 20, 640, x, 590); ctx.stroke(); }
    ctx.fillStyle = '#2a1a10'; ctx.fillRect(250, 1460, 700, 460); ctx.fillStyle = '#3a2416'; ctx.fillRect(250, 1460, 700, 30);
  },
};
const _drawScreen = window.drawScreen;
window.drawScreen = function (ctx, sc, photo, hp) { if (ILLU[sc.type]) return ILLU[sc.type](ctx, sc.tl || 0); return _drawScreen(ctx, sc, photo, hp); };
