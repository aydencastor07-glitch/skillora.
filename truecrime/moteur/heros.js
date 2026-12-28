// Histozy : LE héros du compte (à garder identique d'une vidéo à l'autre). Crâne rasé de près, cheveux roux de quelques millimètres
// plantés poil par poil, sourcils roux, taches de rousseur, yeux verts, blouson de moto noir et jaune. Base : Rocketbox « dad » (MIT).
import * as THREE from 'three';
import { RealHuman, Acteur, V, fbm, brinDroit, poil, changer, parPartie, grossir, lum, mix, ss, accrocher } from './moody_acteurs.js';
import { lisser, peau } from './peau.js';
const PI = Math.PI;
export function colMontant(h, col) {
  // col montant du blouson, ouvert devant, avec doublure jaune
    const nk = h.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)), P = [], C = [], I = [], S = 90, R = 9, jn = new THREE.Color(col ? col[0] : '#1c1d20'), jj = new THREE.Color(col ? col[1] : '#d79c10'), o = 0.27;
    for (let i = 0; i <= S; i++) { const t = o + (2 * PI - 2 * o) * i / S, av = Math.cos(t); for (let j = 0; j <= R; j++) { const w = j / R * 2, ext = w <= 1, y = ext ? w : 2 - w, hh = 0.062 - 0.012 * av, rr = (0.088 - 0.019 * y + (ext ? 0.0045 : -0.0035) + 0.006 * Math.max(0, av) * y); P.push(nk.x + Math.sin(t) * rr * 1.06, nk.y - 0.020 + y * hh - 0.026 * Math.max(0, av), nk.z + 0.012 + Math.cos(t) * rr * 1.02); const c = ext ? (y > 0.82 ? jj : jn) : jn; C.push(c.r, c.g, c.b); if (i < S && j < R) { const q = i * (R + 1) + j; I.push(q, q + R + 1, q + 1, q + 1, q + R + 1, q + R + 2); } } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.5, side: THREE.DoubleSide })); m.castShadow = m.receiveShadow = true; accrocher(h, m, 'Bip01_Spine2');
}
export async function heros({ dense = 1, peindre = null, col = null, barbe: kBarbe = 1, fin = false, corps = true } = {}) {
  const h = await RealHuman.create('./jeu2/models/dad.glb', { heightM: 1.8, seed: 3 });
  // implantation dessinée à la main dans l'espace de la texture (a = distance à l'axe du visage, v = hauteur)
  const PTS = [[0.60, 0.292], [0.655, 0.292], [0.668, 0.205], [0.70, 0.19], [0.75, 0.168], [0.79, 0.152], [0.815, 0.135], [0.829, 0.105], [0.837, 0.06], [0.841, 0]];
  const bord = v => { if (v >= 0.841) return -1; for (let i = 0; i + 1 < PTS.length; i++) if (v < PTS[i + 1][0]) { const [a, x] = PTS[i], [b, y] = PTS[i + 1]; return x + (y - x) * Math.max(0, (v - a) / (b - a)); } return -1; };
  const chev = (u, v) => { const a = Math.abs(u - 0.5); if (v < 0.5) return 0; const nq = 0.012 * (fbm(u * 90, v * 90) - 0.5) * 2; let c = ss(-0.008, 0.012, a - bord(v) + nq); c *= ss(0.545, 0.585, v + nq); if (Math.hypot((a - 0.25) / 0.05, (v - 0.632) / 0.082) < 1) c = 0; return c; };
  const TR = []; { let s = 77; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 260; i++) { const c = r() < 0.7; TR.push([c ? 0.5 + (r() - 0.5) * 0.27 : 0.5 + (r() - 0.5) * 0.36, c ? 0.625 + r() * 0.075 : 0.56 + r() * 0.28, 0.0011 + 0.0016 * r(), 0.16 + 0.32 * r()]); } }
  // pose de poils au point près (l'implantation suit la courbe, pas les triangles) avec normales lissées
  function semer(n, geo, mat, zone, brin, coul) {
    h.root.updateMatrixWorld(true); const T = []; let aire = 0;
    for (const m of h.meshes) { if (!/head/.test((Array.isArray(m.material) ? m.material[0] : m.material).name)) continue; const g = m.geometry, I = g.index.array, uv = g.attributes.uv, nn = g.attributes.normal, P = new Map(), pos = i => { if (!P.has(i)) { const q = V(0, 0, 0), k = V(0, 0, 0); m.getVertexPosition(i, q); k.fromBufferAttribute(nn, i).add(m.geometry.attributes.position.isBufferAttribute ? V(0, 0, 0).fromBufferAttribute(g.attributes.position, i) : q); q.applyMatrix4(m.matrixWorld); P.set(i, q); } return P.get(i); };
      const NS = new Map(); const cle = q => `${q.x.toFixed(4)},${q.y.toFixed(4)},${q.z.toFixed(4)}`; const F = []; for (let i = 0; i < I.length; i += 3) { const t = [I[i], I[i + 1], I[i + 2]], p = t.map(pos), f = p[1].clone().sub(p[0]).cross(p[2].clone().sub(p[0])), A = f.length() / 2; F.push([t, p, f, A]); if (A > 1e-10) for (const q of p) { const k = cle(q); NS.has(k) ? NS.get(k).add(f) : NS.set(k, f.clone()); } }
      for (const [t, p, f, A] of F) { if (A < 1e-10) continue; const U = t.map(i => [uv.getX(i), uv.getY(i)]); let mx = 0; for (let a = 0; a <= 14; a++) for (let b = 0; b <= 14 - a; b++) { const c = 14 - a - b; mx = Math.max(mx, zone((U[0][0] * a + U[1][0] * b + U[2][0] * c) / 14, (U[0][1] * a + U[1][1] * b + U[2][1] * c) / 14)); } if (mx <= 0) continue; aire += A; T.push([aire, p, U, p.map(q => NS.get(cle(q)).clone().normalize())]); } }
    const im = new THREE.InstancedMesh(geo, mat, n), M = new THREE.Matrix4(), col = new THREE.Color(), c0 = new THREE.Color(coul[0]), c1 = new THREE.Color(coul[1]); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; let s0 = 991; const r = () => (s0 = (s0 * 16807) % 2147483647) / 2147483647; let k = 0;
    for (let e2 = 0; k < n && e2 < n * 40; e2++) { const q = r() * aire; let lo = 0, hi = T.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; T[m][0] < q ? lo = m + 1 : hi = m; } const [, p, U, Ns] = T[lo]; let a = r(), b = r(); if (a + b > 1) { a = 1 - a; b = 1 - b; } const c = 1 - a - b, u = U[0][0] * c + U[1][0] * a + U[2][0] * b, v = U[0][1] * c + U[1][1] * a + U[2][1] * b; if (r() > zone(u, v)) continue;
      const P = V(0, 0, 0).addScaledVector(p[0], c).addScaledVector(p[1], a).addScaledVector(p[2], b), Nn = V(0, 0, 0).addScaledVector(Ns[0], c).addScaledVector(Ns[1], a).addScaledVector(Ns[2], b).normalize(), f = brin(P, Nn, r), Y = f.dir.normalize(), X = V(r() - 0.5, r() - 0.5, r() - 0.5), Z = X.clone().cross(Y).normalize(); X.copy(Y).cross(Z).normalize();
      M.makeBasis(X.multiplyScalar(f.ep), Y.clone().multiplyScalar(f.len), Z.multiplyScalar(f.ep)); M.setPosition(P.addScaledVector(Nn, f.sort || -0.0003)); im.setMatrixAt(k, M); im.setColorAt(k++, col.copy(c0).lerp(c1, r()).multiplyScalar(0.8 + r() * 0.4)); }
    im.count = k; accrocher(h, im); return im;
  }
  changer(h, 'head', 2048, (r, g, b, u, v) => {
    if (u < 0.36 && v < 0.2) { if (u > 0.2) { const l = lum(r, g, b), e = Math.hypot(u - 0.2625, v - 0.0675); if (e < 0.0205 && l > 40 && l < 190) return [l * 0.66, l * 0.95, l * 0.78]; } return; }
    if (v < 0.24) return; const c = chev(u, v), a = Math.abs(u - 0.5); let p = [Math.min(255, r * 1.02), g * 0.965, b * 0.95];
    const joue = Math.max(0, 1 - Math.hypot((a - 0.1) / 0.06, (v - 0.655) / 0.05)); p = mix(p, [214, 122, 104], joue * 0.28);
    const barbe = ss(0.49, 0.53, v) * (1 - ss(0.6, 0.66, v)) * (1 - ss(0.16, 0.22, a)); if (!(a < 0.05 && Math.abs(v - 0.592) < 0.016)) p = mix(p, [176, 104, 66], kBarbe * barbe * 0.3 * (0.5 + fbm(u * 500, v * 500)));
    if (c <= 0) return p; const n = 0.5 + 1.7 * (fbm(u * 760, v * 760) - 0.5), n2 = fbm(u * 14, v * 14); const cr = mix([206, 146, 112], [168, 78, 34], 0.52 + 0.55 * (n - 0.4) + 0.18 * (n2 - 0.5)); return mix(p, cr, c);
  }, (g, S) => { for (const [u, v, r, k] of TR) { if (Math.hypot((Math.abs(u - 0.5) - 0.068) / 0.034, (v - 0.715) / 0.018) < 1 || (Math.abs(u - 0.5) < 0.05 && Math.abs(v - 0.592) < 0.018)) continue; const q = g.createRadialGradient(u * S, v * S, 0, u * S, v * S, r * S * 1.5); q.addColorStop(0, `rgba(158,84,46,${k})`); q.addColorStop(0.6, `rgba(166,92,54,${k * 0.7})`); q.addColorStop(1, 'rgba(170,96,58,0)'); g.fillStyle = q; g.beginPath(); g.ellipse(u * S, v * S, r * S * 1.5, r * S * 1.2, u * 40, 0, 7); g.fill(); } });
  // blouson : cuir noir, empiècements jaunes, liserés blancs
  const JAU = [236, 178, 20], NOI = [30, 31, 34], BLA = [226, 226, 222];
  changer(h, 'body', 2048, peindre || ((r, g, b, u, v) => { const a = Math.abs(u - 0.5), l = lum(r, g, b), n = 0.86 + 0.28 * fbm(u * 70, v * 70), bras = a > 0.195, tissu = Math.min(1.3, 0.62 + l / 230);
    if (a < 0.18 && v > 0.14) { const av = v < 0.525, y = av ? v : 1.045 - v, ch = y - 0.33 - Math.max(0, 0.13 - a) * 0.55; if (a < 0.0045 && av) return [150, 152, 156]; if (av && a < 0.011) return [14, 14, 16]; let c = NOI; if (ch > 0 && ch < 0.062) c = JAU; else if (ch >= 0.068 && ch < 0.078) c = BLA; if (y < 0.165) c = [20, 20, 22]; return [c[0] * tissu * n, c[1] * tissu * n, c[2] * tissu * n]; }
    if (bras && v < 0.142 && (u < 0.215 || u > 0.785) || v < 0.137 && a < 0.19 && v < 0.137) { const k = 0.55 + l / 330; return [34 * k, 35 * k, 38 * k]; }                                     // gants
    if (bras && v < 0.565 && (u < 0.31 || u > 0.69) ) { let c = NOI; const ax = Math.abs((u < 0.5 ? u : 1 - u) - 0.15); if (ax < 0.03 && v > 0.16) c = JAU; else if (ax > 0.036 && ax < 0.043 && v > 0.16) c = BLA; else if (v > 0.27 && v < 0.31) c = [54, 55, 60]; if (v < 0.165) c = [18, 18, 20]; const k = 0.8 + 0.3 * fbm(u * 30, v * 60); return c.map(x => x * k * n); }
    if (bras && v > 0.575) return [l * 0.42 + 8, l * 0.44 + 9, l * 0.5 + 13];                                                                           // jean sombre
  }));
  parPartie(h, 'body', m => { if (!m.userData.r) { m.userData.r = 1; m.metalness = 0; m.roughness = 1;
    const S = 512, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'), id = g.createImageData(S, S), d = id.data; for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const u = x / S, v = y / S, bras = Math.abs(u - 0.5) > 0.195, q = bras && v > 0.575 ? 0.94 : v < 0.13 ? 0.62 : 0.4 + 0.16 * fbm(u * 60, v * 60); const i = (y * S + x) * 4; d[i] = 0; d[i + 1] = q * 255; d[i + 2] = 0; d[i + 3] = 255; } g.putImageData(id, 0, 0); const t = new THREE.CanvasTexture(c); t.flipY = m.map.flipY; m.roughnessMap = t; m.needsUpdate = true; } });
  grossir(h, 1.5, 1.25); if (fin) { lisser(h, 'head', 2); lisser(h, 'body', 1); }   // fin = peau et formes lissées (à partir de la v4)
  h.root.updateMatrixWorld(true); const e = h.headWorld(V(0, 0, 0)), haut = V(e.x, e.y + 0.1, e.z - 0.11);
  if (corps) colMontant(h, col);
  // cheveux : 3 à 6 mm, denses, couchés vers l'avant
  const rase = (p, Nn, r) => { const hh = ss(e.y + 0.0, e.y + 0.1, p.y), d = V((r() - 0.5) * 0.6, -0.8 * (1 - hh) + 0.3 * (r() - 0.5), 0.15 + 0.5 * hh + (r() - 0.5) * 0.5); d.addScaledVector(Nn, -d.dot(Nn)); d.multiplyScalar(0.8).addScaledVector(Nn, 0.75); return { dir: d, len: 0.0017 + 0.0014 * hh + 0.0012 * r(), ep: 0.00023 + 0.0001 * r(), sort: 0.0001 }; };
  semer(46000 * dense | 0, brinDroit(0.4, 3, 2), poil(0.5), (u, v) => { const c = chev(u, v); return c; }, rase, ['#b04a18', '#e58c44']);
  // sourcils roux et barbe de trois jours très légère
  semer(1700, brinDroit(0.4, 3, 3), poil(0.5), (u, v) => { const a = Math.abs(u - 0.5); if (a < 0.031 || a > 0.112) return 0; const x = (a - 0.024) / 0.088, m = 0.7525 + 0.0135 * Math.sin(x * 2.35) - 0.006 * x; return Math.abs(v - m) < 0.0085 * (1 - 0.72 * x * x) ? 1 - 0.35 * (x < 0.1 ? 1 : 0) : 0; }, (p, Nn, r) => ({ dir: V(Math.sign(p.x - e.x), 0.25 + (r() - 0.5) * 0.5, -0.1).addScaledVector(Nn, 0.3), len: 0.0055 + 0.0035 * r(), ep: 0.0003 }), ['#8e4218', '#c47336']);
  semer(7000 * dense | 0, brinDroit(0.3, 3, 2), poil(0.6), (u, v) => { const a = Math.abs(u - 0.5); if (a < 0.052 && Math.abs(v - 0.592) < 0.016) return 0; return v > 0.5 && v < 0.625 && a < 0.17 - Math.max(0, 0.54 - v) ? 0.8 : 0; }, (p, Nn, r) => ({ dir: V((r() - 0.5) * 0.5, -1, 0.2).addScaledVector(Nn, 0.7), len: 0.0016 + 0.0014 * r(), ep: 0.00022 }), ['#a35a2c', '#cf8f58']);
  const a = new Acteur(h); if (fin) a.peau = peau(h); return a;
}
