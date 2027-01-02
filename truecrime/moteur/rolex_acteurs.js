// True crime v15 (la Rolex) : Megan (blonde, chignon haut + longs cheveux, maquillée, ensemble rose ou veste blanche de la photo de police), sa mère, deux policiers anglais.
import * as THREE from 'three';
import { RealHuman, Acteur, fbm, changer, garder, parPartie, estPeau, accrocher } from './moody_acteurs.js';
import { garderPos, centre, remodeler } from './boone_acteurs.js';
import { cilsVrais, suivre } from './vie.js';
import { teteTiree, visageJeune, attaches, cilsSourcils, lireTex, nomM, Perso, rubans } from './spray_acteurs.js';
import { lisser, peau } from './peau.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), M = n => './jeu2/models/' + n + '.glb', cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, lum = (r, g, b) => 0.3 * r + 0.59 * g + 0.11 * b, mix = (p, q, k) => p.map((x, i) => x + (q[i] - x) * k);
// longs cheveux lâchés : mèches qui partent de derrière les tempes et de la nuque, tombent devant et derrière les épaules
function longs(h, e, coul, seed = 9) {
  let gr = seed; const rnd = () => { gr = (gr * 16807) % 2147483647; return gr / 2147483647; }, CO = coul.map(c => new THREE.Color().setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace)), C = V(e.x, e.y + 0.022, e.z - 0.088), R = rubans(), c = new THREE.Color();
  const g = 46; for (let m = 0; m < g; m++) { const f = m / (g - 1) * 2 - 1, s = Math.sign(f) || 1, a = Math.abs(f), az = s * (PI_ - 1.42 * a * a - 0.15 * a), devant = ss(0.80, 0.98, a), ph = rnd() * 6, lg = 0.43 + 0.07 * rnd() - 0.03 * devant, vol = 0.9 + 0.3 * rnd();
    for (let k = 0; k < (devant > 0.5 ? 420 : 210); k++) { const j = (rnd() - 0.5) * (devant > 0.5 ? 1.7 : 1), j2 = rnd() - 0.5, az2 = az + j * 0.17, pts = [], N = 22, L = lg * (0.82 + 0.25 * rnd()), t = (fbm(m * 3.3, 4) - 0.5) * 0.5 + (rnd() - 0.5) * 0.3;
      for (let i = 0; i <= N; i++) { const u = i / N, y = 0.045 - u * L, et = ss(0.0, 0.34, u), ep = ss(0.15, 0.62, u); let r = 0.074 + 0.018 * et * vol + 0.007 * Math.sin(u * 9 + ph) * u + j2 * 0.016 * (0.5 + 0.9 * u); r *= 0.70 + 0.30 * ss(0.0, 0.13, u);
        let x = Math.sin(az2) * r * 1.02, z = Math.cos(az2) * r * 1.12; if (devant > 0.1) { z += devant * (0.016 * et + 0.085 * ep + 0.012 * Math.sin(u * 7 + ph)); x += s * devant * (0.010 * et + 0.018 * ep * Math.sin(u * 5 + ph) - 0.012 * ss(0.7, 1, u)); } else { z -= (0.014 + 0.032 * ep) * (1 - 0.45 * a); x += s * 0.030 * a * ep; } pts.push(V(C.x + x, C.y + y, C.z + z)); }
      c.copy(CO[Math.floor(rnd() * CO.length)]).multiplyScalar(0.86 + 0.24 * rnd() + t * 0.4); R.ajoute(pts, 0.00042 + 0.0004 * rnd(), c, V(C.x, C.y - 0.15, C.z), 0.2); } }
  const G = new THREE.Group(); G.add(R.fini()); accrocher(h, G); return G;
}
const PI_ = Math.PI, BL = [[204, 176, 136], [224, 200, 162], [178, 146, 106], [236, 218, 186]];
async function megan(tenue) {
  const ht = 1.66, [c, o] = await Promise.all([RealHuman.create(M('g_Female_Adult_08'), { heightM: ht, seed: 4 }), teteTiree('g_Female_Adult_08', ht, 4)]), { t, e } = o, ec = centre(c); garder(c, 'opacity', () => false); garder(c, 'head', (u, v) => v < 0.40 && v > 0.19); garderPos(c, 'head', p => p.y < ec.y - 0.13 && Math.abs(p.x - ec.x) < 0.12);
  const lt = lireTex(t, 'head'), HALE = p => [p[0] * 0.97, p[1] * 0.885, p[2] * 0.855], PX = [196, 143, 117];
  visageJeune(o, { cheveux: [196, 164, 112], fonce: 0.66, force: 1, iris: (r, g, b, d) => d < 0.0205 && lum(r, g, b) > 34 ? [r * 0.62 + 12, g * 0.60 + 10, b * 0.5 + 6] : undefined, peau: (p, u, v, a) => { const n = fbm(u * 420, v * 420), k = fbm(u * 30, v * 30); let q = HALE(p); q = mix(q, PX, 1 - ss(0.40, 0.475, v)); q = mix(q, [196, 118, 88], 0.10 * k + (n - 0.5) * 0.05);
      const s1 = Math.exp(-(((a - 0.145) / 0.030) ** 2) - (((v - 0.625 - (a - 0.14) * 0.5) / 0.022) ** 2)); q = mix(q, [150, 92, 66], 0.34 * s1); const jo = Math.exp(-(((a - 0.115) / 0.03) ** 2) - (((v - 0.662) / 0.018) ** 2)); q = mix(q, [226, 128, 116], 0.26 * jo);   // contour + fard à joues
      const lv = Math.exp(-((a / 0.050) ** 4) - (((v - 0.593) / 0.0165) ** 4)); if (lv > 0.1) { const l = lum(...q) / 150; q = mix(q, [214 * l, 104 * l, 116 * l], 0.72 * ss(0.1, 0.6, lv)); }   // rouge à lèvres rose
      const pa = Math.exp(-(((a - 0.075) / 0.040) ** 2) - (((v - 0.722) / 0.0085) ** 2)); q = mix(q, [112, 72, 58], 0.55 * pa); return q; } });
  const neck = t.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)); garderPos(t, 'head', p => p.y > neck.y - 0.05);
  // lèvres plus pleines
  remodeler(t, 'head', q => { const y = q.y - e.y, x = q.x - e.x; if (y > -0.045 || y < -0.095 || Math.abs(x) > 0.032 || q.z < e.z - 0.02) return false; const k = Math.exp(-((x / 0.020) ** 2) - (((y + 0.070) / 0.011) ** 2)); q.z += 0.0032 * k; return true; });
  const V2 = tenue === 'creme', A = V2 ? [214, 205, 190] : [232, 150, 172], J = V2 ? [46, 50, 62] : [214, 210, 208];
  changer(c, 'body', 2048, (r, g, b, u, v) => { const a = Math.abs(u - 0.5), l = lum(r, g, b), k = 0.62 + l / 190; if (estPeau(r, g, b) && r - b > 26) return HALE([r, g, b]); if (a > 0.205 && v > 0.56) return J.map(x => Math.min(255, x * cl(k, 0.45, 1.15))); if (b > r * 1.12 && l < 130) return J.map(x => x * cl(k, 0.5, 1.15)); const n = 0.94 + 0.12 * fbm(u * 500, v * 500); return A.map(x => Math.min(255, x * cl(0.80 + l / 620, 0.6, 1.2) * n)); });
  changer(c, 'head', 1024, () => PX);
  parPartie(c, 'body', m => { m.metalness = 0; m.roughness = Math.max(0.75, m.roughness ?? 1); }); lisser(t, 'head', 2); lisser(c, 'body', 1); cilsVrais(t, { len: 0.0098, n: 110, coul: '#0a0706' }); cilsSourcils(t, e, ['#4a3222', '#6a4a30'], 0.78);
  attaches(t, e, BL, { haut: 0.95, seed: 41, lt }); longs(t, e, BL);
  const p = peau(t, {}); peau(c, {}); const a = new Perso(c, t); a.e0 = e; a.peau = p; return a;
}
async function maman() { // la soixantaine : cheveux blond-gris attachés, gilet prune, jupe sombre
  const H = 1.62, [c, o] = await Promise.all([RealHuman.create(M('g_Female_Adult_02'), { heightM: H, seed: 12 }), teteTiree('g_Female_Adult_05', H, 12, 0.35)]), { t, e } = o; garder(c, 'opacity', () => false); garder(c, 'head', () => false);
  changer(c, 'body', 1536, (r, g, b, u, v) => { const l = lum(r, g, b); if (estPeau(r, g, b) && l > 110) return [r * 0.98, g * 0.92, b * 0.88]; const n = 0.84 + 0.32 * fbm(u * 60, v * 60), k = (0.55 + l / 230) * n; return v > 0.45 || Math.abs(u - 0.5) < 0.17 ? [112 * k, 62 * k, 84 * k] : [50 * k, 50 * k, 60 * k]; }); parPartie(c, 'body', m => { m.roughness = 0.95; m.metalness = 0; });
  const lt = lireTex(t, 'head'); visageJeune(o, { cheveux: [176, 158, 130], fonce: 0.62, force: 0.35, collier: 1, iris: (r, g, b, d) => d < 0.0205 && lum(r, g, b) > 34 ? [r * 0.55 + 14, g * 0.8 + 22, b * 0.95 + 30] : undefined, peau: (p, u, v, a) => { const k = fbm(u * 30, v * 30), f = fbm(u * 300, v * 300); let q = [p[0] * 1.0, p[1] * 0.96, p[2] * 0.93]; const pl = Math.pow(cl(1 - Math.abs(a - 0.055 - (0.62 - v) * 0.42) / 0.007), 2) * (v > 0.52 && v < 0.635 ? 0.5 : 0); q = mix(q, [140, 88, 70], pl); q = mix(q, [150, 96, 88], cl(1 - Math.hypot((a - 0.074) / 0.046, (v - 0.686) / 0.018)) * 0.5); for (const y of [0.795, 0.812, 0.829]) q = mix(q, [150, 98, 78], 0.28 * Math.exp(-(((v - y - 0.006 * Math.sin(a * 30)) / 0.0022) ** 2)) * (1 - ss(0.07, 0.12, a))); if (f > 0.56 && a < 0.19) q = mix(q, [170, 108, 82], (f - 0.56) * 1.4); return mix(q, [212, 138, 120], 0.10 * k); } });
  const nk = t.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)); garderPos(t, 'head', p => p.y > nk.y - 0.15); lisser(t, 'head', 2); lisser(c, 'body', 1); cilsVrais(t, { len: 0.0056, n: 70 }); cilsSourcils(t, e, ['#8a7458', '#a08a6c'], 0.8); attaches(t, e, [[168, 150, 122], [192, 176, 150], [146, 128, 102], [206, 194, 172]], { haut: 0.20, seed: 77, lt });
  const p = peau(t, { iris: [0.10, 0.14, 0.17], iris2: [0.12, 0.12, 0.10] }); peau(c, {}); const a = new Perso(c, t); a.e0 = e; a.peau = p; return a;
}
export async function troupe(scene, qui) {
  const P = qui.filter(n => /^flic/.test(n)), R = {}; qui.forEach(n => R[n] = null); await RealHuman.loadClips(['idle', 'walk', 'walk2', 'slowwalk'], './jeu2/mocap/'); if (P.length) Object.assign(R, await (await import('./pead2_acteurs.js')).troupe(scene, P));
  const F = { megan: () => megan('rose'), meganV: () => megan('creme'), maman }; await Promise.all(qui.filter(n => F[n]).map(async n => { const a = await F[n](), po0 = a.poser.bind(a), su = suivre(a.t || a.h); a.poser = (...x) => { po0(...x); su(); }; a.root.traverse(o => { if (o.isInstancedMesh) o.receiveShadow = true; }); scene.add(a.root); a.visible = false; R[n] = a; })); return R;
}
