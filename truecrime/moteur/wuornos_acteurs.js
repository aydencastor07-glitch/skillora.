// True crime v8 (Aileen Wuornos) : distribution. Corps Rocketbox (MIT) repeints d'après les vraies images (cheveux châtain clair, tenue orange de détenue).
import * as THREE from 'three';
import { RealHuman, Acteur, V, fbm, planter, brinDroit, boucle, poil, changer, garder, parPartie, grossir, teinte, lum, mix, ss, estPeau, accrocher } from './moody_acteurs.js';
import { mat, maille, rb, cyl } from './moody_decor.js';
import { garderPos, remodeler, centre, distribution as boone } from './boone_acteurs.js';
const M = n => './jeu2/models/' + n + '.glb', PI = Math.PI;
const L2 = (a, b, t) => a + (b - a) * t, cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

// longs cheveux fins tirés en arrière : raie au milieu, passent au-dessus des oreilles puis tombent dans le dos et sur les épaules
function longs(e, coul) {
  let gr = 91; const rnd = () => { gr = (gr * 16807) % 2147483647; return gr / 2147483647; };
  const C = V(e.x, e.y + 0.022, e.z - 0.088), P = [], N = [], K = [], I = [], CO = coul.map(c => new THREE.Color().setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace)), c = new THREE.Color(), el = (d, r) => V(d.x * (0.0835 + r), d.y * (0.0965 + r), d.z * (0.1065 + r));
  const n = 11500; for (let k = 0; k < n; k++) {
    const s = rnd() < 0.5 ? -1 : 1, u0 = Math.pow(rnd(), 0.85), t0 = 1.15 - 2.80 * u0, r = 0.002 + 0.012 * Math.pow(rnd(), 0.8) * (0.5 + 0.5 * Math.min(1, u0 * 4)), avant = u0 < 0.3 && rnd() < 0.36, clump = Math.floor(rnd() * 46), cr = fbm(clump * 7.3, s * 3 + 5) - 0.5;
    // départ sur la raie (devant -> derrière), passage à la tempe, puis derrière l'oreille
    const d0 = V(s * 0.012, Math.cos(t0), Math.sin(t0) - 0.02), av = cl(1 - u0 * 1.7);
    const ar = u0 > 0.42 ? rnd() : 1; const d1 = V(s * 0.93 * ar, 0.42 + 0.12 * rnd(), 0.30 * av - 0.45 * (1 - av)).normalize(), d2 = V(s * (ar < 1 ? 0.95 * ar : 0.98), -0.02, ar < 1 ? -Math.sqrt(1.02 - 0.9 * ar * ar) : (avant ? 0.14 - 0.12 * rnd() : -0.03 - 0.22 * rnd()) - 0.80 * (1 - av) * rnd()).normalize(), d3 = V(d2.x * 0.86, -0.62, d2.z * 0.92 + (avant ? 0.0 : -0.1)).normalize();
    const bas = e.y - 0.255 - 0.05 * rnd() - 0.03 * (fbm(clump * 3.1, 2) - 0.5) - (avant ? -0.04 : 0), M = 17, pts = [], ph = clump * 1.7;
    for (let i = 0; i <= M; i++) { const u = i / M; let q; if (u < 0.22) q = el(d0.clone().lerp(d1, u / 0.22).normalize(), r); else if (u < 0.42) q = el(d1.clone().lerp(d2, (u - 0.22) / 0.20).normalize(), r); else if (u < 0.55) q = el(d2.clone().lerp(d3, (u - 0.42) / 0.13).normalize(), r + 0.004); else { const w = (u - 0.55) / 0.45, a = el(d3, r + 0.004); q = V(a.x * (1 + 0.24 * w) , a.y + (bas - C.y - a.y) * w, a.z - 0.006 * w + (avant ? 0.055 * w : 0.012 * Math.sin(w * 3))); }
      const o = cl((u - 0.2) / 0.5); q.x += 0.0065 * o * Math.sin(u * 15 + ph) + 0.004 * cr * o * 4; q.z += 0.006 * o * Math.cos(u * 13 + ph * 1.3); q.add(C); pts.push(q); }
    const l = 0.00045 + 0.0008 * rnd(), base = P.length / 3; c.copy(CO[Math.floor(rnd() * 3.99)]).lerp(CO[1], 0.35).multiplyScalar(0.72 + 0.42 * rnd() + 0.35 * cr);
    for (let i = 0; i <= M; i++) { const t = pts[Math.min(M, i + 1)].clone().sub(pts[Math.max(0, i - 1)]).normalize(), o = pts[i].clone().sub(C).setY(Math.max(0, pts[i].y - C.y)).normalize(), w = t.clone().cross(o).normalize(), nn = w.clone().cross(t).normalize(), L = l * (i === M ? 0.2 : i === 0 ? 0.6 : 1), f = 0.70 + 0.30 * Math.min(1, i / M * 3); if (nn.dot(o) < 0) nn.negate(); for (const g of [-1, 1]) { const p = pts[i].clone().addScaledVector(w, g * L), n2 = nn.clone().addScaledVector(w, g * 0.6).normalize(); P.push(p.x, p.y, p.z); N.push(n2.x, n2.y, n2.z); K.push(c.r * f, c.g * f, c.b * f); } if (i < M) { const j = base + i * 2; I.push(j, j + 1, j + 2, j + 1, j + 3, j + 2); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I);
  const o = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.52, side: THREE.DoubleSide })); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; return o;
}

// Aileen : 34 ans, visage marqué, longs cheveux châtain clair raie au milieu. tenue : 'ville' (chemise en jean, jean) ou 'orange' (détenue, t-shirt blanc au col)
async function aileen(tenue) {
  const h = await RealHuman.create(M('g_Female_Adult_08'), { heightM: 1.64, seed: 4 }), e0 = centre(h), or = tenue === 'orange', T = or ? [214, 84, 26] : [116, 138, 166], B = or ? [208, 80, 24] : [54, 70, 100];
  changer(h, 'body', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), n = 0.86 + 0.28 * fbm(u * 70, v * 70);
    if (estPeau(r, g, b) || (r > 135 && r > b * 1.22 && r > g * 1.08)) return [r * 1.0, g * 0.93, b * 0.9];
    const haut = a < 0.17 && v > 0.2, jean = a > 0.165 && v < 0.42; if (haut) { const q = (a < 0.075 && v > 0.37 && v < 0.53 ? 0.96 : 0.66 + 0.34 * Math.min(1.15, l / 158)) * n * (or ? 1 : 0.9 + 0.16 * fbm(u * 500, v * 60)); return T.map(c => c * q); }
    if (jean) { const k = (0.6 + Math.min(0.75, l / 180)) * n; return B.map(c => c * k); } return or && v < 0.2 ? [150, 146, 138] : null; });
  parPartie(h, 'body', m => { m.normalScale && m.normalScale.set(0.8, 0.8); m.roughness = 0.94; });
  changer(h, 'head', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5); if (u < 0.33 && v < 0.2) return; const oeil = Math.hypot((a - 0.078) / 0.05, (v - 0.697) / 0.028);
    if (a < 0.17 && v > 0.42 && v < 0.79 && l > 95) { const n = fbm(u * 26, v * 26), f = fbm(u * 260, v * 260), rose = Math.max(0, 1 - Math.hypot((a - 0.1) / 0.06, (v - 0.62) / 0.05)); let o = mix([r * 1.0, g * 0.93, b * 0.88], [190, 116, 98], 0.16 * n + 0.34 * rose); if (f > 0.60) o = mix(o, [158, 100, 74], (f - 0.60) * 1.7 * (v > 0.52 && v < 0.67 ? 1 : 0.4));
      const pl = Math.pow(cl(1 - Math.abs(a - 0.052 - (0.62 - v) * 0.42) / 0.008), 2) * (v > 0.53 && v < 0.62 ? 0.42 : 0), fr = v > 0.752 && a < 0.1 ? Math.pow(Math.abs(Math.sin((v + 0.003 * Math.sin(u * 60)) * 210)), 12) * 0.24 : 0, cer = cl(1 - Math.hypot((a - 0.076) / 0.045, (v - 0.664) / 0.014)) * 0.5, lion = cl(1 - Math.abs(a - 0.012) / 0.004) * (v > 0.715 && v < 0.75 ? 0.35 : 0); return mix(o, [122, 74, 64], Math.min(0.6, pl + fr + cer + lion)); }
    if (oeil < 1.6 && l < 95 && oeil > 0.62) return mix([r, g, b], [168, 118, 98], 0.80 * ss(0.6, 0.95, oeil));
    if (l < 100 && !(a < 0.15 && v > 0.45 && v < 0.77)) { const m = fbm(u * 150, v * 9); return mix([104, 82, 58], [150, 120, 84], fbm(u * 520, v * 22)).map(x => x * (0.92 + l / 260)); } });
  garder(h, 'opacity', () => false);
  { h.root.updateMatrixWorld(true); const src = h.meshes.find(m => (Array.isArray(m.material) ? m.material[0] : m.material).name.includes('head')), g = src.geometry, I = g.index.array, q = V(0, 0, 0), P = new Map(), pos = i => { if (!P.has(i)) P.set(i, src.getVertexPosition(i, q).applyMatrix4(src.matrixWorld).clone()); return P.get(i); }, inv = src.matrixWorld.clone().invert(), TT = [[], []];
    for (let i = 0; i < I.length; i += 3) { const p = pos(I[i]).clone().add(pos(I[i + 1])).add(pos(I[i + 2])).multiplyScalar(1 / 3); if (p.z < e0.z - 0.1 && p.y < e0.y - 0.02 && p.y > e0.y - 0.5) TT[p.y < e0.y - 0.155 ? 0 : 1].push(I[i], I[i + 1], I[i + 2]); }
    const a = g.attributes.position.clone(); for (const [i, p] of P) { const w = p.clone(); w.z += 0.018 + 0.03 * ss(e0.y - 0.16, e0.y - 0.08, w.y); if (w.y > e0.y - 0.155) w.x = e0.x + (w.x - e0.x) * 0.62; w.applyMatrix4(inv); a.setXYZ(i, w.x, w.y, w.z); }
    TT.forEach((k, j) => { if (!k.length) return; const d = src.clone(); d.geometry = g.clone(); d.geometry.setIndex(k); d.geometry.setAttribute('position', a); d.material = new THREE.MeshStandardMaterial({ color: j ? '#c99a7e' : new THREE.Color().setRGB(...T.map(c => c / 255 * 0.86), THREE.SRGBColorSpace), roughness: 0.95, side: THREE.DoubleSide }); d.bind(src.skeleton, src.bindMatrix); src.parent.add(d); }); }
  garderPos(h, 'head', p => { const dx = Math.abs(p.x - e0.x); if (p.y < e0.y - 0.2 && p.z < e0.z - 0.1) return false; if (p.y < e0.y - 0.03 && p.z < e0.z - 0.135) return false; if (p.y < e0.y - 0.015 && p.y > e0.y - 0.3 && dx > 0.064) return dx < 0.2 && p.y < e0.y - 0.15 && p.z > e0.z - 0.1; return true; });
  grossir(h, 1.2, 0.6, 0.8);
  // mâchoire plus large, poitrine moins marquée (vêtements amples)
  remodeler(h, 'head', q => { if (q.y > e0.y - 0.02 || q.y < e0.y - 0.125) return false; const k = ss(e0.y - 0.02, e0.y - 0.07, q.y) * (1 - ss(e0.y - 0.10, e0.y - 0.125, q.y)); q.x = e0.x + (q.x - e0.x) * (1 + 0.075 * k); return true; });
  remodeler(h, 'body', q => { const y = q.y - e0.y; if (y > -0.2 || y < -0.52 || Math.abs(q.x - e0.x) > 0.17 || q.z < e0.z - 0.10) return false; const k = ss(-0.2, -0.29, y) * (1 - ss(-0.42, -0.52, y)); q.z = e0.z - 0.10 + (q.z - e0.z + 0.10) * (1 - 0.30 * k); return true; });
  // mèches fines plantées sur la chevelure d'origine : même matière partout
  planter(h, 21000, brinDroit(), poil(0.5), (u, v, p) => { const a = Math.abs(u - 0.5), f = Math.hypot((u - 0.5) / 0.215, (v - 0.55) / 0.265); if (v < 0.45 || f < 0.9 || p.y < e0.y - 0.10) return 0; if (p.z > e0.z - 0.06 && p.y < e0.y + 0.05 && f < 1.1) return 0; return p.z > e0.z - 0.09 ? 1 : 0.55; }, (p, N, r) => { const s = Math.sign(p.x - e0.x) || 1, d = V(s * 0.55 * ss(-0.02, 0.05, p.y - e0.y), L2(-0.55 - 0.5 * ss(0.05, -0.02, p.y - e0.y), 0.75, ss(-0.10, -0.06, p.z - e0.z) * ss(0.03, 0.06, p.y - e0.y)), -0.85); d.addScaledVector(N, -d.dot(N) - 0.03).add(V(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(0.10)); return { dir: d, len: 0.020 + 0.018 * r(), ep: 0.00055 }; }, ['#7a6044', '#b2946a']);
  accrocher(h, longs(e0, [[84, 64, 46], [112, 88, 62], [140, 112, 78], [168, 140, 102]]));
  const a = new Acteur(h); a.e0 = e0; return a;
}
// Tyria Moore : 28 ans, trapue, cheveux roux courts et bouclés, polo
async function tyria() {
  const h = await RealHuman.create(M('g_Female_Adult_05'), { heightM: 1.64, seed: 3 });
  changer(h, 'head', 1536, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5); if (v < 0.22) return; if (l < 84 && !(a < 0.13 && v > 0.42 && v < 0.75)) return teinte([70, 36, 24], l + 10, 62); const n = fbm(u * 30, v * 30), f = fbm(u * 240, v * 240); let o = [r * 1.05, g * (1.0 - 0.06 * n), b * 0.98]; if (f > 0.58 && v > 0.5 && v < 0.72 && a < 0.16) o = mix(o, [172, 106, 78], (f - 0.58) * 2.0); return o; });
  changer(h, 'body', 1536, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), jean = a > 0.17 && v < 0.445, mains = a > 0.27 && v > 0.69; if (v > 0.225 && v < 0.95 && !jean && !mains && !(b > r) && l > 40) { const n = 0.86 + 0.28 * fbm(u * 40, v * 40); return teinte([104, 60, 58], 170 * n * (0.8 + 0.2 * l / 180), 175); } if (l > 105 && b > r && (a < 0.17 || v > 0.445)) return teinte([104, 112, 116], l, 165); });
  garder(h, 'opacity', () => false); grossir(h, 3.0, 1.5, 2.2); const e = h.headWorld(V(0, 0, 0)), cy = e.y;
  planter(h, 11000, boucle(1.4, 0.40, 0.06, 12), poil(0.5), (u, v, p) => { if (v < 0.3) return 0; const face = Math.hypot((u - 0.5) / 0.245, (v - 0.56) / 0.275); if (face < 1.0) return 0; if (p.y < cy - 0.06) return 0; if (p.z > e.z - 0.03 && p.y < cy + 0.045) return 0; return 1; },
    (p, N, r) => { const d = N.clone().multiplyScalar(0.12).add(V((r() - 0.5) * 1.3, -0.75 + (r() - 0.5) * 1.0, (r() - 0.5) * 1.3)); return { dir: d, len: 0.014 + 0.010 * r(), ep: 0.008 + 0.004 * r(), sort: -0.003 + 0.008 * r() }; }, ['#3b1a10', '#7d452a']);
  return new Acteur(h);
}
// Richard Mallory : 51 ans, moustache, cheveux bruns grisonnants, chemise claire
async function mallory() {
  const h = await RealHuman.create(M('judge'), { heightM: 1.79, seed: 2 });
  changer(h, 'head', 1536, (r, g, b, u, v) => { const a = Math.abs(u - 0.5); if (v < 0.24) return; let o = [Math.min(255, r * 1.03), g * 0.95, b * 0.91]; const rides = v > 0.735 && v < 0.82 && a < 0.12 ? Math.pow(Math.abs(Math.sin((v + 0.004 * Math.sin(u * 60)) * 190)), 10) * 0.2 : 0; o = mix(o, [118, 72, 56], rides); const barbe = ss(0.4, 0.46, v) * (1 - ss(0.56, 0.63, v)) * (1 - ss(0.15, 0.22, a)); return mix(o, [130, 108, 98], barbe * 0.4 * (0.5 + fbm(u * 420, v * 420))); });
  changer(h, 'body', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), n = 0.9 + 0.2 * fbm(u * 60, v * 60); if (v < 0.17 && a > 0.24 && r > g * 1.05) return; if (l < 4) return; if (v > 0.565 && a > 0.2) return teinte([92, 82, 70], l * n, 40);
    if (v > 0.1) { const y = (u * 26) % 1; return teinte(y < 0.12 ? [166, 142, 116] : [200, 188, 162], (l > 74 ? 92 + l * 0.5 : 70 + l * 1.1) * n, 140); } });
  grossir(h, 1.0, 0.5, 2.2); const e = h.headWorld(V(0, 0, 0)), cy = e.y, g3 = brinDroit();
  planter(h, 26000, g3, poil(0.5), (u, v, p) => { const a = Math.abs(u - 0.5), f = Math.hypot((u - 0.5) / 0.225, (v - 0.55) / 0.275); if (v < 0.5 || f < 1) return 0; if (Math.hypot((a - 0.255) / 0.05, (v - 0.635) / 0.085) < 1) return 0; if (p.y < cy - 0.055 || (p.z > e.z - 0.045 && p.y < cy + 0.02)) return 0; return ss(1, 1.05, f); }, (p, N, r) => { const d = V(N.x * 0.2, -0.8, -0.55); d.lerp(V(0.9, 0.12, -0.75), ss(cy + 0.05, cy + 0.1, p.y)); d.addScaledVector(N, -d.dot(N) + 0.10).add(V(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(0.35)); return { dir: d, len: 0.017 + 0.010 * r(), ep: 0.0006 }; }, ['#3a2a1e', '#7a6650']);
  planter(h, 3400, g3, poil(0.55), (u, v) => { const a = Math.abs(u - 0.5); return v > 0.609 - a * 0.42 && v < 0.6375 - a * 0.5 && a < 0.064 ? 1 : 0; }, (p, N, r) => ({ dir: V((p.x - e.x) * 26 + (r() - 0.5) * 0.4, -1, 0.25).addScaledVector(N, 0.5), len: 0.0058 + 0.003 * r(), ep: 0.0005 }), ['#3e2c20', '#7c6450']);
  planter(h, 520, g3, poil(0.6), (u, v) => { const a = Math.abs(u - 0.5); return a > 0.03 && a < 0.115 && Math.abs(v - (0.752 - Math.abs(a - 0.075) * 0.16)) < 0.008 ? 1 : 0; }, (p, N, r) => ({ dir: V(Math.sign(p.x - e.x), 0.15 + r() * 0.3, 0.2).addScaledVector(N, 0.25), len: 0.0045 + 0.002 * r(), ep: 0.0004 }), ['#3c2c22', '#6b5644']);
  return new Acteur(h);
}
// Mallory jeune (années 50), en détention : même homme, tenue grise
async function jeune() { const h = await RealHuman.create(M('g_Male_Adult_01'), { heightM: 1.78, seed: 5 }); changer(h, 'body', 1536, (r, g, b, u, v) => { const l = lum(r, g, b); if (estPeau(r, g, b)) return; const n = 0.88 + 0.24 * fbm(u * 50, v * 50), k = (0.6 + Math.min(0.6, l / 200)) * n; return [128 * k, 134 * k, 142 * k]; }); return new Acteur(h); }
// autres hommes : simples passants, vêtements repeints
async function homme(mod, taille, seed, c1) { const h = await RealHuman.create(M(mod), { heightM: taille, seed }); changer(h, 'body', 1024, (r, g, b, u, v) => { const l = lum(r, g, b); if (estPeau(r, g, b) || v < 0.2) return; if (Math.abs(u - 0.5) < 0.2) { const k = 0.5 + l / 200; return [c1[0] * k, c1[1] * k, c1[2] * k]; } }); return new Acteur(h); }

export async function troupe(scene, qui) {
  await RealHuman.loadClips(['idle', 'walk2', 'slowwalk'], './jeu2/mocap/');
  const F = { aileen: () => aileen('ville'), orange: () => aileen('orange'), tyria, mallory, jeune, hommeA: () => homme('dad', 1.8, 7, [92, 62, 48]), hommeB: () => homme('g_Male_Adult_04', 1.77, 8, [70, 96, 74]), hommeC: () => homme('plaintiff', 1.76, 9, [96, 100, 112]) };
  const n = (qui || Object.keys(F)).filter(k => F[k]), A = await boone(scene, ['flic1', 'flic2', 'inspecteur', 'avocat'].filter(k => !qui || qui.includes(k))), R = await Promise.all(n.map(k => F[k]()));
  n.forEach((k, i) => { A[k] = R[i]; scene.add(R[i].root); R[i].visible = false; }); return A;
}
