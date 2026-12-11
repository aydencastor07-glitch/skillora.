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
