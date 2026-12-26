// montar.js: junta as peças por grupo móvel e por material (poucas chamadas de desenho por carro)
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { mirror } from './geo.js';
import * as P from './pecas.js';

export const UVZ = [-2.75, 5.7], UVY = [0, 1.1]; // projeção lateral da pintura (metros)

export function construir(D = 1) {
  const G = {};
  const add = nome => (mat, g, o = {}) => {
    const b = ((G[nome] ??= {})[mat] ??= []);
    if (!o.uv) { // UV automático: pintura = vista lateral; resto = projeção em caixa (1 unidade = 16 mm)
      const p = g.attributes.position.array, n = g.attributes.normal.array, uv = g.attributes.uv.array;
      for (let k = 0, q = 0; k < p.length; k += 3, q += 2) {
        if (o.cor) { uv[q] = o.cor === 'faixa' ? .985 : .955; uv[q + 1] = .97; continue; } // cor lisa
        if (mat === 'paint') { uv[q] = (p[k + 2] - UVZ[0]) / UVZ[1]; uv[q + 1] = p[k + 1] / UVY[1]; continue; }
        const ax = Math.abs(n[k]), ay = Math.abs(n[k + 1]), az = Math.abs(n[k + 2]), s = 1 / .016;
        if (ax >= ay && ax >= az) { uv[q] = p[k + 2] * s; uv[q + 1] = p[k + 1] * s; } else if (ay >= az) { uv[q] = p[k] * s; uv[q + 1] = p[k + 2] * s; } else { uv[q] = p[k] * s; uv[q + 1] = p[k + 1] * s; }
      }
    }
    b.push(g); if (o.esp) b.push(mirror(g));
  };
  P.carroceria(add('corpo'), D); P.halo(add('corpo'), D); P.piloto(add('corpo'), D); P.suspensao(add('corpo'), D);
  P.asaDianteira(add('corpo'), add('flapF'), D); P.asaTraseira(add('corpo'), add('flapT'), D);
  P.roda(add('rodaF'), add('fixoF'), D, false); P.roda(add('rodaT'), add('fixoT'), D, true);
  const out = {};
  for (const [nome, mats] of Object.entries(G)) { out[nome] = {}; for (const [m, l] of Object.entries(mats)) { const g = mergeGeometries(l, false); if (!g) throw new Error(nome + ' ' + m); g.setIndex(new THREE.BufferAttribute(new Uint32Array(g.index.array), 1)); out[nome][m] = g; } }
  return out;
}
export const PIVO = { flapF: P.pivoFlapF(), flapT: P.pivoFlapT() };
