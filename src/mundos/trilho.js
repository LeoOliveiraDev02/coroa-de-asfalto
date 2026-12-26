// trilho.js: traçado da pista em 3D (retas, curvas inclinadas, loopings, parafusos) e malhas que seguem o traçado
import * as THREE from 'three';
import { clamp, smooth, lerp } from '../geo.js';

const rad = Math.PI / 180, DS = 2;
// Peças: ['reta', comprimento, subida] ['curva', graus(+ esquerda), raio, subida, inclinação] ['loop', raio, desvio] ['parafuso', comprimento, voltas]
export class Trilho {
  constructor(seq, { y0 = 0 } = {}) {
    const q = this.q = []; let x = 0, y = y0, z = 0, yaw = 0, alto = 0; this.marcas = [];
    const por = (yw, pt, bk, k, fl) => { const cy = Math.cos(yw), sy = Math.sin(yw), cp = Math.cos(pt), sp = Math.sin(pt); let T = [sy * cp, sp, cy * cp], U = [-sy * sp, cp, -cy * sp], S = [cy, 0, -sy]; const c = Math.cos(bk), s = Math.sin(bk);
      const S2 = S.map((v, i) => v * c - U[i] * s), U2 = U.map((v, i) => v * c + S[i] * s); q.push({ p: [x, y, z], T, S: S2, U: U2, S0: S, k, bk, fl }); };
    const trap = (u, e) => { const n = 1 / (1 - e); return n * (u < e ? smooth(0, 1, u / e) : u > 1 - e ? smooth(0, 1, (1 - u) / e) : 1); };
    for (const [tipo, a, b = 0, c = 0, d] of seq) {
      const s0 = q.length * DS; this.marcas.push({ tipo, s: s0 });
      if (tipo === 'reta') { const n = Math.round(a / DS); for (let i = 0; i < n; i++) { const u = (i + .5) / n, pt = Math.atan(b / a * 6 * u * (1 - u)); por(yaw, pt, 0, 0, 0); x += Math.sin(yaw) * Math.cos(pt) * DS; z += Math.cos(yaw) * Math.cos(pt) * DS; y += Math.sin(pt) * DS; } }
      else if (tipo === 'curva') { const L = Math.abs(a) * rad * b, n = Math.max(6, Math.round(L / DS)), g = d ?? Math.min(26, 900 / b); for (let i = 0; i < n; i++) { const u = (i + .5) / n, t = trap(u, .28), k = Math.sign(a) * t / b, pt = Math.atan(c / L * 6 * u * (1 - u)); por(yaw, pt, Math.sign(a) * g * rad * Math.min(1, t), k, 0); yaw += k * DS; x += Math.sin(yaw) * Math.cos(pt) * DS; z += Math.cos(yaw) * Math.cos(pt) * DS; y += Math.sin(pt) * DS; } }
      else if (tipo === 'loop') { const L = 2 * Math.PI * a, n = Math.round(L / DS); let p = 0; const lado = b || 15, cy = Math.cos(yaw), sy = Math.sin(yaw); for (let i = 0; i < n; i++) { const u = (i + .5) / n; por(yaw, p, 0, 0, 1); p += 2 * Math.PI * trap(u, .16) / n; const dl = lado * (smooth(0, 1, (i + 1) / n) - smooth(0, 1, i / n)); x += Math.sin(yaw) * Math.cos(p) * DS + cy * dl; z += Math.cos(yaw) * Math.cos(p) * DS - sy * dl; y += Math.sin(p) * DS; } }
      else if (tipo === 'onda') { const n = Math.round(a / DS), v = c || 1; for (let i = 0; i < n; i++) { const u = (i + .5) / n, pt = Math.atan(b * Math.PI * v / a * Math.sin(2 * Math.PI * v * u) * smooth(0, .12, u) * smooth(1, .88, u)); por(yaw, pt, 0, 0, 0); x += Math.sin(yaw) * Math.cos(pt) * DS; z += Math.cos(yaw) * Math.cos(pt) * DS; y += Math.sin(pt) * DS; } } // lombadas suaves
      else if (tipo === 'parafuso') { const n = Math.round(a / DS), v = b || 1; for (let i = 0; i < n; i++) { const u = (i + .5) / n; por(yaw, 0, 2 * Math.PI * v * smooth(0, 1, u), 0, 2); x += Math.sin(yaw) * DS; z += Math.cos(yaw) * DS; } }
    }
    // alisa a subida e recalcula tangentes a partir das posições
    for (let i = 0; i < q.length; i++) { const a = q[Math.max(0, i - 1)].p, b = q[Math.min(q.length - 1, i + 1)].p, t = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(), u = new THREE.Vector3(...q[i].U), s = new THREE.Vector3().crossVectors(u, t).normalize(); u.crossVectors(t, s); q[i].T = t.toArray(); q[i].S = s.toArray(); q[i].U = u.toArray(); }
    // curvatura no plano da pista (kg) e para dentro do piso (kU), usadas pela física
    const m = q.length, kg = [], ku = []; for (let i = 0; i < m; i++) { const a = q[Math.max(0, i - 2)].T, b = q[Math.min(m - 1, i + 2)].T, e = (Math.min(m - 1, i + 2) - Math.max(0, i - 2)) * DS, c = [0, 1, 2].map(t => (b[t] - a[t]) / e), z = q[i]; kg[i] = c[0] * z.S[0] + c[1] * z.S[1] + c[2] * z.S[2]; ku[i] = c[0] * z.U[0] + c[1] * z.U[1] + c[2] * z.U[2]; } for (let i = 0; i < m; i++) { let a = 0, b = 0, n = 0; for (let j = Math.max(0, i - 3); j <= Math.min(m - 1, i + 3); j++) { a += kg[j]; b += ku[j]; n++; } q[i].kg = a / n; q[i].kU = b / n; }
    this.N = q.length; this.L = (q.length - 1) * DS;
  }
  // referencial em s: grava posição e eixos; extrapola antes do início e depois do fim
  em(s, o) {
    const f = clamp(s / DS, 0, this.N - 1.001), i = Math.floor(f), t = f - i, a = this.q[i], b = this.q[i + 1];
    for (const k of ['p', 'T', 'S', 'U']) o[k].set(lerp(a[k][0], b[k][0], t), lerp(a[k][1], b[k][1], t), lerp(a[k][2], b[k][2], t));
    o.T.normalize(); o.S.normalize(); o.U.normalize(); o.k = lerp(a.k, b.k, t); o.fl = a.fl; o.i = i; const e = s - f * DS; if (Math.abs(e) > .01) o.p.addScaledVector(o.T, e); return o;
  }
  static quadro() { return { p: new THREE.Vector3(), T: new THREE.Vector3(), S: new THREE.Vector3(), U: new THREE.Vector3(), k: 0, fl: 0, i: 0 }; }
  matriz(s, lat = 0, alt = 0, m = new THREE.Matrix4(), { reto = false, esc = 1, gira = 0 } = {}) { // base x=S, y=U, z=T (reto: y sempre vertical)
    const o = this.em(s, this._o ??= Trilho.quadro()), p = o.p.clone().addScaledVector(o.S, lat).addScaledVector(o.U, alt); let S = o.S.clone(), U = o.U.clone(), T = o.T.clone();
    if (reto) { T.y = 0; T.normalize(); U.set(0, 1, 0); S.crossVectors(U, T); } m.makeBasis(S, U, T).setPosition(p); if (gira) m.multiply(new THREE.Matrix4().makeRotationY(gira)); if (esc !== 1) m.scale(new THREE.Vector3().setScalar(esc)); return m;
  }
  // Fita: perfil [[lat, alt], ...] extrudado ao longo da pista. uv = (s, lat acumulado); on(s) liga e desliga trechos
  fita(perfil, { de = 0, ate = this.L, passo = 1, on = null, fecha = false, fn = null } = {}) {
    const P = [], U = [], I = [], m = perfil.length, i0 = Math.floor(de / DS), i1 = Math.min(this.N - 1, Math.ceil(ate / DS)); const v = [0]; for (let j = 1; j < m; j++) v[j] = v[j - 1] + Math.hypot(perfil[j][0] - perfil[j - 1][0], perfil[j][1] - perfil[j - 1][1]);
    let n = 0; for (let i = i0; i <= i1; i += passo, n++) { const q = this.q[i]; perfil.forEach(([a, b], j) => { if (fn) [a, b] = fn(a, b, i * DS, j); P.push(q.p[0] + q.S[0] * a + q.U[0] * b, q.p[1] + q.S[1] * a + q.U[1] * b, q.p[2] + q.S[2] * a + q.U[2] * b); U.push(i * DS, fn ? v[j] : perfil[j][0] + (Math.abs(b) > .3 ? b : 0)); }); }
    const LN = []; for (let i = 0; i < n - 1; i++) { LN[i] = I.length; if (on && !on((i0 + i * passo) * DS)) continue; for (let j = 0; j < m - 1; j++) { const o = i * m + j, e = o + m; I.push(o, e, o + 1, e, e + 1, o + 1); } } LN[n - 1] = I.length;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals();
    // pedaços de ~360 m que dividem os mesmos vértices: a placa de vídeo só desenha os que aparecem
    const pas = Math.max(1, Math.round(360 / (DS * passo))), pt = g.userData.partes = [], v3 = new THREE.Vector3(); for (let i = 0; i < n - 1; i += pas) { const f = Math.min(n - 1, i + pas), k = I.slice(LN[i], LN[f]); if (!k.length) continue; const q = new THREE.BufferGeometry(); for (const c of ['position', 'normal', 'uv']) q.setAttribute(c, g.attributes[c]); q.setIndex(k); const b = new THREE.Box3(); for (let c = i * m * 3; c < (f + 1) * m * 3; c += 3) b.expandByPoint(v3.set(P[c], P[c + 1], P[c + 2])); q.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); pt.push(q); } return g;
  }
}

// ---------- ruído ----------
const H = (x, y) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967295; };
export const ruido = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return lerp(lerp(H(i, j), H(i + 1, j), u), lerp(H(i, j + 1), H(i + 1, j + 1), u), v); };
export const fbm = (x, y, o = 4) => { let f = 0, a = .5, n = 0; for (let i = 0; i < o; i++) { f += a * ruido(x, y); n += a; a *= .5; x = x * 2.03 + 11.7; y = y * 2.03 - 5.3; } return f / n; };
export const crista = (x, y, o = 4) => { let f = 0, a = .5, n = 0, w = 1; for (let i = 0; i < o; i++) { let r = 1 - Math.abs(ruido(x, y) * 2 - 1); r *= r; f += a * r * w; w = clamp(r * 1.6); n += a; a *= .5; x = x * 2.07 + 3.1; y = y * 2.07 + 9.2; } return f / n; };
export const sorte = (s = 7) => () => (s = (s * 16807) % 2147483647) / 2147483647;

// ---------- terreno em ladrilhos: só existe perto da pista, fino junto dela e mais largo ao longe ----------
export class Terreno {
  constructor(tr, { cel = 5.5, margem = 210, altura, folga = null, meia = 7, faixa = 26 }) {
    this.cel = cel; const B = 32, T = this.T = B * cel, hd = T * .7072, alc = margem + 90, Q = tr.q, M = this.M = new Map(), chave = (i, j) => i * 4096 + j + 8388608; const perto = new Map();
    for (let k = 0; k < Q.length; k += 8) { const p = Q[k].p, i0 = Math.floor((p[0] - alc) / T), i1 = Math.floor((p[0] + alc) / T), j0 = Math.floor((p[2] - alc) / T), j1 = Math.floor((p[2] + alc) / T); for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const d = Math.hypot(p[0] - (i + .5) * T, p[2] - (j + .5) * T); if (d > alc + hd * .6) continue; const c = chave(i, j), o = perto.get(c); if (!o) perto.set(c, { i, j, d }); else if (d < o.d) o.d = d; } }
    this.chave = chave; this.lad = []; for (const { i, j, d } of perto.values()) { const fino = d < 100 + hd, n = fino ? B : B / 2, e = T / n, m = n + 3, x0 = i * T - e, z0 = j * T - e, C = []; const R = d + 2 * hd + 6, p = fino ? 1 : 3; for (let k = 0; k < Q.length; k += p) { const a = Q[k].p; if (Math.abs(a[0] - (i + .5) * T) < R && Math.hypot(a[0] - (i + .5) * T, a[2] - (j + .5) * T) < R) C.push(k); }
      const H = new Float32Array(m * m), D = new Float32Array(m * m), S = new Float32Array(m * m), LT = new Float32Array(m * m); for (let b = 0, c = 0; b < m; b++) for (let a = 0; a < m; a++, c++) { const X = x0 + a * e, Z = z0 + b * e; let bd = 1e12, bk = C[0], mn = 1e9; for (const k of C) { const q = Q[k], dx = X - q.p[0], dz = Z - q.p[2], w = dx * dx + dz * dz; if (w < bd) { bd = w; bk = k; } if (w < 320) mn = Math.min(mn, q.p[1] - Math.abs(Math.sin(q.bk)) * (q.fl === 2 ? 0 : meia)); }
        const q = Q[bk], dx = X - q.p[0], dz = Z - q.p[2], dd = Math.sqrt(bd), lat = dx * q.S0[0] + dz * q.S0[2], s = bk * DS + clamp(dx * q.T[0] + dz * q.T[2], -4, 4); const by = q.p[1] - Math.sin(q.fl === 2 ? 0 : q.bk) * clamp(lat, -meia - 3, meia + 3); let h = altura({ x: X, z: Z, d: dd, lat, y: q.p[1], s });
        if (folga === null) h = lerp(by - .55, h, smooth(meia + 1.5, meia + faixa, dd)); else if (dd < meia + 22) h = Math.min(h, Math.min(mn, q.p[1]) - folga); if (mn < 1e8) h = Math.min(h, mn - .45); H[c] = h; D[c] = dd; S[c] = s; LT[c] = lat; }
      const o = { i, j, d, n, e, m, x0, z0, H, D, S, LT }; M.set(chave(i, j), o); this.lad.push(o); }
  }
  _b(A, x, z, vazio) { const o = this.M.get(this.chave(Math.floor(x / this.T), Math.floor(z / this.T))); if (!o) return vazio; const f = (x - o.x0) / o.e, g = (z - o.z0) / o.e, i = Math.floor(f), j = Math.floor(g), u = f - i, v = g - j, c = j * o.m + i, a = o[A]; return lerp(lerp(a[c], a[c + 1], u), lerp(a[c + o.m], a[c + o.m + 1], u), v); }
  em(x, z) { return this._b('H', x, z, -50); } dist(x, z) { return this._b('D', x, z, 999); }
  malhas() { return this.lad.map(o => { const { n, m, e, x0, z0, H, S, LT } = o, P = [], N = [], U = [], I = [], w = n + 1; const pt = (a, b, cai) => { const c = b * m + a; P.push(x0 + a * e, H[c] - cai, z0 + b * e); const gx = (H[c + 1] - H[c - 1]) / (2 * e), gz = (H[c + m] - H[c - m]) / (2 * e), l = Math.hypot(gx, 1, gz); N.push(-gx / l, 1 / l, -gz / l); U.push(S[c], LT[c]); return P.length / 3 - 1; };
      for (let b = 1; b <= w; b++) for (let a = 1; a <= w; a++) pt(a, b, 0); for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) { const q = b * w + a, f = q + w; I.push(q, f, q + 1, f, f + 1, q + 1); }
      for (const [ax, inv] of [[0, 0], [1, 1], [2, 1], [3, 0]]) { let ant = -1, tp = -1; for (let k = 0; k <= n; k++) { const a = ax === 0 ? 0 : ax === 1 ? n : k, b = ax === 2 ? 0 : ax === 3 ? n : k, t = b * w + a, v = pt(a + 1, b + 1, 7); if (ant >= 0) { if (inv ^ (ax > 1)) I.push(tp, ant, t, ant, v, t); else I.push(tp, t, ant, ant, t, v); } ant = v; tp = t; } } // saia que esconde frestas entre ladrilhos
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeBoundingSphere(); return g; }); }
}
