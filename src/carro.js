// carro.js: carro de Fórmula 1 pronto para jogo (Three.js). Uso:
//   import { criarCarroF1 } from './carro.js';
//   const carro = criarCarroF1({ pintura: 'cobre', numero: '71' }); cena.add(carro.objeto);
//   a cada quadro: carro.atualizar(dt, { velocidade /* m/s */, direcao /* -1..1 */, freio /* 0..1 */ });
import * as THREE from 'three';
import { construir, PIVO } from './montar.js';
import { grid, mirror, lerp, clamp } from './geo.js';
import { hitSide, hitTop, EIXO_F, EIXO_T } from './corpo.js';
import { PINTURAS, texPintura, texAdesivos, texPneu, texCapacete, texVolante } from './pinturas.js';
import * as OCL from './oclusao.js';
export { PINTURAS };

const GLSL = /* glsl */`
varying vec3 vOP; varying vec3 vON; varying float vAO; uniform mat3 normalMatrix;
float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
// Trama de fibra de carbono 2x2 a 45 graus, em espaço do objeto (não precisa de UV)
float trama(vec3 p, vec3 n, out vec3 tilt){
  vec3 a=abs(n); vec2 q; vec3 T,B;
  if(a.x>=a.y&&a.x>=a.z){q=p.zy;T=vec3(0,0,1);B=vec3(0,1,0);} else if(a.y>=a.z){q=p.xz;T=vec3(1,0,0);B=vec3(0,0,1);} else {q=p.xy;T=vec3(1,0,0);B=vec3(0,1,0);}
  q=vec2(q.x+q.y,q.y-q.x)*.7071/.0026; vec3 t1=(T+B)*.7071,b1=(B-T)*.7071;
  vec2 c=floor(q),f=fract(q)-.5; float w=step(mod(c.x+c.y,4.),1.5);
  float k=1.-smoothstep(.30,.95,max(length(dFdx(q)),length(dFdy(q))));
  tilt=mix(t1*f.x*1.15+b1*.16, b1*f.y*1.15+t1*.16, w)*k;
  return mix(1., mix(.62,1.38,w)*(1.-.5*pow(abs(mix(f.x,f.y,w))*2.,4.)), k);
}`;

// clima da corrida: reflexo vivo do ambiente e gotas de chuva na lataria (zero fora da corrida)
export const CLIMA = { chuva: { value: 0 }, cubo: { value: null }, cuboF: { value: 0 }, cuboG: { value: 1 } };
export const IBL = THREE.ShaderChunk.envmap_physical_pars_fragment.replace('vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );', 'vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness ); if(uCuboF>0.){ float kc=uCuboF*(1.-smoothstep(.22,.55,roughness)); if(kc>0.) envMapColor.rgb=mix(envMapColor.rgb,min(textureLod(uCubo,reflectVec,roughness*9.).rgb*uCuboG,vec3(9.))/max(envMapIntensity,.05)*.72,kc); }');
export const GOTAS = `vec3 gotas(vec3 p,vec3 n,out float m){ vec3 a=abs(n); vec3 X=a.y>.5?vec3(1.,0.,0.):a.x>a.z?vec3(0.,0.,1.):vec3(1.,0.,0.),Y=a.y>.5?vec3(0.,0.,1.):vec3(0.,1.,0.); vec2 u=vec2(dot(p,X),dot(p,Y)); vec3 r=vec3(0.); m=0.; for(int k=0;k<2;k++){ float e=k==0?58.:121.; vec2 q=u*e,i=floor(q); float f=1.-smoothstep(.12,.5,length(fwidth(q))),h=fract(sin(dot(i,vec2(127.1,311.7))+float(k)*9.)*43758.5453),g=fract(h*57.31); vec2 d=fract(q)-vec2(.3+.4*g,.3+.4*fract(g*91.7)); float R=(.10+.20*h)*step(.42,g),l=length(d); if(l<R){ float z=l/R; r+=(X*d.x+Y*d.y)/R*(.25+.75*z*z)*.75*f; m=max(m,f); } } return r; }`;
function sombrear(mat, modo, uniforms = {}) {
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, uniforms, { uChuvaC: CLIMA.chuva, uCubo: CLIMA.cubo, uCuboF: CLIMA.cuboF, uCuboG: CLIMA.cuboG });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float ao; varying vec3 vOP; varying vec3 vON; varying float vAO;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvOP=position; vON=normal; vAO=ao;');
    let f = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uChuvaC,uCuboF,uCuboG; uniform samplerCube uCubo;\n' + GLSL + GOTAS + (modo === 'pintura' ? '\nfloat gPaint=1.;' : '') + '\nvec3 gTilt=vec3(0.);');
    if (modo === 'pintura') f = f.replace('#include <map_fragment>', `#include <map_fragment>
      gPaint=smoothstep(.45,.55,diffuseColor.a); { vec3 t; float w=trama(vOP,normalize(vON),t); gTilt=t*(1.-gPaint);
      diffuseColor.rgb=mix(vec3(.018,.019,.021)*w, diffuseColor.rgb, gPaint);
      vec3 c=floor(vOP*1500.); float k=1.-smoothstep(.35,1.1,length(fwidth(vOP*1500.))); vec3 r=vec3(h31(c),h31(c+7.),h31(c+13.))-.5; gTilt+=r*.42*k*gPaint; }`);
    if (modo === 'carbono') f = f.replace('#include <map_fragment>', `#include <map_fragment>\n{ float w=trama(vOP,normalize(vON),gTilt); diffuseColor.rgb*=w; }`);
    if (modo === 'tecido') f = f.replace('#include <map_fragment>', `#include <map_fragment>\n{ vec2 q=vOP.xy*900.+vOP.z*400.; float k=1.-smoothstep(.4,1.,length(fwidth(q))); diffuseColor.rgb*=1.+k*.25*sin(q.x)*sin(q.y); }`);
    f = f.replace('#include <envmap_physical_pars_fragment>', IBL).replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal=normalize(normal+normalMatrix*gTilt);')
      // casca de laranja: ondulação quase invisível do verniz
      .replace('#include <clearcoat_normal_fragment_maps>', '#include <clearcoat_normal_fragment_maps>\n#ifdef USE_CLEARCOAT\n{ vec3 q=vOP*260.; clearcoatNormal=normalize(clearcoatNormal+normalMatrix*vec3(sin(q.y+1.7*sin(q.z)),sin(q.z+1.3*sin(q.x)),sin(q.x+1.9*sin(q.y)))*.0009); if(uChuvaC>0.){ float mg; vec3 g=gotas(vOP,normalize(vON),mg); clearcoatNormal=normalize(clearcoatNormal+normalMatrix*g*uChuvaC); } }\n#endif')
      .replace('#include <aomap_fragment>', `{ float a=vAO; reflectedLight.indirectDiffuse*=a; float nv=saturate(dot(geometryNormal,geometryViewDir));
        float so=saturate(pow(nv+a,exp2(-16.*material.roughness-1.))-1.+a); reflectedLight.indirectSpecular*=so;
        #ifdef USE_CLEARCOAT
          clearcoatSpecularIndirect*=saturate(smoothstep(.04,.62,a));
        #endif
        reflectedLight.directDiffuse*=smoothstep(0.,.35,a); reflectedLight.directSpecular*=smoothstep(0.,.35,a); }`);
    s.fragmentShader = f;
  };
  mat.customProgramCacheKey = () => modo; return mat;
}

const cache = {};
function geometrias(detalhe) {
  if (cache[detalhe]) return cache[detalhe];
  const G = construir(detalhe === 'leve' ? .5 : 1), b = atob(OCL[detalhe]); let k = 0;
  for (const g of Object.values(G)) for (const x of Object.values(g)) {
    const n = x.attributes.position.count, a = new Uint8Array(n); for (let i = 0; i < n; i++) a[i] = b.charCodeAt(k++); x.setAttribute('ao', new THREE.BufferAttribute(a, 1, true)); x.computeBoundingSphere();
  }
  if (k !== b.length) console.warn('Oclusão fora de sincronia: rode tools/bake.py', k, b.length);
  return cache[detalhe] = G;
}

function materiais(p, numero, res) {
  const P = (o, modo = 'base') => sombrear(new THREE.MeshPhysicalMaterial(o), modo), S = (o, modo = 'base') => sombrear(new THREE.MeshStandardMaterial(o), modo);
  const tp = texPintura(p, res), ad = texAdesivos(p, numero, res / 2), pn = texPneu(res), M = {};
  M.paint = P({ map: tp.map, roughnessMap: tp.orm, metalnessMap: tp.orm, roughness: 1, metalness: 1, clearcoat: 1, clearcoatRoughness: .025 }, 'pintura');
  M.carbono = P({ color: '#121315', roughness: .50, metalness: 0, specularIntensity: .75, clearcoat: .55, clearcoatRoughness: .14 }, 'carbono');
  M.carbonoF = S({ color: '#1b1c1e', roughness: .62, metalness: .1 }, 'carbono');
  M.escuro = S({ color: '#0b0b0c', roughness: .72 }); M.radiador = S({ color: '#1a1b1d', roughness: .5, metalness: .8 });
  M.madeira = S({ color: '#3a2a1c', roughness: .85 }); M.espuma = S({ color: '#17181a', roughness: .92 }, 'tecido');
  M.titanio = S({ color: '#a9a49b', roughness: .32, metalness: 1 }); M.titanioQ = S({ color: '#7b6657', roughness: .30, metalness: 1 });
  M.aco = S({ color: '#c3c6c9', roughness: .24, metalness: 1 }); M.espelho = S({ color: '#dfe5ea', roughness: .02, metalness: 1 });
  M.camera = P({ color: '#17181a', roughness: .4, clearcoat: 1, clearcoatRoughness: .05 }); M.vidroPreto = S({ color: '#2b3a4a', roughness: .05, metalness: .8 });
  M.luz = new THREE.MeshStandardMaterial({ color: '#4a0806', roughness: .35, emissive: '#ff1a0c', emissiveIntensity: .25 });
  M.capacete = P({ map: texCapacete(p), roughness: .42, metalness: .1, clearcoat: 1, clearcoatRoughness: .03 });
  M.viseira = P({ color: '#141210', roughness: .06, metalness: .95, clearcoat: 1, clearcoatRoughness: .02, iridescence: 1, iridescenceIOR: 1.9, iridescenceThicknessRange: [320, 320] });
  M.macacao = S({ color: p.base, roughness: .9 }, 'tecido'); M.cinto = S({ color: '#15171c', roughness: .8 }, 'tecido'); M.luva = S({ color: '#1c1d20', roughness: .82 }, 'tecido');
  M.tela = new THREE.MeshBasicMaterial({ map: texVolante(), toneMapped: false }); M.botaoA = S({ color: '#d63a2a', roughness: .4 }); M.botaoB = S({ color: '#e6e1d2', roughness: .4 });
  M.pneu = S({ map: pn.map, bumpMap: pn.bump, bumpScale: 1.2, roughness: .80, metalness: 0 });
  M.aro = P({ color: '#1d1e20', roughness: .36, metalness: .85, clearcoat: .5, clearcoatRoughness: .22 }); M.aroFio = P({ color: p.fioRoda, roughness: .35, metalness: .4, clearcoat: 1 });
  M.porca = S({ color: p.porcaE, roughness: .28, metalness: .9 }); M.porcaD = S({ color: p.porcaD, roughness: .28, metalness: .9 });
  M.disco = S({ color: '#4a4a4c', roughness: .42, metalness: .35, emissive: '#ff4a10', emissiveIntensity: 0 }); M.furo = S({ color: '#050505', roughness: 1 }); M.pinca = P({ color: '#8d8a84', roughness: .35, metalness: .9 });
  M.adesivo = P({ map: ad.map, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, roughness: .36, metalness: .05, clearcoat: 1, clearcoatRoughness: .025 });
  M._at = ad.at; return M;
}

// Adesivos projetados na superfície
function adesivos(at) {
  const l = [];
  const lado = (nome, z, y, w, h, giro = 0, f = hitSide) => { const [u0, v0, u1, v1] = at[nome], c = Math.cos(giro), s = Math.sin(giro);
    for (const L of [1, -1]) l.push(grid(28, 10, (u, v) => { const a = (u - .5) * w, b = (v - .5) * h, zz = z - L * (a * c - b * s) * 1, yy = y + a * s * L * L + b * c; const x = f(L > 0 ? zz : zz, yy); return [L * (x + .0016), yy, zz, lerp(u0, u1, u), lerp(v0, v1, v)]; })); };
  const topo = (nome, z, x, w, h, rot = 0) => { const [u0, v0, u1, v1] = at[nome]; l.push(grid(16, 24, (u, v) => { const X = (u - .5) * w, Z = (v - .5) * h; return [x + X, hitTop(z - Z, Math.abs(x + X)) + .0016, z - Z, lerp(u0, u1, u), lerp(v0, v1, v)]; })); };
  lado('num', -.745, .700, .235, .192); lado('sertao', -.10, .466, .66, .124, 0); lado('itape', -.76, .290, .36, .076);
  lado('vento', 1.12, .415, .46, .087, 0); lado('cacau', 1.74, .325, .24, .071, 0); lado('tropico', .42, .545, .0001, .0001);
  lado('equipe', .33, .30, .0001, .0001); lado('bandeira', .74, .56, .052, .037);
  topo('numBico', 2.30, 0, .15, .125);
  const chapa = (nome, x, z, y, w, h) => { const [u0, v0, u1, v1] = at[nome]; for (const L of [1, -1]) l.push(grid(8, 4, (u, v) => { const b = (v - .5) * h; return [L * x(z - L * (u - .5) * w, y + b), y + b, z - L * (u - .5) * w, lerp(u0, u1, u), lerp(v0, v1, v)]; })); };
  // placas da asa traseira
  const xt = (z, y) => { const u = (z + 2.02) / -.48, v = clamp((y - .42) / .48); return .505 + .004 - .055 * (1 - (t => t * t * (3 - 2 * t))(clamp(v / .45))) + .012 * Math.sin(v * 3.1) + .0062; };
  chapa('jequi', xt, -2.235, .66, .34, .090); chapa('cacau', xt, -2.235, .80, .26, .077);
  return l;
}

export function criarCarroF1({ pintura = 'cobre', numero = '71', detalhe = 'alto', resolucao = 4096 } = {}) {
  let p = typeof pintura === 'string' ? PINTURAS[pintura] : pintura;
  const G = geometrias(detalhe), M = materiais(p, numero, resolucao), objeto = new THREE.Group(); objeto.name = 'CarroF1';
  const corpo = new THREE.Group(); corpo.name = 'corpo'; objeto.add(corpo);
  const malha = (g, m, pai) => { const o = new THREE.Mesh(g, M[m]); o.name = m; o.castShadow = m !== 'adesivo'; o.receiveShadow = true; pai.add(o); return o; };
  for (const [m, g] of Object.entries(G.corpo)) malha(g, m, corpo);
  const ads = adesivos(M._at); ads.forEach((g, i) => { g.setAttribute('ao', new THREE.BufferAttribute(new Uint8Array(g.attributes.position.count).fill(205), 1, true)); const o = malha(g, 'adesivo', corpo); o.renderOrder = 2; });
  const flap = nome => { const a = new THREE.Group(), b = new THREE.Group(), v = PIVO[nome]; a.name = nome; a.position.set(...v); b.position.set(-v[0], -v[1], -v[2]); a.add(b); corpo.add(a); for (const [m, g] of Object.entries(G[nome])) malha(g, m, b); return a; };
  const flapF = flap('flapF'), flapT = flap('flapT');
  // rodas: suporte (direção) > giro
  const rodas = [];
  for (const [eixo, z, x, y, R] of [['F', EIXO_F, .81, .3525, .3525], ['T', EIXO_T, .7625, .355, .355]]) for (const L of [1, -1]) {
    const sup = new THREE.Group(), giro = new THREE.Group(); sup.name = 'roda' + eixo + (L > 0 ? 'E' : 'D'); sup.position.set(L * x, y, z); objeto.add(sup); sup.add(giro);
    const face = new THREE.Group(); face.rotation.y = L > 0 ? 0 : Math.PI; giro.add(face);
    for (const [m, g] of Object.entries(G['roda' + eixo])) malha(g, m === 'porca' && L < 0 ? 'porcaD' : m, face);
    for (const [m, g] of Object.entries(G['fixo' + eixo])) malha(L > 0 ? g : (g._esp ??= mirror(g)), m, sup);
    rodas.push({ sup, giro, R, frente: eixo === 'F', y });
  }
  let calor = 0, est = 0, tempo = 0, ap = 0;
  const api = {
    objeto, corpo, rodas, materiais: M, flapF, flapT, entreEixos: EIXO_F - EIXO_T, sombraChao: OCL.sombra,
    asaAberta: 0,
    /** dt em segundos; velocidade em m/s; direcao -1..1 (positivo = esquerda); freio 0..1; asa 0 (curva) ou 1 (reta) */
    atualizar(dt, { velocidade = 0, direcao = 0, freio = 0, asa = api.asaAberta, acelLat = 0, acelLong = 0 } = {}) {
      tempo += dt; est += (direcao * .32 - est) * Math.min(1, dt * 9); ap += (asa - ap) * Math.min(1, dt * 7);
      for (const r of rodas) { r.giro.rotation.x += velocidade * dt / r.R; if (r.frente) r.sup.rotation.y = est; }
      flapF.rotation.x = -ap * .30; flapT.rotation.x = -ap * .52;
      calor += ((freio * Math.min(1, velocidade / 25)) - calor) * Math.min(1, dt * (freio > .1 ? 1.6 : .5)); M.disco.emissiveIntensity = calor * 2.4;
      M.luz.emissiveIntensity = freio > .05 || velocidade > 5 && Math.sin(tempo * 26) > 0 ? 5 : .3;
      const v = Math.min(1, velocidade / 80); corpo.position.y = -.010 * v * v + Math.sin(tempo * 47) * .0009 * v; corpo.rotation.z = -acelLat * .008; corpo.rotation.x = acelLong * .006;
    },
    trocarPintura(nome) {
      p = typeof nome === 'string' ? PINTURAS[nome] : nome; const t = texPintura(p, resolucao), a = texAdesivos(p, numero, resolucao / 2);
      for (const x of [M.paint.map, M.paint.roughnessMap, M.adesivo.map, M.capacete.map]) x.dispose();
      M.paint.map = t.map; M.paint.roughnessMap = M.paint.metalnessMap = t.orm; M.adesivo.map = a.map; M.capacete.map = texCapacete(p); M.macacao.color.set(p.base); M.aroFio.color.set(p.fioRoda);
    },
    triangulos() { let t = 0; objeto.traverse(o => o.isMesh && (t += o.geometry.index.count / 3)); return t; },
  };
  return api;
}
