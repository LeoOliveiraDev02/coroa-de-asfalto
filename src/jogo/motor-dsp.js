// motor-dsp.js: simulador de som de motor, amostra por amostra. Cada cilindro solta um pulso de escape no ângulo certo do virabrequim;
// os pulsos percorrem canos de comprimentos diferentes, batem na ponta do escapamento e voltam. A ordem de explosão é que faz um V8 roncar
// embolado, um V12 cantar e um rotativo gritar. Roda dentro de um AudioWorklet (arquivo sem importações) e também no Node, para os testes.
const TAU = Math.PI * 2;
class Bi { // filtro biquad (transposto)
  constructor() { this.a = this.b = 0; this.p(1, 0, 0, 0, 0); } p(b0, b1, b2, a1, a2) { this.b0 = b0; this.b1 = b1; this.b2 = b2; this.a1 = a1; this.a2 = a2; }
  tipo(t, f, q, g, sr) { f = Math.min(f, sr * .45); const w = TAU * f / sr, c = Math.cos(w), al = Math.sin(w) / (2 * q); if (t === 'pb') { const k = 1 / (1 + al); this.p((1 - c) / 2 * k, (1 - c) * k, (1 - c) / 2 * k, -2 * c * k, (1 - al) * k); } else if (t === 'pa') { const k = 1 / (1 + al); this.p((1 + c) / 2 * k, -(1 + c) * k, (1 + c) / 2 * k, -2 * c * k, (1 - al) * k); } else if (t === 'pf') { const k = 1 / (1 + al); this.p(al * k, 0, -al * k, -2 * c * k, (1 - al) * k); } else { const A = Math.pow(10, g / 40), k = 1 / (1 + al / A); this.p((1 + al * A) * k, -2 * c * k, (1 - al * A) * k, -2 * c * k, (1 - al / A) * k); } return this; }
  x(x) { const y = this.b0 * x + this.a; this.a = this.b1 * x - this.a1 * y + this.b; this.b = this.b2 * x - this.a2 * y; return y; }
}
class Cano { // guia de onda: ida e volta com perda e abafamento na ponta
  constructor(n) { let k = 16; while (k < n + 8) k *= 2; this.d = new Float32Array(k); this.m = k - 1; this.i = 0; this.l = 0; }
  x(x, atraso, r, lp) { const p = this.i - atraso, q = Math.floor(p), f = p - q, s = this.d[q & this.m] * (1 - f) + this.d[(q + 1) & this.m] * f; this.l += (s - this.l) * lp; const y = x + r * this.l; this.d[this.i & this.m] = y; this.i = (this.i + 1) & 0x3fffffff; return y; }
}
export class MotorDSP {
  constructor(sr) { this.sr = sr; this.rnd = 1234567; this.rpm = 0; this.gas = 0; this.f = null; this.vol = 0; }
  r() { this.rnd = (Math.imul(this.rnd, 1664525) + 1013904223) | 0; return this.rnd / 2147483648; }
  por(f) { // f: ficha do som, feita em motores-som.js
    const sr = this.sr, n = f.ang?.length || 0; this.f = f; this.p = 0; this.n = n; this.t = new Float32Array(n).fill(1e9); this.A = new Float32Array(n); this.ant = 0; this.spool = 0; this.fT = 0; this.fB = 0; this.fE = 0; this.fG = 0; this.bov = 0; this.bovT = 0; this.falha = 0; this.pop = 0; this.lim = 0; this.corte = 0; this.ev = 0; this.rpm = f.lenta; this.gas = 0; this.part = 0; this.rnd = f.semente || 1;
    this.h = [0, 1].map(() => new Cano(sr * .02)); this.e = [0, 1].map(() => new Cano(sr * .06)); this.dc = [0, 0]; this.bp = [0, 0]; this.m1 = [new Bi(), new Bi()]; this.m2 = [new Bi(), new Bi()]; this.rad = [0, 0]; this.radx = [0, 0];
    this.nf = new Bi().tipo('pf', f.chiado || 2400, .6, 0, sr); this.adm = new Bi().tipo('pf', f.admF || 340, 1.6, 0, sr); this.adm2 = new Bi().tipo('pf', (f.admF || 340) * 2.7, 2.2, 0, sr); this.mec = new Bi().tipo('pf', 4200, .8, 0, sr); this.bovF = new Bi().tipo('pf', 2600, .7, 0, sr); this.die = new Bi().tipo('pf', 1700, 1.1, 0, sr);
    this.eq = (f.corpo || []).map(([F, q, g]) => new Bi().tipo('pk', F, q, g, sr)); this.eqR = (f.corpo || []).map(([F, q, g]) => new Bi().tipo('pk', F, q, g, sr)); this.pa = new Bi().tipo('pa', f.grave || 32, .7, 0, sr); this.paR = new Bi().tipo('pa', f.grave || 32, .7, 0, sr); this.g0 = 1; this.ctl = 0; this.aL = this.aR = 0; this.kA = 1 - Math.exp(-TAU * (f.ar || 4200) / sr);
    // acerta o volume deste motor sozinho: toca um pedacinho no meio do giro e mede
    if (f.g0) { this.g0 = f.g0; this.t.fill(1e9); return this; }
    const o = new Float32Array(4096), oR = new Float32Array(4096); let s = 0; for (let i = 0; i < 6; i++) { this.gera(o, oR, 4096, { rpm: f.lenta + (f.corte - f.lenta) * .55, gas: 1 }); if (i > 1) for (const x of o) s += x * x; } this.g0 = .16 / Math.sqrt(s / 16384 + 1e-12); this.rpm = f.lenta; this.gas = 0; this.spool = 0; this.bov = 0; this.t.fill(1e9); return this;
  }
  partida() { this.part = this.f?.el ? 0 : 1; }
  gera(L, R, N, alvo) { // enche N amostras; alvo: { rpm, gas, limite }
    const f = this.f, sr = this.sr; if (!f) { L.fill(0, 0, N); R.fill(0, 0, N); return; }
    if (f.el) return this.eletrico(L, R, N, alvo);
    const n = this.n, C = f.ciclo, t = this.t, A = this.A, ang = f.ang, bc = f.banco, cx = f.canos, kR = 1 - Math.exp(-1 / (sr * .014)), kG = 1 - Math.exp(-1 / (sr * .022)), g0 = this.g0; let aR = Math.max(60, alvo.rpm), aG = alvo.gas;
    if (this.part > 0) { const q = 1 - this.part; this.part -= N / sr / 1.5; if (q < .42) { aR = 230 + 40 * Math.sin(q * 90); aG = .15; } else if (q < .7) { aR = f.lenta * 2.1; aG = .75; } else { aR = f.lenta * 1.25; aG = 0; } if (this.part <= 0) this.part = 0; }
    const girando = this.part > .58; if (girando && this.rpm > 300) this.rpm = 230;
    // cortador de giro: corta a faísca em soquinhos quando encosta no limite
    for (let i = 0; i < N; i++) {
      this.rpm += (aR - this.rpm) * kR; this.gas += (aG - this.gas) * kG; const rpm = this.rpm, gas = this.gas, rel = Math.min(1.1, rpm / f.corte), dps = 6 * rpm / sr;
      if ((this.ctl++ & 63) === 0) { // contas mais lentas, a cada 64 amostras
        const ab = f.aberto, carga = gas; const fc = f.fcMin + (f.fcMax - f.fcMin) * Math.min(1, ab * (.42 + .40 * carga + .35 * rel)); for (const b of [0, 1]) { this.m1[b].tipo('pb', fc, .62, 0, sr); this.m2[b].tipo('pb', fc * 1.9, .55, 0, sr); }
        const w = Math.max(sr * .00016, sr * (f.tb * .001) + sr * f.larg / (6 * rpm)); this.w = w; this.lH = (sr * f.primario * 2) / (430 + 110 * carga + 60 * rel); this.lE = (sr * f.saida * 2) / (400 + 90 * carga + 60 * rel); this.lpE = 1 - Math.exp(-TAU * (900 + 2600 * ab) / sr); this.lpH = 1 - Math.exp(-TAU * 5200 / sr);
        // turbo: demora para encher e sopra quando solta o pé
        if (f.turbo) { const alvoS = gas * Math.min(1, Math.max(0, (rel - f.turbo.de) / (1 - f.turbo.de) * 2.4 + .1)), ks = alvoS > this.spool ? .9 / f.turbo.inercia : 2.6; if (this.spool > .42 && aG < .2 && this.gas < .55 && this.bovT <= 0) { this.bov = this.spool; this.bovT = .55; } this.spool += (alvoS - this.spool) * Math.min(1, ks * 64 / sr); this.bovT -= 64 / sr; }
        if (aG > .9 && rel > .985 && alvo.limite) { if (this.lim <= 0) this.lim = .075; } if (this.lim > 0) { this.lim -= 64 / sr; this.corte = this.lim > .038 ? 1 : 0; } else this.corte = 0;
      }
      let P = this.p + dps; const volta = P >= C; if (volta) P -= C; const p0 = this.p; this.p = P;
      let b0 = 0, b1 = 0, fluxo = 0, adm = 0, bate = 0; const w = this.w, iw = 1 / w, soltou = gas < .12 && rel > .34, carga = soltou ? .13 + .1 * rel : .20 + .80 * Math.pow(gas, .8);
      for (let c = 0; c < n; c++) {
        const a = ang[c]; if (volta ? (a >= p0 || a < P) : (a >= p0 && a < P)) { // abre a válvula de escape deste cilindro
          t[c] = 0; let am = carga * (1 + f.irreg * (.35 + .65 * (1 - rel)) * this.r() * (gas > .3 ? .6 : 1)); if (f.lentaTorta && rel < .28 && gas < .3) am *= .55 + .9 * Math.abs(this.r()); if (girando) am = .10; else if (this.corte) am = .02;
          if (soltou && f.estouro && Math.abs(this.r()) < f.estouro * .055 * (.4 + rel)) { am = 1.1 + 1.3 * Math.abs(this.r()); this.pop = 1; } if (alvo.troca && Math.abs(this.r()) < .5) am = 1.25; A[c] = am * f.amp[c]; }
        const ti = t[c]; if (ti < 1e8) { t[c] = ti + 1; const x = (ti - cx[c] * sr * .001) * iw; if (x > 0 && x < 14) { const g = x < .22 ? x * 4.545 : Math.exp(-(x - .22) * f.seco); const v = A[c] * g; if (bc[c]) b1 += v; else b0 += v; fluxo += v; if (f.diesel && x < 3) bate += A[c] * Math.exp(-x * 3); }
          const gr = ti * dps; if (gr < 210) { const s = Math.sin(gr * .01496); const v = A[c] * .16 * s * s; if (bc[c]) b1 += v; else b0 += v; } const gi = gr - f.fase; if (gi > 0 && gi < 220) { const s = Math.sin(gi * .01428); adm += s * s * (1 + .5 * s); } }
      }
      // canos: tubos de cada cilindro, coletor e saída, por lado do motor
      const rd = this.r(), q0 = b0 * (1 - f.cruza) + b1 * f.cruza, q1 = b1 * (1 - f.cruza) + b0 * f.cruza; let s0, s1; { const tb = rd * f.sopro * (.05 + fluxo * .8) * (.3 + .9 * rel); const nz = this.nf.x(tb);
        s0 = this.tubo(0, q0 + nz * .6); s1 = f.dois ? this.tubo(1, q1 + nz * .6) : s0; }
      let ex0 = s0, ex1 = s1; if (this.pop > .001) { const e = rd * this.pop * this.pop * .5 * f.aberto; ex0 += e; ex1 += e * .8; this.pop *= 1 - 32 / sr; }
      // admissão: ronco de ar, só com o pé embaixo
      const ga = f.adm * Math.pow(gas, 1.6) * (.35 + .75 * rel), ar = adm - 1.2 + rd * .22 * adm, ad = ga > .002 ? (this.adm.x(ar) + this.adm2.x(ar) * .5) * ga : 0;
      let ex = ad + this.mec.x(rd * (.2 + adm)) * f.mec * (.12 + rel * .9); if (f.diesel) ex += this.die.x(rd * bate) * f.diesel * (1.3 - rel * .7) * 3;
      if (f.turbo) { const s = this.spool; this.fT += (f.turbo.f0 + f.turbo.f1 * s) / sr; if (this.fT > 1) this.fT -= 1; const s2 = s * s; ex += (Math.sin(this.fT * TAU) * .028 + rd * .035 * this.fT) * s2 * f.turbo.vol; if (this.bov > .002) { const k = this.bov, tr = f.turbo.vibra ? .5 + .5 * Math.sin(this.bovT * f.turbo.vibra * TAU) : 1; ex += this.bovF.x(rd) * k * k * .62 * tr * f.turbo.vol * f.turbo.espirro; this.bov *= 1 - (f.turbo.vibra ? 6.5 : 9) / sr; } }
      if (f.comp) { this.fB += rpm / 60 * f.comp.rel / sr; if (this.fB > 1) this.fB -= 1; const x = this.fB * TAU; ex += (Math.sin(x) * .5 + Math.sin(x * 2 + .6) * .32 + Math.sin(x * 3 + 1.1) * .16) * f.comp.vol * (.10 + .9 * gas) * (.15 + rel) * .16; }
      if (f.reta) { this.fG += (alvo.veloc || 0) * f.reta.k / sr; if (this.fG > 1) this.fG -= Math.floor(this.fG); const x = this.fG * TAU; ex += (Math.sin(x) + .4 * Math.sin(2 * x)) * f.reta.vol * .05 * (.4 + .6 * gas) * Math.min(1, (alvo.veloc || 0) / 20); }
      if (girando) { this.fE += (430 + 60 * Math.sin(this.p * .02)) / sr; if (this.fE > 1) this.fE -= 1; ex += (this.fE - .5) * .16 * (.7 + .5 * Math.sin(this.p * .0349)); }
      let l = ex0 + ex, r = ex1 + ex; for (let k = 0; k < this.eq.length; k++) { l = this.eq[k].x(l); if (f.dois) r = this.eqR[k].x(r); } l = this.pa.x(l); r = f.dois ? this.paR.x(r) : l; this.aL += (l - this.aL) * this.kA; this.aR += (r - this.aR) * this.kA; l = this.aL; r = this.aR;
      const d = f.grito * g0, m = .72 * l + .28 * r, u = .28 * l + .72 * r; L[i] = this.sat(m * d) / f.grito; R[i] = this.sat(u * d) / f.grito;
    }
  }
  sat(x) { x += .06 * x * x; return x > 3 ? 1 : x < -3 ? -1 : x * (27 + x * x) / (27 + 9 * x * x); }
  tubo(b, x) { const f = this.f; this.dc[b] += (x - this.dc[b]) * .0012; x -= this.dc[b]; x = this.h[b].x(x, this.lH, -f.refl * .62, this.lpH); x = this.e[b].x(x, this.lE, -f.refl, this.lpE); const fe = this.m2[b].x(this.m1[b].x(x)), y = fe * (1 - f.aberto * .30) + x * f.aberto * .30; const d = y - this.rad[b]; this.rad[b] = y; return y * (1 - f.brilho) + d * f.brilho * 7; }
  eletrico(L, R, N, alvo) { const f = this.f, sr = this.sr, kR = 1 - Math.exp(-1 / (sr * .03)), kG = 1 - Math.exp(-1 / (sr * .05)); for (let i = 0; i < N; i++) { this.rpm += (alvo.rpm - this.rpm) * kR; this.gas += (alvo.gas - this.gas) * kG; const rel = this.rpm / f.corte, b = this.rpm / 60; const o = f.ordens; this.fT += b / sr; if (this.fT > 64) this.fT -= 64; let s = 0; for (let k = 0; k < o.length; k++) { const F = b * o[k][0]; if (F < sr * .4) s += Math.sin(this.fT * TAU * o[k][0]) * o[k][1] * (F > 60 ? 1 : F / 60); } this.fB += (f.pwm + 400 * rel) / sr; if (this.fB > 1) this.fB -= 1; s = s * (.16 + .84 * this.gas) * Math.min(1, rel * 5) + Math.sin(this.fB * TAU) * .012 * this.gas; s += this.nf.x(this.r()) * .10 * rel; for (const e of this.eq) s = e.x(s); const y = this.sat(s * this.g0 * 1.1) * (.55 + .45 * rel); L[i] = y; R[i] = y; } }
}
// ---------- várias vozes: a sua, os rivais, o trânsito e a polícia ----------
export class Mesa {
  constructor(sr, vozes = 5) { this.sr = sr; this.v = Array.from({ length: vozes }, () => ({ m: new MotorDSP(sr), a: { rpm: 900, gas: 0, veloc: 0 }, vol: 0, volA: 0, pan: 0, panA: 0, dop: 0, dopA: 0, lp: 1, lpA: 1, l: 0, r: 0, d: new Float32Array(8192), e: new Float32Array(8192), i: 0 })); this.bl = new Float32Array(128); this.br = new Float32Array(128); }
  ficha(k, f, partida) { const v = this.v[k]; if (!f) { v.m.f = null; v.volA = 0; return; } v.m.por(f); if (partida) v.m.partida(); }
  // q: [rpm, gás, volume, lado, distância em metros, abafado, velocidade, bits]
  alvo(k, q) { const v = this.v[k]; v.a.rpm = q[0]; v.a.gas = q[1]; v.volA = q[2]; v.panA = q[3]; v.dopA = Math.min(56, q[4]) / 343 * this.sr; v.lpA = q[5]; v.a.veloc = q[6]; v.a.limite = q[7] & 1; v.a.troca = q[7] & 2; if (v.vol < .0005) { v.dop = v.dopA; v.pan = v.panA; } }
  gera(L, R, N) { L.fill(0); R.fill(0); const b = this.bl, c = this.br; for (const v of this.v) { if (!v.m.f || (v.vol < .0004 && v.volA < .0004)) { v.vol = v.volA; continue; } v.m.gera(b, c, N, v.a); const kv = 1 - Math.exp(-1 / (this.sr * .03)), kd = 1 - Math.exp(-1 / (this.sr * .09)); for (let i = 0; i < N; i++) { v.vol += (v.volA - v.vol) * kv; v.pan += (v.panA - v.pan) * kv; v.dop += (v.dopA - v.dop) * kd; v.lp += (v.lpA - v.lp) * kv; const w = v.i++ & 8191; v.d[w] = b[i]; v.e[w] = c[i]; let x, y; if (v.dop > .5) { const p = w - v.dop, q = Math.floor(p), f = p - q; x = v.d[q & 8191] * (1 - f) + v.d[(q + 1) & 8191] * f; y = v.e[q & 8191] * (1 - f) + v.e[(q + 1) & 8191] * f; } else { x = b[i]; y = c[i]; } if (v.lp < .98) { v.l += (x - v.l) * v.lp; v.r += (y - v.r) * v.lp; x = v.l; y = v.r; } const pl = Math.min(1, 1 - v.pan), pr = Math.min(1, 1 + v.pan); L[i] += x * v.vol * pl; R[i] += y * v.vol * pr; } } }
}
if (typeof AudioWorkletProcessor !== 'undefined') registerProcessor('motores', class extends AudioWorkletProcessor {
  constructor(o) { super(); this.m = new Mesa(sampleRate, o.processorOptions?.vozes || 5); this.port.onmessage = ({ data: d }) => { if (d.f !== undefined) this.m.ficha(d.k, d.f, d.partida); else if (d.q) for (let k = 0; k * 8 < d.q.length; k++) this.m.alvo(k, d.q.subarray(k * 8, k * 8 + 8)); }; }
  process(_, [o]) { const L = o[0], R = o[1] || o[0]; this.m.gera(L, R, L.length); return true; }
});
