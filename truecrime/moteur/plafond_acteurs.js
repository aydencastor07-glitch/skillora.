// Histozy v10 (Le plafond) : la mère du héros (agente d'entretien de l'école, rousse, tunique bleue à liseré blanc) et la journaliste (blonde, manteau rouge).
import * as THREE from 'three';
import { RealHuman, V, fbm, changer, garder, parPartie, lum, mix, ss, estPeau, accrocher } from './moody_acteurs.js';
import { garderPos, centre } from './boone_acteurs.js';
import { cilsVrais, suivre } from './vie.js';
import { toile, maille } from './moody_decor.js';
import { teteTiree, visageJeune, attaches, cilsSourcils, lireTex, Perso } from './spray_acteurs.js';
import { lisser, peau } from './peau.js';
const M = n => './jeu2/models/' + n + '.glb', cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const habit = (c, haut, bas, tee) => { changer(c, 'body', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), ep = 0.88 + 0.24 * fbm(u * 260, v * 260), n = 0.92 + 0.16 * fbm(u * 24, v * 24); if (estPeau(r, g, b) && l > 110) return [Math.min(255, r * 1.02), g * 0.985, b * 0.965]; const k = (0.58 + l / 250) * n * ep; if (!(v > 0.45 || a < 0.17)) return bas.map(x => x * k); return (tee && a < 0.17 && v > 0.52 ? tee : haut).map(x => x * k); }); parPartie(c, 'body', m => { m.metalness = 0; m.roughness = 1; }); };
async function femme(H, S, src, force, opt) {
  const P = opt.pantalon, [c, o] = await Promise.all([RealHuman.create(M(P ? 'g_Female_Adult_08' : 'g_Female_Adult_02'), { heightM: H, seed: S }), teteTiree(src, H, S, force)]), { t, e } = o; garder(c, 'opacity', () => false);
  if (P) { const ec = centre(c); changer(c, 'body', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), n = (0.86 + 0.28 * fbm(u * 200, v * 200)) * Math.min(1.25, 0.60 + l / 260); if (v > 0.47 && v < 0.735 && a > 0.165) { if (a > 0.455) return; return opt.haut.map(x => x * n); } if (a < 0.165 && v > 0.2) { const bord = a < 0.006 || (v > 0.208 && v < 0.222); return (bord ? [236, 240, 242] : opt.haut).map(x => x * n); } if (b > r) return opt.bas.map(x => x * (0.5 + l / 130)); },
      (g, S) => { g.save(); g.translate(S * 0.455, S * 0.47); g.scale(0.62, 0.62); g.scale(1, -1); g.fillStyle = '#f4f7f8'; g.fillRect(-S * 0.040, -S * 0.016, S * 0.080, S * 0.032); g.fillStyle = '#1d4e8c'; g.font = '900 34px Titre'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('CLEANING', 0, -9); g.font = '900 24px Titre'; g.fillText('SCHOOL SERVICES', 0, 18, S * 0.074); g.restore(); });
    parPartie(c, 'body', m => { m.roughness = 0.9; m.metalness = 0; }); garderPos(c, 'head', p => p.y < ec.y - 0.150 && p.z > ec.z - 0.125 && Math.abs(p.x - ec.x) < 0.12); }
  else { garder(c, 'head', () => false); habit(c, opt.haut, opt.bas, opt.tee); }
  const lt = lireTex(t, 'head');
  visageJeune(o, { cheveux: opt.ch, fonce: opt.fonce, force, collier: 1, iris: (r, g, b, d) => d < 0.0205 && lum(r, g, b) > 34 ? opt.iris(r, g, b) : undefined, peau: opt.peau });
  const nk = t.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)); garderPos(t, 'head', p => p.y > nk.y - (P ? 0.030 : 0.15)); lisser(t, 'head', 2); lisser(c, 'body', 1); cilsVrais(t, { len: opt.cils || 0.0068, n: 90 }); cilsSourcils(t, e, opt.sourcils, 0.85); attaches(t, e, opt.meches, { haut: 0.30, seed: S * 7 + 2, lt, queue: opt.queue });
  const p = peau(t, opt.yeux); peau(c); const a = new Perso(c, t); a.e0 = e; a.peau = p; return a;
}
const mere = () => femme(1.63, 6, 'g_Female_Adult_05', 0.85, { pantalon: 1, haut: [50, 108, 154], bas: [34, 40, 58], ch: [150, 82, 42], fonce: 0.62, sourcils: ['#6a3a1e', '#96592f'], meches: [[126, 62, 30], [156, 84, 42], [182, 104, 56], [140, 72, 36]], iris: (r, g, b) => [r * 0.66, g * 0.95, b * 0.85], yeux: { iris: [0.115, 0.165, 0.105], iris2: [0.16, 0.12, 0.05] },
  peau: (p, u, v, a) => { const k = fbm(u * 30, v * 30), f = fbm(u * 240, v * 240); let q = [Math.min(255, p[0] * 1.04), p[1] * 1.0, p[2] * 0.985]; const pl = Math.pow(cl(1 - Math.abs(a - 0.055 - (0.62 - v) * 0.42) / 0.007), 2) * (v > 0.52 && v < 0.635 ? 0.26 : 0); q = mix(q, [150, 92, 74], pl); q = mix(q, [150, 92, 88], cl(1 - Math.hypot((a - 0.074) / 0.044, (v - 0.688) / 0.017)) * 0.45); if (f > 0.55 && v > 0.5 && v < 0.77 && a < 0.17) q = mix(q, [180, 110, 74], (f - 0.55) * 1.8); return mix(q, [214, 136, 116], 0.12 * k); } });
const journaliste = () => femme(1.71, 8, 'g_Female_Adult_08', 0.35, { haut: [176, 30, 40], bas: [30, 31, 38], ch: [186, 142, 86], fonce: 0.66, queue: 0.16, sourcils: ['#7a5432', '#a67a4a'], meches: [[150, 110, 62], [186, 142, 86], [214, 172, 112], [170, 126, 74]], iris: (r, g, b) => [r * 0.5 + 18, g * 0.8 + 26, b + 38], yeux: { iris: [0.10, 0.16, 0.21], iris2: [0.13, 0.15, 0.13] }, cils: 0.0078,
  peau: (p, u, v, a) => { const k = fbm(u * 30, v * 30); let q = [p[0] * 1.03, p[1] * 1.01, p[2]]; q = mix(q, [214, 120, 108], cl(1 - Math.hypot((a - 0.095) / 0.05, (v - 0.625) / 0.04)) * 0.16); if (v > 0.560 && v < 0.605 && a < 0.055 && p[0] - p[1] > 45) q = mix(q, [186, 62, 70], 0.45); return mix(q, [222, 150, 128], 0.10 * k); } });
export async function troupe(scene, qui) {
  await document.fonts.load('900 60px Titre'); await RealHuman.loadClips(['idle', 'walk', 'walk2', 'slowwalk', 'run2', 'run'], './jeu2/mocap/'); const F = { mere, journaliste }, R = {}; qui.forEach(n => R[n] = null);
  await Promise.all(qui.map(async n => { const a = await F[n](), po0 = a.poser.bind(a), su = suivre(a.t || a.h); a.poser = (...x) => { po0(...x); su(); }; a.root.traverse(o => { if (o.isInstancedMesh) o.receiveShadow = true; }); scene.add(a.root); a.visible = false; R[n] = a; })); return R;
}
