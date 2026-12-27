// fisica.js: carro com deslizamento de pneu (curva de Pacejka simplificada), círculo de aderência e pressão aerodinâmica,
// linha ideal da pista e tempo mínimo teórico (usado para garantir a duração das corridas).
import { clamp, lerp, smooth } from '../geo.js';
export const F = { g: 9.81, mu: 1.70, ka: .0024, pot: 940, arr: .00121, arrAsa: .00104, tracao: 13.5, freio: 1.0, lf: 1.80, lr: 1.60, iz: 1.75, B: 15, C: 1.5, larg: 1.02, vLoop: 44 };
const L = F.lf + F.lr, curva = a => Math.sin(F.C * Math.atan(F.B * a));
// Níveis: nenhum deles vira o volante nem freia pelo jogador. Mudam só a estabilidade do carro e as dicas na tela.
export const AJUDA = {
  iniciante: { nome: 'Iniciante', estab: 1, linha: true, pico: .070, raspao: .7 },
  esportivo: { nome: 'Esportivo', estab: .70, linha: true, pico: .080, raspao: .85 },
  realista: { nome: 'Realista', estab: .28, linha: false, pico: .100, raspao: 1 } };

// O que há dos lados: até onde o canto do carro vai em cada lado, se existe acostamento e quais objetos são duros
export const LADOS = { canal: .12, mureta: 1.28, campo: 8.4 };
export const beira = (meia, { esq = LADOS.canal, dir = LADOS.canal, aberta = false, solidos = null } = {}) => { const f = v => typeof v === 'function' ? v : () => v, a = f(esq), b = f(dir); return { meia, aberta, solidos, lim: (s, L) => meia + (L > 0 ? a(s) : b(s)) }; };

// aceleração normal (peso + curvatura vertical + ar) por unidade de massa
const normal = (q, v) => Math.max(3, F.g * q.U[1] + v * v * (q.kU + F.ka));

export function linhaIdeal(tr, meia, mu = F.mu, folga = 1.0, grip = null) { // grip(s): trechos que seguram menos, como o lago
  const M = i => grip ? mu * grip(i * 2) : mu; const n = tr.N, d = new Float32Array(n), w = meia - folga, Q = tr.q; // caminho de menor curvatura, do grosso ao fino
  for (const p of [24, 12, 6, 3, 1]) { const it = p > 1 ? 260 : 40, idx = []; for (let i = 0; i < n; i += p) idx.push(i); const m = idx.length, P = (j, o) => { const q = Q[idx[j]], e = d[idx[j]]; o[0] = q.p[0] + q.S[0] * e; o[1] = q.p[1] + q.S[1] * e; o[2] = q.p[2] + q.S[2] * e; return o; }, a = [0, 0, 0], b = [0, 0, 0], c = [0, 0, 0], e = [0, 0, 0];
    for (let k = 0; k < it; k++) for (let j = 2; j < m - 2; j++) { const q = Q[idx[j]]; P(j - 2, a); P(j - 1, b); P(j + 1, c); P(j + 2, e); let x = 0; for (let t = 0; t < 3; t++) x += ((-a[t] + 4 * b[t] + 4 * c[t] - e[t]) / 6 - q.p[t]) * q.S[t]; const i = idx[j]; d[i] = clamp(d[i] + 1.35 * (x - d[i]), -w, w); }
    if (p > 1) for (let j = 0; j < m - 1; j++) for (let i = idx[j] + 1; i < idx[j + 1]; i++) d[i] = lerp(d[idx[j]], d[idx[j + 1]], (i - idx[j]) / p); for (let i = idx[m - 1] + 1; i < n; i++) d[i] = d[idx[m - 1]]; }
  // curvatura da linha e velocidade máxima em cada ponto
  const X = i => { const q = Q[i]; return [q.p[0] + q.S[0] * d[i], q.p[1] + q.S[1] * d[i], q.p[2] + q.S[2] * d[i]]; }, vm = new Float32Array(n).fill(97), ds = new Float32Array(n).fill(2), kS = new Float32Array(n), kU = new Float32Array(n);
  for (let i = 3; i < n - 3; i++) { const a = X(i - 3), b = X(i), c = X(i + 3), h1 = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), h2 = Math.hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2]), k = [0, 1, 2].map(t => 2 * ((c[t] - b[t]) / h2 - (b[t] - a[t]) / h1) / (h1 + h2)), q = Q[i]; kS[i] = k[0] * q.S[0] + k[1] * q.S[1] + k[2] * q.S[2]; kU[i] = k[0] * q.U[0] + k[1] * q.U[1] + k[2] * q.U[2]; ds[i] = (h1 + h2) / 6; }
  const N = (i, v) => Math.max(3, F.g * Q[i].U[1] + v * v * (Q[i].kU + F.ka)), lat = (i, v) => Math.abs(v * v * kS[i] + F.g * Q[i].S[1]); for (let i = 0; i < n; i++) { let v = 97; while (v > 12 && lat(i, v) > M(i) * N(i, v)) v -= .5; vm[i] = Q[i].fl === 1 ? Math.max(v, F.vLoop) : v; }
  const v = Float32Array.from(vm); for (let i = n - 2; i >= 0; i--) { const u = v[i + 1], r = Math.sqrt(Math.max(0, (M(i) * N(i, u)) ** 2 - lat(i, u) ** 2)), a = r + F.arr * u * u + F.g * Q[i].T[1]; v[i] = Math.min(v[i], Math.sqrt(u * u + 2 * Math.max(a, 1) * ds[i])); }
  const alvo = Float32Array.from(v); v[0] = Math.min(v[0], 6); let t = 0; for (let i = 1; i < n; i++) { const u = v[i - 1], r = Math.sqrt(Math.max(0, (M(i) * N(i, u)) ** 2 - lat(i, u) ** 2)), a = Math.min(F.pot / Math.max(u, 8), F.tracao, r) - F.arrAsa * u * u - F.g * Q[i].T[1]; v[i] = Math.min(v[i], Math.sqrt(Math.max(9, u * u + 2 * a * ds[i]))); if (i * 2 > 44 && i * 2 < tr.L - 26) t += ds[i] / Math.max(1, (v[i] + u) / 2); }
  return { d, alvo, v, mu, k: kS, tempo: t };
}

const NARIZ = 2.55, RABO = -2.35, LADO = .97; // caixa do carro, medida a partir do centro de massa
export class Carro {
  constructor() { this.zerar(); }
  zerar(s = 34, d = 0) { Object.assign(this, { s, d, psi: 0, vx: 0, vy: 0, r: 0, del: 0, dir: 0, ax: 0, ay: 0, bat: 0, raspa: 0, preso: 0, cola: 0, fora: 0, re: false, parado: 0, desl: 0, trava: 0 }); }
  passo(h, tr, B, { gas, freio, dir }, aj, muP, asa) {
    const q = tr.q[clamp(Math.round(this.s / 2), 0, tr.N - 1)], { lf, lr, g } = F; let { s, d, psi, vx, vy, r } = this; const v = Math.max(vx, 0), an = normal(q, v), cp = Math.cos(psi), sp = Math.sin(psi);
    // chão embaixo de cada roda: fora do asfalto o pneu segura menos e a terra segura o carro
    let ff = 0, ft = 0; if (B.aberta) { const e = (B.piso ? B.piso(s) : B.meia) + .1; for (const y of [.8, -.8]) { if (Math.abs(d + lf * sp + y * cp) > e) ff += .5; if (Math.abs(d - lr * sp + y * cp) > e) ft += .5; } } const fora = this.fora = (ff + ft) / 2, fundo = Math.max(0, Math.abs(d) - (B.piso ? B.piso(s) : B.meia) - 1.5), muF = muP * (1 - .52 * ff), mu = muP * (1 - .52 * ft), ayMax = Math.min(muF, mu) * an;
    // encostado na mureta sem virar para o outro lado: o motor não empurra o carro pela curva
    if (this.preso) { if (this.dir * this.preso < -.12 || this.re || q.fl === 1) this.preso = 0; else gas = 0; } gas *= 1 - .9 * clamp((this.raspa - 2) / 5);
    if (!this.re && freio > .3 && vx < .5 && !gas) { this.parado += h; if (this.parado > .18) this.re = true; } else this.parado = 0; if (this.re && (gas > .1 && vx > -.4 || freio < .1 && vx > -.05)) { this.re = false; vx = Math.max(vx, 0); }
    this.dir += clamp(dir - this.dir, -h * (Math.abs(dir) > Math.abs(this.dir) ? 5.2 : 9), h * (Math.abs(dir) > Math.abs(this.dir) ? 5.2 : 9));
    // o volante vira menos em alta: o limite acompanha a aderência disponível
    const lim = Math.min(.36, L * ayMax / Math.max(v * v, 30) + aj.pico), ar = Math.atan2(vy - lr * r, Math.max(v, 3)), solto = Math.max(0, Math.abs(ar) - .085); if (solto > 0) gas *= 1 - .75 * aj.estab * clamp(solto * 9); // controle de tração
    this.del += clamp(this.dir * lim - this.del, -h * 3.2, h * 3.2); const de = this.del, af = Math.atan2(vy + lf * r, Math.max(v, 3)) - de; let X = 0;
    if (this.re) { vx += (-5.5 * freio + 14 * gas) * h; if (freio < .1 && !gas) vx = Math.min(0, vx + 6 * h); vx = clamp(vx, -8, 0); r = vx * Math.tan(de) / L; vy = r * lr * .5; this.ax *= 1 - h * 6; this.ay *= 1 - h * 6; this.patina = false; }
    else {
      const tf = clamp(this.ax / g, -4, 2) * .022, Nf = an * (.47 - tf), Nr = an * (.53 + tf), Mf = muF * Nf, Mr = mu * 1.07 * Nr; let Yf = -Mf * curva(af), Yr = -Mr * curva(ar);
      const br = freio * Math.min(muF, mu) * an * F.freio * clamp(v / 2), Bf = Math.min(br * .56, Mf * .97), Br = Math.min(br * .44, Mr * .93); let tr_ = gas * Math.min(F.pot / Math.max(v, 8), F.tracao); const sobra = Math.sqrt(Math.max(0, Mr * Mr - Yr * Yr)); this.patina = tr_ > sobra * 1.02; tr_ = Math.min(tr_, lerp(Mr, sobra, .35 + .65 * aj.estab));
      Yf *= Math.sqrt(Math.max(.08, 1 - (Bf / Mf) ** 2)); Yr *= Math.sqrt(Math.max(.08, 1 - (Math.max(Br, tr_) / Mr) ** 2)); const gx = -g * (q.T[1] * cp + q.S[1] * sp), gy = -g * (q.S[1] * cp - q.T[1] * sp);
      X = tr_ - Bf - Br - (asa ? F.arrAsa : F.arr) * v * v - (gas ? 0 : 2.2 * clamp(v / 3)) - Yf * Math.sin(de) + (v < 1 && !gas ? 0 : gx) - fora * (1.2 + .075 * v + fundo * (.8 + .10 * v)) * clamp(v / 2); if (q.fl === 1 && v < F.vLoop) X += (F.vLoop - v) * 4; const Y = Yf * Math.cos(de) + Yr + (v < 1 && !gas ? 0 : gy);
      const nvx = Math.max(0, vx + (X + r * vy) * h); let nvy = vy + (Y - r * vx) * h, nr = r + (lf * Yf * Math.cos(de) - lr * Yr) / F.iz * h; nr -= (nr - v * Math.tan(clamp(de, -.2, .2)) / L * .6) * h * 2.2 * aj.estab;
      const k = smooth(3, 9, v), rk = v * Math.tan(de) / L; nr = lerp(rk, nr, k); nvy = lerp(rk * lr * .5, nvy, k); this.ax += (X - this.ax) * h * 12; this.ay += (Y - gy - this.ay) * h * 12; vx = nvx; vy = nvy; r = nr; }
    let vs = vx * cp - vy * sp, vd = vx * sp + vy * cp; const sd = vs / Math.max(.4, 1 - d * q.kg); s += sd * h; d += vd * h; psi += (r - q.kg * sd) * h; psi = clamp(psi, -3.1, 3.1);
    // batidas: cada canto do carro contra a borda, e a caixa do carro contra objetos duros. O choque tira velocidade e gira o carro de acordo com o ponto atingido
    this.bat = Math.max(0, this.bat - h * 3); this.raspa = Math.max(0, this.raspa - h * 5); this.cola = Math.max(0, this.cola - h * .5); const c = Math.cos(psi), z = Math.sin(psi); let bateu = false;
    const choque = (ns, nd, as, ad, L2) => { const un = (vs - r * ad) * ns + (vd + r * as) * nd; if (un <= 0) return; const fofo = B.macio && L2 ? 1 : 0, foge = L2 && this.dir * L2 < -.12, bra = (as * nd - ad * ns) * .55, j = un * 1.12 / (1 + bra * bra / F.iz), ut = -vs * nd + vd * ns, at = Math.min(Math.abs(ut), (fofo ? .16 : foge ? .30 : .75) * j) * Math.sign(ut); vs -= j * ns - at * nd; vd -= j * nd + at * ns; r -= j * bra / F.iz * (fofo ? .45 : 1); bateu = true; this.bat = Math.max(this.bat, clamp(un / (fofo ? 16 : 7) + .08)); this.raspa = Math.min(12, this.raspa + un); vs *= 1 - Math.min(.3, un * (fofo ? .010 : .020) * aj.raspao); if (L2 && !foge && !fofo && q.fl !== 1 && !this.re) { this.cola += .006 + un * .05; if (this.cola > .5) this.preso = L2; } };
    for (const L2 of [1, -1]) { const li = B.lim(s, L2); let pi = -1e9, as = 0, ad = 0; for (const x of [NARIZ, RABO]) for (const y of [LADO, -LADO]) { const e = x * z + y * c; if (e * L2 > pi) { pi = e * L2; as = x * c - y * z; ad = e; } } const pen = d * L2 + pi - li; if (pen > 0) { d -= L2 * pen; if (!this.re && v < 9 && this.dir * L2 < -.12) { const g2 = Math.max(0, vd * L2) + .5 * clamp(v); if (psi * L2 > -.05) psi -= L2 * h * g2 / Math.max(1.4, Math.abs(as)); vx *= 1 - h * .8; vy *= 1 - h * 6; } else choque(0, L2, as, ad, L2); } } // devagar e virando para fora, o bico desliza na mureta e o carro sai
    if (B.solidos && Math.abs(d) > B.meia - 1.5) for (let b = Math.floor(s / 8) - 1; b <= Math.floor(s / 8) + 1; b++) for (const o of B.solidos.get(b) || []) { const x = (o.s - s) * (1 - d * q.kg), y = o.d - d, u = x * c + y * z, w = -x * z + y * c, cu = clamp(u, RABO, NARIZ), cw = clamp(w, -LADO, LADO); let eu = u - cu, ew = w - cw, D = Math.hypot(eu, ew); if (D >= o.r) continue; if (D < .01) { eu = u; ew = w; D = Math.hypot(u, w) || 1; } const nu = eu / D, nw = ew / D, ns = nu * c - nw * z, nd = nu * z + nw * c, pen = Math.min(o.r - Math.hypot(u - cu, w - cw), .25); s -= ns * pen; d -= nd * pen; choque(ns, nd, cu * c - cw * z, cu * z + cw * c, 0); }
    if (bateu) { vx = vs * c + vd * z; vy = -vs * z + vd * c; if (!this.re) vx = Math.max(vx, -1.5); vy = clamp(vy, -9, 9); r = clamp(r, -3, 3); } if (this.preso) { vx *= 1 - h * 2.2; vy *= 1 - h * 4; r *= 1 - h * 4; }
    this.desl = this.re ? 0 : Math.max(Math.abs(af) - .075, Math.abs(ar) - .075, 0) * clamp(v / 10); this.trava = freio > .5 && v > 8 ? clamp(freio) : 0; Object.assign(this, { s, d, psi, vx, vy, r }); if (!isFinite(s + d + psi + vx + vy + r)) this.zerar(Math.max(34, this._s || 34)); else this._s = s; }
}
// piloto automático: segue a linha ideal somando a curvatura dela ao erro de posição e de direção (testes e demonstração)
export function pilotar(c, tr, ideal, mu, folga = .97) {
  const v = Math.max(c.vx, 4), n = tr.N - 1, I = s => clamp(Math.round(s / 2), 0, n), i = I(c.s + v * .06), j = I(c.s + v * .10), q0 = tr.q[I(c.s)], D = ideal.d; const pl = (D[Math.min(n, i + 2)] - D[Math.max(0, i - 2)]) / 8, a = 7 + v * .30, e = D[I(c.s)] - c.d, h = pl - (c.psi + Math.atan2(c.vy, v)); let kk = 0; for (let u = -1; u <= 1; u++) kk += ideal.k[clamp(i + u, 0, n)] / 3;
  const kap = kk + 2 * e / (a * a) + 1.9 * h / a - (c.r / v - kk) * .25, an = normal(q0, v), lim = Math.min(.34, L * mu * an / Math.max(v * v, 30) + .1), ar = Math.atan2(c.vy - F.lr * c.r, v), vt = ideal.alvo[j] * Math.sqrt(mu / ideal.mu) * folga;
  // de frente para uma árvore ou pedra: dá ré por um instante e contorna
  if (c.trv < 0) { c.trv++; return { dir: Math.sign(c.d) || 1, gas: 0, freio: 1 }; } c.trv = Math.abs(c.vx) < .6 ? (c.trv || 0) + 1 : 0; if (c.trv > 45) c.trv = -60;
  // preso ou atravessado: vira para o meio da pista; se o bico estiver muito enfiado, dá ré
  if (c.vx < 5 && (c.re || c.preso || Math.abs(c.psi) > .5)) { const lado = Math.sign(c.psi) || c.preso || 1; if (c.re ? Math.abs(c.psi) > .12 : Math.abs(c.psi) > .6) return { dir: lado, gas: 0, freio: 1 }; return { dir: -(c.preso || lado), gas: .8, freio: 0 }; }
  return { dir: clamp((kap * L * 1.05 + (Math.abs(ar) > .1 ? ar * .6 : 0)) / lim, -1, 1), gas: v < vt ? clamp((vt - v) / 2) : 0, freio: v > vt + .5 ? clamp((v - vt) / 4) : 0 }; }
