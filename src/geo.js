// geo.js: ferramentas de modelagem paramétrica (malhas por seção, aerofólios, varreduras)
import * as THREE from 'three';

export const lerp = (a, b, t) => a + (b - a) * t;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

// Interpolação monotônica (PCHIP): curvas suaves sem "barriga" entre as estações
export function pchip(xs, ys) {
  const s = xs[1] < xs[0] ? -1 : 1;
  const X = xs.map(v => v * s), n = X.length, h = [], d = [], m = [];
  for (let i = 0; i < n - 1; i++) { h[i] = X[i + 1] - X[i]; d[i] = (ys[i + 1] - ys[i]) / h[i]; }
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) {
    if (d[i - 1] * d[i] <= 0) m[i] = 0;
    else { const a = 2 * h[i] + h[i - 1], b = h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i]); }
  }
  return x => {
    x *= s;
    if (x <= X[0]) return ys[0];
    if (x >= X[n - 1]) return ys[n - 1];
    let i = 0; while (x > X[i + 1]) i++;
    const t = (x - X[i]) / h[i], t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (3 * t2 - 2 * t3) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1];
  };
}
// Tabela de estações: [[z, a, b, c...], ...] -> z => [a, b, c...]
export function stations(rows) {
  const z = rows.map(r => r[0]);
  const f = rows[0].slice(1).map((_, k) => pchip(z, rows.map(r => r[k + 1])));
  return x => f.map(g => g(x));
}

// Malha em grade (nu x nv) a partir de fn(u, v) -> [x, y, z, (U, V)]
export function grid(nu, nv, fn, { wrapU = false, wrapV = false, flip = false } = {}) {
  const N = (nu + 1) * (nv + 1), P = new Float32Array(N * 3), UV = new Float32Array(N * 2), Nn = new Float32Array(N * 3);
  let hasUV = false;
  for (let i = 0, k = 0; i <= nu; i++) for (let j = 0; j <= nv; j++, k++) {
    const p = fn(i / nu, j / nv, i, j);
    P[k * 3] = p[0]; P[k * 3 + 1] = p[1]; P[k * 3 + 2] = p[2];
    if (p.length > 3) { UV[k * 2] = p[3]; UV[k * 2 + 1] = p[4]; hasUV = true; }
  }
  const idx = [], id = (i, j) => i * (nv + 1) + j;
  const area = (a, b, c) => {
    const ax = P[b * 3] - P[a * 3], ay = P[b * 3 + 1] - P[a * 3 + 1], az = P[b * 3 + 2] - P[a * 3 + 2];
    const bx = P[c * 3] - P[a * 3], by = P[c * 3 + 1] - P[a * 3 + 1], bz = P[c * 3 + 2] - P[a * 3 + 2];
    const n = [ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx];
    return n;
  };
  const tri = (a, b, c) => {
    if (flip) [b, c] = [c, b];
    const n = area(a, b, c);
    if (n[0] * n[0] + n[1] * n[1] + n[2] * n[2] < 1e-18) return;
    idx.push(a, b, c);
    for (const q of [a, b, c]) { Nn[q * 3] += n[0]; Nn[q * 3 + 1] += n[1]; Nn[q * 3 + 2] += n[2]; }
  };
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {
    const a = id(i, j), b = id(i + 1, j), c = id(i + 1, j + 1), d = id(i, j + 1);
    tri(a, b, d); tri(b, c, d);
  }
  // Solda normais: emendas e pontos coincidentes nas bordas
  const weld = (a, b) => { for (let k = 0; k < 3; k++) Nn[a * 3 + k] = Nn[b * 3 + k] = Nn[a * 3 + k] + Nn[b * 3 + k]; };
  if (wrapV) for (let i = 0; i <= nu; i++) weld(id(i, 0), id(i, nv));
  if (wrapU) for (let j = 0; j <= nv; j++) weld(id(0, j), id(nu, j));
  const pole = (i) => { // linha degenerada em um ponto
    const a = id(i, 0), b = id(i, nv >> 1), c = id(i, Math.floor(nv / 4));
    const same = (p, q) => Math.abs(P[p * 3] - P[q * 3]) + Math.abs(P[p * 3 + 1] - P[q * 3 + 1]) + Math.abs(P[p * 3 + 2] - P[q * 3 + 2]) < 1e-6;
    if (!same(a, b) || !same(a, c)) return;
    const s = [0, 0, 0];
    for (let j = 0; j <= nv; j++) for (let k = 0; k < 3; k++) s[k] += Nn[id(i, j) * 3 + k];
    for (let j = 0; j <= nv; j++) for (let k = 0; k < 3; k++) Nn[id(i, j) * 3 + k] = s[k];
  };
  pole(0); pole(nu);
  for (let k = 0; k < N; k++) {
    const l = Math.hypot(Nn[k * 3], Nn[k * 3 + 1], Nn[k * 3 + 2]) || 1;
    Nn[k * 3] /= l; Nn[k * 3 + 1] /= l; Nn[k * 3 + 2] /= l;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(Nn, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(UV, 2));
  g.setIndex(idx);
  g.userData.hasUV = hasUV;
  return g;
}

// Espelha em X (lado direito = lado esquerdo)
export function mirror(g) {
  const m = g.clone(); m.userData = { ...g.userData };
  const p = m.attributes.position.array, n = m.attributes.normal.array, i = m.index.array;
  for (let k = 0; k < p.length; k += 3) { p[k] *= -1; n[k] *= -1; }
  for (let k = 0; k < i.length; k += 3) { const t = i[k + 1]; i[k + 1] = i[k + 2]; i[k + 2] = t; }
  return m;
}

// Perfil de aerofólio (espessura NACA + arqueamento parabólico). s de 0 a 1 dá a volta no perfil.
export function foil(s, t, camber) {
  const a = s * Math.PI * 2, x = 0.5 * (1 + Math.cos(a)); // 1 = bordo de fuga, 0 = bordo de ataque
  const yt = 5 * t * (0.2969 * Math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1015 * x ** 4) + 0.0018;
  const yc = -4 * camber * x * (1 - x);
  return [x, yc + (s < 0.5 ? yt : -yt)];
}
// Asa: at(t) -> {x, z, y, c (corda), a (ângulo em rad), t (espessura), m (arqueamento), roll}
export function wing(ns, np, at, { cap = true } = {}) {
  const extra = cap ? 1 : 0;
  return grid(ns + extra * 2, np, (u, v, i, j) => {
    const k = clamp((i - extra) / ns), q = at(k), s = (i < extra || i > ns + extra) ? 0 : 1;
    let [fx, fy] = foil(v, q.t, q.m);
    if (!s) fy = -4 * q.m * fx * (1 - fx);
    fx *= q.c; fy *= q.c;
    const ca = Math.cos(q.a), sa = Math.sin(q.a);
    const dz = -(fx * ca + fy * sa) , dy = fx * sa + fy * ca, r = q.roll || 0;
    return [q.x - dy * Math.sin(r), q.y + dy * Math.cos(r), q.z + dz];
  }, { wrapV: true, flip: true });
}
export const teOf = q => ({ z: q.z - q.c * Math.cos(q.a), y: q.y + q.c * Math.sin(q.a) });

// Lâmina: superfície média mid(u,v) com espessura th e bordas arredondadas
export function blade(nu, nv, mid, th, axis = [1, 0, 0]) {
  const prof = (i, n) => { const t = i / n; return Math.sqrt(clamp(Math.min(t, 1 - t) * n / 1.0)) >= 1 ? 1 : 0; };
  const mk = s => grid(nu + 2, nv + 2, (_, __, i, j) => {
    const u = clamp((i - 1) / nu), v = clamp((j - 1) / nv), e = prof(i, nu + 2) * prof(j, nv + 2);
    const p = mid(u, v), k = s * th * 0.5 * e;
    return [p[0] + axis[0] * k, p[1] + axis[1] * k, p[2] + axis[2] * k];
  }, { flip: s < 0 });
  return [mk(1), mk(-1)];
}

// Varredura de seção elíptica ao longo de uma curva. r(u) -> [a, b]; ref = direção do eixo "a"
export function sweep(pts, r, { n = 24, m = 12, ref = [0, 0, 1], closed = false, caps = true, power = 2 } = {}) {
  const c = pts.isCurve ? pts : new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)), closed, 'centripetal');
  const R = new THREE.Vector3(...ref), T = new THREE.Vector3(), A = new THREE.Vector3(), B = new THREE.Vector3(), P = new THREE.Vector3();
  const e = caps && !closed ? 2 : 0;
  return grid(n + e * 2, m, (_, v, i) => {
    const u = clamp((i - e) / n), k = e && (i === 0 || i === n + e * 2) ? 0 : e && (i === 1 || i === n + e * 2 - 1) ? 1 : 1;
    c.getPointAt(u, P); c.getTangentAt(u, T);
    B.crossVectors(T, R).normalize(); A.crossVectors(B, T).normalize();
    const [a, b] = r(u), w = v * Math.PI * 2, cs = Math.cos(w), sn = Math.sin(w), q = 2 / power;
    const ca = Math.sign(cs) * Math.abs(cs) ** q * a * k, sb = Math.sign(sn) * Math.abs(sn) ** q * b * k;
    return [P.x + A.x * ca + B.x * sb, P.y + A.y * ca + B.y * sb, P.z + A.z * ca + B.z * sb];
  }, { wrapV: true, wrapU: closed });
}

// Sólido de revolução em torno do eixo X. prof = [[x, r], ...]
export function revolve(prof, seg, { flip = false, uv = null, a0 = 0, a1 = Math.PI * 2 } = {}) {
  const full = Math.abs(a1 - a0 - Math.PI * 2) < 1e-6;
  return grid(prof.length - 1, seg, (u, v, i) => {
    const [x, r] = prof[i], a = lerp(a0, a1, v), p = [x, r * Math.cos(a), r * Math.sin(a)];
    if (uv) p.push(...uv(i, v)); return p;
  }, { wrapV: full, flip });
}
// Arredonda um perfil poligonal [[x,r,raio]...] para revolve
export function fillet(pts, seg = 4) {
  const o = [];
  pts.forEach((p, i) => {
    const r = p[2] || 0, a = pts[i - 1], b = pts[i + 1];
    if (!r || !a || !b) return o.push([p[0], p[1]]);
    const d1 = [a[0] - p[0], a[1] - p[1]], d2 = [b[0] - p[0], b[1] - p[1]], l1 = Math.hypot(...d1), l2 = Math.hypot(...d2);
    const k = Math.min(r, l1 * 0.49, l2 * 0.49), s = [p[0] + d1[0] / l1 * k, p[1] + d1[1] / l1 * k], e = [p[0] + d2[0] / l2 * k, p[1] + d2[1] / l2 * k];
    for (let q = 0; q <= seg; q++) { const t = q / seg, m = 1 - t; o.push([m * m * s[0] + 2 * m * t * p[0] + t * t * e[0], m * m * s[1] + 2 * m * t * p[1] + t * t * e[1]]); }
  });
  return o;
}

// Caixa com cantos arredondados (superelipsoide)
export function rbox(w, h, d, p = 6, n = 16) {
  const f = (x, q) => Math.sign(x) * Math.abs(x) ** (2 / q);
  return grid(n, n * 2, (u, v) => {
    const a = (u - 0.5) * Math.PI, b = v * Math.PI * 2;
    return [w / 2 * f(Math.cos(a), p) * f(Math.cos(b), p), h / 2 * f(Math.sin(a), p), -d / 2 * f(Math.cos(a), p) * f(Math.sin(b), p)];
  }, { wrapV: true });
}
export function xf(g, { t = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1] } = {}) {
  g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(...t), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), new THREE.Vector3(...s)));
  return g;
}

// Garante faces viradas para fora (em relação ao ponto c) ou para a direção dir
export function outward(g, c = null, dir = null) {
  const p = g.attributes.position.array, n = g.attributes.normal.array, ix = g.index.array;
  if (!c && !dir) { c = [0, 0, 0]; for (let k = 0; k < p.length; k++) c[k % 3] += p[k] / (p.length / 3); }
  let s = 0; // integral de superfície de (p-c).n
  for (let k = 0; k < ix.length; k += 3) {
    const a = ix[k] * 3, b = ix[k + 1] * 3, d = ix[k + 2] * 3;
    const ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[d] - p[a], vy = p[d + 1] - p[a + 1], vz = p[d + 2] - p[a + 2];
    const N = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx];
    s += dir ? N[0] * dir[0] + N[1] * dir[1] + N[2] * dir[2] : N[0] * (p[a] - c[0]) + N[1] * (p[a + 1] - c[1]) + N[2] * (p[a + 2] - c[2]);
  }
  if (s < 0) invert(g);
  return g;
}
export function invert(g) {
  const n = g.attributes.normal.array, ix = g.index.array;
  for (let k = 0; k < n.length; k++) n[k] *= -1;
  for (let k = 0; k < ix.length; k += 3) { const t = ix[k + 1]; ix[k + 1] = ix[k + 2]; ix[k + 2] = t; }
  return g;
}
